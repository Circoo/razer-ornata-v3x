#pragma once

#include <cstdint>
#include <cstring>
#include <unistd.h>
#include <dev/usb/usb.h>
#include <dev/usb/usb_ioctl.h>
#include "../razer-common/razer_report.h"

namespace theme_usb {

inline uint8_t crc(const RazerReport& r) {
    uint8_t c = 0;
    const auto* b = reinterpret_cast<const uint8_t*>(&r);
    for (int i = 2; i <= 87; ++i) c ^= b[i];
    return c;
}

inline bool usb_control(int fd, uint8_t req_type, uint8_t req, uint16_t val, uint16_t idx, void* data, uint16_t len) {
    struct usb_ctl_request ur{};
    ur.ucr_request.bmRequestType = req_type;
    ur.ucr_request.bRequest = req;
    USETW(ur.ucr_request.wValue, val);
    USETW(ur.ucr_request.wIndex, idx);
    USETW(ur.ucr_request.wLength, len);
    ur.ucr_data = data;
    return ioctl(fd, USB_DO_REQUEST, &ur) >= 0;
}

inline bool send_color(int fd, uint8_t r, uint8_t g, uint8_t b) {
    RazerReport frame{};
    frame.transaction = 0x1f;
    frame.data_size = 0x47;
    frame.command_class = 0x0f;
    frame.command_id = 0x03;
    frame.arguments[5] = r;
    frame.arguments[6] = g;
    frame.arguments[7] = b;
    frame.crc = crc(frame);
    if (!usb_control(fd, 0x21, 0x09, 0x0300, 0x0001, &frame, sizeof(frame))) return false;
    usleep(2500);
    RazerReport apply{};
    apply.transaction = 0x1f;
    apply.data_size = 0x0c;
    apply.command_class = 0x0f;
    apply.command_id = 0x02;
    apply.arguments[2] = 0x08;
    apply.crc = crc(apply);
    return usb_control(fd, 0x21, 0x09, 0x0300, 0x0002, &apply, sizeof(apply));
}

}  // namespace theme_usb
