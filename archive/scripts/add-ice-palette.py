from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
s = p.read_text()

old = '''        ("Sunset", "sunset"),
        ("Forest", "forest"),
    ]
'''

new = '''        ("Sunset", "sunset"),
        ("Forest", "forest"),
        ("Ice", "ice"),
    ]
'''

assert old in s, "Palette list ending not found"

p.write_text(s.replace(old, new, 1))

print("Ice added to palette list.")
