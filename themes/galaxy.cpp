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

static void galaxy(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Slow movement through a dark interstellar cloud.
    const double p = phase;

    double cloud1 =
        (std::sin(p * 0.55) + 1.0) / 2.0;

    double cloud2 =
        (std::sin(p * 1.10 + 1.9) + 1.0) / 2.0;

    double cloud3 =
        (std::sin(p * 2.35 - 0.7) + 1.0) / 2.0;

    // Large-scale nebula structure.
    double nebula =
        cloud1 * 0.55 +
        cloud2 * 0.30 +
        cloud3 * 0.15;

    nebula = clamp01(nebula);

    // Keep the galaxy mostly dark.
    double glow =
        std::pow(nebula, 2.2);

    // Slow violet-blue variation inside the nebula.
    double violet_wave =
        (std::sin(p * 1.7 + cloud2 * 2.4) + 1.0) / 2.0;

    double violet =
        std::pow(violet_wave, 2.8);

    // Small distant star-like highlights.
    double stars_wave =
        (std::sin(p * 5.5 + cloud1 * 4.0) + 1.0) / 2.0;

    double stars =
        std::pow(stars_wave, 14.0);

    double final_glow =
        clamp01(glow * 0.78 + stars * 0.18);

    // Shift gently between deep blue and muted violet.
    double blue =
        cloud1 * 0.45 +
        cloud3 * 0.20;

    double violet_color =
        cloud2 * 0.30 +
        violet * 0.45;

    blue = clamp01(blue);
    violet_color = clamp01(violet_color);

    r = static_cast<uint8_t>(
        2.0 +
        32.0 * final_glow +
        18.0 * violet_color);

    g = static_cast<uint8_t>(
        1.0 +
        10.0 * final_glow +
        7.0 * violet);

    b = static_cast<uint8_t>(
        9.0 +
        48.0 * final_glow +
        28.0 * blue);
}

extern const Theme galaxy_theme = {
    "Galaxy",
    nullptr,
    0,
    galaxy
};
