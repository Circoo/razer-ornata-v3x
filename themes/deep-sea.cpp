#include "theme.h"

#include <cmath>

static double clamp01(double value)
{
    if (value < 0.0)
        return 0.0;

    if (value > 1.0)
        return 1.0;

    return value;
}

static void deep_sea(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Slow underwater current motion.
    const double p = phase;

    double current1 =
        (std::sin(p * 0.65) + 1.0) / 2.0;

    double current2 =
        (std::sin(p * 1.25 + 1.8) + 1.0) / 2.0;

    double current3 =
        (std::sin(p * 2.4 - 0.9) + 1.0) / 2.0;

    // Combine large-scale underwater currents.
    double depth =
        current1 * 0.55 +
        current2 * 0.30 +
        current3 * 0.15;

    depth = clamp01(depth);

    // Keep most of the scene deep and dark.
    double glow =
        std::pow(depth, 1.8);

    // Subtle blue-green highlights moving through the water.
    double highlight_wave =
        (std::sin(p * 3.2 + current2 * 2.0) + 1.0) / 2.0;

    double highlights =
        std::pow(highlight_wave, 8.0);

    double final_glow =
        clamp01(glow * 0.82 + highlights * 0.20);

    double cyan =
        current2 * 0.30 +
        current3 * 0.12;

    double teal =
        current1 * 0.18 +
        current3 * 0.22;

    cyan = clamp01(cyan);
    teal = clamp01(teal);

    r = static_cast<uint8_t>(
        0.0 + 3.0 * final_glow);

    g = static_cast<uint8_t>(
        3.0 +
        18.0 * final_glow +
        14.0 * cyan);

    b = static_cast<uint8_t>(
        10.0 +
        58.0 * final_glow +
        34.0 * teal);
}

extern const Theme deep_sea_theme = {
    "Deep-Sea",
    nullptr,
    0,
    deep_sea
};
