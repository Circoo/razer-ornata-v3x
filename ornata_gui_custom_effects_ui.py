import json
import os
import tkinter as tk
from tkinter import colorchooser, messagebox, ttk

from ornata_gui_theme import BASE_HEIGHT, MAIN_BASE_WIDTH, SegmentedBar, create_button_row, create_right_checkbox, create_section_frame, create_segmented_section, create_toggle_bar, create_warning_label, get_toggle_bar_font, pack_section_control, pack_section_frame, setup_uniform_window, style_labelframe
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

from ornata_gui_utils import _is_low_res_display, _style_and_scale_popup_editor, _pick_ui_font_family, apply_dynamic_scale_factor, apply_ui_scale_fonts, attach_dockable_window, bind_proportional_resize, get_scaled_window_size, load_ui_scale_name, style_push_button


BUILTIN_PALETTES = {
    "Chaos", "Crimson Fire", "Cyberpunk", "Cyberpunk Neon", "Cyberpunk Neon Circuit",
    "Deep Blue Neon", "Electric Purple", "Emerald Pulse", "Golden Pulse",
    "HSL Spectrum", "HSV Spectrum", "RGB Mixer", "RGB Spectrum",
    "Razer Blue", "Razer Green", "Razer Red", "Sunrise",
}

BUILTIN_WOW_THEMES = {
    "Arcane Mage", "Druid Restoration", "Fire Mage", "Frost Mage",
    "Glitter Paladin", "Hunter Beast Mastery", "Rogue Classic",
    "Rogue Modern", "Warrior",
}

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

    from ornata_gui_drawers import toggle_slide_drawer
    ce_btn = getattr(root, "_layout_refs", {}).get("custom_effects_button")
    def _build_ce_drawer(host_frame, close_cb):
        global custom_effects_window
        window = host_frame
        window.master = root
        custom_effects_window = window


        _is_compact_ce = (load_ui_scale_name() == "Very Small")
        frame = tk.Frame(
            window,
            padx=(8 if _is_compact_ce else 14),
            pady=0
        )

        window._ce_main_frame = frame
        frame.pack(
            fill="both",
            expand=True
        )

        effect_frame = create_section_frame(frame, "Effect")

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

        pack_section_control(effect_combo)
        from ornata_gui_presets import bind_preset_combobox
        def _is_custom_effect_item(item):
            g = generator_var.get()
            if g == "Palette":
                return item not in BUILTIN_PALETTES
            if g == "Wow":
                return item not in BUILTIN_WOW_THEMES
            return True
        bind_preset_combobox(effect_combo, _is_custom_effect_item)
        effect_custom_only_var = tk.BooleanVar(value=bool(saved_custom_effects.get("palette_custom_only", False)))
        effect_custom_only_row, effect_custom_only_chk, effect_custom_only_lbl = create_right_checkbox(
            effect_frame,
            "Show only added",
            effect_custom_only_var,
        )
        effect_custom_only_row.pack_forget()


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

        generator_frame = create_section_frame(frame, "Generator")

        palette_custom_only_var = tk.BooleanVar(value=bool(saved_custom_effects.get("palette_custom_only", False)))
        wow_custom_only_var = tk.BooleanVar(value=bool(saved_custom_effects.get("wow_custom_only", False)))

        def _on_custom_only_toggled():
            val = bool(effect_custom_only_var.get())
            if generator_var.get() == "Palette":
                palette_custom_only_var.set(val)
            elif generator_var.get() == "Wow":
                wow_custom_only_var.set(val)
            saved_custom_effects["palette_custom_only"] = bool(palette_custom_only_var.get())
            saved_custom_effects["wow_custom_only"] = bool(wow_custom_only_var.get())
            save_custom_effects_state(saved_custom_effects)
        if getattr(root, "_gui_skin_mode", "No Skin") == "WoW Theme":
            from ornata_gui_skin import apply_gui_skin
            apply_gui_skin(root, "WoW Theme")
            update_effect_list()
            effect_changed()

        effect_custom_only_chk.configure(command=_on_custom_only_toggled)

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
                from ornata_gui_presets import sort_custom_first
                all_pals = sort_custom_first(get_palette_names(), lambda n: n not in BUILTIN_PALETTES)
                if palette_custom_only_var.get():
                    custom_pals = [n for n in all_pals if n not in BUILTIN_PALETTES]
                    values = custom_pals if custom_pals else all_pals
                else:
                    values = all_pals

            elif generator == "Signal":
                values = [
                    name
                    for name, definition in EFFECTS.items()
                    if definition["type"] == "signal"
                ]

            elif generator == "Wow":
                from ornata_gui_presets import sort_custom_first
                all_wows = sort_custom_first(get_wow_theme_names(), lambda n: n not in BUILTIN_WOW_THEMES)
                if wow_custom_only_var.get():
                    custom_wows = [n for n in all_wows if n not in BUILTIN_WOW_THEMES]
                    values = custom_wows if custom_wows else all_wows
                else:
                    values = all_wows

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

        generator_canvas = create_toggle_bar(generator_frame)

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
                    font=get_toggle_bar_font(window),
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
            apply_dynamic_scale_factor(window, 0.68 if load_ui_scale_name() == "Very Small" else getattr(window.master, "_font_scale_mult", 1.0))
            if _chosen_gen in ("Procedural", "Palette", "Wow") and effect_var.get():
                set_target_effect(_chosen_gen, effect_var.get())
            build_settings()
            apply_current_effect()
            save_current_settings()
            status_var.set(f"Generator: {_chosen_gen}")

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

        from ornata_gui_ui import attach_section_guide
        _gen_sections = [
            (
                "Procedural",
                "- 21 built-in C++ animated themes (Aurora, Rainbow, Cyberpunk, etc.) driven by the helper wave engine.",
            ),
            (
                "Palette",
                "- Multi-stop custom color gradients (RGB, HSV, or HSL interpolation) stored in palettes/*.json.",
            ),
            (
                "Signal",
                "- Interactive & reactive modes: Typing (keystroke hue pulse), Morse Code (text flasher), and Audio Reactive (live sound meter).",
            ),
            (
                "Wow",
                "- World of Warcraft class and specialization themes (wow-themes/*.json) with combat/accent flashes.",
            ),
        ]
        window.after(10, lambda: attach_section_guide(generator_frame, window, "Generators", "Custom Effect Generators", _gen_sections))

        settings_frame = tk.Frame(frame)

        settings_frame._is_labelwidget = True
        settings_frame.pack(
            fill="x",
            pady=0
        )

        info_frame = create_section_frame(frame, "Generator information")

        wow_theme_button_frame = create_section_frame(frame, "WoW Theme Guide")
        wow_theme_button_frame.pack_forget()

        def wow_theme_saved(name):
            _keep_speed = speed_var.get()
            update_effect_list()
            apply_dynamic_scale_factor(window, 0.68 if load_ui_scale_name() == "Very Small" else getattr(window.master, "_font_scale_mult", 1.0))
            effect_var.set(name)
            build_settings()
            if _keep_speed:
                speed_var.set(_keep_speed)
                build_settings()
            save_current_settings()
            apply_current_effect()

        def wow_theme_removed():
            stop_selected_effect()
            update_effect_list()
            apply_dynamic_scale_factor(window, 0.68 if load_ui_scale_name() == "Very Small" else getattr(window.master, "_font_scale_mult", 1.0))

        def add_wow_theme():
            for child in wow_theme_button_frame.winfo_children():
                child.pack_forget()

            create_wrap = tk.Frame(wow_theme_button_frame)
            create_wrap.pack(fill="x")
            tk.Label(create_wrap, text="New theme name:", anchor="w").pack(fill="x", pady=(0, 4))
            new_wow_var = tk.StringVar()
            new_wow_entry = tk.Entry(create_wrap, textvariable=new_wow_var, bg="white")
            new_wow_entry._allow_lowercase = True
            new_wow_entry.pack(fill="x", pady=(0, 6))

            btn_row = tk.Frame(create_wrap)
            btn_row.pack(fill="x")

            def _restore_wow_buttons(_ev=None):
                try:
                    create_wrap.destroy()
                except Exception:
                    pass
                add_wow_theme_button.pack(side="left", expand=True, fill="x", padx=(0, 2))
                edit_wow_theme_button.pack(side="left", expand=True, fill="x", padx=(2, 2))
                remove_wow_theme_button.pack(side="left", expand=True, fill="x", padx=(2, 0))

            def _commit_new_wow(_ev=None):
                val = new_wow_var.get().strip()
                if not val:
                    from ornata_gui_status import set_status
                    set_status("Enter a WoW theme name.", root, force=True)
                    return
                from ornata_gui_wow_themes import get_wow_theme_names, save_wow_theme
                if val in get_wow_theme_names():
                    from ornata_gui_status import set_status
                    set_status(f"WoW theme '{val}' already exists.", root, force=True)
                    return
                from ornata_gui_wow_themes_ui import DEFAULT_COLORS
                if not save_wow_theme(val, dict(DEFAULT_COLORS)):
                    from ornata_gui_status import set_status
                    set_status(f"Unable to create WoW theme '{val}'.", root, force=True)
                    return
                _restore_wow_buttons()
                wow_theme_saved(val)
                open_edit_theme_dialog(window, val, on_saved=wow_theme_saved)

            ok_b = tk.Button(btn_row, text="Create", command=_commit_new_wow)
            style_push_button(ok_b)
            ok_b.pack(side="left", fill="x", expand=True, padx=(0, 4))
            can_b = tk.Button(btn_row, text="Cancel", command=_restore_wow_buttons)
            style_push_button(can_b)
            can_b.pack(side="left", fill="x", expand=True)

            new_wow_entry.bind("<Return>", _commit_new_wow)
            new_wow_entry.bind("<Escape>", _restore_wow_buttons)
            new_wow_entry.focus_set()

        def edit_wow_theme():
            open_edit_theme_dialog(
                window,
                effect_var.get(),
                on_saved=wow_theme_saved
            )

        def remove_wow_theme():
            theme_name = effect_var.get()
            if not theme_name or theme_name in BUILTIN_WOW_THEMES:
                return
            for child in wow_theme_button_frame.winfo_children():
                child.pack_forget()
            confirm_wrap = tk.Frame(wow_theme_button_frame)
            confirm_wrap.pack(fill="x")

            def _restore_wow_btns():
                try:
                    confirm_wrap.destroy()
                except Exception:
                    pass
                add_wow_theme_button.pack(side="left", expand=True, fill="x", padx=(0, 2))
                edit_wow_theme_button.pack(side="left", expand=True, fill="x", padx=(2, 2))
                remove_wow_theme_button.pack(side="left", expand=True, fill="x", padx=(2, 0))

            def _confirm_wow_del():
                _restore_wow_btns()
                from ornata_gui_wow_themes import remove_wow_theme as _rem_wow_file
                if not _rem_wow_file(theme_name):
                    from ornata_gui_status import set_status
                    set_status(f"Error: Unable to remove WoW theme '{theme_name}'.", root, force=True)
                    return
                wow_theme_removed()
                from ornata_gui_status import set_status
                set_status(f"Removed WoW theme: {theme_name}", root, force=True)

            yes_b = tk.Button(confirm_wrap, text="Yes", width=5, command=_confirm_wow_del)
            style_push_button(yes_b)
            yes_b.pack(side="left", padx=(0, 8))
            no_b = tk.Button(confirm_wrap, text="No", width=5, command=_restore_wow_btns)
            style_push_button(no_b)
            no_b.pack(side="right", padx=(8, 0))
            tk.Label(confirm_wrap, text=f"Delete '{theme_name}'?", anchor="center").pack(side="left", fill="x", expand=True)

        palette_button_frame = create_section_frame(frame, "Palette Guide")
        palette_button_frame.pack_forget()
        window._ce_upper_frames = [effect_frame, generator_frame, settings_frame, wow_theme_button_frame, palette_button_frame]

        def palette_saved(name):
            _keep_speed = speed_var.get()
            effect_var.set(name)
            update_effect_list()
            effect_var.set(name)
            remove_palette_button.config(state="normal" if (name and name not in BUILTIN_PALETTES) else "disabled")
            edit_palette_button.config(state="normal" if name else "disabled")
            apply_dynamic_scale_factor(window, 0.68 if load_ui_scale_name() == "Very Small" else getattr(window.master, "_font_scale_mult", 1.0))
            build_settings()
            if _keep_speed:
                speed_var.set(_keep_speed)
                build_settings()
            save_current_settings()
            apply_current_effect()

        def add_palette():
            for child in palette_button_frame.winfo_children():
                child.pack_forget()

            create_wrap = tk.Frame(palette_button_frame)
            create_wrap.pack(fill="x")
            tk.Label(create_wrap, text="New palette name:", anchor="w").pack(fill="x", pady=(0, 4))
            new_pal_var = tk.StringVar()
            new_pal_entry = tk.Entry(create_wrap, textvariable=new_pal_var, bg="white")
            new_pal_entry._allow_lowercase = True
            new_pal_entry.pack(fill="x", pady=(0, 6))

            btn_row = tk.Frame(create_wrap)
            btn_row.pack(fill="x")

            def _restore_pal_buttons(_ev=None):
                try:
                    create_wrap.destroy()
                except Exception:
                    pass
                add_palette_button.pack(side="left", expand=True, fill="x", padx=(0, 2))
                edit_palette_button.pack(side="left", expand=True, fill="x", padx=(2, 2))
                remove_palette_button.pack(side="left", expand=True, fill="x", padx=(2, 0))

            def _commit_new_pal(_ev=None):
                val = new_pal_var.get().strip()
                if not val:
                    from ornata_gui_status import set_status
                    set_status("Enter a palette name.", root, force=True)
                    return
                if val in get_palette_names():
                    from ornata_gui_status import set_status
                    set_status(f"Palette '{val}' already exists.", root, force=True)
                    return
                try:
                    save_palette(val, ["#ffffff"], "rgb")
                except ValueError as err:
                    from ornata_gui_status import set_status
                    set_status(str(err), root, force=True)
                    return
                _restore_pal_buttons()
                palette_saved(val)
                open_palette_editor(window, val, on_saved=palette_saved)

            ok_b = tk.Button(btn_row, text="Create", command=_commit_new_pal)
            style_push_button(ok_b)
            ok_b.pack(side="left", fill="x", expand=True, padx=(0, 4))
            can_b = tk.Button(btn_row, text="Cancel", command=_restore_pal_buttons)
            style_push_button(can_b)
            can_b.pack(side="left", fill="x", expand=True)

            new_pal_entry.bind("<Return>", _commit_new_pal)
            new_pal_entry.bind("<Escape>", _restore_pal_buttons)
            new_pal_entry.focus_set()

        def edit_palette():
            open_palette_editor(
                window,
                effect_var.get(),
                on_saved=palette_saved
            )

        def remove_palette():
            palette_name = effect_var.get()
            if not palette_name or palette_name in BUILTIN_PALETTES:
                return

            for child in palette_button_frame.winfo_children():
                child.pack_forget()

            confirm_wrap = tk.Frame(palette_button_frame)
            confirm_wrap.pack(fill="x")

            def _restore_pal_btns():
                try:
                    confirm_wrap.destroy()
                except Exception:
                    pass
                add_palette_button.pack(side="left", expand=True, fill="x", padx=(0, 2))
                edit_palette_button.pack(side="left", expand=True, fill="x", padx=(2, 2))
                remove_palette_button.pack(side="left", expand=True, fill="x", padx=(2, 0))

            def _confirm_del():
                _restore_pal_btns()
                stop_selected_effect()
                if not remove_palette_file(palette_name):
                    from ornata_gui_status import set_status
                    set_status(f"Error: Unable to remove palette '{palette_name}'.", root, force=True)
                    return
                update_effect_list()
                apply_dynamic_scale_factor(window, 0.68 if load_ui_scale_name() == "Very Small" else getattr(window.master, "_font_scale_mult", 1.0))
                from ornata_gui_status import set_status
                set_status(f"Removed palette: {palette_name}", root, force=True)

            yes_b = tk.Button(confirm_wrap, text="Yes", width=5, command=_confirm_del)
            style_push_button(yes_b)
            yes_b.pack(side="left", padx=(0, 8))
            no_b = tk.Button(confirm_wrap, text="No", width=5, command=_restore_pal_btns)
            style_push_button(no_b)
            no_b.pack(side="right", padx=(8, 0))
            tk.Label(confirm_wrap, text=f"Delete '{palette_name}'?", anchor="center").pack(side="left", fill="x", expand=True)

        from ornata_gui_theme import populate_button_row
        _wt_btns = populate_button_row(wow_theme_button_frame, [
            ("add", "Add Theme", add_wow_theme),
            ("edit", "Edit Theme", edit_wow_theme),
            ("remove", "Remove Theme", remove_wow_theme, "disabled"),
        ])
        add_wow_theme_button, edit_wow_theme_button, remove_wow_theme_button = _wt_btns["add"], _wt_btns["edit"], _wt_btns["remove"]

        _pal_btns = populate_button_row(palette_button_frame, [
            ("add", "Add Palette", add_palette),
            ("edit", "Edit Palette", edit_palette),
            ("remove", "Remove Palette", remove_palette, "disabled"),
        ])
        add_palette_button, edit_palette_button, remove_palette_button = _pal_btns["add"], _pal_btns["edit"], _pal_btns["remove"]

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
                text="Color"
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
            speed_frame = create_section_frame(settings_frame, "Speed")
            from ornata_gui_ui import attach_section_guide
            attach_section_guide(speed_frame, window, "Speed", "Theme, Audio & Signal Speeds", [
                ("Theme Speed (Procedural / Palette / Wow)", "- Very Slow: 150 ms | Slow: 120 ms | Normal: 100 ms | Fast: 75 ms | Very Fast: 60 ms (~16.7 FPS).\n- Controls how fast the animation wave advances across the keyboard."),
                ("Audio Sampling Speed (Audio Reactive)", "- Very Slow: 65 ms | Slow: 50 ms | Normal: 38 ms | Fast: 28 ms | Very Fast: 20 ms (50 Hz).\n- Controls audio polling rate and how fast brightness attacks and decays on beats."),
                ("Signal Speed (Typing & Morse Code)", "- Scales keystroke flash hold/decay duration (Typing) and dot/dash pulse length (Morse Code)."),
            ])

            speed_canvas = create_toggle_bar(speed_frame)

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
                        font=get_toggle_bar_font(window),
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
                status_var.set(f"Speed: {speed_var.get()}")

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
                text="Morse Speed"
            )

            pack_section_frame(speed_frame)

            speed_canvas = create_toggle_bar(speed_frame)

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
                        font=get_toggle_bar_font(window),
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

                morse_speed_var.set(
                    speed_modes[index]
                )

                draw_morse_speed()
                build_generator_info()
                if auto_apply_var.get():
                    apply_selected_effect()
                    status_var.set(f"Speed: {speed_modes[index]}")
                else:
                    stop_effect()
                    status_var.set(f"Speed: {speed_modes[index]} ? click Start")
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

            _morse_warn = create_warning_label(
                settings_frame,
                wraplength=max(220, int(window.winfo_width() - 44) if window.winfo_width() > 100 else 330),
                anchor="w",
                padx=4,
                pady=(0, 6),
            )
            settings_frame.bind("<Configure>", lambda e, l=_morse_warn: l.configure(wraplength=max(200, e.width - 12)), add="+")

        def build_typing_mode_control():
            mode_frame = tk.LabelFrame(
                settings_frame,
                text="Mode"
            )

            style_labelframe(mode_frame)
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
            from ornata_gui_ui import attach_section_guide
            attach_section_guide(mode_canvas.master, window, "Typing Hue Mode", "Typing Hue Shift Modes", [
                ("Keystroke Hue Reactions", "- Hue -60? / -30?: Shifts your base color backward on the color wheel on each keypress before returning smoothly to rest.\n- Hue +30? / +60?: Shifts your base color forward on the color wheel on each keypress while scaling with your Brightness slider."),
            ])

            mode_options = (
                "Hue -60°",
                "Hue -30°",
                "Hue +30°",
                "Hue +60°"
            )

            mode_values = {
                "Hue -60°": "Hue Shift -60°",
                "Hue -30°": "Hue Shift -30°",
                "Hue +30°": "Hue Shift +30°",
                "Hue +60°": "Hue Shift +60°",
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
                        font=get_toggle_bar_font(window)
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
                text="Message"
            )

            style_labelframe(message_frame)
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
            _am_sec, _ = create_segmented_section(
                settings_frame,
                "Audio Mode",
                ("Chroma Wave", "Effect Pulse", "VU Meter", "Beat Flash"),
                variable=audio_mode_var,
                command=lambda _m: (build_generator_info(), save_current_settings(), apply_current_effect() if auto_apply_var.get() else None, status_var.set(f"Audio Mode: {_m}"))
            )
            from ornata_gui_ui import attach_section_guide
            attach_section_guide(_am_sec, window, "Audio Mode", "Audio Reactive Modes", [
                ("Real-Time Audio Modes", "- Chroma Wave: Flows smoothly across hues driven by audio energy.\n- Effect Pulse: Pulses brightness of your last Procedural or Palette theme, or runs a steady WoW class wave where only Accent 1 & Accent 2 flash on game audio peaks.\n- VU Meter: Maps live output volume directly to color intensity.\n- Beat Flash: Triggers sharp high-contrast pulses on bass and beat peaks."),
                ("Gaming with WoW Themes + Audio", "1. Select Generator -> Wow and choose your class/spec theme (e.g. Warrior, Frost Mage, Rogue Modern).\n2. Optional: Click Edit... to adjust Accent 1 / Accent 2 flash durations (ms) and Interpolation Smoothness.\n3. Switch Generator -> Signal, Effect -> Audio Reactive, Audio Mode -> Effect Pulse.\n4. Set Sensitivity around 55%-70% so your base class colors stay steady while heavy combat/ability sounds pop Accent 1 & Accent 2."),
            ])

        def build_audio_sensitivity_control():
            sf = create_section_frame(settings_frame, "Sensitivity")
            from ornata_gui_ui import attach_section_guide
            attach_section_guide(sf, window, "Sensitivity", "Audio Sensitivity (30% - 250%)", [
                ("Input Gain Scaling", "- Below 100%: Tames loud music or games so peaks do not saturate.\n- 100%: Direct unscaled system audio level.\n- Above 100% (up to 250%): Boosts quiet desktop audio or low-volume streams."),
                ("WoW Accent Trigger Frequency", "- In Effect Pulse with a WoW theme, Sensitivity also controls how often Accent 1 & Accent 2 flash.\n- 55% - 70%: Keeps WoW accents reserved for heavy combat/spell peaks.\n- 100%+: Triggers accent flashes more frequently on medium audio hits."),
            ])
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

            _warn_lbl = create_warning_label(
                settings_frame,
                wraplength=max(220, int(window.winfo_width() - 44) if window.winfo_width() > 100 else 330),
                anchor="w",
                padx=4,
                pady=(0, 6),
            )
            settings_frame.bind("<Configure>", lambda e, l=_warn_lbl: l.configure(wraplength=max(200, e.width - 12)), add="+")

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
            update_wow_theme_buttons()

            apply_dynamic_scale_factor(settings_frame, 0.68 if load_ui_scale_name() == "Very Small" else getattr(window.master, "_font_scale_mult", 1.0))

        def update_wow_theme_buttons():
            add_wow_theme_button.pack_forget()
            edit_wow_theme_button.pack_forget()
            remove_wow_theme_button.pack_forget()
            add_palette_button.pack_forget()
            edit_palette_button.pack_forget()
            remove_palette_button.pack_forget()
            wow_theme_button_frame.pack_forget()
            palette_button_frame.pack_forget()
            from ornata_gui_presets import style_preset_widget
            _cur_eff_name = effect_var.get()
            if generator_var.get() == "Palette":
                style_preset_widget(effect_combo, bool(_cur_eff_name and _cur_eff_name not in BUILTIN_PALETTES))
            elif generator_var.get() == "Wow":
                style_preset_widget(effect_combo, bool(_cur_eff_name and _cur_eff_name not in BUILTIN_WOW_THEMES))
            else:
                style_preset_widget(effect_combo, True)
            if generator_var.get() == "Palette":
                effect_custom_only_lbl.config(text="Show only added palettes")
                effect_custom_only_var.set(bool(palette_custom_only_var.get()))
                effect_custom_only_row.pack(anchor="e", pady=(4, 0))
            elif generator_var.get() == "Wow":
                effect_custom_only_lbl.config(text="Show only added themes")
                effect_custom_only_var.set(bool(wow_custom_only_var.get()))
                effect_custom_only_row.pack(anchor="e", pady=(4, 0))
            else:
                effect_custom_only_row.pack_forget()

            if generator_var.get() == "Wow":
                wow_theme_button_frame.pack(
                    fill="x",
                    before=info_frame,
                    pady=(0, 3 if _is_compact_ce else 8)
                )
                add_wow_theme_button.configure(width=0, padx=2)
                add_wow_theme_button.pack(
                    side="left",
                    expand=True,
                    fill="x",
                    padx=(0, 5)
                )

                edit_wow_theme_button.configure(width=0, padx=2)
                edit_wow_theme_button.pack(
                    side="left",
                    expand=True,
                    fill="x",
                    padx=5
                )

                remove_wow_theme_button.configure(width=0, padx=2)
                remove_wow_theme_button.pack(
                    side="left",
                    expand=True,
                    fill="x",
                    padx=(5, 0)
                )
                if not getattr(wow_theme_button_frame, "_has_info_link", False):
                    wow_theme_button_frame._has_info_link = True
                    from ornata_gui_ui import attach_section_guide
                    attach_section_guide(wow_theme_button_frame, window, "WoW Theme Manager", "Manage WoW Themes", [
                        ("Add / Edit / Remove WoW Themes", "- Add: Create a new class or spec theme with base color, accent color, and flash speed.\n- Edit: Modify colors, flash frequency, or name of the currently selected WoW theme.\n- Remove: Delete custom JSON theme files from wow-themes/."),
                    ])

                edit_wow_theme_button.config(
                    state="normal"
                    if effect_var.get()
                    else "disabled"
                )



                _cur_wt = effect_var.get()
                remove_wow_theme_button.config(
                    state="normal"
                    if (_cur_wt and _cur_wt not in BUILTIN_WOW_THEMES)
                    else "disabled"
                )

            elif generator_var.get() == "Palette":
                palette_button_frame.pack(
                    fill="x",
                    before=info_frame,
                    pady=(0, 3 if _is_compact_ce else 8)
                )
                add_palette_button.configure(width=0, padx=2)
                add_palette_button.pack(
                    side="left",
                    expand=True,
                    fill="x",
                    padx=(0, 5)
                )

                edit_palette_button.configure(width=0, padx=2)
                edit_palette_button.pack(
                    side="left",
                    expand=True,
                    fill="x",
                    padx=5
                )

                remove_palette_button.configure(width=0, padx=2)
                remove_palette_button.pack(
                    side="left",
                    expand=True,
                    fill="x",
                    padx=(5, 0)
                )
                if not getattr(palette_button_frame, "_has_info_link", False):
                    palette_button_frame._has_info_link = True
                    from ornata_gui_ui import attach_section_guide
                    attach_section_guide(palette_button_frame, window, "Palette Manager", "Manage Custom Palettes", [
                        ("Add / Edit / Remove Palettes", "- Add: Build a custom multi-stop gradient with RGB, HSV, or HSL interpolation.\n- Edit: Reorder color stops, tweak hex values, or change interpolation mode.\n- Remove: Delete custom JSON palette files from palettes/."),
                    ])

                edit_palette_button.config(
                    state="normal"
                    if effect_var.get()
                    else "disabled"
                )



                _cur_pal = effect_var.get()
                remove_palette_button.config(
                    state="normal"
                    if (_cur_pal and _cur_pal not in BUILTIN_PALETTES)
                    else "disabled"
                )

        def build_generator_info():
            def _render():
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

                generator = definition["type"].replace("procedural", "Procedural")
                generator = generator.replace("palette", "Palette")
                generator = generator.replace("wow-theme", "Wow").replace("signal", "Signal")

                tk.Label(
                    info_frame,
                    text=f"Generator: {generator} - {effect}",
                    anchor="w"
                ).pack(fill="x")

                if effect == "Audio Reactive":
                    tk.Label(info_frame, text=f"Mode: {audio_mode_var.get()}", anchor="w").pack(fill="x")
                    if audio_mode_var.get() == "Effect Pulse":
                        t_gen, t_eff = get_last_target_effect()
                        tk.Label(info_frame, text=f"Target Effect: {t_eff} ({t_gen})", anchor="w").pack(fill="x")
                    _audio_ms = {"Very Slow": "45ms", "Slow": "32ms", "Normal": "22ms", "Fast": "16ms", "Very Fast": "12ms"}.get(speed_var.get(), "22ms")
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

            _render()
            _t = "Very Small" if load_ui_scale_name() == "Very Small" else "Normal"
            apply_ui_scale_fonts(info_frame, _t)
            apply_dynamic_scale_factor(info_frame, 0.68 if _t == "Very Small" else getattr(window.master, "_normal_scale_mult", 1.00))

        auto_apply_var = tk.BooleanVar(
            value=bool(saved_custom_effects.get("auto_apply", False))
        )

        def apply_selected_effect(explicit_start=False):
            _preview_cb = getattr(window, "_ce_preview_apply", None)
            if explicit_start and callable(_preview_cb):
                _preview_cb()
                return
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

            status_var.set(f"Started: {effect}" if explicit_start else message)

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
                status_var.set(f"Speed: {speed_var.get()}")
                if success and on_effect_applied is not None:
                    on_effect_applied(f"Typing ({speed_var.get()}, {typing_mode_var.get()})")
                save_current_settings()
                return

            if effect_var.get() == "Audio Reactive":
                update_audio_speed(speed_var.get())
                status_var.set(f"Speed: {speed_var.get()}")
                if on_effect_applied is not None:
                    on_effect_applied(f"Audio Reactive ({speed_var.get()}, {audio_mode_var.get()})")
                save_current_settings()
                return

            apply_current_effect()
            save_current_settings()
            status_var.set(f"Speed: {speed_var.get()}")

        def _refresh_typing_or_morse_color():
            if not auto_apply_var.get():
                return
            if effect_var.get() == "Audio Reactive":
                update_audio_color(get_main_color())
            elif effect_var.get() in ("Typing", "Morse Code"):
                apply_current_effect()

        typing_color_refresh = _refresh_typing_or_morse_color

        def stop_selected_effect():
            success, message = stop_effect()
            if on_effect_applied is not None:
                on_effect_applied("")
            status_var.set("Stopped" if success else message)

        def on_auto_apply_toggled():
            if auto_apply_var.get():
                _preview_cb = getattr(window, "_ce_preview_apply", None)
                if callable(_preview_cb):
                    _preview_cb()
                else:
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
            import time
            from ornata_gui_status import set_status
            set_status(f"Selected: {effect}", root, force=True)
            root._status_lock_until = time.monotonic() + 0.35

        effect_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: effect_changed()
        )

        from ornata_gui_ui import create_window_footer
        playback_sep, button_frame, _ss_btns, status_row = create_window_footer(
            frame,
            [("start", "Start"), ("stop", "Stop")],
            padx=0,
        )

        if callable(getattr(root, "update_status", None)):
            status_var.trace_add("write", lambda *_a: root.update_status(status_var.get()))

        _aa_sections = [
            (
                "Auto-Apply Custom Effects",
                "- When checked, starts the active effect immediately and updates live as you change theme, palette, speed, or mode.\n"
                "- Uncheck to stop the active custom effect while editing settings.",
            ),
        ]
        _aa_row, auto_apply_check, _ = create_right_checkbox(
            status_row,
            "Auto-Apply",
            auto_apply_var,
            command=on_auto_apply_toggled,
            info_sections=_aa_sections,
        )
        _aa_row.pack(side="right", anchor="s")
        window._ce_footer_anchor = playback_sep
        start_button, stop_button = _ss_btns["start"], _ss_btns["stop"]
        window._ce_start_button = start_button
        start_button.config(command=lambda: apply_selected_effect(explicit_start=True))
        stop_button.config(command=stop_selected_effect)
        window._ce_info_frame = info_frame
        window._ce_speed_var = speed_var
        window._ce_get_backlight = get_backlight_state
        window._ce_status_var = status_var
        window._ce_auto_apply_var = auto_apply_var
        update_effect_list()

        def _cleanup_ce():
            global custom_effects_window
            custom_effects_window = None

        update_effect_list()
        build_settings()
        from ornata_gui_skin import apply_gui_skin
        apply_gui_skin(root)
        window.after(120, apply_current_effect)
        return _cleanup_ce

    return toggle_slide_drawer(root, "left", _build_ce_drawer, MAIN_BASE_WIDTH, toggle_btn=ce_btn)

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

    from ornata_gui_windows import mount_inline_custom_editor
    editor = mount_inline_custom_editor(parent, "Edit Palette" if editing else "Add Palette")
    _is_inl_pal = (getattr(parent, "_ce_active_inline", None) is editor)

    name_var = tk.StringVar(
        value=name or ""
    )

    interpolation_var = tk.StringVar(
        value=interpolation
    )

    main_frame = tk.Frame(editor)
    main_frame.pack(
        fill="x" if _is_inl_pal else "both",
        expand=(not _is_inl_pal),
        padx=(0 if _is_inl_pal else 12),
        pady=(0 if _is_inl_pal else 12)
    )

    pal_name_box = create_section_frame(main_frame, "Palette Name")

    is_builtin_pal = bool(editing and name in BUILTIN_PALETTES)
    name_entry = tk.Entry(
        pal_name_box,
        textvariable=name_var,
        state=("disabled" if is_builtin_pal else "normal")
    )
    name_entry._allow_lowercase = True
    pack_section_control(name_entry)

    pal_colors_box = create_section_frame(main_frame, "Colors")
    from ornata_gui_ui import attach_section_guide
    attach_section_guide(pal_colors_box, editor, "Palette Colors", "Custom Palette Color Stops", [
        ("Gradient Color Stops (1 - 10)", "- Click any color swatch to choose an RGB color.\n- Use Add Color to append stops (up to 10) or Remove to delete a stop.\n- Colors cycle continuously in order from Color 1 through the final stop."),
    ])
    colors_frame = tk.Frame(pal_colors_box)
    colors_frame.pack(
        fill="x"
    )

    def rebuild_colors():
        for child in colors_frame.winfo_children():
            child.destroy()

        editor.after_idle(lambda e=editor: _style_and_scale_popup_editor(e) if e.winfo_exists() else None)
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
            if _is_inl_pal and getattr(parent, "_ce_auto_apply_var", None) and parent._ce_auto_apply_var.get() and callable(getattr(parent, "_ce_preview_apply", None)):
                parent._ce_preview_apply()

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
        if _is_inl_pal and getattr(parent, "_ce_auto_apply_var", None) and parent._ce_auto_apply_var.get() and callable(getattr(parent, "_ce_preview_apply", None)):
            parent._ce_preview_apply()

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
        if _is_inl_pal and getattr(parent, "_ce_auto_apply_var", None) and parent._ce_auto_apply_var.get() and callable(getattr(parent, "_ce_preview_apply", None)):
            parent._ce_preview_apply()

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

        editor.after_idle(lambda e=editor: _style_and_scale_popup_editor(e) if e.winfo_exists() else None)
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

        created_from_builtin = False
        if is_builtin_pal and palette_name == name:
            created_from_builtin = True
            palette_name = f"{name} (Custom)"
            idx = 2
            while palette_name in get_palette_names():
                palette_name = f"{name} (Custom {idx})"
                idx += 1

        try:
            save_palette(
                palette_name,
                colors,
                interpolation_var.get().lower()
            )
        except ValueError as error:
            tk.messagebox.showerror(
                "Palette",
                str(error),
                parent=editor
            )
            return

        if editing and palette_name != name and not is_builtin_pal:
            remove_palette_file(name)

        editor.destroy()

        if on_saved is not None:
            on_saved(palette_name)

        if created_from_builtin:
            open_palette_editor(parent, palette_name, on_saved=on_saved)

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

    interpolation_frame, _interp_bar = create_segmented_section(
        main_frame,
        "Interpolation",
        ("RGB", "HSV", "HSL"),
        variable=interpolation_var,
    )
    attach_section_guide(interpolation_frame, editor, "Palette Interpolation", "Color Interpolation Modes", [
        ("RGB vs. HSV vs. HSL", "- RGB: Blends Red, Green, and Blue channels directly in a straight line.\n- HSV: Sweeps around the color wheel through vivid intermediate hues.\n- HSL: Transitions smoothly while keeping perceived lightness balanced."),
    ])
    def _sync_interp_case(*_a):
        v = interpolation_var.get().lower()
        if v in ("rgb", "hsv", "hsl"):
            interpolation_var.set(v.upper())
    interpolation_var.trace_add("write", _sync_interp_case)
    _sync_interp_case()

    from ornata_gui_theme import create_dialog_buttons, create_toggle_bar
    def _preview_palette_draft():
        valid_cols = [c for c in colors if isinstance(c, str) and len(c) == 7 and c.startswith("#")]
        if not valid_cols:
            return
        try:
            from ornata_gui_custom_effects import PALETTES, apply_effect
            PALETTES["__preview__"] = {
                "colors": list(valid_cols),
                "interpolation": interpolation_var.get().lower(),
            }
            try:
                sp = parent._ce_speed_var.get() if hasattr(parent, "_ce_speed_var") else "Normal"
                bl = parent._ce_get_backlight() if hasattr(parent, "_ce_get_backlight") else True
                ok, msg = apply_effect("__preview__", "#ffffff", sp, "", bl, "Hue Shift +60?", "Palette")
                if hasattr(parent, "_ce_status_var"):
                    parent._ce_status_var.set("Previewing palette" if ok else msg)
            finally:
                PALETTES.pop("__preview__", None)
        except Exception:
            pass
    if _is_inl_pal:
        parent._ce_preview_apply = _preview_palette_draft
        interpolation_var.trace_add("write", lambda *_a: _preview_palette_draft() if getattr(parent, "_ce_auto_apply_var", None) and parent._ce_auto_apply_var.get() else None)
        editor.bind("<Destroy>", lambda _e: setattr(parent, "_ce_preview_apply", None) if parent.winfo_exists() else None, add="+")
    button_frame, _pal_btns = create_dialog_buttons(main_frame, save_editor, editor.destroy)
    save_button = _pal_btns["save"]
    cancel_button = _pal_btns["cancel"]
    if is_builtin_pal:
        save_button.config(text="Create Custom")

    name_entry.focus_set()

