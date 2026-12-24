import array, colorsys, ctypes, json, os, random, shutil, socket, subprocess, sys, threading, time
from ctypes import wintypes
from ornata_gui_device import run_backend

AUDIO_STOP = threading.Event()
AUDIO_THREAD = None
_LOCK = threading.Lock()
_COLOR = "#00ff88"
_SPEED = "Normal"
_MODE = "Chroma Wave"
_SENS = 100
_HUE_VER = 0
_TURBO = False
INTERNAL_SWITCH = False
_TARGET_GEN = None
_TARGET_EFF = None

def _hex_to_rgb(h):
    c = (h or "#ffffff").lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)) if len(c) == 6 else (255, 255, 255)

def _hex_to_hue(h):
    r, g, b = _hex_to_rgb(h)
    return colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)[0]

def update_audio_color(c):
    global _COLOR, _HUE_VER
    if isinstance(c, str) and c.startswith("#") and len(c) == 7:
        with _LOCK:
            _COLOR = c.lower()
            _HUE_VER += 1

def update_audio_speed(s):
    global _SPEED
    if s in ("Very Slow", "Slow", "Normal", "Fast", "Very Fast"):
        with _LOCK: _SPEED = s

def update_audio_sensitivity(sens):
    global _SENS
    try:
        v = max(30, min(250, int(float(sens))))
        with _LOCK: _SENS = v
    except (TypeError, ValueError):
        pass

def update_audio_turbo(enabled):
    global _TURBO
    with _LOCK: _TURBO = bool(enabled)

def update_audio_mode(m):
    global _HUE_VER
    global _MODE
    m = {"Color Pulse": "Chroma Wave", "Spectrum Meter": "VU Meter", "Audio Rainbow": "Effect Pulse"}.get(m, m)
    if m in ("Chroma Wave", "Effect Pulse", "VU Meter", "Beat Flash"):
        with _LOCK: _MODE = m

class _GUID(ctypes.Structure):
    _fields_ = [("D1", wintypes.DWORD), ("D2", wintypes.WORD), ("D3", wintypes.WORD), ("D4", ctypes.c_ubyte * 8)]
    @classmethod
    def parse(cls, s):
        p = s.strip("{}").split("-")
        return cls(int(p[0], 16), int(p[1], 16), int(p[2], 16), (ctypes.c_ubyte * 8)(*bytes.fromhex(p[3] + p[4])))

_CLSID_ENUM = _GUID.parse("BCDE0395-E52F-467C-8E3D-C4579291692E")
_IID_ENUM = _GUID.parse("A95664D2-9614-4F35-A746-DE8DB63617E6")
_IID_METER = _GUID.parse("C02216F6-8C67-4B5B-9D00-D008E73E0064")

def _vtbl(ptr, idx, restype, *argtypes):
    vt = ctypes.cast(ctypes.cast(ptr, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
    return ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)(vt[idx])

class _WinMeter:
    def __init__(self):
        self.ole = ctypes.windll.ole32
        self.e, self.d, self.m, self.init = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p(), False

    def open(self):
        self.init = self.ole.CoInitializeEx(None, 0) in (0, 1)
        if self.ole.CoCreateInstance(ctypes.byref(_CLSID_ENUM), None, 0x17, ctypes.byref(_IID_ENUM), ctypes.byref(self.e)) != 0:
            raise RuntimeError("CoCreateInstance failed")
        if _vtbl(self.e, 4, ctypes.c_long, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))(self.e, 0, 1, ctypes.byref(self.d)) != 0:
            raise RuntimeError("GetDefaultAudioEndpoint failed")
        if _vtbl(self.d, 3, ctypes.c_long, ctypes.POINTER(_GUID), wintypes.DWORD, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))(self.d, ctypes.byref(_IID_METER), 0x17, None, ctypes.byref(self.m)) != 0:
            raise RuntimeError("Activate failed")
        self._peak = _vtbl(self.m, 3, ctypes.c_long, ctypes.POINTER(ctypes.c_float))

    def get_peak(self):
        v = ctypes.c_float(0.0)
        if self._peak(self.m, ctypes.byref(v)) != 0:
            raise RuntimeError("GetPeakValue failed")
        return max(0.0, min(1.0, float(v.value)))

    def close(self):
        for p in (self.m, self.d, self.e):
            if p and p.value:
                try: _vtbl(p, 2, wintypes.ULONG)(p)
                except Exception: pass
                p.value = None
        if self.init:
            try: self.ole.CoUninitialize()
            except Exception: pass
            self.init = False

