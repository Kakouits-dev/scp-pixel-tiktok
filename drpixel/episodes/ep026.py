"""Dr Pixel - Épisode 26 : « Ne cligne pas des yeux » (SCP-173, The Sculpture). FORMAT v3 « horreur rétro ».
La sculpture est un dessin original fait d'après le texte de l'article (béton, fers à béton, traces de peinture) :
elle ne reprend pas l'ancienne photo de la page, retirée du wiki.
SCP-173 by Moto42, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from lib import BAYER
from chars import portrait, limb
import fx
from fx import doctor, caption, typewriter, once, auto_blink, ground_shadow, snow_layers, smoke, crop2, shake, crt

FORMAT = "v3"

RED = (226, 58, 70)
AMBER = (255, 190, 80)
TEAL = (92, 176, 176)
ORANGE = (214, 122, 62)
BLACK = (8, 6, 12)
CONC, CONC_D, CONC_L = (150, 146, 142), (96, 92, 96), (188, 184, 174)
RUST = (124, 74, 52)

# ------------------------------------------------------------ one extra sound for this episode: stone dragged on stone
_base_sfx = fx.sfx


def _sfx(kind, p=None):
    if kind != 'scrape':
        return _base_sfx(kind, p)
    d = p or 0.9
    T = fx._T(d)
    grit = 0.45 + 0.55 * np.abs(np.sin(T * 2 * np.pi * (11 + 5 * np.sin(T * 7)))) ** 3
    env = np.minimum(1, T / 0.05) * np.minimum(1, (d - T) / 0.12)
    return (fx.bp(fx._noise(d), 160, 900) * 0.9 + fx.bp(fx._noise(d), 1800, 3600) * 0.22) * grit * env * 0.75


fx.sfx = _sfx


# ============================================================ the sculpture
POSES = {   # each arm: shoulder, elbow, hand (unit coordinates, feet at y=96, it faces left)
    'rest': (((17, 42), (11, 56), (13, 70)), ((44, 40), (50, 54), (47, 69))),
    'reach': (((17, 42), (5, 40), (-7, 32)), ((44, 40), (50, 54), (47, 69))),
    'grab': (((17, 42), (4, 38), (-8, 26)), ((44, 40), (24, 46), (-6, 36))),
    'up': (((17, 42), (4, 28), (8, 10)), ((44, 40), (56, 28), (52, 10))),
}
OX = 14


@lru_cache(maxsize=64)
def statue(s=1.0, pose='rest', back=False):
    """Rough humanoid block of poured concrete held by rebar. Returns outlined RGBA, feet on the last row but one."""
    w, h = int(74 * s) + 2, int(98 * s) + 2
    img = new(w, h); d = ImageDraw.Draw(img)

    def q(pts):
        return [((x + OX) * s, y * s) for x, y in pts]

    def bar(pts, wd=2.0, col=RUST):
        d.line(q(pts), fill=rgba(col), width=max(1, int(round(wd * s))), joint='curve')

    def arm(a):
        bar(a, 2.4)
        (x0, y0), (x1, y1), (x2, y2) = a
        mx, my = (x1 * 0.7 + x2 * 0.3), (y1 * 0.7 + y2 * 0.3)
        d.polygon(q([(mx - 4, my - 3), (mx + 2, my - 5), (mx + 5, my + 1), (mx + 1, my + 5), (mx - 4, my + 3)]), fill=rgba(CONC))
        ang = math.atan2(y2 - y1, x2 - x1)
        for k in (-0.55, 0.0, 0.5):                       # three bent rods instead of fingers
            ex, ey = x2 + math.cos(ang + k) * 6, y2 + math.sin(ang + k) * 6
            bar([(x2, y2), (ex, ey), (ex + math.cos(ang + k + 1.0) * 3, ey + math.sin(ang + k + 1.0) * 3)], 1.2, (150, 92, 62))
    A = POSES[pose]
    arm(A[1])
    for pts in ([(24, 14), (21, 4), (24, 1)], [(31, 12), (33, 2)], [(37, 14), (43, 6), (46, 8)]):
        bar(pts, 1.4)
    bar([(26, 38), (25, 32)], 3); bar([(34, 38), (35, 32)], 3)
    d.polygon(q([(20, 74), (29, 74), (28, 96), (15, 96), (16, 88)]), fill=rgba(CONC))
    d.polygon(q([(31, 74), (41, 74), (44, 86), (46, 96), (32, 96)]), fill=rgba(CONC))
    d.polygon(q([(16, 38), (30, 35), (45, 37), (47, 54), (41, 76), (19, 76), (13, 55)]), fill=rgba(CONC))
    d.polygon(q([(19, 16), (33, 11), (43, 18), (41, 33), (26, 36), (17, 27)]), fill=rgba(CONC_L))
    arr = np.array(img).astype(np.float32)
    m = arr[:, :, 3] > 0
    r = np.random.RandomState(173)
    cell = max(1, int(round(s)))
    n1 = r.uniform(0.86, 1.1, (h // cell + 1, w // cell + 1))
    n1 = np.repeat(np.repeat(n1, cell, 0), cell, 1)[:h, :w]
    big = max(2, int(7 * s))
    n2 = r.uniform(0.86, 1.08, (h // big + 1, w // big + 1))
    n2 = np.repeat(np.repeat(n2, big, 0), big, 1)[:h, :w]
    side = np.interp(np.arange(w) / s, [OX + 12, OX + 26, OX + 48], [1.12, 1.0, 0.62])[None, :]
    arr[:, :, :3] = np.clip(arr[:, :, :3] * (n1 * n2 * side)[:, :, None], 0, 255)
    img = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(img)
    lay = new(w, h); ld = ImageDraw.Draw(lay)
    # faded spray paint: one band on the head, a crooked cross on the chest, drips
    ld.polygon(q([(16, 24), (43, 19), (42, 24), (17, 30)]), fill=rgba(TEAL, 190))
    for x, l in ((21, 7), (28, 10), (36, 6)):
        ld.line(q([(x, 26), (x, 26 + l)]), fill=rgba(TEAL, 170), width=max(1, int(s)))
    if not back:
        ld.line(q([(22, 44), (38, 58)]), fill=rgba(ORANGE, 190), width=max(1, int(2.5 * s)))
        ld.line(q([(38, 45), (24, 59)]), fill=rgba(ORANGE, 160), width=max(1, int(2.5 * s)))
        ld.line(q([(33, 54), (33, 68)]), fill=rgba(ORANGE, 150), width=max(1, int(s)))
    la = np.array(lay); la[~m] = 0
    keep = r.rand(h // cell + 1, w // cell + 1) > 0.2
    keep = np.repeat(np.repeat(keep, cell, 0), cell, 1)[:h, :w]
    la[~keep] = 0
    img.alpha_composite(Image.fromarray(la)); d = ImageDraw.Draw(img)
    dark = rgba((44, 38, 44))
    if not back:                                          # no face: two uneven drill holes and a crack
        for x, y, k in ((22.5, 24, 2.3), (33, 22.5, 1.5)):
            d.ellipse([(x - k + OX) * s, (y - k) * s, (x + k + OX) * s, (y + k) * s], fill=rgba((14, 10, 16)))
        d.line(q([(28, 12), (27, 18), (29, 23), (26, 29), (28, 35)]), fill=dark, width=max(1, int(0.7 * s)))
    d.line(q([(17, 48), (23, 52), (22, 60), (29, 66), (27, 75)]), fill=dark, width=max(1, int(0.7 * s)))
    d.line(q([(44, 60), (38, 63), (39, 70)]), fill=dark, width=max(1, int(0.7 * s)))
    arm(A[0])
    return outline(img)


def put_statue(img, x, gy, s=1.0, pose='rest', back=False, shadow=True, light_x=90, dark=0.0):
    """x = body centre, gy = ground line."""
    spr = statue(round(s, 2), pose, back)
    if shadow:
        ground_shadow(img, x, gy, 40 * s, light_x=light_x, strength=120)
    paste_c(img, spr, x - (30 + OX) * s, gy - 97 * s)


def paste_c(dst, src, x, y):
    """paste with clipping on every side."""
    x, y = int(round(x)), int(round(y))
    sx, sy = max(0, -x), max(0, -y)
    if sx >= src.width or sy >= src.height or x >= dst.width or y >= dst.height:
        return
    dst.alpha_composite(src.crop((sx, sy, src.width, src.height)), (max(0, x), max(0, y)))


# ============================================================ guards, light, eyelids
def guard(uni=(58, 74, 112), phase=None, arm=(10, -14), blink=False, mouth=False, bob=0, torch=True):
    """Foundation guard facing right, same canvas as the doctor (36x66, feet at 63)."""
    img = new(44, 66); d = ImageDraw.Draw(img)
    cx, by = 17, 3 + bob
    dk = mix(uni, (0, 0, 0), 0.35)
    s = 0 if phase is None else math.sin(phase * 2 * math.pi)
    for hip, an, c in ((cx - 2, 90 + s * 20, dk), (cx + 2, 90 - s * 20, uni)):
        _, (ex, ey) = limb(d, hip, by + 42, an, 8, 0 if phase is None else 8, 8, 5, c)
        d.rectangle([ex - 2, min(60, ey), ex + 4, min(62, ey + 2)], fill=rgba((30, 28, 34)))
    limb(d, cx - 5, by + 24, 95 + s * 20, 9, -12, 8, 4, dk)
    d.rounded_rectangle([cx - 8, by + 21, cx + 8, by + 44], radius=3, fill=rgba(uni))
    d.rounded_rectangle([cx - 7, by + 22, cx + 7, by + 37], radius=2, fill=rgba((44, 46, 54)))
    d.rectangle([cx - 1, by + 25, cx + 5, by + 27], fill=rgba((206, 214, 228)))
    d.rectangle([cx - 8, by + 41, cx + 8, by + 43], fill=rgba((30, 28, 34)))
    d.rectangle([cx - 1, by + 18, cx + 3, by + 22], fill=rgba(P['skin_d']))
    d.rounded_rectangle([cx - 7, by + 6, cx + 7, by + 20], radius=4, fill=rgba(P['skin']))
    d.rounded_rectangle([cx - 9, by, cx + 8, by + 9], radius=5, fill=rgba(mix(uni, (20, 20, 26), 0.4)))
    d.rectangle([cx - 9, by + 7, cx - 5, by + 15], fill=rgba(mix(uni, (20, 20, 26), 0.4)))
    d.rectangle([cx - 9, by + 8, cx + 10, by + 9], fill=rgba((30, 28, 34)))
    if blink:
        d.line([cx + 1, by + 12, cx + 3, by + 12], fill=rgba(P['skin_d'])); d.line([cx + 5, by + 12, cx + 7, by + 12], fill=rgba(P['skin_d']))
    else:
        for ex in (cx + 1, cx + 5):
            d.rectangle([ex, by + 11, ex + 2, by + 13], fill=rgba((250, 250, 250))); d.rectangle([ex + 2, by + 11, ex + 2, by + 13], fill=rgba(OUT[:3]))
    if mouth:
        d.rectangle([cx + 3, by + 16, cx + 5, by + 18], fill=rgba(P['red_d']))
    else:
        d.line([cx + 3, by + 17, cx + 6, by + 17], fill=rgba(P['skin_d']))
    _, (hx, hy) = limb(d, cx + 4, by + 25, arm[0], 9, arm[1], 8, 4, uni, dk)
    d.ellipse([hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5], fill=rgba(P['skin']))
    if torch:
        d.rectangle([hx, hy - 1, hx + 6, hy + 1], fill=rgba((40, 40, 48))); d.rectangle([hx + 6, hy - 2, hx + 8, hy + 2], fill=rgba((255, 240, 190)))
    return outline(img), (hx + 8, hy)


GA, GB = (58, 76, 116), (116, 66, 54)
_yy, _xx = np.mgrid[0:H, 0:W]
_BAY = BAYER[_yy % 4, _xx % 4]


def light(img, lights, amb):
    """Multiplicative light, 7 dithered steps. lights: (x, y, radius, (r, g, b))."""
    m = np.ones((H, W, 3), np.float32) * np.array(amb, np.float32)
    for (x, y, r, c) in lights:
        k = np.clip(1 - np.sqrt((_xx - x) ** 2 + (_yy - y) ** 2) / r, 0, 1)
        k = np.clip(np.floor(k * 7 + _BAY) / 7, 0, 1)
        m += k[:, :, None] * np.array(c, np.float32)
    a = np.array(img).astype(np.float32)
    a[:, :, :3] = np.clip(a[:, :, :3] * np.minimum(m, 1.3), 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def lids(img, k):
    """Eyelids seen from inside: k = 0 open, 1 shut."""
    if k <= 0:
        return img
    a = np.array(img)
    u = (_xx - W / 2) / (W / 2)
    half = (1 - k) * (170 - 60 * u * u * 1.4)
    a[np.abs(_yy - H / 2) > half] = (12, 6, 10, 255)
    edge = np.abs(np.abs(_yy - H / 2) - half) < 3
    a[edge] = (46, 20, 24, 255)
    return Image.fromarray(a)


def blink_k(t, at, d=0.26):
    """0 -> 1 -> 0 around `at`."""
    u = (t - at) / d
    return math.sin(clamp(u) * math.pi) ** 0.6 if 0 < u < 1 else 0.0


def bubble(layer, s, x, y, tail=1):
    ti = text_img(s, (30, 24, 40)); w = ti.width + 6
    x = int(clamp(x, 3, W - w - 3)); d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x - 1, y - 1, x + w + 1, y + 15], radius=3, fill=rgba(OUT[:3]))
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=rgba((244, 242, 236)))
    tx = x + w // 2
    d.polygon([(tx - 3, y + 14), (tx + 3, y + 14), (tx - 2 * tail, y + 20)], fill=rgba((244, 242, 236)))
    paste(layer, ti, x + 3, y)


def scrape(key, t, p=0.9):
    once(('scr', key), 'scrape', p, t)


# ============================================================ sets
def concrete_wall(d, x0, y0, x1, y1, r, c0=(112, 112, 116), c1=(132, 130, 128), pw=36, ph=30):
    for y in range(y0, y1, ph):
        for x in range(x0, x1, pw):
            d.rectangle([x, y, min(x1, x + pw - 2), min(y1, y + ph - 2)], fill=rgba(mix(c0, c1, r.random())))
            d.line([x, y, min(x1, x + pw - 2), y], fill=rgba(mix(c1, (255, 255, 255), 0.12)))
            for ax, ay in ((4, 4), (pw - 7, 4)):
                if x + ax < x1 and y + ay < y1:
                    d.point((x + ax, y + ay), fill=rgba((70, 68, 76)))


def stain(d, cx, cy, w, h, seed, col=(76, 50, 40)):
    r = rng(seed)
    for i in range(16):
        x, y = cx + r.gauss(0, w * 0.3), cy + r.gauss(0, h * 0.3)
        q = r.uniform(0.12, 0.34)
        d.ellipse([x - w * q, y - h * q, x + w * q, y + h * q], fill=rgba(mix(col, (58, 42, 38), r.random())))


@lru_cache(maxsize=2)
def _cell():
    """Inside the container, side view: vault door on the left, one neon, drain, stained floor."""
    r = rng(1731)
    b = new(W, H, rgba((60, 58, 66))); d = ImageDraw.Draw(b)
    concrete_wall(d, 0, 60, W, 246, r)
    d.rectangle([0, 0, W, 58], fill=rgba((66, 64, 72)))
    for x in range(-10, W, 24):
        d.line([x, 0, 90 + (x - 90) * 0.8, 58], fill=rgba((52, 50, 58)))
    d.rectangle([0, 56, W, 62], fill=rgba((84, 82, 88)))
    d.rectangle([0, 246, W, H], fill=rgba((98, 94, 96)))
    for y in (256, 272, 296):
        d.line([0, y, W, y], fill=rgba((80, 76, 82)))
    for i in range(11):
        d.line([90 + (i - 5) * 22, 246, 90 + (i - 5) * 50, H], fill=rgba((80, 76, 82)))
    stain(d, 128, 266, 50, 14, 5); stain(d, 70, 290, 44, 12, 8); stain(d, 160, 300, 30, 12, 9)
    d.ellipse([84, 256, 104, 262], fill=rgba((36, 34, 40)))
    for x in range(86, 104, 4):
        d.line([x, 257, x, 261], fill=rgba((90, 88, 94)))
    for (x, y) in ((118, 150), (150, 128), (70, 170), (140, 200)):      # grooves in the walls
        for k in range(3):
            d.line([x + k * 4, y, x + k * 4 - 5, y + 24 + k * 3], fill=rgba((74, 70, 78)))
    d.rectangle([0, 128, 30, 246], fill=rgba((52, 56, 66)))
    d.rectangle([0, 132, 26, 246], fill=rgba((96, 104, 116)))
    for i in range(6):
        d.polygon([(0, 140 + i * 18), (26, 132 + i * 18), (26, 140 + i * 18), (0, 148 + i * 18)], fill=rgba((206, 164, 52) if i % 2 else (44, 42, 50)))
    d.rectangle([20, 186, 24, 200], fill=rgba((206, 214, 228)))
    d.rectangle([10, 118, 20, 124], fill=rgba((60, 20, 24)))
    return outline(b)


def cell(t, on=1.0, people=(), st=None, red=0.0, shadow=None, fl=True):
    """people: list of (sprite, x). st: dict for put_statue. shadow: function drawing on the wall before the characters."""
    img = _cell().copy(); d = DR(img)
    if shadow:
        shadow(img)
    d.rectangle([72, 62, 110, 68], fill=rgba((50, 50, 58)))
    d.rectangle([75, 66, 107, 69], fill=rgba(mix((70, 74, 80), (236, 250, 240), on)))
    if on > 0.3:
        d.polygon([(75, 69), (107, 69), (164, 246), (18, 246)], fill=(214, 240, 226, int(26 * on)))
    if st:
        put_statue(img, **st)
    for spr, x in people:
        ground_shadow(img, x + 18, 250, 18, light_x=90, strength=int(110 * max(0.3, on)))
        paste_c(img, spr, x, 250 - 64)
    k = on * (0.94 + 0.06 * math.sin(t * 31)) if fl else on
    img = light(img, [(91, 70, 230, (0.74 * k, 0.8 * k, 0.76 * k)), (15, 121, 60, (0.7 * red, 0.1 * red, 0.1 * red))],
                (0.26 + 0.2 * k, 0.26 + 0.21 * k, 0.36 + 0.17 * k))
    snow_layers(img, t * 0.22, 61, (0, 64, W, 250), 0.22)
    return img


@lru_cache(maxsize=2)
def _front():
    """The same cell seen from the door (one-point perspective)."""
    r = rng(1732)
    b = new(W, H, rgba((80, 78, 84))); d = ImageDraw.Draw(b)
    bx0, by0, bx1, by1 = 48, 96, 132, 206
    d.polygon([(0, 0), (W, 0), (bx1, by0), (bx0, by0)], fill=rgba((72, 70, 78)))
    d.polygon([(0, 0), (bx0, by0), (bx0, by1), (0, H)], fill=rgba((104, 102, 106)))
    d.polygon([(W, 0), (bx1, by0), (bx1, by1), (W, H)], fill=rgba((90, 88, 94)))
    d.polygon([(0, H), (bx0, by1), (bx1, by1), (W, H)], fill=rgba((108, 102, 102)))
    concrete_wall(d, bx0, by0, bx1, by1, r, (116, 114, 118), (136, 134, 132), 28, 22)
    for k in (0.33, 0.66):
        d.line([0, H * k, bx0, by0 + (by1 - by0) * k], fill=rgba((78, 76, 84)))
        d.line([W, H * k, bx1, by0 + (by1 - by0) * k], fill=rgba((70, 68, 76)))
    for x in (0.4, 0.75):
        xl, xr = bx0 * x, W - (W - bx1) * x
        yt, yb = by0 * x, H - (H - by1) * x
        d.line([xl, yt, xl, yb], fill=rgba((78, 76, 84))); d.line([xr, yt, xr, yb], fill=rgba((70, 68, 76)))
        d.line([xl, yb, xr, yb], fill=rgba((84, 78, 82)))
    stain(d, 90, 232, 60, 16, 12); stain(d, 60, 280, 70, 24, 13); stain(d, 136, 296, 50, 20, 14)
    d.polygon([(74, 40), (106, 40), (100, 78), (80, 78)], fill=rgba((40, 40, 48)))
    return outline(b)


def front(t, s, gy, pose='rest', on=1.0, x=90, back=False):
    img = _front().copy(); d = DR(img)
    d.polygon([(77, 43), (103, 43), (98, 75), (82, 75)], fill=rgba(mix((70, 74, 80), (236, 250, 240), on)))
    if on > 0.3:
        glow(img, 90, 60, 34, (220, 255, 236), 0.16 * on)
    put_statue(img, x, gy, s, pose, back, light_x=90)
    k = on * (0.92 + 0.08 * math.sin(t * 29))
    img = light(img, [(90, 90, 220, (0.8 * k, 0.86 * k, 0.8 * k))], (0.2 + 0.18 * k, 0.2 + 0.18 * k, 0.28 + 0.16 * k))
    snow_layers(img, t * 0.25, 62, (0, 0, W, H), 0.3)
    return img


# ============================================================ S1 HOOK: you blink, it is closer. Then Site-19 at night, title
class E1:
    dur = 8.8

    def __init__(self):
        r = rng(1919)
        sky = dither_grad(W, H, [(0, (10, 12, 30)), (0.5, (30, 34, 66)), (0.8, (74, 62, 88)), (1, (90, 72, 90))], 11)
        d = ImageDraw.Draw(sky)
        for i in range(46):
            d.point((r.randrange(W), r.randrange(150)), fill=rgba((170, 176, 214)))
        d.polygon([(0, 260)] + [(x, 206 + math.sin(x * 0.05) * 10 + r.randint(-2, 2)) for x in range(0, W + 8, 8)] + [(W, 260)], fill=rgba((26, 28, 48)))
        self.sky = sky
        b = new(W, H); d = ImageDraw.Draw(b)
        d.rectangle([0, 250, W, H], fill=rgba((58, 58, 68)))
        for i in range(90):
            x, y = r.randrange(W), r.randrange(254, H)
            d.line([x, y, x + r.randint(1, 6), y], fill=rgba(r.choice([(70, 70, 80), (48, 48, 58)])))
        d.polygon([(60, 250), (74, 148), (W, 132), (W, 250)], fill=rgba((104, 104, 114)))       # bunker
        d.polygon([(60, 250), (74, 148), (82, 148), (70, 250)], fill=rgba((130, 128, 134)))
        for y in range(160, 250, 18):
            d.line([72 - (y - 160) * 0.1, y, W, y - 6], fill=rgba((86, 86, 98)))
        for x in range(92, W, 26):
            d.line([x, 150, x - 3, 250], fill=rgba((86, 86, 98)))
        d.rectangle([110, 190, 150, 250], fill=rgba((40, 42, 52)))
        d.rectangle([114, 194, 146, 250], fill=rgba((84, 90, 104))); d.line([130, 194, 130, 250], fill=rgba((40, 42, 52)))
        for i in range(5):
            d.polygon([(110 + i * 8, 190), (114 + i * 8, 190), (110 + i * 8, 184), (106 + i * 8, 184)], fill=rgba((216, 172, 56)))
        d.rectangle([100, 164, 160, 178], fill=rgba((24, 24, 32)))
        b.alpha_composite(text_img("SITE-19", (240, 240, 236)), (110, 165))
        for x in (20, 48):                                    # fence posts and wire
            d.rectangle([x, 206, x + 2, 252], fill=rgba((40, 40, 50)))
        for y in (212, 222, 232, 242):
            d.line([0, y, 62, y], fill=rgba((52, 52, 64)))
        d.rectangle([6, 120, 10, 250], fill=rgba((44, 44, 54))); d.rectangle([0, 112, 18, 122], fill=rgba((60, 60, 72)))
        self.fg = outline(b)

    def frame(self, t):
        layer = new(W, H)
        if t < 3.75:                                          # POV: three blinks
            stages = ((0.0, 0.72, 212, 'rest'), (1.13, 1.25, 236, 'rest'), (2.13, 2.1, 290, 'reach'), (3.03, 4.6, 520, 'grab'))
            cur = [q for q in stages if t >= q[0]][-1]
            img = front(t, cur[1], cur[2], cur[3], x=90 + (0 if cur[1] < 4 else 14))
            k = max(blink_k(t, 1.0), blink_k(t, 2.0), blink_k(t, 2.9))
            for i, bt in enumerate((1.0, 2.0, 2.9)):
                if t >= bt:
                    scrape(i, bt, 0.45)
            if t >= 3.05:
                once('here', 'reveal', t=3.05)
                img = shake(img, t, 3)
            img = lids(img, k)
            caption(layer, "NE CLIGNE PAS DES YEUX", 0.1, t, y=286, accent=RED, glitch=True)
            z = 1 + 0.08 * (t % 1)
            return img, (z, 90, 150), layer, {'vignette': 0.55, 'tension': 0.2 + 0.25 * stages.index(cur)}
        t2 = t - 3.75
        img = self.sky.copy(); d = DR(img)
        for i in range(5):
            x = (i * 53 + t * (4 + i % 3 * 3)) % 260 - 60
            d.ellipse([x, 60 + i * 17, x + 70, 74 + i * 17], fill=(34, 34, 58, 170))
        a = -62 + math.sin(t * 0.9) * 26                      # watchtower beam
        for w_, al in ((9, 26), (5, 34)):
            p1 = (9 + math.cos(math.radians(a - w_)) * 260, 114 + math.sin(math.radians(a - w_)) * 260)
            p2 = (9 + math.cos(math.radians(a + w_)) * 260, 114 + math.sin(math.radians(a + w_)) * 260)
            d.polygon([(9, 114), p1, p2], fill=(236, 240, 200, al))
        img.alpha_composite(self.fg); d = DR(img)
        d.rectangle([7, 113, 12, 118], fill=rgba((255, 250, 210)))
        bl = 0.5 + 0.5 * math.sin(t * 5)
        d.rectangle([128, 156, 132, 160], fill=rgba(mix((80, 20, 24), (255, 70, 60), bl)))
        x = lerp(-34, 74, clamp(t2 / 3.6))
        walk = t2 < 3.6
        spr, _ = doctor(phase=(x / 26) % 1 if walk else None, prop='bag', blink=auto_blink(t, 2.3), bob=1 if 3.6 < t2 < 3.75 else 0)
        ground_shadow(img, x + 18, 256, 18, light_x=130)
        paste_c(img, spr, x, 256 - 64)
        img = light(img, [(130, 158, 90, (0.55 * bl, 0.1 * bl, 0.12 * bl)), (130, 220, 80, (0.3, 0.3, 0.24))], (0.86, 0.86, 0.96))
        snow_layers(img, t * 0.6, 19, dens=0.25)
        if t2 < 3.0:
            ti = text_img("DR PIXEL", (244, 242, 236), shadow=(22, 18, 36), scale=3)
            ty = int(lerp(-40, 54, ease_out(t2 / 0.5)) - ease((t2 - 2.4) / 0.6) * 130)
            paste_c(layer, ti, (W - ti.width) // 2, ty)
            if t2 > 0.5:
                st = text_img("ÉPISODE 26", TEAL, shadow=(22, 18, 36))
                paste_c(layer, st, (W - st.width) // 2, ty + 44)
        else:
            caption(layer, "SCP-173 - LA SCULPTURE", 3.75 + 3.1, t, y=22, accent=TEAL)
        return img, (1 + 0.4 * ease((t2 - 2.8) / 3.0), 120, 214), layer, {'vignette': 0.45, 'tension': 0.0}


# ============================================================ S2 THE WAY IN: three walkers, the sign, a sound, the vault door
class E2:
    dur = 9.4
    WW = 560

    def __init__(self):
        r = rng(219); WW = self.WW
        b = new(WW, H, rgba((70, 72, 82))); d = ImageDraw.Draw(b)
        concrete_wall(d, 0, 70, WW, 190, r, (94, 100, 110), (112, 116, 122), 46, 40)
        d.rectangle([0, 0, WW, 68], fill=rgba((48, 50, 60)))
        for y, c in ((74, (150, 84, 56)), (82, (80, 110, 120)), (90, (130, 130, 136))):
            d.rectangle([0, y, WW, y + 5], fill=rgba(c)); d.line([0, y + 1, WW, y + 1], fill=rgba(mix(c, (255, 255, 255), 0.3)))
        for x in range(20, WW, 74):
            d.rectangle([x, 70, x + 4, 100], fill=rgba((56, 58, 68)))
        d.rectangle([0, 190, WW, 250], fill=rgba((62, 66, 78)))
        for x in range(-10, WW, 20):                          # hazard band
            d.polygon([(x, 194), (x + 10, 194), (x + 4, 202), (x - 6, 202)], fill=rgba((214, 170, 54)))
        d.rectangle([0, 250, WW, H], fill=rgba((78, 78, 88)))
        for x in range(0, WW, 28):                            # grating
            d.line([x, 250, x - 30, H], fill=rgba((60, 60, 70)))
        for y in (258, 270, 290):
            d.line([0, y, WW, y], fill=rgba((60, 60, 70)))
        for i, x in enumerate(range(96, WW, 150)):
            d.rectangle([x, 128, x + 34, 150], fill=rgba((24, 24, 32)))
            b.alpha_composite(text_img("S-%d" % (17 + i), (230, 226, 210)), (x + 6, 132))
        self.bg = outline(b)
        # vault door leaves (front view) and the sign
        lf = new(90, 220); d = ImageDraw.Draw(lf)
        d.rectangle([0, 0, 89, 219], fill=rgba((104, 112, 124)))
        for y in range(10, 220, 42):
            d.rectangle([8, y, 78, y + 32], fill=rgba((90, 98, 112))); d.line([8, y, 78, y], fill=rgba((140, 148, 160)))
            for x in (12, 74):
                d.point((x, y + 4), fill=rgba((200, 204, 214)))
        for y in range(0, 220, 16):
            d.polygon([(80, y), (89, y - 6), (89, y + 2), (80, y + 8)], fill=rgba((214, 170, 54)))
        self.leaf = outline(lf)
        s = new(60, 74); d = ImageDraw.Draw(s)
        d.rectangle([0, 0, 59, 73], fill=rgba((236, 230, 210))); d.rectangle([2, 2, 57, 71], outline=rgba(RED), width=2)
        for i in range(3):                                    # three people
            x = 14 + i * 16
            d.ellipse([x - 3, 10, x + 3, 16], fill=rgba((34, 30, 44))); d.rounded_rectangle([x - 5, 18, x + 5, 32], radius=3, fill=rgba((34, 30, 44)))
        d.polygon([(12, 50), (30, 40), (48, 50), (30, 60)], fill=rgba((34, 30, 44))); d.ellipse([24, 44, 36, 56], fill=rgba((236, 230, 210)))   # an open eye
        d.ellipse([27, 47, 33, 53], fill=rgba((34, 30, 44)))
        s.alpha_composite(text_img("MIN. 3", RED), (13, 59))
        self.sign = outline(s)

    def walkers(self, t, dx):
        img = self.bg.copy(); d = DR(img)
        lx0 = [40 + i * 110 for i in range(6)]
        for i, lx in enumerate(lx0):
            on = not (i == 2 and int(t * 13) % 4 == 0)
            d.rectangle([lx, 60, lx + 24, 65], fill=rgba((250, 240, 200) if on else (90, 88, 90)))
            if on:
                d.polygon([(lx, 65), (lx + 24, 65), (lx + 50, 250), (lx - 26, 250)], fill=(255, 236, 180, 30))
            else:
                once(('bz', int(t * 3)), 'buzz')
        ph = (dx / 26) % 1
        for spr, x in ((guard(GA, phase=ph + 0.4, blink=auto_blink(t, 2.9))[0], dx + 58),
                       (doctor(phase=ph, prop='bag', blink=auto_blink(t, 2.2))[0], dx),
                       (guard(GB, phase=ph + 0.7, blink=auto_blink(t, 3.7, 1))[0], dx - 52)):
            if -60 < x < self.WW:
                ground_shadow(img, x + 18, 253, 18, strength=100); paste_c(img, spr, x, 253 - 64)
        cam = clamp(dx + 22 - W / 2, 0, self.WW - W)
        v = img.crop((int(cam), 0, int(cam) + W, H)); d = DR(v)
        for k in range(4):                                    # foreground pipes, parallax
            px = (k * 170 - cam * 1.8) % 680 - 80
            d.rectangle([px, 0, px + 14, H], fill=rgba((26, 26, 34))); d.rectangle([px + 2, 0, px + 4, H], fill=rgba((52, 52, 64)))
        rot = t * 4                                           # rotating beacon
        return light(v, [(150 - cam * 0.2 + math.cos(rot) * 60, 110, 90, (0.45, 0.08, 0.06)), (90, 160, 200, (0.4, 0.38, 0.32))], (0.62, 0.62, 0.72))

    def vault(self, t, k, shake_=False):
        """Front view of the door, k = 0 shut, 1 open."""
        img = new(W, H, rgba((70, 74, 86))); d = DR(img)
        concrete_wall(d, 0, 0, W, 250, rng(77), (84, 88, 98), (98, 102, 110), 44, 40)
        d.rectangle([0, 258, W, H], fill=rgba((72, 72, 84)))
        d.rectangle([14, 40, 166, 260], fill=rgba((30, 30, 38)))
        inner = new(152, 220, rgba((16, 14, 22))); dd = DR(inner)
        dd.polygon([(0, 220), (40, 170), (112, 170), (152, 220)], fill=rgba((44, 42, 50)))
        if k > 0.15:
            paste_c(inner, fx.silhouette(statue(1.0, 'rest'), (46, 44, 54)), 34, 88)
        img.alpha_composite(inner, (14, 40))
        o = 66 * k
        L = self.leaf.crop((0, 0, 76, 220)); R = L.transpose(FLIP)
        L = self.leaf.crop((14, 0, 90, 220)); R = L.transpose(FLIP)
        paste_c(img, L.crop((int(o), 0, 76, 220)), 14, 40); paste_c(img, R.crop((0, 0, 76 - int(o), 220)), 90 + o, 40)
        d = DR(img)
        d.rectangle([10, 34, 170, 42], fill=rgba((52, 56, 68)))
        bl = 1.0 if int(t * 5) % 2 else 0.25
        for x in (24, 152):
            d.rectangle([x, 24, x + 6, 32], fill=rgba(mix((70, 20, 24), (255, 80, 60), bl)))
        return light(img, [(27, 28, 110, (0.8 * bl, 0.14 * bl, 0.1 * bl)), (155, 28, 110, (0.8 * bl, 0.14 * bl, 0.1 * bl)), (90, 200, 160, (0.4, 0.4, 0.44))], (0.4, 0.4, 0.52))

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.45, 'tension': 0.0}
        if t < 2.7:
            img = self.walkers(t, lerp(20, 170, t / 2.7))
            caption(layer, "ZONE DE CONFINEMENT", 0.4, t, y=22, accent=AMBER)
        elif t < 4.7:                                         # cut-in on the sign, a torch passes over it
            tt = t - 2.7
            img = new(W, H); d = ImageDraw.Draw(img); concrete_wall(d, 0, 0, W, H, rng(5), (92, 98, 108), (112, 116, 122), 90, 80)
            sg = self.sign.resize((120, 148), Image.NEAREST)
            paste(img, fx.silhouette(sg, (20, 18, 28), 130), 34, 80); paste(img, sg, 30, 74)
            once('sign', 'clank', t=2.75)
            img = light(img, [(30 + 110 * ease(tt / 1.6), 120 + 40 * ease(tt / 1.8), 130, (0.9, 0.84, 0.62))], (0.3, 0.3, 0.4))
            caption(layer, "3 PERSONNES MINIMUM", 2.9, t, y=250, accent=RED)
            cam = (1 + 0.08 * tt, 90, 150)
        elif t < 6.5:                                         # something is scraping behind the door
            tt = t - 4.7
            for i in range(2):
                if tt > i * 0.75:
                    scrape(i, 4.7 + i * 0.75, 0.6)
            img = dither_grad(W, H, [(0, (40, 42, 54)), (0.6, (64, 60, 72)), (1, (44, 40, 52))], 9)
            d = DR(img)
            for y in range(20, 200, 40):
                d.line([0, y, W, y - 8], fill=rgba((36, 36, 48)))
            glow(img, 176, 110, 70, (255, 70, 50), 0.22 * (0.6 + 0.4 * math.sin(t * 10)))
            paste(img, portrait(brow='raise', blink=0.2 < tt < 0.3, mouth='neutral', bubble='?' if tt > 0.8 else None), 34, H - 142 + int(tt < 0.08))
            cam = (1 + 0.14 * ease(tt / 1.8), 90, 230); fxd['tension'] = 0.3
        else:                                                 # the door opens, they step in, it slams behind them
            tt = t - 6.5
            sl = 9.0 - 6.5
            k = ease(tt / 1.0) if tt < sl - 0.25 else 1 - ease((tt - (sl - 0.25)) / 0.25)
            once('open', 'creak', t=6.5); once('open2', 'clank', t=6.55)
            img = self.vault(t, k)
            xs = [lerp(-40, 72, ease(clamp((tt - 0.3 - i * 0.12) / 1.0))) + (i - 1) * 26 * (tt < sl) for i in range(3)]
            if tt < sl - 0.1:
                fr = clamp((tt - 1.5) / 0.8)
                ps = (guard(GA, phase=(xs[0] / 26) % 1)[0], doctor(phase=(xs[1] / 26) % 1, prop='bag')[0], guard(GB, phase=(xs[2] / 26) % 1)[0])
                for spr, x in zip(ps, xs):
                    a = np.array(spr); a[:, :, :3] = (a[:, :, :3] * (0.75 - 0.6 * fr)).astype(np.uint8); spr = Image.fromarray(a)
                    paste_c(img, spr, x, lerp(262, 252, fr) - 64)
            if tt >= sl:
                once('slam', 'slam', t=9.0)
                if tt < sl + 0.35:
                    img = shake(img, t, 3)
                smoke(img, t, 90, 262, 8, (150, 150, 160))
                caption(layer, "PORTE VERROUILLÉE", 9.2, t, y=286, accent=RED, glitch=True)
            fxd['tension'] = 0.25
            cam = (1 + 0.12 * ease(tt / 2.6), 90, 200)
        return img, cam, layer, fxd


# ============================================================ S3 FACE TO FACE: wide, macro pan, low angle EUCLIDE, stethoscope
class E3:
    dur = 9.2

    def beams(self, img, t, srcs, tx, ty):
        d = DR(img)
        for i, (x, y) in enumerate(srcs):
            jx, jy = tx + math.sin(t * 1.7 + i * 2) * 4, ty + math.cos(t * 1.3 + i) * 7
            d.polygon([(x, y - 1), (x, y + 1), (jx, jy + 24), (jx, jy - 24)], fill=(255, 240, 190, 30))
            d.ellipse([jx - 16, jy - 24, jx + 18, jy + 24], fill=(255, 240, 190, 26))

    def lowangle(self, t, tt):
        img = dither_grad(W, H, [(0, (24, 24, 32)), (0.5, (52, 50, 58)), (1, (84, 78, 80))], 10); d = DR(img)
        for k in range(-6, 7):
            d.line([90 + k * 46, H, 90 + k * 8, -80], fill=rgba((36, 34, 44)), width=2)
        for y in (60, 110, 170, 240):
            d.line([0, y, W, y], fill=rgba((40, 38, 48)))
        sw = math.sin(t * 2.0) * 10
        d.rectangle([70 + sw, 20, 110 + sw, 26], fill=rgba((236, 250, 240))); glow(img, 90 + sw, 24, 56, (210, 250, 230), 0.22)
        big = np.array(statue(2.9, 'rest'))                   # perspective: narrower towards the top
        src = Image.fromarray(big); w_, h_ = src.size
        out = src.transform((w_, h_), Image.QUAD, (-w_ * 0.16, 0, 0, h_, w_, h_, w_ * 1.16, 0), Image.NEAREST)
        paste_c(img, fx.silhouette(out, (16, 12, 20), 150), 90 - 44 * 2.9 + 10 - sw * 0.6, 326 - h_)
        paste_c(img, out, 90 - 44 * 2.9, 330 - h_)
        return light(img, [(90 + sw, 30, 260, (0.7, 0.76, 0.72))], (0.36, 0.34, 0.44))

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.45, 'tension': 0.1}
        if t < 2.5:
            g1, h1 = guard(GA, blink=False); g2, _ = guard(GB, blink=False, arm=(95, -10), torch=False)
            dspr, _ = doctor(front='down', prop='bag', mouth='open' if 0.8 < t < 1.6 else 'neutral', blink=False)
            img = cell(t, people=[(g2, 22), (dspr, 44), (g1, 66)], st=dict(x=148, gy=252, pose='rest', back=True))
            self.beams(img, t, [(66 + h1[0], 186 + h1[1])], 146, 200)
            cam = (1 + 0.2 * ease(t / 2.5), 110, 200)
            caption(layer, "SCP-173", 0.4, t, y=22, accent=TEAL, glitch=True)
        elif t < 5.0:                                         # macro pan over the material
            tt = t - 2.5
            img = new(W, H, rgba((40, 38, 46)))
            u = ease(tt / 2.4)
            paste_c(img, statue(6.0, 'rest'), lerp(-250, -150, u), lerp(-270, -40, u))
            lx = 50 + 80 * math.sin(tt * 1.6)
            img = light(img, [(lx, 150, 150, (1.0, 0.94, 0.72))], (0.2, 0.2, 0.28))
            snow_layers(img, t * 0.3, 63, dens=0.4)
            once('mac', 'boop', t=2.55)
            if tt < 1.25:
                caption(layer, "BÉTON ET FERS À BÉTON", 2.6, t, y=286, accent=CONC_L)
            else:
                caption(layer, "TRACES DE PEINTURE", 3.75, t, y=286, accent=ORANGE)
        elif t < 7.4:                                         # LOW ANGLE
            tt = t - 5.0
            once('low', 'hit', t=5.0)
            img = self.lowangle(t, tt)
            if tt < 0.3:
                img = shake(img, t, 2)
            cam = (1 + 0.12 * ease(tt / 2.4), 90, 110); fxd['tension'] = 0.8
            caption(layer, "CLASSE : EUCLIDE", 5.5, t, y=286, accent=RED, box=(60, 10, 20), glitch=True)
        else:                                                 # he tries the stethoscope anyway
            tt = t - 7.4
            once('st', 'boop', t=8.1); once('st2', 'boop', t=8.8)
            spr, _ = doctor(front='steth', prop='steth', mouth='neutral' if tt < 1.4 else 'open', blink=False)
            g1, _ = guard(GA, arm=(6, -8))
            img = cell(t, people=[(g1, 22), (spr, 86)], st=dict(x=140, gy=251, pose='rest'))
            img = crop2(img, 72, 140, 90, 160)
            if tt > 0.9:
                bubble(layer, "AUCUN POULS.", 14, 40)
                once('bb', 'paper', t=8.3)
            fxd['tension'] = 0.3
        return img, cam, layer, fxd


# ============================================================ S4 RULE TWO: two pairs of eyes, « JE CLIGNE ! », the shadow
class E4:
    dur = 9.6

    def face(self, w, h, uni, t, blink, look=0.0, sweat=0.0, red=0.0):
        """Close-up of a guard's eyes under the helmet."""
        img = new(w, h, rgba(P['skin'])); d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, h * 0.30], fill=rgba(mix(uni, (20, 20, 26), 0.35))); d.rectangle([0, h * 0.30, w, h * 0.34], fill=rgba((30, 28, 34)))
        d.rectangle([0, h * 0.34, w, h * 0.40], fill=rgba(P['skin_d'])); d.rectangle([0, 0, w * 0.08, h], fill=rgba(P['skin_d']))
        d.polygon([(w * 0.47, h * 0.5), (w * 0.56, h * 0.9), (w * 0.44, h * 0.92)], fill=rgba(P['skin_d']))
        for cx in (w * 0.27, w * 0.75):
            ew, eh, cy = w * 0.15, h * 0.13, h * 0.60
            if blink:
                d.line([cx - ew, cy, cx + ew, cy], fill=rgba(OUT[:3]), width=3)
            else:
                d.ellipse([cx - ew, cy - eh, cx + ew, cy + eh], fill=rgba((246, 242, 236)), outline=rgba(OUT[:3]), width=2)
                for k in range(5):
                    a = k * 1.3 + cx
                    if red > k / 5:
                        d.line([cx + math.cos(a) * ew * 0.9, cy + math.sin(a) * eh * 0.8, cx + math.cos(a) * ew * 0.5, cy + math.sin(a) * eh * 0.5], fill=rgba((220, 90, 90)))
                px = cx + ew * 0.35 * look + math.sin(t * 13 + cx) * 0.7
                d.ellipse([px - 9, cy - 9, px + 9, cy + 9], fill=rgba((74, 110, 130))); d.ellipse([px - 4, cy - 4, px + 4, cy + 4], fill=rgba((12, 10, 16)))
                d.rectangle([px - 5, cy - 6, px - 3, cy - 4], fill=rgba((255, 255, 255)))
            d.line([cx - ew, cy - eh - 9, cx + ew, cy - eh - 6], fill=rgba((70, 50, 44)), width=4)
        if sweat > 0:
            for x, o in ((0.12, 0), (0.9, 0.5)):
                y = h * (0.42 + 0.5 * ((sweat + o) % 1))
                d.ellipse([w * x - 2, y - 3, w * x + 2, y + 3], fill=rgba((170, 214, 240)))
        return img

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.4, 'tension': 0.15}
        if t < 2.4:                                           # split screen
            img = new(W, H, rgba(OUT[:3]))
            o = 180 * (1 - ease_out(t / 0.35))
            paste_c(img, self.face(W, 158, GA, t, False, 0.8, t * 0.4, t / 2), -o, 0)
            paste_c(img, self.face(W, 158, GB, t + 2, False, -0.8, t * 0.4 + 0.3, t / 2), o, 162)
            once('split', 'switch', t=0.05); once('split2', 'switch', t=0.3)
            img = light(img, [(90, 160, 200, (0.4, 0.42, 0.38))], (0.62, 0.64, 0.7))
            caption(layer, "TOUJOURS DEUX REGARDS", 0.5, t, y=152, accent=TEAL)
        elif t < 5.0:                                         # they warn each other
            tt = t - 2.4
            b1, b2 = 0.75 < tt < 1.0, 1.95 < tt < 2.2
            g1, _ = guard(GA, blink=b1, mouth=0.1 < tt < 0.7); g2, _ = guard(GB, blink=b2, mouth=1.3 < tt < 1.9, arm=(95, -10), torch=False)
            spr, _ = doctor(front='clip', prop='clip', blink=False)
            img = cell(t, people=[(g2, 20), (spr, 46), (g1, 72)], st=dict(x=148, gy=252, pose='rest'))
            img = crop2(img, 14, 156, 90, 160)
            if tt < 1.1:
                bubble(layer, "JE CLIGNE !", 104, 36); once('j1', 'boop', t=2.5)
            elif 1.2 < tt < 2.3:
                bubble(layer, "À MOI !", 16, 36); once('j2', 'boop', t=3.65)
        elif t < 7.2:                                         # POV: the eyelids get heavy
            tt = t - 5.0
            img = front(t, 1.25, 236, 'rest')
            k = 0.30 * ease(tt / 1.6) + 0.10 * math.sin(tt * 9) * clamp(tt)
            img = lids(img, clamp(k, 0, 0.6))
            for i in range(4):
                if tt > i * 0.55:
                    once(('hb', i), 'thud', t=5.0 + i * 0.55)
            caption(layer, "TIENS BON...", 5.3, t, y=286, accent=RED)
            cam = (1 + 0.15 * ease(tt / 2.2), 90, 160); fxd['tension'] = 0.4
        else:                                                 # it does not move. Its shadow does.
            tt = t - 7.2
            k = ease((tt - 0.5) / 1.4)
            once('sh', 'whisper', t=7.6)

            def wall(img):
                pose = 'rest' if k < 0.25 else ('reach' if k < 0.7 else 'grab')
                s = fx.silhouette(statue(1.7, pose), (30, 26, 38), 170)
                paste_c(img, s, lerp(96, 56, k), 250 - 168)
                ds = fx.silhouette(doctor()[0], (30, 26, 38), 170)
                paste_c(img, ds.resize((int(ds.width * 1.7), int(ds.height * 1.7)), Image.NEAREST), 4, 250 - 112)
            spr, _ = doctor(front='down', prop='bag', blink=False, mouth='neutral')
            img = cell(t, people=[(spr, 40)], st=dict(x=146, gy=252, pose='rest'), shadow=wall)
            cam = (1 + 0.2 * ease(tt / 2.4), 84, 180); fxd['tension'] = 0.3 + 0.5 * k
            caption(layer, "ELLE VISE LA NUQUE", 8.3, t, y=22, accent=RED, glitch=True)
        return img, cam, layer, fxd


