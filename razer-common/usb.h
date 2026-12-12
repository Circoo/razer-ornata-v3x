#ifndef COMMON_USB_H
#define COMMON_USB_H

#include <string>
#include <vector>

std::vector<std::string> find_usb_devices_by_vid_pid(
    const std::string& vendor_id,
    const std::string& product_id
);

#endif
