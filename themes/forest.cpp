#include "theme.h"

#include <cmath>

static void forest(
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
        2.0 + 18.0 * wave2
    );

    g = static_cast<uint8_t>(
        45.0 + 150.0 * wave
    );

    b = static_cast<uint8_t>(
        8.0 + 45.0 * wave2
    );
}

extern const Theme forest_theme = {
    "Forest",
    nullptr,
    0,
    forest
};
