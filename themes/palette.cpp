#include "palette.h"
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
#include <cmath>
#include <cstring>
#include <string>
#include <fcntl.h>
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

static pid_t palette_pid = -1;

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
    uint8_t r,
    uint8_t g,
    uint8_t b,
    uint8_t transaction)
{
    RazerReport report{};

    report.transaction = transaction;
    report.protocol = 0x00;
    report.data_size = 0x08;
    report.command_class = 0x0f;
    report.command_id = 0x03;

    report.arguments[2] = 0x00;
    report.arguments[3] = 0x00;
    report.arguments[4] = 0x00;

    report.arguments[5] = r;
    report.arguments[6] = g;
    report.arguments[7] = b;

    report.crc = crc(report);

    return usb_control(fd, &report);
}

static bool reopen_device(
    int& fd,
    std::string& device)
{
    if (fd >= 0) {
        close(fd);
        fd = -1;
    }

    for (int attempt = 0; attempt < 120; ++attempt) {

        if (detect_ornata(device)) {
            fd = open(device.c_str(), O_RDWR);

            if (fd >= 0) {
                std::fprintf(
                    stderr,
                    "Razer Ornata V3 X recovered on %s.\n",
                    device.c_str());

                return true;
            }
        }

        usleep(250000);
    }

    return false;
}

static unsigned int speed_delay(const char* speed)
{
    if (std::strcmp(speed, "very-slow") == 0)
        return 150000;

    if (std::strcmp(speed, "slow") == 0)
        return 120000;

    if (std::strcmp(speed, "normal") == 0)
        return 100000;

    if (std::strcmp(speed, "fast") == 0)
        return 75000;

    if (std::strcmp(speed, "very-fast") == 0) {
        std::fprintf(
            stderr,
            "WARNING: Very Fast produces rapidly changing visual "
            "effects around 16.7 frames/sec. This may pose a "
            "photosensitivity/seizure risk for susceptible people. "
            "Use at your own risk.\n\n");

        return 60000;
    }

    return 0;
}

struct HSVColor {
    double h;
    double s;
    double v;
};

static HSVColor rgb_to_hsv(
    const PaletteColor& color)
{
    double r = color.r / 255.0;
    double g = color.g / 255.0;
    double b = color.b / 255.0;

    double max_value =
        std::fmax(r, std::fmax(g, b));

    double min_value =
        std::fmin(r, std::fmin(g, b));

    double delta = max_value - min_value;

    HSVColor result{};

    result.v = max_value;

    if (delta == 0.0) {
        result.h = 0.0;
        result.s = 0.0;
        return result;
    }

    result.s = delta / max_value;

    if (max_value == r) {
        result.h =
            60.0 * std::fmod(
                (g - b) / delta,
                6.0);
    } else if (max_value == g) {
        result.h =
            60.0 * (((b - r) / delta) + 2.0);
    } else {
        result.h =
            60.0 * (((r - g) / delta) + 4.0);
    }

    if (result.h < 0.0)
        result.h += 360.0;

    return result;
}

static PaletteColor hsv_to_rgb(
    const HSVColor& color)
{
    double h = color.h;

    while (h < 0.0)
        h += 360.0;

    while (h >= 360.0)
        h -= 360.0;

    double s = color.s;
    double v = color.v;

    double c = v * s;
    double x =
        c * (
            1.0 -
            std::fabs(
                std::fmod(h / 60.0, 2.0) - 1.0));

    double m = v - c;

    double r = 0.0;
    double g = 0.0;
    double b = 0.0;

    if (h < 60.0) {
        r = c;
        g = x;
    } else if (h < 120.0) {
        r = x;
        g = c;
    } else if (h < 180.0) {
        g = c;
        b = x;
    } else if (h < 240.0) {
        g = x;
        b = c;
    } else if (h < 300.0) {
        r = x;
        b = c;
    } else {
        r = c;
        b = x;
    }

    PaletteColor result{};

    result.r = static_cast<uint8_t>(
        std::lround((r + m) * 255.0));

    result.g = static_cast<uint8_t>(
        std::lround((g + m) * 255.0));

    result.b = static_cast<uint8_t>(
        std::lround((b + m) * 255.0));

    return result;
}

