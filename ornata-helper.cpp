#include "usb.h"
#include "razer_report.h"
#include "themes/engine.h"
#include "themes/palette.h"
#include "themes/wow-combat.h"
#include "themes/lifecycle.h"
#include "helper/device.h"
#include "helper/signal_response.h"
#include "evdev.h"
#include "helper/macro.h"

#include <sys/types.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/stat.h>
#include <sys/ioctl.h>
#include <vector>
#ifndef _WIN32
#include <poll.h>
#include <dev/hid/hidraw.h>
#endif
#include <grp.h>

#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <fcntl.h>
#include <unistd.h>
#include <signal.h>
#include <string>
#include <sys/wait.h>
#include <thread>
#include <atomic>
#include <cmath>
#include <filesystem>

static constexpr const char* SOCKET_PATH =
    "/tmp/razer-ornata.sock";

static constexpr const char* RAINBOW_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-rainbow";

static constexpr const char* BLUE_WHITE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-blue-white";

static constexpr const char* OCEAN_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-ocean";

static constexpr const char* AURORA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-aurora";

static constexpr const char* FIRE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-fire";

static constexpr const char* PURPLE_MAGENTA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-purple-magenta";

static constexpr const char* SUNSET_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-sunset";

static constexpr const char* FOREST_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-forest";

static constexpr const char* ICE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-ice";

static constexpr const char* NEON_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-neon";

static constexpr const char* CYBERPUNK_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-cyberpunk";

static bool shutdown_requested = false;

static std::atomic<bool> typing_running{false};
static std::atomic<bool> typing_stop_requested{false};
static std::thread typing_thread;
static std::thread typing_lighting_thread;
static uint8_t typing_r = 255;
static uint8_t typing_g = 255;
static uint8_t typing_b = 255;
static std::string typing_mode = "+60";

static std::atomic<unsigned int> typing_flash_ms{100};
static uint8_t typing_idle_brightness = 51;
__attribute__((unused)) static const uint8_t _unused_typing_idle = typing_idle_brightness;
#include <chrono>
#include <condition_variable>
static std::mutex typing_wake_mu;
static std::condition_variable typing_wake_cv;
static std::atomic<bool> typing_flash{false};
static std::atomic<uint32_t> typing_press_seq{0};
static std::atomic<unsigned long long> typing_flash_deadline_ms{0};
static std::atomic<unsigned long long>
    typing_animation_start_ms{0};

static uint8_t typing_previous_brightness = 255;
static bool typing_previous_brightness_valid = false;

static unsigned long long typing_now_ms()
{
    using namespace std::chrono;
    return static_cast<unsigned long long>(
        duration_cast<milliseconds>(steady_clock::now().time_since_epoch()).count()
    );
}


static void typing_hue_shift(
    uint8_t r,
    uint8_t g,
    uint8_t b,
    double hue_shift,
    uint8_t& out_r,
    uint8_t& out_g,
    uint8_t& out_b
)
{
    const double red =
        static_cast<double>(r) / 255.0;

    const double green =
        static_cast<double>(g) / 255.0;

    const double blue =
        static_cast<double>(b) / 255.0;

    const double max_value =
        std::fmax(
            red,
            std::fmax(green, blue)
        );

    const double min_value =
        std::fmin(
            red,
            std::fmin(green, blue)
        );

    const double delta =
        max_value - min_value;

    double hue = 0.0;

    if (delta != 0.0) {
        if (max_value == red) {
            hue =
                60.0 *
                std::fmod(
                    (green - blue) / delta,
                    6.0
                );

        } else if (max_value == green) {
            hue =
                60.0 *
                (((blue - red) / delta) + 2.0);

        } else {
            hue =
                60.0 *
                (((red - green) / delta) + 4.0);
        }
    }

    if (hue < 0.0)
        hue += 360.0;

    hue += hue_shift;

    while (hue >= 360.0)
        hue -= 360.0;

    while (hue < 0.0)
        hue += 360.0;

    const double saturation =
        max_value == 0.0
            ? 0.0
            : delta / max_value;

    const double value = max_value;

    const double chroma =
        value * saturation;

    const double x =
        chroma *
        (
            1.0 -
            std::fabs(
                std::fmod(
                    hue / 60.0,
                    2.0
                ) - 1.0
            )
        );

    double red1 = 0.0;
    double green1 = 0.0;
    double blue1 = 0.0;

    if (hue < 60.0) {
        red1 = chroma;
        green1 = x;
    } else if (hue < 120.0) {
        red1 = x;
        green1 = chroma;
    } else if (hue < 180.0) {
        green1 = chroma;
        blue1 = x;
    } else if (hue < 240.0) {
        green1 = x;
        blue1 = chroma;
    } else if (hue < 300.0) {
        red1 = x;
        blue1 = chroma;
    } else {
        red1 = chroma;
        blue1 = x;
    }

    const double match =
        value - chroma;

    out_r = static_cast<uint8_t>(
        std::lround(
            (red1 + match) * 255.0
        )
    );

    out_g = static_cast<uint8_t>(
        std::lround(
            (green1 + match) * 255.0
        )
    );

    out_b = static_cast<uint8_t>(
        std::lround(
            (blue1 + match) * 255.0
        )
    );
}


static void typing_input_worker()
{
    const std::vector<std::string> paths =
        find_evdev_devices_by_name(
            "Razer Razer Ornata V3 X Keyboard"
        );

    if (paths.empty()) {
        std::fprintf(
            stderr,
            "Ornata typing input device not found\n"
        );

        typing_running = false;
        return;
    }

    std::vector<EvdevDevice> devices =
        open_evdev_devices(paths);

    if (devices.empty()) {
        std::fprintf(
            stderr,
            "Ornata typing input device could not be opened\n"
        );

        typing_running = false;
        return;
    }

    flush_evdev_devices(
        devices
    );

    std::printf(
        "Typing input candidates:"
    );

    for (const auto& device : devices) {
        std::printf(
            " %s",
            device.path.c_str()
        );
    }

    std::printf("\n");
    std::fflush(stdout);

    bool key_down_state[512]{};
    unsigned long long key_down_ms[512]{};

    while (!typing_stop_requested) {
        EvdevEvent event{};

        std::size_t device_index = 0;

        if (!wait_for_evdev_event(
                devices,
                event,
                device_index,
                50
            )) {
            continue;
        }

        if (event.type != 0x01) {
            continue;
        }
        const unsigned int kcode = static_cast<unsigned int>(event.code);
        const unsigned long long ev_now = typing_now_ms();
        if (event.value == 1) {
            if (kcode < 512) {
                key_down_state[kcode] = true;
                key_down_ms[kcode] = ev_now;
            }
        } else if (event.value == 0) {
            if (kcode < 512 && key_down_state[kcode]) {
                key_down_state[kcode] = false;
                if (ev_now >= key_down_ms[kcode] && (ev_now - key_down_ms[kcode]) < 220) {
                    continue;
                }
            }
        } else {
            continue;
        }

        const unsigned long long now =
            typing_now_ms();

        typing_animation_start_ms = now;

        const unsigned long long deadline =
            now +
            static_cast<unsigned long long>(
                typing_flash_ms
            );

        typing_flash_deadline_ms =
            deadline;

        typing_press_seq.fetch_add(1, std::memory_order_release);
        typing_flash = true;
        typing_wake_cv.notify_one();



        const EvdevDevice selected_device =
            devices[device_index];

        for (std::size_t i = 0;
             i < devices.size();
             ++i) {

            if (i != device_index)
                close(devices[i].fd);
        }

        devices.clear();
        devices.push_back(
            selected_device
        );
    }

    close_evdev_devices(devices);

    typing_running = false;

    std::printf(
        "Typing input listener stopped\n"
    );

    std::fflush(stdout);
}

