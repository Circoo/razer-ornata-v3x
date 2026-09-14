# Razer Ornata V3 X Build Guide

## Overview

The Ornata V3 X project uses native C++ programs on GhostBSD/FreeBSD.

The native programs communicate directly with the keyboard through the
FreeBSD USB API.

No external Razer library is required for the native implementation.

## Requirements

The native programs require:

- GhostBSD/FreeBSD
- A working C++ compiler
- FreeBSD USB headers
- The Razer Ornata V3 X connected to the system

The source uses C++17-compatible language features.

The FreeBSD USB headers used by the project are:

    <dev/usb/usb.h>
    <dev/usb/usb_ioctl.h>

## Project directory

The source tree is:

    ~/src/razer-ornata-v3x

Change into the project directory before building:

    cd ~/src/razer-ornata-v3x

## Building the helper

Build the native helper with:

    c++ -std=c++17 -Wall -Wextra -o ornata-helper ornata-helper.cpp

The resulting executable is:

    ornata-helper

The helper provides the Unix socket interface used by the GUI and controls
the standalone custom theme processes.

## Building the custom themes

Each custom theme is a standalone C++ program.

The same compiler pattern can be used for each theme.

Rainbow:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-rainbow ornata-custom-rainbow.cpp

Blue-White:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-blue-white ornata-custom-blue-white.cpp

Ocean:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-ocean ornata-custom-ocean.cpp

Aurora:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-aurora ornata-custom-aurora.cpp

Fire:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-fire ornata-custom-fire.cpp

Purple-Magenta:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-purple-magenta ornata-custom-purple-magenta.cpp

Sunset:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-sunset ornata-custom-sunset.cpp

Forest:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-forest ornata-custom-forest.cpp

Ice:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-ice ornata-custom-ice.cpp

Neon:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-neon ornata-custom-neon.cpp

Cyberpunk:

    c++ -std=c++17 -Wall -Wextra -o ornata-custom-cyberpunk ornata-custom-cyberpunk.cpp

## Building all custom themes

The individual commands above are useful when developing or testing one
theme.

To rebuild all eleven custom theme programs:

    for src in ornata-custom-*.cpp; do
        c++ -std=c++17 -Wall -Wextra -o "${src%.cpp}" "$src" || exit 1
    done

This builds every `ornata-custom-*.cpp` source in the project directory.

## Verifying the build

After building the helper:

    ls -l ornata-helper

After building the themes:

    ls -l ornata-custom-*

The executables should be present and executable.

A compile-only syntax check can also be performed without replacing an
existing executable:

    c++ -std=c++17 -Wall -Wextra -fsyntax-only ornata-helper.cpp

For an individual theme:

    c++ -std=c++17 -Wall -Wextra -fsyntax-only ornata-custom-rainbow.cpp

## Running the helper

The helper needs access to the USB device.

The current development workflow is:

    cd ~/src/razer-ornata-v3x
    sudo ./ornata-helper

The helper creates and listens on:

    /tmp/razer-ornata.sock

The helper should remain running while testing the GUI or sending commands
through the socket.

## Testing a theme through the helper

A theme can be started directly through the Unix socket.

For example:

    printf 'rainbow normal\n' | nc -U /tmp/razer-ornata.sock

A successful start returns:

    RAINBOW_OK

A theme can be stopped with its internal stop command:

    printf 'rainbow-stop\n' | nc -U /tmp/razer-ornata.sock

The corresponding response is:

    RAINBOW_STOP_OK

The same command pattern applies to the other themes.

## Testing standalone themes

Standalone programs accept one of five speed arguments:

    very-slow
    slow
    normal
    fast
    very-fast

Example:

    sudo ./ornata-custom-rainbow normal

The standalone programs detect the Ornata V3 X by VID:PID `1532:0294`
and communicate directly with the keyboard through its detected
`/dev/ugenX.Y` device path.

Each completed theme has been tested at all five supported speeds.

## Animation speeds

The standard animation delays are:

| Speed | Delay |
|---|---:|
| Very Slow | 150 ms |
| Slow | 120 ms |
| Normal | 100 ms |
| Fast | 75 ms |
| Very Fast | 60 ms |

Very Fast is approximately 16.7 frames per second.

The standalone programs display a warning when Very Fast is selected because
rapidly changing visual effects can pose a photosensitivity/seizure risk for
susceptible people.

## Development workflow

When developing a new custom theme:

1. Create or modify the `.cpp` source.
2. Compile the standalone program.
3. Test it at all five speeds.
4. Stop the standalone program.
5. Rebuild `ornata-helper` if helper integration is being added.
6. Restart the helper.
7. Test the helper command through the Unix socket.
8. Integrate the theme into `ornata-gui.py`.
9. Test the GUI.
10. Test switching between the new theme and existing themes.

The project intentionally tests the standalone implementation before adding
helper and GUI integration.

## Important USB safety

The native programs directly access the keyboard through the detected
FreeBSD USB device path (`/dev/ugenX.Y`).

The device path may change after a USB replug or when the keyboard is moved
to another USB port. The helper re-detects the keyboard after a failed USB
operation and retries the operation.

Changes to the USB protocol should therefore be made carefully.

Do not change the verified report structure, USB request parameters, CRC
calculation or working interface merely for cleanup.

New protocol changes should be tested against the physical keyboard before
being incorporated into the project.

## Protected system considerations

The Ornata project is a native user-space development project.

Normal development should only require rebuilding files inside:

    ~/src/razer-ornata-v3x

Avoid unrelated system upgrades or package changes while debugging the
keyboard unless they are specifically required.

The project should not require changes to the user's separate UT99/Wine
environment.

## Related documentation

`PROTOCOL.md`
    Documents the native USB report format, USB requests, CRC and command
    handling.

`THEMES.md`
    Documents the completed custom themes and their supported speeds.

`SPECTRUM.md`
    Documents the verified Spectrum protocol and USB interface discovery.
