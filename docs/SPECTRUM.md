# Razer Ornata V3 X Spectrum

## Overview

The Razer Ornata V3 X supports a native Spectrum lighting effect.

The effect was initially investigated by testing the Razer HID feature
report directly through the FreeBSD USB interface.

The final working Spectrum packet is:

```text
Transaction: 0x1f
Data size:   0x06
Class:       0x0f
Command:     0x02

Arguments:
01 05 03 00 00 00
```

The report is sent as a 90-byte HID feature report using:

SET_REPORT: bmRequestType=0x21, bRequest=0x09
wValue=0x0300, wIndex=0x0002

## FreeBSD USB interface

The Spectrum lighting command must be sent through the Ornata V3 X USB
interface corresponding to the working vendor interface.

During the original Spectrum test, the working Ornata V3 X interface appeared as `/dev/ugen1.4`. This is a historical observation, not a permanent device path. The helper now detects the Ornata V3 X by VID:PID `1532:0294` and uses the detected `/dev/ugenX.Y` path.

The FreeBSD device path is dynamic and may change after a USB replug or when
the keyboard is moved to another USB port.

During testing, `/dev/ugen1.5` accepted the report and returned a successful
response, but the physical keyboard did not change lighting.

The same Spectrum report sent through the working interface, which appeared as
`/dev/ugen1.4` during that test, produced the actual color-cycling Spectrum
effect.

## Result

The Spectrum packet itself was correct. The issue was the USB device/interface
used by the FreeBSD native implementation.
