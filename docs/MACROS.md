# Native Macro System (`docs/MACROS.md`)

The Razer Ornata V3 X native macro engine provides hardware-triggered macro
recording, GUI step editing, persistent JSON storage, and native OS key
injection across GhostBSD/FreeBSD and Windows.

---

## Hardware Recording (`Fn + F9`)

Macros can be recorded directly from the keyboard without opening the GUI:

1. Press **`Fn + F9`** (or click **Record** in **Macros...**).
2. The dedicated hardware **M** indicator LED (`0x07`) blinks while recording
is active, and the main GUI status updates to `Macro: Recording (N steps)`.
3. Type any sequence of keys; both `DOWN` and `UP` events and the elapsed
millisecond delays between events are captured natively.
4. Press **`Fn + F9`** again (or click **Stop**) to finish recording.
5. The **M** LED turns off and the macro is saved automatically as a JSON
profile in `macros/` (for example, `macros/macro-1.json`).

---

## Macro Manager & Step Editor (`Macros...`)

Click **Macros...** in the main window to open the Macro Manager:

* **Saved Macros:** Select, create (**New**), or delete (**Delete**) macro
profiles stored in `macros/*.json`.
* **Name:** Rename the macro profile (updates both the JSON `name` field and
status displays).
* **Trigger Key (`Set Key` / `Clear`):** Bind any physical key as a global
trigger. Numpad keys (`Numpad 0`–`Numpad 9`, `Numpad .`) map to their
physical keycodes regardless of whether **Num Lock** is ON or OFF.
* **Repeat Count:** Number of times the macro sequence executes per trigger
(`1`–`999`).
* **Start (ms):** Initial settle delay before playback begins (defaults to
`25 ms` so the physical trigger key release does not collide with the first
injected keystroke).
* **Fixed (ms) + `Apply`:** Overwrite all step delays in the macro with a
uniform millisecond interval.
* **Disable Macro Triggers:** Temporarily pauses all bound macro trigger keys
without clearing your saved assignments. On **GhostBSD / FreeBSD**, opening
**Macros...** with triggers active or unchecking **Disable Macro Triggers**
automatically enables **Num Lock** (`numlockx on`) whenever a saved macro uses
a `Numpad 0`–`Numpad 9` / `Numpad .` trigger so X11 does not emit cursor keys
before playback (you can still press **Num Lock** manually at any time).
* **Recorded Steps (`+ Step`, `Edit`, `Remove`, `Up`, `Down`):**
* **`+ Step`:** Capture a key and insert paired `DOWN` and `UP` events with
the chosen delay.
* **`Edit`:** Modify the key, `DOWN`/`UP` action, or individual delay (`ms`)
of a single selected row.
* **`Remove` / `Up` / `Down`:** Delete or reorder individual steps.

---

## JSON Profile Format (`macros/*.json`)

Each macro is stored as a UTF-8 JSON file inside `macros/`:

```json
{
"name": "Macro 1",
"trigger_keycode": 79,
"repeat": 1,
"start_delay_ms": 25,
"steps": [
{ "keycode": 42, "action": "down", "delay_ms": 0 },
{ "keycode": 35, "action": "down", "delay_ms": 50 },
{ "keycode": 35, "action": "up", "delay_ms": 50 },
{ "keycode": 42, "action": "up", "delay_ms": 50 }
]
}
```

* `keycode`: Linux `evdev` keycode (`1`–`255`), translated automatically to
Windows `VK_*` / hardware scan codes during playback on Windows.
* `action`: `"down"` or `"up"`.
* `delay_ms`: Delay in milliseconds before executing the step.

---

## Native Playback & Helper Architecture

* **GhostBSD / FreeBSD:** `ornata-helper` monitors keyboard `evdev` devices
(`/dev/input/event*`) for `Fn + F9` and bound `trigger_keycode` presses,
and injects playback events through `/dev/uinput`.
* **Windows:** `ornata-helper.exe` uses a low-level keyboard hook
(`WH_KEYBOARD_LL`) for trigger detection and injects playback events via
`SendInput` (`KEYEVENTF_SCANCODE`).
* **Helper Socket Commands:**
* `macro-record-start` / `macro-record-stop`
* `macro-play <filename>` / `macro-stop`
* `macro-reload`
* `macro-status`

---

## Verification

Verified on GhostBSD/FreeBSD with physical `Fn + F9` recording, hardware **M**
LED blinking (`class=0x03 command=0x00 led=0x07`), Numpad triggers with Num
Lock both ON and OFF, step editing, and live text injection.
