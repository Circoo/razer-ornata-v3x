# Razer Ornata V3 X Themes

## Overview

The native Razer Ornata V3 X project includes **21 registered animated themes**. Their C++ implementations are compiled into `ornata-helper` and managed by the shared native theme engine.

The registered themes consist of:

- **20 procedural themes**, which calculate their lighting colors during animation.
- **Cyberpunk**, which uses a predefined sequence of colors with smooth interpolation.

The helper accepts a common command format for starting any registered theme. Theme implementations are not launched as separate `ornata-custom-*` executables.

## Registered themes

The following 21 themes are registered in `themes/generated-themes.cpp`.

| # | Theme | Implementation |
|---:|---|---|
| 1 | Aurora | `themes/aurora.cpp` |
| 2 | Blue-White | `themes/blue-white.cpp` |
| 3 | Cyberpunk | `themes/cyberpunk.cpp` |
| 4 | Deep-Sea | `themes/deep-sea.cpp` |
| 5 | Electric | `themes/electric.cpp` |
| 6 | Emerald | `themes/emerald.cpp` |
| 7 | Fire | `themes/fire.cpp` |
| 8 | Forest | `themes/forest.cpp` |
| 9 | Galaxy | `themes/galaxy.cpp` |
| 10 | Golden | `themes/golden.cpp` |
| 11 | Ice | `themes/ice.cpp` |
| 12 | Lava | `themes/lava.cpp` |
| 13 | Midnight | `themes/midnight.cpp` |
| 14 | Neon | `themes/neon.cpp` |
| 15 | Ocean | `themes/ocean.cpp` |
| 16 | Prism | `themes/prism.cpp` |
| 17 | Purple-Magenta | `themes/purple-magenta.cpp` |
| 18 | Rainbow | `themes/rainbow.cpp` |
| 19 | Rose | `themes/rose.cpp` |
| 20 | Sunset | `themes/sunset.cpp` |
| 21 | Violet | `themes/violet.cpp` |

Theme names are matched without regard to letter case by the native registry.

## Theme descriptions

### Aurora

A green, cyan, and blue aurora-style animation using offset waves.

### Blue-White

A blue-to-white pulsing effect.

### Cyberpunk

A neon cyberpunk-style animation based on a predefined color sequence with smooth interpolation:

1. Deep Violet — RGB 20, 0, 50
2. Electric Purple — RGB 100, 0, 220
3. Magenta — RGB 220, 0, 180
4. Hot Pink — RGB 255, 20, 120
5. Neon Cyan — RGB 0, 220, 255
6. Electric Blue — RGB 0, 80, 255
7. Electric Purple — RGB 100, 0, 220
8. Deep Violet — RGB 20, 0, 50

### Deep-Sea

A deep-ocean-inspired animated color effect.

### Electric

An electrically inspired procedural lighting animation.

### Emerald

A green-toned procedural lighting animation.

### Fire

A warm red and orange flame-like animation. Its base wave is designed to loop smoothly without a visible discontinuity.

### Forest

A dark green forest-style effect with subtle blue variation.

### Galaxy

A space-inspired procedural lighting animation.

### Golden

A gold-toned procedural lighting animation.

### Ice

A bright icy blue and cyan effect with a white-blue component.

### Lava

A lava-inspired animated lighting effect.

### Midnight

A dark, night-inspired procedural lighting animation.

### Neon

A bright neon-style animated effect.

### Ocean

A dark blue and cyan water-like animation using offset sine waves.

### Prism

A multicolored procedural lighting animation.

### Purple-Magenta

A purple and magenta animated effect using offset sine waves.

### Rainbow

A continuously cycling rainbow effect.

### Rose

A rose-toned procedural lighting animation.

### Sunset

A warm sunset-colored animation using red, orange, and dark tones.

### Violet

A violet-toned procedural lighting animation.

The descriptions above summarize each theme's visual direction; they do not imply that every theme has been independently verified at every speed.

## Supported speeds

The theme engine supports five animation speed settings.

| GUI speed | Command argument | Frame delay |
|---|---|---:|
| Very Slow | `very-slow` | 150 ms |
| Slow | `slow` | 120 ms |
| Normal | `normal` | 100 ms |
| Fast | `fast` | 75 ms |
| Very Fast | `very-fast` | 60 ms |

Very Fast corresponds to approximately 16.7 frames per second. Rapid lighting changes can pose a photosensitivity risk, so use a speed appropriate for your needs.

## Starting and stopping themes

Themes are controlled through the Unix socket at:

`/tmp/razer-ornata.sock`

Send the generic `theme` command followed by the theme name and speed. For example, to start Midnight at normal speed:

```sh
printf 'theme Midnight normal\n' | nc -U /tmp/razer-ornata.sock
```

A successful command returns:

```text
THEME_OK
```

To stop the active theme:

```sh
printf 'stop\n' | nc -U /tmp/razer-ornata.sock
```

A successful stop returns:

```text
STOP_OK
```

The engine stops the previous theme before starting another, so only one theme animation is active at a time. The engine runs the selected theme in a child process and manages its lifetime. The GUI uses the helper interface rather than launching individual theme executables.

## Architecture

The main control path is:

```text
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
Native theme engine
 |
 v
Selected theme implementation
 |
 v
Detected Razer Ornata V3 X USB device
```

The main components are:

- **`ornata-helper.cpp`** — receives and handles commands from clients.
- **`themes/engine.cpp`** — starts and stops theme execution and manages animation timing and USB report updates.
- **`themes/generated-themes.cpp`** — provides the registry used to find themes by name.
- **`themes/device.cpp`** — supports device access for the theme engine.
- **`themes/*.cpp`** — contains the registered theme implementations.
- **`themes/lifecycle.cpp`** — supports theme lifecycle handling.
- **`helper/device.cpp`** — provides helper-side device handling.

The device is detected by its USB vendor and product IDs, rather than relying on a permanently fixed `/dev/ugenX.Y` path.

## Building and testing

Build the helper from the project root:

```sh
make ornata-helper
```

The Makefile also provides `make all`, which builds the helper and the separate `themes/test-theme` test program.

For build instructions and related technical details, see:

- `BUILD.md` — build process and project setup.
- `PROTOCOL.md` — native USB report and protocol details.
- `SPECTRUM.md` — Spectrum effect investigation.
- `PROCEDURAL_EFFECTS.md` — procedural theme design and animation engine.
- `TYPING.md` — typing effect.
- `WOW-THEMES.md` — WoW-related theme documentation.
