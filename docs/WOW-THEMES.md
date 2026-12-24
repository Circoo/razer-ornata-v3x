# World of Warcraft Themes

## Overview

The WoW Themes tab provides World of Warcraft-inspired keyboard lighting
themes for the Razer Ornata V3 X.

Themes are stored as JSON files in:

    wow-themes/

The GUI loads the available theme names from this directory.

Each theme can define:

- Base/dark color
- Primary color
- Secondary color
- Accent 1
- Accent 2
- Accent enable/disable state
- Accent flash duration
- Color interpolation
- Interpolation duration

---

## Theme JSON format

A WoW theme uses the following structure:

    {
      "name": "Glitter Paladin",
      "effect": "wow-combat",
      "colors": {
        "dark": "#12030A",
        "primary": "#F58CBA",
        "secondary": "#FFD6E5",
        "accent1": "#FFFFFF",
        "accent2": "#FF9FC5"
      },
      "accent1_enabled": true,
      "accent1_duration": 120,
      "accent2_enabled": true,
      "accent2_duration": 100,
      "interpolation_enabled": true,
      "interpolation_duration": 300
    }

The `name` field should match the intended display name of the theme.

The filename should use a matching descriptive name. For example:

    glitter-paladin.json

with:

    "name": "Glitter Paladin"

---

## Colors

The theme contains five color roles.

### Dark

The dark/background color used as the low-light state.

Example:

    "dark": "#12030A"

### Primary

The main theme color.

Example:

    "primary": "#F58CBA"

### Secondary

The secondary color used for transitions and variation.

Example:

    "secondary": "#FFD6E5"

### Accent 1

The first special-effect color.

Example:

    "accent1": "#FFFFFF"

### Accent 2

The second special-effect color.

Example:

    "accent2": "#FF9FC5"

All colors use standard `#RRGGBB` hexadecimal notation.

---

## Accent effects

Accent effects can be independently enabled or disabled.

Example:

    "accent1_enabled": true,
    "accent2_enabled": false

This allows a theme to use only one accent, both accents, or no accent
flashes.

The accent colors remain part of the theme even when their corresponding
effects are disabled.

---

## Accent duration

Each accent has its own duration:

    "accent1_duration": 120,
    "accent2_duration": 100

The supported duration range is:

    50–300 ms

Shorter durations produce shorter flashes.

Longer durations produce longer visible accent flashes.

---

## Interpolation

Color interpolation controls whether transitions between theme colors are
smoothly interpolated.

Enabled:

    "interpolation_enabled": true

Disabled:

    "interpolation_enabled": false

When interpolation is enabled, the transition duration is controlled by:

    "interpolation_duration": 300

The supported interpolation duration range is:

    100–1000 ms

---

## Creating a theme

Create a new JSON file in:

    wow-themes/

For example:

    edit wow-themes/glitter-paladin.json

Use a unique theme name and valid `#RRGGBB` colors.

After saving the file, validate the JSON with:

    python3 -m json.tool wow-themes/glitter-paladin.json

A valid file should be printed as formatted JSON without an error.

---

## Editing a theme

Existing themes can be edited from the WoW Themes interface.

The Edit Theme dialog allows the theme settings to be changed without
manually editing the JSON file.

Changes include:

- Theme name
- Colors
- Accent 1 enabled/disabled
- Accent 1 duration
- Accent 2 enabled/disabled
- Accent 2 duration
- Interpolation enabled/disabled
- Interpolation duration

The Apply button saves the edited theme settings.

---

## Removing a theme

Themes can be removed through the WoW Themes interface.

Removal should be confirmed before the JSON file is deleted.

---

## Example: Glitter Paladin

The Glitter Paladin theme uses the World of Warcraft Paladin class-color
family together with white and pink highlights.

Current colors:

    Dark       #12030A
    Primary    #F58CBA
    Secondary  #FFD6E5
    Accent 1   #FFFFFF
    Accent 2   #FF9FC5

The theme uses pink and white rather than yellow/gold for its glitter
accents.

---

## Validation

Validate an individual theme:

    python3 -m json.tool wow-themes/glitter-paladin.json

Validate all WoW theme files:

    for file in wow-themes/*.json
        python3 -m json.tool "$file" >/dev/null; or echo "Invalid: $file"
    end

Python syntax can be checked with:

    python3 -m py_compile \
        ornata_gui_wow_themes.py \
        ornata_gui_wow_themes_ui.py

The GUI should also be tested after changing theme files.

---

## Combining WoW Themes with Audio Reactive (In-Game Combat Accents)

You can pair any World of Warcraft theme with **Signal -> Audio Reactive -> Effect Pulse** so your keyboard holds a steady class/spec wave during normal play and flashes **Accent 1** / **Accent 2** on strong in-game combat audio peaks:

1. In **Custom Effects...**, set **Generator** to **Wow** and select your class or specialization preset (for example, **Warrior**, **Frost Mage**, or **Rogue Modern**).
2. *(Optional)* Click **Edit...** to tune **Accent 1** / **Accent 2** durations (`ms`) and **Interpolation Smoothness** (`0?1000`), then click **Save** or **Apply**.
3. Switch **Generator** to **Signal**, set **Effect** to **Audio Reactive**, and choose **Audio Mode -> Effect Pulse** (the **Generator information** box will confirm `Target Effect: <Theme> (Wow)`).
4. Set **Sensitivity** (`30%?250%`) to control how often accents fire (`55%?70%` reserves **Accent 1** and **Accent 2** for heavy combat/spell peaks; `100%+` triggers accents more frequently on medium hits) and set **Speed** to **Fast** or **Very Fast**:
   - **Base wave (`dark`, `primary`, `secondary`):** Flows smoothly at steady brightness without distracting full-keyboard brightness pumping.
   - **Combat audio peaks (`accent1`, `accent2`):** Only enabled accent colors flash for their configured durations when strong game audio transients occur.

---

## File location

All WoW theme definitions belong in:

    wow-themes/

The WoW Themes GUI code is separated into the theme data and user-interface
modules.

The theme JSON files contain the theme configuration, while the GUI provides
the interface for selecting, adding, editing, and removing themes.

## Included presets

The repository ships with seven ready-to-use class and specialization presets in
`wow-themes/`:

- `druid-restoration.json` (**Druid Restoration**)
- `fire-mage.json` (**Fire Mage**)
- `frost-mage.json` (**Frost Mage**)
- `glitter-paladin.json` (**Glitter Paladin**)
- `hunter-beast-mastery.json` (**Hunter Beast Mastery**)
- `rogue-classic.json` (**Rogue Classic**)
- `rogue-modern.json` (**Rogue Modern**)

Selecting a built-in effect (such as **Static**) on the main window or clicking
**Stop** in **Custom Effects** automatically stops the running `wow-combat`
animation; changing the main **Color** updates `current_color` without
interrupting an active `wow-combat` theme.

## Photosensitivity Warning

> **Epilepsy Notice:** Rapid flashing or high-contrast lighting effects (fast WoW theme accent flashes and combat pulses) may trigger seizures in individuals with photosensitive epilepsy. Use slower speeds or disable rapid flashes if sensitive.
