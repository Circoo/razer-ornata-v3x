#!/usr/bin/env python3

import os
import re
import subprocess
import sys
if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Circoo.RazerOrnataV3X")
    except Exception:
        pass
import time
import tkinter as tk
from tkinter import colorchooser, messagebox, ttk
from ornata_gui_device import (
    run_backend,
    ensure_helper,
    read_brightness,
    read_game_led,
    check_device_connected,
)
from ornata_gui_controls import (
    set_backlight as control_set_backlight,
    set_game_led as control_set_game_led,
    set_brightness as control_set_brightness,
    set_effect as control_set_effect,
)
from ornata_gui_colors import (
    load_colors,
    pivot_rgb,
    rgb_to_lab,
    ciede2000,
    find_closest_color,
)
from ornata_gui_layout import build_gui
from ornata_gui_custom_effects_ui import (
    open_custom_effects,
    refresh_typing_color
)
from ornata_gui_macros import (
    format_macro_status_label,
    read_macro_status,
)
from ornata_gui_macros import load_macros_disabled, set_macros_disabled
from ornata_gui_macros_ui import open_macros_manager

backlight_state = True
game_led_state = False

BASE = "/home/niclas/src/razer-ornata-v3x"
COLOR_DB = os.path.join(BASE, "ornata-colors.tsv")
COLOR_LIST = os.path.join(BASE, "ornata-english-colors.txt")

COLOR_STATE_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/color"
)


def load_saved_color():
    try:
        with open(
            COLOR_STATE_FILE,
            "r",
            encoding="utf-8"
        ) as f:
            color = f.read().strip().lower()

        if (
            len(color) == 7
            and color.startswith("#")
        ):
            int(color[1:], 16)
            return color

    except (OSError, ValueError):
        pass

    return "#ffffff"


def save_color(color):
    try:
        os.makedirs(
            os.path.dirname(COLOR_STATE_FILE),
            exist_ok=True
        )

        with open(
            COLOR_STATE_FILE,
            "w",
            encoding="utf-8"
        ) as f:
            f.write(color + "\n")

    except OSError:
        pass


current_color = load_saved_color()


EFFECT_STATE_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/effect"
)


def load_saved_effect():
    try:
        with open(
            EFFECT_STATE_FILE,
            "r",
            encoding="utf-8"
        ) as f:
            effect = f.read().strip()

        if effect in {
            "Static",
            "None",
            "Spectrum",
            "Breathing",
            "CUSTOM",
        }:
            return effect

    except OSError:
        pass

    return "None"


def save_effect(effect):
    try:
        os.makedirs(
            os.path.dirname(EFFECT_STATE_FILE),
            exist_ok=True
        )

        with open(
            EFFECT_STATE_FILE,
            "w",
            encoding="utf-8"
        ) as f:
            f.write(effect + "\n")

    except OSError:
        pass


saved_effect = load_saved_effect()

FN_HOTKEYS_STATE_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/fn_hotkeys"
)

def load_fn_hotkeys():
    try:
        with open(FN_HOTKEYS_STATE_FILE, "r", encoding="utf-8") as f:
            return f.read().strip() == "1"
    except OSError:
        return False

def save_fn_hotkeys(enabled):
    try:
        os.makedirs(os.path.dirname(FN_HOTKEYS_STATE_FILE), exist_ok=True)
        with open(FN_HOTKEYS_STATE_FILE, "w", encoding="utf-8") as f:
            f.write("1\n" if enabled else "0\n")
    except OSError:
        pass
TRAY_EXIT_STATE_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/minimize_to_tray"
)

def load_minimize_to_tray():
    try:
        with open(TRAY_EXIT_STATE_FILE, "r", encoding="utf-8") as f:
            return f.read().strip() != "0"
    except OSError:
        return True

def save_minimize_to_tray(enabled):
    try:
        os.makedirs(os.path.dirname(TRAY_EXIT_STATE_FILE), exist_ok=True)
        with open(TRAY_EXIT_STATE_FILE, "w", encoding="utf-8") as f:
            f.write("1\n" if enabled else "0\n")
    except OSError:
        pass
updating_controls = False

brightness_after_id = None
theme_running = False
lock_sync_after = 0

