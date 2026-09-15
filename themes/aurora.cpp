#include "theme.h"

#include <cmath>

static void aurora(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave =
        (std::sin(phase) + 1.0) / 2.0;

    double wave2 =
        (std::sin(phase + 2.0) + 1.0) / 2.0;

    r = static_cast<uint8_t>(
        10.0 + 20.0 * wave);

    g = static_cast<uint8_t>(
        80.0 + 175.0 * wave2);

    b = static_cast<uint8_t>(
        100.0 + 155.0 * wave);
}

extern const Theme aurora_theme = {
    "Aurora",
    nullptr,
    0,
    aurora
};
