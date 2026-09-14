#include <sys/types.h>
#include <sys/ioctl.h>

#include <dev/usb/usb.h>
#include <dev/usb/usb_ioctl.h>

#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>
#include <cmath>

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

static void hsv_to_rgb(
    double h,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double c = 1.0;
    double x = 1.0 - std::fabs(
        std::fmod(h / 60.0, 2.0) - 1.0);

    double rd = 0;
    double gd = 0;
    double bd = 0;

    if (h < 60) {
        rd = c;
        gd = x;
    } else if (h < 120) {
        rd = x;
        gd = c;
    } else if (h < 180) {
        gd = c;
        bd = x;
    } else if (h < 240) {
        gd = x;
        bd = c;
    } else if (h < 300) {
        rd = x;
        bd = c;
    } else {
        rd = c;
        bd = x;
    }

    r = static_cast<uint8_t>(rd * 255.0);
    g = static_cast<uint8_t>(gd * 255.0);
    b = static_cast<uint8_t>(bd * 255.0);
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
        std::fprintf(stderr,
            "Unable to open %s: %s\n",
            DEVICE,
            std::strerror(errno));
        return 1;
    }

    std::printf(
        "Razer Ornata V3 X custom rainbow test\n"
        "--------------------------------------\n"
        "Device: %s\n"
        "Speed: %s\n"
        "Delay: %u ms/frame\n"
        "Cycle: approximately %.1f seconds\n"
        "Press Ctrl-C to stop.\n\n",
        DEVICE,
        speed_name,
        delay_us / 1000,
        (120.0 * delay_us) / 1000000.0);

    uint8_t transaction = 0x1f;

    /*
     * 120 steps × 100 ms = approximately 12 seconds.
     */
    for (;;) {
        for (int step = 0; step < 120; ++step) {

            double hue =
                static_cast<double>(step) * 3.0;

            uint8_t r;
            uint8_t g;
            uint8_t b;

            hsv_to_rgb(hue, r, g, b);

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

    close(fd);
    return 0;
}
