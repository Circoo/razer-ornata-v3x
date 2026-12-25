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
    upsert_color_entry,
    remove_color_entry,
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

BASE = os.path.dirname(os.path.abspath(__file__))
COLOR_DB = os.path.join(BASE, "ornata-colors.tsv")

COLOR_STATE_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/color"
)
ONLY_CUSTOM_COLORS_STATE_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/only_custom_colors"
)


def load_only_custom_colors():
    try:
        with open(ONLY_CUSTOM_COLORS_STATE_FILE, "r", encoding="utf-8") as f:
            return f.read().strip().lower() in ("1", "true", "yes", "on")
    except OSError:
        return False


def save_only_custom_colors(enabled):
    try:
        os.makedirs(os.path.dirname(ONLY_CUSTOM_COLORS_STATE_FILE), exist_ok=True)
        with open(ONLY_CUSTOM_COLORS_STATE_FILE, "w", encoding="utf-8") as f:
            f.write("1\n" if enabled else "0\n")
    except OSError:
        pass
ONLY_CUSTOM_COLORS_STATE_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/only_custom_colors"
)


def load_only_custom_colors():
    try:
        with open(ONLY_CUSTOM_COLORS_STATE_FILE, "r", encoding="utf-8") as f:
            return f.read().strip().lower() in ("1", "true", "yes", "on")
    except OSError:
        return False


def save_only_custom_colors(enabled):
    try:
        os.makedirs(os.path.dirname(ONLY_CUSTOM_COLORS_STATE_FILE), exist_ok=True)
        with open(ONLY_CUSTOM_COLORS_STATE_FILE, "w", encoding="utf-8") as f:
            f.write("1\n" if enabled else "0\n")
    except OSError:
        pass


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

BRIGHTNESS_STATE_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/brightness"
)

def load_saved_brightness():
    try:
        with open(BRIGHTNESS_STATE_FILE, "r", encoding="utf-8") as f:
            val = int(f.read().strip())
            if 0 <= val <= 100:
                return val
    except (OSError, ValueError):
        pass
    return None

def save_brightness(percent):
    try:
        os.makedirs(os.path.dirname(BRIGHTNESS_STATE_FILE), exist_ok=True)
        with open(BRIGHTNESS_STATE_FILE, "w", encoding="utf-8") as f:
            f.write(f"{int(percent)}\n")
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

_last_lock_states = {"num": None, "caps": None, "scroll": None}

def update_lock_states():
    global updating_controls

    states = read_lock_states()

    if states != _last_lock_states:
        updating_controls = True
        if states["num"] != _last_lock_states["num"]:
            num_lock_slider.set(1 if states["num"] else 0)
        if states["caps"] != _last_lock_states["caps"]:
            caps_lock_slider.set(1 if states["caps"] else 0)
        if states["scroll"] != _last_lock_states["scroll"]:
            scroll_lock_slider.set(1 if states["scroll"] else 0)
        _last_lock_states.update(states)
        updating_controls = False

    root.after(250, update_lock_states)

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
        status_var.set("Enter a color name or hex color")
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
        status_var.set(f"Unknown color: {color_name}"); root._status_lock_until = time.monotonic() + 1.5
        return

    r = hex_color[1:3]
    g = hex_color[3:5]
    b = hex_color[5:7]

    from ornata_gui_controls import apply_static_color
    root.update_idletasks()
    if not apply_static_color(hex_color, stop_palette, backlight_slider, status_var):
        return

    current_color = hex_color
    save_color(current_color)

    effect_var.set("Static")
    save_effect("Static")
    effect_value_var.set("Built-in: Static")

    color_entry.delete(0, tk.END)

    if color_name.casefold() in colors_db:
        color_entry.insert(0, color_name)

    update_status_color(
        int(r, 16),
        int(g, 16),
        int(b, 16)
    )

    _resolved_name = (color_value_var.get() or color_name or hex_color).strip()
    status_var.set(
        f"Color set to {_resolved_name}"
    )

    root.focus_set()

