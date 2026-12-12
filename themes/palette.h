#ifndef ORNATA_PALETTE_H
#define ORNATA_PALETTE_H

#include <cstdint>

struct PaletteColor {
    uint8_t r;
    uint8_t g;
    uint8_t b;
};

bool run_palette(
    const PaletteColor* colors,
    unsigned int count,
    const char* speed,
    const char* interpolation);

bool start_palette(
    const PaletteColor* colors,
    unsigned int count,
    const char* speed,
    const char* interpolation);

void stop_palette();

#endif
