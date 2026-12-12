#include "lifecycle.h"

#include "engine.h"
#include "palette.h"
#include "wow-combat.h"

void stop_all_effects()
{
    stop_theme();
    stop_palette();
    stop_wow_combat();
    stop_signal();
}

bool start_theme_effect(const char* name, const char* speed)
{
    stop_all_effects();
    return start_theme(name, speed);
}
