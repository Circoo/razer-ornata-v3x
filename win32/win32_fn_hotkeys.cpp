#include "win32_fn_hotkeys.h"
#include "helper/macro.h"
#include "helper/device.h"
#include "razer_report.h"
#include <windows.h>
#include <hidsdi.h>
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <mutex>
#include <thread>

static std::mutex g_fn_mu;
static std::vector<std::string> g_mi00_paths, g_fn_hid_paths, g_mi02_paths;
static uint8_t g_kbd_led_mask = 0x01;
static std::atomic<bool> g_fn_hotkeys_enabled{false}, g_fn_down{false}, g_game_led_on{false}, g_macro_led_on{false}, g_need_dm_reassert{false}, g_listener_active{false};
static bool g_swallowed_fn_vk[256]{};

void win32_set_razer_led_direct(uint8_t led_id, bool on) {
    if (led_id >= 1 && led_id <= 3) {
        uint8_t bit = static_cast<uint8_t>(1 << (led_id - 1));
        if (on) g_kbd_led_mask |= bit; else g_kbd_led_mask &= ~bit;
        uint8_t out[2] = { 0x00, g_kbd_led_mask };
        std::vector<std::string> paths; { std::lock_guard<std::mutex> lk(g_fn_mu); paths = g_mi00_paths; }
        for (const auto& p : paths) {
            HANDLE h = CreateFileA(p.c_str(), GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr);
            if (h == INVALID_HANDLE_VALUE) h = CreateFileA(p.c_str(), 0, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr);
            if (h != INVALID_HANDLE_VALUE) { DWORD w = 0; WriteFile(h, out, 2, &w, nullptr); HidD_SetOutputReport(h, out, 2); CloseHandle(h); }
        }
        return;
    }
    RazerReport rep{}; rep.transaction = 0x1f; rep.data_size = 0x03; rep.command_class = 0x03;
    rep.arguments[0] = 0x01; rep.arguments[1] = led_id; rep.arguments[2] = on ? 0x01 : 0x00;
    razer_send_report(0, rep, 0x0002);
}

static void set_driver_mode(bool on) {
    RazerReport dm{}; dm.transaction = 0x1f; dm.data_size = 0x02; dm.command_id = 0x04; dm.arguments[0] = on ? 0x03 : 0x00;
    if (razer_send_report(0, dm, 0x0002)) { Sleep(3); RazerReport resp{}; razer_get_report(0, resp, 0x0002); }
}

static void win32_release_stuck_keys() {
    for (int wait = 0; wait < 20; ++wait) {
        bool any_down = false;
        for (int vk = 0x08; vk <= 0xFE; ++vk) {
            if (vk == VK_LBUTTON || vk == VK_RBUTTON || vk == VK_MBUTTON || vk == VK_XBUTTON1 || vk == VK_XBUTTON2) continue;
            if ((GetAsyncKeyState(vk) & 0x8000) != 0) { any_down = true; break; }
        }
        if (!any_down) break;
        Sleep(20);
    }
}

static void win32_flush_keyups_after_dm_reset() {
    std::vector<INPUT> ups;
    for (int vk = 0x08; vk <= 0xFE; ++vk) {
        if (vk == VK_LBUTTON || vk == VK_RBUTTON || vk == VK_MBUTTON || vk == VK_XBUTTON1 || vk == VK_XBUTTON2) continue;
        if ((GetAsyncKeyState(vk) & 0x8000) != 0) {
            INPUT in{};
            in.type = INPUT_KEYBOARD;
            in.ki.wVk = static_cast<WORD>(vk);
            in.ki.wScan = static_cast<WORD>(MapVirtualKeyW(vk, MAPVK_VK_TO_VSC));
            in.ki.dwFlags = KEYEVENTF_KEYUP;
            ups.push_back(in);
        }
    }
    if (!ups.empty()) SendInput(static_cast<UINT>(ups.size()), ups.data(), sizeof(INPUT));
}

void win32_sync_fn_hotkey_state(bool force_reassert) {
    bool want = g_fn_hotkeys_enabled.load(), act = g_listener_active.load();
    if (want) {
        if (!act || force_reassert) { set_driver_mode(true); win32_set_razer_led_direct(0x08, g_game_led_on.load()); win32_set_razer_led_direct(0x07, g_macro_led_on.load()); }
    } else {
        if (act || force_reassert) { g_game_led_on.store(false); g_macro_led_on.store(false); win32_release_stuck_keys(); set_driver_mode(false); win32_flush_keyups_after_dm_reset(); }
        if (!g_macro_led_on.load()) win32_set_razer_led_direct(0x07, false);
        if (!g_game_led_on.load()) win32_set_razer_led_direct(0x08, false);
    }
}

