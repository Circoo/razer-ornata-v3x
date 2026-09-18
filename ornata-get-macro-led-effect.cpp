#include <cstdio>
#include <cstdlib>
#include <fcntl.h>
#include <string>
#include <unistd.h>
#include <dev/usb/usb_ioctl.h>

#include "themes/device.h"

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
        std::perror("USB_REQUEST");
        return false;
    }

    return req.ucr_actlen == length;
}

static uint8_t calculate_crc(const RazerReport& report)
{
    const auto* data =
        reinterpret_cast<const uint8_t*>(&report);

    uint8_t crc = 0;

    for (size_t i = 2; i <= 87; ++i)
        crc ^= data[i];

    return crc;
}

static bool set_report(int fd, RazerReport& report)
{
    report.crc = calculate_crc(report);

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

int main()
{
    std::string device;

    if (!detect_ornata(device)) {
        std::fprintf(stderr,
            "Could not uniquely detect Razer Ornata V3 X\n");
        return 1;
    }

    std::printf("Razer Ornata V3 X macro LED effect read\n");
    std::printf("----------------------------------------\n");
    std::printf("Device:      %s\n", device.c_str());
    std::printf("Transaction: 0xff\n");
    std::printf("Class:       0x03\n");
    std::printf("Command:     0x82\n");

    int fd = open(device.c_str(), O_RDWR);

    if (fd < 0) {
        std::perror("open");
        return 1;
    }

    RazerReport request {};

    request.status = 0x00;
    request.transaction = 0xff;
    request.remaining_hi = 0x00;
    request.remaining_lo = 0x00;
    request.protocol = 0x00;
    request.data_size = 0x03;
    request.command_class = 0x03;
    request.command_id = 0x82;

    request.arguments[0] = 0x01;
    request.arguments[1] = 0x07;
    request.arguments[2] = 0x00;

    if (!set_report(fd, request)) {
        close(fd);
        return 1;
    }

    RazerReport response {};

    if (!get_report(fd, response)) {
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

    std::printf(
        "Arguments: %02x %02x %02x\n",
        response.arguments[0],
        response.arguments[1],
        response.arguments[2]);

    std::printf(
        "Macro LED effect: %u\n",
        response.arguments[2]);

    if (response.status == 0x02) {
        std::printf("Result: SUCCESS\n");
        close(fd);
        return 0;
    }

    std::printf("Result: FAILED\n");

    close(fd);
    return 1;
}
