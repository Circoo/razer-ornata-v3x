#include "themes/engine.h"
#include "helper/device.h"
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/ioctl.h>
#include <sys/un.h>
#include <sys/stat.h>
#include <grp.h>

#include <dev/usb/usb.h>
#include <dev/usb/usb_ioctl.h>

#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <fcntl.h>
#include <unistd.h>
#include <signal.h>
#include <string>
#include <dirent.h>
#include <sys/wait.h>

static constexpr size_t RAZER_REPORT_SIZE = 90;

static constexpr const char* SOCKET_PATH =
    "/tmp/razer-ornata.sock";

static constexpr const char* VENDOR_ID = "1532";
static constexpr const char* PRODUCT_ID = "0294";

static std::string ORNATA_DEVICE;

static bool detect_ornata()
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

static constexpr const char* RAINBOW_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-rainbow";

static constexpr const char* BLUE_WHITE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-blue-white";

static constexpr const char* OCEAN_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-ocean";

static constexpr const char* AURORA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-aurora";

static constexpr const char* FIRE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-fire";

static constexpr const char* PURPLE_MAGENTA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-purple-magenta";

static constexpr const char* SUNSET_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-sunset";

static constexpr const char* FOREST_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-forest";

static constexpr const char* ICE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-ice";

static constexpr const char* NEON_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-neon";

static constexpr const char* CYBERPUNK_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-cyberpunk";

static bool shutdown_requested = false;
static pid_t forest_pid = -1;
static pid_t ice_pid = -1;
static pid_t neon_pid = -1;
static pid_t cyberpunk_pid = -1;
static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
static pid_t ocean_pid = -1;
static pid_t aurora_pid = -1;
static pid_t fire_pid = -1;
static pid_t purple_magenta_pid = -1;
static pid_t sunset_pid = -1;

static void stop_ocean();
static void stop_aurora();
static void stop_fire();
static void stop_purple_magenta();
static void stop_sunset();
static void stop_forest();
static void stop_ice();
static void stop_neon();
static void stop_cyberpunk();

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

// ============================================================
// Low-level USB / Razer protocol
// ============================================================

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

static bool send_report_index(
    int fd,
    RazerReport& report,
    uint16_t index)
{
    return usb_control(
        fd,
        0x21,
        0x09,
        0x0300,
        index,
        &report,
        RAZER_REPORT_SIZE);
}

static bool get_report_index(
    int fd,
    RazerReport& report,
    uint16_t index)
{
    return usb_control(
        fd,
        0xA1,
        0x01,
        0x0300,
        index,
        &report,
        RAZER_REPORT_SIZE);
}

static bool execute_report_index(
    const char* device,
    RazerReport& request,
    uint16_t set_index,
    uint16_t get_index)
{
    int fd = open(device, O_RDWR);

    if (fd < 0)
        return false;

    request.crc = calculate_crc(request);

    std::fprintf(
        stderr,
        "SEND index=%04x class=%02x command=%02x "
        "data=%02x %02x %02x %02x %02x %02x %02x %02x "
        "crc=%02x\n",
        set_index,
        request.command_class,
        request.command_id,
        request.arguments[0],
        request.arguments[1],
        request.arguments[2],
        request.arguments[3],
        request.arguments[4],
        request.arguments[5],
        request.arguments[6],
        request.arguments[7],
        request.crc);

    bool ok = send_report_index(fd, request, set_index);

    if (ok) {
        usleep(10000);

        RazerReport response {};

        std::fprintf(stderr, "GET index=%04x\n", get_index);

        ok = get_report_index(fd, response, get_index);

        std::fprintf(stderr, "GET completed\n");

        if (ok) {
            std::fprintf(
                stderr,
                "RESPONSE status=%02x transaction=%02x class=%02x command=%02x\n",
                response.status,
                response.transaction,
                response.command_class,
                response.command_id);

            ok =
                response.status == 0x02 &&
                response.transaction == request.transaction &&
                response.command_class == request.command_class &&
                response.command_id == request.command_id;
        }
    }

    close(fd);

    return ok;
}