def set_brightness(value):
    global brightness_after_id

    percent = int(float(value))

    brightness_var.set(percent)

    if updating_controls:
        return

    if brightness_after_id is not None:
        root.after_cancel(brightness_after_id)

    def _apply_and_save_br():
        save_brightness(percent)
        control_set_brightness(
            percent,
            brightness_var,
            brightness_value_var,
            status_var,
            updating_controls
        )

    brightness_after_id = root.after(100, _apply_and_save_br)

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
    global current_color, colors_db, color_names_by_hex

    from ornata_gui_theme import _style_and_scale_popup_editor, create_section_frame, style_push_button

    from ornata_gui_inline import mount_inline_section
    from ornata_gui_theme import get_uniform_layout
    _anchor = getattr(root, "_main_inline_anchor", None)
    _mid = [
        w for w in root.winfo_children()
        if w.winfo_manager() == "pack"
        and str(w.pack_info().get("side", "top")) == "top"
        and w is not _anchor
        and getattr(w, "_is_main_title", False) is False
        and str(w) != str(root.winfo_children()[0])
    ]
    # Keep title at top, replace middle sections above Last Action (status_row)
    _keep_names = {str(root.winfo_children()[0]), str(_anchor)}
    for _ch in root.winfo_children():
        if _ch.winfo_manager() == "pack" and str(_ch.pack_info().get("side", "top")) == "bottom":
            _keep_names.add(str(_ch))
    _mid = [w for w in root.winfo_children() if w.winfo_manager() == "pack" and str(w) not in _keep_names and str(w) != str(root.winfo_children()[-1])]
    dlg = mount_inline_section(root, _mid, before_widget=_anchor, parent_window=root, title="Razer Ornata V3 X - Choose & Manage Colors", pady=(0, 4))
    _ulay = get_uniform_layout()
    outer = tk.Frame(dlg, padx=_ulay["outer_padx"], pady=0)
    outer.pack(fill="both", expand=True)

    sec = create_section_frame(outer, "Color Presets & Custom")
    from ornata_gui_ui import attach_section_guide
    attach_section_guide(sec, dlg, "Color Presets & Custom", "Choose & Manage Colors", [
        ("Search, Filter & Preset List", "- Search filters over 1,150 named colors (built-in presets appear in muted grey and cannot be removed; user-added colors appear in black).\n- Check Show only added colors to list only custom colors you added."),
        ("Custom Hex, Palette & Buttons", "- Type any #RRGGBB hex code or click Palette... to pick a color visually.\n- Enter a new Name and click Add to save it, Remove to delete a selected custom color, Set Color to apply, or Cancel to close."),
    ])
    sec.pack(fill="both", expand=True, pady=(0, 8))

    search_row = tk.Frame(sec)
    search_row.pack(fill="x", pady=(2, 4))
    tk.Label(search_row, text="Search:", width=7, anchor="w").pack(side="left")
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_row, textvariable=search_var)
    search_entry.pack(side="left", fill="x", expand=True)

    only_custom_var = tk.BooleanVar(value=load_only_custom_colors())
    def _on_only_custom_change():
        val = bool(only_custom_var.get())
        save_only_custom_colors(val)
        status_var.set("Filter: Added colors only" if val else "Filter: All colors")
        _reload_list()

    from ornata_gui_theme import create_right_checkbox
    only_custom_row = tk.Frame(sec)
    only_custom_row.pack(fill="x", pady=(0, 4))
    only_custom_chk, _, _ = create_right_checkbox(
        only_custom_row,
        "Show only added colors",
        variable=only_custom_var,
        command=_on_only_custom_change,
    )
    only_custom_chk.pack(side="right", anchor="e")

    list_frame = tk.Frame(sec)
    list_frame.pack(fill="both", expand=True, pady=(0, 6))
    scrollbar = tk.Scrollbar(list_frame, orient="vertical")
    listbox = tk.Listbox(list_frame, height=8, exportselection=False, yscrollcommand=scrollbar.set)
    scrollbar.config(command=listbox.yview)
    listbox.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    name_row = tk.Frame(sec)
    name_row.pack(fill="x", pady=(2, 4))
    tk.Label(name_row, text="Name:", width=7, anchor="w").pack(side="left")
    name_var = tk.StringVar()
    name_entry = tk.Entry(name_row, textvariable=name_var)
    name_entry.pack(side="left", fill="x", expand=True)

    hex_row = tk.Frame(sec)
    hex_row.pack(fill="x", pady=(2, 4))
    tk.Label(hex_row, text="Hex:", width=7, anchor="w").pack(side="left")
    hex_var = tk.StringVar(value=current_color.lower())
    hex_entry = tk.Entry(hex_row, textvariable=hex_var, width=10)
    hex_entry.pack(side="left")

    swatch = tk.Button(hex_row, text="", width=4, relief="sunken", bd=1)
    swatch.pack(side="left", padx=(6, 4))

    def _sync_swatch(*_args):
        val = hex_var.get().strip()
        if not val.startswith("#"):
            val = "#" + val
        if len(val) == 7:
            try:
                int(val[1:], 16)
                hx_low = val.lower()
                swatch.configure(bg=hx_low, activebackground=hx_low)
                matched = color_names_by_hex.get(hx_low, "")
                if matched and "selected_original_name" in locals():
                    selected_original_name[0] = matched
                    if name_var.get().strip().casefold() != matched.casefold():
                        name_var.set(matched)
            except ValueError:
                pass

    def _pick_wheel():
        cur = hex_var.get().strip()
        if not cur.startswith("#"):
            cur = "#" + cur
        if len(cur) != 7:
            cur = current_color
        try:
            init_r = int(cur[1:3], 16)
            init_g = int(cur[3:5], 16)
            init_b = int(cur[5:7], 16)
        except ValueError:
            init_r, init_g, init_b = 255, 255, 255

        picker = tk.Toplevel(dlg)
        picker.withdraw()
        picker.title("Pick Custom Color")
        picker.transient(dlg)
        picker.grab_set()

        p_outer = tk.Frame(picker, padx=14, pady=12)
        p_outer.pack(fill="both", expand=True)

        p_sec = create_section_frame(p_outer, "RGB Color")
        p_sec.pack(fill="x", pady=(0, 8))

        r_var = tk.IntVar(value=init_r)
        g_var = tk.IntVar(value=init_g)
        b_var = tk.IntVar(value=init_b)
        p_hex_var = tk.StringVar(value=f"#{init_r:02x}{init_g:02x}{init_b:02x}")
        _syncing = [False]

        def _draw_grad(cv, ch_idx):
            cv.delete("all")
            w = max(1, cv.winfo_width())
            h = max(1, cv.winfo_height())
            rv, gv, bv = r_var.get(), g_var.get(), b_var.get()
            steps = min(w, 64)
            seg = w / steps
            for i in range(steps):
                val = int(round(255 * i / max(1, steps - 1)))
                if ch_idx == 0:
                    c = f"#{val:02x}{gv:02x}{bv:02x}"
                elif ch_idx == 1:
                    c = f"#{rv:02x}{val:02x}{bv:02x}"
                else:
                    c = f"#{rv:02x}{gv:02x}{val:02x}"
                cv.create_rectangle(int(i * seg), 0, int((i + 1) * seg) + 1, h, outline="", fill=c)

        grad_canvases = []
        for ch_idx, (lbl_txt, c_var) in enumerate((("Red:", r_var), ("Green:", g_var), ("Blue:", b_var))):
            row = tk.Frame(p_sec)
            row.pack(fill="x", pady=(2, 2))
            tk.Label(row, text=lbl_txt, width=6, anchor="w").pack(side="left")

            txt_var = tk.StringVar(value=str(c_var.get()))
            val_entry = tk.Entry(row, textvariable=txt_var, width=4, justify="right")
            val_entry.pack(side="right")

            def _sync_entry_from_var(*_a, cv=c_var, tv=txt_var):
                s = str(cv.get())
                if tv.get() != s:
                    tv.set(s)

            def _apply_typed_val(_e=None, cv=c_var, tv=txt_var):
                try:
                    v = max(0, min(255, int(tv.get().strip())))
                    cv.set(v)
                    tv.set(str(v))
                except ValueError:
                    tv.set(str(cv.get()))

            c_var.trace_add("write", _sync_entry_from_var)
            val_entry.bind("<FocusOut>", _apply_typed_val)
            val_entry.bind("<Return>", lambda e, fn=_apply_typed_val: (fn(e), "break")[1])

            grad = tk.Canvas(p_sec, height=10, highlightthickness=1, highlightbackground="#999999", bd=0)
            grad.pack(fill="x", pady=(0, 1))
            grad.bind("<Configure>", lambda _e, cv=grad, idx=ch_idx: _draw_grad(cv, idx))
            grad_canvases.append((grad, ch_idx))

            sc = tk.Scale(
                p_sec,
                from_=0,
                to=255,
                orient="horizontal",
                variable=c_var,
                showvalue=False,
                bd=1,
                sliderlength=16,
                takefocus=True,
            )
            sc.bind("<Left>", lambda _e, cv=c_var: cv.set(max(0, cv.get() - 1)))
            sc.bind("<Right>", lambda _e, cv=c_var: cv.set(min(255, cv.get() + 1)))
            sc.pack(fill="x", pady=(0, 4))

        prev_row = tk.Frame(p_sec)
        prev_row.pack(fill="x", pady=(2, 2))
        tk.Label(prev_row, text="Hex:", width=6, anchor="w").pack(side="left")
        p_hex_entry = tk.Entry(prev_row, textvariable=p_hex_var, width=10)
        p_hex_entry.pack(side="left")
        p_swatch = tk.Label(prev_row, text="", relief="sunken", bd=1, bg=p_hex_var.get())
        p_swatch.pack(side="left", fill="both", expand=True, padx=(8, 0))

        def _on_rgb_change(*_args):
            if _syncing[0]:
                return
            _syncing[0] = True
            hx = f"#{r_var.get():02x}{g_var.get():02x}{b_var.get():02x}"
            p_hex_var.set(hx)
            p_swatch.configure(bg=hx)
            for cv, idx in grad_canvases:
                _draw_grad(cv, idx)
            _syncing[0] = False

        def _on_hex_change(*_args):
            if _syncing[0]:
                return
            raw = p_hex_var.get().strip()
            if not raw.startswith("#"):
                raw = "#" + raw
            if len(raw) == 7:
                try:
                    rv = int(raw[1:3], 16)
                    gv = int(raw[3:5], 16)
                    bv = int(raw[5:7], 16)
                    _syncing[0] = True
                    r_var.set(rv)
                    g_var.set(gv)
                    b_var.set(bv)
                    p_swatch.configure(bg=raw.lower())
                    for cv, idx in grad_canvases:
                        _draw_grad(cv, idx)
                    _syncing[0] = False
                except ValueError:
                    pass

        r_var.trace_add("write", _on_rgb_change)
        g_var.trace_add("write", _on_rgb_change)
        b_var.trace_add("write", _on_rgb_change)
        p_hex_var.trace_add("write", _on_hex_change)

        p_btns = tk.Frame(p_outer)
        p_btns.pack(fill="x", pady=(4, 0))
        p_btns.columnconfigure(0, weight=1)
        p_btns.columnconfigure(1, weight=1)

        def _confirm_pick():
            hx = f"#{r_var.get():02x}{g_var.get():02x}{b_var.get():02x}"
            hex_var.set(hx)
            selected_original_name[0] = ""
            listbox.selection_clear(0, tk.END)
            matched = color_names_by_hex.get(hx, "")
            name_var.set(matched if matched else "")
            picker.destroy()
            name_entry.focus_set()

        ok_btn = tk.Button(p_btns, text="OK", command=_confirm_pick)
        style_push_button(ok_btn)
        ok_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        cancel_btn = tk.Button(p_btns, text="Cancel", command=picker.destroy)
        style_push_button(cancel_btn)
        cancel_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        picker.bind("<Return>", lambda _e: _confirm_pick())
        picker.bind("<Escape>", lambda _e: picker.destroy())
        _style_and_scale_popup_editor(picker)
        picker.after(10, lambda: [_draw_grad(cv, idx) for cv, idx in grad_canvases])

    swatch.configure(command=_pick_wheel)
    pick_btn = tk.Button(hex_row, text="Palette...", command=_pick_wheel)
    style_push_button(pick_btn)
    pick_btn.pack(side="left")

    hex_var.trace_add("write", _sync_swatch)
    _sync_swatch()


    mgr_row = tk.Frame(sec)
    mgr_row.pack(fill="x", pady=(2, 2))
    for _c in (0, 1):
        mgr_row.columnconfigure(_c, weight=1, uniform="dlg_mgr")

    selected_original_name = [""]

    def _reload_list(select_target=None):
        q = search_var.get().strip().casefold()
        dd_names = list(getattr(load_colors, "dropdown_names", []))
        all_display = getattr(load_colors, "display_names", {})
        if q:
            pool = [n for n in dd_names if q in n.casefold()]
            seen_k = {n.casefold() for n in pool}
            for k, disp in all_display.items():
                if q in k and k not in seen_k:
                    pool.append(disp)
        else:
            pool = dd_names

        custom_set = getattr(load_colors, "custom_keys", set())
        if only_custom_var.get():
            pool = [n for n in pool if n.casefold() in custom_set]

        listbox.delete(0, tk.END)
        for idx, item in enumerate(pool):
            listbox.insert(tk.END, item)
            if item.casefold() not in custom_set:
                listbox.itemconfig(idx, fg="#666666")

        target_key = (select_target or "").strip().casefold()
        if target_key:
            for idx, item in enumerate(pool):
                if item.casefold() == target_key:
                    listbox.selection_clear(0, tk.END)
                    listbox.selection_set(idx)
                    listbox.see(idx)
                    _on_select_list()
                    break

    def _on_select_list(_event=None):
        sel = listbox.curselection()
        if not sel:
            return
        chosen_name = listbox.get(sel[0])
        key = chosen_name.casefold()
        hx = colors_db.get(key)
        if hx:
            selected_original_name[0] = chosen_name
            name_var.set(chosen_name)
            hex_var.set(hx)

    listbox.bind("<<ListboxSelect>>", _on_select_list)
    search_var.trace_add("write", lambda *_: _reload_list())

    def _do_add():
        global colors_db, color_names_by_hex
        new_name = name_var.get().strip()
        raw_hex = hex_var.get().strip()
        if not raw_hex.startswith("#"):
            raw_hex = "#" + raw_hex
        if not new_name:
            status_var.set("Enter a color name before clicking Add")
            return
        if new_name.casefold() in colors_db:
            status_var.set(f"'{new_name}' already exists")
            return
        try:
            colors_db, color_names_by_hex = upsert_color_entry(
                old_name=None,
                new_name=new_name,
                new_hex=raw_hex,
                in_dropdown=True,
            )
        except (ValueError, OSError) as err:
            status_var.set(str(err))
            return
        selected_original_name[0] = new_name
        _refresh_color_dropdown(select_name=new_name)
        _reload_list(select_target=new_name)
        status_var.set(f"Added color: {new_name} ({raw_hex.lower()})")

    def _do_remove():
        global colors_db, color_names_by_hex
        target = selected_original_name[0] or name_var.get().strip()
        if not target or target.casefold() not in colors_db:
            status_var.set("Select an existing color to remove")
            return
        if not messagebox.askyesno("Razer Ornata V3 X", f"Remove '{target}' from ornata-colors.tsv?", parent=dlg):
            return
        try:
            (colors_db, color_names_by_hex), removed = remove_color_entry(target)
        except (ValueError, OSError) as err:
            status_var.set(str(err))
            return
        if removed:
            selected_original_name[0] = ""
            name_var.set("")
            next_names = list(getattr(load_colors, "dropdown_names", []))
            _refresh_color_dropdown(select_name=(next_names[0] if next_names else ""))
            _reload_list()
            status_var.set(f"Removed color: {target}")

    add_btn = tk.Button(mgr_row, text="Add", command=_do_add)
    style_push_button(add_btn)
    add_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

    rem_btn = tk.Button(mgr_row, text="Remove", command=_do_remove)
    style_push_button(rem_btn)
    rem_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))

    def _sync_rem_state(*_a):
        k = (selected_original_name[0] or name_var.get().strip()).casefold()
        rem_btn.configure(state=("normal" if k and k in getattr(load_colors, "custom_keys", set()) else "disabled"))

    name_var.trace_add("write", _sync_rem_state)
    _sync_rem_state()

    action_row = tk.Frame(sec)
    action_row.pack(fill="x", pady=(2, 2))
    for _c in (0, 1):
        action_row.columnconfigure(_c, weight=1, uniform="dlg_mgr")

    def _apply_selected(close_after=False):
        chosen_name = name_var.get().strip()
        raw_hex = hex_var.get().strip()
        if not raw_hex.startswith("#"):
            raw_hex = "#" + raw_hex
        color_entry.delete(0, tk.END)
        if chosen_name and chosen_name.casefold() in colors_db:
            color_entry.insert(0, chosen_name)
        else:
            color_entry.insert(0, raw_hex.lower())
        set_color()
        if close_after:
            dlg.destroy()

    listbox.bind("<Double-Button-1>", lambda _e: _apply_selected(close_after=True))

    apply_btn = tk.Button(action_row, text="Set Color", command=lambda: _apply_selected(close_after=False))
    style_push_button(apply_btn)
    apply_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

    close_btn = tk.Button(action_row, text="Cancel", command=dlg.destroy)
    style_push_button(close_btn)
    close_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))

    sec_div = tk.Frame(outer, height=2, bd=1, relief="sunken", bg="#b8b8b8")
    sec_div.pack_propagate(False)
    sec_div.pack(fill="x", pady=(6, 4))
    root.bind("<Escape>", lambda _e: dlg.destroy() if dlg.winfo_exists() else None, add="+")
    _reload_list(select_target=color_entry.get().strip())
    _sync_swatch()
    _style_and_scale_popup_editor(dlg)