def set_target_effect(gen, name):
    global _TARGET_GEN, _TARGET_EFF
    if gen in ("Procedural", "Palette", "Wow") and name:
        with _LOCK:
            _TARGET_GEN, _TARGET_EFF = gen, name

def get_last_target_effect():
    with _LOCK:
        if _TARGET_GEN and _TARGET_EFF:
            return _TARGET_GEN, _TARGET_EFF
    try:
        cfg_path = os.path.expanduser("~/.config/razer-ornata-v3x/custom-effects.json")
        with open(cfg_path, "r", encoding="utf-8") as f:
            st = json.load(f)
        effects = st.get("effects", {})
        last_gen = st.get("last_target_generator")
        if last_gen in ("Procedural", "Palette", "Wow"):
            name = effects.get(last_gen)
            if name and name not in ("Morse Code", "Typing", "Audio Reactive"):
                return last_gen, name
        for gen in ("Procedural", "Palette", "Wow"):
            name = effects.get(gen)
            if name and name not in ("Morse Code", "Typing", "Audio Reactive"):
                return gen, name
    except Exception:
        pass
    return "Procedural", "Rainbow"

_PROCEDURAL_PALETTES = {
    "Aurora": ((10, 120, 140), (20, 255, 160), (25, 190, 255), (15, 95, 180)),
    "Blue-White": ((0, 40, 255), (0, 160, 255), (220, 245, 255), (0, 90, 255)),
    "Cyberpunk": ((45, 0, 90), (0, 70, 255), (255, 0, 180), (255, 80, 200), (0, 235, 255), (0, 90, 255), (140, 0, 255)),
    "Deep Sea": ((1, 14, 52), (4, 48, 130), (9, 78, 218), (3, 32, 96)),
    "Electric": ((0, 30, 160), (0, 150, 255), (210, 245, 255), (0, 80, 255)),
    "Emerald": ((0, 45, 20), (0, 175, 75), (68, 255, 130), (0, 110, 50)),
    "Fire": ((90, 8, 0), (220, 35, 0), (255, 115, 0), (255, 195, 20), (200, 25, 0)),
    "Forest": ((10, 45, 12), (34, 139, 34), (110, 210, 45), (20, 85, 25)),
    "Galaxy": ((25, 5, 65), (95, 15, 185), (210, 30, 165), (25, 110, 230), (45, 10, 110)),
    "Golden": ((95, 55, 0), (215, 145, 0), (255, 220, 55), (175, 105, 0)),
    "Ice": ((15, 95, 185), (90, 205, 255), (225, 250, 255), (45, 145, 225)),
    "Lava": ((75, 5, 0), (195, 20, 0), (255, 85, 0), (255, 160, 10)),
    "Midnight": ((5, 10, 45), (18, 30, 115), (55, 25, 145), (10, 18, 70)),
    "Neon": ((255, 0, 140), (0, 245, 255), (180, 255, 0), (155, 0, 255)),
    "Ocean": ((0, 35, 95), (0, 125, 195), (0, 215, 205), (0, 75, 145)),
    "Purple-Magenta": ((65, 0, 125), (155, 0, 235), (255, 0, 165), (110, 0, 180)),
    "Prism": ((255, 0, 80), (255, 180, 0), (0, 240, 120), (0, 160, 255), (170, 0, 255)),
    "Rainbow": ((255, 0, 0), (255, 165, 0), (255, 255, 0), (0, 230, 60), (0, 140, 255), (150, 0, 255)),
    "Rose": ((95, 10, 40), (215, 35, 95), (255, 120, 165), (165, 20, 70)),
    "Sunset": ((110, 15, 65), (225, 45, 55), (255, 125, 20), (255, 195, 50)),
    "Violet": ((45, 0, 105), (125, 20, 225), (195, 85, 255), (85, 10, 165)),
}

