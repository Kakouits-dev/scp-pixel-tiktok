"""Dr Pixel - Épisode 20 : « L'ourson du Site 24 » (SCP-1048, Builder Bear). FORMAT v3 « horreur rétro ».
MODÈLE DE RÉFÉRENCE du format v3 (voir GUIDE_DRPIXEL.md) : caméra HD, calque de textes, effets,
transitions, bruitages déclenchés par les scènes, musique et ambiances décrites dans SOUND.
SCP-1048 by trennerdios, SCP Wiki, CC BY-SA 3.0."""
import math
from PIL import Image, ImageDraw
from lib import *
from chars import portrait, limb
import fx
from fx import (doctor, caption, typewriter, ev, once, auto_blink, ground_shadow, heart, bell_float, snow_layers,
                smoke, crop2, shake, crt, magnetic)

FORMAT = "v3"

FUR = (176, 116, 66)
FUR_D = (128, 80, 44)
FUR_L = (232, 196, 150)
RUST = (120, 70, 46)
RUST_D = (70, 46, 36)
EYE_RED = (255, 50, 40)
SNOW = (236, 242, 255)


# ============================================================ characters
def bear_base(t=0.0, pose='stand', blink=False, phase=None, look=0, paper=False):
    """SCP-1048: a small teddy bear (33 cm). 22x26 canvas, feet bottom at y=25."""
    img = new(22, 27)
    d = ImageDraw.Draw(img)
    cx = 11
    bob = 0
    lf = rf = 0
    if phase is not None:
        s = math.sin(phase * 2 * math.pi)
        lf, rf = (-1 if s > 0 else 0), (-1 if s <= 0 else 0)
        bob = -1 if abs(s) > 0.7 else 0
    # legs
    d.ellipse([cx - 6, 19 + lf, cx - 1, 25 + lf], fill=rgba(FUR))
    d.ellipse([cx + 1, 19 + rf, cx + 6, 25 + rf], fill=rgba(FUR))
    d.rectangle([cx - 5, 23 + lf, cx - 2, 24 + lf], fill=rgba(FUR_L))
    d.rectangle([cx + 2, 23 + rf, cx + 5, 24 + rf], fill=rgba(FUR_L))
    # arms (angles: 90 = down)
    if pose == 'hug':
        la, ra = 170, 10
    elif pose == 'dance':
        k = math.sin(t * 9)
        la, ra = (-140, -60) if k > 0 else (160, 20)
    elif pose == 'wave':
        la, ra = 115, -70 + math.sin(t * 10) * 25
    elif pose == 'hold':
        la, ra = 40, 140
    elif pose == 'up':
        la, ra = -130, -50
    else:
        la, ra = 115, 65
    for (sx, a) in ((cx - 5, la), (cx + 5, ra)):
        ex = sx + math.cos(math.radians(a)) * 5
        ey = 14 + bob + math.sin(math.radians(a)) * 5
        d.line([sx, 14 + bob, ex, ey], fill=rgba(FUR), width=3)
        d.ellipse([ex - 1.5, ey - 1.5, ex + 1.5, ey + 1.5], fill=rgba(FUR))
    # body + belly + stitched seam
    d.ellipse([cx - 6, 11 + bob, cx + 6, 23 + bob], fill=rgba(FUR))
    d.ellipse([cx - 3, 14 + bob, cx + 3, 21 + bob], fill=rgba(FUR_L))
    # head
    d.ellipse([cx - 7, 0 + bob, cx - 3, 4 + bob], fill=rgba(FUR))
    d.ellipse([cx + 3, 0 + bob, cx + 7, 4 + bob], fill=rgba(FUR))
    d.point([(cx - 5, 2 + bob), (cx + 5, 2 + bob)], fill=rgba(FUR_D))
    d.ellipse([cx - 6, 1 + bob, cx + 6, 12 + bob], fill=rgba(FUR))
    d.ellipse([cx - 3 + look, 6 + bob, cx + 3 + look, 11 + bob], fill=rgba(FUR_L))
    d.rectangle([cx - 1 + look, 7 + bob, cx + look, 8 + bob], fill=rgba(OUT[:3]))
    d.point([(cx - 1 + look, 10 + bob), (cx + look, 10 + bob)], fill=rgba(FUR_D))
    for ex in (cx - 3 + look, cx + 2 + look):
        if blink:
            d.line([ex, 5 + bob, ex + 1, 5 + bob], fill=rgba(OUT[:3]))
        else:
            d.rectangle([ex, 4 + bob, ex + 1, 5 + bob], fill=rgba(OUT[:3]))
            d.point((ex, 4 + bob), fill=rgba((255, 255, 255)))
    out = outline(img, rgba((70, 40, 24)))
    if paper:
        dd = ImageDraw.Draw(out)
        dd.rectangle([cx - 5, 12 + bob, cx + 5, 20 + bob], fill=rgba((252, 250, 240)), outline=rgba(OUT[:3]))
        dd.line([cx - 3, 18 + bob, cx - 1, 14 + bob, cx + 1, 18 + bob], fill=rgba((70, 110, 220)))
        dd.point([(cx + 3, 14 + bob), (cx + 2, 15 + bob), (cx + 4, 15 + bob)], fill=rgba((240, 80, 110)))
    return out


def silhouette(spr, col=(16, 12, 20), alpha=255):
    a = np.array(spr)
    m = a[:, :, 3] > 0
    o = np.zeros_like(a)
    o[m] = (col[0], col[1], col[2], alpha)
    return Image.fromarray(o)


def drawing(scale=1):
    """Child-like crayon drawing: the doctor, a little bear and a heart."""
    img = new(30, 24)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 29, 23], fill=rgba((252, 250, 240)))
    d.rectangle([0, 0, 29, 23], outline=rgba((200, 196, 180)))
    d.ellipse([4, 2, 10, 8], outline=rgba((70, 110, 220)))           # doctor head
    d.line([7, 8, 7, 16], fill=rgba((70, 110, 220)))
    d.line([3, 11, 11, 11], fill=rgba((70, 110, 220)))
    d.line([7, 16, 4, 21], fill=rgba((70, 110, 220)))
    d.line([7, 16, 10, 21], fill=rgba((70, 110, 220)))
    d.line([6, 12, 8, 12], fill=rgba((226, 58, 70)))                 # red cross
    d.line([7, 11, 7, 13], fill=rgba((226, 58, 70)))
    d.ellipse([18, 12, 24, 18], outline=rgba((176, 116, 66)))        # bear
    d.point([(18, 12), (24, 12)], fill=rgba((176, 116, 66)))
    d.ellipse([18, 17, 25, 22], outline=rgba((176, 116, 66)))
    c = (240, 80, 110)                                               # heart
    d.point([(15, 3), (17, 3), (14, 4), (15, 4), (16, 4), (17, 4), (18, 4), (15, 5), (16, 5), (17, 5), (16, 6)],
            fill=rgba(c))
    d.line([20, 3, 26, 3], fill=rgba((255, 200, 40)))                # sun
    d.ellipse([22, 1, 25, 5], fill=rgba((255, 200, 40)))
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    return img


def no_bear_sign():
    img = new(22, 22)
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, 21, 21], fill=rgba((250, 250, 250)))
    d.ellipse([5, 7, 16, 17], fill=rgba(FUR))
    d.ellipse([4, 4, 8, 8], fill=rgba(FUR))
    d.ellipse([13, 4, 17, 8], fill=rgba(FUR))
    d.point([(8, 11), (13, 11)], fill=rgba(OUT[:3]))
    d.ellipse([0, 0, 21, 21], outline=rgba(P['red']), width=3)
    d.line([4, 4, 17, 17], fill=rgba(P['red']), width=3)
    return outline(img)



