#pragma once

#include <chrono>
#include <cstdint>
#include <thread>

namespace ornata_signal {

struct SpeedTiming {
    unsigned int hold_ms;
    unsigned int decay_ms;
    unsigned int min_usb_gap_ms;
    unsigned int settle_us;
};

inline SpeedTiming get_speed_timing(unsigned int flash_ms) {
#ifdef _WIN32
    const unsigned int usb_gap = 12;
    const unsigned int settle = 3000;
#else
    const unsigned int usb_gap = 8;
    const unsigned int settle = 1500;
#endif
    if (flash_ms <= 35) return {28, 45, usb_gap, settle};       // Very Fast
    if (flash_ms <= 65) return {40, 65, usb_gap, settle};       // Fast
    if (flash_ms <= 110) return {55, 95, usb_gap, settle};      // Normal
    if (flash_ms <= 185) return {75, 145, usb_gap, settle};     // Slow
    return {95, 200, usb_gap, settle};                          // Very Slow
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
