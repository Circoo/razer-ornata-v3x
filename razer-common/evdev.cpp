#include "evdev.h"

#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <poll.h>
#include <sys/sysctl.h>
#include <unistd.h>

#include <cstring>
#include <dev/evdev/input.h>
#include <dev/evdev/uinput.h>
#include <sys/ioctl.h>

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

static int g_uinput_fd = -1;

bool init_key_injector() {
    if (g_uinput_fd >= 0)
        return true;

    g_uinput_fd = open("/dev/uinput", O_WRONLY | O_NONBLOCK);
    if (g_uinput_fd < 0) {
        std::perror("open /dev/uinput");
        return false;
    }

    ioctl(g_uinput_fd, UI_SET_EVBIT, EV_KEY);
    ioctl(g_uinput_fd, UI_SET_EVBIT, EV_SYN);

    // Enable standard keyboard keys (codes 1 to 248)
    for (int key = 1; key < 249; ++key) {
        ioctl(g_uinput_fd, UI_SET_KEYBIT, key);
    }

    struct uinput_setup usetup{};
    usetup.id.bustype = BUS_USB;
    usetup.id.vendor  = 0x1532; // Razer
    usetup.id.product = 0x02a2; // Ornata V3 X Virtual Macro
    std::strncpy(usetup.name, "Razer Ornata V3 X Macro", UINPUT_MAX_NAME_SIZE - 1);

    if (ioctl(g_uinput_fd, UI_DEV_SETUP, &usetup) < 0 ||
        ioctl(g_uinput_fd, UI_DEV_CREATE) < 0) {
        std::perror("uinput setup failed");
        close(g_uinput_fd);
        g_uinput_fd = -1;
        return false;
    }

    // Give the OS a brief moment to register the virtual keyboard
    usleep(50000);
    return true;
}

bool inject_key_event(uint16_t code, bool pressed) {
    if (g_uinput_fd < 0 && !init_key_injector())
        return false;

    struct input_event ev{};
    gettimeofday(&ev.time, nullptr);
    ev.type = EV_KEY;
    ev.code = code;
    ev.value = pressed ? 1 : 0;

    if (write(g_uinput_fd, &ev, sizeof(ev)) != sizeof(ev))
        return false;

    // Send a sync event so the OS processes the keystroke immediately
    struct input_event syn{};
    syn.time = ev.time;
    syn.type = EV_SYN;
    syn.code = SYN_REPORT;
    syn.value = 0;

    return write(g_uinput_fd, &syn, sizeof(syn)) == sizeof(syn);
}

bool inject_raw_evdev_event(uint16_t type, uint16_t code, int32_t value) {
    if (g_uinput_fd < 0 && !init_key_injector())
        return false;

    struct input_event ev{};
    gettimeofday(&ev.time, nullptr);
    ev.type = type;
    ev.code = code;
    ev.value = value;

    if (write(g_uinput_fd, &ev, sizeof(ev)) != sizeof(ev))
        return false;

    struct input_event syn{};
    syn.time = ev.time;
    syn.type = EV_SYN;
    syn.code = SYN_REPORT;
    syn.value = 0;

    return write(g_uinput_fd, &syn, sizeof(syn)) == sizeof(syn);
}

void close_key_injector() {
    if (g_uinput_fd >= 0) {
        ioctl(g_uinput_fd, UI_DEV_DESTROY);
        close(g_uinput_fd);
        g_uinput_fd = -1;
    }
}
