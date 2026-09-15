#ifndef ORNATA_THEME_ENGINE_H
#define ORNATA_THEME_ENGINE_H

#include "theme.h"

bool run_theme(const Theme& theme, const char* speed);

bool start_theme(const char* name, const char* speed);
void stop_theme();

#endif
