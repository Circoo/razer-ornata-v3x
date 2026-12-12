#include "razer_report.h"

#include <cstdio>

#include <dev/usb/usb.h>
#include <dev/usb/usb_ioctl.h>

#include <sys/ioctl.h>

uint8_t razer_calculate_crc(
    const RazerReport& report
)
{
    uint8_t crc = 0;

    const uint8_t* bytes =
        reinterpret_cast<const uint8_t*>(
            &report
        );

    for (std::size_t i = 2;
         i <= 87;
         ++i) {
        crc ^= bytes[i];
    }

    return crc;
}

bool razer_usb_control(
    int fd,
    uint8_t request_type,
    uint8_t request,
    uint16_t value,
    uint16_t index,
    void* data,
    uint16_t length
)
{
    struct usb_ctl_request req {};

    req.ucr_data = data;
    req.ucr_actlen = 0;
    req.ucr_addr = 0;

    req.ucr_request.bmRequestType =
        request_type;

    req.ucr_request.bRequest =
        request;

    USETW(
        req.ucr_request.wValue,
        value
    );

    USETW(
        req.ucr_request.wIndex,
        index
    );

    USETW(
        req.ucr_request.wLength,
        length
    );

    if (ioctl(
            fd,
            USB_DO_REQUEST,
            &req
        ) < 0) {

        std::perror(
            "USB_DO_REQUEST"
        );

        return false;
    }

    return req.ucr_actlen == length;
}

bool razer_send_report(
    int fd,
    RazerReport& report,
    uint16_t index
)
{
    report.crc =
        razer_calculate_crc(
            report
        );

    return razer_usb_control(
        fd,
        0x21,
        0x09,
        0x0300,
        index,
        &report,
        RAZER_REPORT_SIZE
    );
}

bool razer_get_report(
    int fd,
    RazerReport& report,
    uint16_t index
)
{
    return razer_usb_control(
        fd,
        0xa1,
        0x01,
        0x0300,
        index,
        &report,
        RAZER_REPORT_SIZE
    );
}
