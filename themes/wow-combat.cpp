#include "wow-combat.h"
#include "device.h"

#include <sys/types.h>
#include <sys/ioctl.h>

#include <dev/usb/usb.h>
#include <dev/usb/usb_ioctl.h>

#include <signal.h>
#include <sys/wait.h>
#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <string>
#include <unistd.h>

static constexpr size_t REPORT_SIZE = 90;

struct RazerReport {
    uint8_t status;
    uint8_t transaction;
    uint8_t remaining_hi;
    uint8_t remaining_lo;
    uint8_t protocol;
    uint8_t data_size;
    uint8_t command_class;
    uint8_t command_id;
    uint8_t arguments[80];
    uint8_t crc;
    uint8_t reserved;
};

static_assert(sizeof(RazerReport) == REPORT_SIZE);

static pid_t wow_combat_pid = -1;

static uint8_t crc(const RazerReport& report)
{
    const auto* data =
        reinterpret_cast<const uint8_t*>(&report);

    uint8_t result = 0;

    for (size_t i = 2; i <= 87; ++i)
        result ^= data[i];

    return result;
}

static bool usb_control(
    int fd,
    void* data)
{
    struct usb_ctl_request req {};

    req.ucr_data = data;
    req.ucr_flags = 0;
    req.ucr_actlen = 0;

    req.ucr_request.bmRequestType = 0x21;
    req.ucr_request.bRequest = 0x09;

    USETW(req.ucr_request.wValue, 0x0300);
    USETW(req.ucr_request.wIndex, 0x0001);
    USETW(req.ucr_request.wLength, REPORT_SIZE);

    if (ioctl(fd, USB_REQUEST, &req) < 0)
        return false;

    return req.ucr_actlen == REPORT_SIZE;
}

static bool send_color(
    int fd,
    const PaletteColor& color,
    uint8_t transaction)
{
    RazerReport report{};

    report.transaction = transaction;
    report.protocol = 0x00;
    report.data_size = 0x08;
    report.command_class = 0x0f;
    report.command_id = 0x03;

    report.arguments[5] = color.r;
    report.arguments[6] = color.g;
    report.arguments[7] = color.b;

    report.crc = crc(report);

    return usb_control(fd, &report);
}

static bool hold_solid(
    int fd,
    const PaletteColor& color,
    uint8_t& transaction,
    unsigned int milliseconds,
    double factor)
{
    if (!send_color(fd, color, transaction++))
        return false;

    unsigned int adjusted =
        static_cast<unsigned int>(
            milliseconds * factor);

    usleep(adjusted * 1000);

    return true;
}

static PaletteColor interpolate_color(
    const PaletteColor& from,
    const PaletteColor& to,
    unsigned int step,
    unsigned int steps)
{
    PaletteColor result{};

    result.r =
        static_cast<uint8_t>(
            static_cast<int>(from.r) +
            (
                (static_cast<int>(to.r) -
                 static_cast<int>(from.r)) *
                static_cast<int>(step)
            ) /
            static_cast<int>(steps)
        );

    result.g =
        static_cast<uint8_t>(
            static_cast<int>(from.g) +
            (
                (static_cast<int>(to.g) -
                 static_cast<int>(from.g)) *
                static_cast<int>(step)
            ) /
            static_cast<int>(steps)
        );

    result.b =
        static_cast<uint8_t>(
            static_cast<int>(from.b) +
            (
                (static_cast<int>(to.b) -
                 static_cast<int>(from.b)) *
                static_cast<int>(step)
            ) /
            static_cast<int>(steps)
        );

    return result;
}

static bool transition_and_hold(
    int fd,
    const PaletteColor& from,
    const PaletteColor& to,
    uint8_t& transaction,
    unsigned int milliseconds,
    double factor,
    bool interpolation_enabled,
    unsigned int interpolation_duration)
{
    unsigned int total_ms =
        static_cast<unsigned int>(
            milliseconds * factor);

    if (!interpolation_enabled ||
        interpolation_duration == 0 ||
        total_ms == 0) {

        return hold_solid(
            fd,
            to,
            transaction,
            milliseconds,
            factor);
    }

    unsigned int transition_ms =
        static_cast<unsigned int>(
            interpolation_duration * factor);

    if (transition_ms > total_ms)
        transition_ms = total_ms;

    if (!send_color(fd, from, transaction++))
        return false;

    unsigned int steps =
        transition_ms / 20;

    if (steps < 5)
        steps = 5;

    if (steps > 40)
        steps = 40;

    unsigned int base_delay =
        transition_ms / steps;

    unsigned int remainder =
        transition_ms % steps;

    for (unsigned int step = 1;
         step <= steps;
         ++step) {

        PaletteColor color =
            interpolate_color(
                from,
                to,
                step,
                steps);

        if (!send_color(
                fd,
                color,
                transaction++)) {
            return false;
        }

        unsigned int delay =
            base_delay +
            (step <= remainder ? 1 : 0);

        usleep(delay * 1000);
    }

    unsigned int remaining_ms =
        total_ms - transition_ms;

    if (remaining_ms > 0)
        usleep(remaining_ms * 1000);

    return true;
}

