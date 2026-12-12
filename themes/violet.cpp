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

static void violet(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Slow flowing violet movement.
    const double p = phase;

    double violet_wave =
        (std::sin(p * 0.75) + 1.0) / 2.0;

    double purple_wave =
        (std::sin(p * 1.35 + 1.5) + 1.0) / 2.0;

    double blue_wave =
        (std::sin(p * 2.4 - 0.8) + 1.0) / 2.0;

    // Combine the waves into broad color movement.
    double intensity =
        violet_wave * 0.50 +
        purple_wave * 0.35 +
        blue_wave * 0.15;

    intensity = clamp01(intensity);

    double glow =
        std::pow(intensity, 1.6);

    // Violet remains dominant while blue gives depth.
    double violet_amount =
        violet_wave * 0.60 +
        purple_wave * 0.30;

    double blue_amount =
        purple_wave * 0.25 +
        blue_wave * 0.55;

    violet_amount = clamp01(violet_amount);
    blue_amount = clamp01(blue_amount);

    r = static_cast<uint8_t>(
        35.0 +
        175.0 * glow +
        35.0 * violet_amount);

    g = static_cast<uint8_t>(
        2.0 +
        18.0 * glow);

    b = static_cast<uint8_t>(
        45.0 +
        155.0 * glow +
        55.0 * blue_amount);
}

extern const Theme violet_theme = {
    "Violet",
    nullptr,
    0,
    violet
};
