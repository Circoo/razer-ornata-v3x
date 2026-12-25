# Razer Ornata V3 X Native Tools

> [!WARNING]
> **Photosensitivity / Epilepsy Warning:** Rapidly flashing, pulsing, or high-contrast lighting effects -- including **Very Fast** theme speeds, **Audio Reactive** lighting, **Morse Code** signaling, and rapid **WoW theme accents/flashes** -- may trigger seizures in people with photosensitive epilepsy. Discontinue use immediately if you experience dizziness, visual disturbances, or discomfort.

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
- 21 registered custom lighting themes
- 20 procedural themes and one fixed-array theme (Cyberpunk)
- Five animation speed settings
- Native Spectrum support
- Native static color and keyboard-control utilities
- Automatic Ornata V3 X USB device detection by VID:PID `1532:0294`
- Automatic device re-detection after USB replug
- Multiple matching Ornata keyboards are rejected rather than selected arbitrarily
- Hardware Fn + F9 macro recording with blinking M LED (0x07) and GUI Macro Editor
- Cross-platform macro playback via uinput (GhostBSD/FreeBSD) and SendInput (Windows)
- Real-time **Audio Reactive** lighting on both GhostBSD/FreeBSD (`parec` + `pactl` monitor capture) and Windows (Core Audio)
- **Compact** GUI toggle with factor-based dynamic scaling, proportional edge/corner resizing, and gapless 3-window left/right docking, atomic flicker-free window presentation, and group click-to-raise

The procedural themes share the native theme engine and support the common
animation speed settings. Individual themes should be tested when their
implementation changes.

## Custom themes

The registered themes are:

1. Aurora
2. Blue-White
3. Cyberpunk
4. Deep-Sea
5. Electric
6. Emerald
7. Fire
8. Forest
9. Galaxy
10. Golden
11. Ice
12. Lava
13. Midnight
14. Neon
15. Ocean
16. Prism
17. Purple-Magenta
18. Rainbow
19. Rose
20. Sunset
21. Violet

Twenty themes use procedural color functions. Cyberpunk uses a fixed color
array.

See `docs/THEMES.md` for the general theme documentation and
`docs/PROCEDURAL_EFFECTS.md` for the procedural theme architecture and
implementation guide.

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
      | Native theme engine
      v
    Active theme implementation
      |
      | Razer HID reports
      v
    Razer Ornata V3 X

The helper automatically detects the keyboard by VID:PID `1532:0294`.
The `/dev/ugenX.Y` device path may change when the keyboard is moved or
replugged. If a USB operation fails, the helper re-detects the keyboard and
retries the operation.

If more than one matching Ornata V3 X is connected, the helper refuses to
select one automatically.

The helper manages the active custom theme.

Only one custom animation should control the keyboard at a time. Starting a
new theme stops the previously active theme before the new animation begins.
This prevents competing animations from controlling the keyboard and avoids
the flickering observed during earlier development.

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

See `docs/PROTOCOL.md` for the detailed protocol documentation.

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

See `docs/SPECTRUM.md` for the investigation and verified packet details.

## Macros

The project includes a native macro recorder, editor, and playback engine:

- Press **`Fn + F9`** on the keyboard (or click **Record** in **Macros...**) to capture live keystrokes and millisecond delays while the hardware **M** LED (`0x07`) blinks.
- Press **`Fn + F9`** again (or **Stop**) to save the recording as a JSON profile in `macros/`.
- Use **Macros...** in the GUI to create or edit steps (`+ Step`, `Edit`, `Remove`, `Up`, `Down`), configure **Repeat Count**, **Start (ms)** settle delay, and **Fixed (ms)** timing, and assign a global **Trigger Key**.
- Macro playback injects key events natively via `/dev/uinput` on GhostBSD/FreeBSD and `SendInput` on Windows.

## GUI

The current GUI is:

    ornata-gui.py

It provides controls for the native keyboard features implemented by the
project, including the custom theme palette and animation speed selection.

The GUI communicates with the helper through:

    /tmp/razer-ornata.sock

The GUI does not directly manage the USB device for custom animated themes.

Key GUI capabilities include:

- **Guided first-run GUI Size & Lock GUI setup** inside **Status**: while **Lock GUI** is `OFF`, **Status** displays a **`Setup Required:`** notice with the 5-step **GUI Size** bar (`80% | 90% | 100% | 115% | 130%`); setting **Lock GUI** to `ON` persists scale and lock state (`gui_window_state.json`) and reveals the live **Color**, **Device**, **Effect**, **Speed**, and **Macro** readouts.
- **GhostBSD / FreeBSD taskbar Minimize & X11 Scroll Lock sync:** Dedicated **Minimize** button keeps `ornata-helper` running in the background while automatic `xmodmap` (`mod3`) mapping keeps the physical Scroll Lock key and LED synchronized.
- **3-window left/right docking** that keeps **Custom Effects** flush left, **Main** centered, and **Macros** flush right with synchronized height and matching `groove` section borders.
- **Zero-popup inline `Last Action` & Status readout (`ornata_gui_status.py`):** Tracks all button, toggle, checkbox, segmented bar, and dialog interactions across every window and routes all info, warning, and error alerts (including disconnected-keyboard startup notices) directly into `Last Action` without blocking modal alert popups.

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

    printf 'theme Midnight normal\n' | nc -U /tmp/razer-ornata.sock

A successful response is:

    THEME_OK

Theme start and stop operations are handled by the helper.

## Theme architecture

The project registers 21 custom lighting themes:

- 20 procedural themes that use the shared native theme engine
- Cyberpunk, which uses a fixed color array

Procedural theme implementations live in `themes/` and are registered
through `themes/generated-themes.cpp`. The common engine handles animation
timing and speed settings.