def _interp_stops(stops, t_norm, interp="rgb", smooth=1.0):
    if not stops:
        return (68, 214, 44)
    if len(stops) == 1:
        return stops[0]
    pos = (t_norm % 1.0) * len(stops)
    idx = int(pos) % len(stops)
    nxt = (idx + 1) % len(stops)
    raw_f = pos - int(pos)
    if smooth <= 0.02:
        f = 0.0
    elif smooth >= 0.98:
        f = raw_f
    else:
        edge = 0.5 * (1.0 - smooth)
        f = 0.0 if raw_f <= edge else (1.0 if raw_f >= (1.0 - edge) else (raw_f - edge) / max(1e-6, 1.0 - 2.0 * edge))
    c0, c1 = stops[idx], stops[nxt]
    if interp in ("hsv", "hsl"):
        h0, s0, v0 = colorsys.rgb_to_hsv(c0[0] / 255.0, c0[1] / 255.0, c0[2] / 255.0)
        h1, s1, v1 = colorsys.rgb_to_hsv(c1[0] / 255.0, c1[1] / 255.0, c1[2] / 255.0)
        dh = (h1 - h0 + 0.5) % 1.0 - 0.5
        rf, gf, bf = colorsys.hsv_to_rgb((h0 + dh * f) % 1.0, s0 + (s1 - s0) * f, v0 + (v1 - v0) * f)
        return (int(rf * 255), int(gf * 255), int(bf * 255))
    return (
        int(c0[0] + (c1[0] - c0[0]) * f),
        int(c0[1] + (c1[1] - c0[1]) * f),
        int(c0[2] + (c1[2] - c0[2]) * f),
    )

class _FastFrameStream:
    def __init__(self): self._sock = None
    def send_rgb(self, r, g, b):
        payload = f"custom-frame {r:02x} {g:02x} {b:02x}{chr(10)}".encode("ascii")
        for _ in range(2):
            try:
                if self._sock is None:
                    s = socket._orig(socket.AF_INET, socket.SOCK_STREAM) if hasattr(socket, "_orig") else socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    s.settimeout(1.0)
                    s.connect(("127.0.0.1", 15320))
                    self._sock = s
                self._sock.sendall(payload)
                if self._sock.recv(64): return True
            except OSError:
                self.close()
        return run_backend("ornata-custom-frame", f"{r:02x}", f"{g:02x}", f"{b:02x}")
    def close(self):
        if self._sock is not None:
            try: self._sock.close()
            except OSError: pass
            self._sock = None

_CACHED_TARGET_KEY = None
_CACHED_TARGET_LUT = None
_CACHED_TARGET_ACCENTS = ()

def invalidate_target_cache():
    global _CACHED_TARGET_KEY, _CACHED_TARGET_LUT, _CACHED_TARGET_ACCENTS
    _CACHED_TARGET_KEY = None
    _CACHED_TARGET_LUT = None
    _CACHED_TARGET_ACCENTS = ()

def _get_target_lut(gen, eff_name):
    global _CACHED_TARGET_KEY, _CACHED_TARGET_LUT, _CACHED_TARGET_ACCENTS
    key = (gen, eff_name)
    if key != _CACHED_TARGET_KEY or _CACHED_TARGET_LUT is None:
        stops, interp, smooth, accents = _PROCEDURAL_PALETTES.get(eff_name, _PROCEDURAL_PALETTES["Rainbow"]), "rgb", 1.0, ()
        if gen == "Palette":
            from ornata_gui_custom_effects import get_palette
            pal = get_palette(eff_name)
            if pal and pal.get("colors"):
                stops, interp = tuple(_hex_to_rgb(c) for c in pal["colors"]), pal.get("interpolation", "rgb")
        elif gen == "Wow":
            from ornata_gui_wow_themes import get_wow_theme
            wt = get_wow_theme(eff_name)
            if wt and wt.get("colors"):
                c = wt["colors"]
                stops = (_hex_to_rgb(c["dark"]), _hex_to_rgb(c["primary"]), _hex_to_rgb(c["secondary"]))
                if not wt.get("interpolation_enabled", True):
                    smooth = 0.0
                else:
                    try:
                        smooth = max(0.0, min(1.0, float(wt.get("interpolation_duration", 1000)) / 1000.0))
                    except (TypeError, ValueError):
                        smooth = 1.0
                acc = []
                if wt.get("accent1_enabled") and c.get("accent1"):
                    try:
                        d1 = max(20, min(1000, int(wt.get("accent1_duration", 160))))
                    except (TypeError, ValueError):
                        d1 = 160
                    acc.append((_hex_to_rgb(c["accent1"]), d1))
                if wt.get("accent2_enabled") and c.get("accent2"):
                    try:
                        d2 = max(20, min(1000, int(wt.get("accent2_duration", 70))))
                    except (TypeError, ValueError):
                        d2 = 70
                    acc.append((_hex_to_rgb(c["accent2"]), d2))
                accents = tuple(acc)
        _CACHED_TARGET_LUT = tuple(_interp_stops(stops, i / 256.0, interp, smooth) for i in range(256))
        _CACHED_TARGET_ACCENTS = accents
        _CACHED_TARGET_KEY = key
    return _CACHED_TARGET_LUT

