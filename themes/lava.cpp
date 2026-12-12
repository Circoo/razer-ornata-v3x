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

static void lava(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Internal motion multiplier.
    // The normal theme Speed setting still controls update timing.
    const double p = phase * 1.35;

    double flow1 =
        (std::sin(p) + 1.0) / 2.0;

    double flow2 =
        (std::sin(p * 1.9 + 1.7) + 1.0) / 2.0;

    double flow3 =
        (std::sin(p * 3.7 - 0.8) + 1.0) / 2.0;

    // Blend the large molten structures with smaller movement.
    double heat =
        flow1 * 0.55 +
        flow2 * 0.30 +
        flow3 * 0.15;

    heat = clamp01(heat);

    // Make most of the surface dark while retaining molten areas.
    double molten =
        std::pow(heat, 1.75);

    // Narrow, bright crack-like highlights.
    double crack_wave =
        (std::sin(p * 4.2 + flow2 * 2.2) + 1.0) / 2.0;

    double cracks =
        std::pow(crack_wave, 12.0);

    // Combine the flowing heat with the bright cracks.
    double final_heat =
        clamp01(molten * 0.82 + cracks * 0.55);

    double yellow =
        std::pow(final_heat, 2.4);

    double white_hot =
        std::pow(final_heat, 4.5);

    r = static_cast<uint8_t>(
        35.0 + 220.0 * final_heat);

    g = static_cast<uint8_t>(
        3.0 + 135.0 * yellow);

    b = static_cast<uint8_t>(
        1.0 + 16.0 * white_hot);
}

extern const Theme lava_theme = {
    "Lava",
    nullptr,
    0,
    lava
};
