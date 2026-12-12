# Razer Ornata V3 X Native USB Protocol

## Overview

The Ornata V3 X native driver communicates directly with the keyboard through
the FreeBSD USB generic device interface.

The currently verified implementation detects the Ornata V3 X by
VID:PID `1532:0294` and uses its detected `/dev/ugenX.Y` device path.

The working implementation uses 90-byte Razer HID feature reports and the
FreeBSD USB_REQUEST ioctl.

## Device

The keyboard is accessed through its detected `/dev/ugenX.Y` device path.

The helper currently uses the same detected device for both color and
control operations.

The important discovery during Spectrum testing was that the report could be
accepted successfully through another USB interface, while not changing the
physical keyboard lighting. The same report sent through the working Ornata USB interface
produced the expected lighting change.

See `SPECTRUM.md` for the specific Spectrum interface investigation.

## Report size

All native Razer reports used by the helper are:

    90 bytes

The report is represented by:

    struct RazerReport

with the following layout:

| Field | Size |
|---|---:|
| status | 1 byte |
| transaction | 1 byte |
| remaining_hi | 1 byte |
| remaining_lo | 1 byte |
| protocol | 1 byte |
| data_size | 1 byte |
| command_class | 1 byte |
| command_id | 1 byte |
| arguments | 80 bytes |
| crc | 1 byte |
| reserved | 1 byte |

Total:

    90 bytes

The implementation verifies this at compile time with a static assertion.

## CRC

The report uses an XOR checksum.

The helper calculates the checksum over bytes 2 through 87 inclusive:

    crc = byte[2] XOR byte[3] XOR ... XOR byte[87]

The resulting value is stored in the `crc` field.

The first two bytes, `status` and `transaction`, are therefore not included
in the checksum.

## USB control transfer

The helper sends reports using the FreeBSD `USB_REQUEST` ioctl.

The SET_REPORT request uses:

    bmRequestType = 0x21
    bRequest      = 0x09
    wValue        = 0x0300
    wIndex        = selected interface index
    wLength       = 90

The helper normally sends the report using interface index:

    0x0002

The corresponding GET_REPORT request uses:

    bmRequestType = 0xA1
    bRequest      = 0x01
    wValue        = 0x0300
    wIndex        = selected interface index
    wLength       = 90

The FreeBSD request is performed through:

    ioctl(fd, USB_REQUEST, &req)

The helper requires the actual transfer length to equal the requested
90-byte report length.

## SET followed by GET

The native command sequence is:

1. Open the detected `/dev/ugenX.Y` device.
2. Calculate the report CRC.
3. Send the 90-byte report using SET_REPORT.
4. Wait approximately 10 milliseconds.
5. Request a 90-byte response using GET_REPORT.
6. Check the response status.
7. Check that the response transaction matches the request.
8. Check that the response command class matches the request.
9. Check that the response command ID matches the request.
10. Close the device.

A successful response currently requires:

    status    = 0x02
    transaction = request.transaction
    command_class = request.command_class
    command_id = request.command_id

## Razer command fields

The report header contains:

    protocol
    data_size
    command_class
    command_id

The custom lighting programs currently use the native Razer command class:

    0x0F

Individual command IDs select the requested operation.

For example, the custom color programs use:

    command_class = 0x0F
    command_id    = 0x03

The exact arguments depend on the operation being performed.

## Custom color command

The native custom-color programs send reports with:

    protocol     = 0x00
    data_size    = 0x08
    command_class = 0x0F
    command_id   = 0x03

The RGB values are placed in the report arguments:

    arguments[5] = red
    arguments[6] = green
    arguments[7] = blue

The preceding arguments used by the working implementation are:

    arguments[2] = 0x00
    arguments[3] = 0x00
    arguments[4] = 0x00

The report is then checksummed and sent as a 90-byte SET_REPORT.

## Spectrum command

The verified Spectrum packet is:

    Transaction: 0x1F
    Data size:   0x06
    Class:       0x0F
    Command:     0x02

Arguments:

    01 05 03 00 00 00

The Spectrum report is sent as a 90-byte HID feature report using:

    bmRequestType = 0x21
    bRequest      = 0x09
    wValue        = 0x0300
    wIndex        = 0x0002

The Spectrum implementation was an important protocol discovery because the
packet itself was correct, while the USB interface used by the first native
test was not the interface that controlled the physical lighting.

The working interface is the detected Ornata V3 X USB interface.

The FreeBSD device path is dynamic and appears as `/dev/ugenX.Y`.

See `SPECTRUM.md` for the detailed investigation.

## Transactions and responses

A request contains a transaction value used to correlate the response with
the command.

The helper does not treat a GET_REPORT as successful merely because the USB
transfer itself succeeds.

The returned report must contain:

    status = 0x02

and must match the request's:

    transaction
    command_class
    command_id

This provides a protocol-level success check in addition to the USB ioctl
result.

## Native architecture

The current native control path is:

    GUI
      |
      v
    ornata-gui.py
      |
      | Unix socket
      v
    /tmp/razer-ornata.sock
      |
      v
    ornata-helper
      |
      v
    Native USB feature report
      |
      v
    Detected Ornata USB device
      |
      v
    Razer Ornata V3 X

The animated themes are implemented as native C++ modules and compiled into
`ornata-helper`. The shared theme engine manages animation timing, USB report
updates, and the active theme. The helper handles theme commands through the
Unix socket, so theme changes do not require launching separate theme
executables.

## Safety and scope

This document describes the protocol currently implemented and verified in
the Ornata V3 X project.

It does not claim to document every Razer command, every report field, or
every possible effect supported by the keyboard.

New protocol findings should be added here only after they have been tested
against the physical keyboard.

## Related documentation

`SPECTRUM.md`
    Documents the Spectrum protocol and USB interface discovery.

`THEMES.md`
    Documents the completed custom lighting themes, animation speeds,
    helper commands and verification status.

Additional documentation for building, installation and project architecture
can be added separately.
