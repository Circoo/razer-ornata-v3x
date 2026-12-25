import json
import re
import threading
import time
from pathlib import Path

from ornata_gui_device import run_backend
from ornata_gui_typing import apply_typing
from ornata_gui_signal import get_morse_unit_sec, usb_settle
from ornata_gui_audio import AUDIO_STOP, apply_audio_reactive, stop_audio_reactive
from ornata_gui_wow_themes import get_wow_theme

PALETTE_DIR = Path(__file__).parent / "palettes"
MORSE_STOP = threading.Event()
MORSE_THREAD = None

def load_palettes():
    palettes = {}

    if not PALETTE_DIR.is_dir():
        return palettes

    for path in sorted(PALETTE_DIR.glob("*.json")):
        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError):
            continue

        name = data.get("name")
        colors = data.get("colors")
        interpolation = data.get("interpolation", "rgb")

        if not isinstance(name, str):
            continue

        if not isinstance(colors, list):
            continue

        if not 1 <= len(colors) <= 10:
            continue

        if not all(
            isinstance(color, str)
            and re.fullmatch(r"#[0-9A-Fa-f]{6}", color)
            for color in colors
        ):
            continue

        if interpolation not in ("rgb", "hsv", "hsl"):
            interpolation = "rgb"

        palettes[name] = {
            "colors": colors,
            "interpolation": interpolation,
            "file": path,
        }

    return palettes

def save_palette(name, colors, interpolation="rgb"):
    name = name.strip()

    if interpolation not in ("rgb", "hsv", "hsl"):
        raise ValueError("Invalid interpolation mode.")

    if not name:
        raise ValueError("Palette name cannot be empty.")

    if not 1 <= len(colors) <= 10:
        raise ValueError("A palette must contain 1 to 10 colors.")

    for color in colors:
        if not isinstance(color, str):
            raise ValueError("Invalid palette color.")
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
            raise ValueError(f"Invalid color: {color}")

    PALETTE_DIR.mkdir(parents=True, exist_ok=True)

    filename = re.sub(
        r"[^A-Za-z0-9_-]+",
        "-",
        name
    ).strip("-")

    if not filename:
        raise ValueError("Palette name cannot produce a valid filename.")

    path = PALETTE_DIR / f"{filename}.json"

    data = {
        "name": name,
        "colors": [color.lower() for color in colors],
        "interpolation": interpolation,
    }

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2
        )
        file.write("\n")

    PALETTES.clear()
    PALETTES.update(load_palettes())

    return path


def remove_palette(name):
    palette = PALETTES.get(name)
    path = palette.get("file") if isinstance(palette, dict) else None
    if not isinstance(path, Path) or not path.exists():
        slug = re.sub(r"[^A-Za-z0-9_-]+", "-", str(name).strip()).strip("-")
        if slug:
            cand = PALETTE_DIR / f"{slug}.json"
            if cand.exists():
                path = cand
    if not isinstance(path, Path) or not path.exists():
        return False

    try:
        path.unlink()
    except OSError:
        return False

    PALETTES.clear()
    PALETTES.update(load_palettes())

    return True


PALETTES = load_palettes()