# ============================================================ S5 BLACKOUT: two flashes, then the hand
class E5:
    dur = 8.6

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.5, 'tension': 0.3}
        dspr = lambda **k: doctor(**k)[0]
        if t < 1.5:                                           # the neon struggles
            on = 1.0 if int(t * 17) % 5 not in (1, 3) else 0.25
            once(('b', int(t * 4)), 'buzz')
            g1, _ = guard(GA); g2, _ = guard(GB, arm=(95, -10), torch=False)
            img = cell(t, on=on, people=[(g2, 20), (dspr(front='down', prop='bag', mouth='open', blink=False), 44), (g1, 68)],
                       st=dict(x=150, gy=252, pose='rest'))
            cam = (1 + 0.15 * t / 1.5, 100, 180)
        elif t < 3.3 or 3.75 <= t < 4.8:                      # darkness: only the eyes
            once('off', 'switch', t=1.5); once('br', 'breath', t=1.6)
            scrape('a', 2.2, 0.95); once('off2', 'switch', t=3.75)
            if t >= 3.9:
                scrape('b', 3.9, 0.8)
            img = new(W, H, rgba(BLACK)); d = ImageDraw.Draw(img)
            jit = int(t * 8) % 2
            for x, y, c in ((42, 201, (240, 240, 240)), (90, 201, (240, 240, 240))):
                if not auto_blink(t, 1.3, x * 0.1):
                    d.rectangle([x, y, x + 2, y + 1], fill=rgba(c)); d.rectangle([x + 5, y, x + 7, y + 1], fill=rgba(c))
            d.rectangle([62, 198 + jit, 65, 200 + jit], fill=rgba(P['lens'])); d.rectangle([68, 198 + jit, 71, 200 + jit], fill=rgba(P['lens']))
            r = rng(int(t * 12))
            if t > 3.9:                                       # sparks where rebar drags on the floor
                for i in range(6):
                    d.point((lerp(128, 100, (t - 3.9)) + r.randint(-5, 5), 250 - r.randint(0, 5)), fill=rgba((255, 190, 90)))
            elif t > 2.2:
                for i in range(5):
                    d.point((lerp(160, 132, (t - 2.2)) + r.randint(-5, 5), 250 - r.randint(0, 5)), fill=rgba((255, 190, 90)))
            caption(layer, "PANNE DE COURANT", 1.7, t, y=22, accent=RED, glitch=True) if t < 3.3 else None
            fxd['tension'] = 0.5
        elif t < 3.75:                                        # flash 1: half way
            once('f1', 'hit', t=3.3)
            g1, _ = guard(GA, mouth=True); g2, _ = guard(GB, mouth=True, arm=(95, -10), torch=False)
            img = cell(t, on=1.15, people=[(g2, 12), (dspr(front='down', mouth='open', blink=False, bob=1), 40), (g1, 60)],
                       st=dict(x=126, gy=252, pose='reach'))
            img = shake(img, t, 1); fxd['tension'] = 0.7
        elif t < 6.5:                                         # flash 2: right there, hand at his collar
            tt = t - 4.8
            once('f2', 'reveal', t=4.8); once('f2b', 'slam', t=4.8)
            g2, _ = guard(GB, mouth=True, arm=(95, -10), torch=False)
            on = 1.0 if tt > 0.25 or int(tt * 30) % 2 else 0.4
            img = cell(t, on=on, people=[(g2, 4), (dspr(front='down', mouth='open', blink=False, bob=1), 44)], st=dict(x=94, gy=252, pose='grab'))
            img = crop2(img, 38, 150, 90, 160)
            if tt < 0.4:
                img = shake(img, t, 4)
            cam = (1 + 0.2 * ease(tt / 1.7), 84, 110); fxd['tension'] = 1.0
        else:                                                 # his face, rods around the neck, not one blink
            tt = t - 6.5
            img = dither_grad(W, H, [(0, (30, 36, 40)), (0.6, (64, 70, 72)), (1, (34, 34, 44))], 9)
            glow(img, 90, 60, 90, (200, 250, 226), 0.10 + 0.04 * math.sin(t * 27))
            tr = int(round(math.sin(t * 41)))
            paste(img, portrait(brow='raise', blink=False, mouth='open'), 26 + tr, H - 142)
            d = DR(img)
            for i, (x, y) in enumerate(((60, 226), (100, 218))):
                yy = y + ((tt * 0.6 + i * 0.4) % 1) * 34
                d.ellipse([x - 1, yy - 2, x + 2, yy + 2], fill=rgba((170, 214, 240)))
            hx = lerp(150, 122, ease_out(tt / 0.8))
            for k in range(3):                                # three rusty rods closing in
                y0 = 246 + k * 14
                pts = [(hx + 60, y0 - 10), (hx + 14, y0 - 8 + k * 2), (hx - 18, y0 - 4), (hx - 26, y0 + 4)]
                d.line(pts, fill=rgba(OUT[:3]), width=9); d.line(pts, fill=rgba((150, 92, 62)), width=6)
                d.line([(x, y - 1) for x, y in pts], fill=rgba((186, 124, 84)), width=1)
            d.polygon([(hx + 26, 226), (W, 214), (W, 300), (hx + 34, 292), (hx + 20, 262)], fill=rgba(CONC), outline=rgba(OUT[:3]))
            r = rng(8)
            for i in range(70):
                d.point((r.randint(int(hx + 30), max(int(hx + 31), W - 1)), r.randint(232, 286)), fill=rgba(r.choice([CONC_D, CONC_L])))
            for i in range(5):
                if tt > i * 0.45:
                    once(('hb', i), 'thud', t=6.5 + i * 0.45)
            cam = (1 + 0.35 * ease(tt / 3), 96, 214); fxd['tension'] = 0.9
            caption(layer, "NE CLIGNE PAS !", 6.8, t, y=22, accent=RED, glitch=True)
        return img, cam, layer, fxd


