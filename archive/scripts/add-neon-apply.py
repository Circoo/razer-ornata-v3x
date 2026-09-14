from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
s = p.read_text()

old = '''        elif palette == "Ice":
            run_backend(
                "ornata-ice",
                speed
            )


    def stop_palette():
'''

new = '''        elif palette == "Ice":
            run_backend(
                "ornata-ice",
                speed
            )

        elif palette == "Neon":
            run_backend(
                "ornata-neon",
                speed
            )


    def stop_palette():
'''

assert old in s, "Ice apply branch not found"

p.write_text(s.replace(old, new, 1))

print("Neon apply branch added.")