static void typing_lighting_worker()
{
    bool flash_active = false;
    uint32_t seen_seq = typing_press_seq.load(std::memory_order_acquire);
    unsigned long long last_decay_ms = 0;
    unsigned long long dip_until_ms = 0;
    unsigned long long last_base_send_ms = 0;

    uint8_t cached_base_r = typing_r, cached_base_g = typing_g, cached_base_b = typing_b;
    std::string cached_mode = typing_mode;
    double cached_ratio = -1.0;
    uint8_t lut_r[33]{}, lut_g[33]{}, lut_b[33]{};

    auto rebuild_lut = [&](double idle_ratio) {
        cached_base_r = typing_r;
        cached_base_g = typing_g;
        cached_base_b = typing_b;
        cached_mode = typing_mode;
        cached_ratio = idle_ratio;
        double target_shift = 60.0;
        if (cached_mode == "-60") target_shift = -60.0;
        else if (cached_mode == "-30") target_shift = -30.0;
        else if (cached_mode == "+30") target_shift = 30.0;
        for (int i = 0; i <= 32; ++i) {
            const double t = static_cast<double>(i) / 32.0;
            const double scale = idle_ratio + (1.0 - idle_ratio) * t;
            uint8_t hr = cached_base_r, hg = cached_base_g, hb = cached_base_b;
            typing_hue_shift(cached_base_r, cached_base_g, cached_base_b, target_shift * t, hr, hg, hb);
            lut_r[i] = static_cast<uint8_t>(hr * scale + 0.5);
            lut_g[i] = static_cast<uint8_t>(hg * scale + 0.5);
            lut_b[i] = static_cast<uint8_t>(hb * scale + 0.5);
        }
    };

    while (!typing_stop_requested) {
        const auto cfg = ornata_signal::get_response_config(typing_flash_ms.load());
        if (cached_base_r != typing_r || cached_base_g != typing_g || cached_base_b != typing_b ||
            cached_mode != typing_mode || cached_ratio != cfg.idle_base_ratio) {
            rebuild_lut(cfg.idle_base_ratio);
            set_custom_frame(lut_r[0], lut_g[0], lut_b[0]);
        }

        const unsigned long long now = ornata_signal::now_ms();
        const uint32_t cur_seq = typing_press_seq.load(std::memory_order_acquire);
        const bool new_key = (cur_seq != seen_seq);

        if (new_key) {
            seen_seq = cur_seq;
            if (flash_active) {
                set_custom_frame(lut_r[0], lut_g[0], lut_b[0]);
                last_base_send_ms = ornata_signal::now_ms();
            }
            const unsigned long long since_base = ornata_signal::now_ms() - last_base_send_ms;
            if (last_base_send_ms != 0 && since_base < cfg.retrigger_dip_ms) {
                std::this_thread::sleep_for(std::chrono::milliseconds(cfg.retrigger_dip_ms - since_base));
            }
            set_custom_frame(lut_r[32], lut_g[32], lut_b[32]);
            dip_until_ms = 0;
            flash_active = true;
            last_decay_ms = ornata_signal::now_ms();
        } else if (dip_until_ms != 0) {
            if (now >= dip_until_ms) {
                set_custom_frame(lut_r[32], lut_g[32], lut_b[32]);
                dip_until_ms = 0;
                last_decay_ms = now;
            }
        } else if (flash_active && typing_flash.load()) {
            const unsigned long long start = typing_animation_start_ms.load();
            const unsigned long long elapsed = (now >= start) ? (now - start) : 0;

            if (elapsed >= cfg.hold_ms + cfg.decay_ms) {
                set_custom_frame(lut_r[0], lut_g[0], lut_b[0]);
                last_base_send_ms = ornata_signal::now_ms();
                typing_flash = false;
                flash_active = false;
                last_decay_ms = 0;
            } else if (elapsed > cfg.hold_ms && (now - last_decay_ms) >= cfg.decay_step_ms) {
                const double progress = static_cast<double>(elapsed - cfg.hold_ms) / static_cast<double>(cfg.decay_ms);
                const double pulse = std::sin((1.0 - (progress > 1.0 ? 1.0 : progress)) * (M_PI / 2.0));
                int idx = static_cast<int>(pulse * 32.0 + 0.5);
                if (idx < 0) idx = 0;
                if (idx > 32) idx = 32;
                set_custom_frame(lut_r[idx], lut_g[idx], lut_b[idx]);
                last_decay_ms = now;
            }
        } else if (flash_active && !typing_flash.load()) {
            set_custom_frame(lut_r[0], lut_g[0], lut_b[0]);
            flash_active = false;
            last_decay_ms = 0;
        }

        const unsigned int wait_ms = (dip_until_ms != 0) ? 2 : (flash_active ? cfg.active_poll_ms : cfg.idle_poll_ms);
        std::unique_lock<std::mutex> lk(typing_wake_mu);
        typing_wake_cv.wait_for(lk, std::chrono::milliseconds(wait_ms), [&] {
            return typing_stop_requested.load() || typing_press_seq.load(std::memory_order_acquire) != seen_seq;
        });
    }

    if (flash_active || typing_previous_brightness_valid) {
        set_brightness(typing_previous_brightness);
    }

    typing_flash = false;
}

static bool start_typing_listener()
{
    if (typing_running) {
        set_custom_frame(typing_r, typing_g, typing_b);
        return true;
    }

    uint8_t previous_brightness = 0;

    if (!get_brightness(previous_brightness)) {
        std::fprintf(
            stderr,
            "Typing brightness read failed\n"
        );
        return false;
    }

    typing_previous_brightness =
        previous_brightness;

    typing_previous_brightness_valid = true;

    typing_stop_requested = false;
    typing_flash = false;

    if (!set_custom_mode()) {
        typing_previous_brightness_valid = false;
        return false;
    }

    /* Keep current hardware brightness so Typing follows the Brightness slider at full level */

    set_custom_frame(typing_r, typing_g, typing_b);
    set_custom();

    typing_lighting_thread =
        std::thread(typing_lighting_worker);

    typing_thread = std::thread([] {
        typing_running = true;
        typing_input_worker();
    });

#ifdef _WIN32
    SetThreadPriority(typing_lighting_thread.native_handle(), THREAD_PRIORITY_HIGHEST);
    SetThreadPriority(typing_thread.native_handle(), THREAD_PRIORITY_HIGHEST);
#endif

    return true;
}

