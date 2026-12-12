# Razer Ornata V3 X Procedural Effects

## Overview

The Ornata V3 X project supports procedural keyboard lighting effects
implemented through the native C++ theme engine.

Procedural effects generate their RGB values continuously from a mathematical
function instead of cycling through a fixed list of colors.

The effects are handled by the common Ornata theme architecture:

* `ornata-helper`
* `themes/engine.cpp`
* `themes/theme.h`
* `themes/generated-themes.cpp`
* Individual theme source files in `themes/`
* The GUI procedural-effects definitions in `ornata_gui_custom_effects.py`

The GUI communicates with `ornata-helper` through the existing Unix socket:

```
/tmp/razer-ornata.sock
```

---

## Status

Procedural effects are currently implemented and tested.

The current registered theme set contains 21 themes, of which 20 use procedural color functions.

The newer procedural effects use the `ThemeColorFunction` interface and
generate RGB values continuously from a phase value.

Verified features include:

* Procedural effects can be started through `ornata-helper`.
* All five supported animation speeds are available.
* The GUI can start procedural effects through the normal backend path.
* Procedural effects can be stopped through the normal lifecycle handling.
* Theme changes stop the previously running effect.
* The animation phase continues across frames without resetting.
* Procedural themes use the common theme engine.

---

## Procedural theme architecture

A procedural theme is represented by the common `Theme` structure.

The relevant definition is:

```cpp
using ThemeColorFunction =
    void (*)(double phase, uint8_t& r, uint8_t& g, uint8_t& b);

struct Theme {
    const char* name;
    const unsigned char (*colors)[3];
    unsigned int count;
    ThemeColorFunction color_function;
};
```

For a procedural effect:

* `name` contains the displayed theme name.
* `colors` is `nullptr`.
* `count` is `0`.
* `color_function` points to the procedural RGB generator.

A typical procedural theme registration is:

```cpp
extern const Theme midnight_theme = {
    "Midnight",
    nullptr,
    0,
    midnight
};
```

The engine calls the color function continuously while the effect is active.

---

## Phase and continuous animation

The procedural engine supplies a continuously increasing phase value to the
color function.

The phase is calculated from the animation step:

```cpp
double phase =
    static_cast<double>(step) *
    2.0 * 3.14159265358979323846 / 100.0;
```

The animation step is not reset between frames.

This is important because resetting the phase for every frame causes visible
jumps or repeated starting positions in procedural animations.

The current implementation therefore keeps the phase continuous while the
theme worker is running.

Each frame follows this general sequence:

```text
Animation step
      |
      v
Continuous phase
      |
      v
Procedural color function
      |
      v
RGB values
      |
      v
Razer USB report
      |
      v
Keyboard
```

---

## Speed control

Procedural effects use the common five GUI speed settings:

| GUI speed | Command argument | Frame delay |
| --------- | ---------------- | ----------: |
| Very Slow | `very-slow`      |      150 ms |
| Slow      | `slow`           |      120 ms |
| Normal    | `normal`         |      100 ms |
| Fast      | `fast`           |       75 ms |
| Very Fast | `very-fast`      |       60 ms |

The speed setting controls the delay between generated frames.

The mathematical phase progression remains continuous while the effect is
running.

---

## Mathematical building blocks

The procedural effects use a common mathematical toolbox.

### Sine waves

Sine waves provide smooth cyclic movement:

```cpp
std::sin(phase)
```

The result is commonly normalized into the range `0.0` to `1.0`:

```cpp
(std::sin(phase) + 1.0) / 2.0
```

Different frequencies create different movement speeds.

Different phase offsets create movement that does not change all channels at
the same time.

---

### Multiple waves

Several sine waves can be combined to produce more complex movement.

For example:

```cpp
double intensity =
    wave1 * 0.50 +
    wave2 * 0.35 +
    wave3 * 0.15;
```

This creates broader movement than a single sine wave.