def read_lock_states():
    if sys.platform == "win32":
        try:
            import ctypes
            user32 = ctypes.windll.user32
            return {
                "caps": bool(user32.GetKeyState(0x14) & 1),
                "num": bool(user32.GetKeyState(0x90) & 1),
                "scroll": bool(user32.GetKeyState(0x91) & 1),
            }
        except Exception:
            return {
                "caps": False,
                "num": False,
                "scroll": False,
            }

    try:
        output = subprocess.check_output(
            ["xset", "q"],
            text=True
        )

        caps = re.search(
            r"Caps Lock:\s*(on|off)",
            output
        )

        num = re.search(
            r"Num Lock:\s*(on|off)",
            output
        )

        scroll = re.search(
            r"Scroll Lock:\s*(on|off)",
            output
        )

        return {
            "caps": caps is not None and caps.group(1) == "on",
            "num": num is not None and num.group(1) == "on",
            "scroll": scroll is not None and scroll.group(1) == "on",
        }

    except (subprocess.SubprocessError, OSError):
        return {
            "caps": False,
            "num": False,
            "scroll": False,
        }

from ornata_gui_status import register_status_root, set_status

def update_toggle_status(message):
    set_status(message)



def set_lock_state(lock_name, enabled):
    if updating_controls:
        return

    states = read_lock_states()
    current = states[lock_name]

    if current == enabled:
        return

    if sys.platform == "win32":
        try:
            import ctypes
            vk_map = {
                "caps": (0x14, 0x3A),
                "num": (0x90, 0x45),
                "scroll": (0x91, 0x46),
            }
            if lock_name in vk_map:
                vk, scan = vk_map[lock_name]
                user32 = ctypes.windll.user32
                user32.keybd_event(vk, scan, 0x0001, 0)
                user32.keybd_event(vk, scan, 0x0001 | 0x0002, 0)
        except Exception:
            pass
    elif lock_name == "num":
        subprocess.run(
            [os.path.join(BASE, "ornata-lock-toggle"), "num"],
            check=False
        )

    elif lock_name == "caps":
        subprocess.run(
            [os.path.join(BASE, "ornata-lock-toggle"), "caps"],
            check=False
        )

    elif lock_name == "scroll":
        command = "led" if enabled else "-led"

        subprocess.run(
            ["xset", command, "3"],
            check=False
        )

    lock_names = {
        "num": "Num Lock",
        "caps": "Caps Lock",
        "scroll": "Scroll Lock",
    }

    state = "ON" if enabled else "OFF"

    update_toggle_status(
        f"{lock_names[lock_name]}: {state}"
    )


def set_num_lock(value):
    set_lock_state("num", bool(int(float(value))))


def set_caps_lock(value):
    set_lock_state("caps", bool(int(float(value))))


def set_scroll_lock(value):
    set_lock_state("scroll", bool(int(float(value))))

def update_lock_states():
    global updating_controls

    states = read_lock_states()

    updating_controls = True

    num_lock_slider.set(
        1 if states["num"] else 0
    )

    caps_lock_slider.set(
        1 if states["caps"] else 0
    )

    scroll_lock_slider.set(
        1 if states["scroll"] else 0
    )

    updating_controls = False

def set_backlight(enabled):
    global backlight_state

    result = control_set_backlight(
        enabled,
        backlight_slider
    )

    if result is not None:
        backlight_state = result

        state = "ON" if result else "OFF"

        update_toggle_status(
            f"Backlight: {state}"
        )

        if result:
            set_color()

game_led_sync_after = 0

def set_game_led(enabled):
    global game_led_state
    global game_led_sync_after
    game_led_sync_after = time.monotonic() + 1.2

    result = control_set_game_led(
        enabled,
        game_led_slider
    )

    if result is not None:
        game_led_state = result

        state = "ON" if result else "OFF"

        update_toggle_status(
            f"Game LED: {state}"
        )

colors_db, color_names_by_hex = load_colors()

def stop_palette():
    global theme_running

    if not theme_running:
        return

    if run_backend("ornata-stop"):
        theme_running = False

