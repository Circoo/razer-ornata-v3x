#include "macro.h"
#include "evdev.h"

#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#ifndef _WIN32
#include <dev/evdev/input.h>
#include <sys/ioctl.h>
#endif
#include <filesystem>
#include <fstream>
#include <mutex>
#include <sstream>
#include <thread>

namespace fs = std::filesystem;

static MacroLedCallback g_led_cb = nullptr;
static std::string g_macros_dir = "macros";
static std::mutex g_mu;
static std::vector<MacroProfile> g_profiles;

static std::atomic<bool> g_recording{false};
static std::atomic<bool> g_playing{false};
static std::atomic<bool> g_stop_play{false};
static std::atomic<bool> g_shutdown{false};

static bool g_key_down[512] = {};
static std::vector<MacroStep> g_rec_steps;
static std::chrono::steady_clock::time_point g_last_time;
static std::string g_active_name = "none";
static std::thread g_led_thr, g_play_thr, g_in_thr;

static void led_worker() {
    bool on = false;
    while (!g_shutdown.load()) {
        if (g_recording.load()) {
            on = !on;
            if (g_led_cb) g_led_cb(on);
            std::this_thread::sleep_for(std::chrono::milliseconds(350));
        } else {
            if (on) { on = false; if (g_led_cb) g_led_cb(false); }
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
        }
    }
    if (g_led_cb) g_led_cb(false);
}

static std::atomic<bool> g_trigger_lut[512];
#ifndef _WIN32
static std::atomic<bool> g_numlock_on{false};
#endif

bool macro_is_trigger_code(uint16_t code) {
    if (code == 0 || code >= 512 || g_recording.load(std::memory_order_relaxed)) return false;
    return g_trigger_lut[code].load(std::memory_order_relaxed);
}

static void input_worker()
{
    auto paths = find_evdev_devices_by_name("Razer Razer Ornata V3 X Keyboard");
    if (paths.empty()) {
        return;
    }

    auto devs = open_evdev_devices(paths);
#ifndef _WIN32
    for (const auto& d : devs) {
        unsigned long leds[1] = {0};
        if (d.fd >= 0 && ioctl(d.fd, EVIOCGLED(sizeof(leds)), leds) >= 0) {
            g_numlock_on.store((leds[0] & (1UL << LED_NUML)) != 0, std::memory_order_relaxed);
            break;
        }
    }
#endif

    while (!g_shutdown.load() && !devs.empty()) {
        EvdevEvent ev{};
        std::size_t idx = 0;
        if (wait_for_evdev_event(devs, ev, idx, 50)) {
#ifndef _WIN32
            if (ev.type == EV_LED && ev.code == LED_NUML) {
                g_numlock_on.store(ev.value != 0, std::memory_order_relaxed);
                continue;
            }
#endif
            if (ev.type == 1 && (ev.value == 0 || ev.value == 1)) {
                macro_on_key_event(ev.code, ev.value == 1, false);
            }
        }
    }

    close_evdev_devices(devs);
}

static bool get_str(const std::string& s, const std::string& k, std::string& out) {
    size_t p = s.find("\"" + k + "\"");
    if (p == std::string::npos) return false;
    size_t q1 = s.find('"', s.find(':', p) + 1);
    size_t q2 = (q1 == std::string::npos) ? std::string::npos : s.find('"', q1 + 1);
    if (q2 == std::string::npos) return false;
    out = s.substr(q1 + 1, q2 - q1 - 1);
    return true;
}

static bool get_int(const std::string& s, const std::string& k, long long& out) {
    size_t p = s.find("\"" + k + "\"");
    if (p == std::string::npos) return false;
    p = s.find(':', p);
    if (p == std::string::npos) return false;
    char* end = nullptr;
    out = std::strtoll(s.c_str() + p + 1, &end, 10);
    return end != s.c_str() + p + 1;
}

