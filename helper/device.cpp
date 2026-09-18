#include "device.h"

#include <sys/types.h>
#include <sys/ioctl.h>

#include <dev/usb/usb.h>
#include <dev/usb/usb_ioctl.h>

#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <dirent.h>
#include <fcntl.h>
#include <unistd.h>

static constexpr size_t RAZER_REPORT_SIZE = 90;

static constexpr const char* VENDOR_ID = "1532";
static constexpr const char* PRODUCT_ID = "0294";

static std::string ORNATA_DEVICE;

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
    uint8_t crc = 0;

    const uint8_t* bytes =
        reinterpret_cast<const uint8_t*>(&report);

    for (size_t i = 2; i <= 87; ++i)
        crc ^= bytes[i];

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

    req.ucr_request.bmRequestType = request_type;
    req.ucr_request.bRequest = request;
    USETW(req.ucr_request.wValue, value);
    USETW(req.ucr_request.wIndex, index);
    USETW(req.ucr_request.wLength, length);
    req.ucr_data = data;

    if (ioctl(fd, USB_DO_REQUEST, &req) < 0) {
        std::perror("USB_DO_REQUEST");
        return false;
    }

    return true;
}

static bool send_report_index(
    int fd,
    const RazerReport& report,
    uint16_t index)
{
    RazerReport copy = report;
    copy.crc = calculate_crc(copy);

    if (!usb_control(
            fd,
            0x21,
            0x09,
            0x0300,
            index,
            &copy,
            sizeof(copy)))
        return false;

    return true;
}

static bool get_report_index(
    int fd,
    RazerReport& report,
    uint16_t index)
{
    std::memset(&report, 0, sizeof(report));

    if (!usb_control(
            fd,
            0xa1,
            0x01,
            0x0300,
            index,
            &report,
            sizeof(report)))
        return false;

    return true;
}

static bool execute_report_index(
    const RazerReport& request,
    uint16_t set_index,
    uint16_t get_index,
    RazerReport* response_out = nullptr)
{
    int fd = open(ORNATA_DEVICE.c_str(), O_RDWR);
    if (fd < 0) {
        std::perror(ORNATA_DEVICE.c_str());
        return false;
    }

    RazerReport report = request;
    report.crc = calculate_crc(report);

    std::printf(
        "SEND %s: class=0x%02x command=0x%02x\n",
        ORNATA_DEVICE.c_str(),
        report.command_class,
        report.command_id);

    if (!send_report_index(fd, report, set_index)) {
        std::fprintf(
            stderr,
            "DEBUG RGB: SET_REPORT failed\n"
        );
        close(fd);
        return false;
    }

    usleep(10000);

    RazerReport response{};

    if (!get_report_index(fd, response, get_index)) {
        std::fprintf(
            stderr,
            "DEBUG RGB: GET_REPORT failed\n"
        );
        close(fd);
        return false;
    }

    bool success =
        response.status == 0x02 &&
        response.transaction == report.transaction &&
        response.command_class == report.command_class &&
        response.command_id == report.command_id;

    if (!success) {
        std::fprintf(
            stderr,
            "Razer response validation failed: "
            "status=0x%02x transaction=0x%02x "
            "class=0x%02x command=0x%02x\n",
            response.status,
            response.transaction,
            response.command_class,
            response.command_id);
    }

    if (success && response_out != nullptr)
        *response_out = response;

    close(fd);
    return success;
}

static bool execute_report(
    const RazerReport& request,
    uint16_t set_index,
    uint16_t get_index,
    RazerReport* response_out = nullptr)
{
    if (ORNATA_DEVICE.empty() && !detect_ornata())
        return false;

if (execute_report_index(
        request,
        set_index,
        get_index,
        response_out))
    return true;

    std::fprintf(
        stderr,
        "Razer Ornata V3 X communication failed, re-detecting device\n");

    if (!detect_ornata())
        return false;

    return execute_report_index(
        request,
        set_index,
        get_index,
        response_out);
}

bool set_color(uint8_t r, uint8_t g, uint8_t b)
{
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x09;
    report.command_class = 0x0f;
    report.command_id = 0x02;

    report.arguments[0] = 0x00;
    report.arguments[1] = 0x05;
    report.arguments[2] = 0x01;
    report.arguments[3] = 0x00;
    report.arguments[4] = 0x00;
    report.arguments[5] = 0x01;
    report.arguments[6] = r;
    report.arguments[7] = g;
    report.arguments[8] = b;

    return execute_report(report, 0x0002, 0x0002);
}

bool set_custom_mode()
{
    RazerReport report{};

    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x02;
    report.command_class = 0x00;
    report.command_id = 0x04;

    report.arguments[0] = 0x03;
    report.arguments[1] = 0x00;
    report.arguments[2] = 0x08;
    report.arguments[3] = 0x00;
    report.arguments[4] = 0x00;
    report.arguments[5] = 0x00;

    return execute_report(report, 0x0002, 0x0002);
}

bool set_custom_frame(uint8_t r, uint8_t g, uint8_t b)
{
    RazerReport report{};

    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x47;
    report.command_class = 0x0f;
    report.command_id = 0x03;

    report.arguments[2] = 0x00;
    report.arguments[3] = 0x00;
    report.arguments[4] = 0x00;
    report.arguments[5] = r;
    report.arguments[6] = g;
    report.arguments[7] = b;

    return execute_report(report, 0x0001, 0x0001);
}

