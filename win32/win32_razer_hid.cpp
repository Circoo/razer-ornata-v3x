#include "helper/macro.h"
#include "helper/device.h"
#include "usb.h"
#include "razer_report.h"
#include <setupapi.h>
#include <hidsdi.h>
#include <shellapi.h>
#include <algorithm>
#include <thread>
#include <atomic>
#include <shellapi.h>
#include <unordered_map>
#include <mutex>
#include <string>
#include <vector>
#include <cstdio>
#include <cstring>
#include <cstdarg>

#undef open
#undef close
#undef read
#undef write
#undef flock
#undef unlink
#undef socket
#undef bind
#undef listen
#undef accept
#undef fork
#undef execl
#undef kill
#undef waitpid

static std::mutex g_mu;
static std::unordered_map<int, SOCKET> g_socks;
static std::unordered_map<pid_t, HANDLE> g_child_procs;
static int g_next_fd = 20000;
static HANDLE g_mtx = nullptr; static HANDLE g_usb_mtx = nullptr;

static std::vector<std::string> g_mi00_paths, g_mi01_paths, g_mi02_paths; static uint8_t g_kbd_led_mask = 0x01;
static HANDLE g_h_set[3] = {INVALID_HANDLE_VALUE, INVALID_HANDLE_VALUE, INVALID_HANDLE_VALUE};
static HANDLE g_h_get[3] = {INVALID_HANDLE_VALUE, INVALID_HANDLE_VALUE, INVALID_HANDLE_VALUE};

static bool g_is_worker = false;
static bool g_macro_led_on = false;
static bool g_game_led_on = false;
static std::atomic<bool> g_fn_down{false};
static HWND g_tray_hwnd = nullptr;
static bool g_tray_visible = false;
static std::string g_tray_effect = "None";

static void update_tray_effect_from_cmd(const std::string& cmd) {
    char op[64]{}, arg[128]{};
    if (std::sscanf(cmd.c_str(), "%63s %127s", op, arg) >= 1) {
        if (std::strcmp(op, "effect") == 0 && arg[0]) g_tray_effect = arg;
        else if (std::strcmp(op, "theme") == 0 && arg[0]) g_tray_effect = arg;
        else if (std::strcmp(op, "palette") == 0) g_tray_effect = "Palette";
        else if (std::strcmp(op, "wow-combat") == 0) g_tray_effect = "WoW Combat";
        else if (std::strcmp(op, "typing-start") == 0) g_tray_effect = "Typing";
        else if (std::strcmp(op, "custom-frame") == 0) g_tray_effect = "Custom / Morse";
        else if (std::strcmp(op, "stop") == 0) g_tray_effect = "None";
        else return;
        if (!g_tray_effect.empty()) g_tray_effect[0] = static_cast<char>(std::toupper(static_cast<unsigned char>(g_tray_effect[0])));
        if (g_tray_hwnd && g_tray_visible) {
            NOTIFYICONDATAA nid{};
            nid.cbSize = sizeof(nid);
            nid.hWnd = g_tray_hwnd;
            nid.uID = 1;
            nid.uFlags = NIF_TIP;
            std::snprintf(nid.szTip, sizeof(nid.szTip), "Razer Ornata V3 X (%s)", g_tray_effect.c_str());
            Shell_NotifyIconA(NIM_MODIFY, &nid);
        }
    }
}

static void set_tray_visible(bool vis) {
    if (!g_tray_hwnd || g_tray_visible == vis) return;
    NOTIFYICONDATAA nid{};
    nid.cbSize = sizeof(nid);
    nid.hWnd = g_tray_hwnd;
    nid.uID = 1;
    if (vis) {
        char ico[MAX_PATH]{};
        GetModuleFileNameA(nullptr, ico, MAX_PATH);
        char* sl = std::strrchr(ico, '\\');
        if (sl) *sl = '\0';
        sl = std::strrchr(ico, '\\');
        if (sl) std::strcpy(sl + 1, "ornata.ico");
        nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP;
        nid.uCallbackMessage = WM_USER + 20;
        nid.hIcon = static_cast<HICON>(LoadImageA(nullptr, ico, IMAGE_ICON, 16, 16, LR_LOADFROMFILE));
        if (!nid.hIcon) nid.hIcon = LoadIconA(nullptr, IDI_APPLICATION);
        std::snprintf(nid.szTip, sizeof(nid.szTip), "Razer Ornata V3 X (%s)", g_tray_effect.c_str());
        Shell_NotifyIconA(NIM_ADD, &nid);
    } else {
        Shell_NotifyIconA(NIM_DELETE, &nid);
    }
    g_tray_visible = vis;
}

