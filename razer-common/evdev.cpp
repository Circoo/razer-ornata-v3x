#include "evdev.h"

#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <poll.h>
#include <sys/sysctl.h>
#include <unistd.h>

std::vector<std::string>
find_evdev_devices_by_name(
    const std::string& name
)
{
    std::vector<std::string> devices;

    for (int i = 0; i < 64; ++i) {
        char sysctl_name[64];
        char device_name[256]{};

        std::snprintf(
            sysctl_name,
            sizeof(sysctl_name),
            "kern.evdev.input.%d.name",
            i
        );

        size_t length =
            sizeof(device_name);

        if (sysctlbyname(
                sysctl_name,
                device_name,
                &length,
                nullptr,
                0
            ) != 0) {
            continue;
        }

        device_name[
            sizeof(device_name) - 1
        ] = '\0';

        if (name == device_name) {
            devices.push_back(
                "/dev/input/event" +
                std::to_string(i)
            );
        }
    }

    return devices;
}

std::vector<EvdevDevice>
open_evdev_devices(
    const std::vector<std::string>& paths
)
{
    std::vector<EvdevDevice> devices;

    for (const auto& path : paths) {
        const int fd = open(
            path.c_str(),
            O_RDONLY | O_NONBLOCK
        );

        if (fd < 0)
            continue;

        devices.push_back({
            fd,
            path
        });
    }

    return devices;
}

void flush_evdev_devices(
    const std::vector<EvdevDevice>& devices
)
{
    EvdevEvent event{};

    for (const auto& device : devices) {
        while (true) {
            const ssize_t count =
                read(
                    device.fd,
                    &event,
                    sizeof(event)
                );

            if (count !=
                static_cast<ssize_t>(
                    sizeof(event)
                )) {
                break;
            }
        }
    }
}

bool wait_for_evdev_event(
    const std::vector<EvdevDevice>& devices,
    EvdevEvent& event,
    std::size_t& device_index,
    int timeout_ms
)
{
    if (devices.empty())
        return false;

    std::vector<struct pollfd> poll_fds(
        devices.size()
    );

    for (std::size_t i = 0;
         i < devices.size();
         ++i) {

        poll_fds[i].fd =
            devices[i].fd;

        poll_fds[i].events =
            POLLIN;
    }

    const int ready =
        poll(
            poll_fds.data(),
            poll_fds.size(),
            timeout_ms
        );

    if (ready <= 0)
        return false;

    for (std::size_t i = 0;
         i < devices.size();
         ++i) {

        if ((poll_fds[i].revents &
             POLLIN) == 0) {
            continue;
        }

        const ssize_t count =
            read(
                devices[i].fd,
                &event,
                sizeof(event)
            );

        if (count ==
            static_cast<ssize_t>(
                sizeof(event)
            )) {

            device_index = i;
            return true;
        }
    }

    return false;
}

void close_evdev_devices(
    std::vector<EvdevDevice>& devices
)
{
    for (auto& device : devices) {
        if (device.fd >= 0) {
            close(device.fd);
            device.fd = -1;
        }
    }

    devices.clear();
}
