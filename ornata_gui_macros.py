import sys
import json
import os
import re
import socket

BASE = os.path.dirname(os.path.abspath(__file__))
MACROS_DIR = os.path.join(BASE, "macros")
SOCKET_PATH = "/tmp/razer-ornata.sock"

# Linux/FreeBSD evdev keycodes (matches win32_evdev.cpp translation as well)
KEYCODE_NAMES = {
    0: "None",
    1: "Esc",
    2: "1",
    3: "2",
    4: "3",
    5: "4",
    6: "5",
    7: "6",
    8: "7",
    9: "8",
    10: "9",
    11: "0",
    12: "-",
    13: "=",
    14: "Backspace",
    15: "Tab",
    16: "Q",
    17: "W",
    18: "E",
    19: "R",
    20: "T",
    21: "Y",
    22: "U",
    23: "I",
    24: "O",
    25: "P",
    26: "[",
    27: "]",
    28: "Enter",
    29: "Left Ctrl",
    30: "A",
    31: "S",
    32: "D",
    33: "F",
    34: "G",
    35: "H",
    36: "J",
    37: "K",
    38: "L",
    39: ";",
    40: "'",
    41: "`",
    42: "Left Shift",
    43: "\\",
    44: "Z",
    45: "X",
    46: "C",
    47: "V",
    48: "B",
    49: "N",
    50: "M",
    51: ",",
    52: ".",
    53: "/",
    54: "Right Shift",
    55: "Numpad *",
    56: "Left Alt",
    57: "Space",
    58: "Caps Lock",
    59: "F1",
    60: "F2",
    61: "F3",
    62: "F4",
    63: "F5",
    64: "F6",
    65: "F7",
    66: "F8",
    67: "F9",
    68: "F10",
    69: "Num Lock",
    70: "Scroll Lock",
    71: "Numpad 7",
    72: "Numpad 8",
    73: "Numpad 9",
    74: "Numpad -",
    75: "Numpad 4",
    76: "Numpad 5",
    77: "Numpad 6",
    78: "Numpad +",
    79: "Numpad 1",
    80: "Numpad 2",
    81: "Numpad 3",
    82: "Numpad 0",
    83: "Numpad .",
    87: "F11",
    88: "F12",
    96: "Numpad Enter",
    97: "Right Ctrl",
    98: "Numpad /",
    100: "Right Alt",
    102: "Home",
    103: "Up",
    104: "Page Up",
    105: "Left",
    106: "Right",
    107: "End",
    108: "Down",
    109: "Page Down",
    110: "Insert",
    111: "Delete",
    125: "Left Super",
    126: "Right Super",
}

NAME_TO_KEYCODE = {
    name.casefold(): code for code, name in KEYCODE_NAMES.items()
}

# Tk keysym -> evdev keycode mapping for interactive trigger/step key capture
KEYSYM_TO_KEYCODE = {
    "escape": 1,
    "1": 2,
    "2": 3,
    "3": 4,
    "4": 5,
    "5": 6,
    "6": 7,
    "7": 8,
    "8": 9,
    "9": 10,
    "0": 11,
    "minus": 12,
    "equal": 13,
    "backspace": 14,
    "tab": 15,
    "q": 16,
    "w": 17,
    "e": 18,
    "r": 19,
    "t": 20,
    "y": 21,
    "u": 22,
    "i": 23,
    "o": 24,
    "p": 25,
    "bracketleft": 26,
    "bracketright": 27,
    "return": 28,
    "control_l": 29,
    "a": 30,
    "s": 31,
    "d": 32,
    "f": 33,
    "g": 34,
    "h": 35,
    "j": 36,
    "k": 37,
    "l": 38,
    "semicolon": 39,
    "apostrophe": 40,
    "grave": 41,
    "shift_l": 42,
    "backslash": 43,
    "z": 44,
    "x": 45,
    "c": 46,
    "v": 47,
    "b": 48,
    "n": 49,
    "m": 50,
    "comma": 51,
    "period": 52,
    "slash": 53,
    "shift_r": 54,
    "kp_multiply": 55,
    "alt_l": 56,
    "space": 57,
    "caps_lock": 58,
    "f1": 59,
    "f2": 60,
    "f3": 61,
    "f4": 62,
    "f5": 63,
    "f6": 64,
    "f7": 65,
    "f8": 66,
    "f9": 67,
    "f10": 68,
    "num_lock": 69,
    "scroll_lock": 70,
    "kp_7": 71,
    "kp_8": 72,
    "kp_9": 73,
    "kp_subtract": 74,
    "kp_4": 75,
    "kp_5": 76,
    "kp_6": 77,
    "kp_add": 78,
    "kp_1": 79,
    "kp_2": 80,
    "kp_3": 81,
    "kp_0": 82,
    "kp_decimal": 83,
    "kp_home": 71,
    "kp_up": 72,
    "kp_prior": 73,
    "kp_left": 75,
    "kp_begin": 76,
    "kp_right": 77,
    "kp_end": 79,
    "kp_down": 80,
    "kp_next": 81,
    "kp_insert": 82,
    "kp_delete": 83,
    "f11": 87,
    "f12": 88,
    "kp_enter": 96,
    "control_r": 97,
    "kp_divide": 98,
    "alt_r": 100,
    "home": 102,
    "up": 103,
    "prior": 104,
    "left": 105,
    "right": 106,
    "end": 107,
    "down": 108,
    "next": 109,
    "insert": 110,
    "delete": 111,
    "super_l": 125,
    "super_r": 126,
}


