"""Dr Pixel - Épisode 22 : « Les archives sans mots » (SCP-2521, ●●|●●●●●|●●|●). FORMAT v3 « horreur rétro ».
Structure calquée sur ep020.py (modèle de référence). Décors nouveaux : archives sous la pluie, rayonnages,
salle de lecture à la machine à écrire, salle au tableau blanc, moniteurs des essais.
SCP-2521 by LurkD, SCP Wiki, CC BY-SA 3.0."""
import math
from PIL import Image, ImageDraw
from lib import *
from chars import portrait
import fx
from fx import (doctor, caption, typewriter, ev, once, auto_blink, ground_shadow, heart, bell_float,
                crop2, shake, crt, magnetic)

FORMAT = "v3"

INK = (14, 10, 18)
RIM = (70, 52, 96)
PALE = (214, 220, 236)
AMBER = (255, 196, 110)
NEON = (255, 74, 84)
RAIN = (150, 172, 214)
PAPER = (244, 238, 220)
GREEN = (120, 230, 160)


# ============================================================ helpers
def rain(img, t, seed, area=(0, 0, W, H), dens=1.0, ground=None):
    """Rain in three parallax layers (slanted streaks), with small splashes on the ground line."""
    d = DR(img)
    x0, y0, x1, y1 = area
    r = rng(seed)
    for (n, sp, ln, al) in ((int(50 * dens), 160, 3, 70), (int(36 * dens), 240, 5, 120), (int(14 * dens), 330, 9, 170)):
        for i in range(n):
            fx_, fy = r.uniform(x0, x1), r.uniform(y0, y1)
            y = y0 + (fy - y0 + t * sp) % (y1 - y0)
            x = x0 + (fx_ - x0 - (y - y0) * 0.18) % (x1 - x0)
            d.line([x, y, x - ln * 0.2, y + ln], fill=rgba(RAIN, al))
    if ground is not None:
        for i in range(int(18 * dens)):
            u = (t * 2.2 + i * 0.37) % 1
            sx = (i * 47 + int(t * 2.2 + i * 0.37) * 31) % W
            sy = ground + 4 + (i * 13) % 50
            if u < 0.25:
                a = int(200 * (1 - u / 0.25))
                k = 1 + int(u * 8)
                d.point([(sx - k, sy - 1), (sx + k, sy - 1), (sx, sy - 1 - k // 2)], fill=rgba(PALE, a))


def taker(t, arms=1.0, look=0, jerky=False):
    """SCP-2521 suggested only: a tall black silhouette with very long jointed arms. 64x112, feet at y=110."""
    q = math.floor(t * 5) / 5 if jerky else t
    img = new(64, 112)
    d = ImageDraw.Draw(img)
    c = rgba(INK)
    cx = 32
    d.polygon([(cx - 5, 30), (cx + 5, 30), (cx + 3, 76), (cx - 3, 76)], fill=c)       # thin torso
    d.line([cx - 2, 74, cx - 6, 110], fill=c, width=3)                                 # legs
    d.line([cx + 2, 74, cx + 6, 110], fill=c, width=3)
    d.ellipse([cx - 5 + look, 12, cx + 5 + look, 30], fill=c)                          # long head
    for i, (sx, sy, base) in enumerate(((cx - 4, 34, 200), (cx + 4, 34, -20), (cx - 3, 44, 160), (cx + 3, 44, 20))):
        sw = math.sin(q * 1.7 + i * 1.3) * 14
        a1 = math.radians(base + sw * arms)
        l1 = 14 + 6 * arms
        ex, ey = sx + math.cos(a1) * l1, sy + math.sin(a1) * l1
        a2 = a1 + math.radians((50 if base > 90 else -50) * arms + sw)
        l2 = 12 + 10 * arms
        hx, hy = ex + math.cos(a2) * l2, ey + math.sin(a2) * l2
        d.line([sx, sy, ex, ey], fill=c, width=2)
        d.line([ex, ey, hx, hy], fill=c, width=2)
        for f in (-0.5, 0, 0.5):                                                       # long fingers
            d.line([hx, hy, hx + math.cos(a2 + f) * 5, hy + math.sin(a2 + f) * 5], fill=c)
    out = outline(img, rgba(RIM))
    dd = ImageDraw.Draw(out)
    if (q % 3.1) > 0.15:
        dd.point([(cx - 2 + look, 20), (cx + 2 + look, 20)], fill=rgba(PALE))          # two pale points
    return out


def picto_pencil(img, x, y, s=1):
    """Pictogram: a crossed-out pencil (no writing)."""
    d = DR(img)
    d.ellipse([x, y, x + 16 * s, y + 16 * s], fill=rgba((250, 250, 246)))
    d.line([x + 4 * s, y + 12 * s, x + 12 * s, y + 4 * s], fill=rgba((240, 190, 50)), width=2 * s)
    d.line([x + 3 * s, y + 13 * s, x + 4 * s, y + 12 * s], fill=rgba((60, 50, 50)), width=s)
    d.ellipse([x, y, x + 16 * s, y + 16 * s], outline=rgba(P['red']), width=2 * s)
    d.line([x + 3 * s, y + 3 * s, x + 13 * s, y + 13 * s], fill=rgba(P['red']), width=2 * s)


def stick(d, x, y, col, s=1, arm=0):
    """Stick figure (head at x,y) used in the pictograms."""
    d.ellipse([x - 2 * s, y - 2 * s, x + 2 * s, y + 2 * s], outline=rgba(col))
    d.line([x, y + 2 * s, x, y + 9 * s], fill=rgba(col))
    d.line([x - 4 * s, y + 5 * s, x, y + 4 * s, x + 4 * s, y + 5 * s + arm], fill=rgba(col))
    d.line([x, y + 9 * s, x - 3 * s, y + 14 * s], fill=rgba(col))
    d.line([x, y + 9 * s, x + 3 * s, y + 14 * s], fill=rgba(col))


def long_arm(img, x0, y0, x1, y1, a=170, w=3):
    """A thin jointed arm shadow reaching from (x0,y0) to (x1,y1), three long fingers."""
    d = DR(img)
    mx, my = (x0 + x1) / 2 + (y1 - y0) * 0.15, (y0 + y1) / 2 - abs(x1 - x0) * 0.12
    col = (10, 6, 14, a)
    d.line([x0, y0, mx, my], fill=col, width=w)
    d.line([mx, my, x1, y1], fill=col, width=w)
    ang = math.atan2(y1 - my, x1 - mx)
    for f in (-0.45, 0, 0.45):
        d.line([x1, y1, x1 + math.cos(ang + f) * 8, y1 + math.sin(ang + f) * 8], fill=col, width=max(1, w - 1))


# ============================================================ S1 THE ARCHIVES IN THE RAIN (wide, cut-in on the sign, door)
class E1:
    dur = 7.4

    def __init__(self):
        sky = dither_grad(W, H, [(0, (8, 12, 26)), (0.5, (22, 34, 56)), (0.8, (40, 56, 80)), (1, (60, 74, 96))], 12)
        d = DR(sky)
        r = rng(2521)
        for x in range(0, W, 12):                    # far city blocks in the haze
            h = r.randint(20, 60)
            d.rectangle([x, 200 - h, x + 10, 246], fill=rgba((30, 40, 58)))
            for k in range(3):
                if r.random() < 0.35:
                    d.point((x + r.randint(2, 8), 200 - h + r.randint(4, h)), fill=rgba((120, 110, 80)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        bd.rectangle([0, 246, W, H], fill=rgba((34, 38, 48)))                     # wet asphalt
        for y in range(252, H, 9):
            bd.line([0, y, W, y], fill=rgba((40, 44, 56)))
        bd.rectangle([26, 86, 154, 246], fill=rgba((74, 80, 96)))                 # archive block
        for y in range(92, 246, 22):
            bd.line([26, y, 154, y], fill=rgba((62, 68, 84)))
        for x in range(26, 154, 32):
            bd.line([x, 86, x, 246], fill=rgba((62, 68, 84)))
        bd.rectangle([22, 80, 158, 86], fill=rgba((56, 60, 74)))
        self.wins = [(36 + i * 22, 128 + j * 26) for i in range(6) for j in range(3)]
        for (wx, wy) in self.wins:
            bd.rectangle([wx, wy, wx + 8, wy + 16], fill=rgba((24, 28, 38)))
        bd.rectangle([76, 204, 104, 246], fill=rgba((40, 40, 48)))               # door frame
        bd.rectangle([78, 206, 102, 246], fill=rgba((84, 70, 60)))
        bd.point((99, 228), fill=rgba((220, 200, 120)))
        bd.rectangle([110, 210, 130, 230], fill=rgba((200, 200, 196)))            # sign plate
        bd.rectangle([119, 230, 121, 246], fill=rgba((90, 94, 104)))
        self.house = outline(b)
        picto_pencil(self.house, 112, 212)
        self.puddles = [(10, 262, 46, 268), (96, 278, 150, 286), (40, 300, 84, 306)]

    def door(self, img, k):
        d = DR(img)
        x0, x1, y0, y1 = 78, 102, 206, 246
        if k > 0:
            d.rectangle([x0, y0, x1, y1], fill=rgba((255, 222, 160)))
            glow(img, 90, 228, 18 + 14 * k, (255, 220, 150), 0.3)
            d.polygon([(x0, 246), (x1, 246), (x1 + 18 * k, 266), (x0 - 18 * k, 266)], fill=(255, 220, 150, int(100 * k)))
        w = (x1 - x0) * (1 - k)
        if w >= 1:
            d.rectangle([x0, y0, x0 + w, y1], fill=rgba((84, 70, 60)))
            d.line([x0 + w, y0, x0 + w, y1], fill=rgba(OUT[:3]))

    def frame(self, t):
        img = self.sky.copy()
        img.alpha_composite(self.house)
        d = DR(img)
        for i, (wx, wy) in enumerate(self.wins):     # a few windows lit, one dying
            if (i * 7) % 5 == 0:
                fl = 1.0 if i != 10 else (0.3 if int(t * 11) % 4 == 0 else 1.0)
                d.rectangle([wx + 1, wy + 1, wx + 7, wy + 15], fill=rgba(mix((60, 50, 40), AMBER, fl)))
                glow(img, wx + 4, wy + 8, 10, AMBER, 0.08 * fl)
        on = not (int(t * 13) % 17 in (0, 3) or 4.1 < t < 4.4)       # neon sign, failing
        ns = text_img("ARCHIVES", NEON if on else (90, 40, 46))
        paste(img, ns, (W - ns.width) // 2, 98)
        if on:
            glow(img, 90, 104, 34, NEON, 0.16)
            once(('buzz', int(t * 2)), 'buzz')
        d.ellipse([88, 196, 92, 200], fill=rgba((255, 230, 170)))     # lamp over the door
        d.polygon([(86, 200), (94, 200), (112, 246), (68, 246)], fill=(255, 220, 150, 26))
        for i, (a, b_, c, e) in enumerate(self.puddles):              # puddles reflecting the neon
            d.ellipse([a, b_, c, e], fill=rgba((24, 26, 36)))
            if on:
                d.line([a + 6, (b_ + e) // 2, c - 6, (b_ + e) // 2], fill=rgba(NEON, 90 + 40 * int(math.sin(t * 6 + i) > 0)))
            rr = ((t * 1.3 + i * 0.4) % 1) * 10
            d.ellipse([(a + c) / 2 - rr, (b_ + e) / 2 - rr / 4, (a + c) / 2 + rr, (b_ + e) / 2 + rr / 4],
                      outline=rgba(PALE, int(120 * (1 - rr / 10))))
        k = ease((t - 7.0) / 0.8)
        if t >= 7.0:
            once('door', 'creak', t=7.0)
        self.door(img, k)
        if t < 2.6:
            x = lerp(-34, 36, t / 2.6)
        elif t < 5.4:
            x = 36
        elif t < 7.0:
            x = lerp(36, 62, (t - 5.4) / 1.6)
        else:
            x = 62
        if t < 2.6 or 5.4 <= t < 7.0:
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        elif t < 5.4:
            pt = 4.4 < t < 5.2
            spr, _ = doctor(front='point' if pt else 'down', prop=None if pt else 'bag', mouth='open' if pt else 'neutral',
                            blink=auto_blink(t, 2.1), bob=1 if 2.6 < t < 2.75 else 0)
        else:
            spr, _ = doctor(front='down', prop='bag', mouth='neutral', blink=auto_blink(t, 2.4), bob=1 if 7.0 < t < 7.15 else 0)
        fade = clamp((t - 7.7) / 0.8)
        if fade > 0:
            a = np.array(spr).astype(np.float32)
            a[:, :, :3] = a[:, :, :3] * (1 - fade) + np.array([255, 230, 170]) * fade
            a[:, :, 3] *= (1 - fade * fade)
            spr = Image.fromarray(a.astype(np.uint8))
        if fade < 1:
            ground_shadow(img, x + 18, 248, 18, light_x=90, strength=int(80 * (1 - fade)))
            paste(img, spr, x, 248 - 64)
            ref = spr.transpose(Image.FLIP_TOP_BOTTOM)                # wet reflection
            ra = np.array(ref); ra[:, :, 3] = (ra[:, :, 3] * 0.22).astype(np.uint8)
            lay = new(W, H)
            paste(lay, Image.fromarray(ra), x, 248)
            img.alpha_composite(lay)
        rain(img, t, 22, dens=1.0, ground=248)
        if 4.25 < t < 4.45:                                           # lightning
            once('thunder', 'hit', t=4.3)
            img.alpha_composite(new(W, H, (230, 236, 255, int(150 * (1 - abs(t - 4.35) / 0.1)))))
        layer = new(W, H)
        cut = 2.6 < t < 4.0
        if cut:                                                       # cut-in x5 on the sign
            img = crop2(img, 102, 190, 36, 64)
            caption(layer, "INTERDIT D'ÉCRIRE ?!", 2.7, t, y=286, accent=P['red'])
        else:
            if t < 2.6:
                ti = text_img("DR PIXEL", (244, 242, 236), shadow=(22, 18, 36), scale=3)
                ty = int(lerp(-40, 26, ease_out(t / 0.6)) - ease((t - 2.0) / 0.6) * 130)
                paste(layer, ti, (W - ti.width) // 2, ty)
                if t > 0.6:
                    st = text_img("ÉPISODE 22", AMBER, shadow=(22, 18, 36))
                    paste(layer, st, (W - st.width) // 2, ty + 44)
            if t > 4.0:
                caption(layer, "ARCHIVES - SANS UN MOT", 4.1, t, y=22, accent=NEON, glitch=True)
        img = iris(img, t, 0.6, opening=True)
        z = 1 + 0.2 * ease((t - 5.4) / 3.0) if not cut else 1
        return img, (z, 90, 222), layer, {'vignette': 0.4, 'tension': 0.2 if 4.2 < t < 4.6 else 0.0}


# ============================================================ S2 THE STACKS: travelling, POV on a picture-only file, a long arm
class E2:
    dur = 7.0
    WW = 520

    def __init__(self):
        WW = self.WW
        bg = new(WW, H, rgba((44, 34, 32)))
        d = DR(bg)
        d.rectangle([0, 0, WW, 40], fill=rgba((30, 24, 24)))
        d.rectangle([0, 248, WW, H], fill=rgba((96, 64, 44)))                    # wooden floor
        for y in range(252, H, 8):
            d.line([0, y, WW, y], fill=rgba((80, 52, 36)))
        for i, x in enumerate(range(0, WW, 46)):
            d.line([x + (i % 3) * 9, 248, x + (i % 3) * 9, H], fill=rgba((74, 48, 34)))
        d.line([0, 248, WW, 248], fill=rgba((40, 28, 24)))
        r = rng(77)
        spines = [(150, 120, 60), (110, 120, 70), (60, 100, 104), (120, 56, 52), (170, 150, 110), (80, 70, 100)]
        for ux in range(10, WW, 70):                                             # shelving units
            d.rectangle([ux, 60, ux + 58, 248], fill=rgba((70, 50, 36)))
            d.rectangle([ux + 2, 62, ux + 56, 246], fill=rgba((36, 26, 22)))
            for sy in range(88, 248, 30):
                d.rectangle([ux + 2, sy, ux + 56, sy + 3], fill=rgba((96, 68, 46)))
                x = ux + 4
                while x < ux + 52:
                    w = r.randint(3, 6)
                    h = r.randint(16, 25)
                    c = spines[r.randrange(len(spines))]
                    d.rectangle([x, sy - h, x + w - 1, sy - 1], fill=rgba(c))
                    if r.random() < 0.6:
                        d.point((x + w // 2, sy - h + 3), fill=rgba((240, 236, 220)))   # dot labels, no text
                    x += w + (1 if r.random() < 0.8 else 3)
        d.rectangle([296, 70, 298, 248], fill=rgba((120, 90, 60)))               # rolling ladder
        d.rectangle([318, 70, 320, 248], fill=rgba((120, 90, 60)))
        for y in range(80, 248, 14):
            d.line([296, y, 320, y], fill=rgba((140, 104, 70)))
        self.bg = outline(bg)
        for px in (63, 343):                                                     # framed pictograms between units
            ImageDraw.Draw(self.bg).rectangle([px - 2, 112, px + 18, 132], fill=rgba((120, 100, 70)))
            picto_pencil(self.bg, px, 114, 1)
        self.lamps = [36 + i * 90 for i in range(6)]

    def stacks(self, t, dx, stop=False, back=False, arm=None, dark=0.0):
        world = self.bg.copy()
        d = DR(world)
        for i, lx in enumerate(self.lamps):                                     # hanging lamps
            sw = math.sin(t * 1.3 + i) * 2
            d.line([lx, 0, lx + sw, 44], fill=rgba((20, 16, 16)))
            d.polygon([(lx + sw - 5, 50), (lx + sw + 5, 50), (lx + sw + 2, 44), (lx + sw - 2, 44)], fill=rgba((60, 80, 60)))
            fl = 0.4 if (i == 3 and int(t * 9) % 5 == 0) else 1.0
            d.polygon([(lx + sw - 5, 50), (lx + sw + 5, 50), (lx + sw + 34, 248), (lx + sw - 34, 248)],
                      fill=(255, 210, 140, int(26 * fl)))
            d.ellipse([lx + sw - 30, 244, lx + sw + 30, 254], fill=(255, 210, 140, int(30 * fl)))
            glow(world, lx + sw, 52, 8, AMBER, 0.3 * fl)
        if arm is not None:                                                      # a long arm sweeps over the shelves
            ax = dx + 140 - arm * 160
            long_arm(world, dx + 200, 40, ax, 150 + math.sin(arm * 6) * 6, a=150, w=3)
        if stop:
            spr, _ = doctor(front='down', prop='bag', mouth='open' if back else 'neutral', blink=auto_blink(t, 2.4))
        else:
            spr, _ = doctor(phase=(dx / 26.0) % 1, prop='bag')
        if back:
            spr = spr.transpose(FLIP)
        lx = min(self.lamps, key=lambda v: abs(v - dx - 18))
        ground_shadow(world, dx + 18, 248, 18, light_x=lx)
        paste(world, spr, dx, 248 - 64)
        camx = clamp(dx + 18 - W / 2, 0, self.WW - W)
        img = world.crop((int(camx), 0, int(camx) + W, H))
        dl = DR(img)
        for k in range(4):                                                       # foreground posts, parallax x1.7
            px = (k * 150 - camx * 1.7) % 600 - 60
            dl.rectangle([px, 0, px + 14, H], fill=rgba((20, 14, 14)))
            dl.rectangle([px + 2, 0, px + 3, H], fill=rgba((44, 32, 28)))
        for i in range(20):                                                       # dust in the lamp light
            u = (t * 0.05 + i / 20) % 1
            x = (i * 37 + math.sin(t + i) * 6) % W
            dl.point((x, 60 + u * 180), fill=rgba(AMBER, int(120 * math.sin(u * math.pi))))
        if dark > 0:
            img.alpha_composite(new(W, H, (6, 4, 10, int(225 * dark))))
        return img

    def folder(self, t):
        tt = t - 2.6
        img = dither_grad(W, H, [(0, (70, 48, 34)), (1, (40, 28, 22))], 8)
        d = DR(img)
        d.rectangle([14, 60, 166, 262], fill=rgba((214, 176, 110)))              # open manila folder
        d.rectangle([20, 66, 160, 256], fill=rgba(PAPER))
        d.line([20, 160, 160, 160], fill=rgba((200, 192, 170)))
        stick(d, 46, 86, (40, 36, 50), 2)                                        # panel 1: someone writes
        d.rectangle([62, 108, 82, 122], outline=rgba((40, 36, 50)))
        for k in range(3):
            d.line([65, 111 + k * 4, 79, 111 + k * 4], fill=rgba((120, 120, 140)))
        d.line([96, 110, 116, 110], fill=rgba((40, 36, 50)), width=2)              # arrow
        d.polygon([(116, 106), (122, 110), (116, 114)], fill=rgba((40, 36, 50)))
        tk = taker(t, 0.6)
        paste(img, tk.resize((32, 56), Image.NEAREST), 122, 92)                   # panel 1: then it comes
        picto_pencil(img, 66, 180, 3)                                             # panel 2: so, no writing
        d.ellipse([40, 238, 44, 242], fill=rgba((40, 36, 50)))
        for i in range(6):
            d.ellipse([50 + i * 9, 238, 54 + i * 9, 242], fill=rgba((40, 36, 50)) if i not in (1, 3) else rgba((180, 176, 170)))
        ox, oy = 2 * math.sin(tt * 2.3), 2 * math.sin(tt * 3.1)
        out = new(W, H, rgba((40, 28, 22)))
        paste(out, img, ox, oy)
        return out

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.45, 'tension': 0.0}
        if t < 2.6:
            img = self.stacks(t, lerp(-10, 120, t / 2.6))
            caption(layer, "SCP-2521 : LE DOSSIER", 0.5, t, y=22, accent=AMBER)
        elif t < 4.2:                                                             # POV on the file
            once('paper', 'paper', t=2.6)
            img = self.folder(t)
            caption(layer, "AUCUN MOT. DES IMAGES.", 2.8, t, y=286, accent=AMBER)
        elif t < 5.8:                                                             # jump cut; a long arm sweeps by
            arm = None
            if 4.7 < t < 5.5:
                arm = (t - 4.7) / 0.8
                once('whisper', 'whisper', t=4.6)
                fxd['tension'] = 0.35
            img = self.stacks(t, lerp(200, 250, (t - 4.2) / 1.6), arm=arm)
        else:                                                                     # he turns... the lamp dies
            back = t > 6.0
            dark = ease((t - 6.4) / 0.15)
            if t >= 6.4:
                once('off', 'switch', t=6.4)
            img = self.stacks(t, 250, stop=True, back=back, dark=dark)
            if t > 6.9:                                                           # two pale points in the dark
                once('breath', 'breath', t=6.9)
                if auto_blink(t, 2.0) is False:
                    DR(img).point([(150, 150), (154, 150)], fill=rgba(PALE))
            fxd['tension'] = 0.25 + 0.3 * dark
        return img, None, layer, fxd


# ============================================================ S3 READING ROOM: a typewriter, silence, the page is taken
class E3:
    dur = 7.2

    def __init__(self):
        bg = dither_grad(W, H, [(0, (14, 12, 20)), (0.6, (26, 22, 28)), (1, (40, 30, 28))], 10)
        d = DR(bg)
        for ux in (6, 66, 126):                                                   # dim shelves far behind
            d.rectangle([ux, 70, ux + 48, 236], fill=rgba((30, 24, 26)))
            for sy in range(96, 236, 28):
                d.line([ux, sy, ux + 48, sy], fill=rgba((44, 34, 32)))
        d.rectangle([0, 236, W, H], fill=rgba((52, 38, 32)))
        for y in range(240, H, 9):
            d.line([0, y, W, y], fill=rgba((44, 32, 28)))
        d.rectangle([66, 198, 176, 204], fill=rgba((110, 74, 46)))               # desk
        d.rectangle([70, 204, 74, 236], fill=rgba((84, 56, 36)))
        d.rectangle([168, 204, 172, 236], fill=rgba((84, 56, 36)))
        d.rectangle([72, 186, 92, 198], fill=rgba((226, 220, 200)))              # stack of papers
        d.line([72, 190, 92, 190], fill=rgba((190, 184, 166)))
        d.line([72, 194, 92, 194], fill=rgba((190, 184, 166)))
        d.rectangle([100, 182, 138, 198], fill=rgba((56, 70, 64)))               # typewriter
        d.rectangle([104, 176, 134, 182], fill=rgba((30, 30, 34)))               # roller
        for k in range(4):
            for j in range(6):
                d.point((106 + j * 5 + (k % 2) * 2, 186 + k * 3), fill=rgba((200, 200, 190)))
        d.rectangle([150, 172, 152, 198], fill=rgba((180, 150, 70)))             # banker's lamp
        d.ellipse([142, 166, 164, 176], fill=rgba((40, 110, 70)))
        d.rectangle([144, 196, 158, 198], fill=rgba((180, 150, 70)))
        self.bg = outline(bg)

    def room(self, t, paper=0.0, fingers=None, lamp=1.0, mouth='neutral', front='down'):
        img = self.bg.copy()
        d = DR(img)
        if lamp > 0:
            d.polygon([(142, 176), (164, 176), (184, 198), (122, 198)], fill=(255, 220, 140, int(60 * lamp)))
            glow(img, 153, 182, 40, (255, 214, 140), 0.16 * lamp)
            glow(img, 120, 190, 70, (255, 200, 120), 0.06 * lamp)
        if paper is not None and paper < 1:                                       # the page in the roller
            py = 150 - paper * 120
            d.rectangle([108, py, 130, py + 27], fill=rgba(PAPER))
            for k in range(5):
                if py + 4 + k * 4 < 176:
                    d.line([110, py + 4 + k * 4, 110 + (16 if k < 4 else 9), py + 4 + k * 4], fill=rgba((90, 90, 110)))
        if fingers is not None:                                                    # long fingers from above
            fy = fingers
            for i, fx_ in enumerate((112, 119, 126)):
                d.line([fx_ + (i - 1) * 6, 90, fx_, fy + (3 if i == 1 else 0)], fill=rgba(RIM), width=4)
                d.line([fx_ + (i - 1) * 6, 90, fx_, fy + (3 if i == 1 else 0)], fill=rgba(INK), width=2)
        spr, _ = doctor(front=front, prop='bag' if front == 'down' else None, mouth=mouth, blink=auto_blink(t, 2.7))
        ground_shadow(img, 44, 236, 18, light_x=153)
        paste(img, spr, 26, 236 - 64)
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.55, 'tension': 0.0}
        cam = None
        if t < 2.2:                                                               # wide, slow push
            img = self.room(t)
            cam = (1 + 0.15 * ease(t / 2.2), 110, 196)
            caption(layer, "UNE PAGE INACHEVÉE", 0.5, t, y=22, accent=AMBER)
        elif t < 3.4:                                                             # his face, in silence
            tt = t - 2.2
            img = dither_grad(W, H, [(0, (30, 24, 26)), (1, (70, 50, 38))], 8)
            glow(img, 150, 200, 60, AMBER, 0.12)
            paste(img, portrait(brow='raise', blink=0.7 < tt < 0.82, mouth='neutral'), (W - 100) // 2 - 4, H - 142)
            cam = (1 + 0.06 * tt, 90, 220)
        elif t < 5.6:                                                             # x4 on the page... it is taken
            tt = t - 3.4
            fingers = None
            paper = 0.0
            if tt > 0.7:
                once('whisper', 'whisper', t=4.1)
                fingers = lerp(110, 150, ease((tt - 0.7) / 0.6))
            if tt > 1.4:
                once('take', 'paper', t=4.8)
                k = ease((tt - 1.4) / 0.3)
                paper = k
                fingers = 150 - k * 120
            img = self.room(t, paper=paper, fingers=fingers)
            img = crop2(img, 96, 118, 45, 80)
            if 4.8 < t < 5.1:
                img = shake(img, t, 2)
            fxd['tension'] = 0.2 if tt < 1.4 else 0.6
        else:                                                                     # the roller is empty
            lamp = 0.4 if int(t * 10) % 7 == 0 else 1.0
            img = self.room(t, paper=None, lamp=lamp, mouth='open')
            caption(layer, "IL PREND LES MOTS", 5.8, t, y=286, accent=P['red'], glitch=True)
            fxd['tension'] = 0.4
            cam = (1.1, 90, 200)
        return img, cam, layer, fxd


# ============================================================ S4 LOW ANGLE: the silhouette swallows the letters. KETER. Oops.
class E4:
    dur = 7.2

    def lowangle(self, t):
        tt = t - 1.0
        img = dither_grad(W, H, [(0, (10, 8, 16)), (0.5, (26, 18, 34)), (1, (44, 30, 40))], 10)
        d = DR(img)
        for k in range(-5, 6):                                                    # stacks converging upward
            d.line([90 + k * 40, H, 90 + k * 8, -60], fill=rgba((30, 22, 34)), width=3)
        tk = taker(t, 1.0 + 0.15 * math.sin(t * 2), look=int(math.sin(t * 0.9) * 1.2), jerky=True)
        big = tk.resize((tk.width * 3, tk.height * 3), Image.NEAREST)
        bx, by = (W - big.width) // 2, H - big.height + 6
        glow(img, 90, 120, 90, (120, 90, 160), 0.16)
        paste(img, big, bx, by)
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        for i in range(16):                                                        # words sucked toward it
            u = (tt * 0.45 + i / 16) % 1
            ang = i * 2.4 + u * 4.5
            rad = 120 * (1 - u)
            x = 90 + math.cos(ang) * rad
            y = 150 + math.sin(ang) * rad * 1.3
            ch = text_img(letters[(i * 7) % 26], PALE)
            a = np.array(ch); a[:, :, 3] = (a[:, :, 3] * math.sin(u * math.pi)).astype(np.uint8)
            paste(img, Image.fromarray(a), x, y)
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.6, 'tension': 0.2}
        cam = None
        if t < 1.0:                                                               # blackout
            img = new(W, H, rgba((8, 6, 12)))
            once('breath', 'breath', t=0.1)
            once('drip', 'drip', t=0.5)
        elif t < 4.4:                                                             # LOW ANGLE
            once('reveal', 'reveal', t=1.0)
            img = self.lowangle(t)
            if t < 1.3:
                img = shake(img, t, 2)
            fxd['tension'] = 0.9
            cam = (1 + 0.06 * (t - 1.0), 90, 160)
            if t > 2.6:
                once('keter', 'hit', t=2.6)
                caption(layer, "CLASSE : KETER", 2.6, t, y=286, accent=P['red'], box=(60, 10, 20), glitch=True)
            if 3.3 < t < 3.5:
                once('drip2', 'drip', t=3.3)
        elif t < 5.8:                                                             # his face
            img = new(W, H, rgba((14, 10, 20)))
            glow(img, 140, 110, 70, (150, 120, 200), 0.16)
            paste(img, portrait(brow='raise', blink=False, mouth='open', bubble='!'), (W - 100) // 2 - 4, H - 142)
            img = shake(img, t, 2 if t < 5.0 else 1)
            fxd['tension'] = 0.7
        else:                                                                     # oops: he just talked about it
            tt = t - 5.8
            img = dither_grad(W, H, [(0, (22, 18, 30)), (1, (50, 40, 56))], 8)
            paste(img, portrait(brow='frown', blink=auto_blink(tt, 1.6, 0.5), mouth='neutral' if tt < 0.8 else 'open'),
                  (W - 100) // 2 - 4, H - 142)
            if tt > 1.0:                                                          # a finger shadow creeps at the edge
                long_arm(img, 200, 40, lerp(190, 150, ease((tt - 1.0) / 1.5)), 120, a=150, w=3)
            caption(layer, "OUPS, J'AI PARLÉ DE LUI", 6.0, t, y=22, accent=PALE)
            cam = (1 + 0.1 * ease(tt / 3.0), 88, 220)
            fxd['tension'] = 0.3
        return img, cam, layer, fxd


# ============================================================ S5 WHITEBOARD ROOM: he draws instead. The visitor is puzzled.
STROKES = [  # (start, end, kind, args) on the whiteboard (46..136 x 84..166)
    (0.3, 0.9, 'circle', (66, 108, 6)),
    (0.9, 1.3, 'line', (66, 114, 66, 134)),
    (1.3, 1.6, 'line', (58, 120, 74, 120)),
    (1.6, 2.0, 'line', (66, 134, 60, 146)),
    (1.8, 2.1, 'line', (66, 134, 72, 146)),
    (2.1, 2.6, 'circle', (104, 104, 14)),
    (2.6, 3.0, 'heart', (98, 98)),
]


class E5:
    dur = 7.4

    def __init__(self):
        bg = new(W, H, rgba((150, 160, 180)))
        d = DR(bg)
        d.rectangle([0, 0, W, 30], fill=rgba((120, 130, 150)))
        d.rectangle([0, 236, W, H], fill=rgba((196, 196, 204)))                  # tiled floor
        for x in range(0, W, 16):
            for y in range(236, H, 16):
                if ((x // 16) + (y // 16)) % 2:
                    d.rectangle([x, y, x + 15, y + 15], fill=rgba((176, 178, 190)))
        d.line([0, 236, W, 236], fill=rgba((90, 94, 110)))
        d.rectangle([42, 80, 140, 170], fill=rgba((130, 134, 150)))               # whiteboard
        d.rectangle([46, 84, 136, 166], fill=rgba((246, 248, 250)))
        d.rectangle([48, 170, 134, 174], fill=rgba((110, 114, 130)))
        for i, c in enumerate([(220, 60, 70), (60, 110, 220), (40, 40, 50)]):
            d.rectangle([60 + i * 10, 167, 66 + i * 10, 169], fill=rgba(c))
        d.rectangle([150, 120, 180, 236], fill=rgba((16, 14, 22)))                # dark doorway on the right
        d.rectangle([148, 118, 150, 236], fill=rgba((100, 104, 120)))
        d.rectangle([20, 40, 160, 44], fill=rgba((230, 230, 220)))                # ceiling light
        self.bg = outline(bg)

    def board(self, img, t):
        d = DR(img)
        col = rgba((40, 40, 60))
        for i, (a, b, kind, ar) in enumerate(STROKES):
            if t < a:
                continue
            k = clamp((t - a) / (b - a))
            if k < 1:
                once(('marker', i), 'paper', t=a)
            if kind == 'circle':
                x, y, r = ar
                pts = [(x + math.cos(u / 20 * k * 2 * math.pi) * r, y + math.sin(u / 20 * k * 2 * math.pi) * r) for u in range(21)]
                d.line(pts, fill=rgba((60, 110, 220)) if r > 10 else col, width=1)
            elif kind == 'line':
                x0, y0, x1, y1 = ar
                d.line([x0, y0, lerp(x0, x1, k), lerp(y0, y1, k)], fill=col)
            elif kind == 'heart' and k > 0.3:
                heart(d, ar[0] + 4, ar[1] + 2, int(255 * k), (220, 60, 80))
                heart(d, ar[0] + 8, ar[1] + 6, int(255 * k), (220, 60, 80))
        if t > 2.2:                                                                # speech bubble tail
            d.line([92, 114, 80, 120], fill=rgba((60, 110, 220)))

    def scene(self, t, front='point', mouth='smile', peek=0.0):
        img = self.bg.copy()
        d = DR(img)
        d.polygon([(20, 44), (160, 44), (186, 236), (-6, 236)], fill=(255, 240, 200, 20))
        self.board(img, t)
        if peek > 0:                                                               # it peeks from the doorway
            tilt = int(round(math.sin(t * 2.2) * 1.5))
            hx = 172 - 12 * peek
            d.ellipse([hx - 5, 140 + tilt, hx + 5, 158 + tilt], fill=rgba(INK))
            d.point([(hx - 2, 147 + tilt), (hx + 2, 147 + tilt)], fill=rgba(PALE))
            for i in range(3):
                d.line([150, 176 + i * 4, 150 - 5 * peek, 178 + i * 5], fill=rgba(INK))
            if peek > 0.8:
                q = text_img("?", PALE, shadow=(16, 14, 22))
                paste(img, q, hx - 3, 124 + math.sin(t * 3) * 2)
        spr, _ = doctor(front=front, prop='pen' if front == 'point' else None, mouth=mouth, blink=auto_blink(t, 2.6))
        ground_shadow(img, 38, 236, 18, light_x=90)
        paste(img, spr, 20, 236 - 64)
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.3, 'tension': 0.0}
        cam = None
        if t < 3.2:
            img = self.scene(t, front='point' if int(t * 4) % 2 else 'down')
            cam = (1 + 0.12 * ease(t / 3.2), 80, 170)
            caption(layer, "ICI, ON DESSINE", 0.5, t, y=22, accent=(60, 110, 220))
        elif t < 4.6:                                                              # x2 on the drawing
            img = crop2(self.scene(t), 46, 56, 90, 160)
            d = DR(img)
            for i in range(4):
                x, y, al = bell_float(t - 3.2, i, 4, 100 + i * 10, 200, rise=60, sway=6)
                heart(d, x, y, al)
        elif t < 6.6:                                                              # the visitor is puzzled
            pk = ease((t - 4.6) / 0.5) * (1 - ease((t - 6.1) / 0.3))
            once('peek', 'whisper', t=4.6)
            if t > 6.1:
                once('gone', 'scurry', t=6.1)
            img = self.scene(t, front='down', mouth='neutral', peek=pk)
            fxd['tension'] = 0.15 * pk
            caption(layer, "LES IMAGES : AUCUN EFFET", 4.8, t, y=286, accent=(60, 110, 220))
        else:
            img = self.scene(t, front='thumb', mouth='smile')
            d = DR(img)
            for i in range(5):
                x, y, al = bell_float(t - 6.6, i, 5, 40 + i * 5, 170, rise=60, sway=6)
                heart(d, x, y, al)
            once('chime', 'chime', t=6.6)
            caption(layer, "ÇA MARCHE !", 6.8, t, y=22, accent=(60, 110, 220))
        return img, cam, layer, fxd


# ============================================================ S6 TEST MONITORS: test A, an empty chair. Push-in on his face.
class E6:
    dur = 7.0

    def feed(self, img, box, t, kind, gone=False, noise=False):
        x0, y0, x1, y1 = box
        d = DR(img)
        d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill=rgba((44, 48, 58)))
        d.rectangle([x0, y0, x1, y1], fill=rgba((16, 34, 26)))
        if noise:
            r = rng(int(t * 30))
            for k in range(500):
                d.point((x0 + r.randrange(x1 - x0), y0 + r.randrange(y1 - y0)), fill=rgba((120, 200, 150)))
        else:
            g = rgba((60, 120, 90))
            d.line([x0, y1 - 26, x1, y1 - 26], fill=g)
            d.rectangle([x0 + 70, y1 - 52, x0 + 120, y1 - 46], fill=g)               # desk
            d.line([x0 + 74, y1 - 46, x0 + 74, y1 - 26], fill=g)
            d.line([x0 + 116, y1 - 46, x0 + 116, y1 - 26], fill=g)
            cw = abs(math.cos(t * 1.8)) * 8 + 2 if gone else 8                         # chair (spinning when empty)
            d.rectangle([x0 + 52 - cw / 2, y1 - 60, x0 + 52 + cw / 2, y1 - 40], fill=g)
            d.line([x0 + 52, y1 - 40, x0 + 52, y1 - 26], fill=g)
            if not gone:
                c = rgba(GREEN)
                d.ellipse([x0 + 50, y1 - 76, x0 + 60, y1 - 66], fill=c)
                d.rectangle([x0 + 50, y1 - 66, x0 + 60, y1 - 44], fill=c)
                hb = int(t * 8) % 2 if kind == 'A' else int(math.sin(t * 5) * 3)
                d.line([x0 + 60, y1 - 60, x0 + 76, y1 - 54 - hb], fill=c, width=2)
            if kind == 'A':
                d.rectangle([x0 + 80, y1 - 58, x0 + 96, y1 - 52], fill=g)            # sheet of text
            else:
                d.ellipse([x0 + 84, y1 - 62, x0 + 96, y1 - 52], outline=g)          # a drawing
            stamp = f"00:{int(t * 7 + 12) % 60:02d}:{int(t * 30) % 30:02d}"
            img.alpha_composite(text_img(stamp, (150, 220, 180)), (x1 - 52, y0 + 3))
        img.alpha_composite(text_img("TEST " + kind, (150, 220, 180)), (x0 + 3, y0 + 3))
        if int(t * 2) % 2:
            d.rectangle([x0 + 44, y0 + 5, x0 + 46, y0 + 7], fill=rgba((255, 70, 70)))
        crt(img, (x0, y0, x1, y1), t, 1 if kind == 'A' else 2)

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.55, 'tension': 0.25}
        cam = None
        if t < 4.4:
            once('crt', 'crt', t=0.0)
            img = new(W, H, rgba((12, 16, 20)))
            noise = 1.6 < t < 2.2
            if t >= 1.6:
                once('static', 'static', t=1.6)
            if t >= 2.2:
                once('static2', 'static', t=2.2)
            self.feed(img, (14, 40, 166, 150), t, 'A', gone=t >= 2.2, noise=noise)
            self.feed(img, (14, 180, 166, 290), t, 'B')
            img = magnetic(img, t)
            if t > 2.6:
                caption(layer, "TEST A : CHAISE VIDE", 2.6, t, y=12, accent=P['red'], glitch=True)
            if t > 3.4:
                caption(layer, "TEST B : RIEN", 3.4, t, y=300, accent=GREEN)
            fxd['tension'] = 0.5 if 1.6 < t < 3.0 else 0.25
        else:                                                                       # slow push-in on his face
            tt = t - 4.4
            img = new(W, H, rgba((14, 22, 20)))
            glow(img, 90, 120, 120, (90, 200, 150), 0.10 + 0.02 * math.sin(t * 17))
            for k in range(0, H, 3):
                DR(img).line([0, k, W, k], fill=(0, 0, 0, 30))
            paste(img, portrait(brow='frown', blink=auto_blink(tt, 2.6, 0.8), mouth='neutral',
                                glint=((tt - 1.6) / 0.6) if 1.6 < tt < 2.2 else -1.0), (W - 100) // 2 - 4, H - 142)
            cam = (1 + 0.3 * ease(tt / 5.0), 88, 220)
            fxd['tension'] = 0.35
        return img, cam, layer, fxd


# ============================================================ S7 CLIFFHANGER: he writes his report... the window goes dark
class E7:
    dur = 8.0

    def __init__(self):
        sky = dither_grad(W, H, [(0, (26, 34, 64)), (0.5, (90, 90, 130)), (0.8, (190, 150, 160)), (1, (220, 190, 180))], 12)
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        bd.rectangle([0, 250, W, H], fill=rgba((54, 58, 72)))
        for y in range(254, H, 9):
            bd.line([0, y, W, y], fill=rgba((62, 66, 82)))
        bd.rectangle([108, 100, W, 250], fill=rgba((74, 80, 96)))
        for y in range(106, 250, 22):
            bd.line([108, y, W, y], fill=rgba((62, 68, 84)))
        bd.rectangle([126, 150, 160, 190], fill=rgba((40, 40, 50)))
        bd.rectangle([104, 96, W, 100], fill=rgba((56, 60, 74)))
        for x in range(0, 100, 16):                                                 # railing on the left
            bd.rectangle([x, 226, x + 2, 250], fill=rgba((70, 74, 90)))
        bd.line([0, 228, 100, 228], fill=rgba((70, 74, 90)))
        self.fg = outline(b)

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.45, 'tension': 0.0}
        if t >= 7.4:                                                                # cut to black, « À SUIVRE... »
            once('cutblack', 'thud', t=7.4)
            typewriter(layer, "À SUIVRE...", 7.9, t, y=140)
            if t > 9.6:
                for i, s in enumerate(("SCP-2521 : LURKD", "SCP WIKI - CC BY-SA 3.0")):
                    c = text_img(s, (150, 144, 160))
                    paste(layer, c, (W - c.width) // 2, 286 + 12 * i)
            return new(W, H, rgba((10, 8, 14))), None, layer, fxd
        img = self.sky.copy()
        img.alpha_composite(self.fg)
        d = DR(img)
        lit = t < 4.8
        if lit:
            d.rectangle([129, 153, 157, 187], fill=rgba(AMBER))
            d.line([143, 153, 143, 187], fill=rgba((90, 70, 50)))
            glow(img, 143, 170, 24, AMBER, 0.14)
            d.polygon([(129, 250), (157, 250), (170, 280), (116, 280)], fill=(255, 200, 120, 30))
        else:
            once('off', 'switch', t=4.8)
            d.rectangle([129, 153, 157, 187], fill=rgba((20, 18, 26)))
            fxd['tension'] = 0.4
        if t < 3.0:                                                                 # walk away to the left
            x = lerp(84, 24, t / 3.0)
            spr = doctor(phase=(-x / 26.0) % 1, prop='bag')[0].transpose(FLIP)
        elif t < 6.0:
            x = 24
            spr, _ = doctor(front='clip', mouth='smile' if t < 4.8 else 'neutral', blink=auto_blink(t, 2.2),
                            bob=1 if 3.0 < t < 3.15 else 0)
            if t < 4.6:
                spr = spr.transpose(FLIP)
            if 3.4 < t < 4.6:
                once(('key', int(t * 6)), 'key')                                    # he writes his report...
        else:
            x = 24
            spr, _ = doctor(front='down', mouth='open', blink=False, bob=1 if 6.0 < t < 6.15 else 0)
        ground_shadow(img, x + 18, 252, 18, light_x=143 if lit else 60)
        paste(img, spr, x, 252 - 64)
        if t > 5.2:                                                                 # a long arm shadow on the ground
            k = ease((t - 5.2) / 1.8)
            long_arm(img, 160, 252, lerp(150, 52, k), lerp(264, 256, k), a=210, w=5)
            once('whisper', 'whisper', t=5.2)
            fxd['tension'] = 0.5 + 0.3 * k
        rain(img, t, 77, dens=0.5, ground=252)
        if 3.0 < t < 4.6:                                                           # cut-in x3 on his clipboard
            img = crop2(img, 6, 156, 54, 96)
            caption(layer, "RAPPORT : SCP-25...", 3.2, t, y=286, accent=AMBER)
        else:
            caption(layer, "FIN DE CONSULTATION", 0.4, t, y=22, accent=AMBER)
        if t > 6.9:
            img = shake(img, t, 1)
        return img, None, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

# transition at the end of each scene (len(SCENES) - 1): cross, wipe, door, black, flash
TRANSITIONS = [("door", 0.8), ("cross", 0.6), ("black", 0.8), ("flash", 0.3), ("wipe", 0.5), ("cross", 0.7)]

SOUND = {
    "surface": ["stone", "wood", "wood", "wood", "tile", "tile", "stone"],
    "ambience": ["rain", "hum", "hum", "muffled", "hum", "hum", "rain"],
    "music": [(0, 0.4, "curious"), (2, 2.2, "silence"), (4, 0.3, "box"), (5, 0.4, "dark"), (6, 7.4, "cut")],
    "root": 2,
}

META = {
    "title": "Dr Pixel - Épisode 22 : Les archives sans mots (SCP-2521)",
    "file": "DrPixel-EP022-SCP-2521.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et SCP-2521, à ne pas écrire",
    "caption": ("Le SCP qu'on n'a pas le droit d'écrire ni de raconter... seulement de dessiner ✏️🚫 "
                "Tu oserais écrire son numéro en commentaire, toi ? "
                "#scp #scpfoundation #scp2521 #pixelart #animation "
                "· SCP-2521 par LurkD, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, le docteur Pixel arrive aux archives de la Fondation, sous la pluie. Sur la porte, une règle très étrange. Ici, il est interdit d'écrire."},
    {"text": "Car ces étagères cachent le dossier de SCP-2521. Et dans ce dossier, il n'y a aucun mot. Seulement des dessins.",
     "say": "Car ces étagères cachent le dossier de S.C.P. deux cinq deux un. Et dans ce dossier, il n'y a aucun mot. Seulement des dessins."},
    {"text": "La raison est simple. Dès que quelqu'un écrit ou parle de lui, il arrive. Et il emporte les mots avec lui."},
    {"text": "Une silhouette noire aux bras interminables, classée Keter, et jamais confinée. Oups. Je crois que je viens d'en parler."},
    {"text": "Alors le docteur fait comme tout le monde ici. Il range son stylo, et il dessine. Les images, elles, ne l'intéressent pas."},
    {"text": "Lors d'un essai, quelqu'un a écrit à son sujet. Il ne restait qu'une chaise vide. Avec des dessins, il ne s'est rien passé."},
    {"text": "Et toi, si tu veux en parler en commentaire, fais juste un dessin. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
