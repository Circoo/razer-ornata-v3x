import tkinter as tk
from tkinter import colorchooser, ttk
from ornata_gui_wow_themes import get_wow_theme_names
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
    stop_effect,
)


def open_custom_effects(root):
    window = tk.Toplevel(root)

    window.title(
        "Razer Ornata V3 X - Custom Effects"
    )

    window.resizable(
        False,
        False
    )

    frame = tk.Frame(
        window,
        padx=25,
        pady=20
    )

    frame.pack(
        fill="both",
        expand=True
    )

    tk.Label(
        frame,
        text="Custom Effects",
        font=("TkDefaultFont", 12, "bold")
    ).pack()

    tk.Label(
        frame,
        text="Effect",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w",
        pady=(15, 5)
    )

    effect_var = tk.StringVar(
        value="Rainbow"
    )

    effect_combo = ttk.Combobox(
        frame,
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

    generator_var = tk.StringVar(
        value="Procedural generator"
    )

    tk.Label(
        frame,
        text="Generator",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w",
        pady=(15, 5)
    )

    generator_frame = tk.Frame(frame)

    generator_frame.pack(
        fill="x"
    )

    def update_effect_list():
        generator = generator_var.get()

        if generator == "Procedural generator":
            values = [
                name
                for name, definition in EFFECTS.items()
                if definition["type"] == "procedural"
            ]

        elif generator == "Palette generator":
            values = get_palette_names()

        elif generator == "Signal":
            values = [
                name
                for name, definition in EFFECTS.items()
                if definition["type"] == "signal"
            ]

        elif generator == "WoW Theme":
            values = get_wow_theme_names()

        else:
            values = []

        effect_combo["values"] = values

        if values:
            if effect_var.get() not in values:
                effect_var.set(values[0])
        else:
            effect_var.set("")

        build_settings()

    tk.Radiobutton(
        generator_frame,
        text="Procedural generator",
        variable=generator_var,
        value="Procedural generator",
        command=update_effect_list
    ).pack(
        side="left",
        expand=True
    )


    tk.Radiobutton(
        generator_frame,
        text="Palette generator",
        variable=generator_var,
        value="Palette generator",
        command=update_effect_list
    ).pack(
        side="left",
        expand=True
    )

    tk.Radiobutton(
        generator_frame,
        text="Signal",
        variable=generator_var,
        value="Signal",
        command=update_effect_list
    ).pack(
        side="left",
        expand=True
    )

    tk.Radiobutton(
        generator_frame,
        text="WoW Theme",
        variable=generator_var,
        value="WoW Theme",
        command=update_effect_list
    ).pack(
        side="left",
        expand=True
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
#---------------------------------------
    wow_theme_button_frame = tk.Frame(frame)

    wow_theme_button_frame.pack(
        fill="x",
        pady=(10, 0)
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

    add_wow_theme_button = tk.Button(
        wow_theme_button_frame,
        text="Add Theme",
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=add_wow_theme,
    )

    edit_wow_theme_button = tk.Button(
        wow_theme_button_frame,
        text="Edit Theme",
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=edit_wow_theme,
    )

    remove_wow_theme_button = tk.Button(
        wow_theme_button_frame,
        text="Remove Theme",
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=remove_wow_theme,
        state="disabled"
    )
#---------------------------------------
    color_var = tk.StringVar(
        value="#ffffff"
    )

    speed_var = tk.StringVar(
        value="Normal"
    )

    message_var = tk.StringVar(
        value=""
    )

    status_var = tk.StringVar(
        value="Ready"
    )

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
        tk.Label(
            settings_frame,
            text="Speed",
            font=("TkDefaultFont", 11, "bold")
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        speed_frame = tk.Frame(
            settings_frame
        )

        speed_frame.pack(
            fill="x"
        )

        for speed in (
            "Very Slow",
            "Slow",
            "Normal",
            "Fast",
            "Very Fast",
        ):
            tk.Radiobutton(
                speed_frame,
                text=speed,
                variable=speed_var,
                value=speed,
                command=speed_changed
            ).pack(
                side="left",
                expand=True
            )

    def build_message_control():
        tk.Label(
            settings_frame,
            text="Message",
            font=("TkDefaultFont", 11, "bold")
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        tk.Entry(
            settings_frame,
            textvariable=message_var,
            width=30
        ).pack(
            fill="x"
        )


    def build_settings():
        clear_settings()

        effect = effect_var.get()
        definition = get_effect_definition(effect)

        if not definition:
            return

        if definition["type"] == "procedural":
            generator_var.set("Procedural generator")
        elif definition["type"] == "palette":
            generator_var.set("Palette generator")
        elif definition["type"] == "wow-theme":
            generator_var.set("WoW Theme")

        controls = definition["controls"]

        if "message" in controls:
            build_message_control()

        if "color" in controls:
            build_color_control()

        if "speed" in controls:
            build_speed_control()

        build_generator_info()
    
    def update_wow_theme_buttons():
        add_wow_theme_button.pack_forget()
        edit_wow_theme_button.pack_forget()
        remove_wow_theme_button.pack_forget()

        if generator_var.get() == "WoW Theme":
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

    def build_generator_info():
        effect = effect_var.get()
        definition = get_effect_definition(effect)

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
        generator = generator.replace("wow-theme", "WoW Theme")

        tk.Label(
            info_frame,
            text=f"Generator: {generator}",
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

        if definition["status"] == "investigation":
            status_var.set(
                f"{effect} — Under investigation"
            )
        else:
            status_var.set(
                f"Selected: {effect}"
            )

        update_wow_theme_buttons()

    def apply_selected_effect():
        effect = effect_var.get()

        success, message = apply_effect(
            effect,
            color_var.get(),
            speed_var.get()
        )

        status_var.set(message)

    def apply_current_effect():
        effect = effect_var.get()

        success, message = apply_effect(
            effect,
            color_var.get(),
            speed_var.get()
        )

        status_var.set(message)

    def speed_changed():
        build_generator_info()
        apply_current_effect()

    def stop_selected_effect():
        success, message = stop_effect()
        status_var.set(message)

    def effect_changed():
        build_settings()
        apply_current_effect()

    effect_combo.bind(
        "<<ComboboxSelected>>",
        lambda event: effect_changed()
)

    build_settings()

    tk.Label(
        frame,
        text="Status",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w",
        pady=(18, 5)
    )

    tk.Label(
        frame,
        textvariable=status_var,
        anchor="w"
    ).pack(
        fill="x"
    )

    button_frame = tk.Frame(
        frame
    )

    button_frame.pack(
        fill="x",
        pady=(20, 0)
    )

    tk.Button(
        button_frame,
        text="Apply",
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=apply_selected_effect
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=(0, 5)
    )

    tk.Button(
        button_frame,
        text="Stop",
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=stop_selected_effect
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=5
    )

    tk.Button(
        button_frame,
        text="Close",
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=window.destroy
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=(5, 0)
    )