static void stop_typing_listener()
{
    typing_stop_requested = true;
    typing_flash = false;

    if (typing_thread.joinable())
        typing_thread.join();

    if (typing_lighting_thread.joinable())
        typing_lighting_thread.join();

    if (typing_previous_brightness_valid) {
        set_brightness(
            typing_previous_brightness
        );
    }

    typing_previous_brightness_valid = false;
    typing_running = false;
}

void stop_signal()
{
    stop_typing_listener();
}

static pid_t forest_pid = -1;
static pid_t ice_pid = -1;
static pid_t neon_pid = -1;
static pid_t cyberpunk_pid = -1;
static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
static pid_t ocean_pid = -1;
static pid_t aurora_pid = -1;
static pid_t fire_pid = -1;
static pid_t purple_magenta_pid = -1;
static pid_t sunset_pid = -1;

static void stop_ocean();
static void stop_aurora();
static void stop_fire();
static void stop_purple_magenta();
static void stop_sunset();
static void stop_forest();
static void stop_ice();
static void stop_neon();
static void stop_cyberpunk();

// ============================================================
// Custom Rainbow process
// ============================================================

static void stop_rainbow()
{
    if (rainbow_pid <= 0)
        return;

    if (kill(rainbow_pid, SIGTERM) == 0) {
        waitpid(rainbow_pid, nullptr, 0);
    }

    rainbow_pid = -1;
}

static void stop_blue_white()
{
    if (blue_white_pid <= 0)
        return;

    if (kill(blue_white_pid, SIGTERM) == 0) {
        waitpid(blue_white_pid, nullptr, 0);
    }

    blue_white_pid = -1;
}

static bool start_blue_white(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            BLUE_WHITE_PROGRAM,
            BLUE_WHITE_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    blue_white_pid = pid;

    return true;
}

static void stop_ocean()
{
    if (ocean_pid <= 0)
        return;

    if (kill(ocean_pid, SIGTERM) == 0) {
        waitpid(ocean_pid, nullptr, 0);
    }

    ocean_pid = -1;
}

static bool start_ocean(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            OCEAN_PROGRAM,
            OCEAN_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    ocean_pid = pid;

    return true;
}

static void stop_aurora()
{
    if (aurora_pid <= 0)
        return;

    if (kill(aurora_pid, SIGTERM) == 0) {
        waitpid(aurora_pid, nullptr, 0);
    }

    aurora_pid = -1;
}

static void stop_fire()
{
    if (fire_pid <= 0)
        return;

    if (kill(fire_pid, SIGTERM) == 0) {
        waitpid(fire_pid, nullptr, 0);
    }

    fire_pid = -1;
}

static bool start_fire(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            FIRE_PROGRAM,
            FIRE_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    fire_pid = pid;

    return true;
}

static void stop_purple_magenta()
{
    if (purple_magenta_pid <= 0)
        return;

    if (kill(purple_magenta_pid, SIGTERM) == 0) {
        waitpid(purple_magenta_pid, nullptr, 0);
    }

    purple_magenta_pid = -1;
}

static void stop_sunset()
{
    if (sunset_pid <= 0)
        return;

    if (kill(sunset_pid, SIGTERM) == 0) {
        waitpid(sunset_pid, nullptr, 0);
    }

    sunset_pid = -1;
}

static void stop_forest()
{
    if (forest_pid <= 0)
        return;

    if (kill(forest_pid, SIGTERM) == 0) {
        waitpid(forest_pid, nullptr, 0);
    }

    forest_pid = -1;
}

static void stop_ice()
{
    if (ice_pid <= 0)
        return;

    if (kill(ice_pid, SIGTERM) == 0) {
        waitpid(ice_pid, nullptr, 0);
    }

    ice_pid = -1;
}

static bool start_ice(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            ICE_PROGRAM,
            ICE_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    ice_pid = pid;

    return true;
}

static void stop_neon()
{
    if (neon_pid <= 0)
        return;

    if (kill(neon_pid, SIGTERM) == 0) {
        waitpid(neon_pid, nullptr, 0);
    }

    neon_pid = -1;
}

static bool start_neon(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            NEON_PROGRAM,
            NEON_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    neon_pid = pid;

    return true;
}

static void stop_cyberpunk()
{
    if (cyberpunk_pid <= 0)
        return;

    if (kill(cyberpunk_pid, SIGTERM) == 0) {
        waitpid(cyberpunk_pid, nullptr, 0);
    }

    cyberpunk_pid = -1;
}

static bool start_cyberpunk(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            CYBERPUNK_PROGRAM,
            CYBERPUNK_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    cyberpunk_pid = pid;

    return true;
}

static bool start_purple_magenta(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            PURPLE_MAGENTA_PROGRAM,
            PURPLE_MAGENTA_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    purple_magenta_pid = pid;

    return true;
}

static bool start_sunset(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            SUNSET_PROGRAM,
            SUNSET_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    sunset_pid = pid;

    return true;
}

static bool start_forest(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            FOREST_PROGRAM,
            FOREST_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    forest_pid = pid;

    return true;
}

static bool start_aurora(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            AURORA_PROGRAM,
            AURORA_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    aurora_pid = pid;

    return true;
}

static bool start_rainbow(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            RAINBOW_PROGRAM,
            RAINBOW_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    rainbow_pid = pid;

    return true;
}


// ============================================================
// Socket / command utilities
// ============================================================

static bool send_reply(int fd, const char* reply)
{
    size_t length = std::strlen(reply);

    return write(fd, reply, length) ==
           static_cast<ssize_t>(length);
}

static bool parse_hex(
    const char* text,
    uint8_t& value)
{
    char* end = nullptr;

    unsigned long number =
        std::strtoul(text, &end, 16);

    if (*text == '\0' ||
        *end != '\0' ||
        number > 0xff)
        return false;

    value = static_cast<uint8_t>(number);
    return true;
}

static bool parse_decimal(
    const char* text,
    uint8_t& value)
{
    char* end = nullptr;

    unsigned long number =
        std::strtoul(text, &end, 10);

    if (*text == '\0' ||
        *end != '\0' ||
        number > 255)
        return false;

    value = static_cast<uint8_t>(number);
    return true;
}

// ============================================================
// Command dispatch
// ============================================================

static void set_fn_hotkeys_enabled(bool en);