The helper starts and manages the active theme. The GUI sends theme
commands through the Unix socket rather than directly controlling the USB
device for custom animated themes.

See `docs/THEMES.md` for the theme system and
`docs/PROCEDURAL_EFFECTS.md` for the procedural implementation guide.

## Building

The project uses the Makefile to build the native helper and its supporting
components.

Build the helper:

```sh
make ornata-helper
```

For standalone utilities, testing instructions, and the complete development
workflow, see `docs/BUILD.md`.

## Windows Support

Prebuilt Windows releases ([razer-ornata-v3x-v1.3.2-windows.zip](https://github.com/Circoo/razer-ornata-v3x/releases/download/v1.3.2/razer-ornata-v3x-v1.3.2-windows.zip)) run directly via `start-ornata-windows.bat` (requires Python 3.11+).

To build `ornata-helper.exe` from source with LLVM-MinGW `g++`:

```bat
build-windows.bat
start-ornata-windows.bat
```

Windows builds include system tray minimization, `--minimized` startup support, and modular Fn hotkey synchronization (`win32/win32_fn_hotkeys.cpp`). Full version history is in [CHANGELOG.md](CHANGELOG.md).

## Project documentation

### `docs/BUILD.md`

Documents:

- compiler requirements
- helper compilation
- theme compilation
- standalone testing
- helper testing
- development workflow

### `docs/PROTOCOL.md`

Documents:

- 90-byte report structure
- CRC calculation
- SET_REPORT and GET_REPORT
- FreeBSD USB requests
- custom color commands
- Spectrum packets
- response validation

### `docs/SPECTRUM.md`

Documents Spectrum protocol discovery and verified USB interface selection.

### `docs/THEMES.md`

Documents the custom theme system, animation speeds, theme commands,
theme switching, architecture and verification status.

### `docs/PROCEDURAL_EFFECTS.md`

Documents the procedural theme architecture, continuous animation phase,
mathematical building blocks, all 20 procedural themes, and the workflow
for implementing and testing new effects.

### `docs/TYPING.md`

Documents the Typing effect, its behavior, configuration and verification.

### `docs/WOW-THEMES.md`

Documents World of Warcraft themes, their JSON configuration and related
GUI functionality.

## Development principles

The project follows a few important principles:

1. Test native USB communication directly against the physical keyboard.
2. Keep verified protocol code conservative.
3. Test new theme implementations against the physical keyboard.
4. Verify helper commands before GUI integration.
5. Ensure only one custom animation controls the keyboard at a time.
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

> **Photosensitivity / Epilepsy Warning:** Rapidly flashing, pulsing, or high-contrast lighting effects -- including **Very Fast** theme speeds, **Audio Reactive** lighting, **Morse Code** signaling, and rapid **WoW theme accents/flashes** -- may trigger seizures in people with photosensitive epilepsy. Discontinue use immediately if you experience dizziness, visual disturbances, or discomfort.

The project directly accesses the physical keyboard through the FreeBSD USB
interface detected for the Ornata V3 X.

The device path is dynamic and may appear as `/dev/ugenX.Y`.

Changes to USB report construction or interface selection should therefore
be treated as hardware-control changes and tested carefully.

Normal development should remain inside:

    ~/src/razer-ornata-v3x

Unrelated system upgrades or package changes are not required for ordinary
theme development.

## Hardware hotkeys and indicator LEDs

The helper includes a background `hidraw` listener on GhostBSD/FreeBSD that
detects `Fn` combinations on the Ornata V3 X secondary HID interface:

- **`Fn + F9`** toggles the **Macro (`M`)** indicator LED (`LED ID 0x07`).
- **`Fn + F10`** toggles the **Game Mode (`G`)** indicator LED (`LED ID 0x08`)
  and synchronizes the GUI Game LED slider automatically.

Ensure the FreeBSD `hidraw` kernel module is loaded (`kldload hidraw` or
`sysrc kld_list+=hidraw`).

## Release history

Current release: **[v1.3.2](https://github.com/Circoo/razer-ornata-v3x/releases/tag/v1.3.2)** ([Windows ZIP](https://github.com/Circoo/razer-ornata-v3x/releases/download/v1.3.2/razer-ornata-v3x-v1.3.2-windows.zip)) - see [CHANGELOG.md](CHANGELOG.md) or [GitHub Releases](https://github.com/Circoo/razer-ornata-v3x/releases) for full version notes.

## Trademarks & Disclaimer

Razer and Ornata are trademarks or registered trademarks of Razer Inc. This project is an independent, unofficial open-source tool and is not affiliated with, endorsed, or sponsored by Razer Inc.

### Unified Slide-Out Drawers & Inline Editors (`v1.3.2+`)
- **Left Slide-Out Drawer (`Custom Effects...`):** Clicking **Custom Effects...** slides the Custom Effects panel smoothly out to the left of the main window; clicking **Custom Effects...** again slides it back in.
- **Right Slide-Out Drawer (`Macros...`):** Clicking **Macros...** slides the Macro Recorder & Editor smoothly out to the right of the main window; clicking **Macros...** again slides it back in.
- **Inline Editors & Protected Presets:** **Choose & Manage Colors**, **Add/Edit Palette**, and **Add/Edit WoW Theme** open inline without modal popups. Built-in presets appear in muted grey (`#666666`) and are protected; clicking **Create Custom** clones an unlocked editable copy and opens it immediately.
- **Modular UI Architecture:** Dedicated modules for drawers (`ornata_gui_drawers.py`), inline sections (`ornata_gui_inline.py`), unified footers (`ornata_gui_footer.py`), checkboxes (`ornata_gui_checkboxes.py`), and preset styling (`ornata_gui_presets.py`).
