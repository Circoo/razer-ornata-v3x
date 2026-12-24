#ifndef HELPER_MACRO_H
#define HELPER_MACRO_H

#include <cstdint>
#include <string>
#include <vector>

struct MacroStep {
    uint16_t code;
    bool pressed;
    uint32_t delay_ms;
};

struct MacroProfile {
    std::string filename;
    std::string name;
    uint16_t trigger_code = 0;
    int repeat = 1;
    std::string delay_mode = "recorded";
    uint32_t fixed_delay_ms = 50;
    uint32_t start_delay_ms = 25;
    std::vector<MacroStep> steps;
};

using MacroLedCallback = bool (*)(bool on);

void macro_init(MacroLedCallback led_cb, const std::string& macros_dir = "macros");
void macro_shutdown();

bool macro_is_trigger_code(uint16_t code);
bool macro_start_recording();
bool macro_stop_recording();
bool macro_cancel_recording();
bool macro_toggle_recording();

void macro_reload_all();
bool macro_play_by_name(const std::string& name);
void macro_stop_playback();
void macro_on_key_event(uint16_t code, bool pressed, bool is_f9_with_fn);
std::string macro_get_status_line();

#endif