static void handle_command(
    int client_fd,
    char* command)
{
    char* saveptr = nullptr;

    char* operation =
        strtok_r(command, " \t\r\n", &saveptr);

    if (operation == nullptr) {
        send_reply(client_fd, "ERROR empty command\n");
        return;
    }

    if (std::strcmp(operation, "status") == 0) {
        send_reply(client_fd, "STATUS_OK\n");
        return;
    }

    if (std::strcmp(operation, "stop") == 0) {
        stop_all_effects();
        send_reply(client_fd, "STOP_OK\n");
        return;
    }

    if (std::strcmp(operation, "theme") == 0) {
        char* name =
            strtok_r(nullptr, " \t\r\n", &saveptr);
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (name == nullptr || speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing theme name or speed\n");
            return;
        }

        if (start_theme_effect(name, speed))
            send_reply(client_fd,
                "THEME_OK\n");
        else
            send_reply(client_fd,
                "ERROR theme failed\n");

        return;
    }
    
    if (std::strcmp(operation, "palette") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(
                client_fd,
                "ERROR missing palette speed\n");
            return;
        }

        const char* interpolation = "rgb";

        char* first_value =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (first_value == nullptr) {
            send_reply(
                client_fd,
                "ERROR missing palette colors\n");
            return;
        }

        if (std::strcmp(first_value, "rgb") == 0 ||
            std::strcmp(first_value, "hsv") == 0 ||
            std::strcmp(first_value, "hsl") == 0) {
            interpolation = first_value;
            first_value =
                strtok_r(nullptr, " \t\r\n", &saveptr);

            if (first_value == nullptr) {
                send_reply(
                    client_fd,
                    "ERROR missing palette colors\n");
                return;
            }
        }

        PaletteColor colors[10]{};

        unsigned int count = 0;

        while (count < 10) {
            char* value = first_value;
            first_value = nullptr;

            if (value == nullptr)
                value =
                    strtok_r(nullptr, " \t\r\n", &saveptr);

            if (value == nullptr)
                break;

            if (std::strlen(value) != 6) {
                send_reply(
                    client_fd,
                    "ERROR invalid palette color\n");
                return;
            }

            char* end = nullptr;

            unsigned long rgb =
                std::strtoul(value, &end, 16);

            if (end == value ||
                *end != '\0' ||
                rgb > 0xffffff) {
                send_reply(
                    client_fd,
                    "ERROR invalid palette color\n");
                return;
            }

            colors[count].r =
                static_cast<uint8_t>((rgb >> 16) & 0xff);

            colors[count].g =
                static_cast<uint8_t>((rgb >> 8) & 0xff);

            colors[count].b =
                static_cast<uint8_t>(rgb & 0xff);

            ++count;
        }

        if (count == 0) {
            send_reply(
                client_fd,
                "ERROR missing palette colors\n");
            return;
        }

        if (strtok_r(nullptr, " \t\r\n", &saveptr) != nullptr) {
            send_reply(
                client_fd,
                "ERROR too many palette colors\n");
            return;
        }

        stop_all_effects();

        if (start_palette(
                colors,
                count,
                speed,
                interpolation))
            send_reply(
                client_fd,
                "PALETTE_OK\n");
        else
            send_reply(
                client_fd,
                "ERROR palette failed\n");

        return;
    }
    
    if (std::strcmp(operation, "wow-combat") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(
                client_fd,
                "ERROR missing wow-combat speed\n");
            return;
        }

        PaletteColor colors[5]{};
        bool accent1_enabled = true;
        unsigned int accent1_duration = 80;

        bool accent2_enabled = true;
        unsigned int accent2_duration = 80;

        bool interpolation_enabled = true;
        unsigned int interpolation_duration = 400;

        for (unsigned int i = 0; i < 5; ++i) {
            char* value =
                strtok_r(nullptr, " \t\r\n", &saveptr);

            if (value == nullptr) {
                send_reply(
                    client_fd,
                    "ERROR missing wow-combat color\n");
                return;
            }

            if (std::strlen(value) != 6) {
                send_reply(
                    client_fd,
                    "ERROR invalid wow-combat color\n");
                return;
            }

            char* end = nullptr;

            unsigned long rgb =
                std::strtoul(value, &end, 16);

            if (end == value ||
                *end != '\0' ||
                rgb > 0xffffff) {
                send_reply(
                    client_fd,
                    "ERROR invalid wow-combat color\n");
                return;
            }

            colors[i].r =
                static_cast<uint8_t>((rgb >> 16) & 0xff);

            colors[i].g =
                static_cast<uint8_t>((rgb >> 8) & 0xff);

            colors[i].b =
                static_cast<uint8_t>(rgb & 0xff);
        }

         char* accent1_enabled_text =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (accent1_enabled_text != nullptr) {
            char* accent1_duration_text =
                strtok_r(nullptr, " \t\r\n", &saveptr);

            char* accent2_enabled_text =
                strtok_r(nullptr, " \t\r\n", &saveptr);

            char* accent2_duration_text =
                strtok_r(nullptr, " \t\r\n", &saveptr);

            if (accent1_duration_text == nullptr ||
                accent2_enabled_text == nullptr ||
                accent2_duration_text == nullptr) {
                send_reply(
                    client_fd,
                    "ERROR incomplete wow-combat accent settings\n");
                return;
            }

            char* end = nullptr;

            long enabled1 =
                std::strtol(
                    accent1_enabled_text,
                    &end,
                    10);

            if (end == accent1_enabled_text ||
                *end != '\0' ||
                (enabled1 != 0 && enabled1 != 1)) {
                send_reply(
                    client_fd,
                    "ERROR invalid wow-combat accent1 enabled\n");
                return;
            }

            end = nullptr;

            unsigned long duration1 =
                std::strtoul(
                    accent1_duration_text,
                    &end,
                    10);

            if (end == accent1_duration_text ||
                *end != '\0' ||
                duration1 < 50 ||
                duration1 > 300) {
                send_reply(
                    client_fd,
                    "ERROR invalid wow-combat accent1 duration\n");
                return;
            }

            end = nullptr;

            long enabled2 =
                std::strtol(
                    accent2_enabled_text,
                    &end,
                    10);

            if (end == accent2_enabled_text ||
                *end != '\0' ||
                (enabled2 != 0 && enabled2 != 1)) {
                send_reply(
                    client_fd,
                    "ERROR invalid wow-combat accent2 enabled\n");
                return;
            }

            end = nullptr;

            unsigned long duration2 =
                std::strtoul(
                    accent2_duration_text,
                    &end,
                    10);

            if (end == accent2_duration_text ||
                *end != '\0' ||
                duration2 < 50 ||
                duration2 > 300) {
                send_reply(
                    client_fd,
                    "ERROR invalid wow-combat accent2 duration\n");
                return;
            }

            accent1_enabled = enabled1 != 0;
            accent1_duration =
                static_cast<unsigned int>(duration1);

            accent2_enabled = enabled2 != 0;
            accent2_duration =
                static_cast<unsigned int>(duration2);

            char* interpolation_enabled_text =
                strtok_r(nullptr, " \t\r\n", &saveptr);

            if (interpolation_enabled_text != nullptr) {
                char* interpolation_duration_text =
                    strtok_r(nullptr, " \t\r\n", &saveptr);

                if (interpolation_duration_text == nullptr) {
                    send_reply(
                        client_fd,
                        "ERROR missing wow-combat interpolation duration\n");
                    return;
                }

                char* interpolation_end = nullptr;

                long interpolation_enabled_value =
                    std::strtol(
                        interpolation_enabled_text,
                        &interpolation_end,
                        10);

                if (interpolation_end == interpolation_enabled_text ||
                    *interpolation_end != '\0' ||
                    (interpolation_enabled_value != 0 &&
                     interpolation_enabled_value != 1)) {
                    send_reply(
                        client_fd,
                        "ERROR invalid wow-combat interpolation enabled\n");
                    return;
                }

                interpolation_end = nullptr;

                unsigned long interpolation_duration_value =
                    std::strtoul(
                        interpolation_duration_text,
                        &interpolation_end,
                        10);

                if (interpolation_end == interpolation_duration_text ||
                    *interpolation_end != '\0' ||
                    interpolation_duration_value < 100 ||
                    interpolation_duration_value > 1000) {
                    send_reply(
                        client_fd,
                        "ERROR invalid wow-combat interpolation duration\n");
                    return;
                }

                interpolation_enabled =
                    interpolation_enabled_value != 0;

                interpolation_duration =
                    static_cast<unsigned int>(
                        interpolation_duration_value);
            }

            if (strtok_r(nullptr, " \t\r\n", &saveptr) != nullptr) {
                send_reply(
                    client_fd,
                    "ERROR too many wow-combat arguments\n");
                return;
            }
        }

        WowCombatColors wow_colors{
            colors[0],
            colors[1],
            colors[2],
            colors[3],
            colors[4],
            accent1_enabled,
            accent1_duration,
            accent2_enabled,
            accent2_duration,
            interpolation_enabled,
            interpolation_duration
        };

        stop_all_effects();

        if (start_wow_combat(wow_colors, speed))
            send_reply(
                client_fd,
                "WOW_COMBAT_OK\n");
        else
            send_reply(
                client_fd,
                "ERROR wow-combat failed\n");

        return;
    }


    if (std::strcmp(operation, "typing-start") == 0) {
        char* mode =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        char* sr =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        char* sg =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        char* sb =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        char* sflash =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        char* sidle =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (mode == nullptr ||
            sr == nullptr ||
            sg == nullptr ||
            sb == nullptr ||
            sflash == nullptr ||
            sidle == nullptr) {
            send_reply(
                client_fd,
                "ERROR missing typing parameters\n"
            );
            return;
        }

        unsigned long r =
            std::strtoul(sr, nullptr, 16);

        unsigned long g =
            std::strtoul(sg, nullptr, 16);

        unsigned long b =
            std::strtoul(sb, nullptr, 16);

        unsigned long flash =
            std::strtoul(sflash, nullptr, 10);

        unsigned long idle =
            std::strtoul(sidle, nullptr, 10);

        if (r > 255 ||
            g > 255 ||
            b > 255 ||
            flash < 1 ||
            flash > 5000 ||
            idle > 255) {
            send_reply(
                client_fd,
                "ERROR invalid typing parameters\n"
            );
            return;
        }

        if (std::strcmp(mode, "-60") != 0 &&
            std::strcmp(mode, "-30") != 0 &&
            std::strcmp(mode, "+30") != 0 &&
            std::strcmp(mode, "+60") != 0) {
            send_reply(
                client_fd,
                "ERROR invalid typing mode\n"
            );
            return;
        }

        typing_mode = mode;

        typing_r = static_cast<uint8_t>(r);
        typing_g = static_cast<uint8_t>(g);
        typing_b = static_cast<uint8_t>(b);

        typing_flash_ms =
            static_cast<unsigned int>(flash);

        typing_idle_brightness =
            static_cast<uint8_t>(idle);

        if (!typing_running.load()) {
            stop_all_effects();
        }

        if (start_typing_listener())
            send_reply(client_fd, "TYPING_OK\n");
        else
            send_reply(
                client_fd,
                "ERROR typing start failed\n"
            );

        return;
    }

    if (std::strcmp(operation, "typing-speed") == 0) {
        char* sflash =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (sflash == nullptr) {
            send_reply(
                client_fd,
                "ERROR missing typing speed\n"
            );
            return;
        }

        unsigned long flash =
            std::strtoul(sflash, nullptr, 10);

        if (flash < 1 ||
            flash > 5000) {
            send_reply(
                client_fd,
                "ERROR invalid typing speed\n"
            );
            return;
        }

        if (!typing_running.load()) {
            send_reply(
                client_fd,
                "ERROR typing is not running\n"
            );
            return;
        }

        typing_flash_ms =
            static_cast<unsigned int>(flash);

        send_reply(
            client_fd,
            "TYPING_SPEED_OK\n"
        );
        return;
    }

    if (std::strcmp(operation, "typing-stop") == 0) {
        stop_typing_listener();

        send_reply(client_fd, "TYPING_STOP_OK\n");
        return;
    }

    if (std::strcmp(operation, "fn-hotkeys") == 0) { char* st = strtok_r(nullptr, " \t\r\n", &saveptr); if (!st || (std::strcmp(st, "on") != 0 && std::strcmp(st, "off") != 0)) { send_reply(client_fd, "ERROR invalid fn-hotkeys state\n"); return; } set_fn_hotkeys_enabled(std::strcmp(st, "on") == 0); send_reply(client_fd, "FN_HOTKEYS_OK\n"); return; }

    if (std::strcmp(operation, "shutdown") == 0) {
        stop_all_effects();
        send_reply(client_fd, "SHUTDOWN_OK\n");
        shutdown_requested = true;
        return;
    }

    if (std::strcmp(operation, "color") == 0) {
        char* sr =
            strtok_r(nullptr, " \t\r\n", &saveptr);
        char* sg =
            strtok_r(nullptr, " \t\r\n", &saveptr);
        char* sb =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        uint8_t r;
        uint8_t g;
        uint8_t b;

        if (sr == nullptr ||
            sg == nullptr ||
            sb == nullptr ||
            !parse_hex(sr, r) ||
            !parse_hex(sg, g) ||
            !parse_hex(sb, b)) {
            send_reply(client_fd,
                "ERROR invalid color\n");
            return;
        }

        if (set_color(r, g, b))
            send_reply(client_fd, "COLOR_OK\n");
        else
            send_reply(client_fd, "ERROR color failed\n");

        return;
    }

    if (std::strcmp(operation, "custom-mode") == 0) {
        if (!typing_running.load()) {
            stop_all_effects();
        }
        if (set_custom_mode())
            send_reply(client_fd, "CUSTOM_MODE_OK\n");
        else
            send_reply(client_fd, "ERROR custom mode failed\n");
        return;
    }

    if (std::strcmp(operation, "custom-frame") == 0) {
        char* sr = strtok_r(nullptr, " \t\r\n", &saveptr);
        char* sg = strtok_r(nullptr, " \t\r\n", &saveptr);
        char* sb = strtok_r(nullptr, " \t\r\n", &saveptr);

        if (sr == nullptr || sg == nullptr || sb == nullptr) {
            send_reply(client_fd, "ERROR invalid color\n");
            return;
        }

        unsigned long r = std::strtoul(sr, nullptr, 16);
        unsigned long g = std::strtoul(sg, nullptr, 16);
        unsigned long b = std::strtoul(sb, nullptr, 16);

        if (r > 255 ||
        g > 255 ||
        b > 255) {
            send_reply(client_fd, "ERROR invalid color\n");
            return;
        }

        if (set_custom_frame(
                static_cast<uint8_t>(r),
                static_cast<uint8_t>(g),
                static_cast<uint8_t>(b))) {
            send_reply(client_fd, "CUSTOM_FRAME_OK\n");
        } else {
            send_reply(client_fd, "ERROR custom frame failed\n");
        }

        return;
    }

    if (std::strcmp(operation, "set-custom") == 0) {
        if (set_custom())
            send_reply(client_fd, "SET_CUSTOM_OK\n");
        else
            send_reply(client_fd, "ERROR set custom failed\n");
        return;
    }


    if (std::strcmp(operation, "rainbow") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing rainbow speed\n");
            return;
        }

            if (start_theme_effect("Rainbow", speed))
                send_reply(client_fd,
                    "RAINBOW_OK\n");
            else
                send_reply(client_fd,
                    "ERROR rainbow failed\n");

            return;
    }

    if (std::strcmp(operation, "blue-white") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing blue-white speed\n");
            return;
        }

        if (start_theme_effect("Blue-White", speed))
            send_reply(client_fd,
                "BLUE_WHITE_OK\n");
        else
            send_reply(client_fd,
                "ERROR blue-white failed\n");

        return;
    }

    if (std::strcmp(operation, "rainbow-stop") == 0) {
        stop_rainbow();

        send_reply(client_fd,
            "RAINBOW_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "blue-white-stop") == 0) {
        stop_blue_white();

        send_reply(client_fd,
            "BLUE_WHITE_STOP_OK\n");

        return;
    }


    if (std::strcmp(operation, "ocean") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing ocean speed\n");
            return;
        }

        if (start_theme_effect("Ocean", speed))
            send_reply(client_fd,
                "OCEAN_OK\n");
        else
            send_reply(client_fd,
                "ERROR ocean failed\n");

        return;
    }

    if (std::strcmp(operation, "ocean-stop") == 0) {
        stop_ocean();

        send_reply(client_fd,
            "OCEAN_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "aurora") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing aurora speed\n");
            return;
        }

        if (start_theme_effect("Aurora", speed))
            send_reply(client_fd,
                "AURORA_OK\n");
        else
            send_reply(client_fd,
                "ERROR aurora failed\n");

        return;
    }

    if (std::strcmp(operation, "aurora-stop") == 0) {
        stop_aurora();

        send_reply(client_fd,
            "AURORA_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "fire") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing fire speed\n");
            return;
        }

        if (start_theme_effect("Fire", speed))
            send_reply(client_fd,
                "FIRE_OK\n");
        else
            send_reply(client_fd,
                "ERROR fire failed\n");

        return;
    }

    if (std::strcmp(operation, "fire-stop") == 0) {
        stop_fire();

        send_reply(client_fd,
            "FIRE_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "purple-magenta") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing purple-magenta speed\n");
            return;
        }

        if (start_purple_magenta(speed))
            send_reply(client_fd,
                "PURPLE_MAGENTA_OK\n");
        else
            send_reply(client_fd,
                "ERROR purple-magenta failed\n");

        return;
    }

    if (std::strcmp(operation, "purple-magenta-stop") == 0) {
        stop_purple_magenta();

        send_reply(client_fd,
            "PURPLE_MAGENTA_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "forest") == 0) {
    char* speed =
        strtok_r(nullptr, " \t\r\n", &saveptr);

    if (speed == nullptr) {
        send_reply(client_fd,
            "ERROR missing forest speed\n");
        return;
    }

    if (start_forest(speed))
        send_reply(client_fd,
            "FOREST_OK\n");
    else
        send_reply(client_fd,
            "ERROR forest failed\n");

    return;
    }

    if (std::strcmp(operation, "forest-stop") == 0) {
        stop_forest();

        send_reply(client_fd,
            "FOREST_STOP_OK\n");

       return;
    }


    if (std::strcmp(operation, "ice") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing ice speed\n");
            return;
        }

        if (start_ice(speed))
            send_reply(client_fd,
                "ICE_OK\n");
        else
            send_reply(client_fd,
                "ERROR ice failed\n");

        return;
    }

    if (std::strcmp(operation, "ice-stop") == 0) {
        stop_ice();

        send_reply(client_fd,
            "ICE_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "neon") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing neon speed\n");
            return;
        }

        if (start_neon(speed))
            send_reply(client_fd,
                "NEON_OK\n");
        else
            send_reply(client_fd,
                "ERROR neon failed\n");

        return;
    }

    if (std::strcmp(operation, "neon-stop") == 0) {
        stop_neon();

        send_reply(client_fd,
            "NEON_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "cyberpunk") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing cyberpunk speed\n");
            return;
        }

        if (start_cyberpunk(speed))
            send_reply(client_fd,
                "CYBERPUNK_OK\n");
        else
            send_reply(client_fd,
                "ERROR cyberpunk failed\n");

        return;
    }

    if (std::strcmp(operation, "cyberpunk-stop") == 0) {
        stop_cyberpunk();

        send_reply(client_fd,
            "CYBERPUNK_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "sunset") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing sunset speed\n");
            return;
        }

        if (start_sunset(speed))
            send_reply(client_fd,
                "SUNSET_OK\n");
        else
            send_reply(client_fd,
                "ERROR sunset failed\n");

        return;
    }

    if (std::strcmp(operation, "sunset-stop") == 0) {
        stop_sunset();

        send_reply(client_fd,
            "SUNSET_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "brightness") == 0) {
        char* value_text =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        uint8_t value;

        if (value_text == nullptr ||
            !parse_decimal(value_text, value)) {
            send_reply(client_fd,
                "ERROR invalid brightness\n");
            return;
        }

        if (typing_running)
            typing_idle_brightness = value;

        if (set_brightness(value))
            send_reply(client_fd, "BRIGHTNESS_OK\n");
        else
            send_reply(client_fd,
                "ERROR brightness failed\n");

        return;
    }

    if (std::strcmp(operation, "get-brightness") == 0) {
        uint8_t value = 0;

        if (get_brightness(value)) {
            char reply[64];
            std::snprintf(
                reply,
                sizeof(reply),
                "BRIGHTNESS %u\n",
                static_cast<unsigned int>(value));
            send_reply(client_fd, reply);
        } else {
            send_reply(client_fd,
                "ERROR brightness read failed\n");
        }

        return;
    }

if (std::strcmp(operation, "get-game-led") == 0) {
    bool on = false;

    if (get_game_led(on)) {
        char reply[64];
        std::snprintf(
            reply,
            sizeof(reply),
            "GAME_LED %d\n",
            on ? 1 : 0
        );
        send_reply(client_fd, reply);
    } else {
        send_reply(
            client_fd,
            "GAME_LED 0\n"
        );
    }

    return;
}

if (std::strcmp(operation, "get-rgb") == 0) {
    uint8_t red = 0;
    uint8_t green = 0;
    uint8_t blue = 0;

    if (get_rgb(red, green, blue)) {
        char reply[64];

        std::snprintf(
            reply,
            sizeof(reply),
            "RGB %02x %02x %02x\n",
            red,
            green,
            blue
        );

        send_reply(client_fd, reply);
    } else {
        send_reply(
            client_fd,
            "ERROR rgb read failed\n"
        );
    }

    return;
}

if (std::strcmp(operation, "backlight") == 0) {
    char* state = strtok_r(nullptr, " \t\r\n", &saveptr);

    if (state == nullptr) {
        send_reply(client_fd, "ERROR missing backlight state\n");
        return;
    }

    bool on = std::strcmp(state, "on") == 0;

    if (set_backlight(on))
        send_reply(client_fd, "BACKLIGHT_OK\n");
    else
        send_reply(client_fd, "ERROR backlight failed\n");

    return;
}


if (std::strcmp(operation, "game-led") == 0) {
    char* state = strtok_r(nullptr, " \t\r\n", &saveptr);

    if (state == nullptr) {
        send_reply(client_fd, "ERROR missing game-led state\n");
        return;
    }

    bool on = std::strcmp(state, "on") == 0;

    if (set_game_led(on))
        send_reply(client_fd, "GAME_LED_OK\n");
    else
        send_reply(client_fd, "ERROR game-led failed\n");

    return;
}

    if (std::strcmp(operation, "effect") == 0) {
        char* effect =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (effect == nullptr) {
            send_reply(client_fd,
                "ERROR missing effect\n");
            return;
        }

        uint8_t effect_id;

    if (std::strcmp(effect, "none") == 0)
        effect_id = 0x00;
    else if (std::strcmp(effect, "static") == 0)
        effect_id = 0x01;
    else if (std::strcmp(effect, "spectrum") == 0)
        effect_id = 0x03;
    else if (std::strcmp(effect, "breathing") == 0)
    effect_id = 0x02;

        else {
            send_reply(client_fd,
                "ERROR unknown effect\n");
            return;
        }

                uint8_t r = 0;
        uint8_t g = 0;
        uint8_t b = 0;

        if (effect_id == 0x01) {
            char* sr = strtok_r(nullptr, " \t\r\n", &saveptr);
            char* sg = strtok_r(nullptr, " \t\r\n", &saveptr);
            char* sb = strtok_r(nullptr, " \t\r\n", &saveptr);

            if (sr == nullptr ||
                sg == nullptr ||
                sb == nullptr ||
                !parse_hex(sr, r) ||
                !parse_hex(sg, g) ||
                !parse_hex(sb, b)) {
                send_reply(client_fd,
                    "ERROR invalid color\n");
                return;
            }
        }

        if (set_effect(effect_id, r, g, b))
            send_reply(client_fd, "EFFECT_OK\n");
        else
            send_reply(client_fd,
                "ERROR effect failed\n");

        return;
    }

    if (std::strcmp(operation, "macro-record-start") == 0) {
        macro_start_recording();
        send_reply(client_fd, "MACRO_RECORD_START_OK\n");
        return;
    }

    if (std::strcmp(operation, "macro-record-stop") == 0) {
        macro_stop_recording();
        send_reply(client_fd, "MACRO_RECORD_STOP_OK\n");
        return;
    }

    if (std::strcmp(operation, "macro-stop") == 0) {
        macro_stop_playback();
        send_reply(client_fd, "MACRO_STOP_OK\n");
        return;
    }

    if (std::strcmp(operation, "macro-reload") == 0) {
        macro_reload_all();
        send_reply(client_fd, "MACRO_RELOAD_OK\n");
        return;
    }

    if (std::strcmp(operation, "macro-status") == 0) {
        send_reply(client_fd, macro_get_status_line().c_str());
        return;
    }

    if (std::strcmp(operation, "macro-play") == 0) {
        char* macro_name = strtok_r(nullptr, "\r\n", &saveptr);
        if (macro_name == nullptr || *macro_name == '\0') {
            send_reply(client_fd, "ERROR missing macro name\n");
            return;
        }
        if (macro_play_by_name(macro_name))
            send_reply(client_fd, "MACRO_PLAY_OK\n");
        else
            send_reply(client_fd, "ERROR macro not found\n");
        return;
    }

    send_reply(client_fd, "ERROR unknown command\n");
}

