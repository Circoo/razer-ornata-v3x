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
- **Compact** GUI toggle with factor-based dynamic scaling, proportional edge/corner resizing, and gapless 3-window left/right docking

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
- **3-window left/right docking** that keeps **Custom Effects** flush left, **Main** centered, and **Macros** flush right with synchronized height and matching `groove` section borders.
- **Centralized Last Action & Status readout (`ornata_gui_status.py`)** tracking all button, toggle, checkbox, segmented bar, and dialog interactions across every window.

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

Prebuilt Windows releases run directly via `start-ornata-windows.bat` (requires Python 3.11+).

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

## Release status (`v1.0.0`)

Implemented and verified in `v1.0.0`:

- Static RGB color selection, brightness control, backlight toggle, and lock key toggles
- 21 native C++ themes (20 procedural + continuous Cyberpunk color-table theme)
- Custom JSON color palettes with RGB, HSV, and HSL interpolation
- World of Warcraft class/spec combat themes (`wow-combat`) with GUI editor
- Event-driven **Typing** reactive hue-shift effect and **Morse Code** signal effect
- Hardware `Fn + F9` (Macro LED) and `Fn + F10` (Game Mode LED) hotkey support

Implemented and verified in `v1.1.0`:

- Hardware (`Fn + F9`) and GUI macro recorder with blinking **M** LED (`0x07`) and JSON profile storage in `macros/`
- GUI Macro Manager & Step Editor with global trigger keys, repeat counts, and fixed/recorded delays
- Cross-platform macro playback via `/dev/uinput` (GhostBSD/FreeBSD) and `SendInput` (Windows)
- Persistent **Auto-Apply**, **Start / Stop**, and Windows **"Minimize to tray on Exit"** GUI controls

Implemented in `v1.3.0`:

- Unified UI facade (`ornata_gui_ui.py`) and centralized `(?)` section guides & tooltip module (`ornata_gui_tooltips.py`) across **Main**, **Custom Effects**, **Macros**, and all sub-dialogs
- Flash-free foreground Z-order raising across all 3 docked windows on launch, single-instance activation, and **GUI Size** scaling
- Simplified **Choose & Manage Colors** dialog with **Add / Remove** custom presets, 1,152 protected built-in presets, right-aligned **Show only added colors** filter, automatic exact-hex name fill, and non-modal **Last Action** status feedback
- Unified signal responsiveness engine (`helper/signal_response.h` and `ornata_gui_signal.py`) with precomputed 33-entry hue-shift LUT, 18 ms LED PWM base-color gap, Windows orphaned key-release recovery, and **Morse Speed** Auto-Apply
- Live GUI synchronization for `Fn + F8` (backlight), `Fn + F9` (macro LED), `Fn + F10` (game LED), and `Fn + F11 / F12` (10% brightness steps), plus consistent project icons (`ornata.ico` / `ornata.png`) across every window

Implemented in `v1.2.0`:

- Real-time **Audio Reactive** lighting with 4 modes (**Chroma Wave**, **Effect Pulse**, **VU Meter**, and **Beat Flash**)
- Configurable **Sensitivity** (30%-250%), sampling **Speed** presets (20ms-65ms), and **Effect Pulse** target theme/effect linking
- Cross-platform system audio output capture via Windows Core Audio (`IAudioMeterInformation`) and GhostBSD/FreeBSD PulseAudio (`parec` + `pactl` `AudioOutput` monitor capture)
- 5-step **GUI Size** selector (`80%` to `130%`), **Lock GUI** toggle with persistent window state (`ornata_gui_window_manager.py`), uniform `396x770` window/dialog geometry, and gapless 3-window left/right docking (`ornata_gui_theme.py`)
- Centralized **Last Action** and **Status** tracking across **Main**, **Custom Effects**, **Macros**, and modal editors (`ornata_gui_status.py`)
- Unified US-English color database (`ornata-colors.tsv` combining **WoW**, **Razer-Style**, **141 W3C CSS**, **Codebrainz**, and **267 ISCC-NBS** colors) with an integrated **Choose & Manage Colors** dialog (**Add / Remove** custom presets, protected built-in presets, **Show only added colors** filter, and live RGB custom color picker)
- Unified in-app photosensitivity warnings (`create_warning_label`) across **Audio Reactive**, **Morse Code**, and **WoW Theme** editors plus PNG application icon (`ornata.png`)
- Opt-in **Fn hotkeys (F1-F12, Off recommended)** checkbox (disabled by default to eliminate idle background listener overhead), Windows **Windows startup** (`--minimized` tray boot via `Windows Startup folder shortcut`), and **Tray on Exit** options
- Automatic save-on-exit and resume-on-startup persistence for brightness (`~/.config/razer-ornata-v3x/brightness`), active built-in effects, custom themes, **Audio Reactive** settings, window scale, lock state, and foreground focus on launch
- Unified UI facade (`ornata_gui_ui.py`), uniform inline `(?)` info popups across all setup/effect/macro checkboxes, consistent project icon (`ornata.ico` / `ornata.png`) across every window, and smooth live GUI synchronization for `Fn + F8` (backlight), `Fn + F9` (macro LED), `Fn + F10` (game LED), and `Fn + F11 / F12` (10% brightness steps)
- Unified signal responsiveness engine (`helper/signal_response.h` and `ornata_gui_signal.py`) with precomputed 33-entry hue-shift LUT, 18 ms LED PWM base-color gap, Windows orphaned key-release recovery, and **Morse Speed** Auto-Apply
## Trademarks & Disclaimer

Razer and Ornata are trademarks or registered trademarks of Razer Inc. This project is an independent, unofficial open-source tool and is not affiliated with, endorsed, or sponsored by Razer Inc.
