from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-gui.py")

text = path.read_text()

old_palette = """        ("Purple-Magenta", "purple-magenta"),
    ]
"""

new_palette = """        ("Purple-Magenta", "purple-magenta"),
        ("Sunset", "sunset"),
    ]
"""

if old_palette not in text:
    raise SystemExit("Could not find palette list")

if '("Sunset", "sunset")' in text:
    raise SystemExit("Sunset palette already exists")

text = text.replace(old_palette, new_palette, 1)

old_apply = """        elif palette == "Purple-Magenta":
            run_backend(
                "ornata-purple-magenta",
                speed
            )


"""

new_apply = """        elif palette == "Purple-Magenta":
            run_backend(
                "ornata-purple-magenta",
                speed
            )

        elif palette == "Sunset":
            run_backend(
                "ornata-sunset",
                speed
            )


"""

if old_apply not in text:
    raise SystemExit("Could not find Purple-Magenta apply branch")

text = text.replace(old_apply, new_apply, 1)

path.write_text(text)

print("Added Sunset palette and apply action.")