static void save_json(const fs::path& path, const MacroProfile& m) {
    std::error_code ec;
    fs::create_directories(path.parent_path(), ec);
#ifndef _WIN32
    fs::permissions(
        path.parent_path(),
        fs::perms::all,
        fs::perm_options::replace,
        ec
    );
#endif
    std::ofstream f(path);
    if (!f) return;
    f << "{\n  \"name\": \"" << m.name << "\",\n  \"trigger_code\": " << m.trigger_code
      << ",\n  \"repeat\": " << m.repeat << ",\n  \"delay_mode\": \"" << m.delay_mode
      << "\",\n  \"fixed_delay_ms\": " << m.fixed_delay_ms
      << ",\n  \"start_delay_ms\": " << m.start_delay_ms << ",\n  \"steps\": [\n";
    for (size_t i = 0; i < m.steps.size(); ++i) {
        const auto& st = m.steps[i];
        f << "    { \"code\": " << st.code << ", \"pressed\": " << (st.pressed ? "true" : "false")
          << ", \"delay_ms\": " << st.delay_ms << " }" << (i + 1 < m.steps.size() ? "," : "") << "\n";
    }
    f << "  ]\n}\n";
    f.flush();
#ifndef _WIN32
    fs::permissions(
        path,
        fs::perms::owner_all | fs::perms::group_all | fs::perms::others_read | fs::perms::others_write,
        fs::perm_options::replace,
        ec
    );
#endif
}

static bool load_json(const fs::path& path, MacroProfile& m) {
    std::ifstream f(path);
    if (!f) return false;
    std::stringstream ss; ss << f.rdbuf();
    std::string txt = ss.str();
    m.filename = path.filename().string();
    if (!get_str(txt, "name", m.name)) m.name = path.stem().string();
    long long v = 0;
    if (get_int(txt, "trigger_code", v)) m.trigger_code = static_cast<uint16_t>(v);
    if (get_int(txt, "repeat", v) && v > 0) m.repeat = static_cast<int>(v);
    get_str(txt, "delay_mode", m.delay_mode);
    if (get_int(txt, "fixed_delay_ms", v) && v >= 0) m.fixed_delay_ms = static_cast<uint32_t>(v);
    if (get_int(txt, "start_delay_ms", v) && v >= 0) m.start_delay_ms = static_cast<uint32_t>(v);

    size_t pos = txt.find("\"steps\"");
    while (pos != std::string::npos && (pos = txt.find('{', pos)) != std::string::npos) {
        size_t end = txt.find('}', pos);
        if (end == std::string::npos) break;
        std::string obj = txt.substr(pos, end - pos + 1);
        long long c = 0, d = 0;
        if (get_int(obj, "code", c)) {
            bool pr = obj.find("true") != std::string::npos;
            get_int(obj, "delay_ms", d);
            m.steps.push_back({static_cast<uint16_t>(c), pr, static_cast<uint32_t>(d < 0 ? 0 : d)});
        }
        pos = end + 1;
    }
    return true;
}

void macro_reload_all() {
    std::lock_guard<std::mutex> lk(g_mu);
    g_profiles.clear();
    for (int i = 0; i < 512; ++i) g_trigger_lut[i].store(false, std::memory_order_relaxed);
    std::error_code ec;
    fs::create_directories(g_macros_dir, ec);
    for (const auto& e : fs::directory_iterator(g_macros_dir, ec)) {
        MacroProfile m;
        if (e.is_regular_file() && e.path().extension() == ".json" && load_json(e.path(), m)) {
            if (m.trigger_code > 0 && m.trigger_code < 512)
                g_trigger_lut[m.trigger_code].store(true, std::memory_order_relaxed);
            g_profiles.push_back(std::move(m));
        }
    }
}

void macro_init(MacroLedCallback led_cb, const std::string& macros_dir) {
    g_led_cb = led_cb;

#ifdef _WIN32
    char ep[MAX_PATH]{};
    if ((macros_dir.size() < 2 || macros_dir[1] != ':') && GetModuleFileNameA(nullptr, ep, MAX_PATH) > 0)
        g_macros_dir = (fs::path(ep).parent_path() / "macros").string();
    else
        g_macros_dir = macros_dir;
#else
    g_macros_dir = macros_dir;
#endif
    g_shutdown.store(false);
    init_key_injector();
    macro_reload_all();
    g_led_thr = std::thread(led_worker);
    g_in_thr = std::thread(input_worker);
}

