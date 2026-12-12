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

static void rose(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Slow flowing rose movement.
    const double p = phase;

    double rose_wave =
        (std::sin(p * 0.70) + 1.0) / 2.0;

    double pink_wave =
        (std::sin(p * 1.25 + 1.6) + 1.0) / 2.0;

    double red_wave =
        (std::sin(p * 2.1 - 0.7) + 1.0) / 2.0;

    // Combine the waves into broad color movement.
    double intensity =
        rose_wave * 0.50 +
        pink_wave * 0.35 +
        red_wave * 0.15;

    intensity = clamp01(intensity);

    double glow =
        std::pow(intensity, 1.7);

    // Warm rose remains dominant.
    double rose_amount =
        rose_wave * 0.60 +
        pink_wave * 0.30;

    double pink_amount =
        pink_wave * 0.45 +
        red_wave * 0.35;

    rose_amount = clamp01(rose_amount);
    pink_amount = clamp01(pink_amount);

    r = static_cast<uint8_t>(
        55.0 +
        165.0 * glow +
        30.0 * rose_amount);

    g = static_cast<uint8_t>(
        2.0 +
        20.0 * glow +
        8.0 * pink_amount);

    b = static_cast<uint8_t>(
        12.0 +
        70.0 * glow +
        28.0 * pink_amount);
}

extern const Theme rose_theme = {
    "Rose",
    nullptr,
    0,
    rose
};