def keycode_to_name(code):
    try:
        c = int(code)
    except (TypeError, ValueError):
        return "Unknown"
    return KEYCODE_NAMES.get(c, f"Key {c}")


WIN_VK_NUMPAD = {
    96: 82, 97: 79, 98: 80, 99: 81, 100: 75,
    101: 76, 102: 77, 103: 71, 104: 72, 105: 73,
    106: 55, 107: 78, 109: 74, 110: 83, 111: 98,
}

WIN_VK_NUMPAD_OFF = {
    36: 71, 38: 72, 33: 73,
    37: 75, 12: 76, 39: 77,
    35: 79, 40: 80, 34: 81,
    45: 82, 46: 83,
}


def keysym_to_keycode(keysym, event=None):
    if event is not None and sys.platform == "win32":
        vk = getattr(event, "keycode", 0)
        if vk in WIN_VK_NUMPAD:
            return WIN_VK_NUMPAD[vk]
        state = getattr(event, "state", 0)
        if vk in WIN_VK_NUMPAD_OFF and not (state & 0x040000):
            return WIN_VK_NUMPAD_OFF[vk]
    if not keysym:
        return 0
    return KEYSYM_TO_KEYCODE.get(keysym.casefold(), 0)


def send_macro_command(command):
    try:
        with socket.socket(
            socket.AF_UNIX,
            socket.SOCK_STREAM
        ) as sock:
            sock.settimeout(3.0)
            sock.connect(SOCKET_PATH)
            sock.sendall((command + "\n").encode("utf-8"))
            return sock.recv(512).decode("utf-8", errors="replace").strip()
    except OSError as exc:
        return f"ERROR {exc}"


def macro_start_recording():
    return send_macro_command("macro-record-start") == "MACRO_RECORD_START_OK"


def macro_stop_recording():
    return send_macro_command("macro-record-stop") == "MACRO_RECORD_STOP_OK"


def macro_play(name):
    return send_macro_command(f"macro-play {name}") == "MACRO_PLAY_OK"


def macro_stop_playback():
    return send_macro_command("macro-stop") == "MACRO_STOP_OK"


def macro_reload():
    return send_macro_command("macro-reload") == "MACRO_RELOAD_OK"


def read_macro_status():
    """
    Queries helper for `macro-status`.
    Returns tuple: (state, count, name)
      state: 'idle' | 'recording' | 'playing' | 'offline'
      count: int (step count when recording, saved macro count when idle)
      name: str
    """
    reply = send_macro_command("macro-status")
    if not reply.startswith("MACRO_STATUS "):
        return ("offline", 0, "none")

    parts = reply.split(" ", 3)
    if len(parts) < 4:
        return ("offline", 0, "none")

    state = parts[1]
    try:
        count = int(parts[2])
    except ValueError:
        count = 0
    name = parts[3].strip()
    return (state, count, name)


def format_macro_status_label(status_tuple):
    state, count, name = status_tuple
    if state == "recording":
        return f"Recording ({count} steps) — press Fn+F9 or Stop"
    if state == "playing":
        return f"Playing: {name}"
    if state == "idle":
        noun = "macro" if count == 1 else "macros"
        return f"Idle ({count} {noun} saved)"
    return "Unavailable"


