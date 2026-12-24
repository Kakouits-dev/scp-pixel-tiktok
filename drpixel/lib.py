"""Pixel-art engine: 180x320 native canvas, upscaled x6 to 1080x1920."""
import math, random
import numpy as np
from PIL import Image, ImageDraw

W, H = 180, 320
SCALE = 6
FPS = 30

# ---------------- palette ----------------
OUT = (22, 18, 36, 255)           # outline
P = dict(
    skin=(236, 184, 140), skin_d=(198, 132, 98), skin_l=(250, 212, 176),
    hair=(112, 98, 92), hair_d=(78, 66, 64), hair_l=(150, 138, 130),
    coat=(244, 246, 250), coat_d=(186, 196, 214), coat_dd=(140, 152, 178),
    scrub=(46, 168, 160), scrub_d=(28, 120, 122),
    shoe=(92, 58, 44), shoe_l=(130, 88, 64),
    steth=(60, 64, 80), silver=(206, 214, 228), silver_l=(255, 255, 255),
    red=(226, 58, 70), red_d=(160, 32, 52),
    lens=(190, 230, 255), frame=(40, 36, 56),
    mous=(92, 70, 62), pen=(70, 110, 220),
    # patient
    hood=(242, 128, 46), hood_d=(196, 86, 30), jean=(66, 92, 170), jean_d=(44, 64, 128),
    cap=(54, 70, 160), cap_d=(36, 46, 110), hair2=(70, 44, 34), snk=(240, 240, 240),
    cast=(250, 250, 244), cast_d=(206, 206, 200),
    # nurse
    pink=(236, 120, 160), pink_d=(186, 80, 120), hair3=(40, 30, 40),
)


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


def new(w, h, col=(0, 0, 0, 0)):
    return Image.new("RGBA", (w, h), col)


def outline(img, col=OUT, diag=False):
    """Add a 1px outline around opaque pixels (on a copy with 1px margin kept)."""
    a = np.array(img)
    alpha = a[:, :, 3] > 0
    m = np.zeros_like(alpha)
    m[1:, :] |= alpha[:-1, :]
    m[:-1, :] |= alpha[1:, :]
    m[:, 1:] |= alpha[:, :-1]
    m[:, :-1] |= alpha[:, 1:]
    if diag:
        m[1:, 1:] |= alpha[:-1, :-1]
        m[:-1, :-1] |= alpha[1:, 1:]
        m[1:, :-1] |= alpha[:-1, 1:]
        m[:-1, 1:] |= alpha[1:, :-1]
    edge = m & ~alpha
    a[edge] = col
    return Image.fromarray(a)


def paste(dst, src, x, y):
    dst.alpha_composite(src, (int(round(x)), int(round(y))))


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def mix(c1, c2, t):
    return tuple(int(round(lerp(c1[i], c2[i], t))) for i in range(3))