def set_color():
    global current_color

    color_name = color_entry.get().strip()

    if not color_name:
        messagebox.showerror(
            "Razer Ornata V3 X",
            "Enter a color name or hex color."
        )
        return

    hex_color = colors_db.get(
        color_name.casefold()
    )

    if hex_color is None:
        if color_name.startswith("#") and len(color_name) == 7:
            try:
                int(color_name[1:], 16)
                hex_color = color_name.lower()
            except ValueError:
                hex_color = None

    if hex_color is None:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Unknown color: {color_name}"
        )
        return

    r = hex_color[1:3]
    g = hex_color[3:5]
    b = hex_color[5:7]

    if effect_var.get() == "Static":
        status_var.set(
            f"Setting color to {hex_color}..."
        )
        stop_palette()
        root.update_idletasks()

        if not run_backend("ornata-custom-mode"):
            return

        if not run_backend(
            "ornata-custom-frame",
            r,
            g,
            b
        ):
            return

        if not run_backend("ornata-set-custom"):
            return

    current_color = hex_color
    save_color(current_color)

    color_entry.delete(0, tk.END)

    if color_name.casefold() in colors_db:
        color_entry.insert(0, color_name)

    status_var.set(
        f"Color set to {hex_color}"
    )

    update_status_color(
        int(r, 16),
        int(g, 16),
        int(b, 16)
    )

    root.focus_set()

    refresh_typing_color()

def set_brightness(value):
    global brightness_after_id

    percent = int(float(value))

    brightness_var.set(percent)

    if updating_controls:
        return

    if brightness_after_id is not None:
        root.after_cancel(brightness_after_id)

    brightness_after_id = root.after(
        100,
        lambda: control_set_brightness(
            percent,
            brightness_var,
            brightness_value_var,
            status_var,
            updating_controls
        )
)

def set_effect(event=None):
    effect = effect_var.get()

    result = control_set_effect(
        effect,
        current_color,
        effect_value_var,
        status_var,
        stop_palette
    )

    if result:
        save_effect(effect)

def update_status_color(r, g, b):
    global current_color

    color_name, color_hex, color_distance = (
        find_closest_color(r, g, b, colors_db)
    )


    color_entry.delete(0, tk.END)
    color_entry.insert(0, color_name)

    rgb_value_var.set(
        f"{r} {g} {b}"
    )

    color_value_var.set(
        color_name
    )

    distance_value_var.set(
        f"{color_distance:.2f}"
    )

    try:
        import ornata_gui_custom_effects_ui as _ce_ui
        if callable(getattr(_ce_ui, "typing_color_refresh", None)):
            _ce_ui.typing_color_refresh()
    except Exception:
        pass


def choose_color():
    global current_color

    color = colorchooser.askcolor(
        title="Choose Ornata V3 X color",
        initialcolor=current_color
    )

    if not color[1]:
        return

    hex_color = color[1].lower()

    color_name = color_names_by_hex.get(
        hex_color,
        ""
    )

    color_entry.delete(0, tk.END)

    if color_name:
        color_entry.insert(0, color_name)
    else:
        color_entry.insert(0, hex_color)

    current_color = hex_color

    set_color()


def filter_colors(event=None):
    typed = (
        color_entry.get()
        .strip()
        .casefold()
    )

    color_names = sorted(
    {
        name.casefold(): name
        for name in color_names_by_hex.values()
        }.values(),
        key=str.casefold
    )

    if not typed:
        matches = color_names
    else:
        matches = [
            name
            for name in color_names
            if name.casefold().startswith(typed)
        ]

    color_entry["values"] = matches
    if not typed:
        matches = color_names
    else:
        matches = [
            name
            for name in color_names
            if name.casefold().startswith(typed)
        ]

    color_entry["values"] = matches

def open_macros():
    open_macros_manager(root, sync_macro_status)

    if (
        macros_window is not None
        and macros_window.winfo_exists()
    ):
        macros_window.lift()
        macros_window.focus_force()
        return

    window = tk.Toplevel(root)
    macros_window = window
    window.title(
        "Razer Ornata V3 X - Macros"
    )

    window.resizable(
        False,
        False
    )

    macros_frame = tk.Frame(
        window,
        padx=25,
        pady=20
    )

    macros_frame.pack(
        fill="both",
        expand=True
    )

    tk.Label(
        macros_frame,
        text="Macros",
        font=("TkDefaultFont", 12, "bold")
    ).pack()

    tk.Label(
        macros_frame,
        text="Macro support is under investigation.",
        justify="center"
    ).pack(
        pady=(15, 5)
    )

    tk.Label(
        macros_frame,
        text="The macro controls will be added here\n"
             "once the native USB protocol is understood.",
        justify="center"
    ).pack(
        pady=(0, 15)
    )

