#include "theme.h"

#include <cmath>

static void purple_magenta(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave =
        (std::sin(phase) + 1.0) / 2.0;

    double wave2 =
        (std::sin(phase + 1.8) + 1.0) / 2.0;

    r = static_cast<uint8_t>(
        100.0 + 155.0 * wave
    );

    g = static_cast<uint8_t>(
        5.0 + 45.0 * wave2
    );

    b = static_cast<uint8_t>(
        100.0 + 155.0 * wave2
    );
}

extern const Theme purple_magenta_theme = {
    "Purple-Magenta",
    nullptr,
    0,
    purple_magenta
};
