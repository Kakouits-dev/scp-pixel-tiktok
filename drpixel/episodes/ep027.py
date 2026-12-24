"""Dr Pixel - Épisode 27 : « La fille de la Déesse » (SCP-166). FORMAT v3 « horreur rétro ».
Version actuelle de l'article (réécriture) : aucun contenu sexuel. Le personnage est dessiné en longue robe,
la mort de la mère reste hors champ (éclair blanc, pétales).
SCP-166 by Ross Fisher-Davis, rewritten by DrClef and Cerastes, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import portrait
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, bell_float, snow_layers, smoke,
                crop2, shake, silhouette)

FORMAT = "v3"

BLACK = (10, 8, 14)
LEAF = (78, 142, 78)
LEAF_D = (40, 88, 60)
LEAF_L = (150, 200, 104)
MOSS = (66, 104, 62)
RUST = (150, 82, 44)
RUST_D = (96, 52, 36)
STEEL = (104, 122, 134)
STEEL_D = (62, 76, 90)
STEEL_DD = (40, 50, 64)
BONE = (206, 178, 138)
BONE_D = (150, 118, 86)
HAIR = (150, 78, 44)
HAIR_D = (104, 50, 34)
LINEN = (232, 222, 196)
LINEN_D = (190, 176, 148)
SHAWL = (92, 128, 104)
SHAWL_D = (62, 94, 80)
FACE = (240, 200, 168)
FACE_D = (208, 156, 128)
AMBER = (255, 206, 120)
STAR = (190, 240, 255)
INK = (18, 16, 28)


# ============================================================ plants
def vine(img, x, y, ln, seed, k=1.0, ang=90, t=0.0, col=LEAF, leaf=4, flower=False):
    """A climbing or hanging stem of length ln (grown to k), wavy, with leaves; ang: 90 = down, -90 = up."""
    if k <= 0:
        return
    d = ImageDraw.Draw(img)
    r = rng(seed)
    a = ang + r.uniform(-12, 12)
    n = int(ln * k / 2)
    dark = mix(col, (20, 30, 40), 0.45)
    for i in range(n):
        a += r.uniform(-16, 16) + (ang - a) * 0.12
        sw = math.sin(t * 1.4 + seed + i * 0.15) * 0.35 * (i / max(1, ln / 2))
        nx, ny = x + math.cos(math.radians(a)) * 2 + sw, y + math.sin(math.radians(a)) * 2
        d.line([x, y, nx, ny], fill=rgba(dark))
        x, y = nx, ny
        side = 1 if r.random() < 0.5 else -1
        c = [col, col, mix(col, LEAF_L, 0.5) if sum(col) > 150 else col][r.randrange(3)]
        if i % leaf == 1:
            d.polygon([(x, y), (x + side * 2, y - 2), (x + side * 5, y), (x + side * 2, y + 2)], fill=rgba(c))
            d.point((x + side * 2, y), fill=rgba(dark))
    if flower and k > 0.85:
        blossom(d, x, y)


def blossom(d, x, y, col=(250, 240, 220), s=1):
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        d.rectangle([x + dx * s - s, y + dy * s - s, x + dx * s, y + dy * s], fill=rgba(col))
    d.rectangle([x - s, y - s, x, y], fill=rgba((250, 190, 70)))


def fern(img, x, y, h, seed, k=1.0, t=0.0, col=LEAF):
    r = rng(seed)
    for i in range(5):
        a = -90 + (i - 2) * 26 + r.uniform(-6, 6) + math.sin(t * 1.3 + seed + i) * 2
        vine(img, x, y, h * r.uniform(0.7, 1.1), seed * 7 + i, k, a, 0, col, 2)


def grass(d, x0, x1, y, seed, t=0.0, col=MOSS, h=6):
    r = rng(seed)
    for x in range(int(x0), int(x1), 2):
        hh = r.randint(1, h)
        d.line([x, y, x + math.sin(t * 1.5 + x * 0.2) * 1.2, y - hh], fill=rgba(mix(col, LEAF_L, r.random() * 0.4)))


def front_leaves(img, off, seed, col=(14, 24, 24)):
    """Big dark leaves close to the lens (parallax)."""
    d = ImageDraw.Draw(img)
    r = rng(seed)
    for i in range(7):
        x = (i * 74 - off) % 520 - 100
        for up in (0, 1):
            y = -6 if up else H + 6
            for j in range(4):
                a = math.radians((90 if up else -90) + (j - 1.5) * 26 + r.uniform(-6, 6))
                L = r.randint(26, 50)
                tx, ty = x + math.cos(a) * L, y + math.sin(a) * L
                px, py = -math.sin(a) * 6, math.cos(a) * 6
                mx, my = (x + tx) / 2, (y + ty) / 2
                d.polygon([(x, y), (mx + px, my + py), (tx, ty), (mx - px, my - py)], fill=rgba(col))


def fireflies(img, t, seed, area, n=14, col=(214, 255, 150)):
    d = DR(img)
    r = rng(seed)
    x0, y0, x1, y1 = area
    for i in range(n):
        x = r.uniform(x0, x1) + math.sin(t * r.uniform(0.4, 1) + i) * 9
        y = r.uniform(y0, y1) + math.cos(t * r.uniform(0.5, 1.1) + i * 2) * 7
        a = max(0, math.sin(t * r.uniform(1, 2) + i * 1.7))
        if a > 0.1:
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=rgba(col, int(60 * a)))
            d.point((x, y), fill=rgba(col, int(255 * a)))


# ============================================================ SCP-166
def antlers(d, cx, y, s=1.0, col=BONE, col_d=BONE_D, w=2):
    for sd in (-1, 1):
        P0 = (cx + sd * 3 * s, y)
        P1 = (cx + sd * 6 * s, y - 7 * s)
        P2 = (cx + sd * 10 * s, y - 13 * s)
        P3 = (cx + sd * 9 * s, y - 20 * s)
        for a, b in ((P0, P1), (P1, P2), (P2, P3), (P1, (cx + sd * 10 * s, y - 7 * s)),
                     (P2, (cx + sd * 14 * s, y - 16 * s)), (P0, (cx + sd * 2 * s, y - 6 * s))):
            d.line([a, b], fill=rgba(col if sd > 0 else col_d), width=max(1, int(w)))


def girl(t=0.0, pose='rosary', blink=None, look=0, flip=False, walk=None):
    """SCP-166: long linen dress, shawl, antlers, hooves. 44x86 canvas, hooves at y=83."""
    if blink is None:
        blink = auto_blink(t, 3.1, 0.4)
    img = new(44, 86)
    d = ImageDraw.Draw(img)
    cx = 22
    br = 1 if math.sin(t * 2.2) > 0.3 else 0
    s = math.sin(walk * 2 * math.pi) * 3 if walk is not None else 0
    for lx, o in ((cx - 4, s), (cx + 2, -s)):                         # furry shins and hooves
        d.rectangle([lx + o, 70, lx + 3 + o, 79], fill=rgba((132, 92, 66)))
        d.rectangle([lx + o, 80, lx + 3 + o, 83], fill=rgba((52, 40, 44)))
        d.point((lx + 1 + o, 83), fill=rgba((100, 80, 76)))
    d.rounded_rectangle([cx - 8, 26 + br, cx + 8, 54 + br], radius=5, fill=rgba(HAIR_D))   # hair behind
    d.polygon([(cx - 6, 42 + br), (cx + 6, 42 + br), (cx + 10, 73), (cx - 10, 73)], fill=rgba(LINEN))
    d.polygon([(cx - 6, 42 + br), (cx - 2, 42 + br), (cx - 5, 73), (cx - 10, 73)], fill=rgba(LINEN_D))
    for fxp in (cx - 1, cx + 4):
        d.line([fxp, 56, fxp + (fxp - cx) * 0.4, 72], fill=rgba(LINEN_D))
    d.line([cx - 10, 73, cx + 10, 73], fill=rgba((160, 144, 120)))
    d.polygon([(cx - 8, 41 + br), (cx + 8, 41 + br), (cx + 9, 52 + br), (cx, 56 + br), (cx - 9, 52 + br)], fill=rgba(SHAWL))
    d.polygon([(cx - 8, 41 + br), (cx - 3, 41 + br), (cx - 4, 54 + br), (cx - 9, 52 + br)], fill=rgba(SHAWL_D))
    d.rectangle([cx - 1, 38 + br, cx + 1, 41 + br], fill=rgba(FACE_D))
    if pose == 'rosary':
        d.line([cx - 7, 48 + br, cx, 55 + br], fill=rgba(LINEN_D), width=3)
        d.line([cx + 7, 48 + br, cx + 1, 55 + br], fill=rgba(LINEN), width=3)
        d.rectangle([cx - 1, 54 + br, cx + 2, 56 + br], fill=rgba(FACE))
        for i in range(5):
            d.point((cx + (i % 2), 57 + br + i), fill=rgba((110, 60, 50)))
        d.line([cx, 62 + br, cx, 65 + br], fill=rgba(AMBER)); d.line([cx - 1, 63 + br, cx + 1, 63 + br], fill=rgba(AMBER))
    elif pose == 'letter':
        d.line([cx - 7, 48 + br, cx - 2, 54 + br], fill=rgba(LINEN_D), width=3)
        d.line([cx + 7, 48 + br, cx + 5, 54 + br], fill=rgba(LINEN), width=3)
        d.rectangle([cx - 4, 49 + br, cx + 6, 56 + br], fill=rgba((250, 244, 224)))
        d.line([cx - 2, 51 + br, cx + 4, 51 + br], fill=rgba((130, 120, 130)))
        d.line([cx - 2, 53 + br, cx + 3, 53 + br], fill=rgba((130, 120, 130)))
    elif pose == 'cough':
        d.line([cx - 7, 48 + br, cx - 4, 54 + br], fill=rgba(LINEN_D), width=3)
        d.line([cx + 7, 48 + br, cx + 8, 42 + br], fill=rgba(LINEN), width=3)
        d.line([cx + 8, 42 + br, cx + 4, 38 + br], fill=rgba(LINEN), width=3)
    else:
        d.line([cx - 7, 46 + br, cx - 8, 58 + br], fill=rgba(LINEN_D), width=3)
        d.line([cx + 7, 46 + br, cx + 8, 58 + br], fill=rgba(LINEN), width=3)
    antlers(d, cx, 25 + br)
    d.rounded_rectangle([cx - 6, 25 + br, cx + 6, 38 + br], radius=5, fill=rgba(FACE))          # head
    d.rounded_rectangle([cx - 7, 22 + br, cx + 7, 28 + br], radius=3, fill=rgba(HAIR))
    d.rectangle([cx - 7, 26 + br, cx - 5, 40 + br], fill=rgba(HAIR)); d.rectangle([cx + 5, 26 + br, cx + 7, 40 + br], fill=rgba(HAIR))
    d.line([cx - 4, 23 + br, cx + 2, 23 + br], fill=rgba((190, 110, 64)))
    for ex in (cx - 3 + look, cx + 2 + look):
        if blink:
            d.line([ex, 33 + br, ex + 1, 33 + br], fill=rgba(HAIR_D))
        else:
            d.rectangle([ex, 31 + br, ex + 1, 33 + br], fill=rgba((40, 60, 60)))
            d.point((ex, 31 + br), fill=rgba((255, 255, 255)))
    d.point([(cx - 4 + look, 35 + br), (cx + 4 + look, 35 + br)], fill=rgba((236, 160, 140)))
    d.point([(cx + look, 36 + br)], fill=rgba((176, 90, 84)))
    out = outline(img)
    return out.transpose(FLIP) if flip else out


def girl_portrait(eyes='down', mouth='neutral', bubble=None):
    """Close-up bust, 124x170: shawl up to the neck, antlers."""
    img = new(124, 170)
    d = ImageDraw.Draw(img)
    cx = 62
    for sd in (-1, 1):                                                # antlers
        c = BONE if sd > 0 else BONE_D
        pts = [(cx + sd * 12, 74), (cx + sd * 22, 52), (cx + sd * 38, 34), (cx + sd * 34, 10)]
        d.line(pts, fill=rgba(c), width=5, joint='curve')
        for a, b in (((22, 52), (42, 54)), ((38, 34), (54, 22)), ((14, 66), (8, 48)), ((36, 22), (24, 14))):
            d.line([cx + sd * a[0], a[1], cx + sd * b[0], b[1]], fill=rgba(c), width=4)
    d.rounded_rectangle([cx - 30, 70, cx + 30, 164], radius=16, fill=rgba(HAIR_D))
    d.polygon([(8, 170), (20, 142), (cx - 14, 130), (cx + 14, 130), (104, 142), (116, 170)], fill=rgba(SHAWL))
    d.polygon([(8, 170), (20, 142), (cx - 14, 130), (cx - 20, 170)], fill=rgba(SHAWL_D))
    for i in range(5):
        d.line([28 + i * 16, 148 + (i % 2) * 5, 34 + i * 16, 152 + (i % 2) * 5], fill=rgba((130, 164, 130)))
    d.rectangle([cx - 8, 116, cx + 8, 134], fill=rgba(FACE_D))
    d.polygon([(cx - 14, 130), (cx + 14, 130), (cx, 140)], fill=rgba(LINEN))
    d.rounded_rectangle([cx - 23, 72, cx + 23, 126], radius=20, fill=rgba(FACE))
    d.rounded_rectangle([cx - 23, 92, cx - 14, 118], radius=5, fill=rgba(FACE_D))
    d.pieslice([cx - 27, 62, cx + 27, 108], 180, 360, fill=rgba(HAIR))                          # fringe
    d.polygon([(cx - 27, 84), (cx - 16, 84), (cx - 22, 140), (cx - 30, 146)], fill=rgba(HAIR))
    d.polygon([(cx + 27, 84), (cx + 16, 84), (cx + 22, 140), (cx + 30, 146)], fill=rgba(HAIR))
    for x in (-14, -2, 10):
        d.line([cx + x, 66, cx + x - 4, 82], fill=rgba((190, 110, 64)))
    for sd in (-1, 1):
        ex = cx + sd * 11
        d.line([ex - sd * 5, 88, ex + sd * 5, 91], fill=rgba(HAIR_D), width=2)      # soft, worried brows
        if eyes == 'closed':
            d.line([ex - 5, 101, ex + 5, 101], fill=rgba(HAIR_D), width=2)
            d.point([(ex - 5, 102), (ex + 5, 102)], fill=rgba(HAIR_D))
        else:
            d.ellipse([ex - 5, 95, ex + 5, 105], fill=rgba((250, 248, 240)))
            py = 100 if eyes == 'down' else 97
            d.ellipse([ex - 3, py - 1, ex + 3, py + 5], fill=rgba((70, 130, 110)))
            d.rectangle([ex - 1, py + 1, ex + 1, py + 3], fill=rgba(INK))
            d.point((ex - 1, py), fill=rgba((255, 255, 255)))
            d.line([ex - 5, 95, ex + 5, 95], fill=rgba(HAIR_D), width=2)
            if eyes == 'down':
                d.rectangle([ex - 5, 95, ex + 5, 97], fill=rgba(FACE)); d.line([ex - 5, 98, ex + 5, 98], fill=rgba(HAIR_D), width=2)
        d.ellipse([ex + sd * 5 - 3, 107, ex + sd * 5 + 3, 110], fill=rgba((240, 170, 146)))
    d.line([cx, 104, cx + 1, 109], fill=rgba(FACE_D), width=2)
    if mouth == 'open':
        d.ellipse([cx - 3, 113, cx + 4, 119], fill=rgba((150, 66, 66)))
    else:
        d.line([cx - 4, 116, cx + 4, 116], fill=rgba((186, 100, 92)), width=2)
    return outline(img)


def big_shadow(t, s, col=INK, eyes=None, rise=1.0):
    """Antlered silhouette enlarged s times, optional glowing eyes."""
    g = silhouette(girl(0, 'stand', blink=False), col)
    g = g.resize((g.width * s, g.height * s), Image.NEAREST)
    if eyes:
        d = ImageDraw.Draw(g)
        for ex in (19, 24):
            d.rectangle([ex * s, 31 * s, (ex + 1) * s + s // 2, 32 * s], fill=rgba(eyes))
    return g


def goddess():
    """The mother: a giant antlered silhouette, cloak spreading like roots, stars inside. 150x230."""
    img = new(150, 230)
    d = ImageDraw.Draw(img)
    cx = 75
    antlers(d, cx, 72, 3.4, INK, INK, 5)
    for sd in (-1, 1):
        d.line([cx + sd * 34, 28, cx + sd * 52, 36], fill=rgba(INK), width=4)
    d.ellipse([cx - 12, 62, cx + 12, 94], fill=rgba(INK))
    d.polygon([(cx - 8, 88), (cx + 8, 88), (cx + 30, 116), (cx + 44, 180), (cx + 66, 230), (cx - 66, 230), (cx - 44, 180),
               (cx - 30, 116)], fill=rgba(INK))
    r = rng(9927)
    for _ in range(46):
        x, y = r.randint(cx - 44, cx + 44), r.randint(100, 226)
        if img.getpixel((x, y))[3]:
            d.point((x, y), fill=rgba(r.choice([(90, 110, 170), (150, 180, 220), (70, 80, 130)])))
    return img


def man(flip=False, bundle=False, col=(16, 14, 24)):
    """The agent: only a silhouette with a hat and a long coat. 34x70, feet at y=69."""
    img = new(34, 70)
    d = ImageDraw.Draw(img)
    c = rgba(col)
    d.ellipse([8, 6, 27, 11], fill=c)
    d.rounded_rectangle([12, 1, 23, 9], radius=2, fill=c)
    d.rounded_rectangle([12, 8, 23, 20], radius=4, fill=c)
    d.polygon([(9, 21), (26, 21), (29, 58), (6, 58)], fill=c)
    d.rectangle([11, 58, 15, 69], fill=c); d.rectangle([19, 58, 23, 69], fill=c)
    if bundle:
        d.ellipse([19, 28, 33, 38], fill=rgba((214, 200, 176)))
        d.ellipse([27, 27, 33, 33], fill=rgba(FACE))
        d.line([29, 27, 27, 23], fill=rgba(BONE)); d.line([31, 27, 33, 23], fill=rgba(BONE))
        d.line([12, 26, 22, 38], fill=c, width=4)
    out = outline(img, rgba((70, 76, 110)))
    return out.transpose(FLIP) if flip else out


# ============================================================ sets
@lru_cache(None)
def _city():
    r = rng(1661)
    b = []
    for lay, (n, hmin, hmax) in enumerate(((13, 60, 120), (10, 40, 96))):
        x = -6
        for i in range(n):
            w = r.randint(13, 21)
            b.append((lay, x, w, r.randint(hmin, hmax), r.randint(0, 9999)))
            x += w + r.randint(-1, 3)
    return b


def city(img, t, k, base=236, cx=90, small=1.0):
    """Skyline; k (0..1) is the wave that turns towers into standing stones, spreading from cx."""
    d = DR(img)
    for lay, x, w, h, sd in _city():
        r = rng(sd)
        dist = abs(x + w / 2 - cx) / 100
        q = clamp(k * 2.2 - dist)
        h = h * small
        col = ((44, 50, 84), (26, 30, 56))[lay]
        hh = lerp(h, 14 + (sd % 16), ease(q))
        if q < 0.98:
            top = base - hh
            jag = q * 6
            d.polygon([(x, base), (x, top + r.uniform(0, jag)), (x + w * 0.5, top + r.uniform(0, jag)),
                       (x + w, top + r.uniform(0, jag * 2)), (x + w, base)], fill=rgba(mix(col, (70, 80, 74), q)))
            for wy in range(int(top) + 4, base - 3, 6):
                for wx in range(int(x) + 3, int(x + w) - 3, 5):
                    if r.random() < 0.62 * (1 - q * 1.4):
                        d.rectangle([wx, wy, wx + 1, wy + 2], fill=rgba(AMBER if r.random() < 0.7 else (150, 220, 255)))
        else:
            d.polygon([(x + 2, base), (x + 4, base - hh), (x + w * 0.6, base - hh - 4), (x + w - 3, base)], fill=rgba((92, 100, 98)))
            d.line([x + 5, base - 2, x + 6, base - hh + 2], fill=rgba((126, 134, 126)))
        if 0.1 < q < 0.95:
            for i in range(5):
                px, py = x + r.random() * w, base - r.random() * h
                d.rectangle([px, py + (t * 40 + i * 9) % 20, px + 1, py + (t * 40 + i * 9) % 20 + 1], fill=rgba((150, 140, 130)))


@lru_cache(None)
def night_sky(a=(10, 14, 36), b=(40, 52, 92), c=(92, 98, 140)):
    s = dither_grad(W, H, [(0, a), (0.55, b), (1, c)], 12)
    return s


def stars(img, t, k=1.0, seed=5, ymax=170, n=70):
    d = DR(img)
    r = rng(seed)
    for i in range(int(n * k)):
        x, y = r.randrange(W), r.randrange(ymax)
        if math.sin(t * 2 + i * 1.7) > -0.5:
            d.point((x, y), fill=rgba((226, 230, 255)))
            if i % 11 == 0:
                d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=rgba((130, 140, 190)))


@lru_cache(None)
def cell_bg():
    """Cutaway: steel airlock on the left (x < 62), glass wall, and a room gone wild on the right."""
    bg = new(W, H, rgba(STEEL_D))
    d = DR(bg)
    for y in range(40, 248, 26):                                      # airlock panels
        d.rectangle([2, y, 60, y + 23], fill=rgba(STEEL))
        d.line([2, y + 23, 60, y + 23], fill=rgba(STEEL_DD))
        for px in (5, 57):
            d.point((px, y + 3), fill=rgba((170, 184, 192)))
    d.rectangle([0, 0, 62, 40], fill=rgba(STEEL_DD))
    d.rectangle([8, 70, 40, 92], fill=rgba((230, 190, 50)))
    bg.alpha_composite(text_img("BIO-C", INK), (10, 75))
    d.rectangle([0, 248, 66, H], fill=rgba((74, 84, 96)))
    for x in range(-20, 66, 12):
        d.line([x, 248, x - 18, H], fill=rgba((60, 70, 82)))
    # the room: raw stone, no more paint
    d.rectangle([70, 0, W, 248], fill=rgba((96, 100, 92)))
    r = rng(166)
    for y in range(30, 248, 14):
        x = 70 - r.randint(0, 14)
        while x < W:
            w = r.randint(14, 24)
            c = mix((92, 98, 90), (124, 124, 108), r.random())
            d.rounded_rectangle([max(71, x), y, min(W + 4, x + w - 2), y + 12], radius=2, fill=rgba(c))
            x += w
    d.rectangle([70, 0, W, 30], fill=rgba((52, 58, 56)))
    d.pieslice([96, 52, 154, 110], 180, 360, fill=rgba((58, 60, 58)))  # arched skylight
    d.rectangle([96, 80, 154, 122], fill=rgba((58, 60, 58)))
    d.pieslice([100, 56, 150, 106], 180, 360, fill=rgba((60, 92, 130)))
    d.rectangle([100, 80, 150, 118], fill=rgba((60, 92, 130)))
    d.line([125, 56, 125, 118], fill=rgba((58, 60, 58)), width=2); d.line([100, 88, 150, 88], fill=rgba((58, 60, 58)), width=2)
    # shelf with old books
    d.rectangle([140, 160, 178, 163], fill=rgba((112, 78, 48)))
    x = 142
    for i in range(7):
        w = 3 + i % 3; hh = 12 + (i * 5) % 7
        d.rectangle([x, 160 - hh, x + w, 159], fill=rgba([(120, 50, 46), (58, 80, 96), (150, 120, 60), (80, 60, 84)][i % 4]))
        x += w + 2
    # wooden bench-bed with a wool blanket
    d.rectangle([134, 226, 180, 232], fill=rgba((112, 78, 48))); d.rectangle([138, 232, 141, 248], fill=rgba((84, 58, 38)))
    d.rounded_rectangle([134, 218, 182, 227], radius=3, fill=rgba((150, 90, 70)))
    # earth and moss floor
    d.rectangle([70, 248, W, H], fill=rgba((62, 56, 44)))
    d.rectangle([70, 246, W, 252], fill=rgba(MOSS))
    for i in range(90):
        x, y = r.randrange(72, W), r.randrange(252, H)
        d.rectangle([x, y, x + 2, y + 1], fill=rgba([(78, 70, 52), MOSS, (50, 46, 38)][i % 3]))
    return bg


def cell(t, light=1.0, rust=0.5, plants=1.0, warm=False):
    img = cell_bg().copy()
    d = DR(img)
    glow(img, 125, 88, 40, (150, 200, 255), 0.10)
    for i in range(9):
        vine(img, 76 + i * 13, 28, 50 + (i * 37) % 80, 40 + i, plants, 90, t, mix(LEAF, LEAF_D, (i % 3) / 2), flower=i % 3 == 0)
    fern(img, 172, 250, 34, 3, plants, t); fern(img, 82, 250, 24, 4, plants, t, LEAF_D); fern(img, 128, 252, 16, 9, plants, t)
    grass(d, 71, W, 249, 12, t)
    if light > 0:                                                    # moon / sun beam from the skylight
        c = (255, 226, 160) if warm else (160, 210, 255)
        d.polygon([(100, 116), (150, 116), (166, 250), (84, 250)], fill=rgba(c, int(46 * light)))
    # airlock lamp
    on = light > 0.5 and int(t * 13) % 17 != 0
    d.rectangle([18, 40, 46, 44], fill=rgba((226, 246, 255) if on else (70, 80, 90)))
    if on:
        d.polygon([(18, 44), (46, 44), (62, 248), (0, 248)], fill=(210, 240, 255, 26))
    # door frame + glass
    d.rectangle([62, 0, 72, H], fill=rgba(STEEL_DD))
    d.rectangle([64, 60, 70, 246], fill=rgba((170, 210, 220)))
    d.rectangle([66, 60, 67, 246], fill=rgba((226, 246, 250)))
    r = rng(77)
    for i in range(int(130 * rust)):
        x, y = r.choice([62, 63, 70, 71, 72]) + r.randint(-1, 1), r.randrange(30, 250)
        s = r.randint(0, 2)
        d.rectangle([x, y, x + s, y + s], fill=rgba(r.choice([RUST, RUST_D, (184, 110, 58)])))
    for i, by in enumerate((78, 118, 158, 198, 236)):                # bolts
        c = mix((190, 200, 208), RUST, clamp(rust * 1.3))
        d.ellipse([60, by, 74, by + 8], fill=rgba(mix(STEEL_D, RUST_D, rust))); d.ellipse([64, by + 1, 70, by + 7], fill=rgba(c))
        d.line([65, by + 4, 69, by + 4], fill=rgba(INK))
    vine(img, 60, 250, 90, 21, plants * rust, -96, t, LEAF_D)
    return img


def dark(img, a):
    img.alpha_composite(new(W, H, (6, 8, 16, int(clamp(a) * 255))))
    return img


@lru_cache(None)
def convent_bg(night):
    if night:
        sky = dither_grad(W, H, [(0, (12, 16, 34)), (0.6, (36, 46, 70)), (1, (60, 72, 90))], 12)
        hill, hill2, wall, roof = (28, 44, 46), (20, 32, 36), (66, 70, 82), (34, 36, 50)
    else:
        sky = dither_grad(W, H, [(0, (232, 170, 120)), (0.5, (250, 212, 150)), (1, (255, 236, 190))], 12)
        hill, hill2, wall, roof = (150, 158, 84), (118, 134, 70), (206, 182, 148), (134, 92, 72)
    d = DR(sky)
    if not night:
        d.ellipse([24, 90, 56, 122], fill=rgba((255, 244, 206)))
    d.polygon([(0, 214)] + [(x, 206 - int(16 * math.sin(x * 0.018 + 0.4))) for x in range(0, W + 6, 6)] + [(W, H), (0, H)], fill=rgba(hill))
    # the convent: nave, bell tower, arched windows
    d.rectangle([88, 150, 168, 212], fill=rgba(wall))
    d.polygon([(82, 152), (98, 124), (160, 124), (174, 152)], fill=rgba(roof))
    d.rectangle([72, 100, 96, 214], fill=rgba(mix(wall, (0, 0, 0), 0.08)))
    d.polygon([(68, 102), (84, 66), (100, 102)], fill=rgba(roof))
    d.line([84, 56, 84, 66], fill=rgba(INK)); d.line([81, 59, 87, 59], fill=rgba(INK))
    d.rectangle([80, 108, 88, 120], fill=rgba(INK)); d.rectangle([82, 111, 86, 116], fill=rgba((200, 160, 70)))
    for wx in (106, 124, 142):
        c = (255, 206, 120) if night else (120, 150, 170)
        d.pieslice([wx, 160, wx + 10, 172], 180, 360, fill=rgba(c)); d.rectangle([wx, 166, wx + 10, 184], fill=rgba(c))
        d.line([wx + 5, 160, wx + 5, 184], fill=rgba(roof)); d.line([wx, 173, wx + 10, 173], fill=rgba(roof))
    d.pieslice([76, 176, 92, 194], 180, 360, fill=rgba((70, 44, 36))); d.rectangle([76, 185, 92, 214], fill=rgba((70, 44, 36)))
    r = rng(8)
    for _ in range(70):
        x, y = r.randrange(74, 166), r.randrange(130, 210)
        if sky.getpixel((x, y))[:3] == wall:
            d.line([x, y, x + 3, y], fill=rgba(mix(wall, (0, 0, 0), 0.15)))
    d.polygon([(0, 240)] + [(x, 236 + int(5 * math.sin(x * 0.05))) for x in range(0, W + 6, 6)] + [(W, H), (0, H)], fill=rgba(hill2))
    d.polygon([(76, 214), (92, 214), (74, 262), (40, H), (0, H), (0, 300), (52, 256)], fill=rgba(mix(hill2, (200, 180, 150), 0.22)))
    return sky


def rain(img, t, n=70, col=(150, 170, 210, 120)):
    d = ImageDraw.Draw(img, 'RGBA')
    r = rng(3)
    for i in range(n):
        x = (r.uniform(0, W + 40) - t * 60) % (W + 40) - 10
        y = (r.uniform(0, H) + t * r.uniform(260, 380)) % H
        d.line([x, y, x - 2, y + 8], fill=col)


@lru_cache(None)
def cliff_bg():
    """Cornwall, by night: a huge moon over the sea and a cliff."""
    s = dither_grad(W, H, [(0, (14, 14, 40)), (0.5, (52, 46, 96)), (0.75, (110, 84, 130)), (1, (60, 50, 90))], 12)
    d = DR(s)
    for rr, a in ((92, 30), (82, 40), (72, 255)):
        d.ellipse([90 - rr, 122 - rr, 90 + rr, 122 + rr], fill=(236, 226, 206, a))
    for (x, y, q) in ((60, 90, 12), (112, 140, 16), (120, 84, 8), (70, 150, 9)):
        d.ellipse([x - q, y - q, x + q, y + q], fill=rgba((216, 204, 188)))
    d.rectangle([0, 226, W, 262], fill=rgba((44, 44, 84)))
    r = rng(2)
    for _ in range(60):
        x, y = r.randrange(W), r.randrange(228, 262)
        d.line([x, y, x + r.randint(3, 10), y], fill=rgba(r.choice([(110, 100, 140), (190, 176, 180), (60, 60, 104)])))
    d.polygon([(0, 252), (40, 258), (96, 256), (140, 262), (W, 258), (W, H), (0, H)], fill=rgba((20, 22, 34)))
    return s


# ============================================================ S1 WARNING CARD, the city turns to stone, Zone C at dusk
class E1:
    dur = 9.8

    def __init__(self):
        sky = dither_grad(W, H, [(0, (18, 30, 52)), (0.5, (54, 92, 104)), (0.8, (150, 150, 110)), (1, (190, 160, 110))], 12)
        d = DR(sky)
        for lay, (c, y, a) in enumerate((((60, 92, 96), 196, 10), ((40, 66, 72), 214, 7))):
            d.polygon([(0, 260)] + [(x, y + int(a * math.sin(x * 0.05 + lay * 2)) - (x * 7 + lay * 5) % 9) for x in range(0, W + 4, 4)] + [(W, 260)], fill=rgba(c))
        d.rectangle([0, 248, W, H], fill=rgba((46, 58, 48)))
        r = rng(19)
        for i in range(110):
            x, y = r.randrange(W), r.randrange(252, H)
            d.line([x, y, x + 3, y], fill=rgba(r.choice([(60, 74, 54), (36, 46, 42), (78, 88, 58)])))
        # broken road slab leading to the door
        d.polygon([(0, 256), (120, 252), (126, 264), (0, 276)], fill=rgba((86, 90, 90)))
        for x in (24, 58, 90):
            d.line([x, 254, x + 6, 262, x + 2, 272], fill=rgba((46, 58, 48)))
        b = new(W, H); bd = ImageDraw.Draw(b)
        bd.pieslice([74, 150, 214, 346], 180, 360, fill=rgba((112, 122, 122)))          # concrete dome
        bd.pieslice([82, 158, 206, 340], 180, 270, fill=rgba((134, 144, 140)))
        for a in range(190, 360, 18):
            bd.line([144, 248, 144 + math.cos(math.radians(a)) * 70, 248 + math.sin(math.radians(a)) * 98], fill=rgba((92, 102, 104)))
        bd.rectangle([0, 249, W, H], fill=(0, 0, 0, 0))
        bd.rectangle([102, 196, 134, 248], fill=rgba((70, 78, 84))); bd.rectangle([106, 200, 130, 248], fill=rgba((34, 40, 48)))
        bd.rectangle([88, 180, 148, 193], fill=rgba((230, 190, 50))); b.alpha_composite(text_img("SITE-19 C", INK), (91, 181))
        self.sky = sky
        b = outline(b)
        for i in range(8):                                                             # roots and ivy over the dome
            vine(b, 92 + i * 12, 176 - int(20 * math.sin(i / 7 * 3.1)), 44 + (i * 23) % 36, 90 + i, 1, 96, 0, mix(LEAF, LEAF_D, (i % 3) / 2), 3, i % 2 == 0)
        d2 = ImageDraw.Draw(b)
        d2.line([152, 158, 156, 110, 150, 84], fill=rgba((62, 46, 42)), width=5)       # a tree bursting through the roof
        d2.line([155, 120, 172, 96], fill=rgba((62, 46, 42)), width=3); d2.line([154, 112, 136, 92], fill=rgba((62, 46, 42)), width=3)
        for (x, y, q) in ((150, 78, 19), (170, 90, 15), (132, 88, 14), (158, 64, 13)):
            d2.ellipse([x - q, y - q * 0.7, x + q, y + q * 0.7], fill=rgba(LEAF_D))
            d2.ellipse([x - q + 2, y - q * 0.7, x + q * 0.4, y + q * 0.2], fill=rgba(LEAF))
        d2.rectangle([88, 180, 148, 193], fill=rgba((230, 190, 50)), outline=rgba(OUT[:3])); b.alpha_composite(text_img("SITE-19 C", INK), (91, 181))
        self.dome = b

    def lamp(self, img, x, on, t, k=0.0):
        d = DR(img)
        d.rectangle([x, 168, x + 2, 252], fill=rgba((52, 56, 66))); d.line([x, 168, x + 12, 164], fill=rgba((52, 56, 66)), width=2)
        d.rectangle([x + 9, 164, x + 17, 167], fill=rgba((255, 232, 170) if on else (70, 70, 76)))
        if on:
            glow(img, x + 13, 168, 16, AMBER, 0.3)
            d.polygon([(x + 9, 168), (x + 17, 168), (x + 34, 252), (x - 8, 252)], fill=(255, 220, 140, 40))
        vine(img, x + 1, 252, 80 * k, 61, 1.0, -90, t, LEAF, 3, True)

    def frame(self, t0):
        layer = new(W, H)
        if fx.warning_card(layer, ("THÈMES SENSIBLES", "MORT D'UN PARENT"), t0):
            return new(W, H, rgba(BLACK)), None, layer, {}
        t = t0 - 2.4
        if t < 3.4:                                                   # HOOK: a wave erases the city
            k = ease((t - 0.7) / 2.3)
            img = night_sky().copy()
            stars(img, t, k)
            city(img, t, k)
            d = DR(img)
            d.rectangle([0, 236, W, H], fill=rgba(mix((22, 26, 48), (40, 62, 48), k)))
            rg = rng(41)
            for i in range(70):                                       # street lights / grass
                x, y = rg.randrange(W), rg.randrange(243, 318)
                if k * 2.2 < abs(x - 90) / 100 + 0.2:
                    d.rectangle([x, y, x + 2, y], fill=rgba((230, 170, 90)))
                else:
                    d.line([x, y, x + 1, y - 5], fill=rgba(LEAF))
            if 0 < k < 1:
                q = k * 2.2 * 100
                d.ellipse([90 - q, 236 - q * 0.35, 90 + q, 236 + q * 0.35], outline=rgba(STAR, 160), width=2)
            g = big_shadow(t, 1, (12, 12, 22))
            paste(img, g, 68, 300 - 84)
            once('wave', 'reveal', t=2.4 + 0.7)
            for i in range(6):
                once(('fall', i), 'thud' if i % 2 else 'static', t=2.4 + 0.9 + i * 0.33)
            if 0.7 < t < 1.1:
                img = shake(img, t, 2)
            ti = text_img("DR PIXEL", (244, 242, 236), shadow=(22, 18, 36), scale=3)
            ty = int(lerp(-40, 40, ease_out(t / 0.4)))
            paste(layer, ti, (W - ti.width) // 2, ty)
            st = text_img("ÉPISODE 27", LEAF_L, shadow=(22, 18, 36))
            if t > 0.35:
                paste(layer, st, (W - st.width) // 2, ty + 44)
            return img, (1 + 0.12 * ease(t / 3.4), 90, 250), layer, {'vignette': 0.45, 'tension': 0.5 * k}
        t -= 3.4                                                      # Zone C at dusk
        img = self.sky.copy()
        d = DR(img)
        d.polygon([(0, 206), (W, 190), (W, 204), (0, 222)], fill=(210, 220, 200, int(30 + 14 * math.sin(t))))
        img.alpha_composite(self.dome)
        off = t > 2.0 and not (2.3 < t < 2.4)
        self.lamp(img, 22, True, t); self.lamp(img, 74, not off, t, ease((t - 1.7) / 1.6))
        if t > 2.0:
            once('lampoff', 'buzz', t=5.8 + 2.0); once('lampoff2', 'switch', t=5.8 + 2.4)
        x = lerp(-34, 44, min(1, t / 2.6))
        if t < 2.6:
            spr, _ = doctor(phase=(x / 26) % 1, prop='bag')
        else:
            spr, _ = doctor(prop='bag', blink=auto_blink(t, 2.4), mouth='open' if 2.8 < t < 3.6 else 'neutral', bob=1 if t < 2.75 else 0)
        ground_shadow(img, x + 18, 258, 18, light_x=36)
        paste(img, spr, x, 258 - 64)
        grass(DR(img), 0, W, 292, 31, t, (34, 50, 44), 12)
        fireflies(img, t, 6, (10, 170, 170, 280))
        cut = 2.6 < t < 3.9
        if cut:                                                       # cut-in: a flower on the dead lamp
            img = crop2(img, 48, 150, 60, 107)
        else:
            caption(layer, "SITE-19 - ZONE BIO C", 5.8 + 0.4, t0, y=22, accent=LEAF)
        return img, None if cut else (1 + 0.16 * ease((t - 3.9) / 3), 110, 220), layer, {'vignette': 0.4}


# ============================================================ S2 THE CORRIDOR: metal on the left, wilderness on the right
WW = 640


@lru_cache(None)
def tunnel():
    bg = new(WW, H, rgba((128, 146, 152)))
    d = DR(bg)
    d.rectangle([0, 0, WW, 70], fill=rgba((58, 70, 82)))
    d.rectangle([0, 70, WW, 76], fill=rgba((86, 102, 112)))
    for x in range(0, WW, 40):                                        # ribs of the tunnel, hex panels
        d.polygon([(x + 4, 84), (x + 36, 84), (x + 40, 130), (x + 36, 176), (x + 4, 176), (x, 130)], fill=rgba((146, 164, 168)))
        d.line([x + 4, 84, x + 36, 84], fill=rgba((184, 200, 202)))
        d.rectangle([x - 2, 70, x + 1, 252], fill=rgba((82, 98, 110)))
    d.rectangle([0, 186, WW, 196], fill=rgba((230, 190, 50)))
    for x in range(0, WW, 14):
        d.polygon([(x, 196), (x + 6, 186), (x + 12, 186), (x + 6, 196)], fill=rgba((40, 40, 50)))
    d.rectangle([0, 252, WW, H], fill=rgba((92, 104, 112)))
    for x in range(0, WW, 20):
        d.line([x, 252, x - 26, H], fill=rgba((76, 88, 98)))
    d.line([0, 252, WW, 252], fill=rgba((46, 56, 66)))
    d.rectangle([0, 40, WW, 46], fill=rgba((120, 134, 140))); d.rectangle([0, 52, WW, 55], fill=rgba((160, 90, 60)))
    r = rng(15)
    for i in range(1500):                                             # rust, then moss and cracks, denser to the right
        x = int(WW * (0.30 + 0.70 * math.sqrt(r.random()))); y = r.randrange(40, 252)
        s = r.randint(0, 3)
        d.rectangle([x, y, x + s, y + r.randint(0, 2)], fill=rgba(r.choice([RUST, RUST_D, (176, 104, 56), MOSS])))
    for x in range(330, WW, 6):
        if r.random() < (x - 300) / 300:
            my = 256 + r.randint(0, 50) * (x - 300) // 340; d.ellipse([x - r.randint(8, 18), my - 2, x + r.randint(8, 18), my + 3], fill=rgba(r.choice([MOSS, (54, 84, 56), (80, 70, 50)])))
    d.rectangle([252, 252, 256, H], fill=rgba(P['red']))              # the 15 m line
    d.rectangle([232, 206, 276, 236], fill=rgba((250, 246, 236)))
    d.rectangle([232, 206, 276, 212], fill=rgba(P['red']))
    bg.alpha_composite(text_img("15 M", INK, scale=1), (243, 217))
    return outline(bg)


def corridor(t, camx, grow=1.0, dead_from=300, lit=1.0, actors=()):
    camx = clamp(camx, 0, WW - W)
    w = tunnel().crop((int(camx), 0, int(camx) + W, H))
    d = DR(w)
    for i in range(10):                                               # neons, dead past the line
        lx = 24 + i * 66 - camx
        if -40 < lx < W + 20:
            ok = 24 + i * 66 < dead_from
            on = lit > 0 and (ok or (int(t * 11 + i * 5) % 13 == 0))
            if not ok and on:
                once(('bz', i, int(t * 2)), 'buzz')
            d.rectangle([lx, 74, lx + 30, 78], fill=rgba((230, 250, 255) if on else (70, 84, 88)))
            if on:
                d.polygon([(lx, 78), (lx + 30, 78), (lx + 52, 252), (lx - 22, 252)], fill=(214, 244, 255, 30))
    for i in range(26):
        vx = 300 + i * 14
        if -20 < vx - camx < W + 20:
            vine(w, vx - camx, 60 + (i * 7) % 12, 30 + (i * 41) % 90 * min(1, i / 8 + 0.3), 200 + i, grow, 90, t,
                 mix(LEAF, LEAF_D, (i % 4) / 3), 3, i % 5 == 0)
    for i in range(11):
        vx = 330 + i * 31
        if -30 < vx - camx < W + 30:
            fern(w, vx - camx, 256, 14 + i * 2, 300 + i, grow, t, mix(LEAF, LEAF_D, (i % 3) / 2))
    for f in actors:
        f(w, camx)
    return w


def cam_box(img, x, y, t, k, led):
    """Security camera with a plant sprouting from the lens."""
    d = DR(img)
    d.rectangle([x + 6, y - 14, x + 9, y], fill=rgba((60, 70, 80)))
    d.rounded_rectangle([x - 4, y, x + 20, y + 12], radius=2, fill=rgba(OUT[:3]))
    d.rounded_rectangle([x - 3, y + 1, x + 19, y + 11], radius=2, fill=rgba(mix((200, 208, 212), RUST, 0.55 * k)))
    d.rectangle([x - 8, y + 2, x - 3, y + 10], fill=rgba((36, 40, 50)))
    d.rectangle([x + 15, y + 3, x + 16, y + 4], fill=rgba((255, 60, 60) if led else (60, 30, 34)))
    if k > 0:
        for i, a in enumerate((150, 185, 215, 120)):
            vine(img, x - 6, y + 6, 12 + i * 5, 500 + i, k, a, t, LEAF, 2, i in (0, 2))


class E2:
    dur = 11.0

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.45, 'tension': 0.0}
        cam = None

        def doc(x, **kw):
            def f(img, camx):
                spr, _ = doctor(**kw)
                ground_shadow(img, x - camx + 18, 254, 18)
                paste(img, spr, x - camx, 254 - 64)
            return f
        if t < 3.0:                                                   # wide travelling through clean metal
            x = lerp(-20, 118, t / 3.0)
            img = corridor(t, x - 60, actors=[doc(x, phase=(x / 26) % 1, prop='bag')])
            dl = DR(img)
            for k in range(3):
                px = (k * 170 - x * 1.7) % 510 - 60
                dl.rectangle([px, 0, px + 14, H], fill=rgba((26, 32, 42))); dl.rectangle([px + 2, 0, px + 3, H], fill=rgba((46, 56, 68)))
            caption(layer, "SCP-166 : À 30 MÈTRES", 0.5, t, y=22, accent=LEAF)
        elif t < 4.4:                                                 # cut-in: his foot over the red line
            x = lerp(222, 246, (t - 3.0) / 1.4)
            img = crop2(corridor(t, 170, actors=[doc(x, phase=(x / 26) % 1, prop='bag')]), 50, 180, 60, 107)
            once('line', 'boop', t=3.7); once('line2', 'hit', t=3.75)
            fxd['tension'] = 0.35 if t > 3.7 else 0
        elif t < 6.8:                                                 # past the line: neons die, leaves in the foreground
            x = lerp(300, 400, (t - 4.4) / 2.4)
            img = corridor(t, x - 60, actors=[doc(x, phase=(x / 26) % 1, prop='bag')])
            dark(img, 0.24)
            front_leaves(img, x * 1.8, 4)
            caption(layer, "ZONE DES 15 MÈTRES", 4.7, t, y=22, accent=P['red'], glitch=True)
            fxd['tension'] = 0.3
        elif t < 8.6:                                                 # detail: the camera flowers and dies
            tt = t - 6.8
            img = corridor(t, 420)
            cam_box(img, 96, 100, t, ease((tt - 0.15) / 1.1), tt < 0.9 and int(t * 6) % 2)
            dark(img, 0.12)
            img = crop2(img, 62, 60, 60, 107)
            once('cam', 'static', t=7.7); once('grow1', 'creak', t=7.0); once('grow2', 'scurry', t=7.3)
        else:                                                         # he stops; the wilderness closes behind him
            tt = t - 8.6
            img = corridor(t, 440, actors=[doc(506, front='down', prop='bag', blink=auto_blink(t, 2.2),
                                                mouth='open' if tt < 1.4 else 'neutral', bob=1 if tt < 0.15 else 0)])
            cam_box(img, 118, 100, t, 1, False)
            for i in range(4):
                vine(img, 14 + i * 14, 256, 60, 700 + i, ease((tt - 0.3 - i * 0.2) / 1.4), -90, t, LEAF, 3, True)
            for i in range(5):
                once(('sprout', i), 'scurry' if i % 2 else 'hop', t=8.9 + i * 0.3)
            dark(img, 0.3)
            fireflies(img, t, 9, (10, 90, 170, 240), 8)
            cam = (1 + 0.2 * ease(tt / 3), 85, 200)
            fxd['tension'] = 0.35
        return img, cam, layer, fxd


# ============================================================ S3 THE AIRLOCK: the lamp dies, the metal crumbles, something stands up
class E3:
    dur = 9.4

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.55, 'tension': 0.2}
        cam = None
        if t < 2.4:                                                   # wide; the lamp fails
            on = t < 1.5 and not (0.9 < t < 1.0 or 1.2 < t < 1.3)
            img = cell(t, 1.0 if on else 0.0, 0.3 + 0.1 * t)
            spr, _ = doctor(prop='bag', blink=auto_blink(t, 2), mouth='neutral' if on else 'open')
            ground_shadow(img, 28, 250, 18)
            paste(img, spr, 10, 250 - 64)
            r = DR(img)
            r.rectangle([73, 0, W, H], fill=(6, 10, 18, 200))
            if not on:
                dark(img, 0.62)
            for i, bt in enumerate((0.9, 1.2)):
                once(('fl', i), 'buzz', t=bt)
            once('out', 'switch', t=1.5)
            caption(layer, "SAS DE SÉCURITÉ", 0.3, t, y=22, accent=STEEL)
            cam = (1 + 0.1 * t / 2.4, 60, 200)
        elif t < 4.2:                                                 # macro: rust eats the bolts, one falls
            tt = t - 2.4
            img = cell(t, 0.0, 0.5 + 0.5 * ease(tt / 1.4))
            d = DR(img)
            fall = max(0, tt - 0.9)
            d.rectangle([60, 158, 74, 167], fill=rgba(RUST_D)); d.rectangle([65, 160, 69, 165], fill=rgba((20, 14, 16)))
            by = 159 + 200 * fall * fall
            d.ellipse([64 + fall * 6, by, 70 + fall * 6, by + 6], fill=rgba((184, 110, 58)))
            r = rng(int(t * 12))
            for _ in range(10):
                d.point((60 + r.randrange(16), 150 + r.randrange(80)), fill=rgba((200, 130, 70)))
            img = dark(img, 0.12)
            img = crop2(img, 38, 124, 60, 107)
            once('rust', 'creak', t=2.5); once('bolt', 'clank', t=3.8); once('bolt2', 'clank', t=4.05)
            for i in range(4):
                once(('crumb', i), 'paper', t=2.7 + i * 0.3)
            fxd['tension'] = 0.35
        elif t < 6.4:                                                 # in the dark, something rises. Hooves.
            tt = t - 4.2
            img = cell(t, 0.0, 1.0)
            dark(img, 0.55)
            d = DR(img)
            d.polygon([(100, 118), (150, 118), (166, 250), (84, 250)], fill=(130, 190, 220, 34))
            k = ease((tt - 0.3) / 1.4)
            g = silhouette(girl(0, 'stand', blink=False), (8, 10, 18))
            lay = new(W, H)
            paste(lay, g, 100, lerp(214, 250 - 84, k))
            lay.paste((0, 0, 0, 0), (0, 250, W, H))
            img.alpha_composite(lay)
            fern(img, 112, 254, 20, 51, 1, t, (16, 28, 28)); fern(img, 134, 254, 22, 52, 1, t, (16, 28, 28))
            sp, _ = doctor(front='down', prop='bag')
            paste(img, silhouette(sp, (14, 18, 28)), 10, 250 - 64)
            for i, ht in enumerate((5.0, 5.35, 5.9)):
                once(('hoof', i), 'step', 'wood', t=ht); once(('hoofb', i), 'thud', t=ht)
            once('wh', 'whisper', t=4.4)
            cam = (1 + 0.35 * ease(tt / 2.2), 115, 190)
            fxd['tension'] = 0.55
        elif t < 7.5:                                                 # his face, silence
            tt = t - 6.4
            img = dither_grad(W, H, [(0, (10, 16, 24)), (1, (30, 52, 56))], 8)
            glow(img, 160, 150, 60, (130, 200, 190), 0.14)
            paste(img, portrait(brow='raise', mouth='open' if tt > 0.5 else 'neutral', bubble='!' if tt > 0.5 else None), 36, H - 112)
            dark(img, 0.2)
            cam = (1 + 0.1 * tt, 90, 230)
            once('br', 'breath', t=6.4)
            fxd['tension'] = 0.5
        else:                                                         # LOW ANGLE: antlers against the skylight
            tt = t - 7.5
            once('rev', 'reveal', t=7.5)
            img = dither_grad(W, H, [(0, (120, 170, 180)), (0.45, (60, 100, 112)), (1, (14, 22, 30))], 12)
            d = DR(img)
            for i in range(-5, 6):
                d.line([90 + i * 10, 0, 90 + i * 46, H], fill=(20, 40, 46, 120), width=2)
            glow(img, 90, 70, 90, (190, 240, 230), 0.22)
            for i in range(8):
                vine(img, i * 26, 0, 40 + (i * 29) % 60, 800 + i, 1, 90, t, (18, 36, 36), 3)
            blink = 1.0 < tt < 1.12
            g = big_shadow(t, 4, (10, 12, 20), None if blink else (190, 255, 220))
            paste(img, g, 90 - g.width // 2 + math.sin(t * 1.2) * 1.5, 40 - 6 * ease(tt / 2))
            if tt < 0.3:
                img = shake(img, t, 2)
            cam = (1 + 0.1 * ease(tt / 2.5), 90, 130)
            fxd['tension'] = 0.9
        return img, cam, layer, fxd


# ============================================================ S4 LOOK CLOSER: a shy girl, a convent, and we are the poison
class E4:
    dur = 11.0

    def two(self, t, pose, docx, warm=True, **kw):
        img = cell(t, 1.0, 1.0, warm=warm)
        g = girl(t, pose, **kw)
        ground_shadow(img, 124, 250, 22, light_x=125)
        paste(img, g, 102, 250 - 83)
        ph = kw.get('walk')
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.35, 'tension': 0.0}
        cam = None
        if t < 2.6:                                                   # dawn light: she is only a girl
            once('dawn', 'chime', t=0.1)
            img = self.two(t, 'rosary', 10, look=-1)
            spr, _ = doctor(prop='bag', mouth='open' if t < 0.9 else 'smile', blink=auto_blink(t, 2.2))
            ground_shadow(img, 28, 250, 18); paste(img, spr, 10, 250 - 64)
            fireflies(img, t, 2, (76, 120, 176, 240), 12, (255, 240, 180))
            dark(img, 0.6 * (1 - ease(t / 0.8)))
            cam = (1 + 0.25 * ease(t / 2.6), 120, 205)
        elif t < 4.8:                                                 # close-up, eyes down then up
            tt = t - 2.6
            img = dither_grad(W, H, [(0, (90, 120, 90)), (0.6, (170, 176, 120)), (1, (210, 196, 140))], 10)
            for i in range(9):
                vine(img, i * 24, 0, 60 + (i * 31) % 70, 900 + i, 1, 90, t, mix(LEAF, LEAF_D, (i % 3) / 2), 3, i % 2 == 0)
            glow(img, 90, 180, 70, (255, 236, 180), 0.18)
            ey = 'down' if tt < 0.9 else ('closed' if tt < 1.02 else 'up')
            paste(img, girl_portrait(ey), 28, H - 170)
            fireflies(img, t, 4, (6, 60, 174, 300), 10, (255, 246, 190))
            caption(layer, "LIVRES, PRIÈRES, SILENCE", 2.9, t, y=22, accent=LEAF_L)
            cam = (1 + 0.08 * tt / 2.2, 90, 240)
        elif t < 6.8:                                                 # memory: the convent, a child in the flowers
            tt = t - 4.8
            img = convent_bg(False).copy()
            d = DR(img)
            r = rng(30)
            for i in range(60):
                fxp, fy = r.randrange(W), r.randrange(246, 316)
                d.line([fxp, fy, fxp, fy - 3], fill=rgba(LEAF)); d.rectangle([fxp - 1, fy - 5, fxp + 1, fy - 4], fill=rgba(r.choice([(250, 240, 230), (240, 150, 130), (250, 210, 90)])))
            g = girl(t, 'stand', walk=(t * 2) % 1)
            g = g.resize((31, 60), Image.NEAREST)
            x = lerp(100, 40, tt / 2.4)
            hop = abs(math.sin(t * 6)) * 5
            ground_shadow(img, x + 15, 276, 14)
            paste(img, g.transpose(FLIP), x, 276 - 58 - hop)
            once(('h', int(t * 6 / math.pi)), 'hop')
            nun = new(18, 44); nd = ImageDraw.Draw(nun)
            nd.polygon([(9, 0), (15, 8), (17, 43), (1, 43), (3, 8)], fill=rgba((40, 36, 48))); nd.ellipse([6, 5, 13, 13], fill=rgba((236, 226, 210))); nd.ellipse([7, 6, 12, 12], fill=rgba(FACE))
            paste(img, outline(nun), 134, 228)
            a = np.array(img).astype(np.float32); g_ = a[:, :, :3].mean(2, keepdims=True)
            a[:, :, :3] = a[:, :, :3] * 0.55 + g_ * np.array([1.05, 0.9, 0.7]) * 0.45
            img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
            snow_layers(img, -t * 0.3, 14, dens=0.25)
            once('bell', 'chime', t=4.9)
            caption(layer, "COUVENT - IRLANDE", 5.0, t, y=286, accent=AMBER)
            fxd['vignette'] = 0.7
        elif t < 9.0:                                                 # a wisp of smoke crosses the seal
            tt = t - 6.8
            img = self.two(t, 'cough' if tt > 0.8 else 'rosary', 10, warm=False, look=-1, blink=True if tt > 0.8 else None)
            d = DR(img)
            for i in range(20):                                       # the smell drifts through the rusted frame
                u = (i / 20) * ease(tt / 1.1)
                x = lerp(20, 116, u); y = 205 - 12 * math.sin(u * 5 + t * 1.5)
                q = 2 + 3 * u
                d.ellipse([x - q, y - q, x + q, y + q], fill=(196, 196, 188, 90))
            if tt > 0.8:
                pulse = 0.5 + 0.5 * math.sin(t * 9)
                d.rectangle([0, 0, W, H], fill=(200, 30, 40, int(50 * pulse)))
                img = shake(img, t, 1)
                for i in range(4):
                    once(('al', i), 'beep', 1, t=7.6 + i * 0.35); once(('co', i), 'whisper', t=7.65 + i * 0.35)
            once('alert', 'hit', t=7.6)
            spr, _ = doctor(prop='bag', mouth='open')
            paste(img, spr, 6, 250 - 64)
            img = crop2(img, 70, 130, 90, 160) if tt > 0.8 else img
            caption(layer, "ALERTE : AIR CONTAMINÉ", 7.6, t, y=22, accent=P['red'], glitch=True)
            fxd['tension'] = 0.6 if tt > 0.8 else 0.2
        else:                                                         # he backs away: he was the danger
            tt = t - 9.0
            img = self.two(t, 'rosary', 0, warm=False, look=-1)
            x = lerp(6, -8, ease(tt / 1.6))
            spr, _ = doctor(phase=(-x / 26) % 1 if tt < 1.4 else None, front='down', prop='bag', mouth='neutral')
            ground_shadow(img, x + 18, 250, 18); paste(img, spr, x, 250 - 64)
            fireflies(img, t, 2, (76, 120, 176, 240), 8, (200, 240, 220))
            caption(layer, "CLASSE : EUCLIDE", 9.3, t, y=22, accent=AMBER)
            once('cls', 'hit', t=9.3)
            cam = (1 + 0.12 * ease(tt / 3), 80, 200)
            fxd['tension'] = 0.15
        return img, cam, layer, fxd


# ============================================================ S5 THE SECRET FILE: threat level 4, the Goddess, the ritual, the order
class E5:
    dur = 10.6

    def desk(self, t, stamp=False, open_=1.0):
        img = new(W, H, rgba((44, 32, 34)))
        d = DR(img)
        for y in range(0, H, 22):
            d.rectangle([0, y, W, y + 20], fill=rgba((62 + (y // 22) % 2 * 5, 42, 38)))
            d.line([0, y + 9, W, y + 11], fill=rgba((54, 37, 35)))
        d.polygon([(18, 74), (164, 68), (168, 270), (22, 276)], fill=(10, 6, 10, 120))
        d.polygon([(14, 68), (162, 62), (166, 264), (18, 270)], fill=rgba((150, 118, 76)))
        d.polygon([(20, 74), (156, 69), (160, 258), (24, 263)], fill=rgba((234, 226, 204)))
        img.alpha_composite(text_img("KTE-9927", (40, 36, 48), scale=2), (32, 80))
        img.alpha_composite(text_img("DOSSIER SECRET", (150, 40, 46)), (32, 108))
        d.rectangle([32, 124, 84, 184], fill=rgba((60, 76, 84)))                       # photo: antlered shape
        ph = silhouette(girl(0, 'stand', blink=False), (16, 18, 28)).crop((0, 0, 44, 56))
        img.alpha_composite(ph, (36, 128))
        d.rectangle([32, 124, 84, 184], outline=rgba((250, 246, 236)), width=2)
        for i in range(6):
            w = 52 - (i * 13) % 20
            d.rectangle([92, 128 + i * 9, 92 + w, 131 + i * 9], fill=rgba((30, 26, 34) if i in (1, 4) else (170, 160, 146)))
        img.alpha_composite(text_img("MENACE : NIVEAU 4", (40, 36, 48)), (34, 194))
        for i in range(5):
            d.rectangle([34 + i * 14, 210, 44 + i * 14, 218], fill=rgba(P['red'] if i < 4 else (206, 196, 176)))
        if stamp:
            st = text_img("ÉLIMINER", (190, 30, 40), scale=2)
            box = new(st.width + 12, st.height + 6); bd = ImageDraw.Draw(box)
            bd.rectangle([0, 0, box.width - 1, box.height - 1], outline=rgba((190, 30, 40)), width=2)
            box.alpha_composite(st, (6, 1))
            box = box.rotate(8, expand=True, resample=Image.NEAREST)
            paste(img, box, 30, 216)
        lx = 90 + math.sin(t * 1.1) * 14
        for rr, a in ((150, 40), (118, 50)):
            lay = Image.new("L", (W, H), 255); ImageDraw.Draw(lay).ellipse([lx - rr * 0.75, 160 - rr, lx + rr * 0.75, 160 + rr], fill=0)
            sh = new(W, H, (8, 6, 14, 255)); sh.putalpha(lay.point(lambda v, a=a: a * v // 100))
            img.alpha_composite(sh)
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.55, 'tension': 0.2}
        cam = None
        if t < 2.2:
            once('file', 'paper', t=0.1); once('file2', 'paper', t=0.45)
            img = self.desk(t)
            cam = (1 + 0.35 * ease(t / 2.2), 84, 170)
        elif t < 3.2:                                                 # stamp
            once('stamp', 'slam', t=2.35)
            img = self.desk(t, stamp=t > 2.35)
            if 2.35 < t < 2.7:
                img = shake(img, t, 3)
            cam = (1.35, 84, 220)
            fxd['tension'] = 0.7
        elif t < 6.0:                                                 # LOW ANGLE: the Goddess in front of the moon
            tt = t - 3.2
            once('god', 'reveal', t=3.2)
            img = cliff_bg().copy()
            stars(img, t, 1, 8, 60, 30)
            g = goddess()
            paste(img, g, 15, 46 - 6 * ease(tt / 3))
            d = DR(img)
            gy = 46 - int(6 * ease(tt / 3)) + 76
            if not 1.7 < tt < 1.82:
                for ex in (82, 95):
                    glow(img, ex + 1, gy, 9, STAR, 0.35); d.rectangle([ex, gy - 1, ex + 2, gy], fill=rgba(STAR))
            for i in range(6):
                fern(img, i * 36, 300, 34, 60 + i, 1, t, (12, 18, 26))
            fireflies(img, t, 77, (4, 60, 176, 290), 16, STAR)
            caption(layer, "SA MÈRE : LA DÉESSE", 3.6, t, y=286, accent=STAR)
            cam = (1 + 0.12 * ease(tt / 2.8), 90, 130)
            fxd['tension'] = 0.6
        elif t < 8.8:                                                 # the ritual: stones, a spinning ring, the city goes out
            tt = t - 6.0
            k = ease((tt - 0.7) / 1.9)
            img = night_sky((8, 10, 28), (34, 40, 84), (80, 90, 130)).copy()
            stars(img, t, 0.3 + 0.7 * k)
            city(img, t, k, base=190, small=0.62)
            d = DR(img)
            d.rectangle([0, 190, W, H], fill=rgba((26, 38, 42)))
            rg = rng(53)
            for i in range(90):
                x, y = rg.randrange(W), rg.randrange(196, 318)
                d.line([x, y, x + math.sin(t + i), y - 4], fill=rgba((44, 66, 56)))
            for j, q in enumerate((62, 50)):                          # ring on the ground
                d.ellipse([90 - q, 258 - q * 0.42, 90 + q, 258 + q * 0.42], outline=rgba(STAR, 200), width=1)
                for i in range(12):
                    a = i / 12 * math.tau + t * (0.8 if j else -0.6)
                    x, y = 90 + math.cos(a) * q, 258 + math.sin(a) * q * 0.42
                    d.rectangle([x - 1, y - 2, x + 1, y + 1], fill=rgba(STAR))
            glow(img, 90, 256, 60, STAR, 0.14 + 0.05 * math.sin(t * 5))
            st = sorted([(math.sin(i / 9 * math.tau + 0.2), math.cos(i / 9 * math.tau + 0.2), i) for i in range(9)])
            done = False
            for s_, c_, i in st + [(2, 0, -1)]:
                if s_ > 0 and not done:
                    g = girl(t, 'stand', blink=True); paste(img, silhouette(g, (14, 16, 26)), 68, 258 - 80); done = True
                if i >= 0:
                    x, y = 90 + c_ * 74, 260 + s_ * 34
                    hh = 34 + (i * 7) % 12
                    d.polygon([(x - 7, y), (x - 5, y - hh), (x + 3, y - hh - 4), (x + 7, y)], fill=rgba((74, 82, 90)))
                    d.line([x - 4, y - 2, x - 3, y - hh + 3], fill=rgba((112, 122, 126)))
                    d.line([x + 1, y - hh * 0.7, x + 1, y - hh * 0.4], fill=rgba(STAR))
            once('rit', 'whisper', t=6.2)
            for i in range(5):
                once(('blk', i), 'switch', t=6.9 + i * 0.32)
            fxd['tension'] = 0.5 + 0.3 * k
            cam = (1 + 0.1 * tt / 2.8, 90, 220)
        else:                                                         # his face over the file
            tt = t - 8.8
            img = dither_grad(W, H, [(0, (30, 18, 26)), (1, (84, 48, 40))], 8)
            glow(img, 90, 320, 110, AMBER, 0.12)
            paste(img, portrait(brow='frown' if tt > 0.7 else 'raise', blink=auto_blink(tt, 2.2, 0.9),
                                glint=(tt - 1.0) / 0.5 if 1.0 < tt < 1.5 else -1.0), 36, H - 112)
            cam = (1 + 0.25 * ease(tt / 3.5), 92, 225)
            fxd['tension'] = 0.45
        return img, cam, layer, fxd


# ============================================================ S6 THE FATHER: rain, a basket at the door, the letter, the flash
def letter(t, k=1.0):
    img = new(W, H, rgba((36, 40, 44)))
    d = DR(img)
    for i in range(60):
        d.rectangle([(i * 47) % W, (i * 71) % H, (i * 47) % W + 5, (i * 71) % H + 2], fill=rgba(MOSS if i % 3 else (54, 60, 54)))
    p = [(20, 96), (160, 88), (164, 236), (24, 244)]
    d.polygon([(x + 4, y + 5) for x, y in p], fill=(6, 6, 10, 140)); d.polygon(p, fill=rgba((244, 236, 212)))
    for i in range(6):                                                # unreadable handwriting
        y = 112 + i * 12
        x = 32
        r = rng(i + 3)
        while x < 146 - (i * 17) % 30 and (i * 0.09 + x / 1500) < k:
            w = r.randint(5, 14)
            for q in range(w):
                d.point((x + q, y + math.sin(q * 1.6 + i) * 1.6), fill=rgba((60, 60, 96)))
            x += w + 4
    return img


class E6:
    dur = 10.4

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.6, 'tension': 0.1}
        cam = None
        if t < 2.6:                                                   # a man carries a bundle through the rain
            img = convent_bg(True).copy()
            x = lerp(-30, 44, t / 2.6)
            for wx in (106, 124, 142):
                glow(img, wx + 5, 172, 14, AMBER, 0.12)
            y = 276 - x * 0.12
            ground_shadow(img, x + 17, y, 20)
            paste(img, man(bundle=True), x, y - 69 - (1 if int(t * 5) % 2 else 0))
            once(('st', int(t * 2.6)), 'step', 'stone')
            rain(img, t)
            for i in range(12):
                xx, yy = (i * 37 + int(t * 9) * 31) % W, 250 + (i * 23) % 66
                DR(img).line([xx, yy, xx + 3, yy], fill=(170, 190, 220, 130))
            cam = (1 + 0.15 * ease(t / 2.6), 60, 240)
        elif t < 5.2:                                                 # cut-in: the basket, three knocks, the door opens
            tt = t - 2.6
            img = convent_bg(True).copy()
            d = DR(img)
            k = ease((tt - 1.4) / 0.5)
            if k > 0:
                d.rectangle([78, 188, 78 + 12 * k, 213], fill=rgba((255, 226, 160)))
                d.polygon([(76, 214), (92, 214), (100 + 8 * k, 236), (60 - 8 * k, 236)], fill=(255, 220, 150, int(110 * k)))
                glow(img, 84, 200, 24, AMBER, 0.3 * k)
            d.rectangle([80, 212, 91, 217], fill=rgba((130, 90, 56))); d.ellipse([81, 208, 90, 214], fill=rgba((230, 218, 192)))
            d.ellipse([86, 207, 91, 212], fill=rgba(FACE)); d.line([87, 207, 86, 204], fill=rgba(BONE)); d.line([90, 207, 91, 204], fill=rgba(BONE))
            if tt < 1.2:
                m = man(col=(12, 12, 20)); m = m.resize((23, 47), Image.NEAREST)
                paste(img, m, lerp(98, 128, ease((tt - 0.9) / 0.6)), 172)
            rain(img, t, 60)
            img = crop2(img, 54, 146, 60, 107)
            for i in range(3):
                once(('kn', i), 'thud', t=3.0 + i * 0.25)
            once('dop', 'creak', t=4.0); once('cry', 'chime', t=4.5)
            fxd['vignette'] = 0.5
        elif t < 7.0:                                                 # silence: the signature
            tt = t - 5.2
            img = letter(t)
            s = "TON PÈRE"
            n = min(len(s), int(max(0, tt - 0.3) * 9))
            if n:
                paste(img, text_img(s[:n], (50, 46, 90), scale=2), 58, 196)
                once(('wr', n), 'paper')
            cam = (1 + 0.3 * ease(tt / 1.8), 100, 200)
            fxd['tension'] = 0.35
        else:                                                         # Cornwall: two silhouettes, a white flash, petals
            tt = t - 7.0
            fl = 1.0
            img = cliff_bg().copy()
            d = DR(img)
            stars(img, t, 1, 8, 60, 30)
            if tt < fl:
                g = goddess().resize((90, 138), Image.NEAREST)
                paste(img, g, 72, 124)
                for ex in (112, 119):
                    d.rectangle([ex, 170, ex + 1, 171], fill=rgba(STAR))
            else:
                r = rng(12)
                for i in range(46):                                   # petals and stars drifting where she stood
                    u = (tt - fl) * r.uniform(0.18, 0.4)
                    x = 118 + r.uniform(-34, 34) + math.sin(t * 1.5 + i) * 6 - u * 26
                    y = lerp(130 + r.uniform(0, 110), 262, min(1, u))
                    c = r.choice([(250, 240, 226), (246, 200, 196), STAR])
                    d.rectangle([x, y, x + 1, y + 1], fill=rgba(c))
            m = man(col=(10, 10, 18))
            ground_shadow(img, 41, 262, 22)
            paste(img, m, 24, 262 - 69 + (1 if tt > fl + 0.8 else 0))
            grass(d, 0, W, 268, 4, t, (18, 24, 34), 9)
            if fl <= tt < fl + 0.55:
                q = 1 - (tt - fl) / 0.55
                d.rectangle([0, 0, W, H], fill=(240, 238, 232, int(255 * q)))
            once('shot', 'slam', t=7.0 + fl); once('shot2', 'hit', t=7.0 + fl + 0.05)
            fxd['tension'] = 0.8 if tt < fl + 0.8 else 0.35
            cam = (1 + 0.22 * ease((tt - 0.8) / 4), 60, 220)
        return img, cam, layer, fxd


# ============================================================ S7 THE LETTER: she reads, a flower opens; the man in the corridor
class E7:
    dur = 14.6
    CUT = 10.2

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.5, 'tension': 0.0}
        cam = None
        if t >= self.CUT:
            typewriter(layer, "À SUIVRE...", self.CUT + 0.5, t, y=140)
            if t > self.CUT + 2.0:
                for i, s in enumerate(("SCP-166 : R. FISHER-DAVIS", "DRCLEF ET CERASTES", "SCP WIKI - CC BY-SA 3.0")):
                    c = text_img(s, (150, 144, 160))
                    paste(layer, c, (W - c.width) // 2, 274 + 12 * i)
            return new(W, H, rgba(BLACK)), None, layer, fxd
        if t < 2.6:                                                   # the airlock at night: his shadow, her back
            img = cell(t, 0.4, 1.0)
            paste(img, girl(t, 'stand', look=1, blink=auto_blink(t, 2)), 112, 250 - 83)
            DR(img).rectangle([73, 0, W, H], fill=(10, 20, 44, 90))
            paste(img, man(col=(10, 12, 20)), 14, 250 - 69)
            once('ds', 'drip', t=0.6); once('ds2', 'drip', t=1.7)
            caption(layer, "CONTACT INTERDIT", 0.5, t, y=22, accent=P['red'])
            cam = (1 + 0.15 * ease(t / 2.6), 90, 200)
        elif t < 5.0:                                                 # she reads; the paper blossoms
            tt = t - 2.6
            img = cell(t, 0.6, 1.0)
            paste(img, girl(t, 'letter', blink=tt > 1.6), 102, 250 - 83)
            k = ease((tt - 0.6) / 1.2)
            for i, a in enumerate((-120, -80, -50)):
                vine(img, 122 + i * 3, 216, 12, 610 + i, k, a, t, LEAF_L, 2, True)
            fireflies(img, t, 2, (76, 130, 176, 240), 12, (255, 240, 190))
            DR(img).rectangle([0, 0, W, H], fill=(20, 26, 60, 50))
            img = crop2(img, 79, 150, 90, 160)
            once('lp', 'paper', t=2.7); once('lb', 'chime', t=3.5)
            caption(layer, "UNE LETTRE DE SON PÈRE", 2.9, t, y=22, accent=AMBER)
        else:                                                         # corridor: he leaves; someone stands behind him
            tt = t - 5.0
            on = not (3.5 < tt < 4.1)                                 # blackout
            if tt < 2.0:
                x = lerp(96, 46, tt / 2.0)
                spr = doctor(phase=(-x / 26) % 1, prop='bag')[0].transpose(FLIP)
            else:
                x = 46
                spr, _ = doctor(prop='bag', blink=False, mouth='open' if tt > 2.7 else 'neutral', bob=1 if tt < 2.15 else 0)
                if tt < 2.6:
                    spr = spr.transpose(FLIP)
            img = corridor(t, 300, dead_from=420, lit=1 if on else 0)
            d = DR(img)
            if 0.8 < tt < 3.5:
                paste(img, man(True), 136, 254 - 69)
            if tt >= 4.1:
                for i in range(3):                                    # only fresh flowers where he stood
                    vine(img, 144 + i * 7, 256, 14 + i * 4, 640 + i, ease((tt - 4.1) / 0.5), -90, t, LEAF_L, 2, True)
            ground_shadow(img, x + 18, 254, 18); paste(img, spr, x, 254 - 64)
            dark(img, 0.25 if on else 0.93)
            front_leaves(img, 40 + tt * 5, 4)
            once('tn', 'whisper', t=7.3); once('off', 'switch', t=8.5); once('on', 'buzz', t=9.1); once('fl', 'hop', t=9.2)
            for i, bt in enumerate((8.6, 8.8, 9.0)):
                once(('far', i), 'step', 'stone', t=bt)
            fxd['tension'] = 0.2 if tt < 2.6 else 0.6
            cam = (1 + 0.14 * ease((tt - 2.4) / 2.5), 100, 200)
            if t > self.CUT - 0.12:
                dark(img, 1)
                once('cutoff', 'switch', t=self.CUT - 0.12)
        return img, cam, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("door", 0.8), ("wipe", 0.5), ("cross", 0.6), ("black", 0.6), ("cross", 0.6), ("black", 0.8)]

SOUND = {
    "surface": ["stone", "tile", "tile", "tile", "wood", "stone", "tile"],
    "ambience": ["wind", "hum", "muffled", "forest", "hum", "rain", "hum"],
    "music": [(0, 2.4, "dark"), (0, 5.8, "curious"), (2, 1.5, "silence"), (3, 0.2, "box"), (3, 6.8, "silence"),
              (4, 0.2, "dark"), (5, 0.0, "silence"), (5, 8.6, "dark"), (6, 2.6, "box"), (6, 5.0, "dark"), (6, 10.2, "cut")],
    "root": -4,
}

META = {
    "title": "Dr Pixel - Épisode 27 : La fille de la Déesse (SCP-166)",
    "file": "DrPixel-EP027-SCP-166.mp4",
    "voice": "Charon",
    "rev": 1,
    "tiktok_title": "Dr Pixel et la fille de la Déesse, SCP-166",
    "caption": ("Elle peut ramener l'humanité à l'âge de pierre... et son père lui cache un terrible secret 🦌 "
                "Tu lui pardonnerais, toi ? "
                "#scp #scpfoundation #scp166 #pixelart #animation "
                "· SCP-166 par Ross Fisher-Davis, réécrit par DrClef et Cerastes, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Et si une jeune fille pouvait renvoyer toute l'humanité à l'âge de pierre ? Ce soir, le docteur Pixel lui rend visite."},
    {"text": "Voici SCP-166. À moins de quinze mètres d'elle, tout ce que l'homme a fabriqué retourne à l'état sauvage. Les machines meurent, et des plantes poussent dans les caméras.",
     "say": "Voici S.C.P. un six six. À moins de quinze mètres d'elle, tout ce que l'homme a fabriqué retourne à l'état sauvage. Les machines meurent, et des plantes poussent dans les caméras."},
    {"text": "Derrière la vitre, la lumière s'éteint. Le métal s'effrite. Et dans le noir, quelque chose se lève, avec des bois et des sabots."},
    {"text": "Mais regarde mieux. Elle est timide, et elle a grandi dans un couvent. Ici, le danger, c'est nous. Un médecin fumeur a suffi à lui déclencher une crise d'asthme."},
    {"text": "Pourtant, un dossier secret ordonne de l'éliminer. Car sa mère, c'était la Déesse, et elle connaît d'instinct un rituel capable d'effacer notre civilisation."},
    {"text": "Sauf qu'un agent a refusé. Il a caché l'enfant en Irlande. Cet agent, c'était son père. Et c'est lui qui avait tué sa mère."},
    {"text": "Il travaille sur le même site qu'elle, sans le droit de lui parler. Alors, il a laissé une lettre. Tu lui pardonnerais, toi ? Abonne-toi pour la prochaine consultation."},
]
