#include "evdev.h"
#include <windows.h>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <deque>
#include <mutex>
#include <thread>

static std::mutex g_mu;
static std::condition_variable g_cv;
static std::deque<EvdevEvent> g_q;
static std::atomic<bool> g_run{false};
static DWORD g_tid = 0;
static std::thread g_thr;

static LRESULT CALLBACK kb_proc(int code, WPARAM wp, LPARAM lp) {
    if (code == HC_ACTION) {
        const auto* kb = reinterpret_cast<const KBDLLHOOKSTRUCT*>(lp);
        EvdevEvent ev{}; ev.type = 1; ev.code = (uint16_t)kb->scanCode;
        if (wp == WM_KEYDOWN || wp == WM_SYSKEYDOWN) ev.value = 1;
        else if (wp == WM_KEYUP || wp == WM_SYSKEYUP) ev.value = 0;
        else return CallNextHookEx(nullptr, code, wp, lp);
        { std::lock_guard<std::mutex> lk(g_mu); if (g_q.size() < 256) g_q.push_back(ev); }
        g_cv.notify_one();
    }
    return CallNextHookEx(nullptr, code, wp, lp);
}

static void hook_loop() {
    g_tid = GetCurrentThreadId();
    HHOOK hk = SetWindowsHookExW(WH_KEYBOARD_LL, kb_proc, GetModuleHandleW(nullptr), 0);
    MSG msg{};
    while (g_run.load() && GetMessageW(&msg, nullptr, 0, 0) > 0) { TranslateMessage(&msg); DispatchMessageW(&msg); }
    if (hk) UnhookWindowsHookEx(hk);
}

std::vector<std::string> find_evdev_devices_by_name(const std::string&) { return {"WIN32_KB"}; }
std::vector<EvdevDevice> open_evdev_devices(const std::vector<std::string>& p) {
    if (p.empty()) return {};
    if (!g_run.exchange(true)) g_thr = std::thread(hook_loop);
    return {{1, "WIN32_KB"}};
}
void flush_evdev_devices(const std::vector<EvdevDevice>&) { std::lock_guard<std::mutex> lk(g_mu); g_q.clear(); }
bool wait_for_evdev_event(const std::vector<EvdevDevice>& d, EvdevEvent& ev, std::size_t& idx, int ms) {
    if (d.empty()) return false;
    std::unique_lock<std::mutex> lk(g_mu);
    auto pred = [] { return !g_q.empty(); };
    if (ms < 0) g_cv.wait(lk, pred);
    else if (!g_cv.wait_for(lk, std::chrono::milliseconds(ms), pred)) return false;
    ev = g_q.front(); g_q.pop_front(); idx = 0; return true;
}
void close_evdev_devices(std::vector<EvdevDevice>& d) {
    d.clear();
    if (g_run.exchange(false)) {
        if (g_tid) PostThreadMessageW(g_tid, WM_QUIT, 0, 0);
        if (g_thr.joinable()) g_thr.join();
    }
}
