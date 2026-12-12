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

static void electric(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Fast, sharp electrical movement.
    const double p = phase;

    double surge_wave =
        (std::sin(p * 1.45) + 1.0) / 2.0;

    double pulse_wave =
        (std::sin(p * 3.4 + 0.9) + 1.0) / 2.0;

    double arc_wave =
        (std::sin(p * 6.2 - 1.1) + 1.0) / 2.0;

    // Broad electrical surge.
    double surge =
        surge_wave * 0.50 +
        pulse_wave * 0.30 +
        arc_wave * 0.20;

    surge = clamp01(surge);

    double glow =
        std::pow(surge, 1.25);

    // Sharp white-blue electrical flashes.
    double flash =
        std::pow(arc_wave, 10.0);

    double blue_amount =
        surge_wave * 0.55 +
        pulse_wave * 0.30 +
        arc_wave * 0.15;

    blue_amount = clamp01(blue_amount);

    r = static_cast<uint8_t>(
        2.0 +
        28.0 * glow +
        105.0 * flash);

    g = static_cast<uint8_t>(
        10.0 +
        75.0 * glow +
        135.0 * flash);

    double b_raw =
        35.0 +
        150.0 * glow +
        105.0 * blue_amount +
        85.0 * flash;
    b = static_cast<uint8_t>(b_raw > 255.0 ? 255.0 : b_raw);
}

extern const Theme electric_theme = {
    "Electric",
    nullptr,
    0,
    electric
};
