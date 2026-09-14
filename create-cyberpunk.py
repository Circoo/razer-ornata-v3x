from pathlib import Path

base = Path.home() / "src/razer-ornata-v3x"
source_path = base / "ornata-custom-cyberpunk.cpp"

source = r'''#include <sys/types.h>
#include <sys/ioctl.h>

#include <dev/usb/usb.h>
#include <dev/usb/usb_ioctl.h>

#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>

static constexpr size_t REPORT_SIZE = 90;
static constexpr const char* DEVICE = "/dev/ugen1.4";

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

    if (ioctl(fd, USB_REQUEST, &req) < 0)
        return false;

    return req.ucr_actlen == length;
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

    return usb_control(
        fd,
        0x21,
        0x09,
        0x0300,
        0x0001,
        &report,
        REPORT_SIZE);
}

int main(int argc, char* argv[])
{
    const char* speed_name = "Normal";
    unsigned int delay_us = 100000;

    if (argc > 1) {
        if (std::strcmp(argv[1], "very-slow") == 0) {
            speed_name = "Very Slow";
            delay_us = 150000;
        } else if (std::strcmp(argv[1], "slow") == 0) {
            speed_name = "Slow";
            delay_us = 120000;
        } else if (std::strcmp(argv[1], "normal") == 0) {
            speed_name = "Normal";
            delay_us = 100000;
        } else if (std::strcmp(argv[1], "fast") == 0) {
            speed_name = "Fast";
            delay_us = 75000;
        } else if (std::strcmp(argv[1], "very-fast") == 0) {
            speed_name = "Very Fast";
            delay_us = 60000;

            std::fprintf(
                stderr,
                "WARNING: Very Fast produces rapidly changing visual effects "
                "around 16.7 frames/sec. This may pose a photosensitivity/"
                "seizure risk for susceptible people. Use at your own risk.\n\n");
        } else {
            std::fprintf(
                stderr,
                "Unknown speed: %s\n"
                "Use: very-slow, slow, normal, fast, very-fast\n",
                argv[1]);
            return 1;
        }
    }

    int fd = open(DEVICE, O_RDWR);

    if (fd < 0) {
        std::fprintf(
            stderr,
            "Unable to open %s: %s\n",
            DEVICE,
            std::strerror(errno));
        return 1;
    }

    std::printf(
        "Razer Ornata V3 X Cyberpunk theme\n"
        "----------------------------------\n"
        "Device: %s\n"
        "Speed: %s\n"
        "Press Ctrl-C to stop.\n\n",
        DEVICE,
        speed_name);

    uint8_t transaction = 0x1f;

    const uint8_t colors[][3] = {
        {  20,   0,  50 },
        { 100,   0, 220 },
        { 220,   0, 180 },
        { 255,  20, 120 },
        {   0, 220, 255 },
        {   0,  80, 255 },
        { 100,   0, 220 },
        {  20,   0,  50 }
    };

    const int color_count = 8;
    const int steps = 50;

    for (;;) {
        for (int segment = 0;
             segment < color_count - 1;
             ++segment) {

            for (int step = 0;
                 step <= steps;
                 ++step) {

                double t =
                    static_cast<double>(step) / steps;

                uint8_t r = static_cast<uint8_t>(
                    colors[segment][0] +
                    (colors[segment + 1][0] -
                     colors[segment][0]) * t);

                uint8_t g = static_cast<uint8_t>(
                    colors[segment][1] +
                    (colors[segment + 1][1] -
                     colors[segment][1]) * t);

                uint8_t b = static_cast<uint8_t>(
                    colors[segment][2] +
                    (colors[segment + 1][2] -
                     colors[segment][2]) * t);

                if (!send_color(
                        fd,
                        r,
                        g,
                        b,
                        transaction++)) {

                    std::fprintf(
                        stderr,
                        "\nSET_REPORT failed.\n");

                    close(fd);
                    return 1;
                }

                usleep(delay_us);
            }
        }
    }

    close(fd);
    return 0;
}
'''

source_path.write_text(source)

print(f"Created {source_path}")
