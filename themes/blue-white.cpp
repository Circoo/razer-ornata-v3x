#include "theme.h"

#include <cmath>

static void blue_white(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave =
        (std::sin(phase) + 1.0) / 2.0;

    r = static_cast<uint8_t>(
        255.0 * wave);

    g = static_cast<uint8_t>(
        255.0 * wave);

    b = 255;
}

extern const Theme blue_white_theme = {
    "Blue-White",
    nullptr,
    0,
    blue_white
};
