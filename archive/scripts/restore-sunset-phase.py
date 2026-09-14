from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-custom-sunset.cpp")

text = path.read_text()

old = "        phase += 0.0005;"
new = "        phase += 0.08;"

if old not in text:
    raise SystemExit("Could not find diagnostic phase increment")

path.write_text(text.replace(old, new, 1))

print("Restored Sunset phase increment to 0.08")
