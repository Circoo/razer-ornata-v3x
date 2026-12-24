#include "evdev.h"
#include "helper/macro.h"
#include <windows.h>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <deque>
#include <map>
#include <mutex>
#include <thread>
#include <vector>

static std::mutex g_mu;
static std::condition_variable g_cv;
static std::map<int, std::deque<EvdevEvent>> g_queues;
static int g_next_fd = 1;
static std::atomic<bool> g_run{false};
static DWORD g_tid = 0;
static std::thread g_thr;

static uint16_t win_scan_to_evdev(DWORD scan, bool ext)
{
    if (!ext) return static_cast<uint16_t>(scan);
    switch (scan) {
        case 0x1C: return 96;  case 0x1D: return 97;  case 0x35: return 98;
        case 0x38: return 100; case 0x47: return 102; case 0x48: return 103;
        case 0x49: return 104; case 0x4B: return 105; case 0x4D: return 106;
        case 0x4F: return 107; case 0x50: return 108; case 0x51: return 109;
        case 0x52: return 110; case 0x53: return 111; case 0x5B: return 125;
        case 0x5C: return 126; case 0x5D: return 127;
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

static uint16_t hook_key_to_evdev(const KBDLLHOOKSTRUCT* kb)
{
    const bool ext = (kb->flags & LLKHF_EXTENDED) != 0;
    switch (kb->vkCode) {
        case VK_NUMPAD7: return 71; case VK_NUMPAD8: return 72; case VK_NUMPAD9: return 73;
        case VK_SUBTRACT: return 74; case VK_NUMPAD4: return 75; case VK_NUMPAD5: return 76;
        case VK_NUMPAD6: return 77; case VK_ADD: return 78; case VK_NUMPAD1: return 79;
        case VK_NUMPAD2: return 80; case VK_NUMPAD3: return 81; case VK_NUMPAD0: return 82;
        case VK_DECIMAL: return 83; case VK_MULTIPLY: return 55; case VK_DIVIDE: return 98;
    }
    if (!ext) {
        switch (kb->vkCode) {
            case VK_HOME: return 71; case VK_UP: return 72; case VK_PRIOR: return 73;
            case VK_LEFT: return 75; case VK_CLEAR: return 76; case VK_RIGHT: return 77;
            case VK_END: return 79; case VK_DOWN: return 80; case VK_NEXT: return 81;
            case VK_INSERT: return 82; case VK_DELETE: return 83;
        }
    }
    DWORD scan = kb->scanCode ? kb->scanCode : MapVirtualKeyW(kb->vkCode, MAPVK_VK_TO_VSC);
    return win_scan_to_evdev(scan, ext);
}

static LRESULT CALLBACK kb_proc(int code, WPARAM wp, LPARAM lp)
{
    if (code == HC_ACTION) {
        const auto* kb = reinterpret_cast<const KBDLLHOOKSTRUCT*>(lp);
        if ((kb->flags & LLKHF_INJECTED) == 0) {
            const uint16_t ev_code = hook_key_to_evdev(kb);
            if (ev_code != 0 && ev_code != 67) {
                EvdevEvent ev{};
                ev.type = 1;
                ev.code = ev_code;
                ev.value = (wp == WM_KEYDOWN || wp == WM_SYSKEYDOWN) ? 1 : 0;
                {
                    std::lock_guard<std::mutex> lk(g_mu);
                    for (auto& kv : g_queues) {
                        if (kv.second.size() < 512) {
                            kv.second.push_back(ev);
                        }
                    }
                }
                g_cv.notify_all();
                if (macro_is_trigger_code(ev_code)) return 1;
            }
        }
    }
    return CallNextHookEx(nullptr, code, wp, lp);
}

static void hook_loop()
{
    SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_TIME_CRITICAL);
    g_tid = GetCurrentThreadId();
    HHOOK hk = SetWindowsHookExW(WH_KEYBOARD_LL, kb_proc, GetModuleHandleW(nullptr), 0);
    UINT_PTR timer_id = SetTimer(nullptr, 0, 2000, nullptr);
    MSG msg{};
    while (g_run.load() && GetMessageW(&msg, nullptr, 0, 0) > 0) {
        if (msg.message == WM_TIMER && msg.wParam == timer_id) {
            if (!hk) {
                hk = SetWindowsHookExW(WH_KEYBOARD_LL, kb_proc, GetModuleHandleW(nullptr), 0);
            }
            continue;
        }
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    if (timer_id) KillTimer(nullptr, timer_id);
    if (hk) UnhookWindowsHookEx(hk);
}

std::vector<std::string> find_evdev_devices_by_name(const std::string&) { return {"WIN32_KB"}; }

std::vector<EvdevDevice> open_evdev_devices(const std::vector<std::string>& p)
{
    if (p.empty()) return {};
    int fd = 0;
    bool start_thr = false;
    {
        std::lock_guard<std::mutex> lk(g_mu);
        fd = g_next_fd++;
        g_queues[fd] = {};
        if (!g_run.exchange(true)) {
            start_thr = true;
        }
    }
    if (start_thr) {
        if (g_thr.joinable()) g_thr.join();
        g_thr = std::thread(hook_loop);
    }
    return {{fd, "WIN32_KB"}};
}

void flush_evdev_devices(const std::vector<EvdevDevice>& d)
{
    std::lock_guard<std::mutex> lk(g_mu);
    for (const auto& dev : d) {
        auto it = g_queues.find(dev.fd);
        if (it != g_queues.end()) it->second.clear();
    }
}

bool wait_for_evdev_event(const std::vector<EvdevDevice>& d, EvdevEvent& ev, std::size_t& idx, int ms)
{
    if (d.empty()) return false;
    const int fd = d[0].fd;
    std::unique_lock<std::mutex> lk(g_mu);
    auto pred = [fd] {
        auto it = g_queues.find(fd);
        return it == g_queues.end() || !it->second.empty();
    };
    if (ms < 0) g_cv.wait(lk, pred);
    else if (!g_cv.wait_for(lk, std::chrono::milliseconds(ms), pred)) return false;
    auto it = g_queues.find(fd);
    if (it == g_queues.end() || it->second.empty()) return false;
    ev = it->second.front();
    it->second.pop_front();
    idx = 0;
    return true;
}

void close_evdev_devices(std::vector<EvdevDevice>& d)
{
    bool stop_thr = false;
    {
        std::lock_guard<std::mutex> lk(g_mu);
        for (const auto& dev : d) {
            g_queues.erase(dev.fd);
        }
        if (g_queues.empty() && g_run.exchange(false)) {
            stop_thr = true;
        }
    }
    d.clear();
    if (stop_thr) {
        if (g_tid) PostThreadMessageW(g_tid, WM_QUIT, 0, 0);
        if (g_thr.joinable()) g_thr.join();
    }
}

bool init_key_injector() { return true; }

bool inject_key_event(uint16_t code, bool pressed)
{
    INPUT input{};
    input.type = INPUT_KEYBOARD;
    evdev_to_win_scan(code, input.ki.wScan, input.ki.dwFlags);
    input.ki.wVk = 0;
    if (!pressed) input.ki.dwFlags |= KEYEVENTF_KEYUP;
    return SendInput(1, &input, sizeof(INPUT)) == 1;
}

void close_key_injector() {}