static PaletteColor interpolate_hsv(
    const PaletteColor& start,
    const PaletteColor& end,
    double t)
{
    HSVColor from = rgb_to_hsv(start);
    HSVColor to = rgb_to_hsv(end);

    if (from.s == 0.0 && to.s != 0.0)
        from.h = to.h;

    if (to.s == 0.0 && from.s != 0.0)
        to.h = from.h;

    double hue_distance = to.h - from.h;

    while (hue_distance > 180.0)
        hue_distance -= 360.0;

    while (hue_distance < -180.0)
        hue_distance += 360.0;

    HSVColor result{};

    result.h =
        from.h + hue_distance * t;

    result.s =
        from.s + (to.s - from.s) * t;

    result.v =
        from.v + (to.v - from.v) * t;

    return hsv_to_rgb(result);
}

struct HSLColor {
    double h;
    double s;
    double l;
};

static HSLColor rgb_to_hsl(
    const PaletteColor& color)
{
    double r = color.r / 255.0;
    double g = color.g / 255.0;
    double b = color.b / 255.0;

    double max_value =
        std::fmax(r, std::fmax(g, b));

    double min_value =
        std::fmin(r, std::fmin(g, b));

    double delta = max_value - min_value;

    HSLColor result{};

    result.l =
        (max_value + min_value) / 2.0;

    if (delta == 0.0) {
        result.h = 0.0;
        result.s = 0.0;
        return result;
    }


    result.s =
        delta /
        (1.0 - std::fabs(2.0 * result.l - 1.0));

    if (max_value == r) {
        result.h =
            60.0 * std::fmod(
                (g - b) / delta,
                6.0);
    } else if (max_value == g) {
        result.h =
            60.0 * (((b - r) / delta) + 2.0);
    } else {
        result.h =
            60.0 * (((r - g) / delta) + 4.0);
    }

    if (result.h < 0.0)
        result.h += 360.0;

    return result;
}

static double hsl_hue_to_rgb(
    double p,
    double q,
    double t)
{
    while (t < 0.0)
        t += 1.0;

    while (t > 1.0)
        t -= 1.0;

    if (t < 1.0 / 6.0)
        return p + (q - p) * 6.0 * t;

    if (t < 1.0 / 2.0)
        return q;

    if (t < 2.0 / 3.0)
        return p + (q - p) *
            (2.0 / 3.0 - t) * 6.0;

    return p;
}

static PaletteColor hsl_to_rgb(
    const HSLColor& color)
{
    double h = color.h;

    while (h < 0.0)
        h += 360.0;

    while (h >= 360.0)
        h -= 360.0;

    double s = color.s;
    double l = color.l;

    double r;
    double g;
    double b;

    if (s == 0.0) {
        r = l;
        g = l;
        b = l;
    } else {
        double q;

        if (l < 0.5)
            q = l * (1.0 + s);
        else
            q = l + s - l * s;

        double p = 2.0 * l - q;
        double hue = h / 360.0;

        r = hsl_hue_to_rgb(
            p, q, hue + 1.0 / 3.0);

        g = hsl_hue_to_rgb(
            p, q, hue);

        b = hsl_hue_to_rgb(
            p, q, hue - 1.0 / 3.0);
    }

    PaletteColor result{};

    result.r = static_cast<uint8_t>(
        std::lround(r * 255.0));

    result.g = static_cast<uint8_t>(
        std::lround(g * 255.0));

    result.b = static_cast<uint8_t>(
        std::lround(b * 255.0));

    return result;
}

static PaletteColor interpolate_hsl(
    const PaletteColor& start,
    const PaletteColor& end,
    double t)
{
    HSLColor from = rgb_to_hsl(start);
    HSLColor to = rgb_to_hsl(end);

    if (from.s == 0.0 && to.s != 0.0)
        from.h = to.h;

    if (to.s == 0.0 && from.s != 0.0)
        to.h = from.h;

    double hue_distance = to.h - from.h;

    while (hue_distance > 180.0)
        hue_distance -= 360.0;

    while (hue_distance < -180.0)
        hue_distance += 360.0;

    HSLColor result{};

    result.h =
        from.h + hue_distance * t;

    result.s =
        from.s + (to.s - from.s) * t;

    result.l =
        from.l + (to.l - from.l) * t;

    return hsl_to_rgb(result);
}


