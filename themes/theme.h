#ifndef ORNATA_THEME_H
#define ORNATA_THEME_H

#include <cstdint>

using ThemeColorFunction =
    void (*)(double phase, uint8_t& r, uint8_t& g, uint8_t& b);

struct Theme {
    const char* name;
    const unsigned char (*colors)[3];
    unsigned int count;
    ThemeColorFunction color_function;
};

#endif