HEART = (255, 110, 140)


def bear(t=0.0, pose='stand', blink=None, phase=None, look=0, paper=False, tilt=None):
    """SCP-1048 with micro-expressions: automatic blink and a 1 px head tilt."""
    if blink is None:
        blink = auto_blink(t, 2.7, 0.9)
    if tilt is None:
        tilt = int(round(math.sin(t * 1.7) * 0.9))
    spr = bear_base(t, pose, blink, phase, look, paper)
    if tilt == 0:
        return spr
    a = np.array(spr)
    a[:11] = np.roll(a[:11], tilt, axis=1)
    return Image.fromarray(a)


def wall_drawings(img, x, y):
    """Children's crayon drawings pinned on a wall; the last one is scribbled over in red crayon."""
    for i, (dx, dy) in enumerate(((0, 0), (26, 4), (10, 26))):
        dr = drawing()
        if i == 2:
            d = ImageDraw.Draw(dr)
            for k in range(6):
                d.line([3 + k * 4, 3, 1 + k * 4, 20], fill=rgba((190, 40, 50)))
            d.line([2, 12, 27, 10], fill=rgba((190, 40, 50)))
        paste(img, dr, x + dx, y + dy)
        ImageDraw.Draw(img).point((x + dx + 14, y + dy + 1), fill=rgba((200, 60, 60)))


def scrap_bear(look=0):
    """A copy made of rusty scrap, 5x the bear's size, backlit (warm rim light)."""
    a = np.array(bear_base(0, 'stand', blink=False, look=look))
    m = a[:, :, 3] > 0
    r = rng(1048)
    out = np.zeros_like(a)
    for yy, xx in zip(*np.nonzero(m)):
        c = [(52, 30, 24), (70, 40, 28), (40, 26, 22), (96, 52, 32)][r.randrange(4)]
        out[yy, xx] = (*c, 255)
    img = Image.fromarray(out)
    d = ImageDraw.Draw(img)
    for (x0, y0, x1, y1) in ((4, 13, 1, 10), (17, 15, 21, 12), (8, 20, 6, 24), (14, 1, 15, -1)):
        d.line([x0, y0, x1, y1], fill=rgba((110, 110, 116)))
    img = img.resize((img.width * 5, img.height * 5), Image.NEAREST)
    return outline(img, rgba((255, 170, 90)))