static void restore_gui_window() {
    set_tray_visible(false);
    HWND hw = FindWindowW(nullptr, L"Razer Ornata V3 X");
    if (hw) {
        ShowWindow(hw, SW_SHOW);
        ShowWindow(hw, SW_RESTORE);
        SetForegroundWindow(hw);
    }
}

static LRESULT CALLBACK tray_wnd_proc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    if (msg == WM_USER + 20) {
        UINT ev = LOWORD(lp);
        if (ev == WM_LBUTTONUP || ev == WM_LBUTTONDBLCLK) {
            restore_gui_window();
            return 0;
        } else if (ev == WM_RBUTTONUP) {
            HMENU hm = CreatePopupMenu();
            std::string lbl = "Effect: " + g_tray_effect;
            AppendMenuA(hm, MF_STRING, 1001, lbl.c_str());
            AppendMenuA(hm, MF_SEPARATOR, 0, nullptr);
            AppendMenuA(hm, MF_STRING, 1002, "Open Razer Ornata V3 X");
            AppendMenuA(hm, MF_STRING, 1003, "Exit");
            POINT pt{};
            GetCursorPos(&pt);
            SetForegroundWindow(hwnd);
            int cmd = TrackPopupMenu(hm, TPM_RETURNCMD | TPM_RIGHTBUTTON, pt.x, pt.y, 0, hwnd, nullptr);
            DestroyMenu(hm);
            if (cmd == 1002) {
                restore_gui_window();
            } else if (cmd == 1003) {
                set_tray_visible(false);
                HWND hw = FindWindowW(nullptr, L"Razer Ornata V3 X");
                if (hw) {
                    PostMessageW(hw, WM_CLOSE, 0, 0);
                } else {
                    ExitProcess(0);
                }
            }
            return 0;
        }
    }
    return DefWindowProcA(hwnd, msg, wp, lp);
}

static void set_razer_led_direct(uint8_t led_id, bool on) {
    if (led_id >= 1 && led_id <= 3) {
        uint8_t bit = static_cast<uint8_t>(1 << (led_id - 1));
        if (on) g_kbd_led_mask |= bit; else g_kbd_led_mask &= ~bit;
        uint8_t out[2] = { 0x00, g_kbd_led_mask };
        for (const auto& p : g_mi00_paths) {
            HANDLE h = CreateFileA(p.c_str(), GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr);
            if (h == INVALID_HANDLE_VALUE) h = CreateFileA(p.c_str(), 0, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr);
            if (h != INVALID_HANDLE_VALUE) {
                DWORD written = 0;
                WriteFile(h, out, sizeof(out), &written, nullptr);
                HidD_SetOutputReport(h, out, sizeof(out));
                CloseHandle(h);
            }
        }
        return;
    }
    RazerReport rep{};
    rep.status = 0x00;
    rep.transaction = 0x1f;
    rep.protocol = 0x00;
    rep.data_size = 0x03;
    rep.command_class = 0x03;
    rep.command_id = 0x00;
    rep.arguments[0] = 0x01;
    rep.arguments[1] = led_id;
    rep.arguments[2] = on ? 0x01 : 0x00;
    razer_send_report(0, rep, 0x0002);
}

static void set_driver_mode(bool on) {
    RazerReport dm{};
    dm.transaction = 0x1f;
    dm.data_size = 0x02;
    dm.command_class = 0x00;
    dm.command_id = 0x04;
    dm.arguments[0] = on ? 0x03 : 0x00;
    dm.arguments[1] = 0x00;
    if (razer_send_report(0, dm, 0x0002)) {
        Sleep(3);
        RazerReport resp{};
        razer_get_report(0, resp, 0x0002);
    }
}

static bool g_swallowed_fn_vk[256]{};

static inline LRESULT swallow_down(DWORD vk) {
    if (vk < 256) g_swallowed_fn_vk[vk] = true;
    return 1;
}

