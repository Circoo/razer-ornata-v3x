#pragma once

#include <cstdint>

bool detect_ornata();

bool set_color(uint8_t r, uint8_t g, uint8_t b);
bool set_custom_mode();
bool set_custom_frame(uint8_t r, uint8_t g, uint8_t b);
bool set_custom();
bool set_effect(uint8_t effect, uint8_t r, uint8_t g, uint8_t b);
bool set_brightness(uint8_t brightness);
bool get_brightness(uint8_t& brightness);
bool set_backlight(bool on);
bool set_game_led(bool on);
bool get_game_led(bool& on);
bool set_macro_led(bool on);
bool get_macro_led(bool& on);
bool get_rgb(uint8_t& red, uint8_t& green, uint8_t& blue);