bool set_custom()
{
    RazerReport report{};

    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x0c;
    report.command_class = 0x0f;
    report.command_id = 0x02;

    report.arguments[0] = 0x00;
    report.arguments[1] = 0x00;
    report.arguments[2] = 0x08;

    return execute_report(report, 0x0002, 0x0002);
}

bool set_effect(
    uint8_t effect,
    uint8_t r,
    uint8_t g,
    uint8_t b)
{
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = (effect == 0x01) ? 0x09 : 0x0c;
    report.command_class = 0x0f;
    report.command_id = 0x02;

    report.arguments[0] = 0x00;
    report.arguments[1] = 0x05;
    report.arguments[2] = effect;
    report.arguments[3] = 0x00;
    report.arguments[4] = 0x00;

    if (effect == 0x01) {
        report.arguments[5] = 0x01;
        report.arguments[6] = r;
        report.arguments[7] = g;
        report.arguments[8] = b;
    } else {
        report.arguments[5] = 0x00;
    }

    return execute_report(report, 0x0002, 0x0001);
}

bool set_brightness(uint8_t brightness)
{
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x03;
    report.command_class = 0x0f;
    report.command_id = 0x04;

    report.arguments[0] = 0x01;
    report.arguments[1] = 0x05;
    report.arguments[2] = brightness;

    return execute_report(report, 0x0002, 0x0002);
}

bool get_brightness(uint8_t& brightness)
{
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x03;
    report.command_class = 0x0f;
    report.command_id = 0x84;

    report.arguments[0] = 0x01;
    report.arguments[1] = 0x05;

    RazerReport response{};

    if (ORNATA_DEVICE.empty() && !detect_ornata())
        return false;

    bool ok = execute_report(
        report,
        0x0002,
        0x0002,
        &response
    );

    if (!ok)
        return false;

    brightness = response.arguments[2];
    return true;
}

bool set_backlight(bool on)
{
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x03;
    report.command_class = 0x03;
    report.command_id = 0x00;

    report.arguments[0] = 0x01;
    report.arguments[1] = 0x05;
    report.arguments[2] = on ? 0x01 : 0x00;

    return execute_report(report, 0x0002, 0x0002);
}

bool set_game_led(bool on)
{
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x03;
    report.command_class = 0x03;
    report.command_id = 0x00;

    report.arguments[0] = 0x01;
    report.arguments[1] = 0x08;
    report.arguments[2] = on ? 0x01 : 0x00;

    return execute_report(report, 0x0002, 0x0002);
}

bool get_game_led(bool& on)
{
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0xff;
    report.protocol = 0x00;
    report.data_size = 0x03;
    report.command_class = 0x03;
    report.command_id = 0x80;

    report.arguments[0] = 0x01;
    report.arguments[1] = 0x08;

    RazerReport response{};

    if (ORNATA_DEVICE.empty() && !detect_ornata())
        return false;

    bool ok = execute_report(
        report,
        0x0002,
        0x0002,
        &response
    );

    if (!ok)
        return false;

    on = response.arguments[2] != 0x00;
    return true;
}

bool get_rgb(uint8_t& red, uint8_t& green, uint8_t& blue)
{
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x05;
    report.command_class = 0x03;
    report.command_id = 0x81;

    report.arguments[0] = 0x01; // VARSTORE
    report.arguments[1] = 0x05; // BACKLIGHT_LED

    RazerReport response{};

    if (ORNATA_DEVICE.empty() && !detect_ornata())
        return false;

    bool ok = execute_report(
        report,
        0x0002,
        0x0002,
        &response
    );

    if (!ok)
        return false;

    red = response.arguments[2];
    green = response.arguments[3];
    blue = response.arguments[4];

    return true;
}

bool detect_ornata()
{
    ORNATA_DEVICE.clear();

    DIR* dir = opendir("/dev");
    if (!dir) {
        std::perror("opendir /dev");
        return false;
    }

    std::string found_device;

    while (struct dirent* entry = readdir(dir)) {
        if (std::strncmp(entry->d_name, "ugen", 4) != 0)
            continue;

        std::string device =
            std::string("/dev/") + entry->d_name;

        std::string command =
            "usbconfig -d " + device +
            " dump_device_desc 2>/dev/null";

        FILE* pipe = popen(command.c_str(), "r");
        if (!pipe)
            continue;

        char buffer[512];
        std::string output;

        while (std::fgets(buffer, sizeof(buffer), pipe))
            output += buffer;

        pclose(pipe);

        if (output.find(
                std::string("idVendor = 0x") + VENDOR_ID) == std::string::npos)
            continue;

        if (output.find(
                std::string("idProduct = 0x") + PRODUCT_ID) == std::string::npos)
            continue;

        if (!found_device.empty()) {
            std::fprintf(
                stderr,
                "Multiple Razer Ornata V3 X keyboards detected\n");
            closedir(dir);
            return false;
        }

        found_device = device;
    }

    closedir(dir);

    if (found_device.empty()) {
        std::fprintf(
            stderr,
            "Razer Ornata V3 X not detected\n");
        return false;
    }

    ORNATA_DEVICE = found_device;

    std::printf(
        "Razer Ornata V3 X detected: %s\n",
        ORNATA_DEVICE.c_str());

    return true;
}
