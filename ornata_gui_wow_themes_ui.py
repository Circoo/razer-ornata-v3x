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
    window = tk.Toplevel(parent)

    window.title("Add WoW Theme")
    window.resizable(False, False)
    window.transient(parent)
    window.grab_set()
    window.after(10, lambda d=window: _style_and_scale_popup_editor(d) if d.winfo_exists() else None)

    frame = tk.Frame(
        window,
        padx=20,
        pady=20
    )

    frame.pack(
        fill="both",
        expand=True
    )

    tk.Label(
        frame,
        text="Theme name",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w"
    )

    name_var = tk.StringVar()

    tk.Entry(
        frame,
        textvariable=name_var,
        width=30
    ).pack(
        fill="x",
        pady=(5, 15)
    )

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

    for role in COLOR_ROLES:
        row = tk.Frame(frame)

        row.pack(
            fill="x",
            pady=3
        )

        tk.Label(
            row,
            text=ROLE_LABELS[role],
            width=12,
            anchor="w"
        ).pack(
            side="left"
        )

        color_buttons[role] = tk.Button(
            row,
            width=8,
            bg=color_vars[role].get(),
            command=lambda value=role:
                choose_color(value)
        )

        color_buttons[role].pack(
            side="left",
            padx=(5, 10)
        )

        tk.Label(
            row,
            textvariable=color_vars[role],
            width=10,
            anchor="w"
        ).pack(
            side="left"
        )

    tk.Label(
        frame,
        text="The filename is generated from the theme name.",
        anchor="w"
    ).pack(
        fill="x",
        pady=(12, 0)
    )

    button_frame = tk.Frame(frame)

    button_frame.pack(
        fill="x",
        pady=(18, 0)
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

        if not save_wow_theme(
            name,
            colors
        ):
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

    window = tk.Toplevel(parent)

    window.title("Edit WoW Theme")
    window.resizable(False, False)
    window.transient(parent)
    window.grab_set()
    window.after(10, lambda d=window: _style_and_scale_popup_editor(d) if d.winfo_exists() else None)

    frame = tk.Frame(
        window,
        padx=20,
        pady=20
    )

    frame.pack(
        fill="both",
        expand=True
    )

    tk.Label(
        frame,
        text="Theme name",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w"
    )

    name_var = tk.StringVar(
        value=theme_name
    )

    tk.Entry(
        frame,
        textvariable=name_var,
        width=30,
        state="readonly"
    ).pack(
        fill="x",
        pady=(5, 15)
    )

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

    for role in COLOR_ROLES:
        row = tk.Frame(frame)

        row.pack(
            fill="x",
            pady=3
        )

        tk.Label(
            row,
            text=ROLE_LABELS[role],
            width=12,
            anchor="w"
        ).pack(
            side="left"
        )

        color_buttons[role] = tk.Button(
            row,
            width=8,
            bg=color_vars[role].get(),
            command=lambda value=role:
                choose_color(value)
        )

        color_buttons[role].pack(
            side="left",
            padx=(5, 10)
        )

        tk.Label(
            row,
            textvariable=color_vars[role],
            width=10,
            anchor="w"
        ).pack(
            side="left"
        )

    def build_accent_control(
        label,
        enabled_var,
        duration_var
    ):
        row = tk.Frame(frame)

        row.pack(
            fill="x",
            pady=(8, 0)
        )

        tk.Label(
            row,
            text=label,
            width=12,
            anchor="w"
        ).pack(
            side="left"
        )

        scale = tk.Scale(
            row,
            from_=50,
            to=300,
            resolution=10,
            orient="horizontal",
            variable=duration_var,
            showvalue=False,
            length=180
        )

        scale.pack(
            side="left",
            padx=(5, 5)
        )

        value_label = tk.Label(
            row,
            textvariable=duration_var,
            width=6
        )

        value_label.pack(
            side="left"
        )

        tk.Checkbutton(
            row,
            text="Enabled",
            variable=enabled_var,
            command=lambda: scale.config(
                state=(
                    "normal"
                    if enabled_var.get()
                    else "disabled"
                )
            )
        ).pack(
            side="left",
            padx=(8, 0)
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

    tk.Label(
        frame,
        text="WARNING: Photosensitivity: Fast accent flashes may trigger seizures in people with photosensitive epilepsy.",
        fg="#b45309",
        wraplength=420,
        justify="left",
        font=("TkDefaultFont", 8)
    ).pack(anchor="w", padx=10, pady=(2, 6))

    interpolation_row = tk.Frame(frame)

    interpolation_row.pack(
        fill="x",
        pady=(10, 0)
    )

    interpolation_scale = tk.Scale(
        interpolation_row,
        from_=100,
        to=1000,
        resolution=50,
        orient="horizontal",
        variable=interpolation_duration_var,
        showvalue=False,
        length=180
    )

    interpolation_scale.pack(
        side="left",
        padx=(5, 5)
    )

    tk.Label(
        interpolation_row,
        text="Interpolation",
        width=12,
        anchor="w"
    ).pack(
        side="left",
        before=interpolation_scale
    )

    tk.Label(
        interpolation_row,
        textvariable=interpolation_duration_var,
        width=6
    ).pack(
        side="left"
    )

    tk.Checkbutton(
        interpolation_row,
        text="Smooth",
        variable=interpolation_enabled_var,
        command=lambda: interpolation_scale.config(
            state=(
                "normal"
                if interpolation_enabled_var.get()
                else "disabled"
            )
        )
    ).pack(
        side="left",
        padx=(8, 0)
    )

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
        pady=(12, 0)
    )

    button_frame = tk.Frame(frame)

    button_frame.pack(
        fill="x",
        pady=(18, 0)
    )

    def save(close=False):
        colors = {
            role: color_vars[role].get().strip()
            for role in COLOR_ROLES
        }

        if not save_wow_theme(
            theme_name,
            colors,
            accent1_enabled_var.get(),
            accent1_duration_var.get(),
            accent2_enabled_var.get(),
            accent2_duration_var.get(),
            interpolation_enabled_var.get(),
            interpolation_duration_var.get()
        ):
            messagebox.showerror(
                "WoW Theme",
                "Unable to save the theme.",
                parent=window
            )
            return

        if on_saved is not None:
            on_saved(theme_name)

        if close:
            window.destroy()

    apply_button = tk.Button(
        button_frame,
        text="Apply",
        command=lambda: save(False)
    )

    apply_button.pack(
        side="left",
        expand=True,
        fill="x",
        padx=(0, 5)
    )

    style_push_button(apply_button)

    save_button = tk.Button(
        button_frame,
        text="Save",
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