The individual waves can represent different parts of an effect, such as:

* Main movement
* Secondary color movement
* Fine detail
* Highlights
* Pulses

---

### Power curves

Power functions change the shape of an animation:

```cpp
std::pow(value, exponent)
```

For example:

```cpp
double glow =
    std::pow(intensity, 1.8);
```

Higher exponents make highlights narrower and darker portions more dominant.

Lower exponents make the effect broader and brighter.

Power curves are useful for creating:

* Soft atmospheric movement
* Concentrated highlights
* Sharp flashes
* Dark backgrounds
* Energy pulses

---

### Clamping

Procedural calculations are kept inside the valid normalized range with a
small helper:

```cpp
static double clamp01(double value)
{
    if (value < 0.0)
        return 0.0;

    if (value > 1.0)
        return 1.0;

    return value;
}
```

This prevents intermediate values from leaving the expected `0.0` to `1.0`
range.

---

## RGB generation

The final RGB values are generated from the calculated intensity and color
components.

For example:

```cpp
r = static_cast<uint8_t>(
    2.0 +
    14.0 * final_glow +
    12.0 * violet_amount);
```

The constants are chosen separately for each effect.

This allows different themes to have different visual characteristics while
using the same procedural engine.

Procedural effects therefore share a common mathematical design language
without using identical formulas.

---

## Current procedural effects

The current procedural themes are:

| # | Theme | General character |
|---:|---|---|
| 1 | Aurora | Green, cyan and blue flowing movement |
| 2 | Blue-White | Blue-to-white smooth movement |
| 3 | Deep-Sea | Slow dark underwater movement |
| 4 | Electric | Fast blue-white electrical movement |
| 5 | Emerald | Slow flowing green movement |
| 6 | Fire | Warm red, orange and yellow movement |
| 7 | Forest | Dark green organic movement |
| 8 | Galaxy | Slow dark blue-violet nebula movement |
| 9 | Golden | Medium-fast warm golden movement |
| 10 | Ice | Cool blue and white movement |
| 11 | Lava | Fast, energetic hot-color movement |
| 12 | Midnight | Slow dark blue and violet movement |
| 13 | Neon | Bright neon color movement |
| 14 | Ocean | Blue and cyan water-like movement |
| 15 | Prism | Fast multi-color movement |
| 16 | Purple-Magenta | Purple and magenta movement |
| 17 | Rainbow | Continuous rainbow color movement |
| 18 | Rose | Slow warm rose movement |
| 19 | Sunset | Warm sunset color movement |
| 20 | Violet | Slow flowing violet movement |

The catalog above is alphabetical. The registration order in
`themes/generated-themes.cpp` is unchanged.

Cyberpunk is also registered in the common `Theme` system, but it uses a
fixed color array rather than a procedural `ThemeColorFunction`, so it is not
included in the procedural catalog above.

---

## Effect descriptions

### Aurora

A flowing green, cyan and blue effect

### Blue-White

A smooth transition between blue and white tones.

### Deep-Sea

Slow, dark underwater movement with subtle blue-green highlights.

### Electric

Fast blue-white movement with sharp, bright electrical flashes.

### Emerald

Slow, flowing green movement with darker green depth.

### Fire

Warm red, orange and yellow movement inspired by flames.

### Forest

Dark green, organic movement with a natural, subdued character.

### Galaxy

Slow movement through a dark blue-violet nebula, with subtle distant highlights.

### Golden

Medium-fast golden and amber movement with warm highlights.

### Ice

Cool blue and white movement with an icy appearance.

### Lava

Fast, energetic movement through hot colors inspired by molten lava.

### Midnight

Slow, restrained movement through dark blue and violet tones.

### Neon

Bright, vivid color movement with a neon-inspired character.

### Ocean

Blue and cyan movement inspired by flowing water.

### Prism

Fast, colorful movement that shifts between red, green and blue.

### Purple-Magenta

