"""Dr Pixel - Épisode 24 : « Bigfoot n'est pas une blague » (SCP-1000). FORMAT v3 « horreur rétro ».
Construit sur le modèle ep020.py. SCP-1000 by thedeadlymoose, SCP Wiki, CC BY-SA 3.0."""
import math
from PIL import Image, ImageDraw
from lib import *
from chars import portrait
import fx
from fx import (doctor, caption, typewriter, ev, once, auto_blink, ground_shadow, snow_layers, smoke, crop2,
                shake, crt, magnetic)

FORMAT = "v3"

FUR = (92, 66, 52)
FUR_D = (62, 44, 36)
FUR_L = (130, 98, 76)
SKIN = (70, 52, 48)
EYE = (255, 214, 120)
PINE = (16, 34, 30)
PINE_L = (30, 56, 46)
GOLD = (255, 210, 120)
BIO = (120, 255, 200)
FLOWER = [(255, 120, 160), (255, 220, 90), (190, 130, 255), (255, 255, 240)]


# ============================================================ SCP-1000
def ape(t=0.0, pose='stand', blink=False, look=1, suit=False, head_off=0.0):
    """SCP-1000: tall hominid, crest on the skull, large eyes. 34x60 canvas, feet at y=58. Faces right (look=1)."""
    flip, look = look < 0, 1
    img = new(34, 60)
    d = ImageDraw.Draw(img)
    cx = 17
    sway = math.sin(t * 1.4) * 0.8
    furc, fd = (FUR, FUR_D) if not suit else ((70, 70, 74), (46, 46, 50))
    # legs
    if pose == 'walk':
        s = math.sin(t * 5)
        la, lb = s * 4, -s * 4
    else:
        la = lb = 0
    d.polygon([(cx - 6, 36), (cx - 1, 36), (cx - 2 + la, 56), (cx - 7 + la, 56)], fill=rgba(fd))
    d.polygon([(cx + 1, 36), (cx + 6, 36), (cx + 6 + lb, 56), (cx + 1 + lb, 56)], fill=rgba(furc))
    d.rectangle([cx - 8 + la, 55, cx - 1 + la, 58], fill=rgba(SKIN))
    d.rectangle([cx + 1 + lb, 55, cx + 8 + lb, 58], fill=rgba(SKIN))
    # body (hunched)
    d.ellipse([cx - 9, 14, cx + 9, 40], fill=rgba(furc))
    d.ellipse([cx - 4, 20, cx + 6, 36], fill=rgba(fd))
    # long arms
    if pose == 'reach':
        d.line([cx + 6, 20, cx + 16, 18], fill=rgba(furc), width=4)
        d.line([cx + 16, 18, cx + 22, 14], fill=rgba(furc), width=3)
    else:
        a = math.sin(t * 5) * 3 if pose == 'walk' else sway
        d.line([cx + 6, 20, cx + 9 + a, 44], fill=rgba(furc), width=4)
    d.line([cx - 6, 20, cx - 8 - sway, 44], fill=rgba(fd), width=4)
    # head with sagittal crest
    hy = 2 - head_off * 30
    d.polygon([(cx - 2, hy), (cx + 3, hy - 3), (cx + 5, hy + 1)], fill=rgba(furc))
    d.ellipse([cx - 7, hy, cx + 7, hy + 16], fill=rgba(furc))
    d.rectangle([cx - 1 + 2 * look, hy + 7, cx + 6, hy + 13], fill=rgba(SKIN))
    d.line([cx - 5, hy + 6, cx + 6, hy + 6], fill=rgba(fd))                # brow ridge
    for ex in (cx - 1 + 2 * look, cx + 3 + 2 * look):
        if blink:
            d.line([ex, hy + 8, ex + 1, hy + 8], fill=rgba(OUT[:3]))
        else:
            d.rectangle([ex, hy + 7, ex + 1, hy + 8], fill=rgba(EYE))
    out = outline(img, rgba((24, 16, 14)))
    if suit:                                                                   # a zipper on the costume
        dd = ImageDraw.Draw(out)
        dd.line([cx + 1, 16, cx + 1, 38], fill=rgba((200, 200, 210)))
        if head_off > 0:
            dd.ellipse([cx - 4, 4, cx + 4, 14], fill=rgba(P['skin']))
            dd.rectangle([cx - 4, 3, cx + 4, 6], fill=rgba((60, 40, 30)))
            dd.point([(cx + 1, 9), (cx + 3, 9)], fill=rgba(OUT[:3]))
    return out.transpose(FLIP) if flip else out


def big(spr, k):
    return spr.resize((spr.width * k, spr.height * k), Image.NEAREST)


def pines(d, y_base, seed, col, n=14, hmin=60, hmax=120, x0=-10, x1=W + 10):
    r = rng(seed)
    for i in range(n):
        x = r.uniform(x0, x1)
        h = r.uniform(hmin, hmax)
        w = h * 0.32
        d.polygon([(x, y_base - h), (x - w, y_base), (x + w, y_base)], fill=rgba(col))
        d.rectangle([x - 1, y_base - 4, x + 1, y_base + 2], fill=rgba((30, 22, 18)))


def human_tiny(d, x, y, col=(236, 184, 140)):
    d.rectangle([x, y, x + 1, y + 1], fill=rgba(col))
    d.line([x, y + 2, x, y + 5], fill=rgba((120, 90, 60)))
    d.line([x + 1, y + 2, x + 1, y + 5], fill=rgba((120, 90, 60)))


