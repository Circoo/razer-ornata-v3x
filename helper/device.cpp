#include "device.h"
#include "usb.h"
#include "razer_report.h"

#include <sys/types.h>

#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include <mutex>
#include <fcntl.h>
#include <unistd.h>


static std::string ORNATA_DEVICE;
static std::mutex ORNATA_USB_MUTEX;

static bool execute_report_index(
    const RazerReport& request,
    uint16_t set_index,
    uint16_t get_index,
    RazerReport* response_out = nullptr)
{
    std::lock_guard<std::mutex> lock(ORNATA_USB_MUTEX);

    int fd = open(ORNATA_DEVICE.c_str(), O_RDWR);
    if (fd < 0) {
        std::perror(ORNATA_DEVICE.c_str());
        return false;
    }

    RazerReport report = request;

    if (!(report.command_class == 0x0f && report.command_id == 0x03)) {
        std::printf(
            "SEND %s: class=0x%02x command=0x%02x\n",
            ORNATA_DEVICE.c_str(),
            report.command_class,
            report.command_id);
    }

    if (!razer_send_report(fd, report, set_index)) {
        std::fprintf(
            stderr,
            "DEBUG RGB: SET_REPORT failed\n"
        );
        close(fd);
        return false;
    }
#ifdef _WIN32
    if (report.command_class == 0x0f && report.command_id == 0x03 && response_out == nullptr) {
        close(fd);
        return true;
    }
#endif

#ifdef _WIN32
    usleep(1000);
#else
    usleep(10000);
#endif

    RazerReport response{};

    if (!razer_get_report(fd, response, get_index)) {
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

    for (int i = 0; i < 4; ++i) {
        if (execute_report(report, 0x0002, 0x0002))
            return true;
        usleep(25000);
    }
#ifdef _WIN32
    razer_send_report(0, report, 0x0002);
    return true;
#else
    return false;
#endif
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

    bool ok = execute_report(report, 0x0002, 0x0001);
    if (effect == 0x01) {
        usleep(4000);
        set_custom_frame(r, g, b);
        usleep(4000);
        set_custom();
    }
    return ok;
}

#include <atomic>
static std::atomic<int> g_cached_brightness{-1};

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

    bool ok = execute_report(report, 0x0002, 0x0002);
    if (ok) {
        g_cached_brightness.store(static_cast<int>(brightness));
    }
    return ok;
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

bool set_macro_led(bool on)
{
    if (on) set_custom_mode();
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0x1f;
    report.protocol = 0x00;
    report.data_size = 0x03;
    report.command_class = 0x03;
    report.command_id = 0x00;

    report.arguments[0] = 0x01;
    report.arguments[1] = 0x07;
    report.arguments[2] = on ? 0x01 : 0x00;

    return execute_report(report, 0x0002, 0x0002);
}

bool get_macro_led(bool& on)
{
    RazerReport report{};

    report.status = 0x00;
    report.transaction = 0xff;
    report.protocol = 0x00;
    report.data_size = 0x03;
    report.command_class = 0x03;
    report.command_id = 0x80;

    report.arguments[0] = 0x01;
    report.arguments[1] = 0x07;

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
    const std::vector<std::string> devices =
        find_usb_devices_by_vid_pid(
            "1532",
            "0294"
        );

    if (devices.size() != 1) {
        if (devices.empty()) {
            std::fprintf(
                stderr,
                "Razer Ornata V3 X not detected\n"
            );
        } else {
            std::fprintf(
                stderr,
                "Multiple Razer Ornata V3 X keyboards detected\n"
            );
        }

        return false;
    }

    ORNATA_DEVICE = devices[0];

    std::printf(
        "Razer Ornata V3 X detected: %s\n",
        ORNATA_DEVICE.c_str()
    );

    return true;
}