def _sample_target_effect_rgb(gen, eff_name, t_norm):
    return _get_target_lut(gen, eff_name)[int((t_norm % 1.0) * 256) & 255]

class _PosixMeter:
    def __init__(self):
        self._proc = self._fd = self._thr = None
        self._peak = 0.0
        self._stop = threading.Event()
        self._plock = threading.Lock()
    def open(self):
        self.close(); self._stop.clear()
        for cmd in (["parec", "--raw", "--format=s16le", "--rate=44100", "--channels=1", "--latency-msec=25", "-d", "@DEFAULT_MONITOR@"], ["parec", "--raw", "--format=s16le", "--rate=44100", "--channels=1", "--latency-msec=25"], ["aucat", "-f", "snd/0.mon", "-e", "s16le", "-r", "44100", "-c", "1", "-o", "-"]):
            if not shutil.which(cmd[0]): continue
            try:
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)
                time.sleep(0.05)
                if proc.poll() is None and proc.stdout:
                    self._proc = proc
                    self._thr = threading.Thread(target=self._read_stream, args=(proc.stdout,), daemon=True); self._thr.start(); return
                proc.terminate()
            except Exception: pass
        if os.path.exists("/dev/dsp"):
            self._fd = os.open("/dev/dsp", os.O_RDONLY | os.O_NONBLOCK)
            self._thr = threading.Thread(target=self._read_oss, daemon=True); self._thr.start(); return
        raise RuntimeError("No parec, aucat, or /dev/dsp found")
    def _push(self, b):
        n = len(b) // 2
        if n > 0:
            a = array.array("h"); a.frombytes(b[:n*2])
            pk = max((abs(v) for v in a), default=0) / 32768.0
            with self._plock: self._peak = min(1.0, max(self._peak, pk))
    def _read_stream(self, st):
        while not self._stop.is_set():
            c = st.read(1024)
            if not c: break
            self._push(c)
    def _read_oss(self):
        while not self._stop.is_set():
            try:
                c = os.read(self._fd, 1024)
                if c: self._push(c)
                else: time.sleep(0.01)
            except BlockingIOError: time.sleep(0.01)
            except Exception: break
    def get_peak(self):
        if self._proc and self._proc.poll() is not None: raise RuntimeError("Audio capture exited")
        with self._plock:
            v = self._peak; self._peak *= 0.35; return v
    def close(self):
        self._stop.set()
        if self._proc:
            try: self._proc.terminate(); self._proc.wait(timeout=0.3)
            except Exception: pass
            self._proc = None
        if self._fd is not None:
            try: os.close(self._fd)
            except Exception: pass
            self._fd = None

def _create_meter():
    return _WinMeter() if sys.platform == "win32" else _PosixMeter()

