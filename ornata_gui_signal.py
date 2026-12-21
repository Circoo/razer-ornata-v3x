import time

SIGNAL_SPEED_FLASH_MS = {
    "Very Slow": 250,
    "Slow": 175,
    "Normal": 100,
    "Fast": 60,
    "Very Fast": 30,
}

MORSE_UNIT_MS = {
    "Very Slow": 300,
    "Slow": 250,
    "Normal": 125,
    "Fast": 100,
    "Very Fast": 75,
}

AUDIO_SPEED_INTERVAL_MS = {
    "Very Slow": 65,
    "Slow": 50,
    "Normal": 35,
    "Fast": 25,
    "Very Fast": 20,
}

IDLE_BASE_RATIO = 0.25
RETRIGGER_DIP_MS = 16
USB_SETTLE_SEC = 0.002

def get_typing_flash_ms(speed):
    return SIGNAL_SPEED_FLASH_MS.get(speed)

def get_morse_unit_sec(speed):
    return MORSE_UNIT_MS.get(speed, 125) / 1000.0

def get_audio_interval_sec(speed):
    return AUDIO_SPEED_INTERVAL_MS.get(speed, 35) / 1000.0

def usb_settle(stop_event=None):
    if stop_event is not None:
        return not stop_event.wait(USB_SETTLE_SEC)
    time.sleep(USB_SETTLE_SEC)
    return True