static bool execute_report(
    const char* device,
    RazerReport& request,
    uint16_t value,
    uint16_t index)
{
    if (execute_report_index(
            device,
            request,
            value,
            index))
        return true;

    if (!detect_ornata())
        return false;

    return execute_report_index(
        ORNATA_DEVICE.c_str(),
        request,
        value,
        index);
}

// ============================================================
// Device operations
// ============================================================

static bool set_color(
    uint8_t r,
    uint8_t g,
    uint8_t b)
{
    RazerReport request {};

    request.status = 0x00;
    request.transaction = 0x1F;
    request.protocol = 0x00;
    request.data_size = 0x09;
    request.command_class = 0x0F;
    request.command_id = 0x02;

    request.arguments[0] = 0x00;
    request.arguments[1] = 0x05;
    request.arguments[2] = 0x01;
    request.arguments[3] = 0x00;
    request.arguments[4] = 0x00;
    request.arguments[5] = 0x01;
    request.arguments[6] = r;
    request.arguments[7] = g;
    request.arguments[8] = b;

    return execute_report(
    ORNATA_DEVICE.c_str(),
    request,
    0x0002,
    0x0002);
}

static bool set_custom_mode()
{
    RazerReport request {};

    request.transaction = 0x1F;
    request.protocol = 0x00;
    request.data_size = 0x02;
    request.command_class = 0x00;
    request.command_id = 0x04;

    request.arguments[0] = 0x03;
    request.arguments[1] = 0x00;
    request.arguments[2] = 0x08;
    request.arguments[3] = 0x00;
    request.arguments[4] = 0x00;
    request.arguments[5] = 0x00;

    return execute_report(
    ORNATA_DEVICE.c_str(),
    request,
    0x0002,
    0x0002);
}

static bool set_custom_frame(
    uint8_t r,
    uint8_t g,
    uint8_t b)
{
    RazerReport request {};

    request.transaction = 0x1F;
    request.protocol = 0x00;
    request.data_size = 0x47;
    request.command_class = 0x0F;
    request.command_id = 0x03;

    request.arguments[2] = 0x00;
    request.arguments[3] = 0x00;
    request.arguments[4] = 0x00;
    request.arguments[5] = r;
    request.arguments[6] = g;
    request.arguments[7] = b;

    return execute_report(
    ORNATA_DEVICE.c_str(),
    request,
    0x0001,
    0x0001);
}

static bool set_custom()
{
    RazerReport request {};

    request.transaction = 0x1F;
    request.protocol = 0x00;
    request.data_size = 0x0C;
    request.command_class = 0x0F;
    request.command_id = 0x02;

    request.arguments[0] = 0x00;
    request.arguments[1] = 0x00;
    request.arguments[2] = 0x08;

    return execute_report(
    ORNATA_DEVICE.c_str(),
    request,
    0x0002,
    0x0002);
}

static bool set_effect(uint8_t effect, uint8_t r, uint8_t g, uint8_t b)
{
    RazerReport request {};

    request.status = 0x00;
    request.transaction = 0x1F;
    request.protocol = 0x00;
    request.data_size = (effect == 0x01) ? 0x09 : 0x0c;
    request.command_class = 0x0F;
    request.command_id = 0x02;

    request.arguments[0] = 0x00;
    request.arguments[1] = 0x05;
    request.arguments[2] = effect;
    request.arguments[3] = 0x00;
    request.arguments[4] = 0x00;

    if (effect == 0x01) {
        request.arguments[5] = 0x01;
        request.arguments[6] = r;
        request.arguments[7] = g;
        request.arguments[8] = b;

    } else {
        request.arguments[5] = 0x00;
    }

    return execute_report(
    ORNATA_DEVICE.c_str(),
    request,
    0x0002,
    0x0001);
}

static bool set_brightness(uint8_t brightness)
{
    RazerReport request {};

    request.status = 0x00;
    request.transaction = 0x1F;
    request.protocol = 0x00;
    request.data_size = 0x03;
    request.command_class = 0x0F;
    request.command_id = 0x04;

    request.arguments[0] = 0x01;
    request.arguments[1] = 0x05;
    request.arguments[2] = brightness;

    return execute_report(
    ORNATA_DEVICE.c_str(),
    request,
    0x0002,
    0x0002);
}

