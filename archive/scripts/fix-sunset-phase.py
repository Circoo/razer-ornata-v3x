from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-custom-sunset.cpp")

text = path.read_text()

old = "        phase += 0.08;"
new = "        phase += 0.0005;"

if old not in text:
    raise SystemExit("Could not find phase increment")

path.write_text(text.replace(old, new, 1))

print("Sunset phase increment set to 0.0005")