MACROS_DISABLED_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/macros_disabled"
)

def load_macros_disabled():
    try:
        with open(MACROS_DISABLED_FILE, "r", encoding="utf-8") as f:
            return f.read().strip() == "1"
    except OSError:
        return False

def set_macros_disabled(disabled):
    disabled = bool(disabled)
    try:
        os.makedirs(os.path.dirname(MACROS_DISABLED_FILE), exist_ok=True)
        with open(MACROS_DISABLED_FILE, "w", encoding="utf-8") as f:
            f.write("1\n" if disabled else "0\n")
    except OSError:
        pass
    ensure_macros_dir()
    for entry in sorted(os.listdir(MACROS_DIR)):
        if not entry.endswith(".json"):
            continue
        full_path = os.path.join(MACROS_DIR, entry)
        if not os.path.isfile(full_path):
            continue
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            changed = False
            if disabled:
                tc = int(data.get("trigger_code", 0))
                if tc != 0:
                    data["saved_trigger_code"] = tc
                    data["trigger_code"] = 0
                    changed = True
            else:
                stc = int(data.get("saved_trigger_code", 0))
                if stc != 0:
                    data["trigger_code"] = stc
                    data.pop("saved_trigger_code", None)
                    changed = True
            if changed:
                with open(full_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
                    f.write("\n")
        except (OSError, ValueError, TypeError):
            continue
    if disabled:
        macro_stop_playback()
    macro_reload()

def ensure_macros_dir():
    os.makedirs(MACROS_DIR, exist_ok=True)


def sanitize_filename(name):
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip()).strip("._")
    if not slug:
        slug = "macro"
    if not slug.endswith(".json"):
        slug += ".json"
    return slug


def list_macros():
    ensure_macros_dir()
    macros = []
    for entry in sorted(os.listdir(MACROS_DIR)):
        if not entry.endswith(".json"):
            continue
        full_path = os.path.join(MACROS_DIR, entry)
        if not os.path.isfile(full_path):
            continue
        try:
            with open(full_path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            macros.append(
                {
                    "filename": entry,
                    "path": full_path,
                    "name": str(data.get("name") or os.path.splitext(entry)[0]),
                    "trigger_code": int(data.get("saved_trigger_code") or data.get("trigger_code", 0)),
                    "repeat": max(1, int(data.get("repeat", 1))),
                    "delay_mode": (
                        "fixed"
                        if data.get("delay_mode") == "fixed"
                        else "recorded"
                    ),
                    "fixed_delay_ms": max(0, int(data.get("fixed_delay_ms", 50))),
                    "start_delay_ms": max(0, int(data.get("start_delay_ms", 25))),

                    "steps": [
                        {
                            "code": int(st.get("code", 0)),
                            "pressed": bool(st.get("pressed", True)),
                            "delay_ms": max(0, int(st.get("delay_ms", 0))),
                        }
                        for st in data.get("steps", [])
                        if isinstance(st, dict)
                    ],
                }
            )
        except (OSError, ValueError, TypeError):
            continue
    return macros


def save_macro(profile):
    ensure_macros_dir()
    filename = profile.get("filename") or sanitize_filename(
        profile.get("name", "macro")
    )
    full_path = os.path.join(MACROS_DIR, filename)
    payload = {
        "name": str(profile.get("name", "Macro")).replace('"', "'"),
        "trigger_code": int(profile.get("trigger_code", 0)),
        "repeat": max(1, int(profile.get("repeat", 1))),
        "delay_mode": (
            "fixed" if profile.get("delay_mode") == "fixed" else "recorded"
        ),
        "fixed_delay_ms": max(0, int(profile.get("fixed_delay_ms", 50))),
        "start_delay_ms": max(0, int(profile.get("start_delay_ms", 25))),

        "steps": [
            {
                "code": int(st["code"]),
                "pressed": bool(st["pressed"]),
                "delay_ms": max(0, int(st["delay_ms"])),
            }
            for st in profile.get("steps", [])
        ],
    }
    with open(full_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")

    profile["filename"] = filename
    profile["path"] = full_path
    if load_macros_disabled():
        set_macros_disabled(True)
    else:
        macro_reload()
    return profile


def delete_macro(profile):
    path = profile.get("path")
    if not path and profile.get("filename"):
        path = os.path.join(MACROS_DIR, profile["filename"])
    if path and os.path.isfile(path):
        os.remove(path)
    macro_reload()
