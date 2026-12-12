#ifndef COMMON_RAZER_REPORT_H
#define COMMON_RAZER_REPORT_H

#include <cstddef>
#include <cstdint>

static constexpr std::size_t RAZER_REPORT_SIZE = 90;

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

static_assert(
    sizeof(RazerReport) == RAZER_REPORT_SIZE
);

uint8_t razer_calculate_crc(
    const RazerReport& report
);

bool razer_usb_control(
    int fd,
    uint8_t request_type,
    uint8_t request,
    uint16_t value,
    uint16_t index,
    void* data,
    uint16_t length
);

bool razer_send_report(
    int fd,
    RazerReport& report,
    uint16_t index
);

bool razer_get_report(
    int fd,
    RazerReport& report,
    uint16_t index
);

#endif