# ============================================================ S6 BACKING OUT: the floor, the closing door, SLAM
class E6:
    dur = 9.4

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.5, 'tension': 0.45}
        if t < 3.0:                                           # they walk backwards; each flicker brings it closer
            x = lerp(52, 26, t / 3.0)
            off = 0.9 < t < 1.12 or 2.0 < t < 2.22
            for i, a in enumerate((0.9, 2.0)):
                if t >= a:
                    once(('fl', i), 'switch', t=a); scrape(('f', i), a + 0.02, 0.35)
            sx = 126 if t < 1.0 else (108 if t < 2.1 else 90)
            pose = 'grab' if t < 1.0 else ('up' if t < 2.1 else 'reach')
            ph = (-x / 26) % 1
            g, _ = guard(GB, phase=ph + 0.5, mouth=True, arm=(95, -10), torch=False)
            img = cell(t, on=0.0 if off else 1.0, red=0.8, people=[(g, x - 26), (doctor(phase=ph, mouth='open', blink=False)[0], x)],
                       st=dict(x=sx, gy=252, pose=pose))
            if off:
                img.alpha_composite(new(W, H, (6, 4, 10, 225)))
            cam = (1.15, 80, 200)
            caption(layer, "RECULER SANS SE RETOURNER", 0.3, t, y=22, accent=AMBER)
        elif t < 5.6:                                         # the floor: stain, mop and bucket
            tt = t - 3.0
            img = new(W, H, rgba((96, 92, 94))); d = DR(img)
            for y in range(0, H, 54):
                d.line([0, y, W, y + 14], fill=rgba((76, 72, 78)), width=2)
            for x in range(-40, W + 60, 60):
                d.line([x, 0, x + 40, H], fill=rgba((76, 72, 78)), width=2)
            stain(d, 84, 190, 92, 50, 173, (84, 56, 42)); stain(d, 116, 236, 40, 20, 174, (74, 50, 40))
            for i in range(3):                                # drag marks through the stain
                d.line([20, 150 + i * 16, 170, 196 + i * 18], fill=rgba((124, 116, 112)), width=3)
            d.ellipse([66, 176, 84, 182], fill=(230, 200, 190, 70))
            d.line([(176, 40), (120, 128)], fill=rgba((150, 112, 70)), width=5)
            for i in range(9):
                d.line([(120, 128), (100 + i * 4 + math.sin(t * 3 + i) * 1.5, 158 - abs(i - 4))], fill=rgba((196, 188, 172)), width=3)
            sh = lerp(220, 120, ease(tt / 2.4))               # its shadow slides over the floor
            paste_c(img, fx.silhouette(statue(2.6, 'up'), (18, 14, 24), 130).rotate(-24, Image.NEAREST, expand=True), sh - 20, -60)
            scrape('fl', 3.9, 1.1)
            for i in range(3):
                if tt > 0.3 + i * 0.8:
                    once(('dr', i), 'drip', t=3.3 + i * 0.8)
            img = light(img, [(60 + 30 * math.sin(t), 180, 170, (0.9, 0.9, 0.78))], (0.2, 0.2, 0.3))
            caption(layer, "ORIGINE INCONNUE", 3.3, t, y=286, accent=RED)
            cam = (1 + 0.14 * ease(tt / 2.6), 86, 190)
        elif t < 8.0:                                         # POV through the closing leaves
            tt = t - 5.6
            stg = 0 if tt < 0.7 else (1 if tt < 1.4 else 2)
            off = 0.62 < tt < 0.78 or 1.32 < tt < 1.48
            for i, a in enumerate((0.62, 1.32)):
                if tt >= a:
                    scrape(('cl', i), 5.6 + a, 0.3); once(('cls', i), 'switch', t=5.6 + a)
            s, gy, pose = ((0.9, 220, 'rest'), (1.6, 262, 'up'), (3.0, 372, 'grab'))[stg]
            img = front(t, s, gy, pose, on=0.0 if off else 1.0, x=90 if stg < 2 else 104)
            if off:
                img.alpha_composite(new(W, H, (6, 4, 10, 220)))
            once('closing', 'creak', t=5.7); once('closing2', 'creak', t=6.5)
            gap = 84 * (1 - clamp(tt / 2.25)) + 4
            d = DR(img)
            for sgn in (-1, 1):
                e = 90 + sgn * gap
                x0, x1 = (-2, e) if sgn < 0 else (e, W + 2)
                d.rectangle([x0, 0, x1, H], fill=rgba((92, 100, 114)))
                xe0, xe1 = (e - 10, e) if sgn < 0 else (e, e + 10)
                for y in range(-10, H, 24):
                    d.polygon([(xe0, y + 8), (xe1, y), (xe1, y + 12), (xe0, y + 20)], fill=rgba((214, 170, 54)))
                d.line([e, 0, e, H], fill=rgba(OUT[:3]), width=2)
                for y in range(30, H, 60):
                    if x1 - x0 > 30:
                        d.rectangle([x0 + 8, y, x1 - 16, y + 34], outline=rgba((70, 78, 92)))
            if stg == 2 and not off:                          # rods reach for the gap
                for k in range(3):
                    y0 = 150 + k * 12
                    d.line([(90 + gap * 0.5, y0 - 8), (90 - gap * 0.6, y0), (86 - gap * 0.9, y0 + 6)], fill=rgba((150, 92, 62)), width=3)
            fxd['tension'] = 0.5 + 0.2 * stg
        else:                                                 # SLAM, wheel, silence
            tt = t - 8.0
            once('slam', 'slam', t=8.0); once('lock', 'clank', t=8.45); once('lock2', 'clank', t=8.75)
            img = new(W, H, rgba((92, 100, 114))); d = DR(img)
            for y in range(20, H, 70):
                for x0, x1 in ((8, 74), (106, 172)):
                    d.rectangle([x0, y, x1, y + 54], fill=rgba((82, 90, 104))); d.line([x0, y, x1, y], fill=rgba((130, 138, 152)))
            for sgn in (-1, 1):
                x0, x1 = (80, 90) if sgn < 0 else (90, 100)
                for y in range(-10, H, 24):
                    d.polygon([(x0, y + 8), (x1, y), (x1, y + 12), (x0, y + 20)], fill=rgba((214, 170, 54)))
            d.line([90, 0, 90, H], fill=rgba(OUT[:3]), width=2)
            a = ease((tt - 0.3) / 0.8) * 3.4
            d.ellipse([58, 128, 122, 192], outline=rgba(OUT[:3]), width=11); d.ellipse([60, 130, 120, 190], outline=rgba((170, 60, 56)), width=7)
            for k in range(3):
                an = a + k * math.pi / 3
                d.line([90 - math.cos(an) * 28, 160 - math.sin(an) * 28, 90 + math.cos(an) * 28, 160 + math.sin(an) * 28], fill=rgba((150, 50, 48)), width=4)
            d.ellipse([82, 152, 98, 168], fill=rgba((206, 214, 228)), outline=rgba(OUT[:3]))
            img = light(img, [(90, 150, 190, (0.7, 0.68, 0.66))], (0.34, 0.34, 0.44))
            for x in (24, 90, 156):
                smoke(img, t, x, 318, 7, (170, 168, 176))
            if tt < 0.5:
                img = shake(img, t, 4)
            fxd['tension'] = 0.5 * (1 - clamp(tt))
        return img, cam, layer, fxd


