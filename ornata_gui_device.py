import os
import re
import socket
if os.name == "nt" and not hasattr(socket, "AF_UNIX"):
    import sitecustomize  # noqa: F401
import subprocess
import time
import tkinter as tk
from tkinter import messagebox

BASE = os.path.dirname(os.path.abspath(__file__))


def run_backend(program, *args):
    if program == "ornata-custom-mode":
        command = "custom-mode"

    elif program == "ornata-custom-frame":
        command = (
            f"custom-frame {args[0]} {args[1]} {args[2]}"
        )

    elif program == "ornata-set-custom":
        command = "set-custom"

    elif program == "ornata-effect":
        command = (
            f"effect {args[0]} {args[1]} {args[2]} {args[3]}"
        )

    elif program == "ornata-brightness":
        command = f"brightness {args[0]}"

    elif program == "ornata-none":
        command = "effect none"

    elif program == "ornata-spectrum":
        command = "effect spectrum"

    elif program == "ornata-breathing":
        command = "effect breathing"

    elif program == "ornata-backlight-off":
        command = "backlight off"

    elif program == "ornata-backlight-on":
        command = "backlight on"

    elif program == "ornata-game-led-off":
        command = "game-led off"

    elif program == "ornata-game-led-on":
        command = "game-led on"

    elif program == "ornata-fn-hotkeys-off":
        command = "fn-hotkeys off"

    elif program == "ornata-fn-hotkeys-on":
        command = "fn-hotkeys on"

    elif program == "ornata-win32-led":
        command = f"win32-led {args[0]} {args[1]}"

    elif program == "ornata-theme":
        command = f"theme {args[0].lower()} {args[1]}"
    
    elif program == "ornata-palette":
        command = f"palette {args[0].lower()} {' '.join(args[1:])}"

    elif program == "ornata-wow-combat":
        command = f"wow-combat {args[0].lower()} {' '.join(args[1:])}"

    elif program == "ornata-typing-start":
        command = (
            f"typing-start {args[0]} {args[1]} {args[2]} "
            f"{args[3]} {args[4]} {args[5]}"
        )

    elif program == "ornata-typing-speed":
        command = f"typing-speed {args[0]}"

    elif program == "ornata-typing-stop":
        command = "typing-stop"

    elif program == "ornata-stop":
        command = "stop"
            
    elif program == "ornata-shutdown":
        command = "shutdown"
		
    else:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Unknown backend operation: {program}"
        )
        return False

    reply = None
    last_err = None
    for attempt in range(2):
        try:
            with socket.socket(
                socket.AF_UNIX,
                socket.SOCK_STREAM
            ) as sock:
                sock.settimeout(5)
                sock.connect("/tmp/razer-ornata.sock")
                sock.sendall((command + "\n").encode())
                reply = sock.recv(256).decode().strip()
                break
        except OSError as e:
            last_err = e
            if attempt == 0 and ensure_helper():
                continue
            messagebox.showerror(
                "Razer Ornata V3 X",
                f"Could not contact Ornata helper:\n{last_err}"
            )
            return False

    if reply.startswith("ERROR") or not reply.endswith("_OK"):
        if program in ("ornata-custom-frame", "ornata-set-custom", "ornata-custom-mode"):
            return False
        messagebox.showerror(
            "Razer Ornata V3 X",
            reply or f"{program} failed."
        )
        return False

    return True


def read_brightness(silent=False):
    try:
        with socket.socket(
            socket.AF_UNIX,
            socket.SOCK_STREAM
        ) as sock:
            sock.settimeout(5)
            sock.connect("/tmp/razer-ornata.sock")
            sock.sendall(b"get-brightness\n")
            reply = sock.recv(256).decode().strip()

    except OSError as e:
        if not silent:
            messagebox.showerror(
                "Razer Ornata V3 X",
                f"Could not contact Ornata helper:\n{e}"
            )
        return None

    if reply.startswith("ERROR"):
        if not silent:
            messagebox.showerror(
                "Razer Ornata V3 X",
                reply
            )
        return None

    parts = reply.split()

    if len(parts) != 2 or parts[0] != "BRIGHTNESS":
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Invalid brightness response:\n{reply}"
        )
        return None

    try:
        value = int(parts[1])
    except ValueError:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Invalid brightness value:\n{reply}"
        )
        return None

    if not 0 <= value <= 255:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Brightness value out of range:\n{value}"
        )
        return None

    return value

def read_game_led(silent=False):
    try:
        with socket.socket(
            socket.AF_UNIX,
            socket.SOCK_STREAM
        ) as sock:
            sock.settimeout(5)
            sock.connect("/tmp/razer-ornata.sock")
            sock.sendall(b"get-game-led\n")
            reply = sock.recv(256).decode().strip()

    except OSError as e:
        if not silent:
            messagebox.showerror(
                "Razer Ornata V3 X",
                f"Could not contact Ornata helper:\n{e}"
            )
        return None

    if reply.startswith("ERROR"):
        if not silent:
            messagebox.showerror(
                "Razer Ornata V3 X",
                reply
            )
        return None

    parts = reply.split()

    if len(parts) != 2 or parts[0] != "GAME_LED":
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Invalid game LED response:\n{reply}"
        )
        return None

    if parts[1] not in ("0", "1"):
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Invalid game LED value:\n{reply}"
        )
        return None

    return parts[1] == "1"

def ensure_helper(silent=False):
    socket_path = "/tmp/razer-ornata.sock"

    try:
        with socket.socket(
            socket.AF_UNIX,
            socket.SOCK_STREAM
        ) as sock:
            sock.settimeout(0.5)
            sock.connect(socket_path)
            return True
    except OSError:
        pass

    caps_was_on = False

    try:
        output = subprocess.check_output(
            ["xset", "q"],
            text=True
        )

        match = re.search(
            r"Caps Lock:\s*(on|off)",
            output
        )

        caps_was_on = (
            match is not None
            and match.group(1) == "on"
        )

    except (subprocess.SubprocessError, OSError):
        pass

    lock_toggle = os.path.join(
        BASE,
        "ornata-lock-toggle"
    )

    if caps_was_on:
        subprocess.run(
            [lock_toggle, "caps"],
            check=False
        )

    try:
        process = subprocess.Popen(
            [
                "pkexec",
                f"{BASE}/ornata-helper"
            ],
        )

    except OSError as e:
        if caps_was_on:
            subprocess.run(
                [lock_toggle, "caps"],
                check=False
            )

        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Could not start Ornata helper:\n{e}"
        )
        return False

    for _ in range(200):
        try:
            with socket.socket(
                socket.AF_UNIX,
                socket.SOCK_STREAM
            ) as sock:
                sock.settimeout(0.25)
                sock.connect(socket_path)

                if caps_was_on:
                    subprocess.run(
                        [lock_toggle, "caps"],
                        check=False
                    )

                return True

        except OSError:
            if process.poll() is not None:
                break

            time.sleep(0.1)

    if caps_was_on:
        subprocess.run(
            [lock_toggle, "caps"],
            check=False
        )

    if not silent:
        messagebox.showerror(
            "Razer Ornata V3 X",
            "Could not start the Ornata helper.\n\n"
            "Make sure the Razer Ornata V3 X is connected."
        )
    return False


def check_device_connected():
    try:
        with socket.socket(
            socket.AF_UNIX,
            socket.SOCK_STREAM
        ) as sock:
            sock.settimeout(1.5)
            sock.connect("/tmp/razer-ornata.sock")
            sock.sendall(b"get-brightness\n")
            reply = sock.recv(256).decode().strip()
            return reply.startswith("BRIGHTNESS ")
    except OSError:
        return False