def clear_saved_custom_effect():
    pass

def restore_last_custom_effect_on_startup(on_effect_applied, get_main_color, get_backlight_state):
    saved_custom_effects = load_custom_effects_state()
    if not isinstance(saved_custom_effects, dict) or not saved_custom_effects:
        return False
    generator = saved_custom_effects.get("generator", "Procedural")
    effects_map = saved_custom_effects.get("effects", {})
    effect = effects_map.get(generator)
    if not effect:
        return False
    init_tgen = saved_custom_effects.get("last_target_generator")
    if init_tgen in ("Procedural", "Palette", "Wow") and effects_map.get(init_tgen):
        set_target_effect(init_tgen, effects_map[init_tgen])
    else:
        for g in ("Procedural", "Palette", "Wow"):
            if effects_map.get(g):
                set_target_effect(g, effects_map[g])
                break
    s = saved_custom_effects.get("settings", {}).get(effect, {})
    color = (
        get_main_color()
        if effect in ("Morse Code", "Typing", "Audio Reactive")
        else s.get("color", "#ffffff")
    )
    selected_speed = (
        s.get("morse_speed", "Normal")
        if effect == "Morse Code"
        else s.get("speed", "Normal")
    )
    typing_mode = s.get("typing_mode", "Hue Shift +60°")
    audio_mode = s.get("audio_mode", "Chroma Wave")
    audio_mode = {"Color Pulse": "Chroma Wave", "Spectrum Meter": "VU Meter"}.get(audio_mode, audio_mode)
    audio_sens = int(s.get("audio_sensitivity", 100))
    audio_turbo = bool(s.get("audio_turbo", False))
    message = s.get("message", "HELLO WORLD")
    success, _ = apply_effect(
        effect,
        color,
        selected_speed,
        message,
        get_backlight_state(),
        typing_mode,
        generator,
        audio_mode=audio_mode,
        audio_sensitivity=audio_sens,
        audio_turbo=audio_turbo,
    )
    if success and on_effect_applied is not None:
        if generator == "Wow":
            label = f"{effect} ({selected_speed})"
        elif effect == "Typing":
            label = f"Typing ({selected_speed}, {typing_mode})"
        elif effect == "Audio Reactive":
            label = f"Audio Reactive ({selected_speed}, {audio_mode})"
        elif effect == "Morse Code":
            msg = (message or "").strip() or "SOS"
            label = f"Morse Code ({selected_speed})|{msg}"
        else:
            label = f"{effect} ({selected_speed})"
        on_effect_applied(label)
    return bool(success)
