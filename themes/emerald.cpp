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

static void emerald(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Slow flowing emerald movement.
    const double p = phase;

    double green_wave =
        (std::sin(p * 0.65) + 1.0) / 2.0;

    double emerald_wave =
        (std::sin(p * 1.30 + 1.7) + 1.0) / 2.0;

    double depth_wave =
        (std::sin(p * 2.2 - 0.9) + 1.0) / 2.0;

    // Combine the waves into broad color movement.
    double intensity =
        green_wave * 0.50 +
        emerald_wave * 0.35 +
        depth_wave * 0.15;

    intensity = clamp01(intensity);

    double glow =
        std::pow(intensity, 1.8);

    // Keep emerald dominant while adding darker green depth.
    double emerald_amount =
        green_wave * 0.60 +
        emerald_wave * 0.30;

    double depth_amount =
        emerald_wave * 0.25 +
        depth_wave * 0.50;

    emerald_amount = clamp01(emerald_amount);
    depth_amount = clamp01(depth_amount);

    r = static_cast<uint8_t>(
        1.0 +
        12.0 * glow +
        8.0 * emerald_amount);

    g = static_cast<uint8_t>(
        18.0 +
        150.0 * glow +
        55.0 * emerald_amount);

    b = static_cast<uint8_t>(
        5.0 +
        38.0 * glow +
        18.0 * depth_amount);
}

extern const Theme emerald_theme = {
    "Emerald",
    nullptr,
    0,
    emerald
};