static LRESULT CALLBACK fn_combo_kb_proc(int code, WPARAM wp, LPARAM lp) {
    if (code == HC_ACTION) {
        const auto* kb = reinterpret_cast<const KBDLLHOOKSTRUCT*>(lp);
        if ((wp == WM_KEYUP || wp == WM_SYSKEYUP) && kb->vkCode < 256 && g_swallowed_fn_vk[kb->vkCode]) {
            g_swallowed_fn_vk[kb->vkCode] = false;
            return 1;
        }
    }
    if (code == HC_ACTION && (wp == WM_KEYDOWN || wp == WM_SYSKEYDOWN)) {
        const auto* kb = reinterpret_cast<const KBDLLHOOKSTRUCT*>(lp);
        if (kb->vkCode == VK_NUMLOCK && !g_fn_down.load()) {
            bool next_num = !((GetKeyState(VK_NUMLOCK) & 1) != 0);
            set_razer_led_direct(0x01, next_num);
        } else if (g_fn_down.load() && (kb->vkCode == VK_F1 || kb->vkCode == VK_F2 || kb->vkCode == VK_F3 ||
                                        kb->vkCode == VK_F5 || kb->vkCode == VK_F6 || kb->vkCode == VK_F7)) {
            WORD media_vk = 0;
            switch (kb->vkCode) {
                case VK_F1: media_vk = VK_VOLUME_MUTE; break;
                case VK_F2: media_vk = VK_VOLUME_DOWN; break;
                case VK_F3: media_vk = VK_VOLUME_UP; break;
                case VK_F5: media_vk = VK_MEDIA_PREV_TRACK; break;
                case VK_F6: media_vk = VK_MEDIA_PLAY_PAUSE; break;
                case VK_F7: media_vk = VK_MEDIA_NEXT_TRACK; break;
            }
            if (media_vk != 0) {
                INPUT in[2]{};
                in[0].type = INPUT_KEYBOARD; in[0].ki.wVk = media_vk;
                in[1].type = INPUT_KEYBOARD; in[1].ki.wVk = media_vk; in[1].ki.dwFlags = KEYEVENTF_KEYUP;
                SendInput(2, in, sizeof(INPUT));
            }
            return swallow_down(kb->vkCode);
        } else if (g_fn_down.load() && (kb->vkCode == VK_F8 || kb->scanCode == 0x42)) {
            static bool s_bl_on = true;
            static uint8_t s_saved_br = 255;
            s_bl_on = !s_bl_on;
            const bool target_on = s_bl_on;
            std::thread([target_on]() {
                if (!target_on) {
                    uint8_t cur = 255;
                    if (get_brightness(cur) && cur > 0) s_saved_br = cur;
                    set_backlight(false);
                    set_brightness(0);
                } else {
                    set_backlight(true);
                    set_brightness(s_saved_br > 0 ? s_saved_br : 255);
                }
            }).detach();
            return swallow_down(kb->vkCode);
        } else if (g_fn_down.load() && kb->vkCode == VK_F9) {
            macro_toggle_recording();
            return swallow_down(kb->vkCode);
        } else if (g_fn_down.load() && kb->vkCode == VK_F10) {
            g_game_led_on = !g_game_led_on;
            set_razer_led_direct(0x08, g_game_led_on);
            return swallow_down(kb->vkCode);
        } else if (g_fn_down.load() && (kb->vkCode == VK_F11 || kb->vkCode == VK_F12)) {
            const int pct_delta = (kb->vkCode == VK_F12) ? 10 : -10;
            std::thread([pct_delta]() {
                uint8_t cur = 128;
                get_brightness(cur);
                int cur_pct = static_cast<int>((cur * 100 + 127) / 255);
                int nxt_pct = cur_pct + pct_delta;
                if (nxt_pct < 0) nxt_pct = 0;
                if (nxt_pct > 100) nxt_pct = 100;
                uint8_t nxt_raw = static_cast<uint8_t>((nxt_pct * 255 + 50) / 100);
                set_brightness(nxt_raw);
            }).detach();
            return swallow_down(kb->vkCode);
        }
    }
    return CallNextHookEx(nullptr, code, wp, lp);
}

static std::atomic<bool> g_fn_hotkeys_enabled{false};
void win32_set_fn_hotkeys_enabled(bool en) {
    set_driver_mode(en);
    if (g_fn_hotkeys_enabled.exchange(en) != en) { std::printf("Fn hotkey listener %s\n", en ? "enabled" : "disabled (recommended)"); std::fflush(stdout); }
}
static std::vector<std::string> g_fn_hid_paths;