def _refresh_color_dropdown(select_name=None):
    names = list(getattr(load_colors, "dropdown_names", []))
    color_entry["values"] = names
    if select_name is not None:
        color_entry.delete(0, tk.END)
        color_entry.insert(0, select_name)

def filter_colors(event=None):
    typed = color_entry.get().strip().casefold()
    dd_names = list(getattr(load_colors, "dropdown_names", []))
    if not typed:
        matches = dd_names
    else:
        all_disp = list(getattr(load_colors, "display_names", {}).values())
        seen_k = set()
        pool = []
        for n in dd_names + all_disp:
            k = n.casefold()
            if k not in seen_k:
                seen_k.add(k)
                pool.append(n)
        matches = [n for n in pool if n.casefold().startswith(typed)]
        if not matches:
            matches = [n for n in pool if typed in n.casefold()]
    color_entry["values"] = matches

def open_macros():
    open_macros_window(root, refresh_macro_status)

_helper_ready = ensure_helper(silent=True)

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
    if sys.platform != "win32":
        try:
            save_color(current_color)
        except Exception:
            pass
        try:
            save_brightness(int(brightness_var.get()))
        except Exception:
            pass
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

def exit_gui(force_quit=False):
    _save_all_settings_on_exit()
    if not force_quit and sys.platform == "win32" and bool(minimize_to_tray_var.get()):
        if "_hide_to_tray" in globals() and callable(_hide_to_tray):
            _hide_to_tray()
        else:
            _hide_window_to_tray()
        return

    try:
        if "_tray_icon" in globals() and _tray_icon is not None:
            _tray_icon.stop()
    except Exception:
        pass
    if os.path.exists("/tmp/razer-ornata.sock"):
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

