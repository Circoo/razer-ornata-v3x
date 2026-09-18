import json
import re
from pathlib import Path


WOW_THEME_DIR = Path(__file__).parent / "wow-themes"

REQUIRED_ROLES = {
    "dark",
    "primary",
    "secondary",
    "accent1",
    "accent2",
}


def load_wow_themes():
    themes = {}

    if not WOW_THEME_DIR.is_dir():
        return themes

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

        if set(colors.keys()) != REQUIRED_ROLES:
            continue

        if not all(
            isinstance(color, str)
            and len(color) == 7
            and color.startswith("#")
            for color in colors.values()
        ):
            continue

        interpolation_enabled = data.get(
            "interpolation_enabled",
            True
        )

        interpolation_duration = data.get(
            "interpolation_duration",
            400
        )

        if not isinstance(interpolation_enabled, bool):
            continue

        if (
            not isinstance(interpolation_duration, int)
            or isinstance(interpolation_duration, bool)
            or not 100 <= interpolation_duration <= 1000
        ):
            continue

        accent1_enabled = data.get(
            "accent1_enabled",
            True
        )

        accent1_duration = data.get(
            "accent1_duration",
            80
        )

        accent2_enabled = data.get(
            "accent2_enabled",
            True
        )

        accent2_duration = data.get(
            "accent2_duration",
            80
        )

        if not isinstance(accent1_enabled, bool):
            continue

        if (
            not isinstance(accent1_duration, int)
            or isinstance(accent1_duration, bool)
            or not 50 <= accent1_duration <= 300
        ):
            continue

        if not isinstance(accent2_enabled, bool):
            continue

        if (
            not isinstance(accent2_duration, int)
            or isinstance(accent2_duration, bool)
            or not 50 <= accent2_duration <= 300
        ):
            continue

        themes[name] = {
            "effect": effect,
            "colors": colors,
            "accent1_enabled": accent1_enabled,
            "accent1_duration": accent1_duration,
            "accent2_enabled": accent2_enabled,
            "accent2_duration": accent2_duration,
            "interpolation_enabled": interpolation_enabled,
            "interpolation_duration": interpolation_duration,
            "file": path,
        }

    return themes


WOW_THEMES = load_wow_themes()


def get_wow_theme_names():
    return sorted(WOW_THEMES.keys())


def get_wow_theme(name):
    return WOW_THEMES.get(name)


def _filename_for_name(name):
    filename = name.strip().lower()
    filename = re.sub(r"[^a-z0-9]+", "-", filename)
    filename = filename.strip("-")

    if not filename:
        return None

    return f"{filename}.json"


def save_wow_theme(
    name,
    colors,
    accent1_enabled=True,
    accent1_duration=80,
    accent2_enabled=True,
    accent2_duration=80,
    interpolation_enabled=True,
    interpolation_duration=400
):
    if not isinstance(name, str):
        return False

    name = name.strip()

    if not name:
        return False

    if not isinstance(colors, dict):
        return False

    if set(colors.keys()) != REQUIRED_ROLES:
        return False

    if not all(
        isinstance(color, str)
        and len(color) == 7
        and color.startswith("#")
        for color in colors.values()
    ):
        return False

    filename = _filename_for_name(name)

    if filename is None:
        return False

    if not isinstance(accent1_enabled, bool):
        return False

    if (
        not isinstance(accent1_duration, int)
        or isinstance(accent1_duration, bool)
        or not 50 <= accent1_duration <= 300
    ):
        return False

    if not isinstance(accent2_enabled, bool):
        return False

    if (
        not isinstance(accent2_duration, int)
        or isinstance(accent2_duration, bool)
        or not 50 <= accent2_duration <= 300
    ):
        return False

    if not isinstance(interpolation_enabled, bool):
        return False

    if (
        not isinstance(interpolation_duration, int)
        or isinstance(interpolation_duration, bool)
        or not 100 <= interpolation_duration <= 1000
    ):
        return False

    WOW_THEME_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    path = WOW_THEME_DIR / filename

    data = {
        "name": name,
        "effect": "wow-combat",
        "colors": {
            "dark": colors["dark"].upper(),
            "primary": colors["primary"].upper(),
            "secondary": colors["secondary"].upper(),
            "accent1": colors["accent1"].upper(),
            "accent2": colors["accent2"].upper(),
        },
        "accent1_enabled": accent1_enabled,
        "accent1_duration": accent1_duration,
        "accent2_enabled": accent2_enabled,
        "accent2_duration": accent2_duration,
        "interpolation_enabled": interpolation_enabled,
        "interpolation_duration": interpolation_duration,
    }

    try:
        with path.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=2
            )
            file.write("\n")
    except OSError:
        return False

    WOW_THEMES.clear()
    WOW_THEMES.update(load_wow_themes())

    return True


def remove_wow_theme(name):
    theme = WOW_THEMES.get(name)

    if not theme:
        return False

    path = theme.get("file")

    if not isinstance(path, Path):
        return False

    try:
        path.unlink()
    except OSError:
        return False

    WOW_THEMES.clear()
    WOW_THEMES.update(load_wow_themes())

    return True
