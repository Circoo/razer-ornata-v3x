#include "theme.h"

#include <cmath>

static void ice(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave =
        (std::sin(phase) + 1.0) / 2.0;

    double wave2 =
        (std::sin(phase + 1.7) + 1.0) / 2.0;

    r = static_cast<uint8_t>(
        80.0 + 175.0 * wave
    );

    g = static_cast<uint8_t>(
        170.0 + 85.0 * wave2
    );

    b = 255;
}

extern const Theme ice_theme = {
    "Ice",
    nullptr,
    0,
    ice
};