EFFECTS = {
    "Aurora": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 2",
        "details": [
            "wave = sin(phase)",
            "wave2 = sin(phase + 2.0)",
            "Phase offsets: 0.0, 2.0",
            "R = 10–30",
            "G = 80–255",
            "B = 100–255",
        ],
    },
    "Blue-White": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 1",
        "details": [
            "wave = sin(phase)",
            "Phase offset: 0.0",
            "R = 0–255",
            "G = 0–255",
            "B = 255",
        ],
    },
    "Cyberpunk": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "8-color RGB gradient interpolation",
        "details": [
            "Built-in gradient animation",
            "Cycles through 8 predefined RGB colors",
            "Smooth interpolation between color points",
            "Color sequence: dark violet → blue → magenta → pink",
            "then cyan → blue → violet → dark violet",
            "Uses RGB interpolation, not HSV",
            "Speed controls the animation timing",
        ],
    },
    "Deep Sea": {
        "type": "procedural",
        "backend": "Deep-Sea",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Slow underwater current motion",
            "Large-scale depth variation from multiple sine waves",
            "Subtle blue-green highlights",
            "R = 1–9",
            "G = 8–78",
            "B = 28–218",
        ],
    },
    "Electric": {
        "type": "procedural",
        "backend": "Electric",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Fast sharp electrical movement",
            "Strong blue and white energy",
            "Rapid electrical pulse highlights",
        ],
    },
    "Emerald": {
        "type": "procedural",
        "backend": "Emerald",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Slow flowing emerald movement",
            "Deep green and emerald color variation",
            "Soft green highlights with darker depth",
        ],
    },
    "Fire": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 1 + squared wave",
        "details": [
            "wave = sin(phase)",
            "flame = wave²",
            "R = 150–255",
            "G = 25–160",
            "B = 2–10",
        ],
    },
    "Forest": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 2",
        "details": [
            "wave = sin(phase)",
            "wave2 = sin(phase + 1.7)",
            "Phase offsets: 0.0, 1.7",
            "R = 2–20",
            "G = 45–195",
            "B = 8–53",
        ],
    },
    "Galaxy": {
        "type": "procedural",
        "backend": "Galaxy",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Slow movement through a dark interstellar cloud",
            "Large-scale nebula variation from multiple sine waves",
            "Muted violet and deep blue color movement",
            "Small distant star-like highlights",
        ],
    },
    "Golden": {
        "type": "procedural",
        "backend": "Golden",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Faster flowing golden movement",
            "Warm gold and amber variation",
            "Energetic golden highlights",
        ],
    },
    "Ice": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 2",
        "details": [
            "wave = sin(phase)",
            "wave2 = sin(phase + 1.7)",
            "Phase offsets: 0.0, 1.7",
            "R = 80–255",
            "G = 170–255",
            "B = 255",
        ],
    },
    "Lava": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Large molten structures from multiple sine waves",
            "Heat = flow1 × 0.55 + flow2 × 0.30 + flow3 × 0.15",
            "Molten areas use power curves",
            "Bright crack-like highlights",
            "R = 35–255",
            "G = 3–138",
            "B = 1–17",
        ],
    },
    "Midnight": {
        "type": "procedural",
        "backend": "Midnight",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Slow dark night-sky movement",
            "Subtle blue and violet depth",
            "Faint distant highlight pulses",
        ],
    },
    "Neon": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3",
        "details": [
            "wave1 = sin(phase)",
            "wave2 = sin(phase + 2.1)",
            "wave3 = sin(phase + 4.2)",
            "Phase offsets: 0.0, 2.1, 4.2",
            "R = 70–255",
            "G = 60–255",
            "B = 80–255",
        ],
    },
    "Ocean": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 2",
        "details": [
            "wave = sin(phase)",
            "wave2 = sin(phase + 1.7)",
            "Phase offsets: 0.0, 1.7",
            "R = 5–25",
            "G = 70–200",
            "B = 150–255",
        ],
    },
    "Purple-Magenta": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 2",
        "details": [
            "wave = sin(phase)",
            "wave2 = sin(phase + 1.8)",
            "Phase offsets: 0.0, 1.8",
            "R = 100–255",
            "G = 5–50",
            "B = 100–255",
        ],
    },
    "Prism": {
        "type": "procedural",
        "backend": "Prism",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Fast flowing spectrum movement",
            "Continuous red, green and blue color waves",
            "Bright color highlights with smooth transitions",
        ],
    },
    "Rainbow": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "HSV → RGB",
        "details": [
            "Hue = phase × 180 / π",
            "HSV hue cycles through 360°",
        ],
    },
    "Rose": {
        "type": "procedural",
        "backend": "Rose",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Slow flowing rose movement",
            "Warm red and pink color variation",
            "Deep rose shadows with soft pink highlights",
        ],
    },
    "Sunset": {
        "type": "procedural",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 2",
        "details": [
            "wave = sin(phase)",
            "wave2 = sin(phase + 1.8)",
            "Phase offsets: 0.0, 1.8",
            "R = 180–255",
            "G = 35–150",
            "B = 5–30",
        ],
    },
    "Violet": {
        "type": "procedural",
        "backend": "Violet",
        "controls": ["speed"],
        "status": "implemented",
        "math": "sin() × 3 + power curves",
        "details": [
            "Slow flowing violet movement",
            "Broad violet and purple color variation",
            "Blue-violet depth and highlights",
        ],
    },

    "Morse Code": {
        "type": "signal",
        "controls": ["message", "morse-speed"],
        "status": "investigation",
    },
    "Typing": {
        "type": "signal",
        "controls": ["typing-mode", "speed"],
        "status": "active",
    },
    "Audio Reactive": {
        "type": "signal",
        "controls": ["audio-mode", "speed", "audio-sensitivity"],
        "status": "active",
    },
}

