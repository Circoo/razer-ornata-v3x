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

static void prepare_report(
    RazerReport& report,
    uint8_t transaction,
    uint8_t command_class,
    uint8_t command_id,
    uint8_t data_size)
{
    std::memset(&report, 0, sizeof(report));

    report.status = 0x00;
    report.transaction = transaction;
    report.protocol = 0x00;
    report.data_size = data_size;
    report.command_class = command_class;
    report.command_id = command_id;

    report.crc = calculate_crc(report);
}

static void dump_report(const char* name, const RazerReport& report)
{
    const auto* data =
        reinterpret_cast<const uint8_t*>(&report);

    std::printf("\n%s:\n", name);

    for (size_t i = 0; i < RAZER_REPORT_SIZE; ++i) {
        if ((i % 16) == 0)
            std::printf("%04zx: ", i);

        std::printf("%02x ", data[i]);

        if ((i % 16) == 15 || i == RAZER_REPORT_SIZE - 1)
            std::printf("\n");
    }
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

static bool send_report(int fd, const RazerReport& report)
{
    return usb_control(
        fd,
        0x21,       // Host → Interface, Class
        0x09,       // SET_REPORT
        0x0300,     // Feature report
        0x0002,     // Ornata V3 X vendor interface
        const_cast<RazerReport*>(&report),
        RAZER_REPORT_SIZE);
}

static bool get_report(int fd, RazerReport& report)
{
    return usb_control(
        fd,
        0xA1,       // Device → Interface, Class
        0x01,       // GET_REPORT
        0x0300,     // Feature report
        0x0002,     // Ornata V3 X vendor interface
        &report,
        RAZER_REPORT_SIZE);
}

int main()
{
    constexpr const char* DEVICE = "/dev/ugen1.5";

    int fd = open(DEVICE, O_RDWR);

    if (fd < 0) {
        std::fprintf(stderr,
            "Unable to open %s: %s\n",
            DEVICE,
            std::strerror(errno));
        return 1;
    }

    /* Razer standard firmware-version command test:
     *
     * command class = 0x03
     * command ID    = 0x80
     * data size     = 0x03
     */

    RazerReport request {};

    prepare_report(
        request,
        0x1F,   // Ornata V3 X transaction ID
        0x0F,   // Extended matrix class
        0x02,   // Matrix effect command
        0x09);  // 9-byte argument payload

    // Static effect, backlight, red
    request.arguments[0] = 0x01;  // VARSTORE
    request.arguments[1] = 0x05;  // BACKLIGHT_LED
    request.arguments[2] = 0x01;  // STATIC effect
    request.arguments[3] = 0x00;
    request.arguments[4] = 0x00;
    request.arguments[5] = 0x01;
    request.arguments[6] = 0xFF;  // R
    request.arguments[7] = 0x00;  // G
    request.arguments[8] = 0x00;  // B

    request.crc = calculate_crc(request);

    std::printf("Razer Ornata V3 X native protocol test\n");
    std::printf("--------------------------------\n");
    std::printf("Device: %s\n", DEVICE);
    std::printf("Interface: 2\n");
    std::printf("Command: 0x0f / 0x02\n");
    std::printf("Effect: Static\n");
    std::printf("Color: Red (ff 00 00)\n");

    dump_report("Request", request);

    for (int attempt = 1; attempt <= 10; ++attempt) {
        std::printf("\n========== ATTEMPT %d / 10 ==========\n", attempt);

        if (attempt == 1 && !send_report(fd, request)) {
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

        dump_report("Response", response);

        std::printf("\nDecoded response:\n");
        std::printf("  status:        0x%02x\n", response.status);
        std::printf("  transaction:   0x%02x\n", response.transaction);
        std::printf("  remaining:     0x%02x%02x\n", response.remaining_hi, response.remaining_lo);
        std::printf("  protocol:      0x%02x\n", response.protocol);
        std::printf("  data size:     0x%02x\n", response.data_size);
        std::printf("  command class: 0x%02x\n", response.command_class);
        std::printf("  command ID:    0x%02x\n", response.command_id);

        std::printf("  arguments:");
        for (size_t i = 0; i < response.data_size; ++i)
            std::printf(" %02x", response.arguments[i]);
        std::printf("\n");

        std::printf("  CRC:            0x%02x\n", response.crc);
        std::printf("  CRC calculated: 0x%02x\n", calculate_crc(response));

        if (response.status == 0x02 &&
            response.command_class == request.command_class &&
            response.command_id == request.command_id) {

            std::printf("\nResult: SUCCESS\n");
            close(fd);
            return 0;
        }

        std::printf("\nResult: no matching successful response.\n");

        if (attempt < 10)
            usleep(10000);
    }

    std::printf("\nResult: FAILED after 5 attempts.\n");

    close(fd);
    return 1;
}
