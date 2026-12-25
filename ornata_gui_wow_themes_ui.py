from ornata_gui_theme import create_warning_label, get_uniform_layout, pack_section_control, style_labelframe
from ornata_gui_utils import _style_and_scale_popup_editor
import tkinter as tk
from tkinter import colorchooser, messagebox

from ornata_gui_utils import style_push_button

from ornata_gui_wow_themes import (
    get_wow_theme,
    remove_wow_theme,
    save_wow_theme,
)


COLOR_ROLES = (
    "dark",
    "primary",
    "secondary",
    "accent1",
    "accent2",
)


DEFAULT_COLORS = {
    "dark": "#000000",
    "primary": "#404040",
    "secondary": "#808080",
    "accent1": "#C0C0C0",
    "accent2": "#FFFFFF",
}


ROLE_LABELS = {
    "dark": "Dark",
    "primary": "Primary",
    "secondary": "Secondary",
    "accent1": "Accent 1",
    "accent2": "Accent 2",
}


def open_add_theme_dialog(parent, on_saved=None):
    from ornata_gui_windows import mount_inline_custom_editor
    window = mount_inline_custom_editor(parent, "Add WoW Theme")
    _is_inl_w = (getattr(parent, "_ce_active_inline", None) is window)

    _lay = get_uniform_layout()
    frame = tk.Frame(
        window,
        padx=(0 if _is_inl_w else _lay["outer_padx"]),
        pady=(0 if _is_inl_w else _lay["outer_pady"])
    )

    frame.pack(
        fill="x" if _is_inl_w else "both",
        expand=(not _is_inl_w)
    )

    name_box = tk.LabelFrame(
        frame,
        text="Theme name"
    )
    style_labelframe(name_box)
    name_box.pack(
        fill="x",
        pady=(0, 8)
    )

    name_var = tk.StringVar()

    _e = tk.Entry(name_box, textvariable=name_var, width=30)
    pack_section_control(_e)

    color_vars = {
        role: tk.StringVar(
            value=DEFAULT_COLORS[role]
        )
        for role in COLOR_ROLES
    }

    color_buttons = {}

    def choose_color(role):
        selected = colorchooser.askcolor(
            color=color_vars[role].get(),
            title=f"Choose {ROLE_LABELS[role]} color",
            parent=window
        )

        if selected[1]:
            color_vars[role].set(
                selected[1].upper()
            )

            color_buttons[role].config(
                bg=selected[1]
            )

    colors_grid = tk.LabelFrame(frame, text="Colors")
    style_labelframe(colors_grid)
    colors_grid.pack(fill="x", pady=(0, 8))
    from ornata_gui_ui import attach_section_guide
    attach_section_guide(colors_grid, window, "WoW Theme Colors", "WoW Theme Color Roles", [
        ("5-Role Class/Spec Palette", "- Dark: Deep background shade used between transitions.\n- Primary & Secondary: Main class/spec colors blended across the keyboard.\n- Accent 1 & Accent 2: Highlight colors used for periodic combat/spell flashes.\n- Click any color swatch button to pick a custom RGB color."),
    ])
    colors_grid.grid_columnconfigure(0, minsize=95)

    for idx, role in enumerate(COLOR_ROLES):
        tk.Label(
            colors_grid,
            text=ROLE_LABELS[role],
            anchor="w"
        ).grid(
            row=idx,
            column=0,
            sticky="w",
            pady=1
        )

        color_buttons[role] = tk.Button(
            colors_grid,
            width=8,
            bg=color_vars[role].get(),
            command=lambda value=role:
                choose_color(value)
        )

        color_buttons[role].grid(
            row=idx,
            column=1,
            sticky="w",
            padx=(5, 10),
            pady=1
        )

        tk.Label(
            colors_grid,
            textvariable=color_vars[role],
            width=10,
            anchor="w"
        ).grid(
            row=idx,
            column=2,
            sticky="w",
            pady=1
        )

    tk.Label(
        frame,
        text="The filename is generated from the theme name.",
        anchor="w"
    ).pack(
        fill="x",
        pady=(4, 0)
    )

    button_frame = tk.Frame(frame)

    button_frame.pack(
        fill="x",
        pady=(6, 0)
    )

    def save():
        name = name_var.get().strip()

        if not name:
            messagebox.showerror(
                "WoW Theme",
                "Please enter a theme name.",
                parent=window
            )
            return

        colors = {
            role: color_vars[role].get().strip()
            for role in COLOR_ROLES
        }

        existing = get_wow_theme(name)

        if existing is not None:
            replace = messagebox.askyesno(
                "WoW Theme",
                f"A theme named '{name}' already exists. Replace it?",
                parent=window
            )

            if not replace:
                return

        if not (__import__('ornata_gui_audio').invalidate_target_cache() or save_wow_theme(
            name,
            colors
        )):
            messagebox.showerror(
                "WoW Theme",
                "Unable to save the theme. "
                "Check the theme name and colors.",
                parent=window
            )
            return

        if on_saved is not None:
            on_saved(name)

        window.destroy()

    save_button = tk.Button(
        button_frame,
        text="Save",
        command=save
    )

    save_button.pack(
        side="left",
        expand=True,
        fill="x",
        padx=(0, 5)
    )

    style_push_button(save_button)

    cancel_button = tk.Button(
        button_frame,
        text="Cancel",
        command=window.destroy
    )

    cancel_button.pack(
        side="left",
        expand=True,
        fill="x",
        padx=(5, 0)
    )

    style_push_button(cancel_button)

