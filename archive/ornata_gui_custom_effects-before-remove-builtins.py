from ornata_gui_device import run_backend


THEMES = {
    "Rainbow": "rainbow",
    "Blue-White": "blue-white",
    "Ocean": "ocean",
    "Aurora": "aurora",
    "Fire": "fire",
    "Purple-Magenta": "purple-magenta",
    "Sunset": "sunset",
    "Forest": "forest",
    "Ice": "ice",
    "Neon": "neon",
    "Cyberpunk": "cyberpunk",
}


SPEEDS = {
    "Very Slow": "very-slow",
    "Slow": "slow",
    "Normal": "normal",
    "Fast": "fast",
    "Very Fast": "very-fast",
}


EFFECTS = {
    "Rainbow": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Blue-White": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Ocean": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Aurora": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Fire": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Purple-Magenta": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Sunset": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Forest": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Ice": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Neon": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Cyberpunk": {
        "type": "theme",
        "controls": ["speed"],
        "status": "implemented",
    },
    "Single Color": {
        "type": "color",
        "controls": ["color"],
        "status": "implemented",
    },
    "None": {
        "type": "none",
        "controls": [],
        "status": "implemented",
    },
    "Spectrum": {
        "type": "spectrum",
        "controls": [],
        "status": "implemented",
    },
    "Breathing": {
        "type": "breathing",
        "controls": ["color"],
        "status": "implemented",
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

    if effect_type == "color":
        rgb = color.lstrip("#")

        if len(rgb) != 6:
            return False, "Invalid color"

        if run_backend(
            "ornata-effect",
            "static",
            rgb[0:2],
            rgb[2:4],
            rgb[4:6]
        ):
            return True, f"Single Color — #{rgb}"

        return False, "Failed to apply Single Color"

    if effect_type == "none":
        if run_backend("ornata-none"):
            return True, "Effect set to None"

        return False, "Failed to disable effect"

    if effect_type == "spectrum":
        if run_backend("ornata-spectrum"):
            return True, "Effect set to Spectrum"

        return False, "Failed to apply Spectrum"

    if effect_type == "breathing":
        if run_backend("ornata-breathing"):
            return True, f"Breathing — {color}"

        return False, "Failed to apply Breathing"

    return False, f"{effect} is not implemented"


def stop_effect():
    if run_backend("ornata-stop"):
        return True, "Effect stopped"

    return False, "Failed to stop effect"
