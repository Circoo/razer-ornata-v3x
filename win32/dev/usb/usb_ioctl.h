#pragma once
#include <cstdint>
#include <cstring>

#define USB_REQUEST 0x5501
#define USB_DO_REQUEST 0x5501

struct RazerReport;
bool razer_send_report(int fd, RazerReport& report, uint16_t index);
bool razer_get_report(int fd, RazerReport& report, uint16_t index);

struct usb_device_request {
    uint8_t bmRequestType;
    uint8_t bRequest;
    uint8_t wValue[2];
    uint8_t wIndex[2];
    uint8_t wLength[2];
};

struct usb_ctl_request {
    int ucr_addr;
    uint16_t ucr_flags;
    void* ucr_data;
    int ucr_actlen;
    struct usb_device_request ucr_request;
};

#define USETW(w, v) do { (w)[0] = (uint8_t)((v) & 0xff); (w)[1] = (uint8_t)(((v) >> 8) & 0xff); } while (0)
#define UGETW(w) ((uint16_t)((w)[0] | ((uint16_t)(w)[1] << 8)))

inline int ioctl(int fd, unsigned long, struct usb_ctl_request* req) {
    if (!req || !req->ucr_data) return -1;
    uint16_t idx = UGETW(req->ucr_request.wIndex);
    uint16_t len = UGETW(req->ucr_request.wLength);
    if (len != 90) return -1;

    uint8_t raw[90];
    std::memcpy(raw, req->ucr_data, 90);
    auto* rep = reinterpret_cast<RazerReport*>(raw);

    bool ok = false;
    if (req->ucr_request.bmRequestType == 0x21) {
        ok = razer_send_report(fd, *rep, idx);
    } else if (req->ucr_request.bmRequestType == 0xa1) {
        ok = razer_get_report(fd, *rep, idx);
        if (ok) std::memcpy(req->ucr_data, raw, 90);
    }
    if (!ok) return -1;
    req->ucr_actlen = 90;
    return 0;
}