void win32_fn_set_device_paths(const std::vector<std::string>& m0, const std::vector<std::string>& fn, const std::vector<std::string>& m2) {
    std::lock_guard<std::mutex> lk(g_fn_mu); g_mi00_paths = m0; g_fn_hid_paths = fn; g_mi02_paths = m2;
}
void win32_set_fn_hotkeys_enabled(bool en) {
    if (!en) { macro_cancel_recording(); macro_stop_playback(); g_game_led_on.store(false); g_macro_led_on.store(false); }
    if (g_fn_hotkeys_enabled.exchange(en) != en) { std::printf("Fn hotkey listener %s\n", en ? "enabled" : "disabled (recommended)"); std::fflush(stdout); }
}
void win32_fn_on_report_sent(uint8_t cls, uint8_t id, const uint8_t* args) {
    if (cls == 0x03 && id == 0x00 && args[0] == 0x01) { if (args[1] == 0x07) g_macro_led_on.store(args[2] != 0); else if (args[1] == 0x08) g_game_led_on.store(args[2] != 0); }
    else if (cls == 0x0f && g_fn_hotkeys_enabled.load()) g_need_dm_reassert.store(true);
}
static inline LRESULT swallow_down(DWORD vk) { if (vk < 256) g_swallowed_fn_vk[vk] = true; return 1; }

static LRESULT CALLBACK fn_combo_kb_proc(int code, WPARAM wp, LPARAM lp) {
    if (code == HC_ACTION) {
        const auto* kb = reinterpret_cast<const KBDLLHOOKSTRUCT*>(lp);
        if ((wp == WM_KEYUP || wp == WM_SYSKEYUP) && kb->vkCode < 256 && g_swallowed_fn_vk[kb->vkCode]) { g_swallowed_fn_vk[kb->vkCode] = false; return 1; }
    }
    if (code == HC_ACTION && (wp == WM_KEYDOWN || wp == WM_SYSKEYDOWN)) {
        const auto* kb = reinterpret_cast<const KBDLLHOOKSTRUCT*>(lp);
        if (kb->vkCode == VK_NUMLOCK && !g_fn_down.load()) win32_set_razer_led_direct(0x01, !((GetKeyState(VK_NUMLOCK) & 1) != 0));
        else if (g_fn_down.load() && (kb->vkCode == VK_F1 || kb->vkCode == VK_F2 || kb->vkCode == VK_F3 || kb->vkCode == VK_F5 || kb->vkCode == VK_F6 || kb->vkCode == VK_F7)) {
            WORD mv = (kb->vkCode == VK_F1) ? VK_VOLUME_MUTE : (kb->vkCode == VK_F2) ? VK_VOLUME_DOWN : (kb->vkCode == VK_F3) ? VK_VOLUME_UP : (kb->vkCode == VK_F5) ? VK_MEDIA_PREV_TRACK : (kb->vkCode == VK_F6) ? VK_MEDIA_PLAY_PAUSE : VK_MEDIA_NEXT_TRACK;
            INPUT in[2]{}; in[0].type = in[1].type = INPUT_KEYBOARD; in[0].ki.wVk = in[1].ki.wVk = mv; in[1].ki.dwFlags = KEYEVENTF_KEYUP; SendInput(2, in, sizeof(INPUT));
            return swallow_down(kb->vkCode);
        } else if (g_fn_down.load() && (kb->vkCode == VK_F8 || kb->scanCode == 0x42)) {
            static bool s_bl = true; static uint8_t s_br = 255; s_bl = !s_bl; bool on = s_bl;
            std::thread([on]() { if (!on) { uint8_t c = 255; if (get_brightness(c) && c > 0) s_br = c; set_backlight(false); set_brightness(0); } else { set_backlight(true); set_brightness(s_br > 0 ? s_br : 255); } }).detach();
            return swallow_down(kb->vkCode);
        } else if (g_fn_down.load() && kb->vkCode == VK_F9) { macro_toggle_recording(); return swallow_down(kb->vkCode); }
        else if (g_fn_down.load() && kb->vkCode == VK_F10) { bool gl = !g_game_led_on.load(); g_game_led_on.store(gl); win32_set_razer_led_direct(0x08, gl); return swallow_down(kb->vkCode); }
        else if (g_fn_down.load() && (kb->vkCode == VK_F11 || kb->vkCode == VK_F12)) {
            int d = (kb->vkCode == VK_F12) ? 10 : -10;
            std::thread([d]() { uint8_t c = 128; get_brightness(c); int pct = std::clamp(static_cast<int>((c * 100 + 127) / 255) + d, 0, 100); set_brightness(static_cast<uint8_t>((pct * 255 + 50) / 100)); }).detach();
            return swallow_down(kb->vkCode);
        }
    }
    return CallNextHookEx(nullptr, code, wp, lp);
}