def _worker(prev_bl):
    speeds = {"Very Slow": (0.045, 0.32), "Slow": (0.032, 0.48), "Normal": (0.022, 0.68), "Fast": (0.016, 0.82), "Very Fast": (0.012, 0.94)}
    with _LOCK:
        hue, hue_ver = _hex_to_hue(_COLOR), _HUE_VER
    meter, stream, sm, prev, flash, phase, last = None, _FastFrameStream(), 0.0, 0.0, 0.0, 0.0, None
    try:
        meter = _create_meter()
        meter.open()
        while not AUDIO_STOP.is_set():
            with _LOCK:
                sp, md, hx, sn, tb = _SPEED, _MODE, _COLOR, _SENS, _TURBO
                if _HUE_VER != hue_ver:
                    hue, hue_ver = _hex_to_hue(hx), _HUE_VER
            iv, al = speeds.get(sp, (0.022, 0.68))
            if tb: iv = max(0.010, iv * 0.75); al = min(0.98, al + 0.14)
            try:
                raw = meter.get_peak()
            except Exception:
                try:
                    meter.close(); meter = _create_meter(); meter.open(); raw = meter.get_peak()
                except Exception:
                    if AUDIO_STOP.wait(0.5): break
                    continue
            gain = (sn / 100.0) * 1.45
            cv = min(1.0, (raw ** 0.78) * gain)
            attack = 0.98 if tb else min(0.96, max(0.85, al * 1.6))
            sm = (attack * cv + (1.0 - attack) * sm) if cv >= sm else (al * cv + (1.0 - al) * sm)
            if md == "Chroma Wave":
                # Continuous Razer signature wave accelerated by audio energy
                phase = (phase + (0.006 if tb else 0.004) + ((0.065 if tb else 0.045) * (sm ** 1.15))) % 1.0
                razer_loop = (
                    (68, 214, 44),    # Razer Acid Green (#44D62C)
                    (0, 229, 255),    # Electric Cyan (#00E5FF)
                    (0, 102, 255),    # Chroma Blue (#0066FF)
                    (157, 0, 255),    # Chroma Violet (#9D00FF)
                    (255, 0, 144),    # Hot Magenta (#FF0090)
                )
                pos = phase * len(razer_loop)
                idx = int(pos) % len(razer_loop)
                nxt = (idx + 1) % len(razer_loop)
                t = pos - int(pos)
                c0, c1 = razer_loop[idx], razer_loop[nxt]
                lv = 0.22 + (0.78 * sm)
                rgb = (
                    int((c0[0] + (c1[0] - c0[0]) * t) * lv),
                    int((c0[1] + (c1[1] - c0[1]) * t) * lv),
                    int((c0[2] + (c1[2] - c0[2]) * t) * lv),
                )
            elif md == "VU Meter":
                vu_stops = (
                    (0.00, (68, 214, 44)),   # Razer Green (#44D62C)
                    (0.32, (166, 232, 30)),  # Electric Lime
                    (0.60, (255, 230, 0)),   # Bright Yellow
                    (0.82, (255, 128, 26)),  # Warm Orange
                    (1.00, (255, 51, 51)),   # Razer Red (#FF3333)
                )
                c0, c1, t = vu_stops[0][1], vu_stops[-1][1], 0.0
                for (x0, col0), (x1, col1) in zip(vu_stops, vu_stops[1:]):
                    if sm <= x1:
                        t = (sm - x0) / max(1e-6, x1 - x0)
                        c0, c1 = col0, col1
                        break
                lv = 0.12 + (0.88 * sm)
                rgb = (
                    int((c0[0] + (c1[0] - c0[0]) * t) * lv),
                    int((c0[1] + (c1[1] - c0[1]) * t) * lv),
                    int((c0[2] + (c1[2] - c0[2]) * t) * lv),
                )
            elif md == "Beat Flash":
                raw_g = (raw ** 0.78) * gain
                d = max(0.0, min(1.35, raw_g) - prev)
                thresh = max(0.025, 0.085 / max(0.3, sn / 100.0))
                flash = min(1.0, flash + d * 2.6) if d > thresh else flash * max(0.45, 0.86 - al * 0.4)
                prev = cv
                lv = max(0.06, min(1.0, flash))
                br, bg, bb = _hex_to_rgb(hx)
                rgb = (int(br * lv), int(bg * lv), int(bb * lv))
            else:
                gen, eff_name = get_last_target_effect()
                raw_g = (raw ** 0.78) * gain
                d = max(0.0, min(1.35, raw_g) - prev)
                thresh = max(0.022, 0.075 / max(0.35, sn / 100.0))
                acc_thresh = max(0.055, 0.155 / max(0.35, sn / 100.0))
                acc_flash = getattr(_worker, "_acc_flash", 0.0)
                acc_cd = getattr(_worker, "_acc_cd", 0.0)
                acc_until = getattr(_worker, "_acc_until", 0.0)
                acc_dur = getattr(_worker, "_acc_dur", 0.12)
                now_t = time.monotonic()
                if d > thresh:
                    flash = min(1.0, max(flash, 0.72) + d * 2.8)
                else:
                    flash *= max(0.45, 0.85 - al * 0.4)
                min_cd = max(0.18, acc_dur + 0.06)
                if _CACHED_TARGET_ACCENTS and d > acc_thresh and raw_g > 0.42 and (now_t - acc_cd) >= min_cd:
                    acc_idx = (1 if (len(_CACHED_TARGET_ACCENTS) > 1 and (raw_g > 0.78 or d > acc_thresh * 1.6)) else 0)
                    acc_rgb, dur_ms = _CACHED_TARGET_ACCENTS[acc_idx]
                    acc_dur = max(0.02, dur_ms / 1000.0)
                    acc_until = now_t + acc_dur
                    acc_flash = 1.0
                    _worker._acc_cd = now_t
                    _worker._acc_until = acc_until
                    _worker._acc_dur = acc_dur
                    _worker._active_accent = acc_rgb
                elif now_t < acc_until and acc_dur > 0.0:
                    rem = max(0.0, (acc_until - now_t) / acc_dur)
                    acc_flash = rem ** 0.65
                else:
                    acc_flash = 0.0
                    _worker._active_accent = None
                _worker._acc_flash = acc_flash
                prev = (0.45 * prev + 0.55 * min(1.0, raw_g)) if raw_g >= prev else (0.15 * prev + 0.85 * min(1.0, raw_g))
                wave_step = {"Very Slow": 0.0025, "Slow": 0.0040, "Normal": 0.0065, "Fast": 0.0100, "Very Fast": 0.0150}.get(sp, 0.0065)
                if gen == "Wow":
                    phase = (phase + wave_step) % 1.0
                    br, bg, bb = _sample_target_effect_rgb(gen, eff_name, phase)
                    base_lv = 0.72
                    acc_col = getattr(_worker, "_active_accent", None)
                    if acc_col is not None and acc_flash > 0.08:
                        mix = min(1.0, acc_flash)
                        ar, ag, ab = acc_col
                        br = int(br * base_lv * (1.0 - mix) + ar * mix)
                        bg = int(bg * base_lv * (1.0 - mix) + ag * mix)
                        bb = int(bb * base_lv * (1.0 - mix) + ab * mix)
                        rgb = (min(255, br), min(255, bg), min(255, bb))
                    else:
                        rgb = (int(br * base_lv), int(bg * base_lv), int(bb * base_lv))
                else:
                    phase = (phase + wave_step * (1.0 + 2.5 * sm)) % 1.0
                    br, bg, bb = _sample_target_effect_rgb(gen, eff_name, phase)
                    lv = max(0.10, min(1.0, max(0.10 + 0.55 * sm, flash)))
                    rgb = (int(br * lv), int(bg * lv), int(bb * lv))
            if last is None or not isinstance(last, tuple) or max(abs(rgb[0]-last[0]), abs(rgb[1]-last[1]), abs(rgb[2]-last[2])) >= 1:
                if not stream.send_rgb(rgb[0], rgb[1], rgb[2]): break
                last = rgb
            if AUDIO_STOP.wait(iv): break
    finally:
        stream.close()
        if meter: meter.close()

def stop_audio_reactive():
    global AUDIO_THREAD
    AUDIO_STOP.set()
    t = AUDIO_THREAD
    if t and t.is_alive() and t is not threading.current_thread():
        t.join(timeout=1.2)
    AUDIO_THREAD = None

def apply_audio_reactive(color, speed="Normal", audio_mode="Chroma Wave", previous_backlight=True, sensitivity=100, turbo=False):
    global AUDIO_THREAD
    update_audio_color(color); update_audio_speed(speed); update_audio_mode(audio_mode); update_audio_sensitivity(sensitivity); update_audio_turbo(turbo)
    if AUDIO_THREAD and AUDIO_THREAD.is_alive() and not AUDIO_STOP.is_set():
        return True, f"Audio Reactive - {audio_mode}"
    stop_audio_reactive()
    AUDIO_STOP.clear()
    if not run_backend("ornata-stop"): return False, "Failed to stop current effect"
    if not run_backend("ornata-custom-mode"): return False, "Failed to enter custom mode"
    AUDIO_THREAD = threading.Thread(target=_worker, args=(previous_backlight,), daemon=True)
    AUDIO_THREAD.start()
    return True, f"Audio Reactive - {audio_mode}"