# ============================================================ S7 OUTSIDE: the scraping is normal... until it stops
class E7:
    dur = 17.6
    CUT = 13.6

    def __init__(self):
        r = rng(77)
        b = new(W, H, rgba((66, 72, 82))); d = ImageDraw.Draw(b)
        concrete_wall(d, 0, 60, W, 196, r, (90, 100, 104), (108, 114, 116), 40, 34)
        d.rectangle([0, 0, W, 58], fill=rgba((44, 48, 56)))
        d.rectangle([0, 196, W, 250], fill=rgba((70, 84, 88))); d.rectangle([0, 194, W, 198], fill=rgba((52, 60, 66)))
        d.rectangle([0, 250, W, H], fill=rgba((82, 84, 90)))
        for x in range(0, W + 60, 24):
            d.line([x, 250, x - 34, H], fill=rgba((66, 68, 76)))
        d.line([0, 270, W, 270], fill=rgba((66, 68, 76)))
        d.rectangle([98, 116, 172, 250], fill=rgba((40, 42, 52)))            # the vault door, with a porthole
        d.rectangle([102, 120, 168, 250], fill=rgba((100, 108, 120))); d.rectangle([106, 200, 164, 244], fill=rgba((86, 94, 108)))
        for i in range(7):
            d.polygon([(98 + i * 11, 116), (104 + i * 11, 116), (100 + i * 11, 109), (94 + i * 11, 109)], fill=rgba((214, 170, 54)))
        d.ellipse([117, 138, 153, 174], fill=rgba((52, 56, 68))); d.ellipse([120, 141, 150, 171], fill=rgba((18, 20, 26)))
        for k in range(8):
            a = k * math.pi / 4
            d.point((135 + math.cos(a) * 16.5, 156 + math.sin(a) * 16.5), fill=rgba((206, 214, 228)))
        d.rectangle([10, 128, 40, 156], fill=rgba((36, 38, 46)))                # sound monitor on the wall
        d.rectangle([13, 131, 37, 148], fill=rgba((14, 34, 26)))
        self.bg = outline(b)
        self.lamps = (16, 78, 140)

    def hall(self, t, x, spr, lit=(1, 1, 1), face=0.0, wave=1.0):
        img = self.bg.copy(); d = DR(img)
        for lx, on in zip(self.lamps, lit):
            d.rectangle([lx, 64, lx + 26, 69], fill=rgba((240, 250, 230) if on else (60, 62, 70)))
            if on:
                d.polygon([(lx, 69), (lx + 26, 69), (lx + 48, 250), (lx - 22, 250)], fill=(230, 250, 220, 22))
        for i in range(24):
            h = wave * (2 + 5 * abs(math.sin(i * 1.9 + math.floor(t * 12)))) * (0.4 + 0.6 * (math.sin(t * 5 + i * 0.3) > 0))
            d.line([13 + i, 140 - h, 13 + i, 140 + h], fill=rgba((90, 230, 140) if wave > 0.1 else (240, 80, 70)))
        if face > 0:                                          # something behind the glass
            lay = new(W, H)
            sp = statue(1.5, 'rest'); a = np.array(sp); a[:, :, :3] = (a[:, :, :3] * 0.62 * face).astype(np.uint8)
            paste_c(lay, Image.fromarray(a), 135 - (30 + OX) * 1.5, lerp(146, 122, face))
            m = np.array(lay); m[(_xx - 135) ** 2 + (_yy - 156) ** 2 > 14.5 ** 2] = 0
            img.alpha_composite(Image.fromarray(m)); d = DR(img)
        d.line([126, 150, 134, 144], fill=(255, 255, 255, 110))
        if spr is not None:
            ground_shadow(img, x + 18, 253, 18, light_x=90); paste_c(img, spr, x, 253 - 64)
        ls = [(lx + 13, 120, 130, (0.52, 0.56, 0.5)) for lx, on in zip(self.lamps, lit) if on]
        n = sum(1 for q in lit if q)
        img = light(img, ls + [(25, 140, 46, (0.1, 0.4, 0.2) if wave > 0.1 else (0.6, 0.1, 0.1)), (135, 156, 30, (0.75 * face, 0.7 * face, 0.66 * face))],
                    (0.24 + 0.05 * n, 0.25 + 0.05 * n, 0.36 + 0.03 * n))
        snow_layers(img, t * 0.25, 71, (0, 70, W, 250), 0.2)
        return img

    def monitor(self, t, amp):
        img = new(W, H, rgba((26, 28, 36))); d = DR(img)
        d.rounded_rectangle([8, 60, 172, 250], radius=6, fill=rgba((62, 66, 78))); d.rectangle([16, 70, 164, 206], fill=rgba((10, 28, 22)))
        for x in range(16, 164, 16):
            d.line([x, 70, x, 206], fill=rgba((18, 48, 36)))
        for y in range(70, 206, 17):
            d.line([16, y, 164, y], fill=rgba((18, 48, 36)))
        c = (96, 240, 150) if amp > 0.05 else (250, 84, 72)
        prev = None
        for x in range(18, 163):
            u = t * 60 + x
            env = max(0.0, math.sin(u * 0.045)) ** 0.5
            y = 138 + amp * env * 46 * math.sin(u * 1.7) * math.sin(u * 0.61 + 1) + (0.6 * math.sin(u) if amp > 0.05 else 0)
            if prev:
                d.line([prev, (x, y)], fill=rgba(c))
            prev = (x, y)
        img.alpha_composite(text_img("MICRO 173", c), (22, 74))
        for i in range(3):
            d.ellipse([24 + i * 20, 220, 34 + i * 20, 230], fill=rgba(((90, 230, 140), (120, 110, 60), (120, 40, 40))[i] if amp > 0.05 else ((40, 80, 60), (120, 110, 60), (255, 70, 60))[i]))
        d.rectangle([110, 218, 158, 234], fill=rgba((36, 38, 48)))
        for i in range(6):
            d.line([114 + i * 8, 220, 114 + i * 8, 232], fill=rgba((70, 74, 86)))
        crt(img, (16, 70, 164, 206), t, 3)
        return img

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.45, 'tension': 0.05}
        if t >= self.CUT:
            typewriter(layer, "À SUIVRE...", self.CUT + 0.6, t, y=140)
            if t > self.CUT + 2.2:
                for i, s in enumerate(("SCP-173 : MOTO42", "SCP WIKI - CC BY-SA 3.0")):
                    c = text_img(s, (150, 144, 160)); paste(layer, c, (W - c.width) // 2, 286 + 12 * i)
            return new(W, H, rgba((10, 8, 14))), None, layer, {'vignette': 0.3}
        for i in range(6):                                    # the scraping, regular, then nothing
            a = 0.8 + i * 1.12
            if t >= a and a < 7.0:
                scrape(('n', i), a, 0.8)
        if t < 3.0:                                           # safe. He breathes out.
            spr = doctor(front='down', prop='bag', mouth='open' if (t % 1.4) < 0.7 else 'neutral', blink=auto_blink(t, 0.9), bob=int((t % 1.4) < 0.7))[0]
            img = self.hall(t, 52, spr)
            cam = (1 + 0.12 * ease(t / 3), 90, 190)
            caption(layer, "ENFIN, IL PEUT CLIGNER", 0.5, t, y=22, accent=TEAL)
        elif t < 5.4:                                         # the monitor: scraping = normal
            img = self.monitor(t, 1.0); once('crt', 'crt', t=3.0)
            caption(layer, "RACLEMENT : NORMAL", 3.2, t, y=270, accent=(90, 230, 140))
            cam = (1 + 0.08 * (t - 3.0), 90, 140)
        elif t < 7.0:                                         # he takes notes, reassured
            x = 52
            spr = doctor(front='clip', prop='clip', mouth='smile', blink=auto_blink(t, 1.6))[0]
            once('pp', 'paper', t=5.6); once('pp2', 'paper', t=6.3)
            img = crop2(self.hall(t, x, spr), 14, 126, 90, 160)
        elif t < 8.8:                                         # flat line
            once('flat', 'hit', t=7.0)
            img = self.monitor(t, 0.0)
            caption(layer, "SILENCE", 7.3, t, y=270, accent=RED, box=(60, 10, 20), glitch=True)
            cam = (1 + 0.2 * ease((t - 7.0) / 1.8), 90, 138); fxd['tension'] = 0.5
        elif t < 10.4:                                        # his face
            tt = t - 8.8
            img = new(W, H, rgba((20, 24, 30))); glow(img, 90, 110, 110, (250, 84, 72), 0.10 + 0.03 * math.sin(t * 9))
            for k in range(0, H, 3):
                DR(img).line([0, k, W, k], fill=(0, 0, 0, 30))
            paste(img, portrait(brow='raise', blink=0.3 < tt < 0.42, mouth='neutral' if tt < 0.8 else 'open', bubble='!' if tt > 0.8 else None), 34, H - 142)
            once('br', 'breath', t=8.8)
            cam = (1 + 0.25 * ease(tt / 1.6), 92, 220); fxd['tension'] = 0.55
        else:                                                 # the lamps die, one by one, towards him
            tt = t - 10.4
            lit = (tt < 1.9, tt < 1.3, tt < 0.7)
            for i, a in enumerate((0.7, 1.3, 1.9)):
                if tt >= a:
                    once(('lamp', i), 'switch', t=10.4 + a)
            f = ease((tt - 0.75) / 0.25)
            if tt > 0.8:
                once('face', 'reveal', t=11.2)
            spr = doctor(front='down', prop='bag', mouth='open' if tt > 0.9 else 'neutral', blink=False)[0]
            if tt < 0.4:
                spr = spr.transpose(FLIP)
            img = self.hall(t, 40, spr, lit=lit, face=f, wave=0.0)
            if tt > 1.9:
                img.alpha_composite(new(W, H, (6, 4, 10, 60)))
            cam = (1 + 0.45 * ease((tt - 1.0) / 2.0), 108, 176)
            if tt > 2.75:
                img = lids(img, ease((tt - 2.75) / 0.35))
            if tt > 2.9:
                scrape('last', 13.3, 1.0)
            fxd['tension'] = 0.4 + 0.5 * clamp(tt / 2)
        return img, cam, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("black", 0.8), ("cross", 0.5), ("wipe", 0.5), ("cross", 0.4), ("flash", 0.3), ("black", 0.7)]