def close_macros():
    global macros_window

    macros_window = None
    window.destroy()

    tk.Button(
        macros_frame,
        text="Close",
        command=close_macros
    ).pack()

def open_macros():
    open_macros_manager(root, refresh_macro_status)

if not ensure_helper():
    raise SystemExit(1)

def set_builtin_effect(_val=None):
    try:
        from ornata_gui_custom_effects import stop_effect
        stop_effect()
    except Exception:
        pass
    message_value_var.set("")
    set_effect()
    update_toggle_status(f"Built-in: {effect_var.get()}")
if load_macros_disabled():
    set_macros_disabled(True)

def _hide_window_to_tray():
    for child in list(root.winfo_children()):
        if isinstance(child, tk.Toplevel) and child.winfo_exists():
            try:
                handler = child.protocol("WM_DELETE_WINDOW")
                if callable(handler):
                    handler()
                else:
                    child.destroy()
            except Exception:
                try:
                    child.destroy()
                except Exception:
                    pass
    try:
        import socket
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            s.connect("/tmp/razer-ornata.sock")
            s.sendall(b"win32-tray 1\n")
            s.recv(32)
    except Exception:
        pass
    root.withdraw()

def _save_all_settings_on_exit():
    try:
        os.makedirs(os.path.dirname(EFFECT_STATE_FILE), exist_ok=True)
        with open(EFFECT_STATE_FILE, "w", encoding="utf-8") as f:
            f.write((effect_var.get() or "CUSTOM") + "\n")
    except Exception:
        pass
    try:
        save_minimize_to_tray(bool(minimize_to_tray_var.get()))
    except Exception:
        pass
    try:
        save_fn_hotkeys(bool(fn_hotkeys_var.get()))
    except Exception:
        pass
    try:
        from ornata_gui_window_manager import save_gui_window_state
        save_gui_window_state(
            mult=getattr(root, "_normal_scale_mult", 1.0),
            locked=bool(getattr(root, "_gui_locked", False)),
        )
    except Exception:
        pass
    try:
        if callable(getattr(root, "_flush_custom_effects_state", None)):
            root._flush_custom_effects_state()
    except Exception:
        pass

def exit_gui():
    _save_all_settings_on_exit()
    if sys.platform == "win32" and minimize_to_tray_var.get():
        _hide_window_to_tray()
        return

    run_backend("ornata-shutdown")
    root.destroy()

def on_custom_effect_applied(label):
    if label:
        effect_var.set("")
        try:
            os.makedirs(os.path.dirname(EFFECT_STATE_FILE), exist_ok=True)
            with open(EFFECT_STATE_FILE, "w", encoding="utf-8") as f:
                f.write("CUSTOM\n")
        except Exception:
            pass
        effect_value_var.set(f"Custom: {label.split('|', 1)[0]}")
        message_value_var.set(label.split('|', 1)[1] if '|' in label else "")
    else:
        effect_value_var.set("None")
        message_value_var.set("")

root = tk.Tk()
root.withdraw()
root.protocol("WM_DELETE_WINDOW", exit_gui)
import atexit
atexit.register(_save_all_settings_on_exit)

lock_states = read_lock_states()

(
    color_entry,
    brightness_var,
    effect_var,
    status_var,
    color_value_var,
    rgb_value_var,
    distance_value_var,
    brightness_value_var,
    effect_value_var,
    device_value_var,
    message_value_var,
    macro_value_var,
    backlight_slider,
    game_led_slider,
    num_lock_slider,
    caps_lock_slider,
    scroll_lock_slider,
    minimize_to_tray_var,
    fn_hotkeys_var,
) = build_gui(
    root,
    current_color,
    update_status_color,
    set_color,
    choose_color,
    filter_colors,
    set_brightness,
    set_effect,
    set_builtin_effect,
    lambda: open_custom_effects(
        root,
        lambda: current_color,
        lambda: bool(backlight_slider.get()),
        lambda: int(brightness_var.get()),
        on_custom_effect_applied,
    ),
    open_macros,
    set_backlight,
    set_game_led,
    set_num_lock,
    set_caps_lock,
    set_scroll_lock,
    lock_states,
    exit_gui,
)

