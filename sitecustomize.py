import builtins, ctypes, os, socket, subprocess, sys

if os.name == "nt" and not getattr(sys, "_ornata_sitecustomize_loaded", False):
    sys._ornata_sitecustomize_loaded = True
    _k32 = ctypes.windll.kernel32
    _u32 = ctypes.windll.user32
    _mtx = _k32.CreateMutexW(None, True, "Local\\RazerOrnataGuiSingleInstance")
    if _k32.GetLastError() == 183:
        from ctypes import wintypes
        _u32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
        _u32.FindWindowW.restype = wintypes.HWND
        _u32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
        _u32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
        _u32.SetForegroundWindow.argtypes = [wintypes.HWND]
        for _title in ("Razer Ornata V3 X - Custom Effects", "Razer Ornata V3 X - Macros", "Razer Ornata V3 X"):
            hwnd = _u32.FindWindowW(None, _title)
            if hwnd:
                _u32.ShowWindow(hwnd, 9)
                _u32.SetWindowPos(hwnd, wintypes.HWND(-1), 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0040)
                _u32.SetWindowPos(hwnd, wintypes.HWND(-2), 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0010)
                _u32.SetForegroundWindow(hwnd)
        sys.exit(0)

    _orig = socket.socket
    socket.AF_UNIX = 9999
    class _W:
        def __init__(self, f=socket.AF_INET, t=socket.SOCK_STREAM, p=0, fn=None):
            self._u = (f == 9999)
            self._s = _orig(socket.AF_INET if self._u else f, t, p, fn)
            if self._u:
                self._s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        def sendall(self, data, *a):
            if self._u and isinstance(data, (bytes, bytearray)):
                cmd = data.decode("utf-8", "ignore").strip().split(" ", 1)[0]
                _update_active_effect(data.decode("utf-8", "ignore"))
                if cmd in ("effect", "theme", "palette", "typing-start", "wow-combat", "rainbow", "blue-white", "ocean", "aurora"):
                    m = sys.modules.get("ornata_gui_custom_effects")
                    if m and hasattr(m, "MORSE_STOP"):
                        m.MORSE_STOP.set()
                    if m and hasattr(m, "AUDIO_STOP") and not getattr(sys.modules.get("ornata_gui_audio"), "INTERNAL_SWITCH", False):
                        m.AUDIO_STOP.set()
            return self._s.sendall(data, *a)
        def connect(self, a):
            return self._s.connect(("127.0.0.1", 15320) if self._u and isinstance(a, str) else a)
        def settimeout(self, t):
            return self._s.settimeout(max(t, 15.0) if t else t)
        def __getattr__(self, n): return getattr(self._s, n)
        def __enter__(self): self._s.__enter__(); return self
        def __exit__(self, *a): return self._s.__exit__(*a)
    socket.socket = _W
    _active_effect = "None"
    _active_tray = None

    def _update_active_effect(raw_cmd):
        global _active_effect
        parts = raw_cmd.strip().split()
        if not parts:
            return
        op = parts[0]
        if op == "effect" and len(parts) >= 2:
            _active_effect = parts[1].capitalize()
        elif op == "theme" and len(parts) >= 2:
            _active_effect = parts[1].replace("-", " ").title()
        elif op == "palette":
            _active_effect = "Palette"
        elif op == "wow-combat":
            _active_effect = "WoW Combat"
        elif op == "typing-start":
            _active_effect = "Typing"
        elif op == "custom-frame":
            m = sys.modules.get("ornata_gui_custom_effects")
            if m and getattr(m, "MORSE_THREAD", None) and m.MORSE_THREAD.is_alive():
                _active_effect = "Morse Code"
        elif op == "stop":
            _active_effect = "None"
        else:
            return
        if _active_tray is not None:
            _active_tray.update_tip()

    _BASE = os.path.dirname(os.path.abspath(__file__))
    _OLD = "/home/niclas/src/razer-ornata-v3x"
    def _remap(p):
        if isinstance(p, str) and p.startswith(_OLD):
            return os.path.join(_BASE, p[len(_OLD):].lstrip("/\\"))
        return p

    def _port_open():
        try:
            with _orig(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.1)
                s.connect(("127.0.0.1", 15320))
                return True
        except OSError:
            return False

    _orig_open = builtins.open
    builtins.open = lambda f, *a, **kw: _orig_open(_remap(f), *a, **kw)
    _orig_exists = os.path.exists
    def _win_exists(p):
        if isinstance(p, str) and "razer-ornata.sock" in p:
            return _port_open()
        return _orig_exists(_remap(p))
    os.path.exists = _win_exists

    _VK = {"caps": 0x14, "num": 0x90, "scroll": 0x91}

    class _KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", ctypes.c_ushort),
            ("wScan", ctypes.c_ushort),
            ("dwFlags", ctypes.c_ulong),
            ("time", ctypes.c_ulong),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _INPUT(ctypes.Structure):
        _fields_ = [
            ("type", ctypes.c_ulong),
            ("pad0", ctypes.c_ulong),
            ("ki", _KEYBDINPUT),
            ("pad1", ctypes.c_byte * 8),
        ]

    def _lock_on(name):
        return bool(_u32.GetKeyState(_VK[name]) & 1)

    def _toggle_lock(name):
        vk = _VK.get(name)
        if not vk:
            return
        scan = 0x45 if name == "num" else (0x3A if name == "caps" else 0x46)
        ext = 1 if name == "num" else 0
        arr = (_INPUT * 2)()
        arr[0].type = 1
        arr[0].ki = _KEYBDINPUT(vk, scan, ext, 0, 0)
        arr[1].type = 1
        arr[1].ki = _KEYBDINPUT(vk, scan, ext | 2, 0, 0)
        _u32.SendInput(2, arr, ctypes.sizeof(_INPUT))

    def _xset_q_output():
        c = "on" if _lock_on("caps") else "off"
        n = "on" if _lock_on("num") else "off"
        s = "on" if _lock_on("scroll") else "off"
        return f"Caps Lock:   {c}   Num Lock:    {n}   Scroll Lock: {s}\n"

    _orig_check_output = subprocess.check_output
    def _win_check_output(args, *a, **kw):
        if isinstance(args, (list, tuple)) and len(args) >= 2 and args[0] == "xset" and args[1] == "q":
            out = _xset_q_output()
            return out if kw.get("text") or kw.get("universal_newlines") else out.encode()
        return _orig_check_output(args, *a, **kw)
    subprocess.check_output = _win_check_output

    def _fix_cmd(args):
        if isinstance(args, (list, tuple)):
            cleaned = [x for x in args if x not in ("sudo", "-n", "pkexec")]
            cleaned = [_remap(x) for x in cleaned]
            if cleaned and cleaned[0].endswith("ornata-helper"):
                cleaned[0] += ".exe"
            return cleaned
        return args

    _orig_popen = subprocess.Popen
    class _WinPopen(_orig_popen):
        def __init__(self, args, *a, **kw):
            fixed = _fix_cmd(args)
            if isinstance(fixed, (list, tuple)) and fixed and str(fixed[0]).lower().endswith("ornata-helper.exe"):
                kw.setdefault("creationflags", 0x08000000)
                kw.setdefault("stdin", subprocess.DEVNULL)
                kw.setdefault("stdout", subprocess.DEVNULL)
                kw.setdefault("stderr", subprocess.DEVNULL)
            super().__init__(fixed, *a, **kw)
    subprocess.Popen = _WinPopen

    import tkinter as _tk
    _orig_entry_init = _tk.Entry.__init__
    def _upper_entry_init(self, master=None, cnf={}, **kw):
        _orig_entry_init(self, master, cnf, **kw)
        def _to_upper(e):
            if getattr(self, "_allow_lowercase", False):
                return
            if str(self.winfo_toplevel().title()) != "Razer Ornata V3 X - Custom Effects":
                return
            v = self.get()
            u = v.upper()
            if v != u:
                pos = self.index(_tk.INSERT)
                self.delete(0, _tk.END)
                self.insert(0, u)
                self.icursor(pos)
        self.bind("<KeyRelease>", _to_upper, add="+")
    _tk.Entry.__init__ = _upper_entry_init

    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("RazerOrnataV3X.Controller")
    except Exception:
        pass

    import tkinter as _tk
    _ICO_PATH = os.path.join(_BASE, "ornata.ico")

    def _notify_tray(vis):
        try:
            with _orig(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)
                s.connect(("127.0.0.1", 15320))
                s.sendall(f"win32-tray {1 if vis else 0}\n".encode())
                s.recv(32)
        except OSError:
            pass

    _PNG_PATH = os.path.join(_BASE, "ornata.png")
    _SHARED_PNG_IMG = [None]
    def _apply_win_ico(w):
        if os.path.exists(_ICO_PATH):
            try:
                w.iconbitmap(_ICO_PATH)
                w.iconbitmap(default=_ICO_PATH)
            except Exception:
                pass
        if os.path.exists(_PNG_PATH):
            try:
                if _SHARED_PNG_IMG[0] is None:
                    _SHARED_PNG_IMG[0] = _tk.PhotoImage(master=w.winfo_toplevel(), file=_PNG_PATH)
                w.iconphoto(True, _SHARED_PNG_IMG[0])
            except Exception:
                pass

    _orig_tk_init = _tk.Tk.__init__
    def _tray_tk_init(self, *a, **kw):
        _orig_tk_init(self, *a, **kw)
        self.withdraw()
        _apply_win_ico(self)
        def _on_unmap(ev):
            if ev.widget is self and self.state() == "iconic":
                _notify_tray(True)
                self.withdraw()
        self.bind("<Unmap>", _on_unmap, add="+")
    _tk.Tk.__init__ = _tray_tk_init

    _orig_top_init = _tk.Toplevel.__init__
    def _ico_top_init(self, *a, **kw):
        _orig_top_init(self, *a, **kw)
        self.after_idle(lambda w=self: _apply_win_ico(w) if w.winfo_exists() else None)
    _tk.Toplevel.__init__ = _ico_top_init

    _orig_run = subprocess.run
    def _win_run(args, *a, **kw):
        if isinstance(args, (list, tuple)) and args:
            if args[0] == "xset":
                if len(args) >= 3 and args[2] == "3":
                    want = (args[1] == "led")
                    if _lock_on("scroll") != want:
                        _toggle_lock("scroll")
                return subprocess.CompletedProcess(args, 0)
            if "ornata-lock-toggle" in str(args[0]):
                if len(args) >= 2:
                    _toggle_lock(args[1].lower())
                return subprocess.CompletedProcess(args, 0)
        return _orig_run(_fix_cmd(args), *a, **kw)
    subprocess.run = _win_run


