# ============================================================ S1 THE OUTPOST: rain, a comedy show on TV, the file
class E1:
    dur = 10.0

    def __init__(self):
        bg = new(W, H, rgba((64, 46, 40)))
        d = DR(bg)
        for y in range(30, 236, 9):                                           # log walls
            d.rectangle([0, y, W, y + 7], fill=rgba((96, 66, 48)))
            d.line([0, y + 7, W, y + 7], fill=rgba((60, 40, 30)))
        d.rectangle([0, 236, W, H], fill=rgba((70, 50, 38)))
        for x in range(0, W, 18):
            d.line([x, 236, x, H], fill=rgba((58, 40, 30)))
        d.line([0, 236, W, 236], fill=rgba((40, 28, 22)))
        d.rectangle([110, 70, 170, 136], fill=rgba((54, 36, 28)))            # window frame
        d.rectangle([114, 74, 166, 132], fill=rgba((14, 22, 30)))
        self.win = (114, 74, 166, 132)
        # map with pins on the wall
        d.rectangle([14, 64, 70, 104], fill=rgba((214, 200, 160)))
        d.line([18, 90, 40, 70, 66, 96], fill=rgba((90, 130, 90)), width=2)
        for (px, py) in ((30, 80), (44, 74), (52, 88), (60, 92)):
            d.point((px, py), fill=rgba(P['red']))
        bg.alpha_composite(text_img("OBSERVATIONS", (90, 60, 40)), (14, 52))
        # table with the TV and the file
        d.rectangle([60, 196, 168, 202], fill=rgba((120, 84, 56)))
        d.rectangle([64, 202, 68, 236], fill=rgba((90, 62, 42)))
        d.rectangle([160, 202, 164, 236], fill=rgba((90, 62, 42)))
        d.rectangle([116, 150, 164, 196], fill=rgba((60, 58, 62)))           # CRT
        d.rectangle([120, 154, 156, 186], fill=rgba((20, 24, 22)))
        d.rectangle([158, 160, 162, 164], fill=rgba((200, 60, 60)))
        d.line([130, 150, 124, 138], fill=rgba((80, 80, 90)))
        d.line([146, 150, 152, 138], fill=rgba((80, 80, 90)))
        self.tv = (120, 154, 156, 186)
        d.rectangle([76, 190, 104, 196], fill=rgba((214, 180, 90)))           # the file
        bg.alpha_composite(text_img("1000", (140, 30, 40)), (80, 188))
        self.bg = outline(bg)

    def tv_show(self, img, t):
        x0, y0, x1, y1 = self.tv
        d = DR(img)
        d.rectangle([x0, y0, x1, y1], fill=rgba((150, 170, 120)))             # bright "comedy" forest
        d.rectangle([x0, y0 + 20, x1, y1], fill=rgba((90, 120, 70)))
        for k in range(4):
            px = x0 + 4 + k * 9
            d.polygon([(px, y0 + 4), (px - 4, y0 + 20), (px + 4, y0 + 20)], fill=rgba((40, 90, 50)))
        a = ape(t, 'walk', look=1)
        a = a.resize((12, 21), Image.NEAREST)
        paste(img, a, x0 + ((t * 9) % 40) - 6, y0 + 9)
        if int(t * 2) % 2 == 0:
            img.alpha_composite(text_img("HA HA", (255, 240, 120)), (x0 + 6, y1 - 11))
        crt(img, (x0, y0, x1, y1), t, 2)
        glow(img, (x0 + x1) / 2, (y0 + y1) / 2, 30, (200, 230, 180), 0.12)

    def scene(self, t, x, walk, pose='down', mouth='neutral'):
        img = self.bg.copy()
        d = DR(img)
        x0, y0, x1, y1 = self.win
        flash = (int(t * 10) % 47 == 0) or (2.0 < t < 2.08)
        d.rectangle([x0, y0, x1, y1], fill=rgba((150, 160, 200) if flash else (14, 22, 30)))
        pines(d, y1, 3, (30, 40, 50) if flash else (8, 14, 18), n=6, hmin=30, hmax=50, x0=x0, x1=x1)
        r = rng(int(t * 24))
        for i in range(14):                                                   # rain on the glass
            rx, ry = r.uniform(x0, x1), r.uniform(y0, y1 - 6)
            d.line([rx, ry, rx - 1, ry + 5], fill=rgba((120, 140, 180), 160))
        d.line([140, y0, 140, y1], fill=rgba((54, 36, 28)), width=2)
        if flash:
            once(('thunder', int(t)), 'hit')
        self.tv_show(img, t)
        # hanging bulb
        sw = math.sin(t * 1.5) * 5
        d.line([90, 0, 90 + sw, 40], fill=rgba((20, 16, 14)))
        d.ellipse([86 + sw, 40, 94 + sw, 48], fill=rgba((255, 230, 170)))
        glow(img, 90 + sw, 44, 50, (255, 210, 150), 0.14)
        if walk:
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        else:
            spr, _ = doctor(front=pose, prop='clip' if pose == 'clip' else 'bag', mouth=mouth, blink=auto_blink(t, 2.5))
        ground_shadow(img, x + 18, 237, 18, light_x=90 + sw)
        paste(img, spr, x, 237 - 64)
        return img

    def frame(self, t):
        layer = new(W, H)
        cam = None
        fxd = {'vignette': 0.45}
        if t < 3.0:                                   # wide: he comes in from the storm
            x = lerp(-34, 30, ease_out(t / 2.4))
            img = self.scene(t, x, t < 2.4)
            ti = text_img("DR PIXEL", (244, 242, 236), shadow=(22, 18, 36), scale=3)
            ty = int(lerp(-40, 60, ease_out(t / 0.6)) - ease((t - 2.4) / 0.6) * 150)
            paste(layer, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 24", GOLD, shadow=(22, 18, 36))
                paste(layer, st, (W - st.width) // 2, ty + 44)
            if t < 0.3:
                once('door', 'slam', t=0.1)
        elif t < 5.6:                                 # x3 on the TV: Bigfoot, the joke
            img = crop2(self.scene(t, 30, False), 106, 120, 60, 107)
            caption(layer, "BIGFOOT ? UNE BLAGUE ?", 3.1, t, y=286, accent=GOLD)
            once('tv', 'crt', t=3.0)
        else:                                         # he opens the file, slow push-in
            img = self.scene(t, 30, False, 'clip', 'open' if 6.4 < t < 7.2 else 'neutral')
            if t >= 5.8:
                once('paper', 'paper', t=5.8)
            caption(layer, "DOSSIER SCP-1000", 5.8, t, y=22, accent=P['red'], glitch=True)
            cam = (1 + 0.3 * ease((t - 5.6) / 4.0), 70, 200)
        img = iris(img, t, 0.6, opening=True)
        return img, cam, layer, fxd


# ============================================================ S2 THE OFFICIAL FILE: projector slide, KETER, the deadly gaze
class E2:
    dur = 7.6

    def slide(self, t, red=0.0):
        img = new(W, H, rgba((14, 12, 18)))
        d = DR(img)
        # projector beam from the back + a screen
        d.rectangle([12, 40, 168, 220], fill=rgba(mix((210, 214, 200), (200, 60, 60), red)))
        d.rectangle([12, 40, 168, 44], fill=rgba((60, 60, 66)))
        fl = 0.9 + 0.1 * math.sin(t * 31)
        glow(img, 90, 130, 90, (255, 250, 230), 0.06 * fl)
        a = big(fx.silhouette(ape(t, 'stand', look=1), (40, 30, 30)), 2)
        paste(img, a, 22, 216 - a.height)
        # size ruler
        for k in range(7):
            yy = 216 - k * 20
            d.line([96, yy, 102, yy], fill=rgba((60, 60, 66)))
        d.line([99, 96, 99, 216], fill=rgba((60, 60, 66)))
        img.alpha_composite(text_img("3 M", (60, 60, 66)), (104, 94))
        img.alpha_composite(text_img("1,5 M", (60, 60, 66)), (104, 154))
        img.alpha_composite(text_img("NOCTURNE", (60, 60, 66)), (104, 60))
        for i in range(30):                                   # dust in the beam
            u = (t * 0.1 + i / 30) % 1
            d.point((20 + (i * 53) % 150, 230 + (1 - u) * 80), fill=rgba((240, 230, 200), 120))
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.5, 'tension': 0.0}
        cam = None
        if t < 2.4:
            once('proj', 'switch', t=0.1)
            img = self.slide(t)
            caption(layer, "RAPPORT OFFICIEL", 0.3, t, y=22, accent=GOLD)
            cam = (1 + 0.1 * t, 90, 140)
        elif t < 4.4:                                 # KETER
            once('keter', 'hit', t=2.4)
            img = self.slide(t)
            if t < 2.7:
                img = shake(img, t, 2)
            caption(layer, "CLASSE : KETER", 2.4, t, y=22, accent=P['red'], box=(60, 10, 20), glitch=True)
            cam = (1.4, 40, 120)
            fxd['tension'] = 0.4
        elif t < 6.0:                                 # the eyes open on the slide; red
            red = ease((t - 4.4) / 0.6)
            img = self.slide(t, red * 0.6)
            d = DR(img)
            glow(img, 60, 100, 30, EYE, 0.4 * red)
            d.rectangle([56, 98, 59, 100], fill=rgba(EYE))
            d.rectangle([64, 98, 67, 100], fill=rgba(EYE))
            once('gaze', 'reveal', t=4.4)
            caption(layer, "LE REGARDER PEUT TUER", 4.6, t, y=286, accent=P['red'], glitch=True)
            cam = (1 + 0.5 * ease((t - 4.4) / 1.6), 62, 110)
            fxd['tension'] = 0.8
        else:                                         # his face
            tt = t - 6.0
            img = dither_grad(W, H, [(0, (40, 10, 16)), (1, (20, 8, 14))], 8)
            paste(img, portrait(brow='raise', blink=False, mouth='open', bubble='!'), (W - 100) // 2 - 4, H - 142)
            img = shake(img, t, 1) if tt < 0.4 else img
            cam = (1 + 0.15 * ease(tt / 2.0), 88, 220)
            fxd['tension'] = 0.5
        return img, cam, layer, fxd


# ============================================================ S3 JONES CONFESSES: the letter, the gorilla suit, fake prints
class E3:
    dur = 10.0

    def letter(self, t):
        img = dither_grad(W, H, [(0, (50, 36, 30)), (1, (30, 22, 20))], 8)
        d = DR(img)
        d.rectangle([20, 30, 160, 300], fill=rgba((236, 228, 206)))
        d.rectangle([20, 30, 160, 44], fill=rgba((200, 190, 170)))
        img.alpha_composite(text_img("DIRECTEUR JONES", (90, 60, 50)), (40, 33))
        img.alpha_composite(text_img("NIVEAU 3", (180, 30, 40)), (108, 280))
        for k in range(14):
            d.line([30, 140 + k * 9, 30 + (110 if k % 4 else 70), 140 + k * 9], fill=rgba((170, 160, 150)))
        glow(img, 90, 120, 90, (255, 230, 180), 0.08)
        return img

    def film_set(self, t, head_off):
        img = dither_grad(W, H, [(0, (120, 150, 110)), (1, (70, 100, 60))], 8)
        d = DR(img)
        pines(d, 236, 31, (40, 80, 50), n=9, hmin=70, hmax=130)
        d.rectangle([0, 236, W, H], fill=rgba((90, 74, 50)))
        # a film camera on a tripod (left) and a spotlight
        d.line([20, 300, 30, 250, 40, 300], fill=rgba((40, 40, 44)), width=2)
        d.rectangle([18, 236, 44, 252], fill=rgba((40, 40, 44)))
        d.ellipse([20, 224, 32, 236], fill=rgba((40, 40, 44)))
        d.ellipse([32, 224, 44, 236], fill=rgba((40, 40, 44)))
        d.rectangle([44, 240, 50, 248], fill=rgba((80, 80, 90)))
        if int(t * 4) % 2:
            d.point((24, 240), fill=rgba(P['red']))
        a = big(ape(t, 'walk' if head_off == 0 else 'stand', look=1, suit=True, head_off=head_off), 2)
        x = 70 + (min(t, 7.0) - 4.4) * 10 if head_off == 0 else 82
        paste(img, a, x, 300 - a.height)
        if head_off > 0:                                   # the costume head falls on the ground
            hh = ape(0, look=1, suit=True).crop((8, 0, 26, 18))
            paste(img, big(hh, 2), x + 46, lerp(250, 270, ease(head_off)))
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.4, 'tension': 0.0}
        cam = None
        if t < 2.8:                                   # the letter, typed
            img = self.letter(t)
            typewriter(layer, "OUI.", 0.3, t, y=70, cps=6)
            if t > 1.0:
                s2 = "SCP-1000 EST BIGFOOT."
                n = min(len(s2), int((t - 1.0) * 10) + 1)
                once(('k2', n), 'key')
                paste(img, text_img(s2[:n], (60, 40, 34)), 28, 104)
            cam = (1 + 0.15 * ease(t / 2.8), 90, 100)
        elif t < 4.4:                                 # "the deadly gaze is a lie"
            img = self.letter(t)
            d = DR(img)
            d.rectangle([30, 120, 150, 160], fill=rgba((236, 228, 206)))
            st = text_img("MENSONGE", (190, 30, 40), scale=2)
            k = ease_out((t - 2.8) / 0.25)
            paste(img, st.rotate(8, expand=True), 34, int(lerp(90, 118, k)))
            if t >= 2.8:
                once('stamp', 'thud', t=2.8)
            img = shake(img, t, 2) if 2.8 < t < 3.0 else img
            caption(layer, "LE REGARD MORTEL ? FAUX.", 3.0, t, y=286, accent=P['red'])
        elif t < 7.0:                                 # the film set: an agent in a gorilla suit
            head = ease((t - 5.8) / 0.5)
            if t >= 4.4:
                once('clap', 'clank', t=4.4)
            if t >= 5.8:
                once('pop', 'boing', t=5.8)
            img = self.film_set(t, head)
            caption(layer, "COSTUMES DE GORILLE", 4.6, t, y=22, accent=GOLD)
        else:                                         # fake prints stamped in the mud, x2
            tt = t - 7.0
            img = dither_grad(W, H, [(0, (90, 74, 50)), (1, (70, 56, 40))], 6)
            d = DR(img)
            n = min(5, int(tt / 0.5) + 1)
            for k in range(n):
                fx_, fy = 40 + (k % 2) * 60, 280 - k * 50
                d.ellipse([fx_, fy - 30, fx_ + 30, fy], fill=rgba((52, 40, 28)))
                for j in range(5):
                    d.ellipse([fx_ + 2 + j * 6, fy - 40, fx_ + 7 + j * 6, fy - 33], fill=rgba((52, 40, 28)))
                once(('stp', k), 'thud', t=7.0 + k * 0.5)
            ph = (tt % 0.5) / 0.5                          # the wooden stamp coming down
            k = min(n, 5) - 1
            sx, sy = 40 + (k % 2) * 60, 280 - k * 50
            d.rectangle([sx, sy - 44 - 40 * (1 - ph) ** 2, sx + 30, sy - 30 - 40 * (1 - ph) ** 2], fill=rgba((150, 110, 70)))
            d.rectangle([sx + 12, 0, sx + 18, max(1, sy - 44 - 40 * (1 - ph) ** 2)], fill=rgba((120, 86, 56)))
            caption(layer, "FAUSSES EMPREINTES", 7.1, t, y=22, accent=GOLD)
            caption(layer, "SIGNÉ : LA FONDATION", 8.2, t, y=286, accent=P['red'])
        return img, cam, layer, fxd


# ============================================================ S4 THE FORGOTTEN CIVILISATION: living cities, and us in a pen
class E4:
    dur = 12.0
    WW = 420

    def __init__(self):
        WW = self.WW
        self.sky = dither_grad(WW, H, [(0, (6, 8, 30)), (0.5, (20, 26, 70)), (1, (60, 70, 120))], 12)
        city = new(WW, H)
        d = ImageDraw.Draw(city)
        d.rectangle([0, 250, WW, H], fill=rgba((190, 210, 236)))             # glacier
        d.polygon([(0, 250), (80, 236), (180, 246), (300, 232), (WW, 248), (WW, 252), (0, 252)], fill=rgba((214, 228, 248)))
        r = rng(1000)
        self.lights = []
        for i in range(16):                                                  # organic tree-towers
            x = 10 + i * 26 + r.randint(-6, 6)
            h = r.randint(90, 190)
            w = r.randint(8, 14)
            d.polygon([(x, 250), (x + w, 250), (x + w * 0.7, 250 - h), (x + w * 0.3, 250 - h)], fill=rgba((40, 50, 60)))
            d.ellipse([x - 8, 250 - h - 16, x + w + 8, 250 - h + 8], fill=rgba((34, 70, 64)))
            for k in range(6):
                self.lights.append((x + r.uniform(1, w - 1), 250 - r.uniform(10, h)))
        self.city = outline(city, rgba((10, 12, 26)))

    def ship(self, img, x, y, t, k=1):
        """A living skyship: an enormous bird with an ivory hull."""
        d = DR(img)
        f = math.sin(t * 4) * 6 * k
        d.polygon([(x, y), (x - 18 * k, y - 4 * k - f), (x - 6 * k, y + 2 * k)], fill=rgba((230, 220, 200)))
        d.polygon([(x, y), (x + 18 * k, y - 4 * k - f), (x + 6 * k, y + 2 * k)], fill=rgba((230, 220, 200)))
        d.ellipse([x - 8 * k, y - 2 * k, x + 8 * k, y + 4 * k], fill=rgba((250, 244, 230)))
        for j in range(3):
            d.point((x - 4 * k + j * 4 * k, y + 1 * k), fill=rgba(BIO))
        glow(img, x, y + k, 6 * k, BIO, 0.2)

    def panorama(self, t, camx):
        img = self.sky.crop((int(camx * 0.3), 0, int(camx * 0.3) + W, H))
        d = DR(img)
        r = rng(9)
        for i in range(40):
            if math.sin(t * 2 + i) > -0.3:
                d.point((r.randrange(W), r.randrange(0, 150)), fill=rgba((200, 210, 255)))
        lay = self.city.copy()
        dl = DR(lay)
        for i, (lx, ly) in enumerate(self.lights):
            on = math.sin(t * 1.7 + i * 0.9) > -0.5
            if on:
                dl.rectangle([lx, ly, lx + 1, ly + 1], fill=rgba(BIO if i % 3 else GOLD))
        img.alpha_composite(lay.crop((int(camx), 0, int(camx) + W, H)))
        for i in range(4):
            sx = (i * 90 + t * 18 - camx * 0.6) % (W + 80) - 40
            self.ship(img, sx, 70 + i * 22 + math.sin(t + i) * 3, t + i, 1)
        glow(img, W / 2, 230, 90, BIO, 0.07)
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.4, 'tension': 0.0}
        cam = None
        if t < 3.6:                                   # travelling over the shining city
            img = self.panorama(t, lerp(0, self.WW - W, t / 3.6))
            caption(layer, "IL Y A 15 000 ANS", 0.3, t, y=22, accent=BIO)
            if t > 0.4:
                once('wonder', 'chime', t=0.4)
        elif t < 5.4:                                 # cut-in x2 on a living skyship
            img = self.panorama(t, 120)
            self.ship(img, 90, 120 + math.sin(t * 2) * 3, t, 3)
            img = crop2(img, 45, 40, 90, 160)
            caption(layer, "DES VAISSEAUX VIVANTS", 3.7, t, y=286, accent=BIO)
        elif t < 8.0:                                 # LOW ANGLE: one of them, as smart as us
            img = dither_grad(W, H, [(0, (6, 8, 30)), (1, (40, 50, 90))], 10)
            d = DR(img)
            for k in range(-4, 5):
                d.line([90 + k * 40, H, 90 + k * 12, 0], fill=rgba((20, 26, 50)), width=3)
            a = big(ape(t, 'stand', look=-1, blink=auto_blink(t, 3.0, 0.4)), 4)
            paste(img, a, (W - a.width) // 2 + 10, H - a.height + 4)
            glow(img, 90, 60, 60, BIO, 0.15)
            once('rev', 'reveal', t=5.4)
            caption(layer, "AUSSI INTELLIGENTS QUE NOUS", 5.6, t, y=22, accent=GOLD)
            cam = (1 + 0.1 * (t - 5.4), 90, 150)
            fxd['tension'] = 0.3
        else:                                         # the pen: tiny humans behind a fence. We were the animals.
            tt = t - 8.0
            img = self.panorama(t, 300)
            d = DR(img)
            d.rectangle([20, 262, 160, 300], fill=rgba((120, 150, 90)))
            for x in range(20, 162, 6):
                d.line([x, 254, x, 300], fill=rgba((90, 66, 44)))
            d.line([20, 258, 160, 258], fill=rgba((90, 66, 44)))
            d.line([20, 276, 160, 276], fill=rgba((90, 66, 44)))
            for i in range(9):
                hx = 30 + (i * 37 + int(math.sin(t * 2 + i) * 3)) % 120
                human_tiny(d, hx, 284 + (i % 3) * 4)
            a = big(ape(t, 'stand', look=-1, blink=auto_blink(t, 2.6)), 2)
            paste(img, a, 92, 300 - a.height)
            img = crop2(img, 60, 160, 90, 160)
            caption(layer, "ET NOUS ? LES BÊTES.", 8.4, t, y=286, accent=P['red'], glitch=True)
            fxd['tension'] = 0.4
        return img, cam, layer, fxd


# ============================================================ S5 THE DAY OF FLOWERS: they die asleep, the cities turn to dust
class E5:
    dur = 10.0

    def __init__(self):
        self.flowers = []
        r = rng(55)
        for i in range(120):
            self.flowers.append((r.uniform(0, W), r.uniform(236, H), r.uniform(0, 3.0), r.choice(FLOWER)))

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.35, 'tension': 0.0}
        cam = None
        if t < 2.6:                                   # humans with the stolen device: a glowing seed
            img = dither_grad(W, H, [(0, (40, 30, 60)), (1, (120, 70, 90))], 10)
            d = DR(img)
            pines(d, 260, 7, (30, 24, 40), n=10)
            d.rectangle([0, 258, W, H], fill=rgba((40, 34, 40)))
            for i in range(5):
                human_tiny(d, 60 + i * 12, 250)
            k = 0.6 + 0.4 * math.sin(t * 6)
            d.ellipse([84, 228, 96, 240], fill=rgba(BIO))
            glow(img, 90, 234, 20 + 10 * k, BIO, 0.35)
            img = crop2(img, 45, 160, 90, 160)
            caption(layer, "LA TECHNOLOGIE VOLÉE", 0.3, t, y=22, accent=BIO)
            once('hum', 'crt', t=0.2)
        elif t < 6.2:                                 # dawn: every flower blooms over the sleeping giants
            tt = t - 2.6
            img = dither_grad(W, H, [(0, (250, 190, 160)), (0.6, (250, 220, 190)), (1, (200, 210, 170))], 12)
            d = DR(img)
            d.ellipse([110, 160, 150, 200], fill=rgba((255, 240, 200)))
            pines(d, 236, 12, (90, 110, 90), n=8)
            d.rectangle([0, 236, W, H], fill=rgba((120, 150, 90)))
            for (sx, sy) in ((20, 262), (100, 282)):     # sleeping silhouettes, curled
                d.ellipse([sx, sy - 14, sx + 46, sy + 6], fill=rgba((70, 56, 48)))
                d.ellipse([sx + 34, sy - 22, sx + 54, sy - 4], fill=rgba((70, 56, 48)))
            for i, (fx_, fy, delay, c) in enumerate(self.flowers):
                k = clamp((tt - delay * 0.8) / 0.4)
                if k > 0:
                    rr = 1 + 1.5 * k
                    d.line([fx_, fy, fx_, fy - 3 * k], fill=rgba((60, 120, 60)))
                    d.ellipse([fx_ - rr, fy - 3 * k - rr, fx_ + rr, fy - 3 * k + rr], fill=rgba(c))
                    if k < 1 and i % 9 == 0:
                        once(('bloom', i), 'chime' if i % 27 == 0 else 'hop')
            for i in range(14):
                x, y, al = fx.bell_float(tt, i, 14, 10 + (i * 41) % 160, 300, rise=200, sway=8, speed=0.2)
                d.point((x, y), fill=rgba((255, 230, 240), al))
            caption(layer, "LE JOUR DES FLEURS", 2.8, t, y=22, accent=FLOWER[0])
            caption(layer, "70 POUR CENT EN UN JOUR", 4.2, t, y=286, accent=P['red'])
            once('silence', 'whisper', t=2.6)
            cam = (1 + 0.2 * ease(tt / 3.6), 70, 260)
        elif t < 8.0:                                 # the shining city crumbles into dust
            tt = t - 6.2
            img = dither_grad(W, H, [(0, (120, 100, 110)), (1, (170, 150, 140))], 10)
            d = DR(img)
            r = rng(77)
            for i in range(9):
                x = 8 + i * 20
                h = r.randint(90, 180) * (1 - ease(tt / 1.6 - i * 0.05))
                if h > 2:
                    d.polygon([(x, 250), (x + 10, 250), (x + 7, 250 - h), (x + 3, 250 - h)], fill=rgba((80, 70, 80)))
            d.rectangle([0, 250, W, H], fill=rgba((150, 130, 120)))
            for i in range(90):                                   # dust carried away by the wind
                u = (tt * 0.5 + i / 90) % 1
                d.point(((i * 29) % W + u * 120, 250 - (i * 13) % 170 - u * 30), fill=rgba((210, 190, 180), int(220 * (1 - u))))
            once('crumble', 'hit', t=6.2)
            once('wind', 'static', t=6.4)
            img = shake(img, t, 1) if tt < 0.6 else img
            caption(layer, "PLUS AUCUNE TRACE", 6.4, t, y=22, accent=(200, 180, 170))
            fxd['tension'] = 0.4
        else:                                         # white flash: even our own memory, erased
            tt = t - 8.0
            k = ease(tt / 0.5)
            img = new(W, H, rgba(mix((240, 238, 232), (30, 26, 40), ease((tt - 0.6) / 1.2))))
            paste(img, portrait(brow='neutral', blink=tt > 0.5 and auto_blink(tt, 1.0), mouth='neutral'),
                  (W - 100) // 2 - 4, H - 142)
            a = np.array(img).astype(np.float32)
            a[:, :, :3] = a[:, :, :3] * (1 - (1 - k) * 0.8) + 240 * (1 - k) * 0.8
            img = Image.fromarray(a.astype(np.uint8))
            once('wipe', 'reveal', t=8.0)
            caption(layer, "MÉMOIRE EFFACÉE", 8.6, t, y=22, accent=P['red'], glitch=True)
            cam = (1 + 0.1 * tt, 88, 220)
        return img, cam, layer, fxd


# ============================================================ S6 TODAY: a flashlight in the forest, eyes, the message
class E6:
    dur = 8.4

    def __init__(self):
        bg = dither_grad(W, H, [(0, (4, 8, 12)), (1, (14, 24, 26))], 8)
        d = DR(bg)
        pines(d, 250, 61, (10, 20, 20), n=12, hmin=120, hmax=220)
        pines(d, 262, 62, PINE, n=8, hmin=150, hmax=260)
        d.rectangle([0, 256, W, H], fill=rgba((16, 26, 22)))
        r = rng(66)
        for i in range(200):
            d.point((r.randrange(W), r.randrange(258, H)), fill=rgba((28, 44, 36)))
        # a big trunk on the right where the message is carved
        d.rectangle([132, 0, 160, 262], fill=rgba((40, 30, 24)))
        for y in range(0, 262, 7):
            d.line([134, y, 158, y + 3], fill=rgba((32, 24, 20)))
        self.bg = outline(bg, rgba((4, 6, 8)))

    def forest(self, t, beam_to, x=20, pose='cast', eyes_on=True, carved=0.0, figure=0.0):
        img = self.bg.copy()
        d = DR(img)
        if figure > 0:                                    # a tall silhouette between the trees
            a = big(fx.silhouette(ape(t, 'stand', look=-1), (34, 44, 40), int(255 * figure)), 2)
            paste(img, a, 84, 258 - a.height)
            if eyes_on:
                glow(img, 104, 160, 12, EYE, 0.4 * figure)
                d.rectangle([98, 158, 101, 160], fill=rgba(EYE, int(255 * figure)))
                d.rectangle([106, 158, 109, 160], fill=rgba(EYE, int(255 * figure)))
        if carved > 0:                                    # the message carved in the bark
            lay = new(W, H)
            for i, s in enumerate(("ON VOUS", "PARDONNE")):
                ti = text_img(s, (210, 190, 150))
                paste(lay, ti, 146 - ti.width // 2, 140 + i * 12)
            a = np.array(lay); a[:, :, 3] = (a[:, :, 3] * carved).astype(np.uint8)
            img.alpha_composite(Image.fromarray(a))
        # the flashlight beam (cone) from the doctor's hand
        hx, hy = x + 33, 237 - 64 + 28
        bx, by = beam_to
        ang = math.atan2(by - hy, bx - hx)
        L = math.hypot(bx - hx, by - hy) + 30
        p1 = (hx + math.cos(ang - 0.18) * L, hy + math.sin(ang - 0.18) * L)
        p2 = (hx + math.cos(ang + 0.18) * L, hy + math.sin(ang + 0.18) * L)
        fl = 0.85 + 0.15 * math.sin(t * 23) * math.sin(t * 7)
        d.polygon([(hx, hy), p1, p2], fill=rgba((255, 240, 190), int(46 * fl)))
        glow(img, bx, by, 24, (255, 240, 190), 0.2 * fl)
        spr, _ = doctor(front=pose, prop=None, blink=auto_blink(t, 2.4), mouth='neutral')
        ground_shadow(img, x + 18, 262, 18)
        paste(img, spr, x, 262 - 64)
        d.rectangle([hx - 2, hy - 1, hx + 3, hy + 1], fill=rgba((60, 60, 70)))
        snow_layers(img, t, 67, dens=0.2)
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.6, 'tension': 0.2}
        cam = None
        once('owl', 'whisper', t=0.3)
        if t < 2.6:                                   # sweeping the beam... a figure, eyes
            bx = lerp(40, 112, ease(t / 2.4))
            fig = ease((t - 1.4) / 0.4)
            img = self.forest(t, (bx, 190), figure=fig)
            caption(layer, "AUJOURD'HUI", 0.3, t, y=22, accent=GOLD)
            if t > 1.6:
                once('eyes', 'reveal', t=1.6)
                fxd['tension'] = 0.6
        elif t < 3.6:                                 # jump cut: gone.
            img = self.forest(t, (112, 190), figure=0)
            once('gone', 'scurry', t=2.6)
        elif t < 6.0:                                 # the beam finds the trunk: the message, x2
            k = ease((t - 3.8) / 1.0)
            img = self.forest(t, (146, 150), carved=k)
            img = crop2(img, 90, 80, 90, 160)
            once('carve', 'paper', t=3.8)
            caption(layer, "UN MESSAGE", 3.8, t, y=286, accent=GOLD)
            fxd['tension'] = 0.3
        else:                                         # silent close-up on his face
            tt = t - 6.0
            img = dither_grad(W, H, [(0, (8, 12, 14)), (1, (40, 36, 26))], 8)
            glow(img, 140, 200, 70, (255, 240, 190), 0.12)
            paste(img, portrait(brow='raise', blink=auto_blink(tt, 2.8, 0.6), mouth='neutral'), (W - 100) // 2 - 4, H - 142)
            caption(layer, "LAISSEZ-NOUS REVENIR", 6.2, t, y=22, accent=P['red'], glitch=True)
            cam = (1 + 0.3 * ease(tt / 3.0), 88, 220)
            once('breath', 'breath', t=6.0)
            fxd['tension'] = 0.35
        return img, cam, layer, fxd


# ============================================================ S7 NOT FOREVER: the forest fills with eyes, the light dies
class E7:
    dur = 8.6
    T_BLACK = 4.6

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.6, 'tension': 0.3}
        if t >= self.T_BLACK:
            typewriter(layer, "À SUIVRE...", self.T_BLACK + 0.4, t, y=140)
            if t > self.T_BLACK + 2.2:
                for i, s in enumerate(("SCP-1000 : THEDEADLYMOOSE", "SCP WIKI - CC BY-SA 3.0")):
                    c = text_img(s, (150, 144, 160))
                    paste(layer, c, (W - c.width) // 2, 286 + 12 * i)
            return new(W, H, rgba((10, 8, 14))), None, layer, fxd
        img = dither_grad(W, H, [(0, (4, 8, 12)), (1, (14, 24, 26))], 8)
        d = DR(img)
        pines(d, 262, 71, PINE, n=12, hmin=150, hmax=260)
        d.rectangle([0, 256, W, H], fill=rgba((16, 26, 22)))
        lamp = 1.0 if t < 3.4 else (0.0 if t > 3.9 or int(t * 20) % 2 else 0.6)
        if t > 3.4:
            once('flick', 'buzz', t=3.4)
        if t > 3.9:
            once('off', 'switch', t=3.9)
        # eyes open one after another all around him
        r = rng(1000)
        n = int(clamp((t - 0.6) / 2.6) * 22)
        for i in range(22):
            ex, ey = r.uniform(6, W - 12), r.uniform(120, 250)
            if i < n and int(t * 3 + i) % 7 != 0:
                d.rectangle([ex, ey, ex + 1, ey], fill=rgba(EYE))
                d.rectangle([ex + 5, ey, ex + 6, ey], fill=rgba(EYE))
                glow(img, ex + 3, ey, 5, EYE, 0.12)
            if i < n and i % 5 == 0:
                once(('eye', i), 'whisper')
        # the doctor backing away, beam shaking
        x = lerp(90, 66, ease(t / 3.0))
        spr, _ = doctor(front='cast', prop=None, blink=False, mouth='open')
        spr = spr.transpose(FLIP)
        if lamp > 0:
            hx, hy = x + 2, 237 - 64 + 28 + 25
            d.polygon([(hx, hy), (0, hy - 40 + math.sin(t * 13) * 6), (0, hy + 20 + math.sin(t * 13) * 6)],
                      fill=rgba((255, 240, 190), int(40 * lamp)))
            glow(img, hx, hy, 14, (255, 240, 190), 0.2 * lamp)
        ground_shadow(img, x + 18, 262, 18)
        paste(img, spr, x, 262 - 64)
        if lamp < 1:
            img.alpha_composite(new(W, H, (2, 4, 6, int(180 * (1 - lamp)))))
        caption(layer, "PAS POUR TOUJOURS.", 0.4, t, y=22, accent=P['red'], glitch=True)
        fxd['tension'] = 0.5 + 0.3 * (lamp == 0)
        if t > 3.9:                                       # in the dark, the eyes come closer
            d = DR(img)
            for i in range(6):
                ex, ey = 20 + i * 26, 180 + (i % 2) * 20 - (t - 3.9) * 10
                d.rectangle([ex, ey, ex + 2, ey + 1], fill=rgba(EYE))
                d.rectangle([ex + 7, ey, ex + 9, ey + 1], fill=rgba(EYE))
        return img, (1 + 0.15 * ease(t / 4.0), 90, 200), layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("black", 0.8), ("wipe", 0.5), ("cross", 0.8), ("cross", 0.6), ("flash", 0.4), ("cross", 0.5)]

SOUND = {
    "surface": ["wood", "tile", "wood", "snow", "snow", "snow", "snow"],
    "ambience": ["rain", "hum", "hum", "wind", "wind", "forest", "forest"],
    "music": [(0, 0.4, "curious"), (1, 2.3, "silence"), (1, 2.6, "dark"), (2, 4.4, "box"), (3, 0.2, "curious"),
              (3, 5.3, "silence"), (3, 5.6, "dark"), (4, 2.6, "box"), (4, 6.2, "dark"), (5, 3.7, "silence"),
              (5, 6.0, "dark"), (6, 4.6, "cut")],
    "root": 3,
}

META = {
    "title": "Dr Pixel - Épisode 24 : Bigfoot n'est pas une blague (SCP-1000)",
    "file": "DrPixel-EP024-SCP-1000.mp4",
    "voice": "Charon",
    "tiktok_title": "Bigfoot n'est pas une blague (SCP-1000)",
    "caption": ("Bigfoot, une blague ? C'est ce que la Fondation veut te faire croire 🦶🌲 "
                "Et si les monstres, c'était nous ? "
                "#scp #scpfoundation #scp1000 #bigfoot #pixelart #animation "
                "· SCP-1000 par thedeadlymoose, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Bigfoot, une blague pour la télé ? C'est exactement ce que la Fondation veut que tu penses. Ce soir, le docteur Pixel ouvre le dossier SCP-1000.",
     "say": "Bigfoot, une blague pour la télé ? C'est exactement ce que la Fondation veut que tu penses. Ce soir, le docteur Pixel ouvre le dossier S.C.P. un zéro zéro zéro."},
    {"text": "Officiellement, c'est un grand singe nocturne, classé Keter, et le simple fait de le regarder pourrait te tuer."},
    {"text": "Mais le directeur Jones avoue tout. Ce regard mortel est un mensonge. Les faux films, les costumes de gorille, les fausses empreintes, c'est la Fondation."},
    {"text": "La vérité, c'est qu'ils sont aussi intelligents que nous. Il y a des milliers d'années, ils avaient des villes immenses et des vaisseaux vivants. Et nous, nous étions les bêtes sauvages."},
    {"text": "Puis l'humanité a volé leur technologie. Le Jour des Fleurs, la plupart sont morts dans leur sommeil. Nous avons tout effacé, même notre propre mémoire."},
    {"text": "Aujourd'hui, ils se souviennent. Et ils ont laissé un message. Nous vous pardonnons. Pour l'instant. Laissez-nous revenir."},
    {"text": "Pour l'instant, pas pour toujours. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