def get_effects():
    return list(EFFECTS.keys())


def get_palette_names():
    return sorted(PALETTES.keys())


def get_palette(name):
    return PALETTES.get(name)


def get_effect_definition(effect):
    definition = EFFECTS.get(effect)

    if definition:
        return definition

    palette = PALETTES.get(effect)

    if palette:
        colors = palette["colors"]
        interpolation = palette.get("interpolation", "rgb")

        return {
            "type": "palette",
            "controls": ["speed"],
            "status": "json",
            "math": f"{interpolation.upper()} interpolation",
            "details": [
                f"Palette colors: {len(colors)}",
                *colors,
            ],
        }

    wow_theme = get_wow_theme(effect)

    if wow_theme:
        return {
            "type": "wow-theme",
            "controls": ["speed"],
            "status": "json",
            "math": "Fixed combat sequence",
            "details": [
                "Colors: 5",
                "Effect: Fixed combat sequence",
                (
                    "Interpolation: Smooth"
                    if wow_theme["interpolation_enabled"]
                    else "Interpolation: Off"
                ),
            ],
        }

    return None

MORSE_CODE = {
    "A": ".-",
    "B": "-...",
    "C": "-.-.",
    "D": "-..",
    "E": ".",
    "F": "..-.",
    "G": "--.",
    "H": "....",
    "I": "..",
    "J": ".---",
    "K": "-.-",
    "L": ".-..",
    "M": "--",
    "N": "-.",
    "O": "---",
    "P": ".--.",
    "Q": "--.-",
    "R": ".-.",
    "S": "...",
    "T": "-",
    "U": "..-",
    "V": "...-",
    "W": ".--",
    "X": "-..-",
    "Y": "-.--",
    "Z": "--..",
    "0": "-----",
    "1": ".----",
    "2": "..---",
    "3": "...--",
    "4": "....-",
    "5": ".....",
    "6": "-....",
    "7": "--...",
    "8": "---..",
    "9": "----.",
}


def _morse_sleep(seconds):
    return not MORSE_STOP.wait(seconds)


def _set_morse_color(color):
    color = color.lstrip("#").lower()

    if len(color) != 6:
        return False

    r = color[0:2]
    g = color[2:4]
    b = color[4:6]

    return run_backend(
        "ornata-custom-frame",
        r,
        g,
        b
    )

def _set_morse_black():
    return run_backend(
        "ornata-custom-frame",
        "00",
        "00",
        "00"
    )

def _morse_wait_until(deadline):
    remaining = deadline - time.monotonic()

    if remaining <= 0:
        return not MORSE_STOP.is_set()

    return not MORSE_STOP.wait(remaining)

def _morse_worker(message, color, speed, previous_backlight):
    unit = get_morse_unit_sec(speed)

    words = message.upper().split()

    try:
        if not run_backend("ornata-custom-mode"):
            return

        while not MORSE_STOP.is_set():
            if not _set_morse_black():
                return

            if not _morse_sleep(2.0):
                return

            for word_index, word in enumerate(words):
                if MORSE_STOP.is_set():
                    return

                for letter_index, letter in enumerate(word):
                    code = MORSE_CODE.get(letter)

                    if code is None:
                        continue

                    for symbol_index, symbol in enumerate(code):
                        if MORSE_STOP.is_set():
                            return

                        if not _set_morse_color(color):
                            return

                        if not usb_settle(MORSE_STOP):
                            return

                        duration = (
                            unit
                            if symbol == "."
                            else unit * 3
                        )

                        if not _morse_sleep(duration):
                            return

                        if not _set_morse_black():
                            return

                        if symbol_index < len(code) - 1:
                            if not _morse_sleep(unit):
                                return

                    if letter_index < len(word) - 1:
                        if not _morse_sleep(unit * 2):
                            return

                if word_index < len(words) - 1:
                    if not _morse_sleep(unit * 4):
                        return

            if not _morse_sleep(2.0):
                return

    finally:
        run_backend(
            "ornata-backlight-on"
            if previous_backlight
            else "ornata-backlight-off"
        )