void macro_shutdown() {
    g_shutdown.store(true);
    g_recording.store(false);
    macro_stop_playback();
    if (g_led_thr.joinable()) g_led_thr.join();
    if (g_in_thr.joinable()) g_in_thr.join();
    close_key_injector();
}

bool macro_start_recording() {
    macro_stop_playback();
    std::lock_guard<std::mutex> lk(g_mu);
    g_rec_steps.clear();
    std::memset(g_key_down, 0, sizeof(g_key_down));
    g_last_time = std::chrono::steady_clock::now();
    g_active_name = "recording";
    g_recording.store(true);
    std::printf("Macro: Recording started\n");
    return true;
}

bool macro_stop_recording() {
    std::vector<MacroStep> steps;
    {
        std::lock_guard<std::mutex> lk(g_mu);
        if (!g_recording.load()) return false;
        g_recording.store(false);
        steps = std::move(g_rec_steps);
        g_active_name = "none";
    }
    if (g_led_cb) g_led_cb(false);
    if (steps.empty()) return true;

    std::error_code ec;
    fs::create_directories(g_macros_dir, ec);
    int idx = 1;
    fs::path p;
    while (fs::exists(p = fs::path(g_macros_dir) / ("macro_" + std::to_string(idx) + ".json"), ec)) ++idx;
    save_json(p, {p.filename().string(), "Macro " + std::to_string(idx), 0, 1, "recorded", 50, 25, std::move(steps)});
    std::printf("Macro: Saved %s\n", p.string().c_str());
    macro_reload_all();
    return true;
}


bool macro_cancel_recording() {
    {
        std::lock_guard<std::mutex> lk(g_mu);
        if (!g_recording.load()) return false;
        g_recording.store(false);
        g_rec_steps.clear();
        std::memset(g_key_down, 0, sizeof(g_key_down));
        g_active_name = "none";
    }
    if (g_led_cb) g_led_cb(false);
    std::printf("Macro: Recording canceled\n");
    return true;
}

bool macro_toggle_recording()
{
    return g_recording.load() ? macro_stop_recording() : macro_start_recording();
}

#ifndef _WIN32
static bool query_x11_numlock_on()
{
    const char* sudo_user = std::getenv("SUDO_USER");
    char cmd[256];
    if (sudo_user && sudo_user[0] != 0) {
        std::snprintf(
            cmd, sizeof(cmd),
            "DISPLAY=:0 XAUTHORITY=/home/%s/.Xauthority xset q 2>/dev/null",
            sudo_user
        );
    } else {
        std::snprintf(cmd, sizeof(cmd), "DISPLAY=:0 xset q 2>/dev/null");
    }
    FILE* fp = popen(cmd, "r");
    if (!fp) return g_numlock_on.load(std::memory_order_relaxed);
    char line[256];
    bool found = false;
    bool on = false;
    while (std::fgets(line, sizeof(line), fp)) {
        const char* pos = std::strstr(line, "Num Lock:");
        if (pos) {
            found = true;
            pos += 9;
            while (*pos == 32 || *pos == 9) ++pos;
            on = (std::strncmp(pos, "on", 2) == 0);
            break;
        }
    }
    pclose(fp);
    if (found) {
        g_numlock_on.store(on, std::memory_order_relaxed);
        return on;
    }
    return g_numlock_on.load(std::memory_order_relaxed);
}

static bool is_printable_trigger_code(uint16_t code)
{
    if ((code >= 2 && code <= 13) ||
        (code >= 16 && code <= 27) ||
        (code >= 30 && code <= 41) ||
        (code >= 43 && code <= 53) ||
        code == 55 || code == 57 ||
        code == 74 || code == 78 ||
        code == 98) {
        return true;
    }
    if (code >= 71 && code <= 83) {
        return query_x11_numlock_on();
    }
    return false;
}
#endif

