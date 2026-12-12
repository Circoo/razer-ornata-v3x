#include "device.h"

#include "usb.h"

#include <string>
#include <vector>

bool detect_ornata(std::string& device)
{
    const std::vector<std::string> devices =
        find_usb_devices_by_vid_pid(
            "1532",
            "0294"
        );

    if (devices.size() != 1)
        return false;

    device = devices[0];

    return true;
}
