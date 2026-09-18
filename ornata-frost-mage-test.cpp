#include "device.h"

#include <sys/types.h>
#include <sys/ioctl.h>

#include <dev/usb/usb.h>
#include <dev/usb/usb_ioctl.h>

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

static uint8_t crc(const RazerReport& report)
{
    const auto* data =
        reinterpret_cast<const uint8_t*>(&report);

    uint8_t result = 0;

    for (size_t i = 2; i <= 87; ++i)
        result ^= data[i];

    return result;
}

static bool usb_control(int fd, void* data)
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

    report.arguments[5] = r;
    report.arguments[6] = g;
    report.arguments[7] = b;

    report.crc = crc(report);

    return usb_control(fd, &report);
}

struct Color {
    uint8_t r;
    uint8_t g;
    uint8_t b;
};

static bool interpolate(
    int fd,
    const Color& from,
    const Color& to,
    uint8_t& transaction)
{
    static constexpr int STEPS = 30;

    for (int step = 0; step <= STEPS; ++step) {
        uint8_t r = static_cast<uint8_t>(
            from.r + (to.r - from.r) * step / STEPS);

        uint8_t g = static_cast<uint8_t>(
            from.g + (to.g - from.g) * step / STEPS);

        uint8_t b = static_cast<uint8_t>(
            from.b + (to.b - from.b) * step / STEPS);

        if (!send_color(fd, r, g, b, transaction++))
            return false;

        usleep(25000);
    }

    return true;
}

static bool flash(
    int fd,
    const Color& color,
    uint8_t& transaction)
{
    if (!send_color(
        fd,
        color.r,
        color.g,
        color.b,
        transaction++))
        return false;

    usleep(80000);

    return true;
}

int main()
{
    if (!detect_ornata()) {
        std::fprintf(
            stderr,
            "Razer Ornata V3 X not detected.\n");

        return 1;
    }

    const char* device = "/dev/ugen2.3";

    int fd = open(device, O_RDWR);

    if (fd < 0) {
        std::perror(device);
        return 1;
    }

    if (fd < 0) {
        std::perror(device);
        return 1;
    }

    std::printf(
        "Razer Ornata V3 X Warrior palette test\n");
    std::printf(
        "Device: %s\n",
        device);
    std::printf(
        "Fast interpolation + accent flashes\n");
    std::printf(
        "Press Ctrl+C to stop.\n\n");

    const Color dark   = {0x07, 0x1A, 0x2B};
    const Color steel  = {0x16, 0x4B, 0x78};
    const Color ice    = {0x3A, 0xA7, 0xE8};
    const Color cyan   = {0x8D, 0xEB, 0xFF};
    const Color frost  = {0xE8, 0xFF, 0xFF};

    uint8_t transaction = 0x1f;
    
while (true) {

    // Deep frost — idle
    if (!send_color(
        fd,
        dark.r,
        dark.g,
        dark.b,
        transaction++))
        break;

    usleep(1200000);

    // Frozen blue — buildup
    if (!send_color(
        fd,
        steel.r,
        steel.g,
        steel.b,
        transaction++))
        break;

    usleep(2500000);

    // Ice blue — charged
    if (!send_color(
        fd,
        ice.r,
        ice.g,
        ice.b,
        transaction++))
        break;

    usleep(1800000);

    // Ice-white — frost spell impact
    if (!flash(fd, frost, transaction))
        break;

    usleep(600000);

    // Deep frost — recovery
    if (!send_color(
        fd,
        dark.r,
        dark.g,
        dark.b,
        transaction++))
        break;

    usleep(600000);

    // Frost cyan — ice burst
    if (!flash(fd, cyan, transaction))
        break;

    usleep(600000);

    // Frozen blue — buildup
    if (!send_color(
        fd,
        steel.r,
        steel.g,
        steel.b,
        transaction++))
        break;

    usleep(2500000);

    // Frost cyan — ice burst
    if (!flash(fd, cyan, transaction))
        break;

    usleep(600000);

    // Ice blue — charged
    if (!send_color(
        fd,
        ice.r,
        ice.g,
        ice.b,
        transaction++))
        break;

    usleep(1800000);

    // Ice-white — frost spell impact
    if (!flash(fd, frost, transaction))
        break;

    usleep(600000);

    // Deep frost — idle
    if (!send_color(
        fd,
        dark.r,
        dark.g,
        dark.b,
        transaction++))
        break;

    usleep(1200000);
}
    close(fd);

    std::fprintf(
        stderr,
        "\nWarrior test stopped.\n");

    return 0;
}
