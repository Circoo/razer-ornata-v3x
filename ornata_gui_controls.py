from ornata_gui_custom_effects import stop_effect
from ornata_gui_device import run_backend

def set_backlight(enabled, backlight_slider):
    if enabled:
        if run_backend("ornata-backlight-on"):
            backlight_slider.set(1)
            return True
    else:
        if run_backend("ornata-backlight-off"):
            backlight_slider.set(0)
            return False

    return None


def set_game_led(enabled, game_led_slider):
    if enabled:
        if run_backend("ornata-game-led-on"):
            game_led_slider.set(1)
            return True
    else:
        if run_backend("ornata-game-led-off"):
            game_led_slider.set(0)
            return False

    return None

def set_brightness(
    value,
    brightness_var,
    brightness_value_var,
    status_var,
    updating_controls
):
    percent = int(float(value))


    if updating_controls:
        return

    brightness = round(
        percent * 255 / 100
    )

    if not run_backend(
        "ornata-brightness",
        str(brightness)
    ):
        return

    brightness_value_var.set(
        f"{brightness} ({percent}%)"
    )

    status_var.set(
        f"Brightness set to {percent}%"
    )

def apply_static_color(hex_color, stop_palette, backlight_slider, status_var):
    r = hex_color[1:3]
    g = hex_color[3:5]
    b = hex_color[5:7]

    status_var.set(f"Setting color to {hex_color}...")
    stop_effect()
    stop_palette()
    try:
        from ornata_gui_custom_effects_ui import clear_saved_custom_effect
        clear_saved_custom_effect()
    except Exception:
        pass

    if run_backend("ornata-backlight-on"):
        backlight_slider.set(1)

    return run_backend("ornata-effect", "static", r, g, b)


def set_effect(
    effect,
    current_color,
    effect_value_var,
    status_var,
    stop_palette
):
    stop_effect()
    try:
        from ornata_gui_custom_effects_ui import clear_saved_custom_effect
        clear_saved_custom_effect()
    except Exception:
        pass

    if effect == "Static":
        r = current_color[1:3]
        g = current_color[3:5]
        b = current_color[5:7]

        run_backend("ornata-backlight-on")
        if not run_backend(
            "ornata-effect",
            "static",
            r,
            g,
            b
        ):
            return

        effect_value_var.set(f"Built-in: {effect}")
        status_var.set(
            f"Effect set to {effect}"
        )
        return True

    if effect == "None":
        program = "ornata-none"
    elif effect == "Spectrum":
        program = "ornata-spectrum"
    elif effect == "Breathing":
        program = "ornata-breathing"
    else:
        return

    if effect != "None":
        run_backend("ornata-backlight-on")
    if not run_backend(program):
        return

    effect_value_var.set(f"Built-in: {effect}")

    status_var.set(
        f"Effect set to {effect}"
    )
    return True

    return True
