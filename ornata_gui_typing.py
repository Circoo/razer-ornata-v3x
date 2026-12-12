import re

from ornata_gui_device import run_backend


TYPING_SPEED_FLASH_MS = {
    "Very Slow": 250,
    "Slow": 175,
    "Normal": 100,
    "Fast": 60,
    "Very Fast": 30,
}


def apply_typing(
    color,
    speed,
    mode="Hue Shift +60°",
    previous_backlight=True
):
    typing_modes = {
        "Hue Shift -60°": "-60",
        "Hue Shift -30°": "-30",
        "Hue Shift +30°": "+30",
        "Hue Shift +60°": "+60",
    }

    backend_mode = typing_modes.get(mode)

    if backend_mode is None:
        return False, f"Invalid Typing mode: {mode}"

    flash_ms = TYPING_SPEED_FLASH_MS.get(speed)

    if flash_ms is None:
        return False, f"Invalid Typing speed: {speed}"

    color = color.lstrip("#").lower()

    if not re.fullmatch(r"[0-9a-f]{6}", color):
        return False, f"Invalid Typing color: {color}"

    r = color[0:2]
    g = color[2:4]
    b = color[4:6]

    if not run_backend(
        "ornata-stop"
    ):
        return False, "Failed to stop current effect"

    if not run_backend(
        "ornata-typing-start",
        backend_mode,
        r,
        g,
        b,
        str(flash_ms),
        "51"
    ):
        return False, "Failed to start Typing"

    return True, f"Typing — {speed}"


def update_typing_speed(speed):
    flash_ms = TYPING_SPEED_FLASH_MS.get(speed)

    if flash_ms is None:
        return False, f"Invalid Typing speed: {speed}"

    if not run_backend(
        "ornata-typing-speed",
        str(flash_ms)
    ):
        return False, "Failed to update Typing speed"

    return True, f"Typing — {speed}"
