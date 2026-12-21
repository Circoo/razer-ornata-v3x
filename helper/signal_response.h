#pragma once

#include <chrono>
#include <cstdint>
#include <thread>

namespace ornata_signal {

struct ResponseConfig {
    unsigned int hold_ms;
    unsigned int decay_ms;
    unsigned int decay_step_ms;
    unsigned int retrigger_dip_ms;
    unsigned int active_poll_ms;
    unsigned int idle_poll_ms;
    unsigned int settle_us;
    double idle_base_ratio;
};

inline ResponseConfig get_response_config(unsigned int flash_ms) {
#ifdef _WIN32
    const unsigned int settle = 500;
    const unsigned int dip = 28;
#else
    const unsigned int settle = 1000;
    const unsigned int dip = 14;
#endif
    const double base_ratio = 0.65;
    if (flash_ms <= 35)  return {26, 45,  16, dip, 4, 40, settle, base_ratio}; // Very Fast
    if (flash_ms <= 65)  return {38, 65,  18, dip, 5, 40, settle, base_ratio}; // Fast
    if (flash_ms <= 110) return {52, 95,  20, dip, 6, 40, settle, base_ratio}; // Normal
    if (flash_ms <= 185) return {72, 145, 22, dip, 6, 40, settle, base_ratio}; // Slow
    return                      {90, 200, 24, dip, 8, 40, settle, base_ratio}; // Very Slow
}

inline unsigned long long now_ms() {
    using namespace std::chrono;
    return static_cast<unsigned long long>(
        duration_cast<milliseconds>(steady_clock::now().time_since_epoch()).count()
    );
}

class FramePacer {
public:
    void reset() {
        has_last_ = false;
        last_send_ms_ = 0;
    }

    bool ready(unsigned long long now, unsigned int min_gap_ms) const {
        return !has_last_ || (now >= last_send_ms_ + min_gap_ms);
    }

    template <typename SendFn>
    bool send(uint8_t r, uint8_t g, uint8_t b, bool force, unsigned int settle_us, SendFn&& fn) {
        if (!force && has_last_ && r == last_r_ && g == last_g_ && b == last_b_) {
            return false;
        }
        fn(r, g, b);
        if (settle_us > 0) {
            std::this_thread::sleep_for(std::chrono::microseconds(settle_us));
        }
        last_r_ = r;
        last_g_ = g;
        last_b_ = b;
        has_last_ = true;
        last_send_ms_ = now_ms();
        return true;
    }

private:
    bool has_last_ = false;
    uint8_t last_r_ = 0;
    uint8_t last_g_ = 0;
    uint8_t last_b_ = 0;
    unsigned long long last_send_ms_ = 0;
};

} // namespace ornata_signal
