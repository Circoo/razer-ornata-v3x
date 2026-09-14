from pathlib import Path

path = Path("ornata-gui.py")
text = path.read_text()

start_marker = '''# Custom Effects
'''

end_marker = '''control_frame = tk.Frame(root)
'''

start = text.find(start_marker)
end = text.find(end_marker, start)

if start == -1 or end == -1:
    raise SystemExit("Custom Effects section not found")

new_section = '''# Custom Effects

def open_custom_effects():
    window = tk.Toplevel(root)

    window.title(
        "Razer Ornata V3 X - Custom Effects"
    )

    window.resizable(
        False,
        False
    )

    custom_effects_frame = tk.Frame(
        window,
        padx=25,
        pady=20
    )

    custom_effects_frame.pack(
        fill="both",
        expand=True
    )


    tk.Label(
        custom_effects_frame,
        text="Custom Effects",
        font=("TkDefaultFont", 12, "bold")
    ).pack()


    tk.Label(
        custom_effects_frame,
        text="Color Palette",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w",
        pady=(15, 5)
    )


    palette_var = tk.StringVar(
        value="Rainbow"
    )


    color_palettes = [
        ("Rainbow", "rainbow"),
    ]


    palette_buttons = tk.Frame(
        custom_effects_frame
    )

    palette_buttons.pack(
        fill="x"
    )


    for label, palette_id in color_palettes:
        tk.Radiobutton(
            palette_buttons,
            text=label,
            variable=palette_var,
            value=label
        ).pack(
            side="left",
            expand=True
        )


    tk.Label(
        custom_effects_frame,
        text="Color Palette Speed",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w",
        pady=(18, 5)
    )


    palette_speed_var = tk.StringVar(
        value="Normal"
    )


    palette_speed_buttons = tk.Frame(
        custom_effects_frame
    )

    palette_speed_buttons.pack(
        fill="x"
    )


    for speed in (
        "Very Slow",
        "Slow",
        "Normal",
        "Fast",
        "Very Fast"
    ):
        tk.Radiobutton(
            palette_speed_buttons,
            text=speed,
            variable=palette_speed_var,
            value=speed
        ).pack(
            side="left",
            expand=True
        )


    tk.Button(
        custom_effects_frame,
        text="Close",
        command=window.destroy
    ).pack(
        pady=(20, 0)
    )


custom_effects_button = tk.Button(
    root,
    text="Custom Effects...",
    command=open_custom_effects
)

custom_effects_button.pack(
    padx=30,
    pady=8
)


'''

text = text[:start] + new_section + text[end:]

path.write_text(text)
print("Added separate Custom Effects window.")
