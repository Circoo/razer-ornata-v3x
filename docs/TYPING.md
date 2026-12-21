# Razer Ornata V3 X Typing Effect

## Overview

Typing is a signal-based keyboard lighting effect for the Razer Ornata V3 X.

The effect reacts to physical keyboard key presses and produces a smooth
temporary hue-shifted flash from the selected base color.

Typing is implemented separately from the procedural custom themes and uses
the Ornata helper and Unix socket architecture.

## Status

Typing is currently implemented and tested.

Verified:

* Physical keyboard key presses trigger the effect.
* All four hue-shift modes work.
* All five typing speeds are supported.
* Typing speed can be changed while Typing is active.
* The animation has a smooth rise, peak hold and fall.
* The peak hold is 100 ms.
* The effect can be stopped through the normal stop operation.
* The GUI displays the selected Typing mode in Generator Information.
* The GUI and backend communicate through the existing Unix socket helper.

## Hue-shift modes

Typing provides four selectable hue-shift modes:

| GUI mode       | Hue shift |
| -------------- | --------: |
| Hue Shift -60° |      -60° |
| Hue Shift -30° |      -30° |
| Hue Shift +30° |      +30° |
| Hue Shift +60° |      +60° |

The selected mode determines the target hue relative to the selected base
color.

The default GUI mode is:

```
Hue Shift +60°
```

## Typing speeds

Typing supports five speed settings:

| GUI speed | Flash duration |
| --------- | -------------: |
| Very Slow |         250 ms |
| Slow      |         175 ms |
| Normal    |         100 ms |
| Fast      |          60 ms |
| Very Fast |          30 ms |

The duration controls the rise and fall portion of the animation.

The peak hold remains 100 ms for all five speed settings.

## Animation

Each key press produces a complete animation cycle:

```
Base color
    |
    v
Hue-shifted color
    |
    | smooth rise
    v
Peak
    |
    | 100 ms hold
    v
Peak
    |
    | smooth fall
    v
Base color
```

The rise and fall use a smooth sine-based interpolation rather than an
instantaneous color change.

The animation update interval is currently 30 ms.

## Key press handling

Typing uses the keyboard event listener to detect physical key presses.

A key press starts a temporary hue-shift animation based on:

* The selected base color
* The selected hue-shift mode
* The selected typing speed

Key events are handled without unnecessarily discarding new key presses
while another flash is active.

This keeps the effect responsive during normal typing.

## GUI implementation

Typing is implemented in:

```
ornata_gui_typing.py
```

The main GUI custom-effects interface remains in:

```
ornata_gui_custom_effects.py
ornata_gui_custom_effects_ui.py
```

The Typing-specific backend bridge is kept in:

```
ornata_gui_typing.py
```

The GUI exposes:

* Typing mode
* Typing speed
* Generator Information
* Current Typing status

Changing the Typing mode updates Generator Information immediately.

Changing the Typing speed while Typing is active updates the backend without
requiring the user to restart Typing.

## Backend commands

The GUI communicates with the helper through:

```
/tmp/razer-ornata.sock
```

The Typing backend operations are:

```
typing-start <mode> <r> <g> <b> <flash-ms> <contrast>
typing-speed <flash-ms>
typing-stop
```

The current GUI mode values are translated to backend values as follows:

```
Hue Shift -60°  -> -60
Hue Shift -30°  -> -30
Hue Shift +30°  -> +30
Hue Shift +60°  -> +60
```

The normal:

```
stop
```

operation stops Typing together with the other active effects.

The dedicated:

```
typing-stop
```

operation stops only the Typing listener.

## Helper architecture

The control path is:

```
GUI
  |
  v
ornata_gui_typing.py
  |
  v
ornata_gui_device.py
  |
  | Unix socket
  v
/tmp/razer-ornata.sock
  |
  v
ornata-helper
  |
  v
Typing event/animation engine
  |
  v
Razer Ornata V3 X
```

The Ornata device is detected dynamically rather than relying on a fixed
ugen device path.

Current Ornata identification:

```
Vendor ID: 1532
Product ID: 0294
```

## Testing

Typing has been tested through the Unix socket and with physical keyboard
input.

The following hue-shift modes have been verified:

* Hue Shift -60°
* Hue Shift -30°
* Hue Shift +30°
* Hue Shift +60°

The animation was also tested with the five supported Typing speeds.

Physical key presses were tested after the final animation changes and the
effect responded correctly.

## Current design

Typing is intentionally kept separate from the procedural theme system.

Procedural themes provide continuous keyboard animations.

Typing is event-driven and reacts to keyboard input.

This distinction is reflected in the GUI generator information:

```
Procedural
Palette
Wow
Signal
```

Typing belongs to the Signal category.

## Future work

Typing is considered complete for the current development stage.

Possible future work may include:

* Additional signal modes
* Additional animation controls
* More advanced key-event behavior
* Further refinement of hue interpolation

These are not currently required for the completed Typing implementation.

## Live color updates and Morse Code

### Live Set Color refresh

- Clicking **Set Color** on the main GUI tab immediately updates the active
  Typing base color without restarting the Typing listener.
- Starting **Typing** automatically stops any active procedural, palette, or
  `wow-combat` background effect so USB custom-frame updates never collide.

### Morse Code signal effect

Alongside **Typing**, the **Signal** generator category provides **Morse Code**:

- Typing into the **Morse Message** input automatically converts characters to
  uppercase (`A–Z`, `0–9`, and spaces).
- Clicking **Set Color** on the main tab immediately updates the active Morse
  flash color.
- Switching to any other effect or stopping effects automatically halts the
  Morse playback thread (`MORSE_STOP`) and restores the previous backlight state.

## Unified signal responsiveness & Windows reliability

- Shared timing and frame-pacing definitions live in `helper/signal_response.h` (C++) and `ornata_gui_signal.py` (Python) for **Typing**, **Morse Code**, and **Audio Reactive**.
- **Typing** precomputes a 33-entry RGB hue-shift lookup table (`lut_r`, `lut_g`, `lut_b`), enforces a minimum 18 ms base-color gap so the keyboard LED PWM controller renders distinct flashes on consecutive presses, and recovers orphaned Windows `WM_KEYUP` (`val=0`) events when rapid key presses omit `WM_KEYDOWN`.
- Changing **Morse Speed** in **Custom Effects** automatically restarts Morse Code at the selected speed when **Auto-Apply** is enabled.

## Photosensitivity Warning

> **Epilepsy Notice:** Rapid flashing or high-contrast lighting effects (Morse Code signaling and rapid reactive hue shifts) may trigger seizures in individuals with photosensitive epilepsy. Use slower speeds or disable rapid flashes if sensitive.

## Brightness Scaling

Typing preserves your hardware **Brightness** slider level without overriding it, using a `0.65` resting RGB ratio (`helper/signal_response.h`) so keystroke flashes retain visible brightness headroom while scaling proportionally with your slider.