static void start_fn_hotkey_listener() {
    static bool started = false; if (started || g_is_worker) return; started = true;
    std::thread([]() {
        WNDCLASSA wc{}; wc.lpfnWndProc = tray_wnd_proc; wc.hInstance = GetModuleHandleA(nullptr); wc.lpszClassName = "RazerOrnataNativeTray"; RegisterClassA(&wc);
        g_tray_hwnd = CreateWindowExA(0, wc.lpszClassName, "", 0, 0, 0, 0, 0, nullptr, nullptr, wc.hInstance, nullptr);
        HHOOK hk = nullptr; std::vector<HANDLE> hs; std::vector<OVERLAPPED> ovs; std::vector<std::vector<uint8_t>> bs; std::vector<HANDLE> evs; bool act = false;
        while (true) {
            bool want = g_fn_hotkeys_enabled.load();
            if (want && !act) {
                set_driver_mode(true); hk = SetWindowsHookExW(WH_KEYBOARD_LL, fn_combo_kb_proc, GetModuleHandleW(nullptr), 0);
                std::vector<std::string> all_fn_paths = g_fn_hid_paths;
                all_fn_paths.insert(all_fn_paths.end(), g_mi02_paths.begin(), g_mi02_paths.end());
                for (const auto& p : all_fn_paths) { HANDLE h = CreateFileA(p.c_str(), GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, FILE_FLAG_OVERLAPPED, nullptr); if (h != INVALID_HANDLE_VALUE) hs.push_back(h); }
                ovs.assign(hs.size(), OVERLAPPED{}); bs.assign(hs.size(), std::vector<uint8_t>(64, 0)); evs.resize(hs.size());
                for (size_t i = 0; i < hs.size(); ++i) { evs[i] = CreateEventA(nullptr, TRUE, FALSE, nullptr); ovs[i].hEvent = evs[i]; ReadFile(hs[i], bs[i].data(), 64, nullptr, &ovs[i]); }
                act = true; std::printf("Fn hotkey listener active on %zu HID interface(s)\n", hs.size()); std::fflush(stdout);
            } else if (!want && act) {
                if (hk) { UnhookWindowsHookEx(hk); hk = nullptr; }
                for (size_t i = 0; i < hs.size(); ++i) { CancelIo(hs[i]); CloseHandle(hs[i]); if (evs[i]) CloseHandle(evs[i]); }
                hs.clear(); ovs.clear(); bs.clear(); evs.clear(); g_fn_down.store(false); act = false; set_driver_mode(false);
                std::printf("Fn hotkey listener stopped\n"); std::fflush(stdout);
            }
            DWORD w = MsgWaitForMultipleObjects((DWORD)evs.size(), evs.empty() ? nullptr : evs.data(), FALSE, act ? 500 : 1000, QS_ALLINPUT);
            if (act && !evs.empty() && w >= WAIT_OBJECT_0 && w < WAIT_OBJECT_0 + evs.size()) {
                size_t i = w - WAIT_OBJECT_0; DWORD n = 0;
                if (GetOverlappedResult(hs[i], &ovs[i], &n, FALSE) && n >= 2 && bs[i][0] == 0x04) g_fn_down.store(bs[i][1] != 0x00);
                ResetEvent(evs[i]); std::fill(bs[i].begin(), bs[i].end(), 0); ReadFile(hs[i], bs[i].data(), 64, nullptr, &ovs[i]);
            }
            if (!want && !act) {
                if (!g_macro_led_on) set_razer_led_direct(0x07, false);
                if (!g_game_led_on) set_razer_led_direct(0x08, false);
            }
            MSG msg{}; while (PeekMessageW(&msg, nullptr, 0, 0, PM_REMOVE)) { TranslateMessage(&msg); DispatchMessageW(&msg); }
        }
    }).detach();
}
static std::string g_last_cmd;
static std::string g_worker_cmd;

static void init_worker_mode() {
    static bool checked = false;
    if (checked) return;
    checked = true;
    int argc = 0;
    LPWSTR* argv = CommandLineToArgvW(GetCommandLineW(), &argc);
    if (!argv) return;
    for (int i = 1; i + 1 < argc; ++i) {
        if (wcscmp(argv[i], L"--run-hex") == 0) {
            const wchar_t* hex = argv[i + 1];
            size_t len = wcslen(hex);
            g_worker_cmd.clear();
            for (size_t j = 0; j + 1 < len; j += 2) {
                wchar_t pair[3] = { hex[j], hex[j + 1], 0 };
                g_worker_cmd.push_back(static_cast<char>(wcstoul(pair, nullptr, 16)));
            }
            g_is_worker = true;
            break;
        }
    }
    LocalFree(argv);
}

static void wsa_init() {
    static bool ok = false;
    if (!ok) { WSADATA w{}; WSAStartup(MAKEWORD(2, 2), &w); ok = true; }
}