static void play_worker(MacroProfile m, bool triggered_by_key)
{
    (void)triggered_by_key;
    g_playing.store(true);
    g_stop_play.store(false);
    {
        std::lock_guard<std::mutex> lk(g_mu);
        g_active_name = m.name;
    }

    bool held_keys[512]{};
    auto release_all_held = [&]() {
        for (uint16_t c = 0; c < 512; ++c) {
            if (held_keys[c]) {
                inject_key_event(c, false);
                held_keys[c] = false;
            }
        }
    };

    for (int r = 0; r < m.repeat && !g_stop_play.load() && !g_shutdown.load(); ++r) {
        for (size_t i = 0; i < m.steps.size() && !g_stop_play.load() && !g_shutdown.load(); ++i) {
            uint32_t d = (i == 0 && r == 0)
                ? m.start_delay_ms
                : (m.delay_mode == "fixed" ? m.fixed_delay_ms : m.steps[i].delay_ms);
            if (d > 0) {
                std::this_thread::sleep_for(std::chrono::milliseconds(d));
            }
#ifndef _WIN32
            if (i == 0 && r == 0 && triggered_by_key && !g_stop_play.load()) {
                if (d < 65) {
                    std::this_thread::sleep_for(std::chrono::milliseconds(65 - d));
                }
                if (is_printable_trigger_code(m.trigger_code) && !g_stop_play.load()) {
                    inject_key_event(14, true);
                    std::this_thread::sleep_for(std::chrono::milliseconds(12));
                    inject_key_event(14, false);
                    std::this_thread::sleep_for(std::chrono::milliseconds(15));
                }
            }
#endif
            if (!g_stop_play.load()) {
                uint16_t sc = m.steps[i].code;
                bool pr = m.steps[i].pressed;
                inject_key_event(sc, pr);
                if (sc < 512) held_keys[sc] = pr;
            }
        }
        release_all_held();
    }
    release_all_held();

    {
        std::lock_guard<std::mutex> lk(g_mu);
        g_active_name = "none";
    }
    g_playing.store(false);
}

static bool macro_play_internal(const std::string& name, bool triggered_by_key)
{
    if (g_recording.load()) {
        return false;
    }
    MacroProfile found;
    bool ok = false;
    {
        std::lock_guard<std::mutex> lk(g_mu);
        for (const auto& p : g_profiles) {
            if (p.name == name || p.filename == name) {
                found = p;
                ok = true;
                break;
            }
        }
    }
    if (!ok) {
        return false;
    }
    macro_stop_playback();
    g_play_thr = std::thread(play_worker, std::move(found), triggered_by_key);
    return true;
}

bool macro_play_by_name(const std::string& name)
{
    return macro_play_internal(name, false);
}

void macro_stop_playback()
{
    g_stop_play.store(true);
    if (g_play_thr.joinable()) {
        g_play_thr.join();
    }
    g_playing.store(false);
}

void macro_on_key_event(uint16_t code, bool pressed, bool is_f9_with_fn)
{
    if (is_f9_with_fn || code == 67 || code == 0x43) {
        return;
    }

    if (g_recording.load()) {
        std::lock_guard<std::mutex> lk(g_mu);
        if (!g_recording.load()) {
            return;
        }

        if (code < 512) {
            if (pressed && g_key_down[code]) {
                return;
            }
            if (!pressed && !g_key_down[code]) {
                return;
            }
            g_key_down[code] = pressed;
        }

        const auto now = std::chrono::steady_clock::now();
        const uint32_t d = g_rec_steps.empty()
            ? 0
            : static_cast<uint32_t>(
                std::chrono::duration_cast<std::chrono::milliseconds>(
                    now - g_last_time
                ).count()
            );

        g_last_time = now;
        g_rec_steps.push_back({code, pressed, d});
        return;
    }

    if (pressed && !g_playing.load() && code != 0) {
        std::string match;
        {
            std::lock_guard<std::mutex> lk(g_mu);
            for (const auto& p : g_profiles) {
                if (p.trigger_code != 0 && p.trigger_code == code) {
                    match = p.name;
                    break;
                }
            }
        }
        if (!match.empty()) {
            macro_play_internal(match, true);
        }
    }
}

std::string macro_get_status_line()
{
    std::lock_guard<std::mutex> lk(g_mu);
    if (g_recording.load()) {
        return "MACRO_STATUS recording " + std::to_string(g_rec_steps.size()) + " recording\n";
    }
    if (g_playing.load()) {
        return "MACRO_STATUS playing 0 " + g_active_name + "\n";
    }
    return "MACRO_STATUS idle " + std::to_string(g_profiles.size()) + " none\n";
}