if sys.platform != "win32" and os.environ.get("DISPLAY"):
    try:
        subprocess.run(["xmodmap", "-e", "add mod3 = Scroll_Lock"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

root = tk.Tk()
root.withdraw()
root.geometry("+-10000+-10000")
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
    lambda: open_custom_effects_window(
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
if _helper_ready:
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

if not _helper_ready:
    device_value_var.set("Not connected")
    status_var.set("Razer Ornata V3 X not connected")
    if saved_effect != "CUSTOM":
        effect_var.set(saved_effect)
    saved_br = load_saved_brightness()
    if saved_br is not None:
        updating_controls = True
        brightness_var.set(saved_br)
        brightness_value_var.set(f"{round(saved_br * 255 / 100)} ({saved_br}%)")
        updating_controls = False
elif saved_effect != "CUSTOM":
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

if _helper_ready:
    saved_br = load_saved_brightness()
    if saved_br is not None:
        updating_controls = True
        brightness_var.set(saved_br)
        brightness_value_var.set(f"{round(saved_br * 255 / 100)} ({saved_br}%)")
        updating_controls = False
        control_set_brightness(
            saved_br,
            brightness_var,
            brightness_value_var,
            status_var,
            False
        )
    else:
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

if _helper_ready:
    game_led = read_game_led()
    if game_led is not None:
        game_led_slider.set(
            1 if game_led else 0
        )
        game_led_state = game_led

import threading as _bg_threading
_game_led_busy = False

def sync_game_led():
    global _game_led_busy
    poll_ms = 300 if fn_hotkeys_var.get() else 2500
    if time.monotonic() < game_led_sync_after or _game_led_busy or not fn_hotkeys_var.get():
        root.after(poll_ms, sync_game_led)
        return
    _game_led_busy = True
    def _worker():
        global game_led_state, backlight_state, updating_controls, _game_led_busy
        try:
            led = read_game_led(silent=True)
            if led is not None and led != game_led_state:
                def _apply(val=led):
                    global game_led_state, updating_controls
                    game_led_state = val
                    updating_controls = True
                    game_led_slider.set(1 if val else 0)
                    updating_controls = False
                    update_toggle_status(f"Game LED: {'ON' if val else 'OFF'}")
                root.after(0, _apply)
            if brightness_after_id is None:
                br_raw = read_brightness(silent=True)
                if br_raw is not None:
                    br_pct = round(br_raw * 100 / 255)
                    if br_pct != int(brightness_var.get()):
                        def _apply_br(pct=br_pct, raw=br_raw):
                            global backlight_state, updating_controls
                            updating_controls = True
                            brightness_var.set(pct)
                            brightness_value_var.set(f"{raw} ({pct}%)")
                            want_bl = (pct > 0)
                            if bool(backlight_slider.get()) != want_bl:
                                backlight_state = want_bl
                                backlight_slider.set(1 if want_bl else 0)
                            updating_controls = False
                            save_brightness(pct)
                            update_toggle_status(f"Brightness: {pct}%")
                        root.after(0, _apply_br)
        except Exception:
            pass
        finally:
            _game_led_busy = False
    _bg_threading.Thread(target=_worker, daemon=True).start()
    root.after(poll_ms, sync_game_led)

device_fail_count = 0
_device_was_disconnected = False
_device_poll_busy = False

def _on_device_reconnected():
    try:
        set_brightness()
    except Exception:
        pass
    if effect_var.get():
        set_effect()
    elif callable(getattr(root, "_resume_custom_fn", None)):
        root._resume_custom_fn()

def _bring_to_front():
    from ornata_gui_ui import bring_app_group_to_front
    bring_app_group_to_front(root)
    try:
        root.lift()
        root.focus_force()
    except Exception:
        pass

def sync_device_status():
    global _device_poll_busy
    if _device_poll_busy or "Typing" in effect_value_var.get():
        root.after(3000, sync_device_status)
        return
    _device_poll_busy = True
    def _worker():
        global device_fail_count, _device_was_disconnected, _device_poll_busy
        try:
            ok = check_device_connected()
            if not ok and ensure_helper(silent=True):
                ok = check_device_connected()
            def _apply(connected=ok):
                global device_fail_count, _device_was_disconnected
                if connected:
                    was_disc = _device_was_disconnected or (device_fail_count > 0)
                    device_fail_count = 0
                    _device_was_disconnected = False
                    device_value_var.set("Connected (Razer Ornata V3 X)")
                    if was_disc:
                        root.after(350, _on_device_reconnected)
                else:
                    device_fail_count += 1
                    _device_was_disconnected = True
                    if device_fail_count >= 2:
                        device_value_var.set("Disconnected")
            root.after(0, _apply)
        finally:
            _device_poll_busy = False
    _bg_threading.Thread(target=_worker, daemon=True).start()
    root.after(3000, sync_device_status)

update_lock_states()
sync_device_status()
register_status_root(root, status_var)
if _helper_ready:
    update_toggle_status("Ready")
else:
    update_toggle_status("Error: Could not start the Ornata helper. Make sure the Razer Ornata V3 X is connected.")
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
            exit_gui(force_quit=True)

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

        _apply_win32_taskbar_icon()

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

        device_value_var.trace_add("write", _sync_tray_device)
        root.after(200, _sync_tray_device)
        effect_value_var.trace_add("write", _sync_tray_tooltip)
        root.after(200, _sync_tray_tooltip)

        root.protocol("WM_DELETE_WINDOW", exit_gui)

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

root.after(100, sync_macro_status)
from ornata_gui_windows import open_custom_effects_window, open_macros_window, present_main_window
present_main_window(root, _hide_to_tray if sys.platform == "win32" else None)

root.mainloop()