std::vector<std::string> find_usb_devices_by_vid_pid(const std::string& vid_s, const std::string& pid_s) {
    uint16_t vid = static_cast<uint16_t>(std::strtoul(vid_s.c_str(), nullptr, 16));
    uint16_t pid = static_cast<uint16_t>(std::strtoul(pid_s.c_str(), nullptr, 16));
    g_mi00_paths.clear();
    g_mi01_paths.clear();
    g_fn_hid_paths.clear();
    g_mi02_paths.clear();
    GUID guid{};
    HidD_GetHidGuid(&guid);
    HDEVINFO info = SetupDiGetClassDevsA(&guid, nullptr, nullptr, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE);
    if (info == INVALID_HANDLE_VALUE) return {};
    SP_DEVICE_INTERFACE_DATA ifd{};
    ifd.cbSize = sizeof(ifd);
    for (DWORD i = 0; SetupDiEnumDeviceInterfaces(info, nullptr, &guid, i, &ifd); ++i) {
        DWORD sz = 0;
        SetupDiGetDeviceInterfaceDetailA(info, &ifd, nullptr, 0, &sz, nullptr);
        if (!sz) continue;
        std::vector<uint8_t> buf(sz);
        auto* det = reinterpret_cast<SP_DEVICE_INTERFACE_DETAIL_DATA_A*>(buf.data());
        det->cbSize = sizeof(SP_DEVICE_INTERFACE_DETAIL_DATA_A);
        if (!SetupDiGetDeviceInterfaceDetailA(info, &ifd, det, sz, nullptr, nullptr)) continue;
        std::string p = det->DevicePath;
        HANDLE h = CreateFileA(p.c_str(), 0, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr);
        if (h == INVALID_HANDLE_VALUE) continue;
        HIDD_ATTRIBUTES a{};
        a.Size = sizeof(a);
        bool match = HidD_GetAttributes(h, &a) && a.VendorID == vid && a.ProductID == pid;
        CloseHandle(h);
        if (!match) continue;
        std::string lo = p;
        for (char& c : lo) if (c >= 'A' && c <= 'Z') c = static_cast<char>(c + 32);
        if (lo.find("mi_00") != std::string::npos) { g_mi00_paths.push_back(p); continue; }
        if (lo.find("mi_01") != std::string::npos) {
            g_fn_hid_paths.push_back(p);
            if (lo.find("col01") != std::string::npos || lo.find("col02") != std::string::npos || lo.find("col03") != std::string::npos)
                continue;
            g_mi01_paths.insert(g_mi01_paths.begin(), p);
        } else {
            g_mi02_paths.push_back(p);
        }
    }
    SetupDiDestroyDeviceInfoList(info);
    if (!g_mi01_paths.empty() || !g_mi02_paths.empty()) {
        start_fn_hotkey_listener();
        return {"WIN32_HID"};
    }
    return {};
}

uint8_t razer_calculate_crc(const RazerReport& r) {
    uint8_t crc = 0;
    const auto* b = reinterpret_cast<const uint8_t*>(&r);
    for (size_t i = 2; i <= 87; ++i) crc ^= b[i];
    return crc;
}

static std::vector<std::string> candidate_paths(uint16_t idx) {
    std::vector<std::string> out;
    const auto& primary = (idx == 1) ? g_mi01_paths : g_mi02_paths;
    const auto& secondary = (idx == 1) ? g_mi02_paths : g_mi01_paths;
    out.insert(out.end(), primary.begin(), primary.end());
    out.insert(out.end(), secondary.begin(), secondary.end());
    return out;
}

static void usb_bus_lock() {
    if (!g_usb_mtx) g_usb_mtx = CreateMutexA(nullptr, FALSE, "Local\\RazerOrnataUsbBusLock");
    if (g_usb_mtx) WaitForSingleObject(g_usb_mtx, 30);
}
static void usb_bus_unlock() {
    if (g_usb_mtx) ReleaseMutex(g_usb_mtx);
}

