#include "usb.h"

#include <cstdio>
#include <cstring>
#include <dirent.h>
#include <string>
#include <vector>

std::vector<std::string>
find_usb_devices_by_vid_pid(
    const std::string& vendor_id,
    const std::string& product_id
)
{
    std::vector<std::string> devices;

    DIR* dir = opendir("/dev");

    if (!dir)
        return devices;

    while (auto* entry = readdir(dir)) {
        const char* name = entry->d_name;

        if (std::strncmp(name, "ugen", 4) != 0)
            continue;

        const std::string path =
            std::string("/dev/") + name;

        const std::string command =
            "usbconfig -d " + path +
            " dump_device_desc 2>/dev/null";

        FILE* pipe =
            popen(command.c_str(), "r");

        if (!pipe)
            continue;

        char buffer[256]{};

        bool vendor_match = false;
        bool product_match = false;

        while (std::fgets(
            buffer,
            sizeof(buffer),
            pipe
        )) {
            if (std::strstr(
                    buffer,
                    (
                        std::string("idVendor = 0x") +
                        vendor_id
                    ).c_str()
                )) {
                vendor_match = true;
            }

            if (std::strstr(
                    buffer,
                    (
                        std::string("idProduct = 0x") +
                        product_id
                    ).c_str()
                )) {
                product_match = true;
            }
        }

        pclose(pipe);

        if (!vendor_match ||
            !product_match) {
            continue;
        }

        devices.push_back(path);
    }

    closedir(dir);

    return devices;
}
