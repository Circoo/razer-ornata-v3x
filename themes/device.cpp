#include "device.h"

#include <cstdio>
#include <cstring>
#include <dirent.h>
#include <string>

static constexpr const char* VENDOR_ID = "0x1532";
static constexpr const char* PRODUCT_ID = "0x0294";

bool detect_ornata(std::string& device)
{
    DIR* dir = opendir("/dev");

    if (!dir)
        return false;

    std::string found;
    unsigned int count = 0;

    while (auto* entry = readdir(dir)) {
        const char* name = entry->d_name;

        if (std::strncmp(name, "ugen", 4) != 0)
            continue;

        std::string path =
            std::string("/dev/") + name;

        std::string command =
            "usbconfig -d " + path +
            " dump_device_desc 2>/dev/null";

        FILE* pipe = popen(command.c_str(), "r");

        if (!pipe)
            continue;

        char buffer[256];

        bool vendor_match = false;
        bool product_match = false;

        while (std::fgets(buffer, sizeof(buffer), pipe)) {
            if (std::strstr(buffer, "idVendor") &&
                std::strstr(buffer, VENDOR_ID))
                vendor_match = true;

            if (std::strstr(buffer, "idProduct") &&
                std::strstr(buffer, PRODUCT_ID))
                product_match = true;
        }

        pclose(pipe);

        if (!vendor_match || !product_match)
            continue;

        found = path;
        ++count;
    }

    closedir(dir);

    if (count != 1)
        return false;

    device = found;

    return true;
}