SOUND = {
    "surface": ["stone", "tile", "stone", "stone", "stone", "stone", "tile"],
    "ambience": ["wind", "hum", "hum", "hum", "none", "hum", "hum"],
    "music": [(0, 0.0, "silence"), (0, 3.8, "curious"), (1, 4.7, "silence"), (1, 6.6, "dark"), (2, 2.5, "curious"),
              (2, 5.0, "dark"), (3, 5.0, "silence"), (3, 7.2, "dark"), (4, 0.0, "silence"), (4, 4.9, "dark"),
              (5, 8.0, "silence"), (6, 0.8, "box"), (6, 7.0, "silence"), (6, 11.2, "dark"), (6, 14.3, "cut")],
    "root": 1,
}

META = {
    "title": "Dr Pixel - Épisode 26 : Ne cligne pas des yeux (SCP-173)",
    "file": "DrPixel-EP026-SCP-173.mp4",
    "voice": "Charon",
    "tiktok_title": "Ne cligne surtout pas des yeux (SCP-173)",
    "caption": ("Cette statue ne bouge que quand personne ne la regarde 👁️ "
                "Combien de fois as-tu cligné des yeux pendant la vidéo ? "
                "#scp #scpfoundation #scp173 #pixelart #animation "
                "· SCP-173 par Moto42, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Surtout, ne cligne pas des yeux. Cette statue ne bouge que quand personne ne la regarde. Et elle est déjà plus près."},
    {"text": "Au Site 19, le docteur Pixel rend visite à SCP-173. Règle numéro un, ne jamais entrer à moins de trois. Et la porte se verrouille derrière toi.",
     "say": "Au site dix-neuf, le docteur Pixel rend visite à S.C.P. un sept trois. Règle numéro un, ne jamais entrer à moins de trois. Et la porte se verrouille derrière toi."},
    {"text": "Du béton, des tiges de fer, des traces de peinture en bombe. Personne ne sait d'où elle vient. Elle est classée Euclide, et elle est extrêmement hostile."},
    {"text": "Règle numéro deux, toujours deux regards posés sur elle. Avant de cligner, on prévient les autres. Car dès qu'on la perd des yeux, elle attaque. Et elle vise la nuque."},
    {"text": "Et là, la lumière lâche. Dans le noir, la pierre racle le sol. Quand le néon se rallume, elle est juste devant lui."},
    {"text": "Recule, docteur, sans te retourner. Par terre, il y a une tache brun rouge. En partie du sang. Et personne ne sait d'où il vient."},
    {"text": "Porte verrouillée. Quand il n'y a plus personne à l'intérieur, on l'entend racler. C'est normal. C'est si le bruit change qu'il faut s'inquiéter. Et toi, combien de fois as-tu cligné des yeux ? Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