static bool flash(
    int fd,
    const PaletteColor& color,
    uint8_t& transaction,
    bool enabled,
    unsigned int milliseconds)
{
    if (!enabled)
        return true;

    if (!send_color(fd, color, transaction++))
        return false;

    usleep(milliseconds * 1000);

    return true;
}

static bool run_sequence(
    int fd,
    const WowCombatColors& colors,
    uint8_t& transaction,
    double factor)
{
    return
        hold_solid(
            fd,
            colors.dark,
            transaction,
            1200,
            factor) &&

        transition_and_hold(
            fd,
            colors.dark,
            colors.primary,
            transaction,
            2500,
            factor,
            colors.interpolation_enabled,
            colors.interpolation_duration) &&

        transition_and_hold(
            fd,
            colors.primary,
            colors.secondary,
            transaction,
            1800,
            factor,
            colors.interpolation_enabled,
            colors.interpolation_duration) &&

        flash(
            fd,
            colors.accent1,
            transaction,
            colors.accent1_enabled,
            colors.accent1_duration) &&

        hold_solid(
            fd,
            colors.dark,
            transaction,
            600,
            factor) &&

        flash(
            fd,
            colors.accent2,
            transaction,
            colors.accent2_enabled,
            colors.accent2_duration) &&

        transition_and_hold(
            fd,
            colors.dark,
            colors.primary,
            transaction,
            2500,
            factor,
            colors.interpolation_enabled,
            colors.interpolation_duration) &&

        flash(
            fd,
            colors.accent2,
            transaction,
            colors.accent2_enabled,
            colors.accent2_duration) &&

        transition_and_hold(
            fd,
            colors.primary,
            colors.secondary,
            transaction,
            1800,
            factor,
            colors.interpolation_enabled,
            colors.interpolation_duration) &&

        flash(
            fd,
            colors.accent1,
            transaction,
            colors.accent1_enabled,
            colors.accent1_duration) &&

        hold_solid(
            fd,
            colors.dark,
            transaction,
            1200,
            factor);
}

static double speed_factor(const char* speed)
{
    if (std::strcmp(speed, "very-slow") == 0)
        return 3.0;

    if (std::strcmp(speed, "slow") == 0)
        return 1.8;

    if (std::strcmp(speed, "normal") == 0)
        return 1.0;

    if (std::strcmp(speed, "fast") == 0)
        return 0.70;

    if (std::strcmp(speed, "very-fast") == 0)
        return 0.45;

    return 0.0;
}

bool run_wow_combat(
    const WowCombatColors& colors,
    const char* speed)
{
    const double factor = speed_factor(speed);

    if (factor == 0.0)
        return false;

    std::string device;

    if (!detect_ornata(device)) {
        std::fprintf(
            stderr,
            "Unable to detect Razer Ornata V3 X.\n");

        return false;
    }

    int fd = open(device.c_str(), O_RDWR);

    if (fd < 0) {
        std::fprintf(
            stderr,
            "Unable to open %s: %s\n",
            device.c_str(),
            std::strerror(errno));

        return false;
    }

    uint8_t transaction = 0x1f;

    for (;;) {
           if (!run_sequence(
                fd,
                colors,
                transaction,
                factor)) {

            close(fd);

            std::fprintf(
                stderr,
                "Razer Ornata V3 X disconnected.\n");

            return false;
        }
    }
}

static void wow_combat_child(
    WowCombatColors colors,
    std::string speed)
{
    if (run_wow_combat(colors, speed.c_str()))
        _exit(0);

    _exit(1);
}

bool start_wow_combat(
    const WowCombatColors& colors,
    const char* speed)
{
    stop_wow_combat();

    if (speed_factor(speed) == 0.0)
        return false;

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0)
        wow_combat_child(colors, speed);

    wow_combat_pid = pid;

    return true;
}

void stop_wow_combat()
{
    if (wow_combat_pid <= 0)
        return;

    kill(wow_combat_pid, SIGTERM);
    waitpid(wow_combat_pid, nullptr, 0);

    wow_combat_pid = -1;
}