// ============================================================
// Unix socket server
// ============================================================

#ifndef _WIN32
static std::atomic<bool> fn_listener_stop{false};
static std::atomic<bool> fn_hotkeys_enabled{false};
static std::thread fn_thread;
static std::mutex fn_thread_mtx;

static void fn_hotkey_listener()
{
    std::vector<int> fds;
    for (int i = 0; i < 32; ++i) {
        char path[32];
        std::snprintf(path, sizeof(path), "/dev/hidraw%d", i);
        int fd = open(path, O_RDONLY | O_NONBLOCK);
        if (fd < 0)
            continue;
        char name[256] = {};
        if (ioctl(fd, HIDIOCGRAWNAME(sizeof(name)), name) >= 0 &&
            std::strstr(name, "Ornata V3 X") != nullptr) {
            fds.push_back(fd);
        } else {
            close(fd);
        }
    }

    if (fds.empty()) {
        std::fprintf(stderr, "Fn hotkey listener: no Ornata V3 X /dev/hidraw* devices found\n");
        return;
    }

    std::printf("Fn hotkey listener active on %zu Ornata hidraw interface(s)\n", fds.size());
    std::fflush(stdout);

    bool fn_down = false;
    bool prev_f1 = false, prev_f2 = false, prev_f3 = false;
    bool prev_f5 = false, prev_f6 = false, prev_f7 = false;
    bool prev_f8 = false;
    bool prev_f9 = false;
    bool prev_f10 = false;
    bool prev_f11 = false;
    bool prev_f12 = false;
    bool bl_state = true;

    std::vector<struct pollfd> pfds(fds.size());
    for (size_t i = 0; i < fds.size(); ++i) {
        pfds[i].fd = fds[i];
        pfds[i].events = POLLIN;
    }

    while (!fn_listener_stop.load()) {
        int ret = poll(pfds.data(), pfds.size(), 200);
        if (ret <= 0)
            continue;

        for (size_t i = 0; i < pfds.size(); ++i) {
            if (!(pfds[i].revents & POLLIN))
                continue;
            uint8_t buf[64] = {};
            ssize_t n = read(pfds[i].fd, buf, sizeof(buf));
            if (n < 3)
                continue;

            if (buf[0] == 0x04) {
                fn_down = (buf[1] != 0x00);
            } else if (buf[0] == 0x01) {
                bool f1_now = false, f2_now = false, f3_now = false;
                bool f5_now = false, f6_now = false, f7_now = false;
                bool f8_now = false;
                bool f9_now = false;
                bool f10_now = false;
                bool f11_now = false;
                bool f12_now = false;
                for (ssize_t k = 2; k < n && k < 8; ++k) {
                    if (buf[k] == 0x3A) f1_now = true;
                    if (buf[k] == 0x3B) f2_now = true;
                    if (buf[k] == 0x3C) f3_now = true;
                    if (buf[k] == 0x3E) f5_now = true;
                    if (buf[k] == 0x3F) f6_now = true;
                    if (buf[k] == 0x40) f7_now = true;
                    if (buf[k] == 0x41) f8_now = true;
                    if (buf[k] == 0x42) f9_now = true;
                    if (buf[k] == 0x43) f10_now = true;
                    if (buf[k] == 0x44) f11_now = true;
                    if (buf[k] == 0x45) f12_now = true;
                }
                auto tap_media = [](uint16_t code) {
                    if (init_key_injector()) {
                        inject_key_event(code, true);
                        inject_key_event(code, false);
                    }
                };
                if (fn_down && f1_now && !prev_f1) tap_media(113);
                if (fn_down && f2_now && !prev_f2) tap_media(114);
                if (fn_down && f3_now && !prev_f3) tap_media(115);
                if (fn_down && f5_now && !prev_f5) tap_media(165);
                if (fn_down && f6_now && !prev_f6) tap_media(164);
                if (fn_down && f7_now && !prev_f7) tap_media(163);
                if (fn_down && f8_now && !prev_f8) {
                    bl_state = !bl_state;
                    if (set_backlight(bl_state)) {
                        std::printf("Fn+F8: Backlight %s\n", bl_state ? "ON" : "OFF");
                        std::fflush(stdout);
                    }
                }
                if (fn_down && f9_now && !prev_f9) {
                    macro_toggle_recording();
                }
                if (fn_down && f10_now && !prev_f10) {
                    bool cur = false;
                    get_game_led(cur);
                    bool next = !cur;
                    if (set_game_led(next)) {
                        std::printf("Fn+F10: Game Mode LED %s\n", next ? "ON" : "OFF");
                        std::fflush(stdout);
                    }
                }
                if (fn_down && ((f11_now && !prev_f11) || (f12_now && !prev_f12))) {
                    const int delta = (f12_now && !prev_f12) ? 26 : -26;
                    uint8_t cur = 128;
                    get_brightness(cur);
                    int nxt = static_cast<int>(cur) + delta;
                    if (nxt < 0) nxt = 0;
                    if (nxt > 255) nxt = 255;
                    if (set_brightness(static_cast<uint8_t>(nxt))) {
                        std::printf("Fn+%s: Brightness %d\n", delta > 0 ? "F12" : "F11", nxt);
                        std::fflush(stdout);
                    }
                }
                prev_f1 = f1_now; prev_f2 = f2_now; prev_f3 = f3_now;
                prev_f5 = f5_now; prev_f6 = f6_now; prev_f7 = f7_now;
                prev_f8 = f8_now;
                prev_f9 = f9_now;
                prev_f10 = f10_now;
                prev_f11 = f11_now;
                prev_f12 = f12_now;
            }
        }
    }

    for (int fd : fds)
        close(fd);
}
static void set_fn_hotkeys_enabled(bool en) { std::lock_guard<std::mutex> lk(fn_thread_mtx); if (en && !fn_hotkeys_enabled.exchange(true)) { fn_listener_stop.store(false); fn_thread = std::thread(fn_hotkey_listener); } else if (!en && fn_hotkeys_enabled.exchange(false)) { fn_listener_stop.store(true); if (fn_thread.joinable()) fn_thread.join(); std::printf("Fn hotkey listener stopped\n"); std::fflush(stdout); } }
#else
static void set_fn_hotkeys_enabled(bool en) { win32_set_fn_hotkeys_enabled(en); }
#endif
int main(int argc, char** argv)
{
#ifdef _WIN32
    SetPriorityClass(GetCurrentProcess(), HIGH_PRIORITY_CLASS);
    if (HMODULE winmm = LoadLibraryA("winmm.dll")) {
        using TimeBeginPeriodFn = unsigned int (__stdcall *)(unsigned int);
        if (auto fn = reinterpret_cast<TimeBeginPeriodFn>(GetProcAddress(winmm, "timeBeginPeriod"))) {
            fn(1);
        }
    }
#endif
    int lock_fd = open(
        "/var/run/razer-ornata-helper.lock",
        O_CREAT | O_RDWR,
        0600
    );

    if (lock_fd < 0) {
        std::perror("Cannot open helper lock file");
        return 1;
    }

    if (flock(lock_fd, LOCK_EX | LOCK_NB) < 0) {
        if (errno == EWOULDBLOCK || errno == EAGAIN) {
            std::fprintf(
                stderr,
                "Razer Ornata helper is already running\n"
            );
        } else {
            std::perror("Cannot acquire helper lock");
        }

        close(lock_fd);
        return 1;
    }

    if (!detect_ornata())
        return 1;

    std::string macros_dir = "macros";
    if (argc > 0 && argv[0] != nullptr) {
        std::error_code ec;
        std::filesystem::path exe_path =
            std::filesystem::weakly_canonical(argv[0], ec);
        if (!ec && exe_path.has_parent_path()) {
            macros_dir = (exe_path.parent_path() / "macros").string();
        }
    }

    macro_init(set_macro_led, macros_dir);

    std::printf("Fn hotkey listener: OFF by default (recommended)\n"); std::fflush(stdout);

    int server_fd =
        socket(AF_UNIX, SOCK_STREAM, 0);

    if (server_fd < 0) {
        std::perror("socket");
        return 1;
    }

    struct sockaddr_un address {};

    address.sun_family = AF_UNIX;

    std::strncpy(
        address.sun_path,
        SOCKET_PATH,
        sizeof(address.sun_path) - 1);

    unlink(SOCKET_PATH);

        if (bind(
            server_fd,
            reinterpret_cast<struct sockaddr*>(&address),
            sizeof(address)) < 0) {

        if (errno == EADDRINUSE) {
            std::fprintf(
                stderr,
                "Razer Ornata helper is already running\n");
        } else {
            std::perror("bind");
        }

        close(server_fd);
        return 1;
    }

    if (listen(server_fd, 5) < 0) {
        std::perror("listen");
        close(server_fd);
        unlink(SOCKET_PATH);
        return 1;
    }

    struct group *razer_group = getgrnam("razer");

    if (razer_group == nullptr) {
        std::perror("getgrnam");
        close(server_fd);
        unlink(SOCKET_PATH);
        return 1;
    }

    if (chown(SOCKET_PATH, 0, razer_group->gr_gid) < 0) {
        std::perror("chown");
        close(server_fd);
        unlink(SOCKET_PATH);
        return 1;
    }

    if (chmod(SOCKET_PATH, 0660) < 0) {
        std::perror("chmod");
        close(server_fd);
        unlink(SOCKET_PATH);
        return 1;
    }

    std::printf(
        "Razer Ornata helper ready\n"
        "Socket: %s\n",
        SOCKET_PATH);

    while (true) {
        int client_fd =
            accept(server_fd, nullptr, nullptr);

        if (client_fd < 0) {
            if (errno == EINTR)
                continue;

            std::perror("accept");
            break;
        }

        std::printf("Client connected\n");
        std::fflush(stdout);

        char buffer[256];

        ssize_t count =
            read(client_fd,
                 buffer,
                 sizeof(buffer) - 1);

        std::printf(
            "read() returned: %zd\n",
            count);
        std::fflush(stdout);

	if (count > 0) {
		buffer[count] = '\0';

		std::printf(
			"Received command: [%s]\n",
			buffer);
		std::fflush(stdout);

		handle_command(client_fd, buffer);
	}

    close(client_fd);

    if (shutdown_requested)
        break;
    }

    set_fn_hotkeys_enabled(false);

    macro_shutdown();

    close(server_fd);
    unlink(SOCKET_PATH);

    return 0;
}
