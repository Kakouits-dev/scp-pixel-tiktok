"""Dr Pixel - Épisode 25 : « La partition inachevée » (SCP-012, A Bad Composition). FORMAT v3 « horreur rétro ».
Sujet sensible : carton d'avertissement, aucun geste, outil ni blessure montrés ou décrits (ellipses, ombres, notes).
SCP-012 by ITIFAMCO, SCP Wiki, CC BY-SA 3.0."""
import math
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import portrait, limb
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, bell_float, snow_layers,
                crop2, shake, crt, magnetic, silhouette)

FORMAT = "v3"

PAPER = (222, 200, 156)
PAPER_D = (184, 156, 112)
INK_R = (150, 26, 34)
INK_K = (52, 22, 28)
BLOOD = (214, 40, 52)
IRON = (74, 80, 92)
GOLD = (236, 190, 96)
_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
_BAY = np.tile(BAYER, (H // 4, W // 4)).astype(np.float32)


# ============================================================ tools of this episode
def light(img, lights, amb=(0.2, 0.2, 0.3)):
    """Multiply the image by an ambient colour plus dithered pools of light: (x, y, radius, (r, g, b))."""
    L = np.ones((H, W, 3), np.float32) * np.array(amb, np.float32)
    for (cx, cy, r, c) in lights:
        k = np.clip(1.15 - np.sqrt((_XX - cx) ** 2 + (_YY - cy) ** 2) / max(1, r), 0, 1)
        k = np.floor(k * 6 + _BAY) / 6
        L += k[:, :, None] * np.array(c, np.float32)
    a = np.array(img)
    a[:, :, :3] = np.clip(a[:, :, :3] * np.clip(L, 0, 1.25), 0, 255).astype(np.uint8)
    return Image.fromarray(a)


def infrared(img, t):
    """Infrared goggles: luminance mapped to a black / crimson / pale pink ramp, grain, scanlines."""
    a = np.array(img).astype(np.float32)
    l = (a[:, :, 0] * 0.35 + a[:, :, 1] * 0.45 + a[:, :, 2] * 0.2) / 255
    l = np.clip(l + (np.random.RandomState(int(t * 15)).rand(H, W) - 0.5) * 0.07, 0, 1)
    l = np.floor(l * 9 + _BAY) / 9
    pos = [0, 0.35, 0.7, 1.0]
    out = np.zeros_like(a); out[:, :, 3] = 255
    for c, ramp in enumerate(((16, 116, 226, 255), (6, 14, 70, 214), (18, 40, 84, 206))):
        out[:, :, c] = np.interp(l, pos, ramp)
    out[::3, :, :3] *= 0.86
    return Image.fromarray(out.astype(np.uint8))


def note(d, x, y, col, s=1, k=0):
    x, y = int(round(x)), int(round(y))
    d.ellipse([x - 1 - s, y - s, x + s, y + s], fill=col)
    d.line([x + s, y, x + s, y - 5 * s - 1], fill=col, width=max(1, s - 1))
    if k % 3 == 1:
        d.line([x + s, y - 5 * s - 1, x + s + 2 * s, y - 3 * s], fill=col, width=max(1, s - 1))
    elif k % 3 == 2:
        d.line([x + s, y - 5 * s - 1, x + s + 4 * s, y - 5 * s - 2], fill=col, width=max(1, s))
        d.line([x + s + 4 * s, y - 5 * s - 2, x + s + 4 * s, y - s], fill=col, width=max(1, s - 1))
        d.ellipse([x + 3 * s, y - s, x + 5 * s, y + s], fill=col)


def score(w, h, staves, gap, filled, seed=12, s=1):
    """The sheet: aged paper, staves, red and black notes, and an unfinished end. Returns (image, note list)."""
    r = rng(seed)
    img = new(w, h, rgba(PAPER)); d = ImageDraw.Draw(img)
    for _ in range(w * h // 26):
        d.point((r.randrange(w), r.randrange(h)), fill=rgba(mix(PAPER, PAPER_D, r.random())))
    for _ in range(4):
        x, y, q = r.randrange(w), r.randrange(h), r.randint(w // 14, w // 7)
        d.ellipse([x - q, y - q // 2, x + q, y + q // 2], outline=rgba(mix(PAPER, PAPER_D, 0.6)))
    d.rectangle([0, 0, w - 1, h - 1], outline=rgba(PAPER_D))
    for _ in range(w // 5):                                   # torn edges
        x = r.randrange(w); e = r.randint(1, max(1, h // 60))
        d.rectangle([x, h - e, x + 2, h], fill=(0, 0, 0, 0))
        y = r.randrange(h); d.rectangle([w - e, y, w, y + 2], fill=(0, 0, 0, 0))
    m = max(3, w // 14); pitch = (h - 2 * m) / staves
    notes = []
    for i in range(staves):
        y0 = m + i * pitch + pitch * 0.32
        for j in range(5):
            d.line([m, y0 + j * gap, w - m, y0 + j * gap], fill=rgba((120, 78, 62)))
        for bx in range(m, w - m + 1, max(8, (w - 2 * m) // 3)):
            d.line([bx, y0, bx, y0 + 4 * gap], fill=rgba((120, 78, 62)))
        x = m + 3 * s + 3
        while x < w - m - 3 * s:
            if (i + x / w) / staves < filled:
                y = y0 + r.randint(0, 8) * gap / 2
                c = INK_R if r.random() < 0.6 else INK_K
                note(d, x, y, rgba(c), s, r.randrange(3)); notes.append((x, y, c))
            x += r.randint(5 * s + 1, 8 * s + 2)
    return img, notes


def person(suit=(196, 120, 50), hat=None, arm=95, bend=-8, back=False, hair=(60, 42, 36), bob=0):
    """Supporting characters. 40x66 canvas, feet at y=63. back=True: seen from behind (no face)."""
    img = new(40, 66); d = ImageDraw.Draw(img); cx = 18; b = bob
    dk = mix(suit, (20, 16, 30), 0.35)
    d.rectangle([cx - 5, 45, cx - 1, 61], fill=rgba(dk)); d.rectangle([cx + 1, 45, cx + 5, 61], fill=rgba(suit))
    d.rectangle([cx - 6, 61, cx - 1, 63], fill=rgba((50, 40, 40))); d.rectangle([cx + 1, 61, cx + 7, 63], fill=rgba((50, 40, 40)))
    d.rounded_rectangle([cx - 8, 24 + b, cx + 8, 48], radius=3, fill=rgba(suit))
    d.rectangle([cx - 8, 26 + b, cx - 5, 47], fill=rgba(dk)); d.rectangle([cx - 8, 41, cx + 8, 43], fill=rgba((60, 48, 44)))
    d.rectangle([cx - 2, 20 + b, cx + 2, 24 + b], fill=rgba(P['skin_d']))
    d.rounded_rectangle([cx - 7, 7 + b, cx + 7, 21 + b], radius=5, fill=rgba(P['skin']))
    d.rounded_rectangle([cx - 8, 5 + b, cx + 7, (18 if back else 10) + b], radius=4, fill=rgba(hair))
    if not back:
        d.rectangle([cx - 8, 8 + b, cx - 4, 15 + b], fill=rgba(hair))
        d.rectangle([cx + 2, 13 + b, cx + 3, 14 + b], fill=rgba(OUT[:3])); d.rectangle([cx + 6, 13 + b, cx + 6, 14 + b], fill=rgba(OUT[:3]))
        d.line([cx + 3, 18 + b, cx + 6, 18 + b], fill=rgba(P['skin_d']))
    if hat:
        d.rectangle([cx - 11, 8 + b, cx + 11, 9 + b], fill=rgba(hat)); d.rectangle([cx - 6, 2 + b, cx + 6, 8 + b], fill=rgba(hat))
        d.rectangle([cx - 6, 6 + b, cx + 6, 7 + b], fill=rgba(mix(hat, (30, 20, 20), 0.5)))
    (_, _), (hx, hy) = limb(d, cx + 5, 28 + b, arm, 9, bend, 8, 4, suit, dk)
    d.ellipse([hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5], fill=rgba(P['skin']))
    return outline(img), (hx, hy)


def rain(img, t, seed=5, n=70, area=(0, 0, W, H), col=(150, 176, 220)):
    d = ImageDraw.Draw(img); r = rng(seed); x0, y0, x1, y1 = area
    for i in range(n):
        sp = r.uniform(190, 330); L = 3 + int(sp / 60)
        x = x0 + (r.uniform(0, x1 - x0) - t * sp * 0.22) % (x1 - x0)
        y = y0 + (r.uniform(0, y1 - y0) + t * sp) % (y1 - y0)
        d.line([x, y, x - 1, y + L], fill=rgba(mix((50, 60, 100), col, (sp - 190) / 140)))


def ribbon(d, t, y0, amp, gap, col, ph=0.0, speed=1.4, x0=0, x1=W):
    """Five floating staff lines waving through the air."""
    for j in range(5):
        pts = [(x, y0 + j * gap + math.sin(x * 0.03 + t * speed + ph) * amp) for x in range(x0, x1 + 6, 6)]
        d.line(pts, fill=col)


def face(img, dy=0, **kw):
    paste(img, portrait(**kw), (W - 100) // 2 - 4, H - 142 + dy)


# ============================================================ S1 WARNING CARD, then the storm over a broken tomb in Italy
class E1:
    dur = 9.6

    def __init__(self):
        r = rng(1201)
        sky = dither_grad(W, H, [(0, (14, 14, 34)), (0.4, (38, 36, 70)), (0.75, (84, 66, 96)), (1, (110, 80, 96))], 11)
        d = ImageDraw.Draw(sky)
        for base, amp, c, f in ((206, 14, (44, 40, 72), 0.035), (222, 10, (34, 34, 56), 0.05)):
            d.polygon([(0, H)] + [(x, base + math.sin(x * f + base) * amp) for x in range(0, W + 6, 6)] + [(W, H)], fill=rgba(c))
        self.sky = sky
        b = new(W, H); d = ImageDraw.Draw(b)
        d.rectangle([0, 250, W, H], fill=rgba((52, 54, 50)))
        for i in range(120):
            x, y = r.randrange(W), r.randrange(252, H)
            d.line([x, y, x + r.randint(1, 5), y], fill=rgba(r.choice([(40, 44, 42), (70, 74, 60), (62, 60, 58)])))
        for i in range(9):                                    # wet flagstones up to the door
            d.rounded_rectangle([4 + i * 14, 252 + i % 2, 15 + i * 14, 256 + i % 2], radius=2, fill=rgba((96, 94, 104)))
        ST, SD, SL = (142, 132, 126), (98, 90, 96), (180, 170, 156)
        d.rectangle([78, 242, 178, 250], fill=rgba(SD)); d.rectangle([82, 236, 174, 242], fill=rgba(ST))
        d.rectangle([88, 166, 168, 236], fill=rgba(SD))
        for y in range(168, 236, 9):
            for x in range(88 + (y // 9 % 2) * 7, 168, 14):
                d.rectangle([x, y, min(167, x + 12), y + 7], fill=rgba(mix(SD, ST, 0.3 + 0.4 * r.random())))
        for x in (86, 104, 146, 164):                         # columns, one of them snapped
            top = 160 if x != 164 else 196
            d.rectangle([x, top, x + 8, 236], fill=rgba(ST)); d.rectangle([x + 1, top, x + 2, 236], fill=rgba(SL))
            d.rectangle([x + 7, top, x + 8, 236], fill=rgba(SD))
            if x != 164:
                d.rectangle([x - 2, 157, x + 10, 161], fill=rgba(SL))
        d.polygon([(80, 158), (128, 124), (140, 134), (146, 148), (150, 158)], fill=rgba(ST))   # torn pediment
        d.polygon([(92, 154), (127, 131), (136, 144), (138, 154)], fill=rgba(SD))
        d.line([(128, 124), (122, 140), (130, 150), (124, 170), (132, 190)], fill=rgba((40, 34, 44)), width=2)
        for (x, y, q) in ((168, 246, 7), (152, 250, 5), (176, 254, 6), (70, 252, 4), (160, 262, 5)):
            d.polygon([(x - q, y + q), (x - q + 2, y - q), (x + q - 1, y - q + 2), (x + q, y + q)], fill=rgba(ST))
        d.rectangle([116, 190, 142, 236], fill=rgba(SL)); d.ellipse([116, 178, 142, 204], fill=rgba(SL))
        d.rectangle([119, 192, 139, 236], fill=rgba((14, 10, 18))); d.ellipse([119, 181, 139, 203], fill=rgba((14, 10, 18)))
        self.tomb = outline(b)

    def cypress(self, img, t, x, h, col):
        s = math.sin(t * 2.1 + x) * 4 + 3
        ImageDraw.Draw(img).polygon([(x - 7, 250), (x - 8, 250 - h * 0.4), (x - s, 250 - h), (x + 8, 250 - h * 0.4), (x + 7, 250)], fill=rgba(col))

    def frame(self, t0):
        layer = new(W, H)
        if fx.warning_card(layer, ("SCÈNES CHOQUANTES", "THÈMES SENSIBLES"), t0):
            return new(W, H, rgba((10, 8, 14))), None, layer, {}
        t = t0 - 2.4
        img = self.sky.copy(); d = DR(img)
        bolt = 0.0
        for i, bt in enumerate((0.05, 2.9, 5.2, 8.0)):
            if bt <= t < bt + 0.5:
                bolt = 1 - (t - bt) / 0.5 if int((t - bt) * 16) % 3 != 1 else 0.2
                once(('thunder', i), 'slam', t=2.4 + bt)
                if t < bt + 0.2:
                    r = rng(40 + i); x, y = 40 + i * 28, 0; pts = [(x, y)]
                    while y < 190:
                        x += r.randint(-11, 11); y += r.randint(10, 20); pts.append((x, y))
                    d.line(pts, fill=rgba((236, 230, 255)), width=2)
        for i in range(7):                                    # racing clouds
            x = (i * 47 + t * (9 + i % 3 * 6)) % 260 - 50
            d.ellipse([x, 14 + i * 13 % 60, x + 66, 34 + i * 13 % 60], fill=(24, 22, 44, 190))
        for x, h, c in ((18, 92, (22, 32, 40)), (40, 70, (26, 38, 46)), (62, 84, (20, 30, 38))):
            self.cypress(img, t, x, h, c)
        img.alpha_composite(self.tomb)
        gl = 0.5 + 0.5 * math.sin(t * 2.4)
        glow(img, 129, 214, 18, BLOOD, 0.16 + 0.16 * gl)
        x = lerp(-34, 40, t / 3.0) if t < 3.0 else (40 if t < 4.8 else lerp(40, 108, (t - 4.8) / 2.6))
        walking = t < 3.0 or 4.8 <= t < 7.4
        fade = clamp((t - 6.8) / 0.8)
        spr, _ = doctor(phase=(x / 26) % 1 if walking else None, prop='bag', blink=auto_blink(t),
                        bob=1 if 3.0 < t < 3.15 else 0)
        if fade < 1:
            if fade > 0:
                a = np.array(spr); a[:, :, :3] = (a[:, :, :3] * (1 - fade * 0.8)).astype(np.uint8)
                a[:, :, 3] = (a[:, :, 3] * (1 - fade)).astype(np.uint8); spr = Image.fromarray(a)
            ground_shadow(img, x + 18, 251, 18, light_x=130, strength=int(90 * (1 - fade)))
            paste(img, spr, x, 251 - 64)
        img = light(img, [(129, 216, 46, (0.5, 0.12, 0.14))], (0.62 + bolt * 0.6, 0.64 + bolt * 0.6, 0.78 + bolt * 0.5))
        rain(img, t, 5, 90)
        for k in range(int(t / 0.7)):
            once(('drip', k), 'drip', t=2.4 + 0.7 * (k + 1))
        cam = (1 + 0.55 * ease((t - 4.8) / 3.4), 129, 206)
        if 3.0 < t < 4.8:                                     # cut-in: something glows inside the tomb
            img = crop2(img, 100, 158, 60, 107)
            d = DR(img)
            for i in range(4):
                nx, ny, al = bell_float(t, i, 4, 84 + i * 4, 210, rise=110, sway=14, speed=0.5)
                note(d, nx, ny, rgba(BLOOD, al), 2, i)
            once('whisper', 'whisper', t=2.4 + 3.1)
            caption(layer, "TOMBEAU EN RUINE", 2.4 + 3.1, t0, y=286, accent=BLOOD)
            cam = None
        elif t < 3.0:
            ti = text_img("DR PIXEL", (244, 242, 236), shadow=(22, 18, 36), scale=3)
            ty = int(lerp(-40, 54, ease_out(t / 0.6)) - ease((t - 2.4) / 0.6) * 130)
            paste(layer, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 25", GOLD, shadow=(22, 18, 36))
                paste(layer, st, (W - st.width) // 2, ty + 44)
        else:
            caption(layer, "SCP-012", 2.4 + 5.0, t0, y=22, accent=BLOOD, glitch=True)
        return img, cam, layer, {'vignette': 0.45, 'tension': 0.35 * bolt}


# ============================================================ S2 THE CRYPT: a lantern, the sheet, and a shadow that conducts
class E2:
    dur = 8.2

    def __init__(self):
        r = rng(1202)
        b = new(W, H, rgba((104, 94, 100))); d = ImageDraw.Draw(b)
        for y in range(0, 244, 14):
            for x in range(-(y // 14 % 2) * 12, W, 24):
                d.rectangle([x + 1, y + 1, x + 22, y + 12], fill=rgba(mix((108, 98, 102), (140, 126, 118), r.random())))
        for cx in (30, 150):                                  # niches with urns
            d.rectangle([cx - 14, 150, cx + 14, 196], fill=rgba((40, 34, 44))); d.ellipse([cx - 14, 136, cx + 14, 164], fill=rgba((40, 34, 44)))
            d.ellipse([cx - 7, 174, cx + 7, 192], fill=rgba((170, 104, 70))); d.rectangle([cx - 4, 168, cx + 4, 176], fill=rgba((150, 88, 60)))
            d.line([cx - 6, 182, cx + 6, 182], fill=rgba((60, 36, 36)))
        d.polygon([(66, 0), (74, 26), (90, 38), (104, 28), (120, 32), (128, 0)], fill=rgba((26, 28, 58)))   # hole in the vault
        d.line([(90, 38), (86, 60), (94, 80), (88, 104)], fill=rgba((60, 50, 60)))
        d.rectangle([0, 244, W, H], fill=rgba((92, 84, 90)))
        for i in range(12):
            d.line([i * 34 - 100, H, 90 + (i - 6) * 12, 244], fill=rgba((72, 64, 74)))
        for y in (252, 266, 288):
            d.line([0, y, W, y], fill=rgba((72, 64, 74)))
        d.rectangle([92, 214, 172, 246], fill=rgba((164, 152, 140))); d.rectangle([88, 206, 176, 215], fill=rgba((190, 178, 160)))
        d.rectangle([98, 220, 166, 240], outline=rgba((120, 108, 106)))
        for x in range(104, 164, 12):
            d.ellipse([x, 225, x + 7, 235], outline=rgba((120, 108, 106)))
        for (x, y, q) in ((78, 248, 6), (60, 254, 4), (112, 256, 5), (84, 262, 4)):
            d.polygon([(x - q, y + q), (x - q + 2, y - q), (x + q, y - q + 2), (x + q, y + q)], fill=rgba((140, 126, 118)))
        self.bg = outline(b)
        self.small, _ = score(26, 20, 2, 1, 0.75)
        self.big, self.notes = score(168, 250, 5, 6, 0.62, s=2)

    def room(self, t, x, walk, conduct=0.0):
        img = self.bg.copy(); d = DR(img)
        d.polygon([(72, 30), (122, 30), (160, 244), (82, 244)], fill=(150, 170, 230, 34))
        arm = 40
        lx, ly = x + 34, 214 + math.sin(t * 3) * 1.5
        sh, _ = person((0, 0, 0), hat=(0, 0, 0), arm=lerp(60, -28 + math.sin(math.floor(t * 5) * 1.7) * 26, conduct), bend=lerp(-8, -14, conduct))
        sh = silhouette(sh, (20, 14, 26), 215).resize((40 * 3, 66 * 3), Image.NEAREST)
        paste(img, sh, max(-28, x - 40) + math.sin(t * 3) * 2, 46)
        paste(img, self.small, 122, 189)
        spr, (hx, hy) = person((150, 124, 80), hat=(120, 86, 54), arm=arm, bend=-30, bob=int(walk and math.sin(x * 0.5) > 0))
        if walk:
            s = 1 if math.sin(x * 0.45) > 0 else -1
            a = np.array(spr); a[52:, :] = np.roll(a[52:, :], s, axis=1); spr = Image.fromarray(a)
            once(('st', int(x / 13)), 'step', 'stone')
        ground_shadow(img, x + 18, 250, 18, light_x=lx)
        paste(img, spr, x, 250 - 64)
        lx, ly = x + hx, 250 - 64 + hy
        d.line([lx, ly, lx, ly + 4], fill=rgba((40, 34, 40)))
        d.rectangle([lx - 3, ly + 4, lx + 3, ly + 12], fill=rgba((255, 226, 140)), outline=rgba((70, 54, 40)))
        fl = 0.9 + 0.1 * math.sin(t * 17) * math.sin(t * 5)
        img = light(img, [(lx, ly + 8, 105 * fl, (0.95, 0.72, 0.42)), (98, 60, 70, (0.12, 0.16, 0.34)),
                          (135, 198, 30, (0.4 * conduct, 0.04, 0.05))], (0.16, 0.16, 0.26))
        rain(img, t, 9, 26, (74, 26, 122, 206))
        snow_layers(img, t * 0.3, 21, (0, 90, W, 240), 0.3)
        return img

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.5, 'tension': 0.1}
        for k in range(int(t / 1.1) + 1):
            once(('dr', k), 'drip', t=0.3 + k * 1.1)
        if t < 2.8:
            img = self.room(t, lerp(-36, 60, ease(t / 2.6)), t < 2.5)
            cam = (1 + 0.15 * ease(t / 2.8), 110, 200)
            caption(layer, "ITALIE DU NORD", 0.4, t, y=22, accent=GOLD)
        elif t < 5.6:                                         # POV: the lantern sweeps over the sheet
            tt = t - 2.8
            once('paper', 'paper', t=2.8)
            img = new(W, H, rgba((60, 52, 58))); d = ImageDraw.Draw(img)
            for y in range(0, H, 40):
                d.line([0, y, W, y + 6], fill=rgba((44, 38, 46)))
            paste(img, self.big, 6, 38)
            for i, (nx, ny, c) in enumerate(self.notes):
                if int(t * 3 + i * 1.7) % 9 == 0:
                    note(d, 6 + nx, 38 + ny, rgba(BLOOD), 2, i)
            lx, ly = 40 + 100 * ease(tt / 2.4), 90 + 130 * ease(tt / 2.6)
            img = light(img, [(lx, ly, 120, (1.0, 0.8, 0.5))], (0.12, 0.1, 0.16))
            caption(layer, "SUR LE MONT GOLGOTHA", 3.1, t, y=286, accent=GOLD)
            cam = (1 + 0.1 * tt / 2.8, 90, 190)
        else:                                                 # he has not moved. His shadow has.
            once('wrong', 'reveal', t=5.9)
            c = ease((t - 5.9) / 0.4)
            img = self.room(t, 60, False, conduct=c)
            cam = (1 + 0.12 * ease((t - 5.6) / 3), 80, 170)
            caption(layer, "PARTITION INACHEVÉE", 6.2, t, y=22, accent=BLOOD, glitch=True)
            fxd['tension'] = 0.6 * c
        return img, cam, layer, fxd


# ============================================================ S3 THE LAB: berries? No.
class E3:
    dur = 8.2

    def __init__(self):
        b = new(W, H, rgba((176, 206, 214))); d = ImageDraw.Draw(b)
        for x in range(0, W, 20):
            d.line([x, 0, x, 244], fill=rgba((160, 192, 202)))
        for y in range(0, 244, 20):
            d.line([0, y, W, y], fill=rgba((160, 192, 202)))
        d.rectangle([0, 244, W, H], fill=rgba((122, 140, 156)))
        for x in range(0, W, 30):
            d.line([x, 244, x * 1.4 - 36, H], fill=rgba((106, 124, 142)))
        d.rectangle([8, 96, 92, 100], fill=rgba((96, 116, 134)))
        for i in range(7):                                    # flasks on the shelf
            c = ((90, 200, 170), (240, 180, 80), (120, 140, 230), (230, 110, 140))[i % 4]; x = 12 + i * 11
            d.rectangle([x + 2, 80, x + 4, 88], fill=rgba((220, 236, 240))); d.ellipse([x, 86, x + 7, 95], fill=rgba(c))
        d.rectangle([104, 84, 172, 136], fill=rgba((50, 58, 74))); d.rectangle([108, 88, 168, 132], fill=rgba((14, 34, 38)))
        d.rectangle([134, 136, 142, 146], fill=rgba((50, 58, 74)))
        d.rectangle([72, 196, W, 203], fill=rgba((232, 238, 242))); d.rectangle([76, 203, 82, 246], fill=rgba((150, 164, 178)))
        d.rectangle([90, 203, 172, 244], fill=rgba((196, 208, 218)))
        for x in (92, 120, 147):
            d.rectangle([x, 206, x + 23, 240], outline=rgba((150, 164, 178))); d.rectangle([x + 9, 212, x + 14, 213], fill=rgba((90, 104, 120)))
        d.rectangle([90, 191, 108, 195], fill=rgba((46, 50, 64))); d.rectangle([103, 172, 107, 192], fill=rgba((70, 76, 94)))   # microscope
        d.polygon([(90, 166), (95, 162), (106, 178), (100, 184)], fill=rgba((90, 98, 118))); d.rectangle([92, 185, 104, 187], fill=rgba((46, 50, 64)))
        d.rectangle([128, 180, 164, 195], fill=rgba((150, 60, 62))); d.rectangle([130, 182, 162, 193], fill=rgba((186, 84, 78)))
        b = outline(b)
        self.bg = b

    def cells(self, t):
        """Microscope view: drifting red blood cells, stylised."""
        img = new(W, H, rgba((255, 214, 196))); d = ImageDraw.Draw(img); r = rng(33)
        for i in range(60):
            sp = r.uniform(4, 14); q = r.randint(9, 15)
            x = (r.uniform(0, 220) + t * sp) % 220 - 20; y = r.uniform(50, 270) + math.sin(t * 0.9 + i) * 5
            ry = q * (0.62 + 0.3 * math.sin(t * 0.8 + i * 2))
            c = mix((206, 50, 58), (232, 98, 92), r.random())
            d.ellipse([x - q, y - ry, x + q, y + ry], fill=rgba(c), outline=rgba((150, 26, 44)))
            d.ellipse([x - q * 0.45, y - ry * 0.45, x + q * 0.45, y + ry * 0.45], fill=rgba(mix(c, (255, 214, 196), 0.35)))
        a = np.array(img); m = (_XX - 90) ** 2 + (_YY - 160) ** 2
        a[m > 84 ** 2] = (12, 14, 22, 255); a[(m > 81 ** 2) & (m <= 84 ** 2)] = (90, 98, 118, 255)
        img = Image.fromarray(a); d = ImageDraw.Draw(img)
        d.line([90, 80, 90, 240], fill=rgba((90, 40, 50))); d.line([10, 160, 170, 160], fill=rgba((90, 40, 50)))
        for k in range(-7, 8):
            d.line([90 + k * 10, 157, 90 + k * 10, 163], fill=rgba((90, 40, 50)))
        return img

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.3, 'tension': 0.0}
        if t < 2.7:
            img = self.bg.copy(); d = DR(img)
            for i in range(3):                                # berries spinning on the screen
                x, y = 122 + i * 16, 106 + math.sin(t * 3 + i) * 3
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=rgba(((210, 50, 80), (90, 70, 180), (200, 40, 60))[i]))
                d.point((x - 2, y - 2), fill=rgba((255, 220, 230))); d.line([x, y - 5, x + 2, y - 9], fill=rgba((90, 190, 110)))
            img.alpha_composite(text_img("BAIES ?", (130, 240, 190)), (118, 116))
            crt(img, (108, 88, 168, 132), t, 3)
            img.alpha_composite(text_img("SCP", (250, 220, 200)), (138, 181))
            for i in range(3):
                bx, by, al = bell_float(t, i, 3, 34 + i * 11, 86, rise=14, sway=2, speed=0.8)
                d.ellipse([bx - 1, by - 1, bx + 1, by + 1], fill=(255, 255, 255, al))
            lean = 0.6 < t
            spr, _ = doctor(front=(20, -60) if lean else 'down', blink=auto_blink(t, 2.2), bob=1 if 0.6 < t < 0.8 else 0,
                            mouth='neutral' if t < 1.7 else 'smile')
            ground_shadow(img, 68, 246, 18, light_x=140); paste(img, spr, 50, 246 - 64)
            if t > 1.3:
                once('sw', 'switch', t=1.3)
                glow(img, 98, 188, 9, (255, 240, 190), 0.4)
            cam = (1 + 0.2 * ease((t - 1.2) / 1.5), 96, 180)
            caption(layer, "ENCRE ROUGE ET NOIRE", 0.3, t, y=22)
        elif t < 5.4:                                         # the reveal, seen through the eyepiece
            tt = t - 2.7
            once('focus', 'crt', t=2.7); once('blood', 'hit', t=4.0)
            img = self.cells(t)
            if tt < 0.9:                                      # focusing
                q = max(2, int(14 * (1 - tt / 0.9)))
                img = img.resize((W // q, H // q), Image.BILINEAR).resize((W, H), Image.NEAREST)
            if t > 4.0:
                caption(layer, "SANG HUMAIN", 4.0, t, y=286, accent=BLOOD, box=(60, 10, 20), glitch=True)
                fxd['tension'] = 0.5
                if t < 4.25:
                    img = shake(img, t, 2)
            cam = (1 + 0.15 * ease(tt / 2.7), 90, 160)
        elif t < 7.6:                                         # several donors: silhouettes light up one by one
            tt = t - 5.4
            img = new(W, H, rgba((10, 24, 28))); d = DR(img)
            for y in range(0, H, 16):
                d.line([0, y, W, y], fill=rgba((16, 40, 44)))
            head, _ = person((0, 0, 0)); head = head.crop((4, 3, 34, 36))
            for i in range(9):
                x, y = 14 + i % 3 * 53, 58 + i // 3 * 72
                on = tt > 0.12 + i * 0.17
                d.rectangle([x, y, x + 46, y + 62], fill=rgba((24, 60, 62) if on else (14, 32, 36)), outline=rgba((70, 170, 150) if on else (30, 70, 70)))
                if on:
                    once(('d', i), 'boop', t=5.52 + i * 0.17)
                    paste(img, silhouette(head, (214, 70, 76)), x + 8, y + 6)
                    img.alpha_composite(text_img(f"NO {i + 1}", (150, 240, 200)), (x + 11, y + 46))
            crt(img, (0, 0, W - 1, H - 1), t, 5)
            caption(layer, "PLUSIEURS PERSONNES", 5.8, t, y=22, accent=BLOOD)
            fxd['tension'] = 0.3
        else:
            tt = t - 7.6
            img = dither_grad(W, H, [(0, (60, 96, 110)), (1, (24, 40, 56))], 8)
            glow(img, 20, 150, 60, BLOOD, 0.14)
            face(img, brow='raise', mouth='open' if tt < 0.8 else 'neutral', blink=auto_blink(tt, 2.4, 0.5), bubble='!' if tt < 1.2 else None)
            cam = (1 + 0.2 * ease(tt / 3), 90, 220); fxd['tension'] = 0.35
        return img, cam, layer, fxd


# ============================================================ S4 SITE-19: two agents, a wall, and nothing else matters
class E4:
    dur = 7.8

    def __init__(self):
        r = rng(1204)
        b = new(W, H, rgba((92, 100, 92))); d = ImageDraw.Draw(b)
        d.rectangle([0, 0, W, 46], fill=rgba((58, 64, 62))); d.rectangle([0, 46, W, 49], fill=rgba((40, 44, 46)))
        d.rectangle([0, 210, W, 248], fill=rgba((70, 80, 78))); d.rectangle([0, 208, W, 210], fill=rgba((48, 56, 56)))
        d.rectangle([0, 248, W, H], fill=rgba((78, 72, 70)))
        for y in range(256, H, 12):
            d.line([0, y, W, y], fill=rgba((64, 58, 58)))
        self.bg = outline(b)
        self.wall = []                                        # chalk staves, revealed stroke by stroke
        for i in range(6):
            y0 = 58 + i * 25
            for x in range(8, 172, 9):
                self.wall.append((x, y0 + r.randint(0, 7) * 1.5, r.randrange(3), i))
        self.sheet, _ = score(22, 16, 2, 1, 0.7)

    def room(self, t, prog, people=True, dark=0.0):
        img = self.bg.copy(); d = ImageDraw.Draw(img)
        n = int(len(self.wall) * prog)
        for i in range(6):
            y0 = 58 + i * 25
            e = clamp(prog * 6 - i)
            if e > 0:
                for j in range(5):
                    d.line([5, y0 + j * 3, 5 + 170 * e, y0 + j * 3 + (j % 2)], fill=rgba((150, 160, 150)))
        for (x, y, k, i) in self.wall[:n]:
            note(d, x, y, rgba((232, 236, 224)), 1, k)
        sw = math.sin(t * 1.9) * 9; lx = 90 + sw
        d.line([90, 0, lx, 40], fill=rgba((26, 28, 32))); d.polygon([(lx - 9, 46), (lx + 9, 46), (lx + 4, 39), (lx - 4, 39)], fill=rgba((40, 70, 64)))
        d.rectangle([66, 226, 114, 230], fill=rgba((120, 88, 60)))
        for x in (69, 109):
            d.rectangle([x, 230, x + 2, 262], fill=rgba((90, 64, 46)))
        paste(img, self.sheet, 79, 217)
        q = math.floor(t * 5)
        if people:
            for i, x in enumerate((14, 126)):
                a = -60 + math.sin(q * 2.3 + i * 2) * 38
                spr, _ = person((86, 110, 140), arm=a, bend=-20, back=True, hair=((60, 42, 36), (150, 110, 60))[i], bob=int(q + i) % 2)
                if i == 0:
                    spr = spr.transpose(FLIP)
                ground_shadow(img, x + 20, 262, 20, light_x=lx); paste(img, spr, x, 262 - 64)
        else:                                                 # the ellipse: only two caps are left on the floor
            for x in (30, 140):
                d.rectangle([x, 262, x + 13, 264], fill=rgba((50, 70, 96))); d.ellipse([x + 1, 257, x + 10, 266], fill=rgba((70, 94, 126)))
        fl = 0.35 if int(t * 13) % 11 == 0 else 1.0
        return light(img, [(lx, 60, 150, (0.75 * fl, 0.72 * fl, 0.5 * fl)), (90, 222, 34, (0.5, 0.06, 0.08)),
                           (lx, 236, 110, (0.42 * fl, 0.4 * fl, 0.3 * fl))], (0.42, 0.44, 0.5))

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.5, 'tension': 0.25}
        if t < 2.4:
            once('crt', 'crt', t=0.0)
            img = self.room(t, 0.10 + 0.05 * t)
            img = magnetic(img, t); crt(img, (0, 0, W - 1, H - 1), t, 2)
            img.alpha_composite(text_img(f"REC 03:12:{int(t * 9) % 60:02d}", (230, 240, 220)), (100, 302))
            caption(layer, "SITE-19", 0.3, t, y=22)
        elif t < 5.0:                                         # jump cuts: the wall fills up
            k = int((t - 2.4) / 0.52)
            once(('cut', k), 'static', t=2.4 + k * 0.52); once(('sc', k), 'scurry', t=2.5 + k * 0.52)
            img = self.room(t, 0.3 + 0.14 * k)
            z = (1.0, 1.5, 1.15, 1.8, 1.3)[k % 5]
            cam = (z, (90, 40, 90, 146, 90)[k % 5], (160, 200, 150, 200, 130)[k % 5])
            caption(layer, "ÉCRIRE LA SUITE", 2.6, t, y=286, accent=BLOOD, glitch=True)
            fxd['tension'] = 0.3 + 0.1 * k
        elif t < 5.9:                                         # blackout
            once('off', 'switch', t=5.0); once('br', 'breath', t=5.1)
            img = new(W, H, rgba((8, 7, 12))); fxd['tension'] = 0.4
        else:                                                 # light again. Nobody.
            once('on', 'buzz', t=5.9); once('empty', 'hit', t=5.95)
            img = self.room(t, 0.93, people=False)
            cam = (1 + 0.28 * ease((t - 5.9) / 3.2), 90, 205)
            caption(layer, "RAISON : PERDUE", 6.4, t, y=22, accent=BLOOD)
        return img, cam, layer, fxd


# ============================================================ S5 CONTAINMENT: infrared, an iron box on four chains
def hanging_box(opened=0.0, w=54):
    b = new(w + 10, 60); d = ImageDraw.Draw(b)
    d.rectangle([4, 6, w + 4, 44], fill=rgba(IRON)); d.rectangle([4, 6, w + 4, 10], fill=rgba((120, 128, 142)))
    d.rectangle([4, 40, w + 4, 44], fill=rgba((46, 50, 62)))
    for x in range(8, w + 2, 9):
        for y in (13, 37):
            d.rectangle([x, y, x + 1, y + 1], fill=rgba((160, 168, 180)))
    d.rectangle([w // 2 - 9, 19, w // 2 + 16, 31], fill=rgba((226, 186, 60))); d.rectangle([w // 2 - 7, 20, w // 2 + 14, 30], fill=rgba((40, 34, 30)))
    b.alpha_composite(text_img("012", (240, 210, 90)).crop((0, 3, 18, 10)), (w // 2 - 5, 22))
    if opened > 0:                                            # the bottom hatch lets the sheet slide out
        h = int(14 * opened)
        d.rectangle([10, 44, w - 2, 44 + h], fill=rgba(PAPER)); d.rectangle([4, 44, 8, 44 + h], fill=rgba((96, 104, 118)))
        for y in range(46, 44 + h, 2):
            d.line([13, y, w - 6, y], fill=rgba((150, 70, 60)))
    return outline(b)


class E5:
    dur = 8.0

    def __init__(self):
        b = new(W, H, rgba((86, 88, 98))); d = ImageDraw.Draw(b)
        d.polygon([(0, 0), (W, 0), (146, 50), (34, 50)], fill=rgba((56, 58, 68)))
        d.polygon([(0, 0), (34, 50), (34, 226), (0, 280)], fill=rgba((66, 68, 78)))
        d.polygon([(W, 0), (146, 50), (146, 226), (W, 280)], fill=rgba((66, 68, 78)))
        d.polygon([(34, 226), (146, 226), (W, 280), (W, H), (0, H), (0, 280)], fill=rgba((104, 104, 112)))
        for x in range(34, 147, 16):
            d.line([x, 50, x, 226], fill=rgba((70, 72, 82))); d.line([x, 226, 90 + (x - 90) * 2.4, H], fill=rgba((84, 84, 94)))
        for y in (92, 136, 180):
            d.line([34, y, 146, y], fill=rgba((70, 72, 82)))
        d.rectangle([74, 160, 106, 226], fill=rgba((60, 62, 74))); d.rectangle([77, 163, 103, 226], fill=rgba((120, 124, 136)))
        self.bg = outline(b)

    def room(self, t, x, walk=False, opened=0.0, front='down', mouth='neutral'):
        img = self.bg.copy(); d = DR(img)
        s = math.sin(t * 1.3) * 5
        for cx in (62, 82, 100, 120):
            for y in range(20, 92, 5):
                xx = lerp(cx, cx + s, (y - 20) / 72)
                d.rectangle([xx, y, xx + 1, y + 3], fill=rgba((170, 176, 188) if y % 2 else (120, 126, 140)))
        d.ellipse([62 + s, 262, 122 + s, 274], fill=(20, 18, 28, 110))
        paste(img, hanging_box(opened), 58 + s, 86)
        spr, _ = doctor(phase=(x / 26) % 1 if walk else None, front=front, mouth=mouth, blink=auto_blink(t))
        ground_shadow(img, x + 18, 286, 18); paste(img, spr, x, 286 - 64)
        return img

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.55, 'tension': 0.15}
        for k in range(int(t / 1.5) + 1):
            once(('ch', k), 'clank', t=0.7 + 1.5 * k)
        if t < 2.0:                                           # the iron door and its warning
            img = dither_grad(W, H, [(0, (50, 54, 66)), (1, (30, 32, 42))], 8); d = DR(img)
            d.rectangle([24, 40, 156, H], fill=rgba((90, 98, 112))); d.rectangle([32, 48, 148, H], fill=rgba((112, 120, 136)))
            for y in range(56, H, 26):
                for x in (36, 140):
                    d.ellipse([x, y, x + 4, y + 4], fill=rgba((70, 76, 90)))
            for i in range(-1, 9):
                d.polygon([(32 + i * 16, 100), (40 + i * 16, 100), (32 + i * 16 - 8, 112), (24 + i * 16, 112)], fill=rgba((230, 186, 50)))
            d.rectangle([24, 98, 31, 114], fill=rgba((90, 98, 112))); d.rectangle([149, 98, 156, 114], fill=rgba((90, 98, 112)))
            d.rectangle([157, 98, W, 114], fill=rgba((41, 44, 55))); d.rectangle([0, 98, 23, 114], fill=rgba((41, 44, 55)))
            d.rectangle([54, 134, 126, 176], fill=rgba((24, 24, 32)))
            d.ellipse([78, 140, 102, 164], fill=rgba((250, 240, 180) if int(t * 5) % 2 else (150, 144, 110)))
            d.rectangle([86, 162, 94, 169], fill=rgba((130, 130, 140))); d.line([72, 138, 108, 172], fill=rgba(P['red']), width=4)
            spr = silhouette(doctor(front='down')[0], (18, 16, 26)).resize((108, 198), Image.NEAREST)
            paste(img, spr, 6 + 10 * ease(t / 2), 160)
            once('door', 'creak', t=1.3)
            bl = ease((t - 1.3) / 0.7)
            if bl > 0:
                d.rectangle([148 - 60 * bl, 48, 148, H], fill=rgba((10, 8, 14)))
            caption(layer, "AUCUNE LUMIÈRE !", 0.2, t, y=22, accent=P['red'], glitch=True)
        elif t < 4.9:                                         # infrared wide shot
            once('goggles', 'switch', t=2.0)
            x = lerp(-30, 26, (t - 2.0) / 2.0) if t < 4.0 else 26
            img = self.room(t, x, t < 4.0)
            d = DR(img)
            if t > 3.0:
                k = ease((t - 3.0) / 0.5)
                d.line([150, 132, 150, 132 + 142 * k], fill=rgba((250, 250, 250))); d.line([146, 132, 154, 132], fill=rgba((250, 250, 250)))
                if k >= 1:
                    d.line([146, 274, 154, 274], fill=rgba((250, 250, 250)))
                    img.alpha_composite(text_img("2,5 M", (255, 255, 255), shadow=(20, 10, 20)), (146 - 30, 206))
            img = infrared(img, t); cam = (1 + 0.12 * ease((t - 2.6) / 2.3), 90, 180)
            caption(layer, "CLASSE : EUCLIDE", 3.2, t, y=22, accent=GOLD)
        elif t < 6.5:                                         # low angle: the box above him
            tt = t - 4.9
            once('low', 'reveal', t=4.9)
            img = dither_grad(W, H, [(0, (40, 40, 50)), (1, (90, 90, 100))], 8); d = DR(img)
            for k in range(-6, 7):
                d.line([90 + k * 34, H, 90 + k * 8, 0], fill=rgba((54, 54, 66)))
            s = math.sin(t * 1.3) * 8
            for sx in (-1, 1):
                d.line([90 + sx * 14, 0, 90 + sx * 62 + s, 116], fill=rgba((180, 186, 198)), width=3)
                d.line([90 + sx * 8, 0, 90 + sx * 40 + s, 100], fill=rgba((140, 146, 158)), width=2)
            bx = hanging_box(ease((tt - 0.7) / 0.6) * 0.7)
            if tt > 0.7:
                once('hatch', 'creak', t=5.6)
            paste(img, bx.resize((bx.width * 2 + 32, bx.height * 3), Image.NEAREST), 10 + s, 96)
            img = infrared(img, t); cam = (1 + 0.1 * tt, 90, 200); fxd['tension'] = 0.6
        else:
            tt = t - 6.5
            img = new(W, H, rgba((40, 40, 48)))
            glow(img, 90, 200, 90, (200, 200, 210), 0.12)
            face(img, brow='raise' if tt < 1.4 else 'frown', blink=auto_blink(tt, 2.2, 0.9), mouth='neutral')
            img = infrared(img, t); cam = (1 + 0.25 * ease(tt / 3), 90, 220); fxd['tension'] = 0.35
        return img, cam, layer, fxd


# ============================================================ S6 THE LAMP: he sees the notes
def player(kind, t, q):
    """Ghost musicians (silhouettes): violin, cello, trumpet, drum."""
    b = new(50, 70); d = ImageDraw.Draw(b); c = (26, 8, 18, 255); s = math.sin(q * 1.9 + kind * 2)
    d.ellipse([17, 6, 29, 20], fill=c); d.polygon([(12, 24), (34, 24), (38, 70), (8, 70)], fill=c)
    if kind == 0:
        d.line([28, 22, 44, 17], fill=c, width=4); d.line([30 + s * 7, 6, 42 + s * 7, 28], fill=c, width=1); d.line([32, 28, 40, 20], fill=c, width=3)
    elif kind == 1:
        d.ellipse([26, 34, 44, 64], fill=c); d.line([35, 34, 35, 8], fill=c, width=3); d.line([14 + s * 7, 48, 48 + s * 4, 42], fill=c, width=1)
    elif kind == 2:
        d.line([28, 16, 46, 12 + s * 3], fill=c, width=2); d.polygon([(44, 8 + s * 3), (49, 4 + s * 3), (49, 20 + s * 3), (44, 15 + s * 3)], fill=c); d.line([32, 28, 38, 15], fill=c, width=3)
    else:
        d.ellipse([20, 40, 48, 66], fill=c); d.line([32, 28, 40, 38 + s * 6], fill=c, width=3)
    return b


class E6(E5):
    dur = 8.6

    def __init__(self):
        super().__init__()
        self.big, self.notes = score(168, 260, 5, 6, 0.62, seed=12, s=2)

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.5, 'tension': 0.4}
        if t < 2.0:                                           # click: colours come back, the sheet is out
            on = t > 0.7
            if on:
                once('lamp', 'switch', t=0.7); once('bz', 'buzz', t=0.75); once('bz2', 'buzz', t=1.1)
            img = self.room(t, 26, opened=1.0, mouth='open' if t > 1.2 else 'neutral')
            if on:
                fl = 0.4 if 0.85 < t < 0.95 else 1.0
                d = DR(img); d.rectangle([156, 70, 166, 82], fill=rgba((255, 244, 190)))
                img = light(img, [(158, 78, 200, (0.95 * fl, 0.85 * fl, 0.6 * fl)), (92, 140, 34, (0.5, 0.1, 0.1))], (0.3, 0.3, 0.38))
                glow(img, 161, 76, 22, (255, 236, 170), 0.4 * fl)
                caption(layer, "QUI A ALLUMÉ ?!", 0.9, t, y=22, accent=P['red'], glitch=True)
                cam = (1 + 0.5 * ease((t - 1.1) / 0.9), 92, 140)
            else:
                img = infrared(img, t)
        elif t < 4.2:                                         # POV: the notes peel off the paper
            tt = t - 2.0
            once('peel', 'chime', t=2.0); once('wh', 'whisper', t=2.6)
            img = new(W, H, rgba((40, 26, 34))); paste(img, self.big, 6, 30); d = DR(img)
            for i, (nx, ny, c) in enumerate(self.notes):
                k = ease((tt - 0.3 - (i % 11) * 0.09) / 1.2)
                if k > 0:
                    x0, y0 = 6 + nx, 30 + ny
                    a = math.atan2(y0 - 160, x0 - 90) + k * 1.4; R = math.hypot(x0 - 90, y0 - 160) * (1 + 0.7 * k)
                    d.rectangle([x0 - 4, y0 - 11, x0 + 8, y0 + 2], fill=(222, 200, 156, 130))
                    note(d, 90 + math.cos(a) * R, 160 + math.sin(a) * R, rgba(BLOOD if c == INK_R else (90, 24, 40)), 2 + int(k > 0.6), i)
            img = light(img, [(90, 170, 170, (0.8, 0.6, 0.5))], (0.4, 0.26, 0.3))
            cam = (1 + 0.35 * ease(tt / 2.2), 90, 225); fxd['tension'] = 0.3 + 0.3 * tt / 2.2
        elif t < 5.7:                                         # his face, staves drifting across
            tt = t - 4.2
            img = dither_grad(W, H, [(0, (50, 14, 30)), (1, (120, 34, 44))], 9); d = DR(img)
            ribbon(d, t, 60, 8, 6, rgba((190, 80, 80)), 0.5)
            face(img, brow='raise', blink=False, mouth='neutral' if tt < 0.8 else 'smile', glint=(tt % 0.75) / 0.75)
            d = DR(img); ribbon(d, t, 262, 7, 6, rgba((250, 200, 170)), 2.0, 2.0)
            for i in range(7):
                x = (i * 31 + t * 46) % 210 - 14
                note(d, x, 270 + math.sin(x * 0.03 + t * 2 + 2) * 7 + i % 4 * 4, rgba((255, 226, 190)), 2, i)
            cam = (1 + 0.2 * tt, 92, 215); fxd['tension'] = 0.7
        else:                                                 # the void, the ghost orchestra, a hand that rises by itself
            tt = t - 5.7
            once('orch', 'reveal', t=5.7)
            for k in range(int(tt / 0.45) + 1):
                once(('cac', k), ('clank', 'chime', 'static', 'boing', 'clank')[k % 5], t=5.8 + k * 0.45)
            q = math.floor(t * 6)
            img = dither_grad(W, H, [(0, (24, 8, 22)), (0.6, (120, 24, 40)), (1, (214, 84, 60))], 11); d = DR(img)
            ribbon(d, t, 50, 12, 7, rgba((236, 120, 100)), 0, 1.8); ribbon(d, t, 120, 15, 7, rgba((190, 70, 74)), 1.7, 1.2)
            for i in range(12):
                x = (i * 23 + t * 34) % 200 - 10; up = i % 2
                note(d, x, (52 if up else 122) + math.sin(x * 0.03 + t * (1.8 if up else 1.2) + (0 if up else 1.7)) * (12 if up else 15) + (i * 5) % 26,
                     rgba((255, 224, 170)), 2, i)
            for i, x in enumerate((-8, 26, 104, 138)):
                paste(img, player(i, t, q), x, 172 + (i in (1, 2)) * -8 + (q + i) % 2)
            d.rectangle([0, 240, W, H], fill=rgba((34, 10, 20))); d.line([0, 240, W, 240], fill=rgba((240, 130, 90)))
            a = lerp(95, -72, ease(tt / 1.3)) + (math.sin(q * 1.3) * 26 if tt > 1.3 else 0)
            spr, _ = doctor(front=(a, -12), blink=False, mouth='smile' if tt > 1.0 else 'neutral')
            glow(img, 90, 250, 44, (255, 170, 110), 0.18)
            ground_shadow(img, 90, 284, 24); paste(img, spr, 72, 284 - 64)
            img = shake(img, t, 1)
            cam = (1 + 0.5 * ease(tt / 4), 92, 236); fxd['tension'] = 1.0
            caption(layer, "TERMINE-LA", 6.3, t, y=286, accent=BLOOD, box=(60, 10, 20), glitch=True)
        return img, cam, layer, fxd


# ============================================================ S7 LIGHTS OUT, « IMPOSSIBLE », and a tune that stays
class E7:
    dur = 15.0

    def __init__(self):
        b = new(W, H, rgba((70, 82, 116))); d = ImageDraw.Draw(b)
        d.rectangle([0, 0, W, 26], fill=rgba((44, 52, 80))); d.rectangle([0, 214, W, 252], fill=rgba((56, 64, 94))); d.rectangle([0, 212, W, 214], fill=rgba((40, 46, 72)))
        d.rectangle([0, 252, W, H], fill=rgba((62, 66, 88)))
        for x in range(-60, W + 60, 24):
            d.line([x, H, 90 + (x - 90) * 0.7, 252], fill=rgba((50, 54, 76)))
        d.rectangle([146, 150, 176, 252], fill=rgba((36, 40, 60))); d.rectangle([149, 154, 173, 252], fill=rgba((82, 70, 74)))
        d.rectangle([166, 200, 168, 205], fill=rgba(GOLD))
        d.rectangle([118, 176, 126, 188], fill=rgba((210, 210, 214))); d.rectangle([121, 179, 123, 184], fill=rgba((120, 120, 130)))
        self.hall = outline(b)

    def corridor(self, t, x, walk, turn, bad, dark):
        """Moonlight through a blind draws five lines on the wall: a stave. His hum fills it, his shadow conducts."""
        img = self.hall.copy(); d = DR(img)
        lit = (150, 172, 220)
        d.polygon([(8, 70), (134, 60), (134, 196), (8, 206)], fill=rgba(lit))
        for j in range(5):
            d.line([8, 104 + j * 13, 134, 96 + j * 13], fill=rgba((40, 46, 76)), width=2)
        q = math.floor(t * 5)
        a = lerp(95, -70 + math.sin(q * 1.7) * 36, bad)
        sh = silhouette(doctor(front=(a, -10))[0], (30, 32, 60), 225).resize((72, 132), Image.NEAREST)
        if turn:
            sh = sh.transpose(FLIP)
        paste(img, sh, clamp(x - 34, -20, 100), 120)
        for i in range(7):                                    # the notes appear on the stave one by one
            if bad > 0 and t > self.t_bad + 0.45 * i:
                once(('nt', i), 'boop', t=round(self.t_bad + 0.45 * i, 2))
                nx = 18 + i * 15
                note(d, nx, 104 - nx * 0.06 + ((i * 5) % 9) * 6.5, rgba(BLOOD), 3, i)
        spr, _ = doctor(phase=(x / 26) % 1 if walk else None, prop='bag', blink=auto_blink(t, 2.6), mouth='neutral' if turn else 'smile')
        if turn:
            spr = spr.transpose(FLIP)
        ground_shadow(img, x + 18, 268, 20, light_x=0); paste(img, spr, x, 268 - 64)
        if not turn:
            for i in range(3):                                # he is humming
                nx, ny, al = bell_float(t, i, 3, x + 36, 214, rise=40, sway=6, speed=0.6)
                note(d, nx, ny, (240, 236, 220, al), 1, i)
        img = light(img, [(70, 130, 120, (0.6, 0.66, 0.85))], (0.5, 0.5, 0.62))
        if dark:
            img = light(img, [(70, 140, 70, (0.35, 0.05, 0.08))], (0.10, 0.09, 0.16))
        snow_layers(img, t * 0.3, 71, (0, 60, W, 250), 0.35)
        return img

    def frame(self, t):
        layer = new(W, H); cam = None; fxd = {'vignette': 0.5, 'tension': 0.2}
        cut = max(11.4, self.dur - 4.2)
        SOUND["music"][-1] = (6, round(cut, 2), "cut")        # the cut follows the real length of the voice
        self.t_bad = cut - 3.2
        if t >= cut:
            once('cut', 'key', t=cut)
            typewriter(layer, "À SUIVRE...", cut + 0.4, t, y=140)
            if t > cut + 2.1:
                for i, s in enumerate(("SCP-012 : ITIFAMCO", "SCP WIKI - CC BY-SA 3.0")):
                    c = text_img(s, (150, 144, 160)); paste(layer, c, (W - c.width) // 2, 286 + 12 * i)
            return new(W, H, rgba((10, 8, 14))), None, layer, fxd
        if t < 0.9:
            once('off', 'slam', t=0.0); once('br', 'breath', t=0.2)
            img = new(W, H, rgba((8, 6, 12)))
        elif t < 3.0:                                         # infrared again: he comes back to his senses
            tt = t - 0.9
            once('gog', 'switch', t=0.9)
            img = new(W, H, rgba((36, 36, 44))); glow(img, 90, 190, 90, (190, 190, 200), 0.12)
            face(img, dy=int(abs(math.sin(tt * 4)) * 2), brow='raise', mouth='open', blink=0.25 < tt < 0.4 or 0.6 < tt < 0.75 or 1.5 < tt < 1.62)
            img = infrared(img, t); cam = (1.15 - 0.1 * ease(tt / 2), 90, 215)
            caption(layer, "SAUVÉ DE JUSTESSE", 1.2, t, y=22)
            fxd['tension'] = 0.4 * (1 - tt / 2.1)
        elif t < 6.9:                                         # the interviews: the same word on every screen
            tt = t - 3.0
            once('crt', 'crt', t=3.0)
            img = new(W, H, rgba((14, 16, 26))); d = DR(img)
            head, _ = person((0, 0, 0), back=False); head = silhouette(head.crop((4, 3, 34, 40)), (150, 200, 220)).resize((60, 74), Image.NEAREST)
            for i in range(6):
                x, y = 6 + i % 2 * 87, 44 + i // 3 * 0 + (i // 2) * 80
                on = tt > i * 0.38
                d.rectangle([x, y, x + 80, y + 74], fill=rgba((46, 50, 64))); d.rectangle([x + 3, y + 3, x + 77, y + 71], fill=rgba((18, 44, 60) if on else (10, 12, 18)))
                if on:
                    once(('tv', i), 'static', t=round(3.0 + i * 0.38, 2))
                    paste(img, head.crop((0, 0, 60, 50)), x + 10 + int(math.sin(t * 2 + i) * 1.5), y + 20)
                    if tt > i * 0.38 + 0.4:
                        d.rectangle([x + 4, y + 55, x + 76, y + 69], fill=rgba((60, 10, 20)))
                        img.alpha_composite(text_img("IMPOSSIBLE", (255, 214, 200)), (x + 10, y + 56))
                    crt(img, (x + 3, y + 3, x + 77, y + 71), t, i)
            img = magnetic(img, t)
            cam = (1 + 0.12 * ease(tt / 3.9), 90, 160); fxd['tension'] = 0.45
            caption(layer, "IMPOSSIBLE À TERMINER", 5.4, t, y=22, accent=BLOOD, glitch=True)
        else:                                                 # the corridor, humming... which tune?
            tt = t - 6.9; tb = self.t_bad
            if t < tb:
                x = lerp(-30, 62, clamp(tt / max(0.8, tb - 0.3 - 6.9))); walk = t < tb - 0.3
                img = self.corridor(t, x, walk, False, 0, False)
                caption(layer, "QUEL AIR FREDONNE-T-IL ?", 7.3, t, y=22, accent=GOLD)
            else:
                once('bad', 'whisper', t=round(tb, 2))
                turn = t > tb + 1.6; dark = t > cut - 0.55
                if turn:
                    once('rev', 'reveal', t=round(tb + 1.6, 2))
                if dark:
                    once('dk', 'switch', t=round(cut - 0.55, 2))
                img = self.corridor(t, 62, False, turn, ease((t - tb) / 0.6), dark)
                cam = (1 + 0.2 * ease((t - tb) / 2.6), 80, 170); fxd['tension'] = 0.75 if turn else 0.35
        return img, cam, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("black", 0.8), ("wipe", 0.5), ("cross", 0.6), ("black", 0.6), ("cross", 0.4), ("flash", 0.3)]

SOUND = {
    "surface": ["stone", "stone", "tile", "wood", "tile", "tile", "tile"],
    "ambience": ["rain", "muffled", "hum", "hum", "hum", "wind", "hum"],
    "music": [(0, 2.4, "curious"), (1, 5.6, "silence"), (2, 0.2, "curious"), (2, 3.9, "silence"), (3, 0.2, "dark"),
              (3, 5.0, "silence"), (4, 0.2, "dark"), (5, 0.6, "silence"), (5, 2.0, "box"), (5, 5.7, "dark"),
              (6, 0.0, "silence"), (6, 3.0, "dark"), (6, 6.9, "box"), (6, 11.4, "cut")],
    "root": -1,
}

META = {
    "title": "Dr Pixel - Épisode 25 : La partition inachevée (SCP-012)",
    "file": "DrPixel-EP025-SCP-012.mp4",
    "voice": "Charon",
    "tiktok_title": "La partition que personne ne doit finir (SCP-012)",
    "caption": ("Une partition inachevée, une encre qui n'en est pas une, et une envie irrésistible d'écrire la suite 🎼🩸 "
                "Tu oserais la regarder ? "
                "#scp #scpfoundation #scp012 #pixelart #animation "
                "· SCP-012 par ITIFAMCO, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Cette partition n'est pas terminée. Et tous ceux qui la regardent sont prêts à tout pour la finir. Ce soir, le docteur Pixel rencontre SCP-012.",
     "say": "Cette partition n'est pas terminée. Et tous ceux qui la regardent sont prêts à tout pour la finir. Ce soir, le docteur Pixel rencontre S.C.P. zéro un deux."},
    {"text": "Elle dormait en Italie, dans un tombeau éventré par une tempête. Une musique écrite à la main, intitulée Sur le mont Golgotha."},
    {"text": "Au labo, on croyait son encre rouge faite de baies. Mauvaise réponse. C'est du sang humain, et il vient de plusieurs personnes."},
    {"text": "Dans la première équipe, deux agents ont perdu la raison. Ils n'avaient plus qu'une idée en tête, écrire la suite."},
    {"text": "Depuis, elle est enfermée dans une boîte en fer, suspendue au plafond, dans le noir. Seul l'infrarouge est autorisé."},
    {"text": "Mais ce soir, quelqu'un allume la lumière. Le docteur voit les notes. Il entend déjà la suite. Et sa main se lève toute seule."},
    {"text": "Coupez tout ! Ceux qui ont écrit quelques mesures ont tous dit la même chose. Ce morceau est impossible à terminer. Si un air inconnu te trotte dans la tête, ne cherche jamais la fin. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
