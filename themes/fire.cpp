#include "theme.h"

#include <cmath>

static void fire(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave =
        (std::sin(phase) + 1.0) / 2.0;

    double flame =
        wave * wave;

    r = static_cast<uint8_t>(
        150.0 + 105.0 * flame);

    g = static_cast<uint8_t>(
        25.0 + 135.0 * flame);

    b = static_cast<uint8_t>(
        2.0 + 8.0 * flame);
}

extern const Theme fire_theme = {
    "Fire",
    nullptr,
    0,
    fire
};