Movement through purple and magenta tones.

### Rainbow

Continuous movement through rainbow colors.

### Rose

Slow, warm movement through rose and pink tones.

### Sunset

Warm color movement inspired by sunset tones.

### Violet

Slow, flowing violet movement with blue depth.

---

## Adding a procedural effect

A new procedural effect normally requires changes to the theme implementation,
build configuration, theme registry and GUI definition.

Before adding a theme, inspect a similar existing implementation and follow its
structure. Create a backup of each existing file before editing it.

### 1. Implement the color function

Create a new source file in `themes/`, for example:

    themes/example.cpp

Include `theme.h` and `<cmath>` when using mathematical functions.

The color function follows this interface:

    static void example(
        double phase,
        uint8_t& r,
        uint8_t& g,
        uint8_t& b)

The function receives the current animation phase and calculates the red,
green and blue channel values.

Keep the function deterministic: the same phase should produce the same RGB
values. Use a continuous mathematical function rather than resetting the
animation phase on every frame.

### 2. Define the theme

Export a `Theme` object using the procedural function:

    extern const Theme example_theme = {
        "Example",
        nullptr,
        0,
        example
    };

For a procedural theme, the color array is `nullptr`, the array count is
zero, and the final member points to the color function.

Choose a unique name and use the same name consistently in the theme
definition, registry and GUI.

### 3. Register the source file

Add the new source file to the appropriate theme source list in `Makefile`.
Follow the existing naming and build conventions.

### 4. Register the theme

In `themes/generated-themes.cpp`:

1. Declare the exported theme object.
2. Add its address to the `themes` array.

Do not reorder existing entries merely to make the registry alphabetical.
The documentation catalog can remain alphabetical independently.

### 5. Add the GUI definition

In `ornata_gui_custom_effects.py`, add an entry following the existing
procedural theme definitions.

Use the correct backend name, mark the effect as implemented, and provide
the supported speed control and a short description.

The GUI should use the existing backend/socket pathway. Do not introduce a
separate direct USB access path for a new procedural effect.

---

## Build and testing

Build the helper from the project root:

    make ornata-helper

Review the compiler output. Do not assume the build succeeded if errors were
reported.

Test the theme through the existing helper and socket architecture. For
example, use the theme's registered name and a supported speed:

    printf 'theme Example normal\n' | nc -U /tmp/razer-ornata.sock

A successful response is:

    THEME_OK

Then verify the effect in the GUI and confirm that another effect can replace
it normally.

Before finishing, run:

    git diff --check

This checks tracked changes for whitespace errors. It does not include
untracked files unless they are staged, so inspect new files separately.

---

## Implementation rules

- Preserve dynamic Ornata device detection.
- Use the existing helper and Unix socket architecture.
- Preserve continuous phase progression in `themes/engine.cpp`.
- Keep the five existing speed names consistent with the GUI and backend.
- Clamp calculated values to valid RGB channel ranges before converting them
  to `uint8_t`.
- Keep theme registration order unchanged unless there is a specific reason
  to change it.
- Update this document's alphabetical catalog and effect descriptions when
  adding or changing procedural themes.
- Back up existing files before modifying them.

## Source reference

| File | Purpose |
|---|---|
| `themes/theme.h` | Shared theme structure and color-function interface |
| `themes/engine.cpp` | Animation loop, phase progression and color transmission |
| `themes/generated-themes.cpp` | Theme declarations and registry |
| `Makefile` | Theme source compilation and helper build |
| `ornata_gui_custom_effects.py` | GUI effect definitions and backend selection |
| `ornata_gui_device.py` | GUI-to-helper backend communication |
| `ornata-helper.cpp` | Helper command handling |

---

## Summary

Procedural effects generate animated RGB values from a continuously advancing
phase. Each theme combines mathematical functions and color ranges to create
its own visual character, while sharing the same animation engine, speed
control and helper architecture.