# ============================================================ S1 SITE-24 IN THE SNOW (wide shot, cut-in on the sign, door)
class E1:
    dur = 6.4

    def __init__(self):
        r = rng(2401)
        sky = dither_grad(W, H, [(0, (12, 16, 40)), (0.45, (34, 44, 86)), (0.75, (70, 84, 130)), (1, (110, 120, 160))], 12)
        d = DR(sky)
        # moon
        d.ellipse([132, 30, 152, 50], fill=rgba((240, 240, 220)))
        d.ellipse([138, 34, 156, 52], fill=rgba((30, 40, 80)))
        # snowy hills
        pts = [(0, 200)] + [(x, 170 + int(14 * math.sin(x * 0.04)) + r.randint(-3, 3)) for x in range(0, W + 10, 10)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((150, 164, 200)))
        pts = [(0, 215)] + [(x, 196 + int(10 * math.sin(x * 0.06 + 2))) for x in range(0, W + 10, 10)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((178, 190, 222)))
        # snowy fir trees
        for x in range(-4, W, 14):
            if 24 < x < 156:
                continue
            h = 24 + r.randint(0, 12)
            base = 230
            d.polygon([(x, base), (x + 8, base - h), (x + 16, base)], fill=rgba((34, 60, 70)))
            d.polygon([(x + 5, base - h * 0.55), (x + 8, base - h), (x + 11, base - h * 0.55)], fill=rgba(SNOW))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # ground snow
        bd.rectangle([0, 246, W, H], fill=rgba((214, 222, 244)))
        bd.rectangle([0, 246, W, 248], fill=rgba((244, 248, 255)))
        for x in range(0, W, 9):
            bd.point((x + (x * 7) % 5, 256 + (x * 13) % 40), fill=rgba((180, 192, 226)))
        # brick building with a pitched snowy roof
        bd.rectangle([40, 160, 160, 246], fill=rgba((120, 70, 62)))
        for y in range(164, 246, 6):
            off = 0 if (y // 6) % 2 else 5
            for x in range(40 + off, 160, 10):
                bd.line([x, y, x, y + 5], fill=rgba((96, 54, 50)))
            bd.line([40, y, 160, y], fill=rgba((104, 60, 54)))
        bd.polygon([(34, 162), (100, 128), (166, 162)], fill=rgba((70, 60, 70)))
        bd.polygon([(34, 162), (100, 128), (166, 162), (156, 162), (100, 134), (44, 162)], fill=rgba(SNOW))
        bd.polygon([(48, 157), (100, 131), (152, 157)], fill=rgba(SNOW))
        # door
        bd.rectangle([88, 206, 112, 246], fill=rgba((60, 48, 46)))
        bd.rectangle([90, 208, 110, 246], fill=rgba((90, 64, 50)))
        bd.point((107, 228), fill=rgba((240, 200, 80)))
        # sign SITE-24
        bd.rectangle([74, 146, 126, 158], fill=rgba((24, 26, 34)))
        b.alpha_composite(text_img("SITE-24", (240, 240, 245)), (80, 147))
        self.windows = [(50, 176), (130, 176), (50, 212), (130, 212)]
        for (wx, wy) in self.windows:
            bd.rectangle([wx, wy, wx + 18, wy + 14], fill=rgba((40, 36, 50)))
        # chimney
        bd.rectangle([130, 132, 140, 150], fill=rgba((110, 64, 58)))
        bd.rectangle([128, 130, 142, 133], fill=rgba(SNOW))
        # post with prohibition sign
        bd.rectangle([22, 206, 24, 246], fill=rgba((80, 84, 96)))
        b.alpha_composite(no_bear_sign(), (12, 186))
        self.house = outline(b)
        # thicker snow on the roof, window sills and the sign
        lay = new(W, H)
        d = ImageDraw.Draw(lay)
        d.polygon([(32, 162), (100, 126), (168, 162), (100, 129)], fill=rgba(SNOW))
        for (wx, wy) in self.windows:
            d.rectangle([wx - 1, wy + 14, wx + 19, wy + 16], fill=rgba(SNOW))
        d.rectangle([73, 145, 127, 146], fill=rgba(SNOW))
        d.rounded_rectangle([11, 184, 33, 188], radius=2, fill=rgba(SNOW))
        self.house.alpha_composite(outline(lay, rgba((150, 160, 200))))
        self.house.alpha_composite(lay)

    def door(self, img, k):
        d = DR(img)
        x0, x1, y0, y1 = 90, 110, 208, 246
        if k > 0:
            d.rectangle([x0, y0, x1, y1], fill=rgba((255, 226, 160)))
            glow(img, 100, 228, 18 + 14 * k, (255, 220, 150), 0.3)
            d.polygon([(x0, 246), (x1, 246), (x1 + 18 * k, 262), (x0 - 18 * k, 262)], fill=(255, 220, 150, int(110 * k)))
        w = (x1 - x0) * (1 - k)
        if w >= 1:
            d.rectangle([x0, y0, x0 + w, y1], fill=rgba((90, 64, 50)))
            d.line([x0 + w, y0, x0 + w, y1], fill=rgba(OUT[:3]))
            d.point((x0 + w - 3, 228), fill=rgba((240, 200, 80)))

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        r = rng(7)
        for i in range(30):
            x, y = r.randrange(W), r.randrange(0, 110)
            if math.sin(t * 2.3 + i * 1.7) > -0.2:
                d.point((x, y), fill=rgba((220, 224, 255)))
        img.alpha_composite(self.house)
        d = DR(img)
        # warm windows: flicker, glow, light pools on the snow
        for i, (wx, wy) in enumerate(self.windows):
            fl = 0.85 + 0.15 * math.sin(t * 9 + i * 2) * math.sin(t * 3.1 + i)
            d.rectangle([wx + 1, wy + 1, wx + 17, wy + 13], fill=rgba(mix((150, 100, 60), (255, 214, 130), fl)))
            d.line([wx + 9, wy + 1, wx + 9, wy + 13], fill=rgba((90, 60, 50)))
            d.line([wx + 1, wy + 7, wx + 17, wy + 7], fill=rgba((90, 60, 50)))
            glow(img, wx + 9, wy + 7, 16, (255, 200, 120), 0.10 + 0.04 * fl)
            if wy > 200:
                d.polygon([(wx, 247), (wx + 18, 247), (wx + 24, 258), (wx - 6, 258)], fill=(255, 210, 140, int(60 * fl)))
        # a round-eared silhouette peeks through the top-left window
        if 3.0 < t < 4.2:
            pk = math.sin((t - 3.0) / 1.2 * math.pi)
            lay = new(W, H)
            paste(lay, fx.silhouette(bear(t, 'stand', tilt=0), (60, 36, 28)), 48, 191 - 11 * pk)
            img.alpha_composite(lay.crop((51, 177, 68, 190)), (51, 177))
        smoke(img, t, 135, 126)
        k = ease((t - 7.0) / 0.8) * (1 - ease((t - 9.6) / 0.6))
        if t >= 7.0:
            once('door_open', 'creak', t=7.0)
        if t >= 9.6:
            once('door_close', 'thud', t=9.6)
        self.door(img, k)
        # doctor: walk in, stop at the sign, walk to the door, step into the light
        if t < 2.4:
            x = lerp(-34, 30, t / 2.4)
        elif t < 4.6:
            x = 30
        elif t < 6.6:
            x = lerp(30, 82, (t - 4.6) / 2.0)
        else:
            x = 82
        d = DR(img)
        xs, step = -34, 0
        while xs + 6 < x + 10:                       # footprints in the snow
            d.rectangle([xs + 12, 249 + (step % 2) * 2, xs + 14, 249 + (step % 2) * 2], fill=(120, 130, 175, 200))
            xs += 7; step += 1
        if t < 2.4 or 4.6 <= t < 6.6:
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        elif t < 4.6:
            pt = 2.8 < t < 4.2
            spr, _ = doctor(front='point' if pt else 'down', prop=None if pt else 'bag', mouth='open' if pt else 'neutral',
                            blink=auto_blink(t, 2.0), bob=1 if 2.4 < t < 2.55 else 0)
        else:
            spr, _ = doctor(front='down', prop='bag', mouth='smile', blink=auto_blink(t, 2.6), bob=1 if 6.6 < t < 6.75 else 0)
        fade = clamp((t - 8.0) / 0.9)
        if fade > 0:
            a = np.array(spr).astype(np.float32)
            a[:, :, :3] = a[:, :, :3] * (1 - fade) + np.array([255, 230, 170]) * fade
            a[:, :, 3] *= (1 - fade * fade)
            spr = Image.fromarray(a.astype(np.uint8))
        if fade < 1:
            ground_shadow(img, x + 18, 248, 18, strength=int(80 * (1 - fade)))
            paste(img, spr, x, 248 - 64)
        snow_layers(img, t, 11)
        layer = new(W, H)
        cut = 2.8 < t < 4.2
        if cut:                                      # cut-in x3 on the sign and his surprise
            img = crop2(img, 6, 150, 60, 107)
            caption(layer, "OURSONS INTERDITS ?!", 2.9, t, y=286, accent=P['red'])
        else:
            if t < 2.6:
                ti = text_img("DR PIXEL", (244, 242, 236), shadow=(22, 18, 36), scale=3)
                ty = int(lerp(-40, 54, ease_out(t / 0.6)) - ease((t - 2.0) / 0.6) * 130)
                paste(layer, ti, (W - ti.width) // 2, ty)
                if t > 0.6:
                    st = text_img("ÉPISODE 20", FUR_L, shadow=(22, 18, 36))
                    paste(layer, st, (W - st.width) // 2, ty + 44)
            caption(layer, "SITE-24 - OURSONS INTERDITS", 4.3, t, y=22, accent=P['red'], glitch=True)
        img = iris(img, t, 0.6, opening=True)
        z = 1 + 0.18 * ease((t - 6.4) / 3.0) if not cut else 1
        return img, (z, 100, 222), layer, {'vignette': 0.35}


# ============================================================ S2 CORRIDOR: parallax, POV poster, jump cuts, a shadow, a slam
class E2:
    dur = 6.6
    WW = 520

    def __init__(self):
        WW = self.WW
        bg = new(WW, H, rgba((196, 206, 180)))
        d = DR(bg)
        d.rectangle([0, 0, WW, 60], fill=rgba((150, 158, 140)))
        d.rectangle([0, 60, WW, 64], fill=rgba((120, 128, 112)))
        # wall tiles (lower half green)
        d.rectangle([0, 180, WW, 248], fill=rgba((110, 150, 128)))
        for x in range(0, WW, 12):
            d.line([x, 180, x, 248], fill=rgba((96, 134, 114)))
        for y in range(180, 248, 12):
            d.line([0, y, WW, y], fill=rgba((96, 134, 114)))
        d.rectangle([0, 178, WW, 181], fill=rgba((80, 110, 94)))
        # floor checker
        d.rectangle([0, 248, WW, H], fill=rgba((150, 140, 120)))
        for x in range(0, WW, 16):
            for y in range(248, H, 16):
                if ((x // 16) + (y // 16)) % 2:
                    d.rectangle([x, y, x + 15, y + 15], fill=rgba((130, 120, 102)))
        d.line([0, 248, WW, 248], fill=rgba((70, 66, 60)))
        # pipes along the ceiling
        d.rectangle([0, 66, WW, 70], fill=rgba((150, 110, 80)))
        d.rectangle([0, 74, WW, 77], fill=rgba((110, 120, 140)))
        # wanted posters
        r = rng(52)
        for px in (40, 190, 330, 460):
            d.rectangle([px, 104, px + 34, 150], fill=rgba((244, 236, 210)))
            bg.alpha_composite(text_img("AVIS", (160, 30, 40)), (px + 6, 104))
            b = bear(0, 'stand')
            bg.alpha_composite(b, (px + 6, 117))
            d.line([px + 4, 144, px + 30, 144], fill=rgba((120, 110, 90)))
            d.point((px + 17, 105), fill=rgba(P['red']))
        # doors
        for dx in (110, 270, 400):
            d.rectangle([dx, 150, dx + 30, 248], fill=rgba((90, 100, 120)))
            d.rectangle([dx + 3, 154, dx + 27, 248], fill=rgba((120, 130, 152)))
            d.rectangle([dx + 9, 160, dx + 21, 176], fill=rgba((70, 90, 120)))
            d.point((dx + 23, 206), fill=rgba((240, 220, 120)))
        # vents near the floor
        self.vents = [(78, 226), (232, 226), (360, 226), (494, 226)]
        for (vx, vy) in self.vents:
            d.rectangle([vx, vy, vx + 16, vy + 12], fill=rgba((40, 44, 52)))
            for yy in range(vy + 2, vy + 12, 3):
                d.line([vx + 1, yy, vx + 15, yy], fill=rgba((120, 126, 140)))
        # janitor cart
        d.rectangle([300, 226, 326, 244], fill=rgba((230, 190, 40)))
        d.rectangle([302, 214, 304, 226], fill=rgba((120, 90, 60)))
        d.ellipse([300, 242, 306, 248], fill=rgba((40, 40, 40)))
        d.ellipse([320, 242, 326, 248], fill=rgba((40, 40, 40)))
        d.rectangle([306, 220, 324, 226], fill=rgba((70, 120, 200)))
        self.bg = outline(bg)
        self.lamps = [30 + i * 70 for i in range(8)]
        # the posters are drawn live so they can shiver in the draught
        d = ImageDraw.Draw(self.bg)
        self.posters = [40, 190, 330, 460]
        for px in self.posters:
            d.rectangle([px - 1, 103, px + 35, 151], fill=rgba((196, 206, 180)))
        poster = new(36, 48)
        pd = ImageDraw.Draw(poster)
        pd.rectangle([0, 0, 34, 46], fill=rgba((244, 236, 210)))
        poster.alpha_composite(text_img("AVIS", (160, 30, 40)), (6, 0))
        poster.alpha_composite(bear_base(0, 'stand'), (6, 13))
        pd.line([4, 40, 30, 40], fill=rgba((120, 110, 90)))
        pd.point((17, 1), fill=rgba(P['red']))
        self.poster = outline(poster)

    def corridor(self, t, dx, look_back=False, stop=False, door_state=0.0, shadow_x=None, pillars=True):
        world = self.bg.copy()
        d = DR(world)
        for i, px in enumerate(self.posters):
            s = math.sin(t * 2.2 + i * 1.3) * 0.05 + math.sin(t * 7.1 + i) * 0.012
            paste(world, self.poster.transform(self.poster.size, Image.AFFINE, (1, -s, 0, 0, 1, 0), Image.NEAREST), px, 103)
        flick = False
        for i, lx in enumerate(self.lamps):          # sterile neons, failing at random
            on = not ((i * 7 + int(t * 14)) % 23 == 0 or (i == 4 and int(t * 12) % 5 in (0, 2)))
            flick |= (i == 4 and not on)
            d.rectangle([lx, 80, lx + 26, 84], fill=rgba((236, 255, 226) if on else (110, 118, 104)))
            if on:
                d.polygon([(lx, 84), (lx + 26, 84), (lx + 44, 160), (lx - 18, 160)], fill=(220, 255, 220, 24))
                d.rectangle([lx - 2, 256, lx + 28, 258], fill=(236, 255, 236, 40))
        ddx = 270                                    # a door ajar: a blade of warm light
        if door_state < 1:
            gap = 6 * (1 - door_state)
            d.rectangle([ddx + 3, 154, ddx + 3 + gap, 248], fill=rgba((255, 214, 150)))
            d.polygon([(ddx + 3, 248), (ddx + 3 + gap, 248), (ddx + 3 + gap + 30, 290), (ddx - 10, 290)],
                      fill=(255, 214, 150, int(70 * (1 - door_state))))
            if shadow_x is not None:
                d.rectangle([ddx + 3, 230, ddx + 3 + gap, 248], fill=rgba((40, 26, 20)))
                d.polygon([(ddx + 3, 248), (ddx + 3 + gap, 248), (ddx + 10 + shadow_x, 290), (ddx - 4 + shadow_x, 290)],
                          fill=(20, 12, 10, 180))
        if stop:
            spr, _ = doctor(front='down', prop='bag', mouth='open' if look_back else 'neutral', blink=auto_blink(t, 2.4))
        else:
            spr, _ = doctor(phase=(dx / 26.0) % 1, prop='bag')
        if look_back:
            spr = spr.transpose(FLIP)
        DR(world).polygon([(dx + 10, 248), (dx + 26, 248), (dx + 64, 262), (dx + 40, 262)], fill=(20, 30, 24, 120))
        paste(world, spr, dx, 248 - 64)
        ref = spr.transpose(Image.FLIP_TOP_BOTTOM)    # reflection on the tiles
        a = np.array(ref); a[:, :, 3] = (a[:, :, 3] * 0.2).astype(np.uint8)
        lay = new(self.WW, H)
        paste(lay, Image.fromarray(a), dx, 248)
        world.alpha_composite(lay.crop((0, 248, self.WW, H)), (0, 248))
        camx = clamp(dx + 18 - W / 2, 0, self.WW - W)
        img = world.crop((int(camx), 0, int(camx) + W, H))
        dl = DR(img)
        for k in range(4 if pillars else 0):          # foreground pillars: parallax x1.7
            px = (k * 150 - camx * 1.7) % 600 - 60
            dl.rectangle([px, 0, px + 16, H], fill=rgba((34, 40, 38)))
            dl.rectangle([px + 2, 0, px + 4, H], fill=rgba((52, 60, 56)))
        if flick:
            dl.rectangle([0, 0, W, H], fill=(0, 0, 0, 60))
            once(('buzz', int(t * 3)), 'buzz')
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.45, 'tension': 0.0}
        if t < 2.6:
            img = self.corridor(t, lerp(-10, 120, t / 2.6))
        elif t < 4.0:                                 # POV on a wanted poster, handheld
            img = self.corridor(t, 120, pillars=False)
            tt = t - 2.6
            ox, oy = 2 * math.sin(tt * 2.3), 2 * math.sin(tt * 3.1)
            cx = 190 - clamp(120 + 18 - W / 2, 0, self.WW - W)
            img = img.crop((int(cx - 6 + ox), int(98 + oy), int(cx - 6 + ox) + 48, int(98 + oy) + 85)).resize((W, H), Image.NEAREST)
            caption(layer, "AVIS DE RECHERCHE", 2.8, t, y=286, accent=FUR)
        elif t < 5.6:                                 # jump cut further down; a small shadow crosses the light
            sx = None
            if 4.7 < t < 5.0:
                sx = lerp(-20, 40, (t - 4.7) / 0.3)
                once('scurry', 'scurry')
            img = self.corridor(t, lerp(190, 236, (t - 4.0) / 1.6), shadow_x=sx)
            fxd['tension'] = 0.3 if t > 4.7 else 0
        else:                                         # he stops... SLAM
            if t >= 6.3:
                once('slam', 'slam', t=6.3)
            img = self.corridor(t, 236, stop=True, door_state=ease((t - 6.3) / 0.12))
            if 6.3 < t < 6.7:
                img = shake(img, t, 2)
            fxd['tension'] = 0.5 if t < 7.2 else 0.25
        if not (2.6 <= t < 4.0):
            caption(layer, "SCP-1048 EN LIBERTÉ !", 0.5, t, y=22, accent=P['red'], glitch=True)
        return img, None, layer, fxd


# ============================================================ S3 BREAK ROOM: bouncing arrival, silence on the faces, the hug
def break_room():
    bg = new(W, H, rgba((236, 214, 170)))
    d = DR(bg)
    # wallpaper stripes
    for x in range(0, W, 12):
        d.rectangle([x, 0, x + 5, 236], fill=rgba((228, 204, 160)))
    d.rectangle([0, 0, W, 28], fill=rgba((180, 150, 120)))
    d.rectangle([0, 236, W, H], fill=rgba((150, 104, 70)))
    for y in range(240, H, 10):
        d.line([0, y, W, y], fill=rgba((132, 90, 60)))
    d.line([0, 236, W, 236], fill=rgba((100, 66, 44)))
    # window with snow outside
    d.rectangle([20, 60, 80, 120], fill=rgba((110, 80, 56)))
    d.rectangle([24, 64, 76, 116], fill=rgba((40, 56, 100)))
    d.line([50, 64, 50, 116], fill=rgba((110, 80, 56)), width=2)
    d.line([24, 90, 76, 90], fill=rgba((110, 80, 56)), width=2)
    d.rectangle([24, 108, 76, 116], fill=rgba(SNOW))
    # vending machine
    d.rectangle([132, 128, 170, 236], fill=rgba((190, 40, 50)))
    d.rectangle([136, 136, 160, 200], fill=rgba((40, 50, 70)))
    for i, c in enumerate([(255, 200, 40), (80, 200, 120), (90, 160, 240), (240, 120, 160)]):
        for j in range(3):
            d.rectangle([139 + j * 7, 140 + i * 15, 143 + j * 7, 148 + i * 15], fill=rgba(c))
    d.rectangle([162, 150, 167, 170], fill=rgba((60, 60, 70)))
    d.rectangle([138, 214, 160, 224], fill=rgba((30, 30, 36)))
    # sofa
    d.rounded_rectangle([86, 196, 130, 236], radius=4, fill=rgba((70, 110, 150)))
    d.rounded_rectangle([90, 186, 126, 212], radius=4, fill=rgba((90, 134, 176)))
    # crayons and a mug on a low table
    d.rectangle([20, 218, 60, 222], fill=rgba((120, 80, 50)))
    d.rectangle([24, 222, 26, 236], fill=rgba((100, 66, 40)))
    d.rectangle([54, 222, 56, 236], fill=rgba((100, 66, 40)))
    for i, c in enumerate([(240, 80, 80), (80, 140, 240), (255, 200, 40)]):
        d.line([26 + i * 5, 216, 29 + i * 5, 214], fill=rgba(c), width=2)
    d.rectangle([46, 210, 52, 218], fill=rgba((250, 250, 250)))
    # notice board with a crayon drawing pinned
    d.rectangle([90, 52, 124, 82], fill=rgba((180, 130, 80)))
    bg.alpha_composite(drawing(), (92, 55))
    # clock
    d.ellipse([100, 30, 114, 44], fill=rgba((250, 250, 250)))
    return outline(bg)


class E3:
    dur = 6.8

    def __init__(self):
        self.bg = break_room()

    def room(self, t, bear_spr, bx, by, hug=False, wall_shadow=0.0):
        img = self.bg.copy()
        d = DR(img)
        a = t * 2
        d.line([107, 37, 107 + math.cos(a) * 5, 37 + math.sin(a) * 5], fill=rgba(OUT[:3]))
        glow(img, 148, 168, 22 + 2 * math.sin(t * 3), (140, 200, 255), 0.12)
        snow_layers(img, t, 33, area=(24, 64, 76, 108), dens=0.3)
        if wall_shadow > 0:                           # its shadow does NOT match its pose
            sh = fx.silhouette(bear(t, 'up', tilt=0), (60, 40, 30), int(90 * wall_shadow))
            paste(img, sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST), bx - 16, 150)
        spr, _ = doctor(front='thumb' if hug else 'down', prop=None if hug else 'bag',
                        mouth='smile' if hug else 'neutral', blink=auto_blink(t, 2.9, 1.0))
        ground_shadow(img, 48, 236, 18, light_x=148)
        paste(img, spr, 30, 236 - 64)
        ground_shadow(img, bx + 11, 236, 12, light_x=148)
        paste(img, bear_spr, bx, by)
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.3, 'tension': 0.0}
        cam = None
        if t < 2.6:                                   # cute: it bounces in (squash on landing)
            bx = lerp(190, 60, ease_out(t / 2.6))
            hk = (t * 2.6) % 1
            hop = math.sin(hk * math.pi) * 9
            b = bear(t, 'stand', look=-1)
            if hk < 0.12 or hk > 0.92:
                b = b.resize((int(b.width * 1.2), int(b.height * 0.82)), Image.NEAREST)
                if hk < 0.12:
                    once(('boing', int(t * 2.6)), 'boing')
            img = self.room(t, b, bx, 236 - b.height - hop)
            cam = (1 + 0.3 * ease((t - 1.4) / 1.2), 80, 210)
            caption(layer, "SCP-1048 - 33 CM", 1.0, t, y=22, accent=FUR)
        elif t < 3.7:                                 # x6 on its face, looking up. Silence.
            tt = t - 2.6
            b = bear(t, 'stand', look=-1, blink=(0.6 < tt < 0.72), tilt=-1 if tt > 0.4 else 0)
            img = self.room(t, b.transpose(FLIP), 60, 236 - 26).crop((56, 198, 86, 251)).resize((W, H), Image.NEAREST)
        elif t < 4.8:                                 # his face, holding still
            tt = t - 3.7
            img = dither_grad(W, H, [(0, (236, 214, 170)), (1, (200, 170, 130))], 8)
            paste(img, portrait(brow='raise', blink=False, mouth='neutral' if tt < 0.7 else 'smile'), (W - 100) // 2 - 4, H - 142)
            cam = (1 + 0.08 * tt, 90, 220)
        elif t < 8.4:                                 # the hug (x2), a tiny chime... and the wrong shadow
            once('chime', 'chime', t=4.8)
            ws = ease((t - 6.0) / 0.4) * (1 - ease((t - 7.4) / 0.3))
            if ws > 0:
                once('wrong', 'whisper', t=6.0)
            img = self.room(t, bear(t, 'hug', look=-1).transpose(FLIP), 56, 236 - 26, hug=True, wall_shadow=ws)
            d = DR(img)
            for i in range(5):
                x, y, al = bell_float(t - 4.8, i, 5, 64 + i * 4, 206, rise=60, sway=6)
                heart(d, x, y, al)
            img = crop2(img, 10, 140, 90, 160)
            caption(layer, "CÂLIN AU MOLLET !", 5.2, t, y=286, accent=HEART)
            fxd['tension'] = 0.25 * ws
        else:                                         # happy close-up
            tt = t - 8.4
            img = dither_grad(W, H, [(0, (250, 210, 200)), (0.6, (255, 180, 190)), (1, (240, 150, 170))], 10)
            d = DR(img)
            for i in range(10):
                x, y, al = bell_float(tt, i, 10, 14 + (i * 37) % 150, 300, rise=260, sway=8, speed=0.25)
                heart(d, x, y, al)
            paste(img, portrait(brow='raise', blink=auto_blink(tt, 2.2, 1.0), mouth='smile'), (W - 100) // 2 - 4, H - 142)
            b = bear(t, 'hug', look=-1).transpose(FLIP)
            paste(img, b.resize((b.width * 2, b.height * 2), Image.NEAREST), 116, H - 56)
            caption(layer, "IMPOSSIBLE DE RÉSISTER", 8.6, t, y=22, accent=HEART)
        return img, cam, layer, fxd


# ============================================================ S4 CHECK-UP, DANCE, A DRAWING... KETER (x2)
class E4:
    dur = 6.8

    def __init__(self):
        self.bg = break_room()

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        glow(img, 148, 168, 22 + 2 * math.sin(t * 3), (140, 200, 255), 0.12)
        if t < 2.6:
            once('steth', 'boop', t=0.4)
            spr, _ = doctor(front='steth', prop='steth', mouth='neutral' if t < 1.4 else 'smile', blink=auto_blink(t, 2.3))
        elif t < 4.2:
            spr, _ = doctor(front='down', mouth='open' if t < 3.0 else 'smile', blink=auto_blink(t, 2.3))
        else:
            spr, _ = doctor(front='clip', mouth='smile', blink=auto_blink(t, 2.3))
        ground_shadow(img, 62, 236, 18, light_x=148)
        paste(img, spr, 44, 236 - 64)
        if t < 1.4:
            b, hop = bear(t, 'stand', look=-1), 0
        elif t < 4.0:
            hop = abs(math.sin(t * 7)) * 6
            once(('hop', int(t * 7 / math.pi)), 'hop')
            b = bear(t, 'dance', look=-1 + int(t * 3) % 3)
        else:
            hop, b = 0, bear(t, 'hold', look=-1, paper=t < 4.4)
        ground_shadow(img, 97, 236, max(6, 12 - hop), light_x=148)
        paste(img, b.transpose(FLIP), 86, 236 - 26 - hop)
        if 1.4 < t < 4.4:
            for i in range(4):
                nx, ny, al = bell_float(t - 1.4, i, 4, 102 + i * 6, 212, rise=46, sway=6, speed=0.7)
                c = (40, 30, 60, al)
                d.rectangle([nx, ny, nx + 1, ny + 5], fill=c)
                d.rectangle([nx - 2, ny + 4, nx + 1, ny + 6], fill=c)
                d.line([nx + 1, ny, nx + 3, ny + 1], fill=c)
        if t > 4.2:
            once('paper', 'paper', t=4.2)
            k = ease((t - 4.2) / 0.6)
            paste(img, drawing(), lerp(90, 64, k), lerp(214, 190, k) - math.sin(k * math.pi) * 8)
        view = crop2(img, 30, 150, 90, 160)
        layer = new(W, H)
        caption(layer, "IL DANSE ET IL DESSINE", 0.5, t, y=22, accent=FUR)
        if t > 4.6:
            once('keter', 'hit', t=4.6)
            caption(layer, "CLASSE : KETER", 4.6, t, y=286, accent=P['red'], box=(60, 10, 20), glitch=True)
        return view, (1 + 0.12 * ease((t - 4.6) / 0.5), 90, 180), layer, {'vignette': 0.3, 'tension': 0.35 if t > 4.6 else 0}


# ============================================================ S5 SECRET WORKSHOP: muffled, dancing shadows, blackout, low angle
class E5:
    dur = 7.0

    def __init__(self):
        bg = new(W, H, rgba((70, 64, 72)))
        d = DR(bg)
        # concrete wall blocks
        for y in range(30, 236, 18):
            off = 0 if (y // 18) % 2 else 15
            for x in range(-off, W, 30):
                d.rectangle([x + 1, y + 1, x + 29, y + 17], fill=rgba((80, 74, 82)))
        d.rectangle([0, 236, W, H], fill=rgba((52, 46, 50)))
        d.line([0, 236, W, 236], fill=rgba((34, 30, 34)))
        # shelves with boxes and scrap
        for sy in (90, 140):
            d.rectangle([110, sy, 176, sy + 3], fill=rgba((110, 80, 54)))
            for i, bx in enumerate(range(114, 172, 14)):
                hh = 10 + (i * 5) % 9
                d.rectangle([bx, sy - hh, bx + 11, sy], fill=rgba((150, 116, 70) if i % 2 else (124, 100, 80)))
        # workbench
        d.rectangle([80, 206, 176, 212], fill=rgba((120, 86, 56)))
        d.rectangle([84, 212, 88, 236], fill=rgba((90, 64, 44)))
        d.rectangle([168, 212, 172, 236], fill=rgba((90, 64, 44)))
        # scraps on the bench: gears, springs, nails
        for (gx, gy) in ((100, 202), (140, 200), (156, 203)):
            d.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=rgba(RUST))
            d.point((gx, gy), fill=rgba(RUST_D))
        for i in range(5):
            d.line([112 + i * 4, 204, 114 + i * 4, 201], fill=rgba((150, 150, 160)))
        # doorway on the left (light from the corridor)
        d.rectangle([0, 140, 30, 236], fill=rgba((30, 26, 30)))
        self.bg = outline(bg)
        wall_drawings(self.bg, 6, 60)

    def lamp(self, t):
        if 3.4 < t < 4.6:
            return 0.0
        n = 0.85 + 0.15 * math.sin(t * 23) * math.sin(t * 7.3)
        return n * (0.5 if int(t * 13) % 17 == 0 else 1)

    def scene(self, t):
        img = self.bg.copy()
        d = DR(img)
        lit = self.lamp(t)
        sw = math.sin(t * 1.6) * 8                    # one bare swinging bulb
        lx, ly = 110 + sw, 52
        d.line([110, 0, lx, ly], fill=rgba((24, 22, 26)))
        d.polygon([(lx - 6, ly + 6), (lx + 6, ly + 6), (lx + 3, ly), (lx - 3, ly)], fill=rgba((60, 70, 60)))
        if lit > 0:
            d.polygon([(lx - 6, ly + 6), (lx + 6, ly + 6), (lx + 60, 236), (lx - 60, 236)], fill=(255, 230, 160, int(40 * lit)))
            d.rectangle([lx - 2, ly + 6, lx + 2, ly + 8], fill=rgba(mix((120, 110, 80), (255, 240, 180), lit)))
            glow(img, lx, ly + 8, 10, (255, 230, 160), 0.25 * lit)
        work = math.sin(t * 8)                        # its giant shadow at work, dancing with the bulb
        sh = fx.silhouette(bear(t, 'up' if work > 0 else 'stand', look=1, tilt=0), (20, 16, 24), int(200 * max(lit, 0.6)))
        shx = 46 - sw * 1.5
        paste(img, sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST), shx, 126)
        hx, hy = shx + 56, (120 if work > 0 else 150)
        d.line([hx, hy + 14, hx + 4, hy], fill=(20, 16, 24, 200), width=3)
        d.rectangle([hx - 2, hy - 4, hx + 10, hy + 2], fill=(20, 16, 24, 200))
        if work < -0.6 and lit > 0:
            once(('clank', int(t * 8 / (2 * math.pi))), 'clank')
            r = rng(int(t * 20))
            for i in range(7):
                a = r.uniform(-2.6, -0.5); L = r.uniform(2, 9) * ((t * 8) % 1)
                d.point((130 + math.cos(a) * L, 200 + math.sin(a) * L), fill=rgba((255, 220, 120)))
        dxp = lerp(-36, 2, ease((t - 0.6) / 0.8))
        spr, _ = doctor(front='down', mouth='open' if 1.6 < t < 3.0 else 'neutral', blink=auto_blink(t, 2.5))
        if lit > 0:
            ground_shadow(img, dxp + 18, 236, 18, light_x=lx, strength=int(100 * lit))
        paste(img, spr, dxp, 236 - 64)
        if lit < 1:
            img.alpha_composite(new(W, H, (6, 4, 10, int(238 * (1 - lit)) if lit > 0 else 240)))
        return img

    def lowangle(self, t):
        tt = t - 4.6
        img = dither_grad(W, H, [(0, (20, 14, 18)), (0.5, (44, 30, 30)), (1, (70, 46, 36))], 10)
        d = DR(img)
        for k in range(-5, 6):                        # beams converging upward: we look UP at it
            d.line([90 + k * 40, H, 90 + k * 9, -60], fill=rgba((34, 24, 26)), width=2)
        lx, ly = 90 + math.sin(t * 2.2) * 14, 70
        d.line([90, 0, lx, ly], fill=rgba((16, 12, 14)))
        d.ellipse([lx - 4, ly, lx + 4, ly + 9], fill=rgba((255, 236, 170)))
        glow(img, lx, ly + 4, 60, (255, 200, 120), 0.22)
        d.rectangle([0, 300, W, H], fill=rgba((40, 30, 28)))
        q = math.floor(tt * 5) / 5                    # jerky: the copy only updates 5 times per second
        r = rng(int(q * 10))
        jx = r.choice([-2, 0, 0, 2]); look = r.choice([-1, 0, 1])
        sb = scrap_bear(look=look)
        bx, by = (W - sb.width) // 2 + jx, 300 - sb.height + 6
        paste(img, sb, bx, by)
        if not (0.9 < tt < 1.0):
            for ex in (11 - 3 + look, 11 + 2 + look):
                x0, y0 = bx + 1 + ex * 5, by + 1 + 4 * 5
                glow(img, x0 + 4, y0 + 3, 12, EYE_RED, 0.35)
                d.rectangle([x0, y0, x0 + 8, y0 + 6], fill=rgba(EYE_RED))
                d.rectangle([x0 + 2, y0 + 1, x0 + 4, y0 + 2], fill=rgba((255, 170, 150)))
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.6, 'tension': 0.15}
        cam = None
        for k in range(int(max(0, t - 0.3) / 1.3) + 1):
            if t >= 0.3 + k * 1.3:
                once(('drip', k), 'drip', t=0.3 + k * 1.3)
        if t < 3.4:                                   # wide, then a slow push toward the shadows
            img = self.scene(t)
            cam = (1 + 0.3 * ease((t - 0.8) / 2.6), 70, 160)
            caption(layer, "ATELIER SECRET", 0.5, t, y=22, accent=RUST)
        elif t < 4.6:                                 # blackout: breathing, the drip
            img = new(W, H, rgba((8, 6, 12)))
            once('breath', 'breath', t=3.5)
            fxd['tension'] = 0.4
        elif t < 6.4:                                 # LOW ANGLE: the scrap copy
            once('reveal', 'reveal', t=4.6)
            img = self.lowangle(t)
            if t < 4.9:
                img = shake(img, t, 2)
            fxd['tension'] = 1.0
            cam = (1 + 0.06 * (t - 4.6), 90, 200)
        elif t < 7.4:                                 # his face
            img = new(W, H, rgba((14, 10, 18)))
            glow(img, 150, 120, 60, EYE_RED, 0.18)
            paste(img, portrait(brow='raise', blink=False, mouth='open', bubble='!'), (W - 100) // 2 - 4, H - 142)
            img = shake(img, t, 2 if t < 6.8 else 1)
            fxd['tension'] = 0.8
        else:                                         # the spot is empty; he backs away
            tt = t - 7.4
            img = self.bg.copy()
            d = DR(img)
            lx, ly = 110 + math.sin(t * 4.0) * 16, 52
            d.line([110, 0, lx, ly], fill=rgba((24, 22, 26)))
            d.polygon([(lx - 6, ly + 6), (lx + 6, ly + 6), (lx + 60, 236), (lx - 60, 236)], fill=(255, 230, 160, 34))
            d.rectangle([lx - 2, ly + 6, lx + 2, ly + 8], fill=rgba((255, 240, 180)))
            x = lerp(2, -40, ease(tt / 2.4))
            spr, _ = doctor(phase=(-x / 26.0) % 1 if tt < 2.4 else None, front='down', mouth='open')
            ground_shadow(img, x + 18, 236, 18, light_x=lx)
            paste(img, spr, x, 236 - 64)
            for i in range(3):
                d.rectangle([140 + i * 6, 203 + math.sin(t * 9 + i) * 0.8, 142 + i * 6, 205], fill=rgba(RUST))
            img.alpha_composite(new(W, H, (6, 4, 10, 120)))
            fxd['tension'] = 0.5
        return img, cam, layer, fxd


# ============================================================ S6 SECURITY: POV on 9 screens, then a slow push-in on his face
class E6:
    dur = 6.4

    def screens(self, t, bear_at):
        img = new(W, H, rgba((14, 18, 22)))
        d = DR(img)
        r = rng(int(t * 12))
        for i in range(3):
            for j in range(3):
                mx, my, mw, mh = 6 + i * 57, 40 + j * 82, 54, 76
                d.rectangle([mx, my, mx + mw, my + mh], fill=rgba((44, 48, 58)))
                d.rectangle([mx + 3, my + 3, mx + mw - 3, my + mh - 3], fill=rgba((18, 36, 30)))
                d.line([mx + 10, my + mh - 3, mx + 22, my + 12], fill=rgba((40, 70, 56)))
                d.line([mx + mw - 10, my + mh - 3, mx + mw - 22, my + 12], fill=rgba((40, 70, 56)))
                for k in range(40):
                    d.point((mx + 3 + r.randrange(mw - 6), my + 3 + r.randrange(mh - 6)), fill=rgba((80, 140, 110)))
                cam_id = i + 3 * j + 1
                if bear_at == cam_id:
                    paste(img, fx.silhouette(bear(t, 'stand', tilt=0), (170, 240, 190)), mx + 16 + (t * 7) % 12, my + 40)
                img.alpha_composite(text_img(f"{int(t + 7) // 60 + 41:02d}:{int(t + 7) % 60:02d}", (150, 220, 180)), (mx + 20, my + 4))
                img.alpha_composite(text_img(f"C{cam_id}", (150, 220, 180)), (mx + 4, my + mh - 13))
                if int(t * 2 + cam_id) % 2:
                    d.rectangle([mx + 5, my + 6, mx + 7, my + 8], fill=rgba((255, 70, 70)))
                crt(img, (mx + 3, my + 3, mx + mw - 3, my + mh - 3), t, cam_id)
        return magnetic(img, t)

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.55, 'tension': 0.3}
        cam = None
        if t < 4.0:                                   # it jumps from screen to screen, then is gone
            once('crt', 'crt', t=0.0)
            bear_at = 5 if t < 1.6 else (6 if t < 2.4 else (9 if 2.9 < t < 3.1 else None))
            if t >= 1.6:
                once('jump', 'static', t=1.6)
            if t >= 2.4:
                once('gone', 'static', t=2.4)
            img = self.screens(t, bear_at)
        else:                                         # slow, almost invisible push-in on his face
            tt = t - 4.0
            img = new(W, H, rgba((14, 22, 20)))
            glow(img, 90, 120, 120, (90, 200, 150), 0.10 + 0.02 * math.sin(t * 17))
            for k in range(0, H, 3):
                DR(img).line([0, k, W, k], fill=(0, 0, 0, 30))
            paste(img, portrait(brow='raise' if tt < 1.4 else 'frown', blink=auto_blink(tt, 2.6, 0.8),
                                mouth='open' if 1.4 < tt < 2.0 else 'neutral',
                                glint=((tt - 2.6) / 0.6) if 2.6 < tt < 3.2 else -1.0), (W - 100) // 2 - 4, H - 142)
            cam = (1 + 0.3 * ease(tt / 5.9), 88, 220)
            caption(layer, "STATUT : INTROUVABLE", 4.6, t, y=22, accent=P['red'], glitch=True)
            fxd['tension'] = 0.45
        return img, cam, layer, fxd


# ============================================================ S7 CLIFFHANGER: he leaves, glances back, the window goes dark
class E7:
    dur = 7.8

    def __init__(self):
        sky = dither_grad(W, H, [(0, (60, 70, 120)), (0.45, (190, 140, 160)), (0.7, (250, 190, 150)), (1, (250, 220, 190))], 12)
        d = DR(sky)
        d.ellipse([20, 170, 60, 210], fill=rgba((255, 230, 170)))
        pts = [(0, 210)] + [(x, 196 + int(8 * math.sin(x * 0.05))) for x in range(0, W + 10, 10)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((200, 196, 220)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        bd.rectangle([0, 250, W, H], fill=rgba((226, 226, 244)))
        bd.rectangle([0, 250, W, 252], fill=rgba((250, 250, 255)))
        # side wall of Site 24 on the right with a small window
        bd.rectangle([104, 120, W, 250], fill=rgba((130, 76, 66)))
        for y in range(124, 250, 6):
            bd.line([104, y, W, y], fill=rgba((110, 62, 56)))
            off = 0 if (y // 6) % 2 else 5
            for x in range(104 + off, W, 10):
                bd.line([x, y, x, y + 5], fill=rgba((104, 58, 52)))
        bd.rectangle([100, 116, W, 122], fill=rgba(SNOW))
        bd.rectangle([126, 160, 160, 192], fill=rgba((90, 64, 50)))
        bd.rectangle([129, 163, 157, 189], fill=rgba((255, 214, 130)))
        bd.line([143, 163, 143, 189], fill=rgba((90, 64, 50)))
        bd.rectangle([126, 192, 160, 196], fill=rgba(SNOW))
        # fence posts on the left
        for x in range(0, 100, 14):
            bd.rectangle([x, 226, x + 2, 250], fill=rgba((110, 90, 80)))
            bd.rectangle([x - 1, 224, x + 3, 226], fill=rgba(SNOW))
        bd.line([0, 236, 100, 236], fill=rgba((110, 90, 80)))
        self.fg = outline(b)

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.45, 'tension': 0.0}
        if t >= 7.4:                                  # cut to black, typed « À SUIVRE... »
            typewriter(layer, "À SUIVRE...", 7.9, t, y=140)
            if t > 9.6:
                for i, s in enumerate(("SCP-1048 : TRENNERDIOS", "SCP WIKI - CC BY-SA 3.0")):
                    c = text_img(s, (150, 144, 160))
                    paste(layer, c, (W - c.width) // 2, 286 + 12 * i)
            return new(W, H, rgba((10, 8, 14))), None, layer, fxd
        img = self.sky.copy()
        img.alpha_composite(self.fg)
        d = DR(img)
        if t < 6.6:
            glow(img, 143, 176, 22, (255, 210, 140), 0.14)
            k = ease((t - 1.0) / 0.6)
            b = bear(t, 'wave' if t > 1.6 else 'stand', look=-2)
            paste(img, b.crop((0, 0, 22, 18)), 132, lerp(190, 171, k))
            d.rectangle([129, 189, 157, 189], fill=rgba((90, 64, 50)))
        else:                                         # the window light dies at once
            once('off', 'switch', t=6.6)
            d.rectangle([129, 163, 157, 189], fill=rgba((34, 30, 44)))
            d.line([143, 163, 143, 189], fill=rgba((90, 64, 50)))
            fxd['tension'] = 0.5
        d.rectangle([126, 190, 160, 196], fill=rgba(SNOW))
        if t < 3.4:                                   # walk away / stop, glance back / walk on
            x = lerp(76, 20, t / 3.4)
            spr = doctor(phase=(-x / 26.0) % 1, prop='bag')[0].transpose(FLIP)
        elif t < 5.2:
            x = 20
            spr, _ = doctor(front='down', prop='bag', blink=False, bob=1 if (3.4 < t < 3.55 or 5.05 < t < 5.2) else 0)
            if not 3.7 < t < 4.9:
                spr = spr.transpose(FLIP)
        else:
            x = lerp(20, -44, (t - 5.2) / 1.8)
            spr = doctor(phase=(-x / 26.0) % 1, prop='bag')[0].transpose(FLIP)
        xs, step = 76, 0
        while xs > x + 4:
            d.rectangle([xs + 14, 253 + (step % 2) * 2, xs + 16, 253 + (step % 2) * 2], fill=(150, 150, 190, 180))
            xs -= 7; step += 1
        ground_shadow(img, x + 18, 252, 18, light_x=40)
        paste(img, spr, x, 252 - 64)
        smoke(img, t, 170, 112, 10)
        snow_layers(img, t, 77, dens=0.6)
        caption(layer, "PATIENT : INTROUVABLE", 0.4, t, y=22, accent=FUR)
        return img, None, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

# transition at the end of each scene (len(SCENES) - 1): cross, wipe, door, black, flash
TRANSITIONS = [("door", 0.8), ("wipe", 0.5), ("cross", 0.6), ("flash", 0.3), ("black", 0.8), ("cross", 0.7)]

SOUND = {
    "surface": ["snow", "tile", "wood", "wood", "stone", "wood", "snow"],
    "ambience": ["wind", "hum", "hum", "hum", "muffled", "hum", "wind"],
    "music": [(0, 0.4, "curious"), (2, 2.6, "silence"), (2, 5.6, "box"), (3, 4.55, "silence"),
              (3, 5.2, "dark"), (6, 7.4, "cut")],
    "root": 0,
}

META = {
    "title": "Dr Pixel - Épisode 20 : L'ourson du Site 24 (SCP-1048)",
    "file": "DrPixel-EP020-SCP-1048.mp4",
    "voice": "Charon",
    "rev": 1,
    "tiktok_title": "Dr Pixel et l'ourson SCP-1048",
    "caption": ("Un petit ourson qui fait des câlins et des dessins... mais classé Keter 🧸 "
                "Tu lui ferais confiance, toi ? "
                "#scp #scpfoundation #scp1048 #pixelart #animation "
                "· SCP-1048 par trennerdios, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Cette nuit, le docteur Pixel arrive au Site 24, le seul endroit de la Fondation où les ours en peluche sont strictement interdits.",
     "say": "Cette nuit, le docteur Pixel arrive au site vingt-quatre, le seul endroit de la Fondation où les ours en peluche sont strictement interdits."},
    {"text": "Car quelque part dans ces couloirs se promène SCP-1048, un patient en liberté que personne n'arrive à rattraper.",
     "say": "Car quelque part dans ces couloirs se promène S.C.P. un zéro quatre huit, un patient en liberté que personne n'arrive à rattraper."},
    {"text": "Le voilà. Un ourson de trente-trois centimètres, qui marche tout seul et qui fait des câlins aux mollets. Impossible de résister."},
    {"text": "Il danse, il saute, et il offre même des dessins au personnel d'entretien. Adorable, non ? Pourtant, il est classé Keter."},
    {"text": "Parce que cet ourson fabrique en secret des copies de lui-même, avec des matériaux inquiétants, comme de la ferraille rouillée. Et ses copies, elles, sont violentes."},
    {"text": "D'où viennent ses matériaux ? Mystère. Et depuis, SCP-1048 reste introuvable, quelque part dans le site.",
     "say": "D'où viennent ses matériaux ? Mystère. Et depuis, S.C.P. un zéro quatre huit reste introuvable, quelque part dans le site."},
    {"text": "Alors si un ourson te serre la jambe, souris poliment, et recule tout doucement. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
