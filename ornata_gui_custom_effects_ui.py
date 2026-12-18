import json
import os
import tkinter as tk
from tkinter import colorchooser, messagebox, ttk

from ornata_gui_utils import attach_dockable_window, style_push_button
from ornata_gui_wow_themes import get_wow_theme_names
from ornata_gui_typing import update_typing_speed
from ornata_gui_audio import get_last_target_effect, set_target_effect, update_audio_color, update_audio_mode, update_audio_sensitivity, update_audio_speed, update_audio_turbo

from ornata_gui_wow_themes_ui import (
    open_add_theme_dialog,
    open_edit_theme_dialog,
    confirm_remove_theme,
)

from ornata_gui_custom_effects import (
    EFFECTS,
    apply_effect,
    get_effects,
    get_palette_names,
    get_effect_definition,
    get_palette,
    save_palette,
    remove_palette as remove_palette_file,
    stop_effect,
)

custom_effects_window = None
typing_color_refresh = None
custom_effects_reapply = None

CUSTOM_EFFECTS_STATE_FILE = os.path.expanduser(
    "~/.config/razer-ornata-v3x/custom-effects.json"
)

def load_custom_effects_state():
    try:
        with open(
            CUSTOM_EFFECTS_STATE_FILE,
            "r",
            encoding="utf-8"
        ) as f:
            state = json.load(f)

        if isinstance(state, dict):
            return state

    except (
        OSError,
        json.JSONDecodeError
    ):
        pass

    return {}


def save_custom_effects_state(state):
    try:
        os.makedirs(
            os.path.dirname(
                CUSTOM_EFFECTS_STATE_FILE
            ),
            exist_ok=True
        )

        with open(
            CUSTOM_EFFECTS_STATE_FILE,
            "w",
            encoding="utf-8"
        ) as f:
            json.dump(
                state,
                f,
                indent=4
            )

    except OSError:
        pass

def refresh_typing_color():
    if typing_color_refresh is not None:
        typing_color_refresh()

from ornata_gui_utils import _is_low_res_display, _style_and_scale_popup_editor, _pick_ui_font_family, apply_ui_scale_fonts, attach_dockable_window, bind_proportional_resize, get_scaled_window_size, load_ui_scale_name, style_push_button