def _apply_fn_hotkeys_setting(enabled, persist=True):
    if persist:
        save_fn_hotkeys(enabled)
    run_backend("ornata-fn-hotkeys-on" if enabled else "ornata-fn-hotkeys-off")

fn_hotkeys_var.set(load_fn_hotkeys())
_apply_fn_hotkeys_setting(bool(fn_hotkeys_var.get()), persist=False)
fn_hotkeys_var.trace_add(
    "write",
    lambda *_: _apply_fn_hotkeys_setting(bool(fn_hotkeys_var.get()), persist=True),
)
minimize_to_tray_var.set(load_minimize_to_tray())
minimize_to_tray_var.trace_add(
    "write",
    lambda *_: save_minimize_to_tray(bool(minimize_to_tray_var.get())),
)

if saved_effect and saved_effect != "CUSTOM":
    effect_var.set(saved_effect)
    set_effect()
else:
    effect_var.set("")
    def _resume_custom_on_boot():
        try:
            from ornata_gui_custom_effects_ui import restore_last_custom_effect_on_startup
            if not restore_last_custom_effect_on_startup(
                on_custom_effect_applied,
                lambda: current_color,
                lambda: bool(backlight_slider.get()),
            ):
                set_effect()
        except Exception:
            set_effect()
    root._resume_custom_fn = _resume_custom_on_boot
    root.after(150, _resume_custom_on_boot)
brightness = read_brightness()

if brightness is not None:
    brightness_percent = round(
        brightness * 100 / 255
    )
    brightness_var.set(brightness_percent)
    brightness_value_var.set(
        f"{brightness_percent}%"
    )
update_status_color(
    int(current_color[1:3], 16),
    int(current_color[3:5], 16),
    int(current_color[5:7], 16)
)

game_led = read_game_led()

if game_led is not None:
    game_led_slider.set(
        1 if game_led else 0
    )
    game_led_state = game_led

def sync_game_led():
    global game_led_state
    global updating_controls
    if time.monotonic() < game_led_sync_after:
        root.after(1500, sync_game_led)
        return
    try:
        led = read_game_led(silent=True)
        if led is not None and led != game_led_state:
            game_led_state = led
            updating_controls = True
            game_led_slider.set(1 if led else 0)
            updating_controls = False
            update_toggle_status(
                f"Game LED: {'ON' if led else 'OFF'}"
            )
    except Exception:
        pass
    root.after(1500, sync_game_led)

device_fail_count = 0

def sync_device_status():
    global device_fail_count
    if check_device_connected():
        device_fail_count = 0
        device_value_var.set("Connected (Razer Ornata V3 X)")
    else:
        device_fail_count += 1
        if device_fail_count >= 2:
            device_value_var.set("Disconnected")
    root.after(2000, sync_device_status)

update_lock_states()
sync_device_status()
register_status_root(root, status_var)
update_toggle_status("Ready")
root.after(400, sync_game_led)

