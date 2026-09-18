import json
from pathlib import Path
from ornata_gui_device import run_backend

PALETTE_DIR = Path(__file__).parent / "palettes"
WOW_THEME_DIR = Path(__file__).parent / "wow-themes"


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

        if not isinstance(name, str):
            continue

        if not isinstance(colors, list):
            continue

        if not 1 <= len(colors) <= 5:
            continue

        if not all(
            isinstance(color, str)
            and len(color) == 7
            and color.startswith("#")
            for color in colors
        ):
            continue

        palettes[name] = {
            "colors": colors,
            "file": path,
        }

    return palettes


PALETTES = load_palettes()

def load_wow_themes():
    themes = {}

    if not WOW_THEME_DIR.is_dir():
        return themes

    required_roles = {
        "dark",
        "primary",
        "secondary",
        "accent1",
        "accent2",
    }

    for path in sorted(WOW_THEME_DIR.glob("*.json")):
        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError):
            continue

        name = data.get("name")
        effect = data.get("effect")
        colors = data.get("colors")

        if not isinstance(name, str):
            continue

        if effect != "wow-combat":
            continue

        if not isinstance(colors, dict):
            continue

        if set(colors.keys()) != required_roles:
            continue

        if not all(
            isinstance(color, str)
            and len(color) == 7
            and color.startswith("#")
            for color in colors.values()
        ):
            continue

        themes[name] = {
            "effect": effect,
            "colors": colors,
            "file": path,
        }

    return themes


WOW_THEMES = load_wow_themes()

EFFECTS = {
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
    "Cyberpunk": {
        "type": "palette",
        "controls": ["speed"],
        "status": "implemented",
        "math": "Linear interpolation",
        "details": [
            "Palette colors: 8",
            "#140032",
            "#6400DC",
            "#DC00B4",
            "#FF1478",
            "#00DCFF",
            "#0050FF",
            "#6400DC",
            "#140032",
        ],
    },
    "Morse Code": {
        "type": "signal",
        "controls": ["message", "color", "speed"],
        "status": "investigation",
    },
    "Typing": {
        "type": "signal",
        "controls": ["message", "color", "speed"],
        "status": "investigation",
    },
}

def get_effects():
    return list(EFFECTS.keys())


def get_palette_names():
    return sorted(PALETTES.keys())


def get_palette(name):
    return PALETTES.get(name)

def get_wow_theme_names():
    return sorted(WOW_THEMES.keys())


def get_wow_theme(name):
    return WOW_THEMES.get(name)


def get_effect_definition(effect):
    definition = EFFECTS.get(effect)

    if definition:
        return definition

    palette = PALETTES.get(effect)

    if palette:
        colors = palette["colors"]

        return {
            "type": "palette",
            "controls": ["speed"],
            "status": "json",
            "math": "Linear interpolation",
            "details": [
                f"Palette colors: {len(colors)}",
                *colors,
            ],
        }

    wow_theme = WOW_THEMES.get(effect)

    if wow_theme:
        colors = wow_theme["colors"]

        return {
            "type": "wow-theme",
            "controls": ["speed"],
            "status": "json",
            "math": "WoW Combat",
            "details": [
                f"Dark: {colors['dark']}",
                f"Primary: {colors['primary']}",
                f"Secondary: {colors['secondary']}",
                f"Accent 1: {colors['accent1']}",
                f"Accent 2: {colors['accent2']}",
            ],
        }

    return None

    colors = palette["colors"]

    return {
        "type": "palette",
        "controls": ["speed"],
        "status": "json",
        "math": "Linear interpolation",
        "details": [
            f"Palette colors: {len(colors)}",
            *colors,
        ],
    }


def apply_effect(effect, color, speed):
    palette = PALETTES.get(effect)

    if palette:
        backend_speed = {
            "Very Slow": "very-slow",
            "Slow": "slow",
            "Normal": "normal",
            "Fast": "fast",
            "Very Fast": "very-fast",
        }[speed]
        colors = [
            color.lstrip("#").lower()
            for color in palette["colors"]
        ]

        if run_backend(
            "ornata-palette",
            backend_speed,
            *colors
        ):
            return True, f"{effect} — {speed}"

        return False, f"Failed to apply {effect}"

    wow_theme = WOW_THEMES.get(effect)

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
            *wow_colors
        ):
            return True, f"{effect} — {speed}"

        return False, f"Failed to apply {effect}"

    definition = EFFECTS.get(effect)

    if not definition:
        return False, f"Unknown effect: {effect}"

    if definition["status"] == "investigation":
        return False, f"{effect} is under investigation"

    effect_type = definition["type"]

    if effect_type == "theme":
        backend_speed = SPEEDS[speed]

        if run_backend(
            "ornata-theme",
            THEMES[effect],
            backend_speed
        ):
            return True, f"{effect} — {speed}"

        return False, f"Failed to apply {effect}"

    return False, f"{effect} is not implemented"

def stop_effect():
    if run_backend("ornata-stop"):
        return True, "Effect stopped"

    return False, "Failed to stop effect"
