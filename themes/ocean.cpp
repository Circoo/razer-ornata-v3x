#include "theme.h"

#include <cmath>

static void ocean(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave1 =
        (std::sin(phase) + 1.0) / 2.0;

    double wave2 =
        (std::sin(phase + 1.7) + 1.0) / 2.0;

    r = static_cast<uint8_t>(
        5.0 + 20.0 * wave2);

    g = static_cast<uint8_t>(
        70.0 + 130.0 * wave1);

    b = static_cast<uint8_t>(
        150.0 + 105.0 * wave2);
}

extern const Theme ocean_theme = {
    "Ocean",
    nullptr,
    0,
    ocean
};
