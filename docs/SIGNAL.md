# Signal Generator & Morse Code (`docs/SIGNAL.md`)

> [!WARNING]
> **Photosensitivity / Epilepsy Warning:** High-contrast flashing light signals
> — especially **Fast** and **Very Fast** Morse Code speeds — may trigger
> seizures in people with photosensitive epilepsy. Discontinue use immediately
> if you experience dizziness, visual disturbances, or discomfort.

The **Signal** generator in **Custom Effects** converts text messages into
timed optical Morse Code flashes across the Razer Ornata V3 X backlight using
the active main window color.

---

## Usage (`Custom Effects...` -> `Signal` -> `Morse Code`)

1. Set **Generator** to **Signal** and **Effect** to **Morse Code**.
2. Enter your **Message** (automatically normalized to uppercase `A–Z`,
`0–9`, and standard punctuation; defaults to `SOS` if left blank).
3. Choose the **Morse Speed** (`Slow`, `Normal`, `Fast`, `Very Fast`).
4. Pick the signal color from the main window's **Color** controls (live color
updates apply immediately while signaling).
5. Click **Start** (or enable **Auto-Apply**) to transmit, and **Stop** to
halt signaling and restore the previous backlight state.

---

## Morse Timing Standard

Signal durations follow international ITU Morse timing ratios scaled by the
selected **Morse Speed** unit (`dit` duration):

* **Dit (`.`):** `1 unit` ON
* **Dah (`-`):** `3 units` ON
* **Intra-character gap (between dits/dahs):** `1 unit` OFF
* **Inter-character gap (between letters):** `3 units` OFF
* **Word gap (spaces):** `7 units` OFF

---

## Architecture

* **GUI Signal Engine (`ornata_gui_custom_effects.py`):** Runs on a dedicated
daemon thread (`MORSE_THREAD`) controlled by a stop event (`MORSE_STOP`) so
signaling can be interrupted cleanly at any time.
* **Hardware Output:** Uses `ornata-custom-mode`, `ornata-custom-frame`, and
`ornata-set-custom` through the helper socket so the full keyboard matrix
flashes cleanly in unison.
