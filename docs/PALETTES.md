# Custom Color Palettes (`docs/PALETTES.md`)

The **Palette** generator lets you create, edit, and run smooth multi-color
gradient animations across the Razer Ornata V3 X using custom JSON color stops
and selectable color-space interpolation.

---

## Palette Editor (`Custom Effects...` -> `Palette`)

When **Generator** is set to **Palette** in **Custom Effects**, three palette
management buttons appear below the effect selector:

* **`+ Add`:** Open the Palette Editor to create a new custom palette.
* **`Edit`:** Modify the name, color stops, or interpolation mode of the
  currently selected palette.
* **`Remove`:** Delete the selected palette JSON file from `palettes/`.

---

## Configuration Options

* **Name:** Display name of the palette (saved as `palettes/<slug>.json`).
* **Colors (1 to 10 stops):** Ordered list of hex colors (`#RRGGBB`) picked via
  the color chooser or entered manually. Single-color palettes hold a steady
  custom frame; 2–10 colors loop smoothly across the sequence.
* **Interpolation Mode:**
  * **`rgb`:** Linear interpolation in sRGB channel space.
  * **`hsv`:** Shortest-path hue, saturation, and value interpolation.
  * **`hsl`:** Shortest-path hue, saturation, and lightness interpolation.
* **Speed:** Standard 5-step animation timing (`Very Slow` 150 ms, `Slow`
  120 ms, `Normal` 100 ms, `Fast` 75 ms, `Very Fast` 60 ms).

---

## JSON File Format (`palettes/*.json`)

Palettes are stored as UTF-8 JSON files inside `palettes/`:

```json
{
  "name": "Nordic Aurora",
  "colors": [
    "#0b1d26",
    "#1f6f8b",
    "#99a8b2",
    "#4ecca3"
  ],
  "interpolation": "hsv"
}
```

---

## Helper Socket Command

The GUI sends custom palette animations to `ornata-helper` using:

    palette <speed> <interpolation> <hex1> [hex2 ... hex10]

Example:

    printf 'palette normal hsv 0b1d26 1f6f8b 99a8b2 4ecca3
' | nc -U /tmp/razer-ornata.sock

A successful response is `PALETTE_OK`.
