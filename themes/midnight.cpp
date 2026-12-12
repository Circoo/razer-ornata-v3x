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

static void midnight(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Slow, restrained movement through a dark night sky.
    const double p = phase;

    double shadow_wave =
        (std::sin(p * 0.45) + 1.0) / 2.0;

    double blue_wave =
        (std::sin(p * 0.85 + 1.8) + 1.0) / 2.0;

    double violet_wave =
        (std::sin(p * 1.55 - 0.9) + 1.0) / 2.0;

    // Keep the overall scene very dark.
    double depth =
        shadow_wave * 0.55 +
        blue_wave * 0.30 +
        violet_wave * 0.15;

    depth = clamp01(depth);

    double glow =
        std::pow(depth, 2.8);

    // Very subtle distant highlights.
    double star_wave =
        (std::sin(p * 3.8 + blue_wave * 2.5) + 1.0) / 2.0;

    double stars =
        std::pow(star_wave, 12.0);

    double final_glow =
        clamp01(glow * 0.82 + stars * 0.10);

    double blue_amount =
        blue_wave * 0.55 +
        violet_wave * 0.20;

    double violet_amount =
        violet_wave * 0.60 +
        blue_wave * 0.20;

    blue_amount = clamp01(blue_amount);
    violet_amount = clamp01(violet_amount);

    r = static_cast<uint8_t>(
        1.0 +
        14.0 * final_glow +
        12.0 * violet_amount);

    g = static_cast<uint8_t>(
        1.0 +
        5.0 * final_glow);

    b = static_cast<uint8_t>(
        8.0 +
        38.0 * final_glow +
        28.0 * blue_amount +
        10.0 * stars);
}

extern const Theme midnight_theme = {
    "Midnight",
    nullptr,
    0,
    midnight
};
