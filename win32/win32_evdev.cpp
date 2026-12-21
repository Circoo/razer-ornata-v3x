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

static bool is_ext_vk(int vk)
{
    switch (vk) {
        case VK_RCONTROL: case VK_RMENU: case VK_INSERT: case VK_DELETE:
        case VK_HOME: case VK_END: case VK_PRIOR: case VK_NEXT:
        case VK_LEFT: case VK_RIGHT: case VK_UP: case VK_DOWN:
        case VK_DIVIDE: case VK_LWIN: case VK_RWIN: case VK_APPS:
            return true;
        default: return false;
    }
}

static void key_scan_loop()
{
    SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_HIGHEST);
    bool down[256]{};
    uint16_t vk_to_ev[256]{};
    for (int vk = 8; vk <= 254; ++vk) {
        if (vk == VK_SHIFT || vk == VK_CONTROL || vk == VK_MENU || vk == VK_F9) continue;
        UINT sc = MapVirtualKeyW(static_cast<UINT>(vk), MAPVK_VK_TO_VSC);
        if (sc != 0) {
            uint16_t ev = win_scan_to_evdev(sc, is_ext_vk(vk));
            if (ev != 0 && ev != 67) vk_to_ev[vk] = ev;
        }
    }
    for (int vk = 8; vk <= 254; ++vk) {
        if (vk_to_ev[vk] != 0) down[vk] = (GetAsyncKeyState(vk) & 0x8000) != 0;
    }
    while (g_run.load()) {
        bool pushed = false;
        for (int vk = 8; vk <= 254; ++vk) {
            const uint16_t ev_code = vk_to_ev[vk];
            if (ev_code == 0) continue;
            const SHORT st = GetAsyncKeyState(vk);
            const bool is_down = (st & 0x8000) != 0;
            const bool was_tapped = (st & 0x0001) != 0;
            if (is_down != down[vk] || (was_tapped && !is_down)) {
                down[vk] = is_down;
                EvdevEvent ev{}; ev.type = 1; ev.code = ev_code; ev.value = (is_down || was_tapped) ? 1 : 0;
                std::lock_guard<std::mutex> lk(g_mu);
                if (g_q.size() < 256) { g_q.push_back(ev); pushed = true; }
            }
        }
        if (pushed) g_cv.notify_one();
        std::this_thread::sleep_for(std::chrono::milliseconds(2));
    }
}

std::vector<std::string> find_evdev_devices_by_name(const std::string&) { return {"WIN32_KB"}; }

std::vector<EvdevDevice> open_evdev_devices(const std::vector<std::string>& p)
{
    if (p.empty()) return {};
    if (!g_run.exchange(true)) g_thr = std::thread(key_scan_loop);
    std::lock_guard<std::mutex> lk(g_mu);
    g_q.clear();
    return {{1, "WIN32_KB"}};
}

void flush_evdev_devices(const std::vector<EvdevDevice>&) { std::lock_guard<std::mutex> lk(g_mu); g_q.clear(); }

bool wait_for_evdev_event(const std::vector<EvdevDevice>& d, EvdevEvent& ev, std::size_t& idx, int ms)
{
    if (d.empty()) return false;
    std::unique_lock<std::mutex> lk(g_mu);
    auto pred = [] { return !g_q.empty(); };
    if (ms < 0) g_cv.wait(lk, pred);
    else if (!g_cv.wait_for(lk, std::chrono::milliseconds(ms), pred)) return false;
    ev = g_q.front(); g_q.pop_front(); idx = 0;
    return true;
}

void close_evdev_devices(std::vector<EvdevDevice>& d)
{
    d.clear();
    if (g_run.exchange(false) && g_thr.joinable()) g_thr.join();
}

bool init_key_injector() { return true; }

bool inject_key_event(uint16_t code, bool pressed)
{
    INPUT input{};
    input.type = INPUT_KEYBOARD;
    evdev_to_win_scan(code, input.ki.wScan, input.ki.dwFlags);
    UINT ext_scan = input.ki.wScan | ((input.ki.dwFlags & KEYEVENTF_EXTENDEDKEY) ? 0xE000 : 0);
    input.ki.wVk = static_cast<WORD>(MapVirtualKeyW(ext_scan, MAPVK_VSC_TO_VK_EX));
    if (!pressed) input.ki.dwFlags |= KEYEVENTF_KEYUP;
    return SendInput(1, &input, sizeof(INPUT)) == 1;
}

void close_key_injector() {}