static bool set_backlight(bool on)
{
    RazerReport request {};

    request.status = 0x00;
    request.transaction = 0x1F;
    request.protocol = 0x00;
    request.data_size = 0x03;
    request.command_class = 0x03;
    request.command_id = 0x00;

    request.arguments[0] = 0x01;
    request.arguments[1] = 0x05;
    request.arguments[2] = on ? 0x01 : 0x00;

    return execute_report(
    ORNATA_DEVICE.c_str(),
    request,
    0x0002,
    0x0002);
}


static bool set_game_led(bool on)
{
    RazerReport request {};

    request.status = 0x00;
    request.transaction = 0x1F;
    request.protocol = 0x00;
    request.data_size = 0x03;
    request.command_class = 0x03;
    request.command_id = 0x00;

    request.arguments[0] = 0x01;
    request.arguments[1] = 0x08;
    request.arguments[2] = on ? 0x01 : 0x00;

    return execute_report(
    ORNATA_DEVICE.c_str(),
    request,
    0x0002,
    0x0002);
}


// ============================================================
// Custom Rainbow process
// ============================================================

static void stop_rainbow()
{
    if (rainbow_pid <= 0)
        return;

    if (kill(rainbow_pid, SIGTERM) == 0) {
        waitpid(rainbow_pid, nullptr, 0);
    }

    rainbow_pid = -1;
}

static void stop_blue_white()
{
    if (blue_white_pid <= 0)
        return;

    if (kill(blue_white_pid, SIGTERM) == 0) {
        waitpid(blue_white_pid, nullptr, 0);
    }

    blue_white_pid = -1;
}

static bool start_blue_white(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            BLUE_WHITE_PROGRAM,
            BLUE_WHITE_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    blue_white_pid = pid;

    return true;
}

static void stop_ocean()
{
    if (ocean_pid <= 0)
        return;

    if (kill(ocean_pid, SIGTERM) == 0) {
        waitpid(ocean_pid, nullptr, 0);
    }

    ocean_pid = -1;
}

static bool start_ocean(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            OCEAN_PROGRAM,
            OCEAN_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    ocean_pid = pid;

    return true;
}

static void stop_aurora()
{
    if (aurora_pid <= 0)
        return;

    if (kill(aurora_pid, SIGTERM) == 0) {
        waitpid(aurora_pid, nullptr, 0);
    }

    aurora_pid = -1;
}

static void stop_fire()
{
    if (fire_pid <= 0)
        return;

    if (kill(fire_pid, SIGTERM) == 0) {
        waitpid(fire_pid, nullptr, 0);
    }

    fire_pid = -1;
}

static bool start_fire(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            FIRE_PROGRAM,
            FIRE_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    fire_pid = pid;

    return true;
}

static void stop_purple_magenta()
{
    if (purple_magenta_pid <= 0)
        return;

    if (kill(purple_magenta_pid, SIGTERM) == 0) {
        waitpid(purple_magenta_pid, nullptr, 0);
    }

    purple_magenta_pid = -1;
}

static void stop_sunset()
{
    if (sunset_pid <= 0)
        return;

    if (kill(sunset_pid, SIGTERM) == 0) {
        waitpid(sunset_pid, nullptr, 0);
    }

    sunset_pid = -1;
}

static void stop_forest()
{
    if (forest_pid <= 0)
        return;

    if (kill(forest_pid, SIGTERM) == 0) {
        waitpid(forest_pid, nullptr, 0);
    }

    forest_pid = -1;
}

static void stop_ice()
{
    if (ice_pid <= 0)
        return;

    if (kill(ice_pid, SIGTERM) == 0) {
        waitpid(ice_pid, nullptr, 0);
    }

    ice_pid = -1;
}

static bool start_ice(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            ICE_PROGRAM,
            ICE_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    ice_pid = pid;

    return true;
}

static void stop_neon()
{
    if (neon_pid <= 0)
        return;

    if (kill(neon_pid, SIGTERM) == 0) {
        waitpid(neon_pid, nullptr, 0);
    }

    neon_pid = -1;
}

