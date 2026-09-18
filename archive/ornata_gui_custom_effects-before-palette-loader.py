from ornata_gui_device import run_backend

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


def get_effect_definition(effect):
    return EFFECTS.get(effect)

def apply_effect(effect, color, speed):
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