def open_custom_effects(
    root,
    get_main_color,
    get_backlight_state,
    get_main_brightness,
    on_effect_applied=None
):
    global custom_effects_window
    global typing_color_refresh
    global custom_effects_reapply

    if (
        custom_effects_window is not None
        and custom_effects_window.winfo_exists()
    ):
        custom_effects_window.lift()
        custom_effects_window.focus_force()
        if custom_effects_reapply is not None:
            custom_effects_window.after(120, custom_effects_reapply)
        return

    window = tk.Toplevel(root)
    custom_effects_window = window

    window.title(
        "Razer Ornata V3 X - Custom Effects"
    )


    _is_compact_ce = (load_ui_scale_name() == "Very Small" or _is_low_res_display(root))
    frame = tk.Frame(
        window,
        padx=(10 if _is_compact_ce else 25),
        pady=(6 if _is_compact_ce else 20)
    )

    frame.pack(
        fill="both",
        expand=True
    )

    ce_top_bar = tk.Frame(frame)
    ce_top_bar.pack(fill="x", pady=(0, 2))

    effect_frame = tk.LabelFrame(
        frame,
        text="Effect",
        font=("TkDefaultFont", 11),
        bd=2,
        relief="groove"
    )

    effect_frame.pack(
        fill="x",
        pady=(4 if _is_compact_ce else 15, 4 if _is_compact_ce else 8)
    )

    saved_custom_effects = load_custom_effects_state()

    saved_generator = saved_custom_effects.get(
        "generator",
        "Procedural"
    )

    effect_var = tk.StringVar(
        value=saved_custom_effects.get(
            "effects",
            {}
        ).get(
            saved_generator,
            "Rainbow"
        )
    )

    generator_var = tk.StringVar(
        value=saved_generator
    )

    effect_combo = ttk.Combobox(
        effect_frame,
        textvariable=effect_var,
        values=[
            name
            for name, definition in EFFECTS.items()
            if definition["type"] == "procedural"
        ],
        state="readonly",
        width=24
    )

    effect_combo.pack(
        fill="x"
    )


    _init_effs = saved_custom_effects.get("effects", {})
    _init_tgen = saved_custom_effects.get("last_target_generator")
    if _init_tgen in ("Procedural", "Palette", "Wow") and _init_effs.get(_init_tgen):
        set_target_effect(_init_tgen, _init_effs[_init_tgen])
    else:
        for _g in ("Procedural", "Palette", "Wow"):
            if _init_effs.get(_g):
                set_target_effect(_g, _init_effs[_g])
                break

    last_effect_by_generator = {
        "Procedural": saved_custom_effects.get(
            "effects",
            {}
        ).get(
            "Procedural",
            "Rainbow"
        ),
        "Palette": saved_custom_effects.get(
            "effects",
            {}
        ).get(
            "Palette"
        ),
        "Signal": saved_custom_effects.get(
            "effects",
            {}
        ).get(
            "Signal",
            "Morse Code"
        ),
        "Wow": saved_custom_effects.get(
            "effects",
            {}
        ).get(
            "Wow"
        ),
    }

    generator_frame = tk.LabelFrame(
        frame,
        text="Generator",
        font=("TkDefaultFont", 11),
        bd=2,
        relief="groove"
    )

    generator_frame.pack(
        fill="x",
        padx=0,
        pady=8
    )
   # generator_frame.pack_propagate(False)

    generator_frame.pack(
        fill="x"
    )

    def update_effect_list():
        print(
            "UPDATE EFFECT LIST:",
            "generator=", generator_var.get(),
            "effect=", effect_var.get()
        )

        generator = generator_var.get()

        if generator == "Procedural":
            values = [
                name
                for name, definition in EFFECTS.items()
                if definition["type"] == "procedural"
            ]

        elif generator == "Palette":
            values = get_palette_names()

        elif generator == "Signal":
            values = [
                name
                for name, definition in EFFECTS.items()
                if definition["type"] == "signal"
            ]

        elif generator == "Wow":
            values = get_wow_theme_names()

        else:
            values = []

        effect_combo["values"] = values

        last_effect = last_effect_by_generator.get(
            generator
        )

        if values:
            if last_effect in values:
                effect_var.set(last_effect)
            else:
                effect_var.set(values[0])

            last_effect_by_generator[generator] = effect_var.get()
        else:
            effect_var.set("")
            last_effect_by_generator[generator] = None

    generator_canvas = tk.Canvas(
        generator_frame,
        height=24,
        highlightthickness=0,
        bd=0
    )

    generator_canvas.pack(
        fill="x"
    )

    generator_modes = (
        "Procedural",
        "Palette",
        "Signal",
        "Wow"
    )

    def draw_generator_toggle():
        generator_canvas.delete("all")

        width = generator_canvas.winfo_width()
        height = generator_canvas.winfo_height()

        if height <= 1:
            return

        if width <= 1:
            return

        segment_width = width / len(generator_modes)

        generator_canvas.create_rectangle(
            0,
            0,
            width,
            height,
            outline="",
            fill="#d9d9d9"
        )

        current_generator = generator_var.get()

        if current_generator in generator_modes:
            selected = generator_modes.index(
                current_generator
            )
        else:
            selected = -1

        if selected >= 0:
            generator_canvas.create_rectangle(
                selected * segment_width,
                0,
                (selected + 1) * segment_width,
                height,
                outline="",
                fill="#4a4a4a"
            )

        for index, mode in enumerate(generator_modes):
            generator_canvas.create_text(
                index * segment_width + segment_width / 2,
                height / 2,
                text=mode,
                font=("DejaVu Sans", 7 if load_ui_scale_name() == "Very Small" else 9),
                fill=(
                    "white"
                    if index == selected
                    else "black"
                )
            )

    def select_generator(event):
        width = generator_canvas.winfo_width()

        if width <= 1:
            return

        segment_width = width / len(generator_modes)
        index = int(event.x / segment_width)

        if index < 0:
            index = 0
        elif index >= len(generator_modes):
            index = len(generator_modes) - 1

        _chosen_gen = generator_modes[index]
        generator_var.set(_chosen_gen)

        draw_generator_toggle()
        update_effect_list()
        if _chosen_gen in ("Procedural", "Palette", "Wow") and effect_var.get():
            set_target_effect(_chosen_gen, effect_var.get())
        build_settings()
        apply_current_effect()
        save_current_settings()

    generator_canvas.bind(
        "<Button-1>",
        select_generator
    )

    generator_canvas.bind(
        "<Configure>",
        lambda event: draw_generator_toggle()
    )

    generator_canvas.after(
        1,
        draw_generator_toggle
    )

    settings_frame = tk.Frame(frame)

    settings_frame.pack(
        fill="x",
        pady=(15, 0)
    )

    info_frame = tk.LabelFrame(
        frame,
        text="Generator information",
        padx=10,
        pady=8
    )

    info_frame.pack(
        fill="x",
        pady=(15, 0)
    )

    wow_theme_button_frame = tk.Frame(frame)

    wow_theme_button_frame.pack(
        fill="x",
        pady=(3 if _is_compact_ce else 10, 0)
    )

    def wow_theme_saved(name):
        update_effect_list()
        effect_var.set(name)
        build_settings()
        apply_current_effect()

    def wow_theme_removed():
        stop_selected_effect()
        update_effect_list()

    def add_wow_theme():
        open_add_theme_dialog(
            window,
            on_saved=wow_theme_saved
        )

    def edit_wow_theme():
        open_edit_theme_dialog(
            window,
            effect_var.get(),
            on_saved=wow_theme_saved
        )

    def remove_wow_theme():
        confirm_remove_theme(
            window,
            effect_var.get(),
            on_removed=wow_theme_removed
        )

    palette_button_frame = tk.Frame(frame)

    palette_button_frame.pack(
        fill="x",
        pady=(3 if _is_compact_ce else 10, 0)
    )

    def palette_saved(name):
        update_effect_list()
        effect_var.set(name)
        build_settings()
        apply_current_effect()

    def add_palette():
        open_palette_editor(
            window,
            on_saved=palette_saved
        )

    def edit_palette():
        open_palette_editor(
            window,
            effect_var.get(),
            on_saved=palette_saved
        )

    def remove_palette():
        palette_name = effect_var.get()

        if not palette_name:
            return

        remove = messagebox.askyesno(
            "Remove Palette",
            f"Remove '{palette_name}'?\n\n"
            "This deletes its JSON file.",
            parent=window
        )

        if not remove:
            return

        stop_selected_effect()

        if not remove_palette_file(palette_name):
            messagebox.showerror(
                "Palette",
                "Unable to remove the palette.",
                parent=window
            )
            return

        update_effect_list()

    add_wow_theme_button = tk.Button(
        wow_theme_button_frame,
        text="Add Theme",
        padx=10,
        pady=4,
        command=add_wow_theme,
    )

    style_push_button(add_wow_theme_button)


    edit_wow_theme_button = tk.Button(
        wow_theme_button_frame,
        text="Edit Theme",
        padx=10,
        pady=4,
        command=edit_wow_theme,
    )

    style_push_button(edit_wow_theme_button)


    remove_wow_theme_button = tk.Button(
        wow_theme_button_frame,
        text="Remove Theme",
        padx=10,
        pady=4,
        command=remove_wow_theme,
        state="disabled"
    )

    style_push_button(remove_wow_theme_button)


    add_palette_button = tk.Button(
        palette_button_frame,
        text="Add Palette",
        padx=10,
        pady=4,
        command=add_palette,
    )

    style_push_button(add_palette_button)


    edit_palette_button = tk.Button(
        palette_button_frame,
        text="Edit Palette",
        padx=10,
        pady=4,
        command=edit_palette,
    )

    style_push_button(edit_palette_button)


    remove_palette_button = tk.Button(
        palette_button_frame,
        text="Remove Palette",
        padx=10,
        pady=4,
        command=remove_palette,
        state="disabled"
    )

    style_push_button(remove_palette_button)

    saved_settings = saved_custom_effects.get(
        "settings",
        {}
    )

    saved_effect_settings = saved_settings.get(
        effect_var.get(),
        {}
    )

    color_var = tk.StringVar(
        value=saved_effect_settings.get(
            "color",
            "#ffffff"
        )
    )

    speed_var = tk.StringVar(
        value=saved_effect_settings.get(
            "speed",
            "Normal"
        )
    )

    typing_mode_var = tk.StringVar(
        value=saved_effect_settings.get(
            "typing_mode",
            "Hue Shift +60°"
        )
    )

    audio_mode_var = tk.StringVar(
        value=saved_effect_settings.get(
            "audio_mode",
            "Chroma Wave"
        )
    )
    audio_sens_var = tk.IntVar(value=int(saved_effect_settings.get("audio_sensitivity", 100)))
    audio_turbo_var = tk.BooleanVar(value=bool(saved_effect_settings.get("audio_turbo", False)))

    morse_speed_var = tk.StringVar(
        value=saved_effect_settings.get(
            "morse_speed",
            "Normal"
        )
    )

    message_var = tk.StringVar(
        value=saved_effect_settings.get(
            "message",
            "HELLO WORLD"
        )
    )

    status_var = tk.StringVar(
        value="Ready"
    )

    def save_current_settings():
        if loading_saved_settings:
            return

        generator = generator_var.get()

        effect = effect_var.get()

        if not generator or not effect:
            return

        saved_custom_effects["generator"] = generator
        if generator in ("Procedural", "Palette", "Wow"):
            saved_custom_effects["last_target_generator"] = generator
        saved_custom_effects["auto_apply"] = bool(auto_apply_var.get())

        saved_custom_effects.setdefault(
            "effects",
            {}
        )[generator] = effect

        saved_custom_effects.setdefault(
            "settings",
            {}
        )[effect] = {
            "color": color_var.get(),
            "speed": speed_var.get(),
            "typing_mode": typing_mode_var.get(),
            "audio_mode": audio_mode_var.get(),
            "audio_sensitivity": int(audio_sens_var.get()),
            "audio_turbo": bool(audio_turbo_var.get()),
            "morse_speed": morse_speed_var.get(),
            "message": message_var.get(),
        }

        save_custom_effects_state(
            saved_custom_effects
        )

    loading_saved_settings = False

    color_button = None

    def choose_color():
        color = colorchooser.askcolor(
            color=color_var.get(),
            title="Choose Color"
        )

        if color[1]:
            color_var.set(color[1])

            if color_button is not None:
                color_button.config(
                    bg=color[1]
                )

            save_current_settings()

    def clear_settings():
        for child in settings_frame.winfo_children():
            child.destroy()

    def build_color_control():
        nonlocal color_button

        tk.Label(
            settings_frame,
            text="Color",
            font=("TkDefaultFont", 11, "bold")
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        color_row = tk.Frame(
            settings_frame
        )

        color_row.pack(
            fill="x"
        )

        color_button = tk.Button(
            color_row,
            width=8,
            height=1,
            bg=color_var.get(),
            command=choose_color
        )

        color_button.pack(
            side="left"
        )

        tk.Label(
            color_row,
            textvariable=color_var
        ).pack(
            side="left",
            padx=(10, 0)
        )

    def build_speed_control():
        speed_frame = tk.LabelFrame(
            settings_frame,
            text="Speed",
            font=("TkDefaultFont", 11),
            bd=2,
            relief="groove"
        )

        speed_frame.pack(
            fill="x",
            pady=(0, 8)
        )

        speed_canvas = tk.Canvas(
            speed_frame,
            height=24,
            highlightthickness=0,
            bd=0
        )

        speed_canvas.pack(
            fill="x"
        )

        speed_modes = (
            "Very Slow",
            "Slow",
            "Normal",
            "Fast",
            "Very Fast"
        )

        def draw_speed_toggle():
            speed_canvas.delete("all")

            width = speed_canvas.winfo_width()
            height = 24

            if width <= 1:
                return

            segment_width = width / len(speed_modes)

            speed_canvas.create_rectangle(
                0,
                0,
                width,
                height,
                outline="",
                fill="#d9d9d9"
            )

            current_speed = speed_var.get()

            if current_speed in speed_modes:
                selected = speed_modes.index(
                    current_speed
                )
            else:
                selected = -1

            if selected >= 0:
                speed_canvas.create_rectangle(
                    selected * segment_width,
                    0,
                    (selected + 1) * segment_width,
                    height,
                    outline="",
                    fill="#4a4a4a"
                )

            for index, speed in enumerate(speed_modes):
                speed_canvas.create_text(
                    index * segment_width + segment_width / 2,
                    height / 2,
                    text=speed,
                    font=("DejaVu Sans", 7 if load_ui_scale_name() == "Very Small" else 9),
                    fill=(
                        "white"
                        if index == selected
                        else "black"
                    )
                )

        def select_speed(event):
            width = speed_canvas.winfo_width()

            if width <= 1:
                return

            segment_width = width / len(speed_modes)
            index = int(event.x / segment_width)

            if index < 0:
                index = 0
            elif index >= len(speed_modes):
                index = len(speed_modes) - 1

            speed_var.set(
                speed_modes[index]
            )

            draw_speed_toggle()
            speed_changed()

        speed_canvas.bind(
            "<Button-1>",
            select_speed
        )

        speed_canvas.bind(
            "<Configure>",
            lambda event: draw_speed_toggle()
        )

        speed_canvas.after(
            1,
            draw_speed_toggle
        )

    def build_morse_speed_control():
        speed_frame = tk.LabelFrame(
            settings_frame,
            text="Morse Speed",
            font=("TkDefaultFont", 11),
            bd=2,
            relief="groove"
        )

        speed_frame.pack(
            fill="x",
            pady=(0, 8)
        )

        speed_canvas = tk.Canvas(
            speed_frame,
            height=24,
            highlightthickness=0,
            bd=0
        )

        speed_canvas.pack(
            fill="x"
        )

        speed_modes = (
            "Slow",
            "Normal",
            "Fast",
            "Very Fast"
        )

        def draw_morse_speed():
            speed_canvas.delete("all")

            width = speed_canvas.winfo_width()
            height = 24

            if width <= 1:
                return

            segment_width = width / len(speed_modes)

            speed_canvas.create_rectangle(
                0,
                0,
                width,
                height,
                outline="",
                fill="#d9d9d9"
            )

            current_speed = morse_speed_var.get()

            if current_speed in speed_modes:
                selected = speed_modes.index(
                    current_speed
                )
            else:
                selected = -1

            if selected >= 0:
                speed_canvas.create_rectangle(
                    selected * segment_width,
                    0,
                    (selected + 1) * segment_width,
                    height,
                    outline="",
                    fill="#4a4a4a"
                )

            for index, speed in enumerate(speed_modes):
                speed_canvas.create_text(
                    index * segment_width + segment_width / 2,
                    height / 2,
                    text=speed,
                    font=("DejaVu Sans", 7 if load_ui_scale_name() == "Very Small" else 9),
                    fill=(
                        "white"
                        if index == selected
                        else "black"
                    )
                )

        def select_morse_speed(event):
            width = speed_canvas.winfo_width()

            if width <= 1:
                return

            segment_width = width / len(speed_modes)
            index = int(event.x / segment_width)

            if index < 0:
                index = 0
            elif index >= len(speed_modes):
                index = len(speed_modes) - 1

            stop_effect()

            morse_speed_var.set(
                speed_modes[index]
            )

            draw_morse_speed()
            save_current_settings()

        speed_canvas.bind(
            "<Button-1>",
            select_morse_speed
        )

        speed_canvas.bind(
            "<Configure>",
            lambda event: draw_morse_speed()
        )

        speed_canvas.after(
            1,
            draw_morse_speed
        )

        tk.Label(
            speed_frame,
            text="WARNING: Photosensitivity: Rapid Morse flashing may trigger seizures in people with photosensitive epilepsy.",
            fg="#b45309",
            wraplength=420,
            justify="left",
            font=("TkDefaultFont", 8)
        ).pack(anchor="w", padx=10, pady=(0, 2 if _is_compact_ce else 8))

    def build_typing_mode_control():
        mode_frame = tk.LabelFrame(
            settings_frame,
            text="Mode",
            font=("TkDefaultFont", 11),
            bd=2,
            relief="groove"
        )

        mode_frame.pack(
            fill="x",
            pady=(0, 8)
        )

        mode_canvas = tk.Canvas(
            mode_frame,
            height=24,
            highlightthickness=0,
            bd=0
        )

        mode_canvas.pack(
            fill="x"
        )

        mode_options = (
            "Hue Shift -60°",
            "Hue Shift -30°",
            "Hue Shift +30°",
            "Hue Shift +60°"
        )

        mode_values = {
            "Hue Shift -60°": "Hue Shift -60°",
            "Hue Shift -30°": "Hue Shift -30°",
            "Hue Shift +30°": "Hue Shift +30°",
            "Hue Shift +60°": "Hue Shift +60°",
        }

        def draw_mode_toggle():
            mode_canvas.delete("all")

            width = mode_canvas.winfo_width()

            if width <= 1:
                width = 300

            segment_width = width / len(mode_options)

            for index, option in enumerate(mode_options):
                x1 = index * segment_width
                x2 = (index + 1) * segment_width

                selected = (
                    typing_mode_var.get()
                    == mode_values[option]
                )

                mode_canvas.create_rectangle(
                    x1,
                    0,
                    x2,
                    24,
                    fill=(
                        "#444444"
                        if selected
                        else "#d3d3d3"
                    ),
                    outline="#888888"
                )

                mode_canvas.create_text(
                    (x1 + x2) / 2,
                    12,
                    text=option,
                    fill=(
                        "white"
                        if selected
                        else "black"
                    ),
                    font=("DejaVu Sans", 7 if load_ui_scale_name() == "Very Small" else 9)
                )


        def on_mode_click(event):
            width = mode_canvas.winfo_width()

            if width <= 1:
                return

            segment_width = width / len(mode_options)

            index = int(
                event.x / segment_width
            )

            if 0 <= index < len(mode_options):
                typing_mode_var.set(
                    mode_values[mode_options[index]]
                )

                build_generator_info()
                draw_mode_toggle()
                apply_current_effect()
                save_current_settings()

        mode_canvas.bind(
            "<Button-1>",
            on_mode_click
        )

        mode_canvas.bind(
            "<Configure>",
            lambda event: draw_mode_toggle()
        )

        mode_canvas.after(
            1,
            draw_mode_toggle
        )

    def build_message_control():
        message_frame = tk.LabelFrame(
            settings_frame,
            text="Message",
            font=("TkDefaultFont", 11),
            bd=2,
            relief="groove"
        )

        message_frame.pack(
            fill="x",
            pady=(0, 8)
        )

        message_entry = tk.Entry(
            message_frame,
            textvariable=message_var,
            width=30,
            bg="white",
            fg="black"
        )

        def _morse_to_upper(e):
            v = message_var.get()
            u = v.upper()
            if v != u:
                pos = message_entry.index(tk.INSERT)
                message_var.set(u)
                message_entry.icursor(pos)
        message_entry.bind("<KeyRelease>", _morse_to_upper)
        message_entry.pack(
            fill="x",
            padx=10,
            pady=10
        )

        def uppercase_message(*args):
            value = message_var.get()
            uppercase = value.upper()

            if value != uppercase:
                message_var.set(uppercase)

        message_var.trace_add(
            "write",
            uppercase_message
        )

        message_var.trace_add(
            "write",
            lambda *args: save_current_settings()
        )


    def build_audio_mode_control():
        mf = tk.LabelFrame(settings_frame, text="Audio Mode", font=("TkDefaultFont", 11), bd=2, relief="groove")
        mf.pack(fill="x", pady=(0, 2 if _is_compact_ce else 8))
        mc = tk.Canvas(mf, height=24, highlightthickness=0, bd=0)
        mc.pack(fill="x")
        opts = ("Chroma Wave", "Effect Pulse", "VU Meter", "Beat Flash")
        def draw():
            mc.delete("all")
            w = mc.winfo_width() or 300
            sw = w / len(opts)
            for i, op in enumerate(opts):
                sel = (audio_mode_var.get() == op)
                mc.create_rectangle(i*sw, 0, (i+1)*sw, 24, fill="#444444" if sel else "#d3d3d3", outline="#888888")
                mc.create_text((i+0.5)*sw, 12, text=op, fill="white" if sel else "black", font=("DejaVu Sans", 7 if load_ui_scale_name() == "Very Small" else 9))
        def click(ev):
            w = mc.winfo_width()
            if w <= 1: return
            idx = int(ev.x / (w / len(opts)))
            if 0 <= idx < len(opts):
                audio_mode_var.set(opts[idx])
                update_audio_mode(opts[idx])
                build_generator_info(); draw(); apply_current_effect(); save_current_settings()
        mc.bind("<Button-1>", click)
        mc.bind("<Configure>", lambda e: draw())
        mc.after(1, draw)

    def build_audio_sensitivity_control():
        sf = tk.LabelFrame(settings_frame, text="Sensitivity", font=("TkDefaultFont", 11), bd=2, relief="groove")
        sf.pack(fill="x", pady=(0, 2 if _is_compact_ce else 8))
        row = tk.Frame(sf)
        row.pack(fill="x", padx=8, pady=4)
        val_lbl = tk.Label(row, text=f"{int(audio_sens_var.get())}%", width=5, anchor="e")
        val_lbl.pack(side="right")
        def on_slide(val):
            v = int(float(val))
            audio_sens_var.set(v)
            val_lbl.config(text=f"{v}%")
            update_audio_sensitivity(v)
            save_current_settings()
        sc = tk.Scale(row, from_=30, to=250, orient="horizontal", showvalue=False, variable=audio_sens_var, command=on_slide)
        sc.pack(side="left", fill="x", expand=True)

        _warn_lbl = tk.Label(
            sf,
            text="WARNING: Photosensitivity: Rapid audio-reactive flashes may trigger seizures in people with photosensitive epilepsy.",
            fg="#b45309",
            wraplength=(275 if _is_compact_ce else 420),
            justify="left",
            font=("TkDefaultFont", 7 if _is_compact_ce else 8)
        )
        _warn_lbl.pack(anchor="w", padx=10, pady=(0, 2 if _is_compact_ce else 8))
        _warn_lbl.master.bind("<Configure>", lambda e, l=_warn_lbl: l.configure(wraplength=max(220, e.width - 16)), add="+")

    def build_settings():
        nonlocal loading_saved_settings

        clear_settings()

        effect = effect_var.get()

        saved_effect_settings = (
            saved_custom_effects
            .get("settings", {})
            .get(effect, {})
        )

        loading_saved_settings = True

        color_var.set(
            saved_effect_settings.get(
                "color",
                "#ffffff"
            )
        )

        speed_var.set(
            saved_effect_settings.get(
                "speed",
                "Normal"
            )
        )

        typing_mode_var.set(
            saved_effect_settings.get(
                "typing_mode",
                "Hue Shift +60°"
             )
        )

        _m = saved_effect_settings.get("audio_mode", "Chroma Wave")
        _m = {"Color Pulse": "Chroma Wave", "Spectrum Meter": "VU Meter"}.get(_m, _m)
        audio_mode_var.set(_m)
        audio_sens_var.set(int(saved_effect_settings.get("audio_sensitivity", 100)))
        audio_turbo_var.set(bool(saved_effect_settings.get("audio_turbo", False)))

        morse_speed_var.set(
            saved_effect_settings.get(
                "morse_speed",
                "Normal"
            )
        )

        message_var.set(
            saved_effect_settings.get(
                "message",
                "HELLO WORLD"
            )
        )

        loading_saved_settings = False

        if generator_var.get() == "Palette":
            palette = get_palette(effect)

            if not palette:
                return

            colors = palette["colors"]
            interpolation = palette.get("interpolation", "rgb")

            definition = {
                "type": "palette",
                "controls": ["speed"],
                "status": "json",
                "math": f"{interpolation.upper()} interpolation",
                "details": [
                    f"Palette colors: {len(colors)}",
                    *colors,
                ],
            }
        else:
            definition = get_effect_definition(effect)

        if not definition:
            return

        if definition["type"] in ("procedural", "palette", "wow-theme") and effect:
            _g_map = {"procedural": "Procedural", "palette": "Palette", "wow-theme": "Wow"}
            set_target_effect(_g_map[definition["type"]], effect)

        if definition["type"] == "procedural":
            generator_var.set("Procedural")
        elif definition["type"] == "palette":
            generator_var.set("Palette")
        elif definition["type"] == "signal":
            generator_var.set("Signal")
        elif definition["type"] == "wow-theme":
            generator_var.set("Wow")

        controls = definition["controls"]

        if "message" in controls:
            build_message_control()

        if "color" in controls:
            build_color_control()

        if "typing-mode" in controls:
            build_typing_mode_control()

        if "audio-mode" in controls:
            build_audio_mode_control()
        if "audio-sensitivity" in controls:
            build_audio_sensitivity_control()

        if "speed" in controls:
            build_speed_control()

        if "morse-speed" in controls:
            build_morse_speed_control()

        build_generator_info()

    def update_wow_theme_buttons():
        add_wow_theme_button.pack_forget()
        edit_wow_theme_button.pack_forget()
        remove_wow_theme_button.pack_forget()
        add_palette_button.pack_forget()
        edit_palette_button.pack_forget()
        remove_palette_button.pack_forget()

        if generator_var.get() == "Wow":
            add_wow_theme_button.pack(
                side="left",
                padx=(0, 5)
            )

            edit_wow_theme_button.pack(
                side="left",
                padx=5
            )

            remove_wow_theme_button.pack(
                side="left",
                padx=(5, 0)
            )

            edit_wow_theme_button.config(
                state="normal"
                if effect_var.get()
                else "disabled"
            )

            remove_wow_theme_button.config(
                state="normal"
                if effect_var.get()
                else "disabled"
            )

        elif generator_var.get() == "Palette":
            add_palette_button.pack(
                side="left",
                padx=(0, 5)
            )

            edit_palette_button.pack(
                side="left",
                padx=5
            )

            remove_palette_button.pack(
                side="left",
                padx=(5, 0)
            )

            edit_palette_button.config(
                state="normal"
                if effect_var.get()
                else "disabled"
            )

            remove_palette_button.config(
                state="normal"
                if effect_var.get()
                else "disabled"
            )

    def build_generator_info():
        effect = effect_var.get()

        if generator_var.get() == "Palette":
            palette = get_palette(effect)

            if not palette:
                definition = None
            else:
                colors = palette["colors"]
                interpolation = palette.get("interpolation", "rgb")

                definition = {
                    "type": "palette",
                    "controls": ["speed"],
                    "status": "json",
                    "math": f"{interpolation.upper()} interpolation",
                    "details": [
                        f"Palette colors: {len(colors)}",
                        *colors,
                    ],
                }
        else:
            definition = get_effect_definition(effect)

        for widget in info_frame.winfo_children():
            widget.destroy()

        if not definition:
            return

        for widget in info_frame.winfo_children():
            widget.destroy()

        if not definition:
            return

        tk.Label(
            info_frame,
            text=effect,
            font=("TkDefaultFont", 10, "bold"),
            anchor="w"
        ).pack(fill="x")

        generator = definition["type"].replace("procedural", "Procedural")
        generator = generator.replace("palette", "Palette")
        generator = generator.replace("wow-theme", "Wow").replace("signal", "Signal")

        tk.Label(
            info_frame,
            text=f"Generator: {generator}",
            anchor="w"
        ).pack(fill="x")

        if effect == "Audio Reactive":
            tk.Label(info_frame, text=f"Mode: {audio_mode_var.get()}", anchor="w").pack(fill="x")
            if audio_mode_var.get() == "Effect Pulse":
                t_gen, t_eff = get_last_target_effect()
                tk.Label(info_frame, text=f"Target Effect: {t_eff} ({t_gen})", anchor="w").pack(fill="x")
            _audio_ms = {"Very Slow": "65ms", "Slow": "50ms", "Normal": "38ms", "Fast": "28ms", "Very Fast": "20ms"}.get(speed_var.get(), "38ms")
            tk.Label(info_frame, text=f"Speed: {speed_var.get()} ({_audio_ms})", anchor="w").pack(fill="x")
            tk.Label(info_frame, text="Speed Role: Sampling rate & attack/decay responsiveness", anchor="w").pack(fill="x")
            _audio_src = "Windows Core Audio Output" if os.name == "nt" else "GhostBSD / FreeBSD Audio Output (parec)"
            tk.Label(info_frame, text=f"Source: {_audio_src}", anchor="w").pack(fill="x")
            return
        if definition.get("type") == "signal":
            _sig_ms = (
                {"Very Slow": "500ms", "Slow": "320ms", "Normal": "180ms", "Fast": "100ms", "Very Fast": "50ms"}
                if effect == "Typing"
                else {"Very Slow": "320ms", "Slow": "220ms", "Normal": "140ms", "Fast": "90ms", "Very Fast": "55ms"}
            ).get(speed_var.get(), "")
            _sp_txt = f"{speed_var.get()} ({_sig_ms})" if _sig_ms else speed_var.get()
            tk.Label(info_frame, text=f"Speed: {_sp_txt}", anchor="w").pack(fill="x")

        if effect == "Typing":
            tk.Label(
                info_frame,
                text=f"Mode: {typing_mode_var.get()}",
                anchor="w"
            ).pack(fill="x")

        if definition["type"] == "procedural":
            tk.Label(
                info_frame,
                text=f"Math: {definition['math']}",
                anchor="w"
            ).pack(fill="x")

            for detail in definition.get("details", []):
                if detail.startswith("Hue ="):
                    tk.Label(
                        info_frame,
                        text=detail,
                        anchor="w"
                    ).pack(fill="x")

        elif definition["type"] == "palette":
            details = definition.get("details", [])

            for detail in details:
                if detail.startswith("Palette colors:"):
                    tk.Label(
                        info_frame,
                        text=f"Colors: {detail.split(':', 1)[1].strip()}",
                        anchor="w"
                    ).pack(fill="x")

            tk.Label(
                info_frame,
                text=f"Interpolation: {definition['math']}",
                anchor="w"
            ).pack(fill="x")

        elif definition["type"] == "wow-theme":
            for detail in definition.get("details", []):
                tk.Label(
                    info_frame,
                    text=detail,
                    anchor="w"
                ).pack(fill="x")

        tk.Label(
            info_frame,
            text=f"Speed: {speed_var.get()}",
            anchor="w"
        ).pack(fill="x")

        if definition.get("type") in ("procedural", "palette", "wow-theme"):
            tk.Label(info_frame, text="Speed Role: Theme speed", anchor="w").pack(fill="x")

        if definition["status"] == "investigation":
            status_var.set(
                f"{effect} — Under investigation"
            )
        else:
            status_var.set(
                f"Selected: {effect}"
            )

        update_wow_theme_buttons()
        window.update_idletasks()

    auto_apply_var = tk.BooleanVar(
        value=bool(saved_custom_effects.get("auto_apply", False))
    )

    def apply_selected_effect():
        effect = effect_var.get()

        if effect == "Morse Code":
            stop_effect()

        color = (
            get_main_color()
            if effect in ("Morse Code", "Typing", "Audio Reactive")
            else color_var.get()
        )

        selected_speed = (
            morse_speed_var.get()
            if effect == "Morse Code"
            else speed_var.get()
        )

        success, message = apply_effect(
            effect,
            color,
            selected_speed,
            message_var.get(),
            get_backlight_state(),
            typing_mode_var.get(),
            generator_var.get(),
            audio_mode=audio_mode_var.get(),
            audio_sensitivity=int(audio_sens_var.get()),
            audio_turbo=bool(audio_turbo_var.get())
        )

        status_var.set(message)

        if success and on_effect_applied is not None:
            if generator_var.get() == "Wow":
                label = f"{effect} ({selected_speed})"
            elif effect == "Typing":
                label = f"Typing ({selected_speed}, {typing_mode_var.get()})"
            elif effect == "Audio Reactive":
                label = f"Audio Reactive ({selected_speed}, {audio_mode_var.get()})"
            elif effect == "Morse Code":
                msg = message_var.get().strip() or "SOS"
                label = f"Morse Code ({selected_speed})|{msg}"
            else:
                label = f"{effect} ({selected_speed})"
            on_effect_applied(label)

    def apply_current_effect():
        if not auto_apply_var.get():
            status_var.set("Ready — click Start")
            return

        apply_selected_effect()

    custom_effects_reapply = apply_current_effect

    def speed_changed():
        build_generator_info()

        if effect_var.get() == "Typing":
            success, message = update_typing_speed(
                speed_var.get()
            )
            status_var.set(message)
            if success and on_effect_applied is not None:
                on_effect_applied(f"Typing ({speed_var.get()}, {typing_mode_var.get()})")
            save_current_settings()
            return

        if effect_var.get() == "Audio Reactive":
            update_audio_speed(speed_var.get())
            status_var.set(f"Audio Reactive - {audio_mode_var.get()}")
            if on_effect_applied is not None:
                on_effect_applied(f"Audio Reactive ({speed_var.get()}, {audio_mode_var.get()})")
            save_current_settings()
            return

        apply_current_effect()
        save_current_settings()

    def _refresh_typing_or_morse_color():
        if effect_var.get() == "Audio Reactive":
            update_audio_color(get_main_color())
        elif effect_var.get() in ("Typing", "Morse Code"):
            apply_current_effect()

    typing_color_refresh = _refresh_typing_or_morse_color

    def stop_selected_effect():
        success, message = stop_effect()
        status_var.set(message)
        if on_effect_applied is not None:
            on_effect_applied("")

    def on_auto_apply_toggled():
        if auto_apply_var.get():
            apply_selected_effect()
        save_current_settings()

    def effect_changed():
        generator = generator_var.get()
        effect = effect_var.get()

        last_effect_by_generator[generator] = effect
        if generator in ("Procedural", "Palette", "Wow") and effect:
            set_target_effect(generator, effect)

        build_settings()
        apply_current_effect()
        save_current_settings()

    effect_combo.bind(
        "<<ComboboxSelected>>",
        lambda event: effect_changed()
    )

    tk.Label(
        frame,
        text="Status",
        font=("TkDefaultFont", 8 if _is_compact_ce else 10, "bold")
    ).pack(
        anchor="w",
        pady=(4 if _is_compact_ce else 8, 1)
    )

    tk.Label(
        frame,
        textvariable=status_var,
        anchor="w"
    ).pack(
        fill="x"
    )

    auto_apply_check = tk.Checkbutton(
        ce_top_bar,
        text="Auto-Apply",
        variable=auto_apply_var,
        command=on_auto_apply_toggled
    )
    auto_apply_check.pack(side="right")

    button_frame = tk.Frame(
        frame
    )

    button_frame.pack(
        fill="x",
        pady=(12, 0)
    )

    start_button = tk.Button(
        button_frame,
        text="Start",
        padx=10,
        pady=4,
        command=apply_selected_effect
    )

    style_push_button(start_button)

    start_button.pack(
        side="left",
        expand=True,
        fill="x",
        padx=(0, 5)
    )

    stop_button = tk.Button(
        button_frame,
        text="Stop",
        padx=10,
        pady=4,
        command=stop_selected_effect
    )

    style_push_button(stop_button)

    stop_button.pack(
        side="left",
        expand=True,
        fill="x",
        padx=5
    )

    def close_window():
        global custom_effects_window

        custom_effects_window = None
        window.destroy()

    close_button = tk.Button(
        button_frame,
        text="Close",
        padx=10,
        pady=4,
        command=close_window
    )

    style_push_button(close_button)

    close_button.pack(
        side="left",
        expand=True,
        fill="x",
        padx=(5, 0)
    )

    def _on_window_focus_in(event):
        if event.widget is window and auto_apply_var.get():
            apply_current_effect()

    window.bind("<FocusIn>", _on_window_focus_in)

    update_effect_list()
    build_settings()
    attach_dockable_window(root, window, match_height=True, slot=0)
    from ornata_gui_theme import apply_even_padding
    apply_ui_scale_fonts(window)
    apply_even_padding(window)
    cw, ch = get_scaled_window_size(root, 480, 770)
    window.geometry(f"{cw}x{ch}")
    bind_proportional_resize(window, 480, 770)
    attach_dockable_window(root, window, match_height=True, slot=0, preferred_side="left")
    window.after(120, apply_current_effect)

def open_palette_editor(parent, name=None, on_saved=None):
    editing = name is not None

    if editing:
        palette = get_palette(name)
        if palette is None:
            return

        colors = list(palette["colors"])
        interpolation = palette.get("interpolation", "rgb")
    else:
        colors = ["#ffffff"]
        interpolation = "rgb"

    editor = tk.Toplevel(parent)
    editor.title(
        "Edit Palette" if editing else "Add Palette"
    )
    editor.transient(parent)
    editor.grab_set()
    editor.after(10, lambda e=editor: _style_and_scale_popup_editor(e) if e.winfo_exists() else None)

    name_var = tk.StringVar(
        value=name or ""
    )

    interpolation_var = tk.StringVar(
        value=interpolation
    )

    main_frame = tk.Frame(editor)
    main_frame.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=12
    )

    tk.Label(
        main_frame,
        text="Palette Name",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w"
    )

    name_entry = tk.Entry(
        main_frame,
        textvariable=name_var
    )
    name_entry.pack(
        fill="x",
        pady=(4, 12)
    )

    colors_frame = tk.Frame(main_frame)
    colors_frame.pack(
        fill="x"
    )

    def rebuild_colors():
        for child in colors_frame.winfo_children():
            child.destroy()

        for index, color in enumerate(colors):
            row = tk.Frame(colors_frame)
            row.pack(
                fill="x",
                pady=2
            )

            tk.Label(
                row,
                text=f"Color {index + 1}",
                width=10,
                anchor="w"
            ).pack(
                side="left"
            )

            color_var = tk.StringVar(
                value=color
            )

            def update_color(
                value,
                color_index=index,
                color_button=None
            ):
                value = value.strip().lower()
                colors[color_index] = value

                if (
                    len(value) == 7
                    and value.startswith("#")
                    and all(
                        character in "0123456789abcdef"
                        for character in value[1:]
                    )
                ):
                    color_button.config(
                        bg=value
                    )

            color_button = tk.Button(
                row,
                width=8,
                bg=color_var.get(),
                command=lambda color_index=index:
                    choose_editor_color(color_index)
            )

            color_button.pack(
                side="left",
                padx=(5, 10)
            )

            color_label = tk.Label(
                row,
                textvariable=color_var,
                width=10,
                anchor="w"
            )

            color_label.pack(
                side="left",
                padx=(0, 5)
            )

            remove_button = tk.Button(
                row,
                text="Remove",
                command=lambda color_index=index:
                    remove_editor_color(color_index)
            )

            style_push_button(remove_button)

            remove_button.pack(
                side="left"
            )

    def choose_editor_color(index):
        color = colorchooser.askcolor(
            color=colors[index],
            title=f"Choose Color {index + 1}",
            parent=editor
        )

        if color[1]:
            colors[index] = color[1].lower()
            rebuild_colors()

    def remove_editor_color(index):
        if len(colors) <= 1:
            tk.messagebox.showwarning(
                "Palette",
                "A palette must contain at least 1 color.",
                parent=editor
            )
            return

        del colors[index]
        rebuild_colors()

    def add_editor_color():
        if len(colors) >= 10:
            tk.messagebox.showwarning(
                "Palette",
                "A palette can contain at most 10 colors.",
                parent=editor
            )
            return

        colors.append("#ffffff")
        rebuild_colors()

    def save_editor():
        palette_name = name_var.get().strip()

        if not palette_name:
            tk.messagebox.showwarning(
                "Palette",
                "Enter a palette name.",
                parent=editor
            )
            return

        if not 1 <= len(colors) <= 10:
            tk.messagebox.showwarning(
                "Palette",
                "A palette must contain 1 to 10 colors.",
                parent=editor
            )
            return

        for index, color in enumerate(colors):
            color = color.strip().lower()

            if not (
                isinstance(color, str)
                and len(color) == 7
                and color.startswith("#")
                and all(
                    character in "0123456789abcdef"
                    for character in color[1:].lower()
                )
            ):
                tk.messagebox.showwarning(
                    "Palette",
                    f"Color {index + 1} must be in #RRGGBB format.",
                    parent=editor
                )
                return

            colors[index] = color

        if not editing and palette_name in get_palette_names():
            tk.messagebox.showwarning(
                "Palette",
                f"A palette named '{palette_name}' already exists.",
                parent=editor
            )
            return

        if editing and palette_name != name:
            if palette_name in get_palette_names():
                tk.messagebox.showwarning(
                    "Palette",
                    f"A palette named '{palette_name}' already exists.",
                    parent=editor
                )
                return

        try:
            save_palette(
                palette_name,
                colors,
                interpolation_var.get()
            )
        except ValueError as error:
            tk.messagebox.showerror(
                "Palette",
                str(error),
                parent=editor
            )
            return

        if editing and palette_name != name:
            remove_palette_file(name)

        if on_saved is not None:
            on_saved(palette_name)

        editor.destroy()

    rebuild_colors()

    add_color_button = tk.Button(
        main_frame,
        text="Add Color",
        command=add_editor_color
    )

    style_push_button(add_color_button)

    add_color_button.pack(
        anchor="w",
        pady=(10, 10)
    )

    tk.Label(
        main_frame,
        text="Interpolation",
    ).pack(
        anchor="w"
    )

    interpolation_frame = tk.Frame(main_frame)

    interpolation_frame.pack(
        anchor="w",
        pady=(4, 10)
    )

    interpolation_width = 105

    interpolation_canvas = tk.Canvas(
        interpolation_frame,
        width=interpolation_width,
        height=24,
        highlightthickness=0,
        bd=0
    )

    interpolation_canvas.pack()

    interpolation_modes = (
        "rgb",
        "hsv",
        "hsl"
    )

    def draw_interpolation_toggle():
        interpolation_canvas.delete("all")

        width = interpolation_width
        height = 24
        segment_width = width / 3

        interpolation_canvas.create_rectangle(
            0,
            0,
            width,
            height,
            outline="",
            fill="#d9d9d9"
        )

        selected = interpolation_modes.index(
            interpolation_var.get()
        )

        interpolation_canvas.create_rectangle(
            selected * segment_width,
            0,
            (selected + 1) * segment_width,
            height,
            outline="",
            fill="#4a4a4a"
        )

        for index, mode in enumerate(interpolation_modes):
            interpolation_canvas.create_text(
                index * segment_width + segment_width / 2,
                height / 2,
                text=mode.upper(),
                font=("DejaVu Sans", 7 if load_ui_scale_name() == "Very Small" else 9),
                fill=(
                    "white"
                    if index == selected
                    else "black"
                )
            )

    def select_interpolation(event):
        segment_width = interpolation_width / 3
        index = int(event.x / segment_width)

        if index < 0:
            index = 0
        elif index > 2:
            index = 2

        interpolation_var.set(
            interpolation_modes[index]
        )

        draw_interpolation_toggle()

    interpolation_canvas.bind(
        "<Button-1>",
        select_interpolation
    )

    draw_interpolation_toggle()

    button_frame = tk.Frame(main_frame)
    button_frame.pack(
        fill="x"
    )

    save_button = tk.Button(
        button_frame,
        text="Save",
        command=save_editor
    )

    style_push_button(save_button)

    save_button.pack(
        side="left",
        expand=True,
        fill="x",
        padx=(0, 5)
    )


    cancel_button = tk.Button(
        button_frame,
        text="Cancel",
        command=editor.destroy
    )

    style_push_button(cancel_button)

    cancel_button.pack(
        side="left",
        expand=True,
        fill="x",
        padx=(5, 0)
    )

    name_entry.focus_set()