static bool start_neon(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            NEON_PROGRAM,
            NEON_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    neon_pid = pid;

    return true;
}

static void stop_cyberpunk()
{
    if (cyberpunk_pid <= 0)
        return;

    if (kill(cyberpunk_pid, SIGTERM) == 0) {
        waitpid(cyberpunk_pid, nullptr, 0);
    }

    cyberpunk_pid = -1;
}

static bool start_cyberpunk(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            CYBERPUNK_PROGRAM,
            CYBERPUNK_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    cyberpunk_pid = pid;

    return true;
}

static bool start_purple_magenta(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            PURPLE_MAGENTA_PROGRAM,
            PURPLE_MAGENTA_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    purple_magenta_pid = pid;

    return true;
}

static bool start_sunset(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            SUNSET_PROGRAM,
            SUNSET_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    sunset_pid = pid;

    return true;
}

static bool start_forest(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            FOREST_PROGRAM,
            FOREST_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    forest_pid = pid;

    return true;
}

static bool start_aurora(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            AURORA_PROGRAM,
            AURORA_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    aurora_pid = pid;

    return true;
}

static bool start_rainbow(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    stop_fire();

    stop_purple_magenta();
    stop_sunset();
    stop_forest();
    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            RAINBOW_PROGRAM,
            RAINBOW_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    rainbow_pid = pid;

    return true;
}


// ============================================================
// Socket / command utilities
// ============================================================

static bool send_reply(int fd, const char* reply)
{
    size_t length = std::strlen(reply);

    return write(fd, reply, length) ==
           static_cast<ssize_t>(length);
}

static bool parse_hex(
    const char* text,
    uint8_t& value)
{
    char* end = nullptr;

    unsigned long number =
        std::strtoul(text, &end, 16);

    if (*text == '\0' ||
        *end != '\0' ||
        number > 0xff)
        return false;

    value = static_cast<uint8_t>(number);
    return true;
}

static bool parse_decimal(
    const char* text,
    uint8_t& value)
{
    char* end = nullptr;

    unsigned long number =
        std::strtoul(text, &end, 10);

    if (*text == '\0' ||
        *end != '\0' ||
        number > 255)
        return false;

    value = static_cast<uint8_t>(number);
    return true;
}

// ============================================================
// Command dispatch
// ============================================================