def vgrad(w, h, stops):
    """stops: list of (pos0..1, rgb)."""
    img = Image.new("RGBA", (w, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            if stops[i][0] <= t <= stops[i + 1][0]:
                u = (t - stops[i][0]) / max(1e-6, stops[i + 1][0] - stops[i][0])
                c = mix(stops[i][1], stops[i + 1][1], u)
                break
        # ordered dither between bands for retro look
        for x in range(w):
            px[x, y] = c + (255,)
    return img


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def dither_grad(w, h, stops, levels=10):
    """Banded gradient with Bayer dithering (retro)."""
    ys = np.linspace(0, 1, h)
    cols = np.zeros((h, 3))
    for yi, t in enumerate(ys):
        for i in range(len(stops) - 1):
            if stops[i][0] <= t <= stops[i + 1][0]:
                u = (t - stops[i][0]) / max(1e-6, stops[i + 1][0] - stops[i][0])
                cols[yi] = np.array(stops[i][1]) * (1 - u) + np.array(stops[i + 1][1]) * u
                break
    tpos = (ys * (levels - 1))[:, None] + BAYER[np.arange(h) % 4][:, np.arange(w) % 4] - 0.5
    idx = np.clip(np.round(tpos), 0, levels - 1) / (levels - 1)
    # map quantised t back through the stops
    out = np.zeros((h, w, 4), np.uint8)
    out[:, :, 3] = 255
    lut_t = np.linspace(0, 1, h)
    for c in range(3):
        out[:, :, c] = np.interp(idx, lut_t, cols[:, c]).astype(np.uint8)
    return Image.fromarray(out)


def glow(dst, cx, cy, r, col, strength=0.5):
    """Halo de lumière : dégradé continu et tramé (plus d'anneaux visibles)."""
    x0, y0 = max(0, int(cx - r)), max(0, int(cy - r))
    x1, y1 = min(dst.width, int(cx + r) + 2), min(dst.height, int(cy + r) + 2)
    if r <= 0 or x1 <= x0 or y1 <= y0 or strength <= 0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    f = np.clip(1 - np.hypot(xx - cx, yy - cy) / r, 0, 1) ** 1.6
    s = min(1.0, strength)
    pic = 1 - (1 - .25 * s) * (1 - .5 * s) * (1 - .75 * s)
    n = 10
    q = np.floor(f * n + BAYER[yy % 4, xx % 4]) / n
    lay = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    lay[:, :, :3] = np.array(col[:3], np.uint8)
    lay[:, :, 3] = np.clip(q * pic * 255, 0, 255).astype(np.uint8)
    dst.alpha_composite(Image.fromarray(lay), (x0, y0))


def upscale(img):
    a = np.array(img.convert("RGB"))
    return np.repeat(np.repeat(a, SCALE, axis=0), SCALE, axis=1)


# ---------------- pixel font 5x7 ----------------
GL = {
 'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
 'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
 'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
 'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
 'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
 'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
 'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
 'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
 'I': ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
 'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
 'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
 'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
 'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
 'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
 'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
 'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
 'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
 'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
 'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
 'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
 'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
 'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
 'W': ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
 'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
 'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
 'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
 '0': ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
 '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
 '2': ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
 '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
 '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
 '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
 '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
 '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
 '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
 '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
 ':': ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
 '.': ["00000", "00000", "00000", "00000", "00000", "00100", "00100"],
 '-': ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
 '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
 '?': ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
 "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
 ' ': ["00000"] * 7,
 '+': ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
 '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
 '#': ["11111", "11111", "11111", "11111", "11111", "11111", "11111"],
 '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
 ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
 ',': ["00000", "00000", "00000", "00000", "00110", "00100", "01000"],
}
ACC = {'É': ('E', 'acute'), 'È': ('E', 'grave'), 'Ê': ('E', 'circ'), 'À': ('A', 'grave'),
       'Â': ('A', 'circ'), 'Ç': ('C', 'ced'), 'Ô': ('O', 'circ'), 'Î': ('I', 'circ'), 'Û': ('U', 'circ')}


def text_img(s, col, shadow=None, scale=1):
    s = s.upper()
    w = len(s) * 6 - 1
    img = new(w + 2, 12)
    px = img.load()
    for i, ch in enumerate(s):
        base, acc = (ACC[ch] if ch in ACC else (ch, None))
        g = GL.get(base, GL[' '])
        ox, oy = i * 6, 3
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == '1':
                    px[ox + c, oy + r] = rgba(col)
        if acc == 'acute':
            px[ox + 3, oy - 2] = rgba(col); px[ox + 2, oy - 1] = rgba(col)
        elif acc == 'grave':
            px[ox + 1, oy - 2] = rgba(col); px[ox + 2, oy - 1] = rgba(col)
        elif acc == 'circ':
            px[ox + 2, oy - 2] = rgba(col); px[ox + 1, oy - 1] = rgba(col); px[ox + 3, oy - 1] = rgba(col)
        elif acc == 'ced':
            px[ox + 2, oy + 7] = rgba(col); px[ox + 1, oy + 8] = rgba(col)
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    if shadow:
        out = outline(img, rgba(shadow), diag=True)
        sh = new(out.width + 1, out.height + 1)
        sh.alpha_composite(Image.fromarray(np.where(np.array(out)[:, :, 3:4] > 0,
                                                    np.array(rgba(shadow), np.uint8), 0).astype(np.uint8)), (1, 1))
        sh.alpha_composite(out)
        return sh
    return img


def caption(dst, s, t_in, t, y=22, col=(255, 255, 255), box=(22, 18, 36), accent=(46, 168, 160), typed=True):
    """Retro caption box with typewriter reveal."""
    if t < t_in:
        return
    k = t - t_in
    n = len(s) if not typed else min(len(s), int(k * 24) + 1)
    shown = s[:n]
    full = text_img(s, col)
    timg = text_img(shown, col)
    bw = full.width + 10
    bx = (W - bw) // 2
    pop = ease_out(k / 0.18)
    h = int(round(14 * pop))
    if h < 2:
        return
    d = ImageDraw.Draw(dst)
    yy = y + (14 - h) // 2
    d.rectangle([bx - 1, yy - 1, bx + bw, yy + h], fill=rgba(OUT[:3]))
    d.rectangle([bx, yy, bx + bw - 1, yy + h - 1], fill=rgba(box))
    d.rectangle([bx, yy + h - 2, bx + bw - 1, yy + h - 1], fill=rgba(accent))
    if pop > 0.95:
        paste(dst, timg, bx + 4, y)
        if n < len(s) and int(k * 8) % 2 == 0:
            d.rectangle([bx + 4 + timg.width - 1, y + 3, bx + 4 + timg.width + 2, y + 9], fill=rgba(accent))


def iris(img, t, dur, cx=None, cy=None, opening=True):
    """Retro circular iris wipe (black outside)."""
    k = ease(t / dur) if opening else 1 - ease(t / dur)
    if k >= 0.999:
        return img
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    R = k * math.hypot(W, H) * 0.62
    yy, xx = np.mgrid[0:H, 0:W]
    m = (xx - cx) ** 2 + (yy - cy) ** 2 > R * R
    a = np.array(img)
    a[m] = (10, 8, 18, 255)
    return Image.fromarray(a)


def letterbox_flash(img, k, col=(255, 255, 255)):
    if k <= 0:
        return img
    lay = new(W, H, rgba(col, int(255 * clamp(k))))
    img.alpha_composite(lay)
    return img


# ---------------- drawing helpers
FLIP = Image.FLIP_LEFT_RIGHT


class DR:
    """ImageDraw wrapper that alpha-blends translucent fills onto RGBA images."""
    def __init__(self, im):
        self.im = im
        self.d = ImageDraw.Draw(im)

    def __getattr__(self, name):
        f = getattr(self.d, name)

        def call(*a, **k):
            col = k.get('fill') if k.get('fill') is not None else k.get('outline')
            if isinstance(col, tuple) and len(col) == 4 and col[3] < 255:
                lay = Image.new('RGBA', self.im.size, (0, 0, 0, 0))
                getattr(ImageDraw.Draw(lay), name)(*a, **k)
                self.im.alpha_composite(lay)
            else:
                f(*a, **k)
        return call


def rng(seed):
    return random.Random(seed)


