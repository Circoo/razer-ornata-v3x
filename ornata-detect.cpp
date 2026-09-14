#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dirent.h>
#include <string>

static constexpr const char* VENDOR_ID = "1532";
static constexpr const char* PRODUCT_ID = "0294";

int main()
{
    const char* devdir = "/dev";

    DIR* dir = opendir(devdir);
    if (!dir) {
        std::perror("opendir /dev");
        return 1;
    }

    bool found = false;

    while (struct dirent* entry = readdir(dir)) {
        if (std::strncmp(entry->d_name, "ugen", 4) != 0)
            continue;

        std::string device = std::string(devdir) + "/" + entry->d_name;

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

        if (output.find(std::string("idVendor = 0x") + VENDOR_ID) != std::string::npos &&
            output.find(std::string("idProduct = 0x") + PRODUCT_ID) != std::string::npos) {

            std::printf("Razer Ornata V3 X detected\n");
            std::printf("Device: %s\n", device.c_str());
            std::printf("VID:PID: %s:%s\n", VENDOR_ID, PRODUCT_ID);

            found = true;
            break;
        }
    }

    closedir(dir);

    if (!found) {
        std::printf("Razer Ornata V3 X not detected\n");
        return 1;
    }

    return 0;
}