static void handle_command(
    int client_fd,
    char* command)
{
    char* saveptr = nullptr;

    char* operation =
        strtok_r(command, " \t\r\n", &saveptr);

    if (operation == nullptr) {
        send_reply(client_fd, "ERROR empty command\n");
        return;
    }

    if (std::strcmp(operation, "status") == 0) {
        send_reply(client_fd, "STATUS_OK\n");
        return;
    }

    if (std::strcmp(operation, "theme") == 0) {
        char* name =
            strtok_r(nullptr, " \t\r\n", &saveptr);
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (name == nullptr || speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing theme name or speed\n");
            return;
        }

        if (start_theme(name, speed))
            send_reply(client_fd,
                "THEME_OK\n");
        else
            send_reply(client_fd,
                "ERROR theme failed\n");

        return;
    }

    if (std::strcmp(operation, "stop") == 0) {
        stop_theme();
        send_reply(client_fd, "STOP_OK\n");
        return;
    }
	if (std::strcmp(operation, "shutdown") == 0) {
		stop_theme();
		send_reply(client_fd, "SHUTDOWN_OK\n");
		shutdown_requested = true;
		return;
	}
    if (std::strcmp(operation, "shutdown") == 0) {
        stop_theme();
        send_reply(client_fd, "SHUTDOWN_OK\n");
        shutdown_requested = true;
        return;
    }
    if (std::strcmp(operation, "color") == 0) {
        char* sr =
            strtok_r(nullptr, " \t\r\n", &saveptr);
        char* sg =
            strtok_r(nullptr, " \t\r\n", &saveptr);
        char* sb =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        uint8_t r;
        uint8_t g;
        uint8_t b;

        if (sr == nullptr ||
            sg == nullptr ||
            sb == nullptr ||
            !parse_hex(sr, r) ||
            !parse_hex(sg, g) ||
            !parse_hex(sb, b)) {
            send_reply(client_fd,
                "ERROR invalid color\n");
            return;
        }

        if (set_color(r, g, b))
            send_reply(client_fd, "COLOR_OK\n");
        else
            send_reply(client_fd, "ERROR color failed\n");

        return;
    }

    if (std::strcmp(operation, "custom-mode") == 0) {
        if (set_custom_mode())
            send_reply(client_fd, "CUSTOM_MODE_OK\n");
        else
            send_reply(client_fd, "ERROR custom mode failed\n");
        return;
    }

    if (std::strcmp(operation, "custom-frame") == 0) {
        char* sr = strtok_r(nullptr, " \t\r\n", &saveptr);
        char* sg = strtok_r(nullptr, " \t\r\n", &saveptr);
        char* sb = strtok_r(nullptr, " \t\r\n", &saveptr);

        if (sr == nullptr || sg == nullptr || sb == nullptr) {
            send_reply(client_fd, "ERROR invalid color\n");
            return;
        }

        unsigned long r = std::strtoul(sr, nullptr, 16);
        unsigned long g = std::strtoul(sg, nullptr, 16);
        unsigned long b = std::strtoul(sb, nullptr, 16);

        if (r > 255 ||
        g > 255 ||
        b > 255) {
            send_reply(client_fd, "ERROR invalid color\n");
            return;
        }

        if (set_custom_frame(
                static_cast<uint8_t>(r),
                static_cast<uint8_t>(g),
                static_cast<uint8_t>(b))) {
            send_reply(client_fd, "CUSTOM_FRAME_OK\n");
        } else {
            send_reply(client_fd, "ERROR custom frame failed\n");
        }

        return;
    }

    if (std::strcmp(operation, "set-custom") == 0) {
        if (set_custom())
            send_reply(client_fd, "SET_CUSTOM_OK\n");
        else
            send_reply(client_fd, "ERROR set custom failed\n");
        return;
    }


    if (std::strcmp(operation, "rainbow") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing rainbow speed\n");
            return;
        }

            if (start_theme("Rainbow", speed))
                send_reply(client_fd,
                    "RAINBOW_OK\n");
            else
                send_reply(client_fd,
                    "ERROR rainbow failed\n");

            return;
    }

    if (std::strcmp(operation, "blue-white") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing blue-white speed\n");
            return;
        }

        if (start_theme("Blue-White", speed))
            send_reply(client_fd,
                "BLUE_WHITE_OK\n");
        else
            send_reply(client_fd,
                "ERROR blue-white failed\n");

        return;
    }

    if (std::strcmp(operation, "rainbow-stop") == 0) {
        stop_rainbow();

        send_reply(client_fd,
            "RAINBOW_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "blue-white-stop") == 0) {
        stop_blue_white();

        send_reply(client_fd,
            "BLUE_WHITE_STOP_OK\n");

        return;
    }


    if (std::strcmp(operation, "ocean") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing ocean speed\n");
            return;
        }

        if (start_theme("Ocean", speed))
            send_reply(client_fd,
                "OCEAN_OK\n");
        else
            send_reply(client_fd,
                "ERROR ocean failed\n");

        return;
    }

    if (std::strcmp(operation, "ocean-stop") == 0) {
        stop_ocean();

        send_reply(client_fd,
            "OCEAN_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "aurora") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing aurora speed\n");
            return;
        }

        if (start_theme("Aurora", speed))
            send_reply(client_fd,
                "AURORA_OK\n");
        else
            send_reply(client_fd,
                "ERROR aurora failed\n");

        return;
    }

    if (std::strcmp(operation, "aurora-stop") == 0) {
        stop_aurora();

        send_reply(client_fd,
            "AURORA_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "fire") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing fire speed\n");
            return;
        }

        if (start_theme("Fire", speed))
            send_reply(client_fd,
                "FIRE_OK\n");
        else
            send_reply(client_fd,
                "ERROR fire failed\n");

        return;
    }

    if (std::strcmp(operation, "fire-stop") == 0) {
        stop_fire();

        send_reply(client_fd,
            "FIRE_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "purple-magenta") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing purple-magenta speed\n");
            return;
        }

        if (start_purple_magenta(speed))
            send_reply(client_fd,
                "PURPLE_MAGENTA_OK\n");
        else
            send_reply(client_fd,
                "ERROR purple-magenta failed\n");

        return;
    }

    if (std::strcmp(operation, "purple-magenta-stop") == 0) {
        stop_purple_magenta();

        send_reply(client_fd,
            "PURPLE_MAGENTA_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "forest") == 0) {
    char* speed =
        strtok_r(nullptr, " \t\r\n", &saveptr);

    if (speed == nullptr) {
        send_reply(client_fd,
            "ERROR missing forest speed\n");
        return;
    }

    if (start_forest(speed))
        send_reply(client_fd,
            "FOREST_OK\n");
    else
        send_reply(client_fd,
            "ERROR forest failed\n");

    return;
    }

    if (std::strcmp(operation, "forest-stop") == 0) {
        stop_forest();

        send_reply(client_fd,
            "FOREST_STOP_OK\n");

       return;
    }


    if (std::strcmp(operation, "ice") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing ice speed\n");
            return;
        }

        if (start_ice(speed))
            send_reply(client_fd,
                "ICE_OK\n");
        else
            send_reply(client_fd,
                "ERROR ice failed\n");

        return;
    }

    if (std::strcmp(operation, "ice-stop") == 0) {
        stop_ice();

        send_reply(client_fd,
            "ICE_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "neon") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing neon speed\n");
            return;
        }

        if (start_neon(speed))
            send_reply(client_fd,
                "NEON_OK\n");
        else
            send_reply(client_fd,
                "ERROR neon failed\n");

        return;
    }

    if (std::strcmp(operation, "neon-stop") == 0) {
        stop_neon();

        send_reply(client_fd,
            "NEON_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "cyberpunk") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing cyberpunk speed\n");
            return;
        }

        if (start_cyberpunk(speed))
            send_reply(client_fd,
                "CYBERPUNK_OK\n");
        else
            send_reply(client_fd,
                "ERROR cyberpunk failed\n");

        return;
    }

    if (std::strcmp(operation, "cyberpunk-stop") == 0) {
        stop_cyberpunk();

        send_reply(client_fd,
            "CYBERPUNK_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "sunset") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing sunset speed\n");
            return;
        }

        if (start_sunset(speed))
            send_reply(client_fd,
                "SUNSET_OK\n");
        else
            send_reply(client_fd,
                "ERROR sunset failed\n");

        return;
    }

    if (std::strcmp(operation, "sunset-stop") == 0) {
        stop_sunset();

        send_reply(client_fd,
            "SUNSET_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "brightness") == 0) {
        char* value_text =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        uint8_t value;

        if (value_text == nullptr ||
            !parse_decimal(value_text, value)) {
            send_reply(client_fd,
                "ERROR invalid brightness\n");
            return;
        }

        if (set_brightness(value))
            send_reply(client_fd, "BRIGHTNESS_OK\n");
        else
            send_reply(client_fd,
                "ERROR brightness failed\n");

        return;
    }

if (std::strcmp(operation, "backlight") == 0) {
    char* state = strtok_r(nullptr, " \t\r\n", &saveptr);

    if (state == nullptr) {
        send_reply(client_fd, "ERROR missing backlight state\n");
        return;
    }

    bool on = std::strcmp(state, "on") == 0;

    if (set_backlight(on))
        send_reply(client_fd, "BACKLIGHT_OK\n");
    else
        send_reply(client_fd, "ERROR backlight failed\n");

    return;
}


if (std::strcmp(operation, "game-led") == 0) {
    char* state = strtok_r(nullptr, " \t\r\n", &saveptr);

    if (state == nullptr) {
        send_reply(client_fd, "ERROR missing game-led state\n");
        return;
    }

    bool on = std::strcmp(state, "on") == 0;

    if (set_game_led(on))
        send_reply(client_fd, "GAME_LED_OK\n");
    else
        send_reply(client_fd, "ERROR game-led failed\n");

    return;
}

    if (std::strcmp(operation, "effect") == 0) {
        char* effect =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (effect == nullptr) {
            send_reply(client_fd,
                "ERROR missing effect\n");
            return;
        }

        uint8_t effect_id;

    if (std::strcmp(effect, "none") == 0)
        effect_id = 0x00;
    else if (std::strcmp(effect, "static") == 0)
        effect_id = 0x01;
    else if (std::strcmp(effect, "spectrum") == 0)
        effect_id = 0x03;
    else if (std::strcmp(effect, "breathing") == 0)
    effect_id = 0x02;

        else {
            send_reply(client_fd,
                "ERROR unknown effect\n");
            return;
        }

                uint8_t r = 0;
        uint8_t g = 0;
        uint8_t b = 0;

        if (effect_id == 0x01) {
            char* sr = strtok_r(nullptr, " \t\r\n", &saveptr);
            char* sg = strtok_r(nullptr, " \t\r\n", &saveptr);
            char* sb = strtok_r(nullptr, " \t\r\n", &saveptr);

            if (sr == nullptr ||
                sg == nullptr ||
                sb == nullptr ||
                !parse_hex(sr, r) ||
                !parse_hex(sg, g) ||
                !parse_hex(sb, b)) {
                send_reply(client_fd,
                    "ERROR invalid color\n");
                return;
            }
        }

        if (set_effect(effect_id, r, g, b))
            send_reply(client_fd, "EFFECT_OK\n");
        else
            send_reply(client_fd,
                "ERROR effect failed\n");

        return;
    }

    send_reply(client_fd, "ERROR unknown command\n");
}

