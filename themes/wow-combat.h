#ifndef ORNATA_WOW_COMBAT_H
#define ORNATA_WOW_COMBAT_H

#include "palette.h"

struct WowCombatColors {
    PaletteColor dark;
    PaletteColor primary;
    PaletteColor secondary;
    PaletteColor accent1;
    PaletteColor accent2;

    bool accent1_enabled;
    unsigned int accent1_duration;

    bool accent2_enabled;
    unsigned int accent2_duration;

    bool interpolation_enabled;
    unsigned int interpolation_duration;
};

bool run_wow_combat(
    const WowCombatColors& colors,
    const char* speed);

bool start_wow_combat(
    const WowCombatColors& colors,
    const char* speed);

void stop_wow_combat();

#endif
