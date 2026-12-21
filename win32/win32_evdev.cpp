#include "evdev.h"
#include "helper/macro.h"
#include <windows.h>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <deque>
#include <mutex>
#include <thread>
#include <vector>

static std::mutex g_mu;
static std::condition_variable g_cv;
static std::deque<EvdevEvent> g_q;
static std::atomic<bool> g_run{false};
static DWORD g_tid = 0;
static std::thread g_thr;

static uint16_t win_scan_to_evdev(DWORD scan, bool ext)
{
    if (!ext) {
        return static_cast<uint16_t>(scan);
    }
    switch (scan) {
        case 0x1C: return 96;   // KEY_KPENTER
        case 0x1D: return 97;   // KEY_RIGHTCTRL
        case 0x35: return 98;   // KEY_KPSLASH
        case 0x38: return 100;  // KEY_RIGHTALT
        case 0x47: return 102;  // KEY_HOME
        case 0x48: return 103;  // KEY_UP
        case 0x49: return 104;  // KEY_PAGEUP
        case 0x4B: return 105;  // KEY_LEFT
        case 0x4D: return 106;  // KEY_RIGHT
        case 0x4F: return 107;  // KEY_END
        case 0x50: return 108;  // KEY_DOWN
        case 0x51: return 109;  // KEY_PAGEDOWN
        case 0x52: return 110;  // KEY_INSERT
        case 0x53: return 111;  // KEY_DELETE
        case 0x5B: return 125;  // KEY_LEFTMETA
        case 0x5C: return 126;  // KEY_RIGHTMETA
        case 0x5D: return 127;  // KEY_COMPOSE
        default:   return static_cast<uint16_t>(scan);
    }
}

static void evdev_to_win_scan(uint16_t code, WORD& scan, DWORD& flags)
{
    flags = KEYEVENTF_SCANCODE;
    switch (code) {
        case 96:  scan = 0x1C; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 97:  scan = 0x1D; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 98:  scan = 0x35; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 100: scan = 0x38; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 102: scan = 0x47; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 103: scan = 0x48; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 104: scan = 0x49; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 105: scan = 0x4B; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 106: scan = 0x4D; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 107: scan = 0x4F; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 108: scan = 0x50; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 109: scan = 0x51; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 110: scan = 0x52; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 111: scan = 0x53; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 125: scan = 0x5B; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 126: scan = 0x5C; flags |= KEYEVENTF_EXTENDEDKEY; return;
        case 127: scan = 0x5D; flags |= KEYEVENTF_EXTENDEDKEY; return;
        default:  scan = static_cast<WORD>(code); return;
    }
}

static LRESULT CALLBACK raw_wnd_proc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp)
{
    if (msg == WM_INPUT) {
        UINT sz = 0;
        GetRawInputData(reinterpret_cast<HRAWINPUT>(lp), RID_INPUT, nullptr, &sz, sizeof(RAWINPUTHEADER));
        if (sz > 0 && sz <= 256) {
            alignas(8) uint8_t buf[256];
            if (GetRawInputData(reinterpret_cast<HRAWINPUT>(lp), RID_INPUT, buf, &sz, sizeof(RAWINPUTHEADER)) == sz) {
                const auto* raw = reinterpret_cast<const RAWINPUT*>(buf);
                if (raw->header.dwType == RIM_TYPEKEYBOARD) {
                    const RAWKEYBOARD& rk = raw->data.keyboard;
                    if ((rk.Flags & RI_KEY_E1) == 0 && rk.MakeCode != 0) {
                        const bool ext = (rk.Flags & RI_KEY_E0) != 0;
                        const uint16_t ev_code = win_scan_to_evdev(rk.MakeCode, ext);
                        if (ev_code != 0 && ev_code != 67) {
                            EvdevEvent ev{};
                            ev.type = 1;
                            ev.code = ev_code;
                            ev.value = (rk.Flags & RI_KEY_BREAK) ? 0 : 1;
                            {
                                std::lock_guard<std::mutex> lk(g_mu);
                                if (g_q.size() < 256) {
                                    g_q.push_back(ev);
                                }
                            }
                            g_cv.notify_one();
                        }
                    }
                }
            }
        }
        return 0;
    }
    return DefWindowProcW(hwnd, msg, wp, lp);
}

