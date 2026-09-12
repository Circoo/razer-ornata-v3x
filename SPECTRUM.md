# Razer Ornata V3 X Spectrum

## Working protocol

The Ornata V3 X Spectrum effect uses the OpenRazer extended matrix effect protocol:

```text
Transaction:  0x1F
Data size:    0x06
Class:        0x0F
Command:      0x02
Arguments:    01 05 03 00 00 00
```

The report is sent as a 90-byte HID feature report using:

```text
SET_REPORT: bmRequestType=0x21, bRequest=0x09
wValue=0x0300, wIndex=0x0002
```

## FreeBSD USB interface

The lighting command must be sent through:

```text
/dev/ugen1.4
```

During testing, `/dev/ugen1.5` accepted the report and returned a successful
response, but the physical keyboard did not change lighting.

The same Spectrum report sent through `/dev/ugen1.4` produced the actual
color-cycling Spectrum effect.

## Result

The Spectrum packet itself was correct. The issue was the USB device/interface
used by the FreeBSD native implementation.