def apply_morse(
    message,
    color,
    speed,
    previous_backlight=True
):
    global MORSE_THREAD

    message = message.strip()

    if not message:
        return False, "Morse message is empty"

    if not any(
        character in MORSE_CODE
        for character in message.upper()
    ):
        return False, "Morse message contains no supported characters"

    MORSE_STOP.set()

    if (
        MORSE_THREAD is not None
        and MORSE_THREAD.is_alive()
    ):
        MORSE_THREAD.join(timeout=0.5)

    MORSE_STOP.clear()

    if not run_backend("ornata-stop"):
        return False, "Failed to stop current effect"

    MORSE_THREAD = threading.Thread(
        target=_morse_worker,
        args=(
            message,
            color,
            speed,
            previous_backlight
        ),
        daemon=True
    )

    MORSE_THREAD.start()

    return True, f"Morse Code — {speed}"

def apply_effect(
    effect,
    color,
    speed,
    message="",
    previous_backlight=True,
    typing_mode="Hue Shift +60°",
    generator="Procedural",
    audio_mode="Chroma Wave",
    audio_sensitivity=100,
    audio_turbo=False
):
    if effect != "Morse Code":
        MORSE_STOP.set()
    if effect != "Audio Reactive":
        stop_audio_reactive()

    if not run_backend("ornata-stop"):
        return False, "Failed to stop current effect"

    palette = PALETTES.get(effect) if generator == "Palette" else None

    if palette:
        backend_speed = {
            "Very Slow": "very-slow",
            "Slow": "slow",
            "Normal": "normal",
            "Fast": "fast",
            "Very Fast": "very-fast",
        }[speed]
        interpolation = palette.get("interpolation", "rgb")

        colors = [
            color.lstrip("#").lower()
            for color in palette["colors"]
        ]

        if run_backend(
            "ornata-palette",
            backend_speed,
            interpolation,
            *colors
        ):
            return True, f"{effect} — {speed}"

        return False, f"Failed to apply {effect}"

    wow_theme = get_wow_theme(effect) if generator == "Wow" else None

    if wow_theme:
        backend_speed = {
            "Very Slow": "very-slow",
            "Slow": "slow",
            "Normal": "normal",
            "Fast": "fast",
            "Very Fast": "very-fast",
        }[speed]

        colors = wow_theme["colors"]

        wow_colors = [
            colors["dark"].lstrip("#").lower(),
            colors["primary"].lstrip("#").lower(),
            colors["secondary"].lstrip("#").lower(),
            colors["accent1"].lstrip("#").lower(),
            colors["accent2"].lstrip("#").lower(),
        ]

        if run_backend(
            "ornata-wow-combat",
            backend_speed,
            *wow_colors,
            "1" if wow_theme["accent1_enabled"] else "0",
            str(wow_theme["accent1_duration"]),
            "1" if wow_theme["accent2_enabled"] else "0",
            str(wow_theme["accent2_duration"]),
            "1" if wow_theme["interpolation_enabled"] else "0",
            str(wow_theme["interpolation_duration"])
        ):
            return True, f"{effect} — {speed}"

        return False, f"Failed to apply {effect}"

    if effect == "Morse Code":
        return apply_morse(
            message,
            color,
            speed,
            previous_backlight
        )

    if effect == "Typing":
        return apply_typing(
            color,
            speed,
            typing_mode,
            previous_backlight
        )

    if effect == "Audio Reactive":
        return apply_audio_reactive(color, speed, audio_mode, previous_backlight, audio_sensitivity, audio_turbo)


    definition = EFFECTS.get(effect) if generator == "Procedural" else None

    if not definition:
        return False, f"Unknown effect: {effect}"

    if definition["status"] == "investigation":
        return False, f"{effect} is under investigation"

    effect_type = definition["type"]

    if effect_type == "procedural":
        backend_speed = {
            "Very Slow": "very-slow",
            "Slow": "slow",
            "Normal": "normal",
            "Fast": "fast",
            "Very Fast": "very-fast",
        }[speed]

        backend_effect = definition.get("backend", effect)

        if run_backend(
            "ornata-theme",
            backend_effect,
            backend_speed
        ):
            return True, f"{effect} — {speed}"

        return False, f"Failed to apply {effect}"

    return False, f"{effect} is not implemented"

def stop_effect():
    global MORSE_THREAD
    MORSE_STOP.set()
    AUDIO_STOP.set()
    try:
        stop_audio_reactive()
    except Exception:
        pass
    if MORSE_THREAD is not None and MORSE_THREAD.is_alive():
        try:
            MORSE_THREAD.join(timeout=0.35)
        except Exception:
            pass
        MORSE_THREAD = None

    if run_backend("ornata-stop"):
        return True, "Effect stopped"

    return False, "Failed to stop effect"