void win32_fn_start_listener(bool is_worker) {
    static bool started = false; if (started || is_worker) return; started = true;
    std::thread([]() {
        HHOOK hk = nullptr; std::vector<HANDLE> hs; std::vector<OVERLAPPED> ovs; std::vector<std::vector<uint8_t>> bs; std::vector<HANDLE> evs; bool act = false;
        win32_sync_fn_hotkey_state(true);
        while (true) {
            bool want = g_fn_hotkeys_enabled.load();
            if (want && !act) {
                win32_sync_fn_hotkey_state(true); hk = SetWindowsHookExW(WH_KEYBOARD_LL, fn_combo_kb_proc, GetModuleHandleW(nullptr), 0);
                std::vector<std::string> paths; { std::lock_guard<std::mutex> lk(g_fn_mu); paths = g_fn_hid_paths; paths.insert(paths.end(), g_mi02_paths.begin(), g_mi02_paths.end()); }
                for (const auto& p : paths) { HANDLE h = CreateFileA(p.c_str(), GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, FILE_FLAG_OVERLAPPED, nullptr); if (h != INVALID_HANDLE_VALUE) hs.push_back(h); }
                ovs.assign(hs.size(), OVERLAPPED{}); bs.assign(hs.size(), std::vector<uint8_t>(64, 0)); evs.resize(hs.size());
                for (size_t i = 0; i < hs.size(); ++i) { evs[i] = CreateEventA(nullptr, TRUE, FALSE, nullptr); ovs[i].hEvent = evs[i]; ReadFile(hs[i], bs[i].data(), 64, nullptr, &ovs[i]); }
                act = true; g_listener_active.store(true); std::printf("Fn hotkey listener active on %zu HID interface(s)\n", hs.size()); std::fflush(stdout);
            } else if (!want && act) {
                if (hk) { UnhookWindowsHookEx(hk); hk = nullptr; }
                for (size_t i = 0; i < hs.size(); ++i) { CancelIo(hs[i]); CloseHandle(hs[i]); if (evs[i]) CloseHandle(evs[i]); }
                hs.clear(); ovs.clear(); bs.clear(); evs.clear(); g_fn_down.store(false); act = false; g_listener_active.store(false);
                win32_sync_fn_hotkey_state(true); std::printf("Fn hotkey listener stopped\n"); std::fflush(stdout);
            }
            DWORD w = MsgWaitForMultipleObjects((DWORD)evs.size(), evs.empty() ? nullptr : evs.data(), FALSE, 150, QS_ALLINPUT);
            if (act && !evs.empty() && w >= WAIT_OBJECT_0 && w < WAIT_OBJECT_0 + evs.size()) {
                size_t i = w - WAIT_OBJECT_0; DWORD n = 0;
                if (GetOverlappedResult(hs[i], &ovs[i], &n, FALSE) && n >= 2 && bs[i][0] == 0x04) g_fn_down.store(bs[i][1] != 0x00);
                ResetEvent(evs[i]); std::fill(bs[i].begin(), bs[i].end(), 0); ReadFile(hs[i], bs[i].data(), 64, nullptr, &ovs[i]);
            }
            static int s_reassert_ticks = 0;
            bool reassert = g_need_dm_reassert.exchange(false) || (++s_reassert_ticks >= 3);
            if (reassert) s_reassert_ticks = 0;
            win32_sync_fn_hotkey_state(reassert);
            MSG msg{}; while (PeekMessageW(&msg, nullptr, 0, 0, PM_REMOVE)) { TranslateMessage(&msg); DispatchMessageW(&msg); }
        }
    }).detach();
}
