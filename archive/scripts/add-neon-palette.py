from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
s = p.read_text()

old = '''        ("Forest", "forest"),
        ("Ice", "ice"),
    ]
'''

new = '''        ("Forest", "forest"),
        ("Ice", "ice"),
        ("Neon", "neon"),
    ]
'''

assert old in s, "Palette list ending not found"

p.write_text(s.replace(old, new, 1))

print("Neon added to the palette list.")
