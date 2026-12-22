#pragma once
#include <cstdint>
#include <string>
#include <vector>

void win32_fn_set_device_paths(const std::vector<std::string>& m0, const std::vector<std::string>& fn, const std::vector<std::string>& m2);
void win32_fn_start_listener(bool is_worker);
void win32_set_fn_hotkeys_enabled(bool en);
void win32_fn_on_report_sent(uint8_t cls, uint8_t id, const uint8_t* args);
void win32_sync_fn_hotkey_state(bool force_reassert = false);
void win32_set_razer_led_direct(uint8_t led_id, bool on);
