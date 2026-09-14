from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-custom-sunset.cpp")

text = path.read_text()

old = "        phase += 0.02;"
new = "        phase += 0.005;"

if old not in text:
    raise SystemExit("Could not find current Sunset phase increment")

path.write_text(text.replace(old, new, 1))

print("Updated Sunset phase increment: 0.02 -> 0.005")
