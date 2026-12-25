# Changelog

All notable releases for the Ornata V3 X native control suite.

## Unreleased (Post-v1.3.2 Polish)

- Routed all GUI `showinfo`, `showwarning`, and `showerror` alerts (including initial disconnected-keyboard startup status) inline into **Last Action** (`ornata_gui_status.py`, `ornata-gui.py`) so no blocking modal alert windows pop up.
- Updated `start-ornata-windows.bat` and `sitecustomize.py` (`CREATE_NO_WINDOW`) to launch `ornata-helper.exe` completely detached with zero visible or flashing console windows when the keyboard is disconnected, and added `--source winget` to `build-windows.bat`.
- Added GhostBSD / FreeBSD X11 `NumLock` state detection (`helper/macro.cpp`) and automatic `numlockx on` activation when **Macros...** opens with triggers active or when unchecking **Disable Macro Triggers** (`ornata_gui_macros_ui.py`, `docs/MACROS.md`).
- Wired WoW theme **Accent 1 / Accent 2** durations (`ms`) and **Interpolation Smoothness** into **Audio Reactive -> Effect Pulse** (`ornata_gui_audio.py`, `docs/WOW-THEMES.md`, `docs/SIGNAL.md`).

## v1.3.2
- Centralized top-level window lifecycle, atomic WS_EX_LAYERED reveal, and DWM transition suppression (ornata_gui_windows.py) across **Main**, **Custom Effects**, **Macros**, **(?)** tooltips, and all modal/popup editors so every window opens in a single painted frame with zero upper-left blink.
- Added 3-window group raise (ind_group_raise) so activating or clicking any window in the docked group brings all open windows forward together without topmost flicker.
- Fixed unlocked **Status** row packing (winfo_manager()) so first-run setup controls and bottom action buttons fit cleanly at all scales, and persisted the **Show only added colors** filter state across sessions.
- Replaced the shared Windows evdev queue with per-handle event queues (win32/win32_evdev.cpp) so **Typing** lighting and **Macro Recording** never drop rapid or repeated keystrokes.
- Added persistent newline-delimited streaming in ornata-helper.cpp and _FastFrameStream (ornata_gui_audio.py) for low-latency **Audio Reactive** lighting, plus accent-only peak flashes for **WoW** themes in **Effect Pulse**.
## v1.3.1
- Eliminated Windows GUI startup flicker, early icon-load blink in the upper-left corner, and delayed scale jump.
- Updated `build-windows.bat` to auto-detect a supported LLVM-MinGW (`MartinStorsjo.LLVM-MinGW.UCRT`) compiler and prompt to install it via `winget` when missing.
- Added GhostBSD / FreeBSD dedicated Minimize button (taskbar minimize while keeping `ornata-helper` active), automatic X11 `mod3 = Scroll_Lock` mapping, and X11/Marco `(?)` popup rendering fixes.
- Changed disabling Fn hotkeys to cancel/discard active macro recordings (`macro_cancel_recording`) instead of saving partial keystrokes, and added key-up flushing across Driver Mode resets to prevent stuck keys.
- Added `update-windows.bat` and `update-bsd.sh` with automatic `master`, `dev`, and tag synchronization.

## v1.3.0
- Added unified UI facade and centralized section tooltips across all windows.
- Added flash-free window raising on launch, scaling, and single-instance activation.
- Improved Color Manager with custom preset add/remove, exact-hex auto-fill, and built-in protection.
- Added signal responsiveness engine with 33-entry hue LUT and key-release recovery.
- Extracted modular Win32 Fn hotkey and LED state machine (`win32/win32_fn_hotkeys.cpp`).
- Fixed 360-degree hue wrap in procedural Rainbow, Tray on Exit behavior, and `--minimized` startup forwarding.
- Added stuck-key release guard after macro playback and auto-stop for active recordings when Fn hotkeys turn off.

## v1.2.0
- Added real-time Audio Reactive lighting with 4 modes across Windows Core Audio and FreeBSD PulseAudio.
- Added 5-step GUI scaling, Lock GUI persistence, and 3-window left/right docking.
- Added opt-in Fn hotkeys, Windows Startup tray shortcut, and Tray on Exit controls.

## v1.1.0
- Added Fn + F9 and GUI macro recorder, JSON profiles, step editor, and native key injection.