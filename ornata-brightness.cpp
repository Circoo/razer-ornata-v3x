#include <sys/types.h>
#include <sys/ioctl.h>
#include "themes/device.h"

#include <dev/usb/usb.h>
#include <dev/usb/usb_ioctl.h>

#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <fcntl.h>
#include <unistd.h>
#include <string>

static constexpr size_t RAZER_REPORT_SIZE = 90;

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

static_assert(sizeof(RazerReport) == RAZER_REPORT_SIZE);

static uint8_t calculate_crc(const RazerReport& report)
{
    const auto* data =
        reinterpret_cast<const uint8_t*>(&report);

    uint8_t crc = 0;

    for (size_t i = 2; i <= 87; ++i)
        crc ^= data[i];

    return crc;
}

static bool usb_control(
    int fd,
    uint8_t request_type,
    uint8_t request,
    uint16_t value,
    uint16_t index,
    void* data,
    uint16_t length)
{
    struct usb_ctl_request req {};

    req.ucr_data = data;
    req.ucr_flags = 0;
    req.ucr_actlen = 0;

    req.ucr_request.bmRequestType = request_type;
    req.ucr_request.bRequest = request;

    USETW(req.ucr_request.wValue, value);
    USETW(req.ucr_request.wIndex, index);
    USETW(req.ucr_request.wLength, length);

    if (ioctl(fd, USB_REQUEST, &req) < 0) {
        std::fprintf(stderr,
            "USB_REQUEST failed: %s\n",
            std::strerror(errno));
        return false;
    }

    return req.ucr_actlen == length;
}

static bool send_report(int fd, RazerReport& report)
{
    return usb_control(
        fd,
        0x21,
        0x09,
        0x0300,
        0x0002,
        &report,
        RAZER_REPORT_SIZE);
}

static bool get_report(int fd, RazerReport& report)
{
    return usb_control(
        fd,
        0xA1,
        0x01,
        0x0300,
        0x0002,
        &report,
        RAZER_REPORT_SIZE);
}

int main(int argc, char* argv[])
{
    if (argc != 2) {
        std::fprintf(stderr,
            "Usage: %s BRIGHTNESS\n"
            "Brightness: 0-255\n",
            argv[0]);
        return 1;
    }

    char* end = nullptr;
    unsigned long value = std::strtoul(argv[1], &end, 10);

    if (*argv[1] == '\0' ||
        *end != '\0' ||
        value > 255) {
        std::fprintf(stderr,
            "Invalid brightness. Use a value from 0 to 255.\n");
        return 1;
    }

    uint8_t brightness = static_cast<uint8_t>(value);

    std::string device;

    if (!detect_ornata(device)) {
        std::fprintf(stderr,
            "Razer Ornata V3 X not detected\n");
        return 1;
    }

    int fd = open(device.c_str(), O_RDWR);

    if (fd < 0) {
        std::fprintf(stderr,
            "Unable to open %s: %s\n",
            device.c_str(),
            std::strerror(errno));
        return 1;
    }

        RazerReport request {};

    request.status = 0x00;
    request.transaction = 0x1F;
    request.protocol = 0x00;
    request.data_size = 0x03;
    request.command_class = 0x0F;
    request.command_id = 0x04;

    request.arguments[0] = 0x01; // VARSTORE
    request.arguments[1] = 0x05; // BACKLIGHT_LED
    request.arguments[2] = brightness;

    request.crc = calculate_crc(request);

    std::printf(
        "Razer Ornata V3 X brightness\n"
        "----------------------------\n"
        "Device:     %s\n"
        "Brightness: %u (0x%02x)\n",
        device.c_str(),
        brightness,
        brightness);

    if (!send_report(fd, request)) {
        std::fprintf(stderr, "SET_REPORT failed.\n");
        close(fd);
        return 1;
    }

    usleep(10000);

    RazerReport response {};

    if (!get_report(fd, response)) {
        std::fprintf(stderr, "GET_REPORT failed.\n");
        close(fd);
        return 1;
    }

    std::printf(
        "Response: status=0x%02x transaction=0x%02x "
        "class=0x%02x command=0x%02x\n",
        response.status,
        response.transaction,
        response.command_class,
        response.command_id);

    if (response.status == 0x02 &&
        response.transaction == request.transaction &&
        response.command_class == request.command_class &&
        response.command_id == request.command_id) {

        std::printf("Result: SUCCESS\n");
        close(fd);
        return 0;
    }

    std::printf("Result: FAILED\n");

    close(fd);
    return 1;
}
