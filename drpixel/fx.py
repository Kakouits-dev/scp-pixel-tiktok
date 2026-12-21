"""Format Dr Pixel « horreur rétro » (FORMAT = "v3") : outils communs aux épisodes et au rendu.

Dans un épisode v3, chaque scène a frame(self, t) qui renvoie (image, caméra, calque_textes, effets) :
  image          RGBA 180x320 (le décor et les personnages)
  caméra         None ou (zoom, cx, cy) en pixels natifs : zoom appliqué en haute définition
  calque_textes  RGBA 180x320 posé APRÈS le zoom (les textes ne sont jamais zoomés)
  effets         {'tension': 0..1 (aberration chromatique, vignette), 'vignette': 0..1}
Les bruitages se déclenchent depuis les scènes : fx.ev(), fx.once(), fx.doctor() (pas automatiques),
fx.caption() (bip par lettre). La musique et les ambiances se décrivent dans SOUND (voir soundtrack()).
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from lib import W, H, SCALE, OUT, P, new, outline, paste, lerp, clamp, ease, ease_out, mix, glow, text_img, rgba, DR, rng
from chars import doctor as _doctor

# ============================================================ sound events (filled while frames are drawn)
EVENTS = []          # (scene, t, kind, param)
_state = {}
CUR = {'scene': 0, 't': 0.0, 'surface': 'tile'}


def reset():
    EVENTS.clear(); _state.clear()


def set_now(scene, t, surface='tile'):
    CUR['scene'], CUR['t'], CUR['surface'] = scene, t, surface


def ev(kind, p=None, t=None):
    """Play sound `kind` now (or at scene time t). Kinds: see sfx()."""
    EVENTS.append((CUR['scene'], round(CUR['t'] if t is None else t, 3), kind, p))


def once(key, kind, p=None, t=None):
    """Like ev(), but only the first time `key` is seen in this scene (frames are drawn many times)."""
    k = (CUR['scene'], 'once', key)
    if k not in _state:
        _state[k] = 1
        ev(kind, p, t)


def doctor(phase=None, surface=None, **kw):
    """chars.doctor (unchanged drawing); while walking (phase), every foot contact makes a footstep sound
    matching the floor (SOUND['surface'] of the scene, or `surface`: snow, tile, wood, stone)."""
    if phase is not None:
        s = int(math.floor(phase * 2))
        k = (CUR['scene'], 'doc')
        if k in _state and _state[k] != s:
            ev('step', surface or CUR['surface'])
        _state[k] = s
    return _doctor(phase=phase, **kw)


# ============================================================ drawing helpers
def auto_blink(t, period=3.3, off=0.0):
    return ((t + off) % period) < 0.12


def silhouette(spr, col=(16, 12, 20), alpha=255):
    a = np.array(spr)
    m = a[:, :, 3] > 0
    o = np.zeros_like(a)
    o[m] = (col[0], col[1], col[2], alpha)
    return Image.fromarray(o)


def ground_shadow(img, cx, gy, w, light_x=None, strength=90):
    """Soft contact shadow, pushed away from the light source (light_x)."""
    off = 0 if light_x is None else clamp((cx - light_x) * 0.12, -8, 8)
    DR(img).ellipse([cx - w / 2 + off, gy - 2, cx + w / 2 + off + abs(off) * 0.6, gy + 2], fill=(10, 8, 20, strength))


def heart(d, x, y, a=255, col=(255, 110, 140)):
    d.point([(x, y), (x + 2, y), (x - 1, y + 1), (x + 1, y + 1), (x + 3, y + 1),
             (x, y + 2), (x + 1, y + 2), (x + 2, y + 2), (x + 1, y + 3)], fill=rgba(col, a))


def bell_float(t, i, n, x0, y0, rise=50, sway=5, speed=0.55):
    """Hearts, notes, bubbles: rise with a bell-shaped sway and fade in/out. Returns x, y, alpha."""
    u = (t * speed + i / n) % 1
    x = x0 + math.sin(u * math.pi * 2 + i) * sway * math.sin(u * math.pi)
    return x, y0 - rise * u, int(255 * math.sin(u * math.pi) ** 0.7)


def snow_layers(img, t, seed, area=(0, 0, W, H), dens=1.0):
    """Snow (or dust, ash...) in three parallax layers: far slow dim, middle, near big fast swaying."""
    d = DR(img)
    x0, y0, x1, y1 = area
    r = rng(seed)
    for (n, sp, size, col, sw) in ((int(40 * dens), 7, 1, (170, 180, 215), 1.5),
                                   (int(34 * dens), 15, 1, (232, 238, 255), 3),
                                   (int(12 * dens), 28, 2, (250, 252, 255), 6)):
        for i in range(n):
            fx_, fy, k = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0.75, 1.25)
            y = y0 + (fy - y0 + t * sp * k) % (y1 - y0)
            x = x0 + (fx_ - x0 + math.sin(t * 1.1 * k + i) * sw) % (x1 - x0)
            if size == 1:
                d.point((x, y), fill=rgba(col))
            else:
                d.rectangle([x, y, x + 1, y + 1], fill=rgba(col))


def smoke(img, t, x0, y0, n=16, col=(205, 210, 230)):
    """Turbulent smoke / steam: particles drifting on sines, growing and fading."""
    d = DR(img)
    for i in range(n):
        u = (t * 0.22 + i / n) % 1
        x = x0 + math.sin(u * 5 + i * 0.7 + t * 0.6) * (2 + 7 * u) + u * 6
        y = y0 - u * 70
        r = 1.5 + 4.5 * u
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(col, int(150 * (1 - u) ** 1.3)))


def crop2(img, x, y, w, h):
    """Close shot: crop then enlarge the WHOLE image back to 180x320 (integer factors look best)."""
    return img.crop((int(x), int(y), int(x) + w, int(y) + h)).resize((W, H), Image.NEAREST)


def shake(img, t, amp=2):
    dx = int(round(math.sin(t * 71) * amp)); dy = int(round(math.cos(t * 53) * amp))
    out = new(W, H, rgba((10, 8, 14)))
    paste(out, img, dx, dy)
    return out


def crt(img, box, t, seed=0):
    """CRT screen: scanlines, rolling bright band, light flicker."""
    x0, y0, x1, y1 = box
    d = DR(img)
    for y in range(y0, y1, 2):
        d.line([x0, y, x1, y], fill=(0, 0, 0, 70))
    band = y0 + (t * 26 + seed * 9) % max(1, (y1 - y0))
    d.rectangle([x0, band, x1, min(y1, band + 2)], fill=(200, 255, 220, 40))
    if (int(t * 15) + seed) % 11 == 0:
        d.rectangle([x0, y0, x1, y1], fill=(220, 255, 230, 30))


def magnetic(img, t):
    """VHS / surveillance distortion: a rolling band of rows pushed sideways, a line that jumps now and then."""
    a = np.array(img)
    band = int((t * 60) % H)
    for yy in range(band, min(H, band + 10)):
        a[yy] = np.roll(a[yy], int(3 * math.sin(yy * 0.7 + t * 20)), axis=0)
    if int(t * 10) % 13 == 0:
        yy = int(t * 97) % (H - 4)
        a[yy:yy + 3] = np.roll(a[yy:yy + 3], 6, axis=1)
    return Image.fromarray(a)


def _caption_box(layer, s, t_in, t, y, col, box, accent):
    k = t - t_in
    n = min(len(s), int(k * 24) + 1)
    full = text_img(s, col)
    timg = text_img(s[:n], col, shadow=(8, 6, 14))
    bw = full.width + 10
    bx = (W - bw) // 2
    pop = ease_out(k / 0.18)
    h = int(round(14 * pop))
    if h < 2:
        return
    d = DR(layer)
    yy = y + (14 - h) // 2
    d.rectangle([bx + 1, yy + 1, bx + bw + 1, yy + h + 1], fill=(0, 0, 0, 90))
    d.rectangle([bx - 1, yy - 1, bx + bw, yy + h], fill=rgba(OUT[:3]))
    d.rectangle([bx, yy, bx + bw - 1, yy + h - 1], fill=rgba(box))
    pulse = 0.5 + 0.5 * math.sin(t * 5)
    d.rectangle([bx, yy + h - 2, bx + bw - 1, yy + h - 1], fill=rgba(mix(accent, (255, 255, 255), 0.35 * pulse)))
    if pop > 0.95:
        paste(layer, timg, bx + 3, y - 1)
        if n < len(s) and int(k * 8) % 2 == 0:
            d.rectangle([bx + 4 + timg.width - 2, y + 3, bx + 4 + timg.width + 1, y + 9], fill=rgba(accent))


def caption(layer, s, t_in, t, y=22, col=(244, 242, 236), box=(22, 18, 36), accent=(46, 168, 160), glitch=False):
    """Terminal caption (draw it on the TEXT LAYER): typed letter by letter with a beep, drop shadow,
    pulsing accent bar. glitch=True (red alerts): red/cyan ghosts and a sliced line. Max 28 characters."""
    if t < t_in:
        return
    n = min(len(s), int((t - t_in) * 24) + 1)
    k = (CUR['scene'], 'cap', s, t_in)
    if _state.get(k, 0) < n:
        if n % 2 == 1 or n == len(s):
            ev('beep', 1 if glitch else 0, t)
        _state[k] = n
    if glitch and (int(t * 9) % 7 == 0 or t - t_in < 0.25):
        for off, c in ((-2, (255, 40, 60)), (2, (40, 230, 255))):
            tmp = new(W, H)
            _caption_box(tmp, s, t_in, t, y, c, box, c)
            a = np.array(tmp); a[:, :, 3] = (a[:, :, 3] * 0.45).astype(np.uint8)
            paste(layer, Image.fromarray(a), off, 0)
    _caption_box(layer, s, t_in, t, y, col, box, accent)
    if glitch and int(t * 9) % 7 == 0:
        a = np.array(layer)
        yy = y + 4 + int(t * 50) % 6
        a[yy:yy + 2] = np.roll(a[yy:yy + 2], 3, axis=1)
        layer.paste(Image.fromarray(a))


def warning_card(layer, lines, t, t_end=2.4):
    """Content warning shown at the very start of an episode (draw it on the TEXT LAYER of scene 1).
    lines: 1 to 3 short lines (28 characters max), e.g. ("SCÈNES CHOQUANTES",).
    Returns True while the card covers the screen (the scene can skip its own drawing)."""
    if t >= t_end:
        return False
    d = DR(layer)
    d.rectangle([0, 0, W, H], fill=(10, 8, 14, 255))
    k = ease_out(t / 0.3)
    once('warn', 'reveal', t=0.0)
    ti = text_img("AVERTISSEMENT", (226, 58, 70), shadow=(40, 10, 16), scale=2)
    paste(layer, ti, (W - ti.width) // 2, int(lerp(96, 110, k)))
    d.rectangle([20, 140, W - 20, 141], fill=(226, 58, 70, int(255 * k)))
    for i, s in enumerate(lines):
        c = text_img(s, (236, 232, 226), shadow=(22, 18, 36))
        paste(layer, c, (W - c.width) // 2, 152 + 14 * i)
    if t > t_end - 0.4:
        d.rectangle([0, 0, W, H], fill=(10, 8, 14, int(255 * (t - (t_end - 0.4)) / 0.4)))
    return True


def typewriter(layer, s, t_in, t, y=140, cps=7, col=(236, 232, 226), scale=2):
    """Typed title on black (« À SUIVRE... »): a mechanical key sound per letter, blinking cursor."""
    if t < t_in:
        return
    n = min(len(s), int((t - t_in) * cps) + 1)
    k = (CUR['scene'], 'type', s)
    if n > _state.get(k, 0):
        ev('key', None, t)
        _state[k] = n
    full = text_img(s, col, scale=scale)
    ts = text_img(s[:n], col, shadow=(40, 10, 16), scale=scale)
    x0 = (W - full.width) // 2
    paste(layer, ts, x0, y)
    if n < len(s) or int(t * 3) % 2 == 0:
        DR(layer).rectangle([x0 + ts.width + 2, y + 6, x0 + ts.width + 8, y + 20], fill=rgba(col))


# ============================================================ video post-processing (1080x1920)
OW, OH = W * SCALE, H * SCALE
_yy, _xx = np.mgrid[0:OH, 0:OW]
RAD = (np.sqrt(((_xx - OW / 2) / (OW / 2)) ** 2 + ((_yy - OH / 2) / (OH / 2)) ** 2) / 1.414).astype(np.float32)
SCAN = np.where((_yy % SCALE) == SCALE - 1, 0.86, 1.0).astype(np.float32)[:, :, None]
VIGM = np.clip(RAD - 0.25, 0, 1)[:, :, None] ** 1.5 * 1.6
CAM = np.clip((RAD - 0.35) * 2.2, 0, 1)
del _yy, _xx


def compose(out):
    """Scene output -> float32 1080x1920x3 with camera zoom, text layer, aberration, vignette, scanlines."""
    if not isinstance(out, tuple):
        out = (out, None, None, {})
    img, cam, layer, fxd = (tuple(out) + (None, None, {}))[:4]
    fxd = fxd or {}
    a = np.array(img.convert("RGB"))
    big = np.repeat(np.repeat(a, SCALE, 0), SCALE, 1)
    if cam and cam[0] > 1.001:
        z, cx, cy = cam
        w, h = OW / z, OH / z
        x0 = min(max(cx * SCALE - w / 2, 0), OW - w); y0 = min(max(cy * SCALE - h / 2, 0), OH - h)
        big = np.array(Image.fromarray(big).resize((OW, OH), Image.NEAREST, box=(x0, y0, x0 + w, y0 + h)))
    big = big.astype(np.float32)
    if layer is not None:
        lay = np.array(layer)
        if lay[:, :, 3].any():
            L = np.repeat(np.repeat(lay, SCALE, 0), SCALE, 1).astype(np.float32)
            al = L[:, :, 3:4] / 255.0
            big = big * (1 - al) + L[:, :, :3] * al
    ten = float(fxd.get('tension', 0.0))
    if ten > 0.05:
        s = int(round(2 + 6 * ten))
        m = CAM * min(1.0, ten * 1.5)
        r = np.roll(big[:, :, 0], s, axis=1); b = np.roll(big[:, :, 2], -s, axis=1)
        big[:, :, 0] = big[:, :, 0] * (1 - m) + r * m
        big[:, :, 2] = big[:, :, 2] * (1 - m) + b * m
    vig = fxd.get('vignette', 0.35) + 0.15 * ten
    big = big * (1 - vig * VIGM) * SCAN
    return big * 0.93 + 9          # no pure black, no pure white


TCOL = {'door': (255, 228, 170), 'black': (10, 8, 14), 'flash': (240, 238, 232)}


def transition(fr, nxt, typ, u):
    """Blend the end of a scene into the next one. typ: cross, wipe (nxt = first frame of next scene),
    or door / black / flash (fade to that colour; the next scene fades in from it)."""
    if typ in TCOL:
        return fr * (1 - u) + np.array(TCOL[typ], np.float32) * u
    if typ == 'wipe':
        e = int(u * OW); fr = fr.copy(); fr[:, :e] = nxt[:, :e]; fr[:, max(0, e - 6):e] = 236
        return fr
    return fr * (1 - u) + nxt * u


# ============================================================ sound
SR = 48000
_rs = np.random.RandomState(1048)


def _T(d):
    return np.arange(int(d * SR)) / SR


def _noise(d):
    return _rs.uniform(-1, 1, int(d * SR))


def _filt(x, kind, f):
    from scipy import signal
    return signal.sosfilt(signal.butter(2, f, kind, fs=SR, output='sos'), x)


def bp(x, lo, hi):
    return _filt(x, 'bandpass', [lo, hi])


def lp(x, f):
    return _filt(x, 'lowpass', f)


def hp(x, f):
    return _filt(x, 'highpass', f)


def _dec(d, k):
    return np.exp(-_T(d) * k)


def _sq(f, d, duty=0.5):
    ph = np.cumsum(np.full(int(d * SR), f) / SR) if np.isscalar(f) else np.cumsum(f / SR)
    return np.where((ph % 1) < duty, 1.0, -1.0)


def _tri(f, d):
    ph = np.cumsum(np.full(int(d * SR), f) / SR)
    return 2 * np.abs(2 * (ph % 1) - 1) - 1


def _sine(f, d):
    ph = np.cumsum(np.full(int(d * SR), f) / SR) if np.isscalar(f) else np.cumsum(f / SR)
    return np.sin(2 * np.pi * ph)


def _ps(*xs):
    n = max(len(x) for x in xs)
    out = np.zeros(n)
    for x in xs:
        out[:len(x)] += x
    return out


def _echo(x, delays=((0.07, 0.35), (0.14, 0.18), (0.21, 0.08))):
    out = np.concatenate([x, np.zeros(int(max(dt for dt, _ in delays) * SR) + 10)])
    for dt, g in delays:
        k = int(dt * SR)
        out[k:k + len(x)] += x * g
    return out


def _add(buf, t, x, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf):
        return
    x = x[:len(buf) - i]
    buf[i:i + len(x)] += x * g


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


SFX_KINDS = ("step(snow|tile|wood|stone), beep, buzz (néon), creak (porte qui s'ouvre), thud (porte qui se ferme), "
             "scurry (trottinement), slam (porte qui claque), chime (clochette), whisper (souffle), boing, hop, boop "
             "(stéthoscope), paper, hit (coup grave), drip (goutte), clank (métal), reveal (accord dissonant + grave), "
             "static (neige d'écran), crt (sifflement d'écran), switch (interrupteur), key (touche de clavier), "
             "breath (respiration jusqu'à la fin de la scène)")


def sfx(kind, p=None):
    T, noise, dec, sq, tri, sine = _T, _noise, _dec, _sq, _tri, _sine
    if kind == 'step':
        if p == 'snow':
            x = bp(noise(0.11), 1200, 6000) * dec(0.11, 30)
            x += (_rs.rand(len(x)) > 0.985) * _rs.uniform(-1, 1, len(x)) * dec(0.11, 20) * 0.8
            return x * 0.32
        if p == 'tile':
            return _echo(_ps(hp(noise(0.015), 2500) * dec(0.015, 200), sine(1700, 0.04) * dec(0.04, 120) * 0.5)) * 0.3
        if p == 'stone':
            return lp(noise(0.08), 400) * dec(0.08, 40) * 0.5
        return (sine(105, 0.09) * dec(0.09, 45) + lp(noise(0.09), 600) * dec(0.09, 60)) * 0.35
    if kind == 'beep':
        return sq(990 if p else 1320, 0.022, 0.5) * dec(0.022, 60) * 0.05
    if kind == 'buzz':
        x = sq(120, 0.14, 0.3) * 0.5 + hp(noise(0.14), 3000) * (_rs.rand(int(0.14 * SR)) > 0.9)
        return x * dec(0.14, 12) * 0.05
    if kind == 'creak':
        d = 0.8; f = 260 + 220 * T(d) / d + 25 * np.sin(T(d) * 60)
        return sq(f, d, 0.15) * np.sin(np.pi * T(d) / d) * 0.06
    if kind == 'thud':
        return (sine(62, 0.4) * dec(0.4, 9) + lp(noise(0.4), 300) * dec(0.4, 20)) * 0.6
    if kind == 'scurry':
        out = np.zeros(int(0.4 * SR))
        for k in range(9):
            _add(out, k * 0.04, hp(noise(0.012), 1500) * dec(0.012, 300), 0.4)
        return out * 0.5
    if kind == 'slam':
        x = lp(noise(0.5), 1500) * dec(0.5, 14) + sine(55, 0.5) * dec(0.5, 6)
        return _echo(x, ((0.09, 0.5), (0.2, 0.3), (0.33, 0.15))) * 0.9
    if kind == 'chime':
        d = 2.2
        return sum(sine(f, d) * dec(d, k) * g for f, k, g in ((1568, 2.2, 0.5), (2349, 3.0, 0.3), (3136, 4.0, 0.2), (4186, 6, 0.1))) * 0.35
    if kind == 'whisper':
        d = 1.2
        return bp(noise(d), 600, 2400) * (T(d) / d) ** 2 * 0.12
    if kind in ('boing', 'hop'):
        d = 0.07; f = 220 + 400 * T(d) / d
        return sq(f, d, 0.25) * dec(d, 25) * (0.06 if kind == 'boing' else 0.04)
    if kind == 'boop':
        return sine(660, 0.12) * dec(0.12, 25) * 0.15
    if kind == 'paper':
        d = 0.25
        return bp(noise(d), 2000, 7000) * (0.5 + 0.5 * np.sin(T(d) * 90)) * dec(d, 8) * 0.12
    if kind == 'hit':
        d = 1.6
        return (sine(44, d) * dec(d, 2.5) + lp(noise(d), 200) * dec(d, 6)) * 0.9
    if kind == 'drip':
        d = 0.08; f = 1500 - 700 * T(d) / d
        return _echo(sine(f, d) * dec(d, 50), ((0.11, 0.4), (0.24, 0.2), (0.4, 0.1))) * 0.18
    if kind == 'clank':
        d = 0.5
        return sum(sine(f, d) * dec(d, k) for f, k in ((520, 9), (1340, 12), (2210, 16))) * 0.12
    if kind == 'reveal':
        d = 2.4
        x = (sq(mtof(57), d, 0.25) + sq(mtof(58), d, 0.25) + sq(mtof(45), d, 0.5)) * dec(d, 1.4) * 0.07
        return x + sine(38, d) * dec(d, 1.6) * 0.9 + lp(noise(d), 500) * dec(d, 4) * 0.3
    if kind == 'static':
        return hp(noise(0.35), 800) * dec(0.35, 6) * 0.12
    if kind == 'crt':
        d = 4.0
        return sine(7800, d) * 0.004 + bp(noise(d), 3000, 6000) * 0.01
    if kind == 'switch':
        return _ps(hp(noise(0.02), 2000) * dec(0.02, 150), sine(140, 0.06) * dec(0.06, 50)) * 0.5
    if kind == 'key':
        return _ps(hp(noise(0.012), 3000) * dec(0.012, 250), sine(210, 0.05) * dec(0.05, 70) * 0.6, sine(4200, 0.01) * 0.2) * 0.35
    return np.zeros(1)


def _note(buf, t, m, d, kind='sq', g=0.1, duty=0.25, rel=12, vib=0.0):
    f = mtof(m)
    if vib:
        f = f * (1 + vib * np.sin(_T(d) * 2 * np.pi * 5.5))
    if kind == 'sq':
        x = _sq(f, d, duty)
    elif kind == 'tri' and np.isscalar(f):
        x = _tri(f, d)
    else:
        x = _sine(f, d)
    a = np.minimum(1, _T(d) / 0.008) * np.exp(-_T(d) * rel / max(d, 0.05) * 0.25)
    rl = min(len(a), int(0.02 * SR))
    a[len(a) - rl:] *= np.linspace(1, 0, rl)
    _add(buf, t, x * a, g)


def _music(buf, style, a, b, root):
    """Chiptune sections. root = semitone shift from D minor (vary it per episode)."""
    if style == 'curious':             # melancholic, curious: D minor 92 bpm, triangle arps + thin square lead
        bt = 60 / 92
        chords = [(50, 53, 57), (46, 50, 53), (41, 45, 48), (45, 49, 52)]
        mel = [74, 77, 81, 79, 77, 76, 74, None, 72, 74, 76, 77, 76, None, 69, None]
        k = 0
        while a + k * bt / 2 < b - 0.05:
            t = a + k * bt / 2
            ch = chords[(k // 16) % 4]
            _note(buf, t, ch[k % 3] - 12 + root, bt / 2 * 0.95, 'tri', 0.10, rel=6)
            if k % 2 == 0 and k >= 8:
                m = mel[(k // 2) % 16]
                if m:
                    _note(buf, t, m + root, bt * 0.9, 'sq', 0.025, duty=0.125, rel=5, vib=0.004)
            k += 1
    elif style == 'box':               # cute music box (major), quiet
        t, i = a, 0
        box = [84, 88, 91, 88, 86, 89, 93, 89, 84, 88, 91, 96]
        while t < b - 0.05:
            _note(buf, t, box[i % len(box)] + root, 0.35, 'tri', 0.035, rel=18)
            t += 0.3; i += 1
    elif style == 'dark':              # minor, slow 70 bpm, heavy sine bass, detuned held chord, minor-second sting
        bt = 60 / 70
        bass = [38, 38, 34, 33]
        k = 0
        while a + k * bt < b - 0.05:
            t = a + k * bt
            m = bass[(k // 4) % 4] + root
            _note(buf, t, m, bt * 0.95, 'sine', 0.30, rel=4)
            _note(buf, t, m + 12, bt * 0.5, 'sq', 0.03, duty=0.5, rel=10)
            if k % 8 == 0:
                for mm in (50, 53, 57):
                    _note(buf, t, mm + root, min(bt * 7.5, b - t), 'sq', 0.010, duty=0.5, rel=0.5, vib=0.003)
            if k % 8 == 6:
                _note(buf, t, 81 + root, bt * 1.5, 'sq', 0.018, duty=0.125, rel=3, vib=0.01)
                _note(buf, t + bt * 0.75, 82 + root, bt * 1.2, 'sq', 0.014, duty=0.125, rel=3, vib=0.01)
            k += 1
    # 'silence' and 'cut': nothing


def _ambience(buf, kind, a, b):
    d = b - a
    if d <= 0.05:
        return
    T = _T(d)
    f = np.minimum(1, np.minimum(T / 0.6, (d - T) / 0.5))
    if kind == 'wind':
        w = lp(_noise(d), 500) * (0.5 + 0.35 * np.sin(T * 0.7) + 0.15 * np.sin(T * 2.3))
        w += bp(_noise(d), 900, 1800) * 0.15 * (0.5 + 0.5 * np.sin(T * 0.37))
        _add(buf, a, w * f, 0.35)
    elif kind in ('hum', 'muffled'):
        h = _sine(50, d) * 0.6 + _sine(100, d) * 0.3 + _sq(150, d, 0.5) * 0.02 + lp(_noise(d), 250) * 0.5
        _add(buf, a, h * f, 0.08)
    elif kind == 'rain':
        _add(buf, a, hp(_noise(d), 1500) * 0.25 * f, 0.3)
    elif kind == 'forest':
        _add(buf, a, lp(_noise(d), 900) * (0.4 + 0.2 * np.sin(T * 0.5)) * f, 0.25)
    # 'none': silence


def soundtrack(sound, starts, durs, events, total):
    """Builds (bed, dry) at 48 kHz from the episode's SOUND description and the recorded events.

    SOUND = {
      "surface":  [per scene: "snow" | "tile" | "wood" | "stone"],          (footsteps)
      "ambience": [per scene: "wind" | "hum" | "muffled" | "rain" | "forest" | "none"],
      "music":    [(scene, t, "curious" | "box" | "dark" | "silence" | "cut"), ...]  each runs until the next;
                  "cut" silences music, ambience and sound effects (voice, keys and drips stay),
      "root":     semitone shift of the music (vary from one episode to the next, e.g. -3..+4),
    }
    'muffled' scenes are low-passed (only breath and drips stay clear)."""
    N = int(total * SR) + SR
    bed, dry = np.zeros(N), np.zeros(N)
    root = int(sound.get("root", 0))
    secs = sorted((starts[s] + t, st) for s, t, st in sound.get("music", []))
    cut_at = None
    for i, (a, st) in enumerate(secs):
        b = secs[i + 1][0] if i + 1 < len(secs) else total
        if st == 'cut' and cut_at is None:
            cut_at = a
        _music(bed, st, a, b, root)
    amb = sound.get("ambience", [])
    for i, k in enumerate(amb[:len(starts)]):
        _ambience(bed, k, starts[i], starts[i] + durs[i])
    for (s, t, kind, p) in events:
        at = starts[s] + t
        if kind == 'breath':
            d = max(0.1, starts[s] + durs[s] - at)
            env = np.maximum(0, np.sin(_T(d) * 2 * np.pi * 0.42)) ** 2
            _add(dry, at, bp(_noise(d), 300, 1100) * env * 0.10)
        elif kind in ('drip', 'key'):
            _add(dry, at, sfx(kind, p))
        else:
            _add(bed, at, sfx(kind, p))
    q = SR // 4
    for i, k in enumerate(amb[:len(starts)]):
        if k != 'muffled':
            continue
        m0, m1 = int(starts[i] * SR), int((starts[i] + durs[i]) * SR)
        a0, a1 = max(0, m0 - q), min(N, m1 + q)
        seg = bed[a0:a1].copy()
        mf = lp(lp(seg, 500), 500) * 1.6
        ramp = np.ones(len(seg))
        ramp[:m0 - a0] = np.linspace(0, 1, m0 - a0)
        ramp[len(seg) - (a1 - m1):] = np.linspace(1, 0, a1 - m1)
        bed[a0:a1] = seg * (1 - ramp) + mf * ramp
    if cut_at is not None:
        bed[int(cut_at * SR):] = 0
    return bed[:int(total * SR)], dry[:int(total * SR)]


def mix_with_voice(voice, bed, dry):
    """Voice on top; music, ambience and effects ducked under it (about -55 %)."""
    n = len(voice)
    bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]
    dry = np.pad(dry, (0, max(0, n - len(dry))))[:n]
    env = lp(np.abs(voice), 6)
    env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1)
    out = voice + bed * (1 - 0.55 * env) * 0.55 + dry * 0.8
    return out / max(1e-6, np.abs(out).max()) * 0.95
