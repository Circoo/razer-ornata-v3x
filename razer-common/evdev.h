#ifndef COMMON_EVDEV_H
#define COMMON_EVDEV_H

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>
#include <sys/time.h>

struct EvdevEvent {
    struct timeval time;
    uint16_t type;
    uint16_t code;
    int32_t value;
};

struct EvdevDevice {
    int fd;
    std::string path;
};

std::vector<std::string> find_evdev_devices_by_name(
    const std::string& name
);

std::vector<EvdevDevice> open_evdev_devices(
    const std::vector<std::string>& paths
);

void flush_evdev_devices(
    const std::vector<EvdevDevice>& devices
);

bool wait_for_evdev_event(
    const std::vector<EvdevDevice>& devices,
    EvdevEvent& event,
    std::size_t& device_index,
    int timeout_ms
);

void close_evdev_devices(
    std::vector<EvdevDevice>& devices
);

// Virtual keyboard playback (uinput on FreeBSD, SendInput on Windows)
bool init_key_injector();
bool inject_key_event(uint16_t code, bool pressed);
bool inject_raw_evdev_event(uint16_t type, uint16_t code, int32_t value);
void close_key_injector();

#endif