bool razer_send_report(int, RazerReport& r, uint16_t idx) {
    if (r.command_class == 0x03 && r.command_id == 0x00 && r.arguments[0] == 0x01) {
        if (r.arguments[1] == 0x07) g_macro_led_on = (r.arguments[2] != 0x00);
        else if (r.arguments[1] == 0x08) g_game_led_on = (r.arguments[2] != 0x00);
    }
    usb_bus_lock();
    if (!g_is_worker && r.command_class == 0x0f && r.command_id == 0x02 && r.arguments[2] != 0x08) {
        std::lock_guard<std::mutex> lk(g_mu);
        for (auto& kv : g_child_procs) {
            if (kv.second) {
                TerminateProcess(kv.second, 0);
                CloseHandle(kv.second);
            }
        }
        g_child_procs.clear();
    }
    
    r.crc = razer_calculate_crc(r);
    uint8_t buf[91]{};
    std::memcpy(buf + 1, &r, RAZER_REPORT_SIZE);
    int slot = (idx == 1) ? 1 : 2;
    if (g_h_set[slot] != INVALID_HANDLE_VALUE) {
        if (HidD_SetFeature(g_h_set[slot], buf, sizeof(buf))) { if (r.command_class == 0x0f && r.command_id == 0x03) usb_bus_unlock(); return true; }
        CloseHandle(g_h_set[slot]);
        g_h_set[slot] = INVALID_HANDLE_VALUE;
    }
    for (const auto& p : candidate_paths(idx)) {
        HANDLE h = CreateFileA(p.c_str(), 0, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr);
        if (h == INVALID_HANDLE_VALUE) continue;
        if (HidD_SetFeature(h, buf, sizeof(buf))) { g_h_set[slot] = h; return true; }
        CloseHandle(h);
    }
    usb_bus_unlock();
    return false;
}

bool razer_get_report(int, RazerReport& r, uint16_t idx) {
    struct UnlockGuard { ~UnlockGuard() { usb_bus_unlock(); } } guard;
    
    int slot = (idx == 1) ? 1 : 2;
    if (g_h_get[slot] != INVALID_HANDLE_VALUE) {
        uint8_t buf[91]{};
        std::memcpy(buf + 1, &r, RAZER_REPORT_SIZE);
        if (HidD_GetFeature(g_h_get[slot], buf, sizeof(buf))) {
            std::memcpy(&r, buf + 1, RAZER_REPORT_SIZE);
            return true;
        }
        CloseHandle(g_h_get[slot]);
        g_h_get[slot] = INVALID_HANDLE_VALUE;
    }
    for (const auto& p : candidate_paths(idx)) {
        HANDLE h = CreateFileA(p.c_str(), 0, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr);
        if (h == INVALID_HANDLE_VALUE) continue;
        uint8_t buf[91]{};
        std::memcpy(buf + 1, &r, RAZER_REPORT_SIZE);
        if (HidD_GetFeature(h, buf, sizeof(buf)) && buf[1] == 0x02) {
            g_h_get[slot] = h;
            std::memcpy(&r, buf + 1, RAZER_REPORT_SIZE);
            return true;
        }
        CloseHandle(h);
    }
    return false;
}
int win32_open(const char* p, int f, int m) {
    if (p && !std::strcmp(p, "WIN32_HID")) return 10001;
    if (p && std::strstr(p, "razer-ornata-helper.lock")) return 10002;
    return _open(p, f, m);
}

int win32_flock(int fd, int) {
    if (fd != 10002) return 0;
    init_worker_mode();
    if (g_is_worker) return 0;
    g_mtx = CreateMutexA(nullptr, TRUE, "Local\\RazerOrnataHelperLock");
    if (!g_mtx || GetLastError() == ERROR_ALREADY_EXISTS) {
        if (g_mtx) { CloseHandle(g_mtx); g_mtx = nullptr; }
        errno = EWOULDBLOCK;
        return -1;
    }
    return 0;
}

int win32_close(int fd) {
    if (fd == 10001 || fd == 29999) return 0;
    if (fd == 10002) {
        if (g_mtx) { ReleaseMutex(g_mtx); CloseHandle(g_mtx); g_mtx = nullptr; }
        return 0;
    }
    std::lock_guard<std::mutex> lk(g_mu);
    auto it = g_socks.find(fd);
    if (it != g_socks.end()) { closesocket(it->second); g_socks.erase(it); return 0; }
    return _close(fd);
}

