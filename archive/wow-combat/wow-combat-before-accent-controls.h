#ifndef ORNATA_WOW_COMBAT_H
#define ORNATA_WOW_COMBAT_H

#include "palette.h"

struct WowCombatColors {
    PaletteColor dark;
    PaletteColor primary;
    PaletteColor secondary;
    PaletteColor accent1;
    PaletteColor accent2;
};

bool run_wow_combat(
    const WowCombatColors& colors,
    const char* speed);

bool start_wow_combat(
    const WowCombatColors& colors,
    const char* speed);

void stop_wow_combat();

#endif
