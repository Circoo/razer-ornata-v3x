from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-custom-sunset.cpp")

text = path.read_text()

old = "    uint8_t transaction = 0;"
new = "    uint8_t transaction = 1;"

if old not in text:
    raise SystemExit("Could not find Sunset transaction initialization")

path.write_text(text.replace(old, new, 1))

print("Restored Sunset initial transaction: 0 -> 1")