ssize_t win32_read(int fd, void* b, size_t c) {
    if (fd == 29999) {
        size_t n = std::min(c, g_worker_cmd.size());
        std::memcpy(b, g_worker_cmd.data(), n);
        g_worker_cmd.clear();
        return static_cast<ssize_t>(n);
    }
    SOCKET s = INVALID_SOCKET;
    { std::lock_guard<std::mutex> lk(g_mu); auto it = g_socks.find(fd); if (it != g_socks.end()) s = it->second; }
    if (s != INVALID_SOCKET) {
        ssize_t n = recv(s, static_cast<char*>(b), static_cast<int>(c), 0);
        if (n > 0) {
            static std::string g_cmd_accum;
            g_cmd_accum.append(static_cast<char*>(b), static_cast<size_t>(n));
            auto nl = g_cmd_accum.find('\n');
            if (nl != std::string::npos) {
                g_last_cmd = g_cmd_accum.substr(0, nl + 1);
                g_cmd_accum.erase(0, nl + 1);
                update_tray_effect_from_cmd(g_last_cmd);
                if (!g_is_worker && std::strncmp(g_last_cmd.c_str(), "stop", 4) == 0) {
                    std::lock_guard<std::mutex> lk(g_mu);
                    for (auto& kv : g_child_procs) {
                        if (kv.second) {
                            TerminateProcess(kv.second, 0);
                            CloseHandle(kv.second);
                        }
                    }
                    g_child_procs.clear();
                }
                int tvis = 0;
                if (std::sscanf(g_last_cmd.c_str(), "win32-tray %d", &tvis) == 1) {
                    set_tray_visible(tvis != 0);
                    send(s, "TRAY_OK\n", 8, 0);
                    closesocket(s);
                    { std::lock_guard<std::mutex> lk(g_mu); g_socks.erase(fd); }
                    return 0;
                }
            }
            int lid = 0, lval = 0;
            if (std::sscanf(g_last_cmd.c_str(), "razer-led %d %d", &lid, &lval) == 2) {
                RazerReport rep{};
                rep.status = 0x00;
                rep.transaction = 0x1f;
                rep.protocol = 0x00;
                rep.data_size = 0x03;
                rep.command_class = 0x03;
                rep.command_id = 0x00;
                rep.arguments[0] = 0x01;
                rep.arguments[1] = static_cast<uint8_t>(lid);
                rep.arguments[2] = (lval != 0) ? 0x01 : 0x00;
                razer_send_report(0, rep, 0x0002);
                send(s, "LED_OK\n", 7, 0);
                closesocket(s);
                { std::lock_guard<std::mutex> lk(g_mu); g_socks.erase(fd); }
                return 0;
            }
            if (std::sscanf(g_last_cmd.c_str(), "win32-led %d %d", &lid, &lval) == 2) {
                set_razer_led_direct(static_cast<uint8_t>(lid), lval != 0);
                send(s, "LED_OK\n", 7, 0);
                closesocket(s);
                { std::lock_guard<std::mutex> lk(g_mu); g_socks.erase(fd); }
                return 0;
            }
        }
        return n;
    }
    return _read(fd, b, static_cast<unsigned>(c));
}

ssize_t win32_write(int fd, const void* b, size_t c) {
    if (fd == 29999) return static_cast<ssize_t>(c);
    SOCKET s = INVALID_SOCKET;
    { std::lock_guard<std::mutex> lk(g_mu); auto it = g_socks.find(fd); if (it != g_socks.end()) s = it->second; }
    return (s != INVALID_SOCKET) ? send(s, static_cast<const char*>(b), static_cast<int>(c), 0) : _write(fd, b, static_cast<unsigned>(c));
}

int win32_unlink(const char* p) { return (p && std::strstr(p, ".sock")) ? 0 : _unlink(p); }

int win32_socket(int d, int t, int p) {
    init_worker_mode();
    if (g_is_worker) return 29998;
    wsa_init();
    if (d == AF_UNIX) { d = AF_INET; p = IPPROTO_TCP; }
    SOCKET s = ::socket(d, t, p);
    if (s == INVALID_SOCKET) return -1;
    std::lock_guard<std::mutex> lk(g_mu);
    int fd = g_next_fd++;
    g_socks[fd] = s;
    return fd;
}

int win32_bind(int fd, const struct sockaddr* a, socklen_t l) {
    init_worker_mode();
    if (g_is_worker) return 0;
    SOCKET s = INVALID_SOCKET;
    { std::lock_guard<std::mutex> lk(g_mu); auto it = g_socks.find(fd); if (it != g_socks.end()) s = it->second; }
    if (s == INVALID_SOCKET) return -1;
    if (a && a->sa_family == AF_UNIX) {
        BOOL opt = TRUE;
        setsockopt(s, SOL_SOCKET, SO_REUSEADDR, reinterpret_cast<const char*>(&opt), sizeof(opt));
        sockaddr_in sin{};
        sin.sin_family = AF_INET;
        sin.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        sin.sin_port = htons(15320);
        if (::bind(s, reinterpret_cast<sockaddr*>(&sin), sizeof(sin)) == SOCKET_ERROR) {
            errno = EADDRINUSE;
            return -1;
        }
        return 0;
    }
    return ::bind(s, a, l);
}

