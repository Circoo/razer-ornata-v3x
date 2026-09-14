from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-custom-sunset.cpp")

text = path.read_text()

text = text.replace(
    "        phase += 0.005;",
    "        phase += 0.08;",
    1
)

path.write_text(text)

print("Restored original Sunset phase increment: 0.08")
