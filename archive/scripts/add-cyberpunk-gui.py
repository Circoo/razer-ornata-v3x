from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
text = path.read_text()

old = '''    elif program == "ornata-neon-stop":
        command = "neon-stop"

    elif program == "ornata-purple-magenta":'''

new = '''    elif program == "ornata-neon-stop":
        command = "neon-stop"

    elif program == "ornata-cyberpunk":
        command = f"cyberpunk {args[0]}"

    elif program == "ornata-cyberpunk-stop":
        command = "cyberpunk-stop"

    elif program == "ornata-purple-magenta":'''

assert old in text
text = text.replace(old, new, 1)

old = '''        ("Ice", "ice"),
        ("Neon", "neon"),
    ]'''

new = '''        ("Ice", "ice"),
        ("Neon", "neon"),
        ("Cyberpunk", "cyberpunk"),
    ]'''

assert old in text
text = text.replace(old, new, 1)

old = '''        elif palette == "Neon":
            run_backend(
                "ornata-neon",
                speed
            )


    def stop_palette():'''

new = '''        elif palette == "Neon":
            run_backend(
                "ornata-neon",
                speed
            )

        elif palette == "Cyberpunk":
            run_backend(
                "ornata-cyberpunk",
                speed
            )


    def stop_palette():'''

assert old in text
text = text.replace(old, new, 1)

old = '''        elif palette == "Neon":
            run_backend(
                "ornata-neon-stop"
            )


    palette_buttons = tk.Frame('''

new = '''        elif palette == "Neon":
            run_backend(
                "ornata-neon-stop"
            )

        elif palette == "Cyberpunk":
            run_backend(
                "ornata-cyberpunk-stop"
            )


    palette_buttons = tk.Frame('''

assert old in text
text = text.replace(old, new, 1)

path.write_text(text)
print("Cyberpunk GUI integration added.")