int win32_listen(int fd, int b) {
    init_worker_mode();
    if (g_is_worker) return 0;
    std::lock_guard<std::mutex> lk(g_mu);
    auto it = g_socks.find(fd);
    return (it != g_socks.end() && ::listen(it->second, b) != SOCKET_ERROR) ? 0 : -1;
}

int win32_accept(int fd, struct sockaddr* a, socklen_t* l) {
    init_worker_mode();
    if (g_is_worker) {
        if (!g_worker_cmd.empty()) return 29999;
        _exit(0);
    }
    SOCKET s = INVALID_SOCKET;
    { std::lock_guard<std::mutex> lk(g_mu); auto it = g_socks.find(fd); if (it != g_socks.end()) s = it->second; }
    if (s == INVALID_SOCKET) return -1;
    SOCKET c = ::accept(s, a, l);
    if (c == INVALID_SOCKET) return -1;
    BOOL nd = TRUE;
    setsockopt(c, IPPROTO_TCP, TCP_NODELAY, reinterpret_cast<const char*>(&nd), sizeof(nd));
    std::lock_guard<std::mutex> lk(g_mu);
    int cfd = g_next_fd++;
    g_socks[cfd] = c;
    return cfd;
}

pid_t win32_fork(const char*, int) {
    init_worker_mode();
    if (g_is_worker) return 0;
    {
        std::lock_guard<std::mutex> lk(g_mu);
        for (auto& kv : g_child_procs) {
            if (kv.second) {
                TerminateProcess(kv.second, 0);
                CloseHandle(kv.second);
            }
        }
        g_child_procs.clear();
    }

    std::string hex;
    hex.reserve(g_last_cmd.size() * 2);
    static const char* digits = "0123456789abcdef";
    for (unsigned char ch : g_last_cmd) {
        hex.push_back(digits[(ch >> 4) & 0x0f]);
        hex.push_back(digits[ch & 0x0f]);
    }

    char exe_path[MAX_PATH]{};
    GetModuleFileNameA(nullptr, exe_path, MAX_PATH);
    std::string cmd = std::string("\"") + exe_path + "\" --run-hex " + hex;

    STARTUPINFOA si{};
    si.cb = sizeof(si);
    PROCESS_INFORMATION pi{};
    std::vector<char> cb(cmd.begin(), cmd.end());
    cb.push_back('\0');
    if (!CreateProcessA(nullptr, cb.data(), nullptr, nullptr, FALSE, CREATE_NO_WINDOW, nullptr, nullptr, &si, &pi)) {
        return -1;
    }
    CloseHandle(pi.hThread);
    pid_t pid = static_cast<pid_t>(pi.dwProcessId);
    {
        std::lock_guard<std::mutex> lk(g_mu);
        g_child_procs[pid] = pi.hProcess;
    }
    return pid;
}

int win32_execl(const char* path, const char* arg0, ...) {
    std::string exe = path ? path : "";
    if (exe.size() < 4 || exe.substr(exe.size() - 4) != ".exe") exe += ".exe";
    std::string cmd = "\"" + exe + "\"";
    va_list ap;
    va_start(ap, arg0);
    while (const char* arg = va_arg(ap, const char*)) { cmd += " \""; cmd += arg; cmd += "\""; }
    va_end(ap);
    STARTUPINFOA si{};
    si.cb = sizeof(si);
    PROCESS_INFORMATION pi{};
    std::vector<char> cb(cmd.begin(), cmd.end());
    cb.push_back('\0');
    if (CreateProcessA(nullptr, cb.data(), nullptr, nullptr, FALSE, CREATE_NO_WINDOW, nullptr, nullptr, &si, &pi)) {
        CloseHandle(pi.hThread);
        WaitForSingleObject(pi.hProcess, INFINITE);
        CloseHandle(pi.hProcess);
        _exit(0);
    }
    _exit(127);
    return -1;
}

int win32_kill(pid_t pid, int) {
    HANDLE h = nullptr;
    {
        std::lock_guard<std::mutex> lk(g_mu);
        auto it = g_child_procs.find(pid);
        if (it != g_child_procs.end()) h = it->second;
    }
    if (!h) return -1;
    TerminateProcess(h, 0);
    return 0;
}

pid_t win32_waitpid(pid_t pid, int*, int) {
    HANDLE h = nullptr;
    {
        std::lock_guard<std::mutex> lk(g_mu);
        auto it = g_child_procs.find(pid);
        if (it != g_child_procs.end()) {
            h = it->second;
            g_child_procs.erase(it);
        }
    }
    if (!h) return -1;
    WaitForSingleObject(h, INFINITE);
    CloseHandle(h);
    return pid;
}


























