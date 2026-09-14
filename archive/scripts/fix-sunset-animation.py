from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-custom-sunset.cpp")

text = path.read_text()

old = """static void sunset(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave =
        (std::sin(phase) + 1.0) / 2.0;

    double wave2 =
        (std::sin(phase + 1.8) + 1.0) / 2.0;

    r = static_cast<uint8_t>(
        180.0 + 75.0 * wave
    );

    g = static_cast<uint8_t>(
        35.0 + 115.0 * wave2
    );

    b = static_cast<uint8_t>(
        5.0 + 25.0 * (1.0 - wave)
    );
}"""

new = """static void sunset(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave =
        (std::sin(phase) + 1.0) / 2.0;

    r = static_cast<uint8_t>(
        180.0 + 75.0 * wave
    );

    g = static_cast<uint8_t>(
        35.0 + 115.0 * wave
    );

    b = static_cast<uint8_t>(
        5.0 + 25.0 * (1.0 - wave)
    );
}"""

if old not in text:
    raise SystemExit("Could not find original Sunset function")

path.write_text(text.replace(old, new, 1))

print("Updated Sunset animation.")