static LRESULT CALLBACK kb_proc(int code, WPARAM wp, LPARAM lp)
{
    if (code == HC_ACTION) {
        const auto* kb = reinterpret_cast<const KBDLLHOOKSTRUCT*>(lp);
        if ((kb->flags & LLKHF_INJECTED) == 0) {
            const uint16_t ev_code = win_scan_to_evdev(kb->scanCode, (kb->flags & LLKHF_EXTENDED) != 0);
            if (macro_is_trigger_code(ev_code)) {
                return 1;
            }
        }
    }
    return CallNextHookEx(nullptr, code, wp, lp);
}

static void hook_loop()
{
    SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_TIME_CRITICAL);
    g_tid = GetCurrentThreadId();

    WNDCLASSW wc{};
    wc.lpfnWndProc = raw_wnd_proc;
    wc.hInstance = GetModuleHandleW(nullptr);
    wc.lpszClassName = L"RazerOrnataRawInputSink";
    RegisterClassW(&wc);

    HWND hwnd = CreateWindowExW(WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE, wc.lpszClassName, L"", WS_POPUP, 0, 0, 0, 0, nullptr, nullptr, wc.hInstance, nullptr);
    RAWINPUTDEVICE rid{};
    rid.usUsagePage = 0x01;
    rid.usUsage = 0x06;
    rid.dwFlags = RIDEV_INPUTSINK;
    rid.hwndTarget = hwnd;
    RegisterRawInputDevices(&rid, 1, sizeof(rid));

    HHOOK hk = SetWindowsHookExW(WH_KEYBOARD_LL, kb_proc, GetModuleHandleW(nullptr), 0);

    MSG msg{};
    while (g_run.load() && GetMessageW(&msg, nullptr, 0, 0) > 0) {
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    if (hk) {
        UnhookWindowsHookEx(hk);
    }
    if (hwnd) {
        DestroyWindow(hwnd);
    }
}

std::vector<std::string> find_evdev_devices_by_name(const std::string&)
{
    return {"WIN32_KB"};
}

static std::once_flag g_sink_once;
static std::atomic<bool> g_sink_active{false};

std::vector<EvdevDevice> open_evdev_devices(const std::vector<std::string>& p)
{
    if (p.empty()) {
        return {};
    }
    std::call_once(g_sink_once, [] {
        g_run.store(true);
        g_thr = std::thread(hook_loop);
        g_thr.detach();
    });
    {
        std::lock_guard<std::mutex> lk(g_mu);
        g_q.clear();
        g_sink_active.store(true);
    }
    return {{1, "WIN32_KB"}};
}

void flush_evdev_devices(const std::vector<EvdevDevice>&)
{
    std::lock_guard<std::mutex> lk(g_mu);
    g_q.clear();
}

bool wait_for_evdev_event(
    const std::vector<EvdevDevice>& d,
    EvdevEvent& ev,
    std::size_t& idx,
    int ms
)
{
    if (d.empty()) {
        return false;
    }
    std::unique_lock<std::mutex> lk(g_mu);
    auto pred = [] { return !g_q.empty(); };
    if (ms < 0) {
        g_cv.wait(lk, pred);
    } else if (!g_cv.wait_for(lk, std::chrono::milliseconds(ms), pred)) {
        return false;
    }
    ev = g_q.front();
    g_q.pop_front();
    idx = 0;
    return true;
}

void close_evdev_devices(std::vector<EvdevDevice>& d)
{
    d.clear();
    g_sink_active.store(false);
    std::lock_guard<std::mutex> lk(g_mu);
    g_q.clear();
}

bool init_key_injector()
{
    return true;
}

bool inject_key_event(uint16_t code, bool pressed)
{
    INPUT input{};
    input.type = INPUT_KEYBOARD;
    evdev_to_win_scan(code, input.ki.wScan, input.ki.dwFlags);
    UINT ext_scan = input.ki.wScan;
    if (input.ki.dwFlags & KEYEVENTF_EXTENDEDKEY) {
        ext_scan |= 0xE000;
    }
    input.ki.wVk = static_cast<WORD>(MapVirtualKeyW(ext_scan, MAPVK_VSC_TO_VK_EX));
    if (!pressed) {
        input.ki.dwFlags |= KEYEVENTF_KEYUP;
    }
    return SendInput(1, &input, sizeof(INPUT)) == 1;
}

void close_key_injector()
{
}
