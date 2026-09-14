# Razer Ornata V3 X Native Tools

Native GhostBSD/FreeBSD tools for controlling the Razer Ornata V3 X
keyboard directly through the FreeBSD USB interface.

This project was developed without depending on the OpenRazer daemon for
the actual keyboard communication.

## Current status

The project currently has:

- Native C++ USB communication
- A persistent native helper daemon
- A Python/Tkinter GUI
- Unix socket communication between GUI and helper
- Eleven completed custom animated lighting themes
- Five animation speeds
- Native Spectrum support
- Native static color and keyboard-control utilities
- Automatic Ornata V3 X USB device detection by VID:PID `1532:0294`
- Automatic device re-detection after USB replug
- Multiple matching Ornata keyboards are rejected rather than selected arbitrarily

All eleven custom themes have been tested at all five supported animation
speeds.

## Custom themes

The completed themes are:

1. Rainbow
2. Blue-White
3. Ocean
4. Aurora
5. Fire
6. Purple-Magenta
7. Sunset
8. Forest
9. Ice
10. Neon
11. Cyberpunk

Each custom theme exists as a standalone C++ program and is also integrated
into `ornata-helper` and `ornata-gui.py`.

See `THEMES.md` for the complete theme documentation.

## Animation speeds

All custom themes support:

| Speed | Delay |
|---|---:|
| Very Slow | 150 ms |
| Slow | 120 ms |
| Normal | 100 ms |
| Fast | 75 ms |
| Very Fast | 60 ms |

Very Fast is approximately 16.7 frames per second.

The standalone programs warn before starting Very Fast because rapidly
changing visual effects can pose a photosensitivity/seizure risk for
susceptible people.

## Architecture

The main control path is:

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
    standalone theme program
      |
      v
    Ornata USB device
      |
      v
    Razer Ornata V3 X

The helper automatically detects the keyboard by VID:PID `1532:0294`.
The `/dev/ugenX.Y` device path may change when the keyboard is moved or
replugged. If a USB operation fails, the helper re-detects the keyboard and
retries the operation.

If more than one matching Ornata V3 X is connected, the helper refuses to
select one automatically.

The helper manages the active custom theme process.

Only one custom theme process is intended to control the keyboard at a time.
Starting a theme stops the other custom theme processes first. This prevents
multiple animation processes from competing for the keyboard and avoids the
flickering observed during earlier development.

## Native USB communication

The native implementation uses the FreeBSD USB API:

    <dev/usb/usb.h>
    <dev/usb/usb_ioctl.h>

Communication is performed with the FreeBSD:

    USB_REQUEST

ioctl.

The Ornata V3 X is detected by:

    VID:PID 1532:0294

The corresponding FreeBSD device path is detected dynamically as:

    /dev/ugenX.Y

The native protocol uses 90-byte Razer HID feature reports.

The report includes:

- transaction
- protocol
- data size
- command class
- command ID
- command arguments
- XOR CRC

The helper verifies the returned status, transaction, command class and
command ID.

See `PROTOCOL.md` for the detailed protocol documentation.

## Spectrum

Native Spectrum support was an important part of the protocol discovery.

The verified Spectrum command uses:

    Transaction: 0x1F
    Data size:   0x06
    Class:       0x0F
    Command:     0x02

with arguments:

    01 05 03 00 00 00

The physical keyboard responds correctly when the report is sent through
the working USB interface.

See `SPECTRUM.md` for the investigation and verified packet details.

## GUI

The current GUI is:

    ornata-gui.py

It provides controls for the native keyboard features implemented by the
project, including the custom theme palette and animation speed selection.

The GUI communicates with the helper through:

    /tmp/razer-ornata.sock

The GUI does not directly manage the USB device for custom animated themes.

There is intentionally no visible Stop button in the current GUI. Theme
processes are managed internally by the helper and GUI control logic.

## Helper

The native helper is:

    ornata-helper.cpp

Build:

    c++ -std=c++17 -Wall -Wextra -o ornata-helper ornata-helper.cpp

Run during development:

    sudo ./ornata-helper

The helper listens on:

    /tmp/razer-ornata.sock

Example:

    printf 'rainbow normal\n' | nc -U /tmp/razer-ornata.sock

A successful response is:

    RAINBOW_OK

Theme stop commands use the corresponding `-stop` command.

## Standalone programs

The custom theme source files use the naming pattern:

    ornata-custom-<theme>.cpp

and their compiled programs use:

    ornata-custom-<theme>

For example:

    ornata-custom-rainbow.cpp
    ornata-custom-rainbow

Standalone programs can be tested independently of the helper.

Example:

    sudo ./ornata-custom-rainbow normal

This standalone-first workflow is intentional. New animation effects are
tested against the physical keyboard before helper and GUI integration.

## Building

The basic build environment is GhostBSD/FreeBSD with a working C++ compiler
and the FreeBSD USB headers.

Build the helper:

    c++ -std=c++17 -Wall -Wextra -o ornata-helper ornata-helper.cpp

Build all custom themes:

    for src in ornata-custom-*.cpp; do
        c++ -std=c++17 -Wall -Wextra -o "${src%.cpp}" "$src" || exit 1
    done

See `BUILD.md` for the complete build and testing workflow.

## Project documentation

### `THEMES.md`

Documents:

- all eleven completed themes
- animation speeds
- theme commands
- theme switching
- architecture
- verification status

### `PROTOCOL.md`

Documents:

- 90-byte report structure
- CRC calculation
- SET_REPORT
- GET_REPORT
- FreeBSD `USB_REQUEST`
- custom color commands
- Spectrum packet
- response validation

### `BUILD.md`

Documents:

- compiler requirements
- helper compilation
- theme compilation
- standalone testing
- helper testing
- development workflow

### `SPECTRUM.md`

Documents the Spectrum protocol discovery and the important USB interface
selection.

## Development principles

The project follows a few important principles:

1. Test native USB communication directly against the physical keyboard.
2. Keep verified protocol code conservative.
3. Test standalone effects before helper integration.
4. Test helper commands before GUI integration.
5. Ensure only one custom animation process controls the keyboard at a time.
6. Preserve working functionality while adding new features.
7. Document verified protocol findings rather than guessing undocumented
   behavior.

## Scope

This is a device-specific native development project for the Razer Ornata
V3 X.

It does not attempt to implement every Razer keyboard or every possible
Razer protocol command.

Protocol details should only be added to the documentation after they have
been tested and verified against the physical device.

## Development archive

Historical snapshots, one-off update scripts and development experiments are
kept under:

    archive/

The archive is intended to preserve useful development history without
cluttering the main project directory.

## Related projects

The project contains native utilities and reference material related to the
Ornata V3 X.

The OpenRazer/OpenRazer-derived material in the repository is used as
protocol/reference material where applicable. The native implementation
itself communicates directly with the FreeBSD USB device.

## Safety

The project directly accesses the physical keyboard through the FreeBSD USB
interface detected for the Ornata V3 X.

The device path is dynamic and may appear as `/dev/ugenX.Y`.

Changes to USB report construction or interface selection should therefore
be treated as hardware-control changes and tested carefully.

Normal development should remain inside:

    ~/src/razer-ornata-v3x

Unrelated system upgrades or package changes are not required for ordinary
theme development.