bool run_palette(
    const PaletteColor* colors,
    unsigned int count,
    const char* speed,
    const char* interpolation)
{
    if (colors == nullptr ||
        count < 1 ||
        count > 10)
        return false;

    unsigned int delay = speed_delay(speed);

    if (delay == 0)
        return false;

    if (std::strcmp(interpolation, "rgb") != 0 &&
        std::strcmp(interpolation, "hsv") != 0 &&
        std::strcmp(interpolation, "hsl") != 0)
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

    std::printf(
        "Palette: %u colors\n"
        "Speed: %s\n",
        count,
        speed);

    uint8_t transaction = 0x1f;

    for (;;) {

        if (count == 1) {
            if (!send_color(
                    fd,
                    colors[0].r,
                    colors[0].g,
                    colors[0].b,
                    transaction++)) {

                std::fprintf(
                    stderr,
                    "Razer Ornata V3 X disconnected. "
                    "Waiting for reconnect...\n");

                if (!reopen_device(fd, device)) {
                    std::fprintf(
                        stderr,
                        "Unable to recover Razer Ornata V3 X.\n");

                    return false;
                }

                if (!send_color(
                        fd,
                        colors[0].r,
                        colors[0].g,
                        colors[0].b,
                        transaction++)) {

                    std::fprintf(
                        stderr,
                        "SET_REPORT failed after recovery.\n");

                    close(fd);
                    return false;
                }
            }

            usleep(delay);
            continue;
        }

        for (unsigned int segment = 0;
             segment < count;
             ++segment) {

            unsigned int next =
                (segment + 1) % count;

            for (unsigned int step = 0;
                 step <= 50;
                 ++step) {

                double t =
                    static_cast<double>(step) / 50.0;

                PaletteColor frame{};

                if (std::strcmp(interpolation, "rgb") == 0) {
                    frame.r = static_cast<uint8_t>(
                        colors[segment].r +
                        (colors[next].r -
                         colors[segment].r) * t);

                    frame.g = static_cast<uint8_t>(
                        colors[segment].g +
                        (colors[next].g -
                         colors[segment].g) * t);

                    frame.b = static_cast<uint8_t>(
                        colors[segment].b +
                        (colors[next].b -
                         colors[segment].b) * t);
                } else if (std::strcmp(interpolation, "hsv") == 0) {
                    frame = interpolate_hsv(
                        colors[segment],
                        colors[next],
                        t);
                } else {
                    frame = interpolate_hsl(
                        colors[segment],
                        colors[next],
                        t);
                }

                uint8_t r = frame.r;
                uint8_t g = frame.g;
                uint8_t b = frame.b;

                if (!send_color(
                        fd,
                        r,
                        g,
                        b,
                        transaction++)) {

                    std::fprintf(
                        stderr,
                        "Razer Ornata V3 X disconnected. "
                        "Waiting for reconnect...\n");

                    if (!reopen_device(fd, device)) {
                        std::fprintf(
                            stderr,
                            "Unable to recover Razer Ornata V3 X.\n");

                        return false;
                    }

                    if (!send_color(
                            fd,
                            r,
                            g,
                            b,
                            transaction++)) {

                        std::fprintf(
                            stderr,
                            "SET_REPORT failed after recovery.\n");

                        close(fd);
                        return false;
                    }
                }

                usleep(delay);
            }
        }
    }

    close(fd);
    return true;
}

bool start_palette(
    const PaletteColor* colors,
    unsigned int count,
    const char* speed,
    const char* interpolation)
{
    stop_palette();

    if (colors == nullptr ||
        count < 1 ||
        count > 10)
        return false;

    if (speed_delay(speed) == 0)
        return false;

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        if (run_palette(
                colors,
                count,
                speed,
                interpolation))
            _exit(0);

        _exit(1);
    }

    palette_pid = pid;

    return true;
}

void stop_palette()
{
    if (palette_pid <= 0)
        return;

    kill(palette_pid, SIGTERM);
    waitpid(palette_pid, nullptr, 0);

    palette_pid = -1;
}
