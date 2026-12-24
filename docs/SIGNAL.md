# Signal Generator & Morse Code (`docs/SIGNAL.md`)

> [!WARNING]
> **Photosensitivity / Epilepsy Warning:** High-contrast flashing light signals — especially **Fast** and **Very Fast** Morse Code speeds — may trigger seizures in people with photosensitive epilepsy. Discontinue use immediately if you experience dizziness, visual disturbances, or discomfort.

The **Signal** generator in **Custom Effects** converts text messages into timed optical Morse Code flashes across the Razer Ornata V3 X backlight using the active main window color.

## Usage (`Custom Effects...` -> `Signal` -> `Morse Code`)

1. Set **Generator** to **Signal** and **Effect** to **Morse Code**.
2. Enter your **Message** (normalized to uppercase `A-Z`, `0-9`, and standard punctuation; defaults to `SOS` if left blank).
3. Choose the **Morse Speed** (`Slow`, `Normal`, `Fast`, `Very Fast`).
4. Pick the signal color from the main window Color controls (live color updates apply immediately while signaling).
5. Click **Start** (or enable **Auto-Apply**) to transmit, and **Stop** to halt signaling and restore the previous backlight state.

## Morse Timing Standard

* **Dit (`.`):** `1 unit` ON
* **Dah (`-`):** `3 units` ON
* **Intra-character gap (between dits/dahs):** `1 unit` OFF
* **Inter-character gap (between letters):** `3 units` OFF
* **Word gap (spaces):** `7 units` OFF

## Architecture

* **GUI Signal Engine (`ornata_gui_custom_effects.py`):** Runs on a daemon thread (`MORSE_THREAD`) controlled by `MORSE_STOP` so signaling can be stopped cleanly at any time.
* **Hardware Output:** Uses `ornata-custom-mode`, `ornata-custom-frame`, and `ornata-set-custom` through the helper socket.

## Audio Reactive & WoW Theme Gaming Mode (`Custom Effects...` -> `Signal` -> `Audio Reactive`)

1. **Optional WoW Target Setup:** Select **Generator -> Wow** and pick a class/spec preset first (and optionally tune **Accent 1 / Accent 2** durations and **Interpolation Smoothness** in **Edit...**).
2. Switch **Generator** to **Signal**, **Effect** to **Audio Reactive**, and choose an **Audio Mode**:
   - **Chroma Wave:** Smooth Razer hue wave accelerated by audio energy.
   - **Effect Pulse:** Modulates your last selected **Procedural** or **Palette** theme, or runs a steady **WoW** base wave (`dark`, `primary`, `secondary`) where only enabled **Accent 1 / Accent 2** colors flash on strong game audio peaks.
   - **VU Meter:** Maps live output level across a green-to-red meter gradient.
   - **Beat Flash:** High-contrast pulses on beat transients using the main window color.
3. For in-game WoW play, use **Sensitivity** (`30%?250%`) to tune accent trigger frequency: **`55%?70%`** keeps ambient audio on steady class colors while heavy combat/ability peaks trigger crisp accent flashes, whereas **`100%+`** triggers accents more frequently on medium audio hits.
