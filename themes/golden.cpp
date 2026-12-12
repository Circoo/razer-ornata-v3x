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

static void golden(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    // Faster flowing golden movement.
    const double p = phase;

    double gold_wave =
        (std::sin(p * 1.15) + 1.0) / 2.0;

    double amber_wave =
        (std::sin(p * 2.05 + 1.2) + 1.0) / 2.0;

    double spark_wave =
        (std::sin(p * 3.8 - 0.6) + 1.0) / 2.0;

    // Combine the waves into energetic golden movement.
    double intensity =
        gold_wave * 0.45 +
        amber_wave * 0.35 +
        spark_wave * 0.20;

    intensity = clamp01(intensity);

    double glow =
        std::pow(intensity, 1.35);

    // Strong warm gold with brighter amber highlights.
    double gold_amount =
        gold_wave * 0.55 +
        amber_wave * 0.35;

    double amber_amount =
        amber_wave * 0.40 +
        spark_wave * 0.45;

    gold_amount = clamp01(gold_amount);
    amber_amount = clamp01(amber_amount);

    r = static_cast<uint8_t>(
        70.0 +
        170.0 * glow +
        15.0 * gold_amount);

    g = static_cast<uint8_t>(
        22.0 +
        105.0 * glow +
        55.0 * amber_amount);

    b = static_cast<uint8_t>(
        2.0 +
        18.0 * glow +
        5.0 * amber_amount);
}

extern const Theme golden_theme = {
    "Golden",
    nullptr,
    0,
    golden
};
