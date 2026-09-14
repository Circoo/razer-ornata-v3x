from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-custom-fire.cpp"
text = path.read_text()

old = '''static void fire(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave1 =
        (std::sin(phase) + 1.0) / 2.0;

    double wave2 =
        (std::sin(phase * 1.7 + 1.2) + 1.0) / 2.0;

    double wave3 =
        (std::sin(phase * 2.3 + 2.4) + 1.0) / 2.0;

    r = static_cast<uint8_t>(
        140.0 + 115.0 * wave1
    );

    g = static_cast<uint8_t>(
        20.0 + 150.0 * wave2
    );

    b = static_cast<uint8_t>(
        2.0 + 25.0 * wave3
    );
}
'''

new = '''static void fire(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave =
        (std::sin(phase) + 1.0) / 2.0;

    double flame =
        wave * wave;

    r = static_cast<uint8_t>(
        150.0 + 105.0 * flame
    );

    g = static_cast<uint8_t>(
        25.0 + 135.0 * flame
    );

    b = static_cast<uint8_t>(
        2.0 + 8.0 * flame
    );
}
'''

if old not in text:
    raise SystemExit("Fire function not found")

path.write_text(text.replace(old, new, 1))

print("Fire animation updated.")
