# Custom Color Palettes (`docs/PALETTES.md`)

The **Palette** generator lets you create, edit, and run smooth multi-color gradient animations across the Razer Ornata V3 X using custom JSON color stops and selectable color-space interpolation.

## Palette Editor (`Custom Effects...` -> `Palette`)

* **`+ Add`:** Open the Palette Editor to create a new custom palette.
* **`Edit`:** Modify the name, color stops, or interpolation mode of the selected palette.
* **`Remove`:** Delete the selected palette JSON file from `palettes/`.

## Configuration Options

* **Name:** Display name of the palette (saved as `palettes/<slug>.json`).
* **Colors (1 to 10 stops):** Ordered list of hex colors (`#RRGGBB`). Single-color palettes hold a steady frame; 2-10 colors loop smoothly across the sequence.
* **Interpolation Mode:** `rgb` (linear sRGB), `hsv` (shortest-path hue/saturation/value), or `hsl` (shortest-path hue/saturation/lightness).
* **Speed:** `Very Slow` (150 ms), `Slow` (120 ms), `Normal` (100 ms), `Fast` (75 ms), `Very Fast` (60 ms).

## JSON File Format (`palettes/*.json`)

```json
{
  "name": "Nordic Aurora",
  "colors": ["#0b1d26", "#1f6f8b", "#99a8b2", "#4ecca3"],
  "interpolation": "hsv"
}
```

## Helper Socket Command

    palette <speed> <interpolation> <hex1> [hex2 ... hex10]

A successful response is `PALETTE_OK`.
