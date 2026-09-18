import tkinter as tk
from tkinter import colorchooser, messagebox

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

    tk.Button(
        button_frame,
        text="Save",
        command=save
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=(0, 5)
    )

    tk.Button(
        button_frame,
        text="Cancel",
        command=window.destroy
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=(5, 0)
    )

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

    def save():
        colors = {
            role: color_vars[role].get().strip()
            for role in COLOR_ROLES
        }

        if not save_wow_theme(
            theme_name,
            colors
        ):
            messagebox.showerror(
                "WoW Theme",
                "Unable to save the theme.",
                parent=window
            )
            return

        if on_saved is not None:
            on_saved(theme_name)

        window.destroy()

    tk.Button(
        button_frame,
        text="Save",
        command=save
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=(0, 5)
    )

    tk.Button(
        button_frame,
        text="Cancel",
        command=window.destroy
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=(5, 0)
    )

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
