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

static void prism(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Fast flowing color movement.
    const double p = phase;

    double red_wave =
        (std::sin(p * 1.05) + 1.0) / 2.0;

    double green_wave =
        (std::sin(p * 1.05 + 2.094) + 1.0) / 2.0;

    double blue_wave =
        (std::sin(p * 1.05 + 4.188) + 1.0) / 2.0;

    double detail_wave =
        (std::sin(p * 3.2 + 0.8) + 1.0) / 2.0;

    // Keep the colors vivid without pushing them into neon.
    double intensity =
        red_wave * 0.35 +
        green_wave * 0.35 +
        blue_wave * 0.30;

    intensity = clamp01(intensity);

    double glow =
        std::pow(intensity, 1.35);

    double detail =
        std::pow(detail_wave, 3.0);

    r = static_cast<uint8_t>(
        18.0 +
        150.0 * red_wave * glow +
        35.0 * detail);

    g = static_cast<uint8_t>(
        12.0 +
        145.0 * green_wave * glow +
        30.0 * detail);

    b = static_cast<uint8_t>(
        20.0 +
        155.0 * blue_wave * glow +
        35.0 * detail);
}

extern const Theme prism_theme = {
    "Prism",
    nullptr,
    0,
    prism
};