// ============================================================
// Unix socket server
// ============================================================

int main()
{
    if (!detect_ornata())
        return 1;

    int server_fd =
        socket(AF_UNIX, SOCK_STREAM, 0);

    if (server_fd < 0) {
        std::perror("socket");
        return 1;
    }

    struct sockaddr_un address {};

    address.sun_family = AF_UNIX;

    std::strncpy(
        address.sun_path,
        SOCKET_PATH,
        sizeof(address.sun_path) - 1);

        if (bind(
            server_fd,
            reinterpret_cast<struct sockaddr*>(&address),
            sizeof(address)) < 0) {

        if (errno == EADDRINUSE) {
            std::fprintf(
                stderr,
                "Razer Ornata helper is already running\n");
        } else {
            std::perror("bind");
        }

        close(server_fd);
        return 1;
    }

    if (listen(server_fd, 5) < 0) {
        std::perror("listen");
        close(server_fd);
        unlink(SOCKET_PATH);
        return 1;
    }

    struct group *razer_group = getgrnam("razer");

    if (razer_group == nullptr) {
        std::perror("getgrnam");
        close(server_fd);
        unlink(SOCKET_PATH);
        return 1;
    }

    if (chown(SOCKET_PATH, 0, razer_group->gr_gid) < 0) {
        std::perror("chown");
        close(server_fd);
        unlink(SOCKET_PATH);
        return 1;
    }

    if (chmod(SOCKET_PATH, 0660) < 0) {
        std::perror("chmod");
        close(server_fd);
        unlink(SOCKET_PATH);
        return 1;
    }

    std::printf(
        "Razer Ornata helper ready\n"
        "Socket: %s\n",
        SOCKET_PATH);

    while (true) {
        int client_fd =
            accept(server_fd, nullptr, nullptr);

        if (client_fd < 0) {
            if (errno == EINTR)
                continue;

            std::perror("accept");
            break;
        }

        std::printf("Client connected\n");
        std::fflush(stdout);

        char buffer[256];

        ssize_t count =
            read(client_fd,
                 buffer,
                 sizeof(buffer) - 1);

        std::printf(
            "read() returned: %zd\n",
            count);
        std::fflush(stdout);

		if (count > 0) {
            buffer[count] = '\0';

            std::printf(
                "Received command: [%s]\n",
                buffer);
            std::fflush(stdout);

            handle_command(client_fd, buffer);
        }

        close(client_fd);

        if (shutdown_requested)
            break;
    }

    close(server_fd);
    unlink(SOCKET_PATH);

    return 0;
}