def open_edit_theme_dialog(parent, theme_name, on_saved=None):
    theme = get_wow_theme(theme_name)

    if theme is None:
        messagebox.showerror(
            "WoW Theme",
            "The selected theme no longer exists.",
            parent=parent
        )
        return

    from ornata_gui_windows import mount_inline_custom_editor
    window = mount_inline_custom_editor(parent, "Edit WoW Theme")
    _is_inl_w = (getattr(parent, "_ce_active_inline", None) is window)

    _lay = get_uniform_layout()
    frame = tk.Frame(
        window,
        padx=(0 if _is_inl_w else _lay["outer_padx"]),
        pady=(0 if _is_inl_w else _lay["outer_pady"])
    )

    frame.pack(
        fill="x" if _is_inl_w else "both",
        expand=(not _is_inl_w)
    )

    name_box = tk.LabelFrame(
        frame,
        text="Theme name"
    )
    style_labelframe(name_box)
    name_box.pack(
        fill="x",
        pady=(0, 8)
    )

    name_var = tk.StringVar(
        value=theme_name
    )

    from ornata_gui_custom_effects_ui import BUILTIN_WOW_THEMES
    is_builtin_wow = bool(theme_name in BUILTIN_WOW_THEMES)
    name_entry = tk.Entry(name_box, textvariable=name_var, width=30, state=("disabled" if is_builtin_wow else "normal"))
    name_entry._allow_lowercase = True
    pack_section_control(name_entry)

    theme_colors = theme["colors"]

    accent1_enabled_var = tk.BooleanVar(
        value=theme.get(
            "accent1_enabled",
            True
        )
    )

    accent1_duration_var = tk.IntVar(
        value=theme.get(
            "accent1_duration",
            80
        )
    )

    accent2_enabled_var = tk.BooleanVar(
        value=theme.get(
            "accent2_enabled",
            True
        )
    )

    accent2_duration_var = tk.IntVar(
        value=theme.get(
            "accent2_duration",
            80
        )
    )

    interpolation_enabled_var = tk.BooleanVar(
        value=theme.get(
            "interpolation_enabled",
            True
        )
    )

    interpolation_duration_var = tk.IntVar(
        value=theme.get(
            "interpolation_duration",
            400
        )
    )

    color_vars = {
        role: tk.StringVar(
            value=theme_colors[role].upper()
        )
        for role in COLOR_ROLES
    }

    color_buttons = {}

    def choose_color(role):
        selected = colorchooser.askcolor(
            color=color_vars[role].get(),
            title=f"Choose {ROLE_LABELS[role]} color",
            parent=window
        )

        if selected[1]:
            color_vars[role].set(
                selected[1].upper()
            )

            color_buttons[role].config(
                bg=selected[1]
            )

    colors_grid = tk.LabelFrame(frame, text="Colors")
    style_labelframe(colors_grid)
    colors_grid.pack(fill="x", pady=(0, 8))
    from ornata_gui_ui import attach_section_guide
    attach_section_guide(colors_grid, window, "WoW Theme Colors", "WoW Theme Color Roles", [
        ("5-Role Class/Spec Palette", "- Dark: Deep background shade used between transitions.\n- Primary & Secondary: Main class/spec colors blended across the keyboard.\n- Accent 1 & Accent 2: Highlight colors used for periodic combat/spell flashes.\n- Click any color swatch button to pick a custom RGB color."),
    ])
    colors_grid.grid_columnconfigure(0, minsize=95)

    for idx, role in enumerate(COLOR_ROLES):
        tk.Label(
            colors_grid,
            text=ROLE_LABELS[role],
            anchor="w"
        ).grid(
            row=idx,
            column=0,
            sticky="w",
            pady=1
        )

        color_buttons[role] = tk.Button(
            colors_grid,
            width=8,
            bg=color_vars[role].get(),
            command=lambda value=role:
                choose_color(value)
        )

        color_buttons[role].grid(
            row=idx,
            column=1,
            sticky="w",
            padx=(5, 10),
            pady=1
        )

        tk.Label(
            colors_grid,
            textvariable=color_vars[role],
            width=10,
            anchor="w"
        ).grid(
            row=idx,
            column=2,
            sticky="w",
            pady=1
        )

    def build_accent_control(
        label,
        enabled_var,
        duration_var
    ):
        box = tk.LabelFrame(
            frame,
            text=label
        )
        style_labelframe(box)
        box.pack(
            fill="x",
            pady=(0, 6)
        )
        from ornata_gui_ui import attach_section_guide
        if label.startswith("Accent"):
            attach_section_guide(box, window, f"WoW {label}", f"WoW {label} Flash Settings", [
                (f"{label} Highlight Flash", "- On: Enables periodic highlight pulses using this accent color.\n- Duration Slider (50 - 300 ms): Sets how long each accent flash stays visible on the keyboard."),
            ])
        else:
            attach_section_guide(box, window, "WoW Interpolation", "WoW Color Interpolation", [
                ("Smooth Color Blending", "- Smooth: Enables gradual transitions between Primary, Secondary, and Dark stops instead of hard jumps.\n- Duration Slider (ms): Controls how smoothly colors crossfade across steps."),
            ])

        header_row = tk.Frame(box)
        header_row.pack(
            fill="x"
        )

        scale = tk.Scale(
            header_row,
            from_=50,
            to=300,
            resolution=10,
            orient="horizontal",
            variable=duration_var,
            showvalue=False,
            length=180
        )

        value_label = tk.Label(
            header_row,
            textvariable=duration_var,
            width=4,
            anchor="e"
        )

        from ornata_gui_checkboxes import create_inline_checkbox
        _on_row, _on_chk, _ = create_inline_checkbox(
            header_row,
            "On",
            enabled_var,
            command=lambda: scale.config(
                state=(
                    "normal"
                    if enabled_var.get()
                    else "disabled"
                )
            ),
        )
        _on_row.pack(side="left", padx=(0, 6))

        value_label.pack(
            side="right",
            padx=(6, 0)
        )

        scale.pack(
            side="left",
            fill="x",
            expand=True
        )

        scale.config(
            state=(
                "normal"
                if enabled_var.get()
                else "disabled"
            )
        )

    build_accent_control(
        "Accent 1",
        accent1_enabled_var,
        accent1_duration_var
    )

    build_accent_control(
        "Accent 2",
        accent2_enabled_var,
        accent2_duration_var
    )

    create_warning_label(
        frame,
        
        wraplength=295,
        anchor="w",
        padx=4,
        pady=(2, 6),
    )

    interp_box = tk.LabelFrame(
        frame,
        text="Interpolation"
    )
    style_labelframe(interp_box)
    interp_box.pack(
        fill="x",
        pady=(4, 0)
    )
    from ornata_gui_ui import attach_section_guide
    attach_section_guide(interp_box, window, "WoW Interpolation", "WoW Color Interpolation", [
        ("Smooth Color Blending", "- Smooth: Enables gradual transitions between Primary, Secondary, and Dark stops instead of hard jumps.\n- Duration Slider (ms): Controls how smoothly colors crossfade across steps."),
    ])

    interp_header = tk.Frame(interp_box)
    interp_header.pack(
        fill="x"
    )

    interpolation_scale = tk.Scale(interp_header, from_=100, to=1000, resolution=50, orient="horizontal", variable=interpolation_duration_var, showvalue=False, length=180)
    from ornata_gui_checkboxes import create_inline_checkbox
    _sm_row, _sm_chk, _ = create_inline_checkbox(interp_header, "Smooth", interpolation_enabled_var, command=lambda: interpolation_scale.config(state=("normal" if interpolation_enabled_var.get() else "disabled")))
    _sm_row.pack(side="left", padx=(0, 6))
    tk.Label(interp_header, textvariable=interpolation_duration_var, width=4, anchor="e").pack(side="right", padx=(6, 0))
    interpolation_scale.pack(side="left", fill="x", expand=True)

    interpolation_scale.config(
        state=(
            "normal"
            if interpolation_enabled_var.get()
            else "disabled"
        )
    )

    tk.Label(
        frame,
        text="Changes are saved to the existing theme file.",
        anchor="w"
    ).pack(
        fill="x",
        pady=(4, 0)
    )

    button_frame = tk.Frame(frame)

    button_frame.pack(
        fill="x",
        pady=(6, 0)
    )

    def save(close=False):
        edited_name = name_var.get().strip()
        if not edited_name:
            messagebox.showerror(
                "WoW Theme",
                "Please enter a theme name.",
                parent=window
            )
            return

        colors = {
            role: color_vars[role].get().strip()
            for role in COLOR_ROLES
        }

        from ornata_gui_wow_themes import get_wow_theme_names
        created_from_builtin = False
        if is_builtin_wow and edited_name == theme_name:
            created_from_builtin = True
            edited_name = f"{theme_name} (Custom)"
            idx = 2
            while edited_name in get_wow_theme_names():
                edited_name = f"{theme_name} (Custom {idx})"
                idx += 1

        if not (__import__('ornata_gui_audio').invalidate_target_cache() or save_wow_theme(
            edited_name,
            colors,
            accent1_enabled_var.get(),
            accent1_duration_var.get(),
            accent2_enabled_var.get(),
            accent2_duration_var.get(),
            interpolation_enabled_var.get(),
            interpolation_duration_var.get()
        )):
            messagebox.showerror(
                "WoW Theme",
                "Unable to save the theme.",
                parent=window
            )
            return

        if edited_name != theme_name and not is_builtin_wow:
            remove_wow_theme(theme_name)

        if close or created_from_builtin:
            window.destroy()

        if on_saved is not None:
            on_saved(edited_name)

        if created_from_builtin:
            open_edit_theme_dialog(parent, edited_name, on_saved=on_saved)

    def _preview_wow_draft():
        from ornata_gui_custom_effects import apply_effect
        from ornata_gui_wow_themes import WOW_THEMES
        WOW_THEMES["__preview__"] = {
            "name": "__preview__", "effect": "wow-combat",
            "colors": {r: color_vars[r].get().strip().upper() for r in COLOR_ROLES},
            "accent1_enabled": bool(accent1_enabled_var.get()), "accent1_duration": int(accent1_duration_var.get()),
            "accent2_enabled": bool(accent2_enabled_var.get()), "accent2_duration": int(accent2_duration_var.get()),
            "interpolation_enabled": bool(interpolation_enabled_var.get()), "interpolation_duration": int(interpolation_duration_var.get()),
        }
        try:
            sp = parent._ce_speed_var.get() if hasattr(parent, "_ce_speed_var") else "Normal"
            bl = parent._ce_get_backlight() if hasattr(parent, "_ce_get_backlight") else True
            ok, msg = apply_effect("__preview__", "#ffffff", sp, "", bl, "Hue Shift +60?", "Wow")
            if hasattr(parent, "_ce_status_var"): parent._ce_status_var.set("Previewing WoW theme" if ok else msg)
        finally:
            WOW_THEMES.pop("__preview__", None)
    if _is_inl_w:
        parent._ce_preview_apply = _preview_wow_draft
        window.bind("<Destroy>", lambda _e: setattr(parent, "_ce_preview_apply", None) if parent.winfo_exists() else None, add="+")
    save_button = tk.Button(
        button_frame,
        text=("Create Custom" if is_builtin_wow else "Save"),
        command=lambda: save(True)
    )

    save_button.pack(
        side="left",
        expand=True,
        fill="x",
        padx=(0, 5)
    )

    style_push_button(save_button)

    cancel_button = tk.Button(
        button_frame,
        text="Cancel",
        command=window.destroy
    )

    cancel_button.pack(
        side="left",
        expand=True,
        fill="x"
    )

    style_push_button(cancel_button)

def confirm_remove_theme(
    parent,
    theme_name,
    on_removed=None
):
    theme = get_wow_theme(theme_name)

    if theme is None:
        messagebox.showerror(
            "WoW Theme",
            "The selected theme no longer exists.",
            parent=parent
        )
        return False

    remove = messagebox.askyesno(
        "Remove WoW Theme",
        f"Remove '{theme_name}'?\n\n"
        "This deletes its JSON file.",
        parent=parent
    )

    if not remove:
        return False

    if not remove_wow_theme(theme_name):
        messagebox.showerror(
            "WoW Theme",
            "Unable to remove the theme.",
            parent=parent
        )
        return False

    if on_removed is not None:
        on_removed()

    return True