if sys.platform == "win32":
    try:
        from win32.win32_tray import WindowsTrayIcon

        def _restore_from_tray():
            if callable(getattr(root, "_sync_size_bar_lock", None)):
                root._sync_size_bar_lock(bool(getattr(root, "_gui_locked", False)))
            root.deiconify()
            root.lift()
            root.focus_force()

        def _hide_to_tray():
            for child in list(root.winfo_children()):
                if isinstance(child, tk.Toplevel) and child.winfo_exists():
                    try:
                        handler = child.protocol("WM_DELETE_WINDOW")
                        if callable(handler):
                            handler()
                        else:
                            child.destroy()
                    except Exception:
                        try:
                            child.destroy()
                        except Exception:
                            pass
            root.withdraw()

        def _exit_from_tray():
            try:
                _tray_icon.stop()
            except Exception:
                pass
            exit_gui()

        _ico_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ornata.ico")
        _tray_icon = WindowsTrayIcon(root, _ico_path, _restore_from_tray, _hide_to_tray, _exit_from_tray, lambda: bool(root.winfo_viewable()))
        _tray_icon.start()
        if "--minimized" in sys.argv:
            root.withdraw()
            root.after(50, _hide_to_tray)

        def _apply_win32_taskbar_icon():
            try:
                import ctypes
                user32 = ctypes.windll.user32
                root.update_idletasks()
                hwnd = user32.GetParent(root.winfo_id()) or root.winfo_id()
                hicon_big = user32.LoadImageW(None, _ico_path, 1, 32, 32, 0x0010)
                hicon_small = user32.LoadImageW(None, _ico_path, 1, 16, 16, 0x0010)
                if hicon_big:
                    user32.SendMessageW(hwnd, 0x0080, 1, hicon_big)
                if hicon_small:
                    user32.SendMessageW(hwnd, 0x0080, 0, hicon_small)
            except Exception:
                pass

        root.after(100, _apply_win32_taskbar_icon)

        def _sync_tray_tooltip(*_args):
            if not device_value_var.get().strip().startswith("Connected"):
                _tray_icon.update_status("Status: Disconnected")
                return
            eff = effect_value_var.get().strip()
            if "Audio Reactive" in eff and "(" in eff and ")" in eff:
                inner = eff.split("(", 1)[1].rsplit(")", 1)[0]
                parts = [x.strip() for x in inner.split(",")]
                mode_or_theme = parts[-1] if parts else ""
                if mode_or_theme == "Effect Pulse":
                    try:
                        from ornata_gui_audio import get_last_target_effect
                        _, mode_or_theme = get_last_target_effect()
                    except Exception:
                        pass
                eff = f"Custom: Audio Reactive ({mode_or_theme})" if mode_or_theme else "Custom: Audio Reactive"
            else:
                for sp_tag in ("Very Slow", "Slow", "Normal", "Fast", "Very Fast"):
                    eff = eff.replace(f" ({sp_tag})", "").replace(f"({sp_tag}, ", "(").replace(f", {sp_tag})", ")").replace(f"({sp_tag})", "")
                eff = eff.strip()
            _tray_icon.update_status(eff)

        def _sync_tray_device(*_args):
            dev_txt = device_value_var.get().strip()
            is_conn = dev_txt.startswith("Connected")
            _sync_tray_tooltip()
            if is_conn and getattr(root, "_was_disconnected", False):
                root._was_disconnected = False
                if effect_var.get():
                    root.after(200, set_effect)
                elif callable(getattr(root, "_resume_custom_fn", None)):
                    root.after(200, root._resume_custom_fn)
            elif not is_conn:
                root._was_disconnected = True
        device_value_var.trace_add("write", _sync_tray_device)
        root.after(200, _sync_tray_device)
        effect_value_var.trace_add("write", _sync_tray_tooltip)
        root.after(200, _sync_tray_tooltip)

        root.protocol("WM_DELETE_WINDOW", _hide_to_tray)

        def _on_unmap(event):
            if event.widget is root and root.state() == "iconic":
                root.after(10, _hide_to_tray)

        root.bind("<Unmap>", _on_unmap)
    except Exception:
        pass

def refresh_macro_status():
    try:
        st = read_macro_status()
        macro_value_var.set(format_macro_status_label(st))
        return st
    except Exception:
        return None

def sync_macro_status():
    st = refresh_macro_status()
    active = isinstance(st, dict) and (st.get("recording") or st.get("playing"))
    root.after(300 if active else 2000, sync_macro_status)

sync_macro_status()

if "--minimized" not in sys.argv:
    root.update_idletasks()
    _rw = root.winfo_reqwidth()
    _rh = root.winfo_reqheight()
    _sx = max(0, (root.winfo_screenwidth() - _rw) // 2)
    _sy = max(0, (root.winfo_screenheight() - _rh) // 2)
    root.geometry(f"+{_sx}+{_sy}")
    root.deiconify()
    root.update_idletasks()

root.mainloop()
