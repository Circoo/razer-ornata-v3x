# Razer Ornata V3 X Custom Themes

## Overview

The native Ornata V3 X project currently contains eleven completed custom
keyboard lighting themes.

Each custom animated theme is available as:

- A standalone C++ program
- A command handled by ornata-helper
- A GUI palette in ornata-gui.py

All eleven themes have been tested at all five supported animation speeds.

## Supported speeds

| GUI speed | Command argument | Frame delay |
|---|---|---:|
| Very Slow | very-slow | 150 ms |
| Slow | slow | 120 ms |
| Normal | normal | 100 ms |
| Fast | fast | 75 ms |
| Very Fast | very-fast | 60 ms |

Very Fast produces approximately 16.7 frames per second. The standalone
programs display a photosensitivity/seizure-risk warning when this speed
is selected.

## Completed themes

| # | Theme | Standalone program | Helper command |
|---:|---|---|---|
| 1 | Rainbow | ornata-custom-rainbow | rainbow |
| 2 | Blue-White | ornata-custom-blue-white | blue-white |
| 3 | Ocean | ornata-custom-ocean | ocean |
| 4 | Aurora | ornata-custom-aurora | aurora |
| 5 | Fire | ornata-custom-fire | fire |
| 6 | Purple-Magenta | ornata-custom-purple-magenta | purple-magenta |
| 7 | Sunset | ornata-custom-sunset | sunset |
| 8 | Forest | ornata-custom-forest | forest |
| 9 | Ice | ornata-custom-ice | ice |
| 10 | Neon | ornata-custom-neon | neon |
| 11 | Cyberpunk | ornata-custom-cyberpunk | cyberpunk |

All eleven themes have been tested at:

- Very Slow
- Slow
- Normal
- Fast
- Very Fast

## Theme descriptions

### Rainbow

A continuously cycling rainbow effect.

Status: Fully tested at all five speeds.

### Blue-White

A smooth blue-to-white pulsing effect.

Status: Fully tested at all five speeds.

### Ocean

A dark blue and cyan water-like animation using two offset sine waves.

Status: Fully tested at all five speeds.

### Aurora

A green, cyan and blue aurora-style animation using two offset waves.

Status: Fully tested at all five speeds.

### Fire

A warm red and orange flame-like animation.

The effect uses a single base wave so that the animation loops smoothly
without a visible discontinuity.

Status: Fully tested at all five speeds.

### Purple-Magenta

A purple and magenta animated effect using two offset sine waves.

Status: Fully tested at all five speeds.

### Sunset

A warm sunset-colored animation using red, orange and dark tones.

Status: Fully tested at all five speeds.

### Forest

A dark green forest-style animation with subtle blue variation.

Status: Fully tested at all five speeds.

### Ice

A bright icy blue and cyan effect with a white-blue component.

Status: Fully tested at all five speeds.

### Neon

A bright neon-style animated effect.

Status: Fully tested at all five speeds.

### Cyberpunk

A neon cyberpunk-style animation derived from the earlier experimental
Cyberpunk theme.

The color sequence is:

1. Deep Violet - RGB 20, 0, 50
2. Electric Purple - RGB 100, 0, 220
3. Magenta - RGB 220, 0, 180
4. Hot Pink - RGB 255, 20, 120
5. Neon Cyan - RGB 0, 220, 255
6. Electric Blue - RGB 0, 80, 255
7. Electric Purple - RGB 100, 0, 220
8. Deep Violet - RGB 20, 0, 50

The colors are smoothly interpolated between each stage.

Status: Fully tested at all five speeds.

## Theme switching

The helper maintains one active custom theme process at a time.

Starting a theme stops the other custom theme processes first. This prevents
multiple animation programs from simultaneously writing to the keyboard.

This one-theme-at-a-time behavior also prevents the flickering that was
observed during earlier theme switching tests.

Each theme has an internal stop command using this pattern:

    <theme>-stop

Examples:

    rainbow-stop
    cyberpunk-stop

The GUI uses these stop commands internally when changing or stopping a
palette.

There is intentionally no visible Stop button in the current GUI.

## Architecture

The basic control path is:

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
    /dev/ugen1.4
      |
      v
    Razer Ornata V3 X

The helper is responsible for starting and stopping theme processes and
serializing access to the keyboard.

The standalone theme programs contain the animation logic and native USB
report implementation.

## Standalone theme source files

The completed custom theme source files are:

    ornata-custom-rainbow.cpp
    ornata-custom-blue-white.cpp
    ornata-custom-ocean.cpp
    ornata-custom-aurora.cpp
    ornata-custom-fire.cpp
    ornata-custom-purple-magenta.cpp
    ornata-custom-sunset.cpp
    ornata-custom-forest.cpp
    ornata-custom-ice.cpp
    ornata-custom-neon.cpp
    ornata-custom-cyberpunk.cpp

The corresponding standalone executables use the same names without the
.cpp extension.

## Helper commands

The helper accepts the following custom theme commands:

    rainbow <speed>
    blue-white <speed>
    ocean <speed>
    aurora <speed>
    fire <speed>
    purple-magenta <speed>
    sunset <speed>
    forest <speed>
    ice <speed>
    neon <speed>
    cyberpunk <speed>

Each theme also supports its corresponding -stop command.

## Verification

Every completed theme has been tested in three stages:

1. Standalone execution at all five speeds.
2. Helper start/stop through the Unix socket.
3. GUI operation and switching between themes.

The current eleven-theme set has passed these tests.

## Related documentation

SPECTRUM.md documents the native Spectrum protocol and the important
FreeBSD USB interface discovery.

Additional documentation for the complete native USB protocol, building,
installation and project architecture will be added separately.
