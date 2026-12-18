"""Dr Pixel - Épisode 21 : « Ce qui dort sous le golfe » (SCP-3000). FORMAT v3 « horreur rétro ».
Structure calquée sur ep020 (modèle validé). Décors nouveaux : pont du sous-marin au crépuscule, coursive
rouge, salle sonar, baie d'observation, cabine, labo du Y-909, pont de nuit.
SCP-3000 by A Random Day, djkaktus and Joreth, SCP Wiki, CC BY-SA 3.0."""
import math
from PIL import Image, ImageDraw
from lib import *
from chars import portrait
import fx
from fx import (doctor, caption, typewriter, ev, once, auto_blink, ground_shadow, heart, bell_float,
                crop2, shake, crt, magnetic)

FORMAT = "v3"

SKIN = (78, 86, 62)
SKIN_D = (46, 52, 40)
SKIN_L = (122, 128, 92)
SPOT = (30, 34, 26)
EYE = (236, 228, 170)
GREY = (132, 136, 144)
GREY_D = (92, 96, 104)
SUB = (66, 74, 86)
SUB_D = (44, 50, 60)
SUB_L = (100, 108, 122)
AMBER = (255, 184, 96)
SONAR = (100, 255, 170)
RED_L = (255, 74, 62)
DEEP = (8, 18, 36)


# ============================================================ the creature (shown in pieces, never whole)
def _spots(img, seed, n, col=SPOT):
    a = np.array(img)
    r = rng(seed)
    hh, ww = a.shape[:2]
    for _ in range(n):
        x, y = r.randrange(ww - 2), r.randrange(hh - 2)
        if a[y, x, 3] and a[y + 1, x + 1, 3]:
            a[y:y + 2, x:x + 2, :3] = col if r.random() < 0.7 else (r.choice([(60, 66, 48), (36, 40, 30)]))
    return Image.fromarray(a)


def make_head():
    """Giant moray-like head, side view facing left. 130x76, eye socket at (36, 26)."""
    img = new(130, 76)
    d = ImageDraw.Draw(img)
    d.rectangle([76, 4, 129, 71], fill=rgba(SKIN))
    d.ellipse([10, 6, 104, 70], fill=rgba(SKIN))
    d.polygon([(2, 40), (14, 22), (40, 10), (40, 62), (12, 56)], fill=rgba(SKIN))
    d.polygon([(4, 45), (60, 52), (104, 62), (129, 64), (129, 71), (60, 66), (14, 57)], fill=rgba(SKIN_L))
    d.ellipse([86, 40, 94, 47], fill=rgba(SPOT))                       # gill opening
    d.line([4, 32, 1, 28], fill=rgba(SKIN), width=2)                    # nostril tube
    img = _spots(img, 3000, 260)
    d = ImageDraw.Draw(img)
    d.line([(4, 44), (30, 46), (58, 50)], fill=rgba((18, 14, 12)), width=2)   # closed mouth
    for x in range(10, 52, 7):
        d.point((x, int(45 + (x - 4) * 0.12)), fill=rgba((210, 204, 180)))
    d.ellipse([28, 18, 44, 34], fill=rgba(SKIN_D))                      # eye socket
    return outline(img, rgba((10, 12, 10)))


HEAD = None


def head(open_k=1.0, pupil=0.0, glowing=True):
    global HEAD
    if HEAD is None:
        HEAD = make_head()
    img = HEAD.copy()
    d = ImageDraw.Draw(img)
    cx, cy = 36, 26
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=rgba(EYE))
    px = cx + int(round(pupil * 3))
    d.rectangle([px - 1, cy - 5, px, cy + 5], fill=rgba((20, 14, 10)))
    d.point((cx + 3, cy - 3), fill=rgba((255, 255, 240)))
    lid = int(round((1 - open_k) * 13))
    if lid > 0:
        d.rectangle([cx - 7, cy - 7, cx + 7, cy - 7 + lid], fill=rgba(SKIN_D))
        d.line([cx - 7, cy - 7 + lid, cx + 7, cy - 7 + lid], fill=rgba((16, 16, 12)))
    return img


def body_strip():
    """A long section of its body (10 m thick): dorsal fin, mottled skin, shading."""
    img = new(720, 74)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 10, 719, 73], fill=rgba(SKIN))
    for x in range(0, 720, 2):
        y = 4 + int(3 * math.sin(x * 0.05))
        d.line([x, y, x, 12], fill=rgba((96, 102, 72)))
    d.rectangle([0, 12, 719, 18], fill=rgba(SKIN_L))
    d.rectangle([0, 60, 719, 73], fill=rgba(SKIN_D))
    img = _spots(img, 909, 1600)
    return outline(img, rgba((10, 12, 10)))


def lanternfish(blink=False):
    """A tiny bioluminescent fish (the cute neighbour). Faces right, 15x10."""
    img = new(15, 10)
    d = ImageDraw.Draw(img)
    d.polygon([(0, 1), (4, 5), (0, 9)], fill=rgba((60, 80, 130)))
    d.ellipse([2, 2, 13, 8], fill=rgba((76, 98, 150)))
    d.ellipse([3, 6, 12, 8], fill=rgba((120, 140, 190)))
    if blink:
        d.line([9, 4, 11, 4], fill=rgba((20, 20, 30)))
    else:
        d.rectangle([9, 3, 11, 5], fill=rgba((240, 240, 250)))
        d.point((10, 4), fill=rgba((20, 20, 30)))
    img = outline(img, rgba((16, 20, 40)))
    ImageDraw.Draw(img).point([(5, 8), (7, 8), (9, 8)], fill=rgba((140, 240, 255)))
    return img


def motes(img, t, seed, n=40, area=(0, 0, W, H), vy=-5.0, col=(130, 160, 180)):
    """Marine snow in three parallax layers (vy < 0: rises, as when diving)."""
    d = DR(img)
    x0, y0, x1, y1 = area
    r = rng(seed)
    for (k, sp, a) in ((n, 0.5, 90), (n // 2, 1.0, 160), (n // 5, 1.8, 230)):
        for i in range(k):
            fx_, fy, s = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0.7, 1.3)
            y = y0 + (fy - y0 + t * vy * sp * s * 3) % (y1 - y0)
            x = x0 + (fx_ - x0 + math.sin(t * 0.8 * s + i) * 2 * sp) % (x1 - x0)
            if sp > 1.5:
                d.rectangle([x, y, x + 1, y + 1], fill=rgba(col, a))
            else:
                d.point((x, y), fill=rgba(col, a))


def wobble(img, t, amp):
    """Headache: rows bend in a slow wave."""
    if amp <= 0:
        return img
    a = np.array(img)
    for y in range(0, a.shape[0]):
        s = int(round(amp * math.sin(y * 0.07 + t * 5.0)))
        if s:
            a[y] = np.roll(a[y], s, axis=0)
    return Image.fromarray(a)


def dark_doc(spr, k=0.6, col=(10, 20, 40)):
    a = np.array(spr).astype(np.float32)
    a[:, :, :3] = a[:, :, :3] * (1 - k) + np.array(col) * k
    return Image.fromarray(a.astype(np.uint8))


# ============================================================ the submarine seen from outside (S1 and S7)
def sub_layer(night=False):
    b = new(W, H)
    d = ImageDraw.Draw(b)
    k = 0.45 if night else 0.0
    hull, hd, hl = mix(SUB, (14, 20, 40), k), mix(SUB_D, (8, 12, 26), k), mix(SUB_L, (40, 50, 80), k)
    d.ellipse([-70, 228, 250, 276], fill=rgba(hull))
    d.rectangle([-10, 234, 190, 238], fill=rgba(hl))
    d.line([-10, 238, 190, 238], fill=rgba(hd))
    for x in range(-6, 190, 9):
        d.point((x, 236), fill=rgba(hd))
    d.polygon([(118, 236), (123, 196), (149, 196), (154, 236)], fill=rgba(hull))
    d.polygon([(118, 236), (123, 196), (128, 196), (124, 236)], fill=rgba(hd))
    d.rectangle([122, 194, 150, 197], fill=rgba(hl))
    d.rectangle([110, 204, 162, 207], fill=rgba(hull))                 # dive planes
    b.alpha_composite(text_img("SCPF", mix((210, 214, 220), (60, 70, 100), k)), (124, 212))
    for x in range(0, 112, 12):                                         # railing
        d.line([x, 228, x, 234], fill=rgba(hd))
    d.line([0, 229, 110, 229], fill=rgba(hd))
    d.ellipse([70, 233, 86, 238], fill=rgba((16, 16, 22)))              # hatch opening
    d.rectangle([134, 189, 138, 194], fill=rgba(hd))                    # deck lamp
    return outline(b)


def sea_front(img, t, col, alpha=235, y0=246):
    d = DR(img)
    pts = [(x, y0 + 1.6 * math.sin(x * 0.15 + t * 2.2)) for x in range(-4, W + 8, 4)] + [(W + 8, H), (-4, H)]
    d.polygon(pts, fill=rgba(col, alpha))
    r = rng(5)
    for i in range(26):
        x = (r.uniform(0, W) + t * r.uniform(-4, 4)) % W
        y = r.uniform(y0 + 4, H)
        if math.sin(t * 3 + i) > 0:
            d.line([x, y, x + r.randint(3, 8), y], fill=rgba(mix(col, (255, 255, 255), 0.3), 140))


def hatch(img, k):
    d = DR(img)
    if k <= 0:
        d.ellipse([69, 232, 87, 237], fill=rgba(SUB_L))
        d.line([74, 234, 82, 234], fill=rgba(SUB_D))
    else:
        h = int(14 * k)
        d.rectangle([66, 236 - h, 69, 236], fill=rgba(SUB_L))
        d.rectangle([66, 236 - h, 69, 236 - h + 1], fill=rgba(SUB_D))


# ============================================================ S1 DUSK ON THE BAY OF BENGAL: wide shot, buoy cut-in, the hatch
class E1:
    dur = 9.0

    def __init__(self):
        sky = dither_grad(W, 204, [(0, (36, 28, 70)), (0.45, (140, 66, 96)), (0.82, (246, 134, 82)), (1, (255, 196, 122))], 12)
        img = new(W, H)
        img.alpha_composite(sky)
        sea = dither_grad(W, H - 200, [(0, (120, 70, 96)), (0.25, (60, 48, 90)), (1, (12, 22, 44))], 10)
        img.alpha_composite(sea, (0, 200))
        d = DR(img)
        d.ellipse([28, 186, 56, 214], fill=rgba((255, 214, 140)))
        img.alpha_composite(sea.crop((0, 0, 60, 20)), (0, 200))
        self.bg = img
        self.sub = sub_layer()
        self.strip = body_strip()

    def buoy(self, img, t, x, y):
        bob = math.sin(t * 1.7 + x) * 1.2
        d = DR(img)
        y += bob
        d.rectangle([x, y, x + 10, y + 16], fill=rgba((230, 70, 50)))
        d.rectangle([x, y + 5, x + 10, y + 9], fill=rgba((250, 240, 220)))
        d.line([x + 2, y, x + 5, y - 8], fill=rgba((40, 40, 50)))
        d.line([x + 8, y, x + 5, y - 8], fill=rgba((40, 40, 50)))
        d.rectangle([x - 4, y + 2, x - 1, y + 6], fill=rgba((255, 210, 40)))
        on = int(t * 1.5 + x) % 2 == 0
        d.rectangle([x + 4, y - 10, x + 6, y - 8], fill=rgba(RED_L if on else (90, 30, 30)))
        if on:
            glow(img, x + 5, y - 9, 9, RED_L, 0.25)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        r = rng(21)
        for i in range(22):                                    # sun path on the water
            x, y = 42 + r.uniform(-14, 14) * (1 + (r.uniform(0, 1))), r.uniform(204, 240)
            if math.sin(t * 4 + i * 1.9) > -0.1:
                d.line([x, y, x + r.randint(2, 6), y], fill=rgba((255, 210, 150), 180))
        d.polygon([(132, 199), (172, 199), (168, 203), (136, 203)], fill=rgba((40, 30, 56)))   # patrol ship
        d.rectangle([148, 191, 154, 199], fill=rgba((40, 30, 56)))
        if int(t * 2) % 2:
            d.point((151, 189), fill=rgba(RED_L))
        for (sx, sy, sp) in ((20, 70, 6), (60, 96, 9)):        # gulls
            x = (sx + t * sp) % (W + 20) - 10
            k = int(t * 5 + sx) % 2
            d.line([x - 3, sy + k, x, sy + 1, x + 3, sy + k], fill=rgba((40, 30, 50)))
        # a long shape glides under the surface (only during the cut-in)
        self.buoy(img, t, 150, 218)
        self.buoy(img, t, 8, 226)
        img.alpha_composite(self.sub)
        glow(img, 136, 192, 10 + math.sin(t * 6), AMBER, 0.22)
        k = ease((t - 5.8) / 0.4) * (1 - ease((t - 8.2) / 0.3))
        if t >= 5.8:
            once('hatch_open', 'creak', t=5.8)
        if t >= 8.2:
            once('hatch_close', 'clank', t=8.2)
        hatch(img, k)
        # doctor: walk in, stop and point at the buoy, walk to the hatch, climb down
        dy = 0
        if t < 2.4:
            x = lerp(-34, 40, t / 2.4)
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        elif t < 4.6:
            x = 40
            pt = 2.8 < t < 4.4
            spr, _ = doctor(front='point' if pt else 'down', prop=None if pt else 'bag', mouth='open' if pt else 'neutral',
                            blink=auto_blink(t, 2.0), bob=1 if 2.4 < t < 2.55 else 0)
        elif t < 5.6:
            x = lerp(40, 59, (t - 4.6) / 1.0)
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        else:
            x = 59
            dy = 66 * ease((t - 6.4) / 1.4)
            spr, _ = doctor(front='down', prop='bag', mouth='smile' if t < 6.4 else 'neutral', blink=auto_blink(t, 2.6),
                            bob=1 if 5.6 < t < 5.75 else 0)
            if 6.0 < t < 6.3:
                once('step_in', 'step', 'tile', t=6.1)
        if dy < 66:
            if dy < 1:
                ground_shadow(img, x + 18, 236, 18, light_x=40)
            lay = new(W, H)
            paste(lay, spr, x, 236 - 64 + dy)
            img.alpha_composite(lay.crop((0, 0, W, 237)))
        sea_front(img, t, (40, 40, 76))
        if 2.8 < t < 4.4:                                      # a long shape glides under the surface
            sx = lerp(200, -560, (t - 2.8) / 1.6)
            sh = fx.silhouette(self.strip, (10, 14, 30), 150).resize((720, 24), Image.NEAREST)
            paste(img, sh, sx, 262)
            once('under', 'whisper', t=2.9)
        layer = new(W, H)
        cut = 2.8 < t < 4.4
        if cut:                                                # cut-in x3 on the buoy and what passes under it
            img = crop2(img, 122, 186, 60, 107)
            caption(layer, "ZONE INTERDITE - 300 KM", 2.9, t, y=286, accent=RED_L)
        else:
            if t < 2.6:
                ti = text_img("DR PIXEL", (244, 242, 236), shadow=(22, 18, 36), scale=3)
                ty = int(lerp(-40, 54, ease_out(t / 0.6)) - ease((t - 2.0) / 0.6) * 130)
                paste(layer, ti, (W - ti.width) // 2, ty)
                if t > 0.6:
                    st = text_img("ÉPISODE 21", AMBER, shadow=(22, 18, 36))
                    paste(layer, st, (W - st.width) // 2, ty + 44)
            caption(layer, "GOLFE DU BENGALE", 4.6, t, y=22, accent=AMBER)
        img = iris(img, t, 0.6, opening=True)
        z = 1 + 0.25 * ease((t - 6.0) / 2.6) if not cut else 1
        return img, (z, 78, 226), layer, {'vignette': 0.35}


# ============================================================ S2 THE CORRIDOR: red light, parallax, depth gauge, a porthole, a creak
class E2:
    dur = 7.6
    WW = 480

    def __init__(self):
        WW = self.WW
        bg = new(WW, H, rgba((58, 62, 70)))
        d = DR(bg)
        d.rectangle([0, 0, WW, 64], fill=rgba((40, 42, 50)))
        for x in range(0, WW, 40):                             # hull ribs
            d.rectangle([x, 64, x + 6, 248], fill=rgba((48, 52, 60)))
            d.line([x + 6, 64, x + 6, 248], fill=rgba((34, 36, 42)))
        for y in (70, 76, 82):                                 # ceiling pipes
            d.rectangle([0, y, WW, y + 3], fill=rgba((96, 84, 70) if y == 76 else (78, 86, 96)))
        d.rectangle([0, 230, WW, 233], fill=rgba((120, 60, 50)))
        for x in range(0, WW, 60):
            d.ellipse([x + 20, 224, x + 32, 236], outline=rgba((170, 50, 44)), width=2)   # valve wheels
            d.line([x + 26, 224, x + 26, 236], fill=rgba((170, 50, 44)))
            d.line([x + 20, 230, x + 32, 230], fill=rgba((170, 50, 44)))
        d.rectangle([0, 248, WW, H], fill=rgba((40, 42, 46)))
        for x in range(0, WW, 6):
            d.line([x, 248, x, H], fill=rgba((30, 32, 36)))
        for y in range(252, H, 6):
            d.line([0, y, WW, y], fill=rgba((52, 54, 60)))
        d.line([0, 248, WW, 248], fill=rgba((20, 20, 26)))
        self.portholes = [(90, 150), (250, 150), (410, 150)]
        for (px, py) in self.portholes:
            d.ellipse([px - 15, py - 15, px + 15, py + 15], fill=rgba((150, 118, 60)))
            d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=rgba(DEEP))
            for a in range(0, 360, 45):
                d.point((px + 13.5 * math.cos(math.radians(a)), py + 13.5 * math.sin(math.radians(a))), fill=rgba((90, 70, 40)))
        d.rectangle([168, 130, 212, 160], fill=rgba((30, 30, 34)))          # depth panel
        d.rectangle([171, 133, 209, 145], fill=rgba((40, 20, 10)))
        d.ellipse([176, 146, 190, 160], fill=rgba((220, 214, 190)))
        self.bg = outline(bg)
        self.lamps = [30 + i * 64 for i in range(8)]

    def corridor(self, t, dx, stop=False, look_up=False, flick=False):
        world = self.bg.copy()
        d = DR(world)
        for i, (px, py) in enumerate(self.portholes):
            motes(world, t, 40 + i, n=8, area=(px - 11, py - 11, px + 11, py + 11), vy=-4, col=(90, 130, 170))
        depth = int(min(700, 412 + t * 60))
        world.alpha_composite(text_img(f"{depth:04d}M", AMBER), (173, 133))
        a = -2.4 + (depth - 400) / 300 * 2.0
        d.line([183, 153, 183 + 5 * math.cos(a), 153 + 5 * math.sin(a)], fill=rgba((180, 30, 30)))
        for i, lx in enumerate(self.lamps):                  # caged red lamps, slow pulse
            on = not (flick and (i + int(t * 10)) % 3 == 0)
            pulse = 0.6 + 0.4 * math.sin(t * 2.4 + i)
            d.rectangle([lx, 88, lx + 8, 94], fill=rgba(mix((90, 30, 30), RED_L, pulse) if on else (50, 20, 20)))
            d.line([lx + 2, 88, lx + 2, 94], fill=rgba((30, 20, 20)))
            d.line([lx + 6, 88, lx + 6, 94], fill=rgba((30, 20, 20)))
            if on:
                d.polygon([(lx, 94), (lx + 8, 94), (lx + 30, 248), (lx - 22, 248)], fill=(255, 60, 50, int(22 * pulse)))
        if stop:
            spr, _ = doctor(front='down', prop='bag', mouth='open' if look_up else 'neutral', blink=auto_blink(t, 2.4))
        else:
            spr, _ = doctor(phase=(dx / 26.0) % 1, prop='bag')
        ground_shadow(world, dx + 18, 248, 18)
        paste(world, spr, dx, 248 - 64)
        if look_up:
            for k in range(3):                               # drips from a leaking seam
                u = (t * 0.9 + k / 3) % 1
                d.rectangle([dx + 30, 86 + u * 160, dx + 30, 88 + u * 160], fill=rgba((140, 180, 220)))
        camx = clamp(dx + 18 - W / 2, 0, self.WW - W)
        img = world.crop((int(camx), 0, int(camx) + W, H))
        dl = DR(img)
        for k in range(4):                                   # foreground pipes: parallax x1.7
            px = (k * 140 - camx * 1.7) % 560 - 60
            dl.rectangle([px, 0, px + 12, H], fill=rgba((26, 24, 28)))
            dl.rectangle([px + 2, 0, px + 3, H], fill=rgba((60, 40, 40)))
            dl.rectangle([px - 2, 120, px + 14, 126], fill=rgba((34, 30, 34)))
        img.alpha_composite(new(W, H, (120, 10, 10, 40)))
        return img

    def gauge(self, t):
        img = dither_grad(W, H, [(0, (50, 54, 62)), (1, (30, 32, 38))], 8)
        d = DR(img)
        for (x, y) in ((14, 70), (166, 70), (14, 250), (166, 250)):
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=rgba((90, 96, 110)))
        p = new(46, 34)
        pd = ImageDraw.Draw(p)
        pd.rectangle([0, 0, 45, 33], fill=rgba((26, 26, 30)))
        pd.rectangle([2, 2, 43, 14], fill=rgba((40, 18, 8)))
        depth = int(lerp(560, 700, ease((t - 2.8) / 1.0)))
        p.alpha_composite(text_img(f"{depth:04d}M", AMBER), (5, 2))
        pd.ellipse([4, 17, 18, 31], fill=rgba((220, 214, 190)))
        a = -2.4 + (depth - 400) / 300 * 2.0
        pd.line([11, 24, 11 + 6 * math.cos(a), 24 + 6 * math.sin(a)], fill=rgba((180, 30, 30)))
        p.alpha_composite(text_img("PROF", (200, 190, 160)), (21, 19))
        p = outline(p).resize((48 * 3, 36 * 3), Image.NEAREST) if False else outline(p).resize((144, 108), Image.NEAREST)
        paste(img, p, 18, 100)
        glow(img, 90, 120, 50, AMBER, 0.08)
        if int(t * 4) % 2:
            d.rectangle([150, 104, 156, 110], fill=rgba(RED_L))
        return img

    def porthole(self, t):
        tt = t - 4.2
        img = new(W, H, rgba((40, 34, 30)))
        d = DR(img)
        d.ellipse([10, 80, 170, 240], fill=rgba((150, 118, 60)))
        inner = dither_grad(W, H, [(0, (10, 30, 56)), (1, (4, 10, 24))], 8)
        motes(inner, t, 77, n=40, vy=-6, col=(110, 150, 190))
        if tt < 0.8:
            fxp = lerp(200, 82, ease_out(tt / 0.8))
        elif tt < 1.4:
            fxp = 82
        else:
            fxp = lerp(82, -60, ease((tt - 1.4) / 1.0))
        f = lanternfish(blink=1.0 < tt < 1.1)
        f = f.resize((f.width * 3, f.height * 3), Image.NEAREST).transpose(FLIP)
        fy = 150 + math.sin(t * 3) * 3
        boop = 1.15 < tt < 1.3
        paste(inner, f, fxp - (6 if boop else 0), fy)
        glow(inner, fxp + 22, fy + 26, 14, (140, 240, 255), 0.25)
        if tt > 1.15:
            once('boop', 'boop', t=4.2 + 1.15)
            dd = DR(inner)
            for i in range(3):
                x, y, al = bell_float(tt - 1.15, i, 3, fxp + 10 + i * 6, fy - 4, rise=40, sway=4, speed=0.6)
                if tt < 2.6:
                    heart(dd, x, y, al, col=(140, 240, 255))
        m = new(W, H)
        ImageDraw.Draw(m).ellipse([22, 92, 158, 228], fill=(255, 255, 255, 255))
        img.paste(inner, (0, 0), m)
        d = DR(img)
        d.arc([22, 92, 158, 228], 200, 250, fill=rgba((200, 220, 240), 90), width=3)
        for a in range(0, 360, 30):
            d.ellipse([90 + 73 * math.cos(math.radians(a)) - 2, 160 + 73 * math.sin(math.radians(a)) - 2,
                       90 + 73 * math.cos(math.radians(a)) + 2, 160 + 73 * math.sin(math.radians(a)) + 2], fill=rgba((96, 72, 36)))
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.5, 'tension': 0.0}
        if t < 2.8:
            img = self.corridor(t, lerp(-10, 150, t / 2.8))
        elif t < 4.2:                                          # cut-in on the depth gauge
            img = self.gauge(t)
            once('ping0', 'boop', t=3.4)
            caption(layer, "PROFONDEUR : 700 M", 2.9, t, y=286, accent=AMBER)
        elif t < 6.0:                                          # POV through a porthole: a tiny neighbour
            img = self.porthole(t)
            caption(layer, "UN VOISIN LUMINEUX", 4.5, t, y=286, accent=(140, 240, 255))
        else:                                                  # the hull groans
            once('groan', 'creak', t=6.0)
            once('groan2', 'clank', t=6.2)
            for k in range(6):
                if t >= 6.6 + k * 1.1:
                    once(('drip', k), 'drip', t=6.6 + k * 1.1)
            img = self.corridor(t, 236, stop=True, look_up=True, flick=6.0 < t < 7.0)
            if 6.0 < t < 6.4:
                img = shake(img, t, 2)
            fxd['tension'] = 0.45 if t < 7.0 else 0.2
        if not (2.8 <= t < 6.0):
            caption(layer, "SCPF EREMITA", 0.5, t, y=22, accent=RED_L)
        return img, None, layer, fxd


# ============================================================ S3 SONAR ROOM: pings, a coil that never ends, his face
COIL = []
_r = rng(3000)
for _i in range(220):
    s = _i / 219
    COIL.append((math.cos(s * 9.0) * (8 + s * 120) + math.sin(s * 23) * 6,
                 math.sin(s * 7.0) * (10 + s * 90) + s * 60))


class E3:
    dur = 8.0

    def __init__(self):
        bg = new(W, H, rgba((14, 26, 26)))
        d = DR(bg)
        for y in range(40, 236, 16):
            d.line([0, y, W, y], fill=rgba((20, 36, 36)))
        d.rectangle([0, 236, W, H], fill=rgba((20, 24, 28)))
        d.line([0, 236, W, 236], fill=rgba((8, 10, 12)))
        d.rectangle([76, 200, 176, 236], fill=rgba((34, 40, 44)))          # console
        d.rectangle([76, 200, 176, 204], fill=rgba((56, 64, 70)))
        d.ellipse([84, 112, 168, 196], fill=rgba((40, 46, 50)))            # round sonar screen bezel
        for i in range(6):
            d.rectangle([84 + i * 14, 210, 92 + i * 14, 214], fill=rgba([(220, 60, 60), (240, 200, 60), (80, 200, 120)][i % 3]))
        d.rectangle([10, 70, 60, 110], fill=rgba((34, 40, 44)))            # side screen
        d.rectangle([62, 210, 72, 236], fill=rgba((50, 40, 34)))           # empty chair
        d.rectangle([58, 196, 74, 212], fill=rgba((70, 54, 44)))
        self.bg = outline(bg)

    def sonar(self, img, cx, cy, R, t, zoom=1.0, period=2.0):
        d = DR(img)
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=rgba((6, 30, 20)))
        for k in (0.33, 0.66, 1.0):
            d.ellipse([cx - R * k, cy - R * k, cx + R * k, cy + R * k], outline=rgba((30, 90, 60)))
        d.line([cx - R, cy, cx + R, cy], fill=rgba((24, 70, 48)))
        d.line([cx, cy - R, cx, cy + R], fill=rgba((24, 70, 48)))
        sw = (t / period) * 2 * math.pi
        for k in range(10):
            a = sw - k * 0.06
            d.line([cx, cy, cx + R * math.cos(a), cy + R * math.sin(a)], fill=rgba(SONAR, int(150 * (1 - k / 10))))
        for i, (u, v) in enumerate(COIL):
            x, y = cx + u * zoom * R / 70, cy + (v - 40) * zoom * R / 70
            if (x - cx) ** 2 + (y - cy) ** 2 > (R - 1) ** 2:
                continue
            ang = math.atan2(y - cy, x - cx)
            diff = (sw - ang) % (2 * math.pi)
            b = max(math.exp(-diff * 0.6), 0.18)
            d.rectangle([x, y, x + 1, y + 1], fill=rgba(SONAR, int(255 * b)))
            if True:
                if i == 0:
                    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=rgba((255, 120, 100), int(255 * b)))
        if int(t / period) != int((t - 1 / 30) / period) or t < 1 / 30:
            ev('boop', None, t)

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.5, 'tension': 0.0}
        cam = None
        if t < 3.0:                                            # wide: he watches the screen
            img = self.bg.copy()
            self.sonar(img, 126, 154, 38, t)
            glow(img, 126, 154, 60, SONAR, 0.07)
            crt(img, (88, 116, 164, 192), t, 2)
            spr, _ = doctor(front='clip', prop='clip', mouth='neutral', blink=auto_blink(t, 2.4))
            ground_shadow(img, 38, 236, 18, light_x=126)
            paste(img, spr, 20, 236 - 64)
            cam = (1 + 0.2 * ease((t - 0.6) / 2.4), 100, 180)
        elif t < 6.8:                                          # POV on the screen, then it zooms out: it does not end
            img = dither_grad(W, H, [(0, (10, 20, 20)), (1, (4, 10, 10))], 6)
            zoom = 1.0 if t < 5.2 else lerp(1.0, 0.32, ease((t - 5.2) / 1.4))
            self.sonar(img, 90, 160, 80, t, zoom=zoom)
            crt(img, (10, 80, 170, 240), t, 5)
            img.alpha_composite(text_img(f"ECHELLE {int(100 / zoom):03d} KM", (90, 200, 140)), (40, 250))
            img = magnetic(img, t)
            if t < 5.2:
                caption(layer, "CONTACT : SCP-3000", 3.2, t, y=22, accent=RED_L, glitch=True)
            else:
                once('scale', 'static', t=5.2)
                caption(layer, "600 À 900 KM DE LONG", 5.3, t, y=286, accent=SONAR)
            fxd['tension'] = 0.25
        else:                                                  # his face in the green light, slow push-in
            tt = t - 6.8
            img = new(W, H, rgba((8, 22, 18)))
            glow(img, 90, 140, 110, SONAR, 0.10 + 0.03 * math.sin(t * 12))
            for k in range(0, H, 3):
                DR(img).line([0, k, W, k], fill=(0, 0, 0, 30))
            paste(img, portrait(brow='raise', blink=auto_blink(tt, 2.8, 1.2), mouth='open' if tt < 0.8 else 'neutral',
                                bubble='?' if tt > 0.5 else None), (W - 100) // 2 - 4, H - 142)
            cam = (1 + 0.2 * ease(tt / 4.0), 88, 220)
        return img, cam, layer, fxd


# ============================================================ S4 OBSERVATION BAY: it passes, silence, low angle, the eye
class E4:
    dur = 8.6

    def __init__(self):
        self.strip = body_strip()
        bg = new(W, H, rgba((14, 18, 30)))
        d = DR(bg)
        d.rectangle([0, 236, W, H], fill=rgba((12, 14, 22)))
        d.line([0, 236, W, 236], fill=rgba((4, 6, 10)))
        for x in range(0, W, 30):
            d.rectangle([x, 30, x + 4, 236], fill=rgba((20, 24, 36)))
        self.bg = outline(bg)

    def window(self, t):
        img = self.bg.copy()
        out = dither_grad(W, H, [(0, (6, 20, 40)), (1, (2, 6, 14))], 8)
        do = DR(out)
        do.polygon([(180, 100), (180, 200), (20, 260), (20, 40)], fill=(120, 170, 200, 30))   # the projector beam
        sx = lerp(40, -500, t / 9.0)
        band = self.strip.resize((720 * 2, 74 * 2), Image.NEAREST)
        paste(out, band, sx, 90)
        motes(out, t, 4, n=30, vy=1.2, col=(120, 160, 190))
        m = new(W, H)
        ImageDraw.Draw(m).ellipse([60, 84, 176, 200], fill=(255, 255, 255, 255))
        img.paste(out, (0, 0), m)
        d = DR(img)
        d.ellipse([56, 80, 180, 204], outline=rgba((70, 76, 90)), width=5)
        d.arc([64, 90, 172, 196], 200, 240, fill=rgba((200, 220, 240), 70), width=2)
        glow(img, 118, 142, 80, (80, 140, 190), 0.06)
        spr, _ = doctor(front='down', mouth='neutral', blink=False)
        spr = dark_doc(spr, 0.55)
        ground_shadow(img, 30, 236, 18, light_x=118)
        paste(img, spr, 12, 236 - 64)
        return img

    def low(self, t):
        tt = t - 4.0
        img = dither_grad(W, H, [(0, (4, 10, 22)), (0.6, (10, 26, 46)), (1, (16, 40, 60))], 10)
        d = DR(img)
        for k in range(-4, 5):                                 # light shafts converge upward: we look UP
            d.line([90 + k * 46, H, 90 + k * 8, -40], fill=rgba((20, 40, 64)), width=3)
        motes(img, t, 9, n=40, vy=2.0, col=(130, 170, 200))
        open_k = ease((tt - 0.4) / 0.25)
        hd = head(open_k=open_k, pupil=lerp(-1, 0.4, ease((tt - 1.0) / 1.2)))
        hd = hd.resize((hd.width * 2, hd.height * 2), Image.NEAREST)
        q = math.floor(tt * 4) / 4                             # it barely moves: tiny, slow shifts
        hx, hy = -24 + q * 1.5, lerp(-30, 70, ease(tt / 2.0))
        paste(img, hd, hx, hy)
        glow(img, 60, 70, 70, (120, 170, 200), 0.10)
        if open_k > 0.2:
            glow(img, hx + 72, hy + 52, 18, EYE, 0.30 * open_k)
        d.polygon([(0, 300), (W, 280), (W, H), (0, H)], fill=rgba((6, 10, 18)))
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.6, 'tension': 0.15}
        cam = None
        if t < 2.8:                                            # a scaly wall slides past the window
            img = self.window(t)
            cam = (1 + 0.15 * ease(t / 2.8), 110, 150)
            caption(layer, "TÊTE : 2,5 MÈTRES", 0.8, t, y=22, accent=EYE)
        elif t < 4.0:                                          # his face, holding still. Silence.
            tt = t - 2.8
            once('breath', 'breath', t=2.9)
            img = new(W, H, rgba((8, 14, 26)))
            glow(img, 160, 120, 90, (80, 140, 190), 0.10)
            paste(img, portrait(brow='frown', blink=False, mouth='neutral'), (W - 100) // 2 - 4, H - 142)
            cam = (1 + 0.06 * tt, 90, 220)
            fxd['tension'] = 0.3
        elif t < 6.6:                                          # LOW ANGLE: the head, the eye opens
            img = self.low(t)
            if t >= 4.4:
                once('reveal', 'reveal', t=4.4)
            if 4.4 < t < 4.75:
                img = shake(img, t, 2)
            fxd['tension'] = 1.0 if t > 4.4 else 0.4
            cam = (1 + 0.06 * (t - 4.0), 90, 160)
        else:                                                  # x3 on the eye: it turns toward YOU
            tt = t - 6.6
            hd = head(open_k=1.0 if not (1.6 < tt < 1.8) else 0.1, pupil=lerp(0.4, 0.0, ease(tt / 1.0)))
            img = new(W, H, rgba((4, 8, 16)))
            big = hd.resize((hd.width * 3, hd.height * 3), Image.NEAREST)
            paste(img, big, 90 - 36 * 3, 150 - 26 * 3)
            glow(img, 90, 150, 30, EYE, 0.18)
            motes(img, t, 12, n=24, vy=1.5, col=(120, 160, 190))
            caption(layer, "NE LA REGARDE PAS", 6.9, t, y=286, accent=RED_L, glitch=True)
            fxd['tension'] = 0.8
            cam = (1 + 0.1 * ease(tt / 3.0), 90, 150)
        return img, cam, layer, fxd


# ============================================================ S5 THE CABIN: headache, the notebook forgets, a face at the porthole
NOTES = ["SCP-3000", "MURÈNE GÉANTE", "BAIE DU BENGALE", "NE PAS REGARDER", "TÊTE 2,5 M"]


class E5:
    dur = 8.6

    def __init__(self):
        bg = new(W, H, rgba((70, 66, 58)))
        d = DR(bg)
        for y in range(36, 236, 24):
            for x in range(0, W, 30):
                d.rectangle([x + 1, y + 1, x + 29, y + 23], fill=rgba((78, 74, 64)))
                d.point([(x + 3, y + 3), (x + 27, y + 3), (x + 3, y + 21), (x + 27, y + 21)], fill=rgba((110, 104, 90)))
        d.rectangle([0, 236, W, H], fill=rgba((56, 44, 36)))
        for y in range(240, H, 8):
            d.line([0, y, W, y], fill=rgba((46, 36, 30)))
        d.line([0, 236, W, 236], fill=rgba((30, 24, 20)))
        d.rectangle([4, 196, 54, 204], fill=rgba((80, 60, 44)))           # bunk
        d.rectangle([4, 188, 54, 196], fill=rgba((150, 150, 160)))
        d.rectangle([4, 204, 8, 236], fill=rgba((60, 46, 34)))
        d.rectangle([96, 200, 160, 206], fill=rgba((120, 86, 56)))        # desk
        d.rectangle([100, 206, 104, 236], fill=rgba((90, 64, 44)))
        d.rectangle([152, 206, 156, 236], fill=rgba((90, 64, 44)))
        d.rectangle([112, 194, 134, 200], fill=rgba((240, 236, 220)))     # open notebook
        d.line([123, 194, 123, 200], fill=rgba((180, 170, 150)))
        d.ellipse([124, 96, 160, 132], fill=rgba((150, 118, 60)))          # porthole
        d.ellipse([128, 100, 156, 128], fill=rgba(DEEP))
        d.rectangle([20, 100, 44, 120], fill=rgba((120, 90, 60)))          # photo frame
        self.bg = outline(bg)

    def cabin(self, t, eye=0.0, turn=False):
        img = self.bg.copy()
        d = DR(img)
        motes(img, t, 55, n=6, area=(129, 101, 155, 127), vy=-1.0, col=(80, 120, 160))
        if eye > 0:
            d.ellipse([132, 106, 152, 122], fill=rgba(SKIN_D))
            d.ellipse([136, 108, 148, 120], fill=rgba(EYE, int(255 * eye)))
            d.rectangle([141, 108, 142, 120], fill=rgba((20, 14, 10), int(255 * eye)))
            glow(img, 142, 114, 16, EYE, 0.25 * eye)
        fade = clamp(1 - t / 6.0, 0.15, 1)                     # the photo fades from memory
        d.rectangle([22, 102, 42, 118], fill=rgba(mix((60, 50, 44), (230, 220, 200), fade)))
        d.ellipse([26, 106, 31, 111], fill=rgba(mix((230, 220, 200), (236, 184, 140), fade)))
        d.ellipse([33, 106, 38, 111], fill=rgba(mix((230, 220, 200), (236, 184, 140), fade)))
        sw = math.sin(t * 1.5) * 7                             # one bulb, swinging
        lx, ly = 100 + sw, 60
        d.line([100, 30, lx, ly], fill=rgba((24, 22, 26)))
        d.rectangle([lx - 2, ly, lx + 2, ly + 4], fill=rgba((255, 236, 170)))
        d.polygon([(lx - 3, ly + 4), (lx + 3, ly + 4), (lx + 56, 236), (lx - 56, 236)], fill=(255, 226, 150, 28))
        glow(img, lx, ly + 2, 12, (255, 220, 150), 0.25)
        spr, _ = doctor(front='clip', prop='clip', mouth='open' if turn else 'neutral', blink=auto_blink(t, 2.2))
        if turn:
            spr, _ = doctor(front='down', mouth='open', blink=False)
        ground_shadow(img, 88, 236, 18, light_x=lx)
        paste(img, spr, 70, 236 - 64)
        return img

    def notebook(self, t):
        tt = t - 2.8
        img = dither_grad(W, H, [(0, (120, 86, 56)), (1, (90, 64, 44))], 6)
        d = DR(img)
        d.rectangle([14, 60, 166, 270], fill=rgba((244, 240, 226)))
        d.line([90, 60, 90, 270], fill=rgba((200, 192, 170)))
        for y in range(80, 270, 16):
            d.line([18, y, 162, y], fill=rgba((200, 210, 230)))
        for i, s in enumerate(NOTES):
            keep = len(s) - int(max(0, tt - 0.4 - i * 0.18) * 9)       # letters vanish, last ones first
            if keep > 0:
                img.alpha_composite(text_img(s[:keep], (40, 50, 110)), (20, 68 + i * 32))
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.5, 'tension': 0.3}
        cam = None
        for k in range(8):
            if t >= 0.7 + k * 1.4:
                once(('drip', k), 'drip', t=0.7 + k * 1.4)
        once('breath', 'breath', t=0.2)
        if t < 2.8:                                            # wide, the room starts to bend
            img = wobble(self.cabin(t), t, ease(t / 2.8) * 2)
            cam = (1 + 0.15 * ease(t / 2.8), 100, 190)
            caption(layer, "MAUX DE TÊTE - OUBLIS", 0.5, t, y=22, accent=GREY)
        elif t < 4.6:                                          # x3 on the notebook: the words leave
            once('paper', 'paper', t=2.8)
            once('erase', 'whisper', t=3.2)
            img = wobble(self.notebook(t), t, 1)
            caption(layer, "QUI A ÉCRIT ÇA ?", 3.6, t, y=286, accent=GREY)
        elif t < 6.2:                                          # his face, the headache
            tt = t - 4.6
            img = dither_grad(W, H, [(0, (70, 66, 58)), (1, (40, 36, 32))], 8)
            paste(img, portrait(brow='frown', blink=auto_blink(tt, 1.6, 0.3), mouth='neutral' if tt < 0.9 else 'open',
                                bubble='?' if tt > 0.7 else None), (W - 100) // 2 - 4, H - 142)
            img = shake(wobble(img, t, 2), t, 1)
            fxd['tension'] = 0.55
        else:                                                  # wide: something looks in... he turns, nothing
            tt = t - 6.2
            eye = ease((tt - 0.3) / 0.4) * (1 - ease((tt - 1.1) / 0.15))
            if eye > 0:
                once('eye', 'whisper', t=6.5)
            turn = tt > 1.0
            if tt > 1.0:
                once('turn', 'hit', t=7.2)
            img = self.cabin(t, eye=eye, turn=turn)
            cam = (1 + 0.2 * ease(tt / 3.0), 130, 150)
            fxd['tension'] = 0.6 if eye > 0 else 0.35
        return img, cam, layer, fxd


# ============================================================ S6 THE Y-909 LAB: grey drops, vials, THAUMIEL
class E6:
    dur = 8.4

    def __init__(self):
        bg = new(W, H, rgba((150, 160, 156)))
        d = DR(bg)
        for x in range(0, W, 20):
            d.line([x, 0, x, 236], fill=rgba((138, 148, 144)))
        d.rectangle([0, 0, W, 26], fill=rgba((110, 118, 116)))
        d.rectangle([0, 236, W, H], fill=rgba((96, 104, 108)))
        for x in range(0, W, 16):
            for y in range(236, H, 16):
                if ((x // 16) + (y // 16)) % 2:
                    d.rectangle([x, y, x + 15, y + 15], fill=rgba((86, 94, 98)))
        d.line([0, 236, W, 236], fill=rgba((50, 56, 60)))
        d.rectangle([110, 0, 116, 150], fill=rgba((90, 96, 104)))         # pipe from outside
        d.rectangle([106, 150, 120, 156], fill=rgba((70, 76, 84)))
        d.rectangle([76, 196, 176, 202], fill=rgba((200, 204, 210)))      # bench
        d.rectangle([80, 202, 84, 236], fill=rgba((120, 126, 134)))
        d.rectangle([168, 202, 172, 236], fill=rgba((120, 126, 134)))
        d.rectangle([128, 40, 176, 44], fill=rgba((120, 100, 70)))        # shelf with labelled boxes
        for i, lab in enumerate(("A", "D", "E", "X")):
            d.rectangle([130 + i * 12, 28, 140 + i * 12, 40], fill=rgba((230, 226, 210)))
            bg.alpha_composite(text_img(lab, (160, 40, 50)), (132 + i * 12, 27))
        d.rectangle([2, 120, 44, 236], fill=rgba((80, 90, 96)))           # tank frame
        self.bg = outline(bg)

    def lab(self, t, level=0.0):
        img = self.bg.copy()
        d = DR(img)
        d.rectangle([6, 124, 40, 232], fill=rgba((40, 46, 52)))           # tank of Y-909
        top = 150 + math.sin(t * 0.8) * 1.5
        d.rectangle([6, top, 40, 232], fill=rgba(GREY_D))
        d.rectangle([6, top, 40, top + 2], fill=rgba(GREY))
        for i in range(5):                                     # slow, thick bubbles
            u = (t * 0.25 + i / 5) % 1
            d.ellipse([10 + i * 6, 230 - u * 78, 13 + i * 6, 233 - u * 78], outline=rgba((170, 174, 180)))
        d.rectangle([6, 124, 8, 232], fill=rgba((200, 220, 230), 80))
        for i in range(4):                                     # the vial rack
            vx = 104 + i * 6
            d.rectangle([vx, 184, vx + 3, 196], fill=rgba((210, 230, 236)))
            fill = 1.0 if i < 2 else (level if i == 2 else 0.0)
            if fill > 0:
                d.rectangle([vx, 196 - int(11 * fill), vx + 3, 196], fill=rgba(GREY))
        k = (t * 0.7) % 1                                      # a drop falls from the pipe
        d.ellipse([111, 157 + k * 26, 114, 160 + k * 26], fill=rgba(GREY))
        a = t * 9                                              # centrifuge
        d.ellipse([140, 178, 164, 196], fill=rgba((230, 232, 236)))
        for j in range(3):
            d.line([152, 187, 152 + 9 * math.cos(a + j * 2.1), 187 + 7 * math.sin(a + j * 2.1)], fill=rgba((90, 96, 104)))
        lit = 0.9 + 0.1 * math.sin(t * 13) * math.sin(t * 4.1)
        d.rectangle([60, 26, 120, 29], fill=rgba(mix((150, 160, 150), (240, 255, 244), lit)))
        d.polygon([(60, 29), (120, 29), (150, 236), (30, 236)], fill=(230, 255, 240, int(20 * lit)))
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.35, 'tension': 0.0}
        cam = None
        if int(t * 0.7) != int((t - 1 / 30) * 0.7) and not (3.0 <= t < 4.6):
            ev('drip')
        if t < 3.0:                                            # he walks in
            img = self.lab(t, level=0.2)
            x = lerp(-34, 44, ease_out(t / 2.4))
            if t < 2.4:
                spr, _ = doctor(phase=(x / 26.0) % 1, prop='clip')
            else:
                spr, _ = doctor(front='clip', prop='clip', blink=auto_blink(t, 2.1), bob=1 if 2.4 < t < 2.55 else 0)
            ground_shadow(img, x + 18, 236, 18, light_x=90)
            paste(img, spr, x, 236 - 64)
            caption(layer, "SUBSTANCE Y-909", 0.5, t, y=22, accent=GREY)
        elif t < 4.6:                                          # x3: the vial fills, drop by drop
            tt = t - 3.0
            for k in range(4):
                if tt >= 0.2 + k * 0.35:
                    once(('fill', k), 'drip', t=3.2 + k * 0.35)
            img = self.lab(t, level=0.2 + 0.8 * ease(tt / 1.5))
            spr, _ = doctor(front='clip', prop='clip', blink=auto_blink(t, 2.1))
            paste(img, spr, 44, 236 - 64)
            img = crop2(img, 92, 140, 45, 80)
            caption(layer, "EFFACE LA MÉMOIRE", 3.3, t, y=286, accent=GREY)
        else:                                                  # he raises a vial... THAUMIEL
            tt = t - 4.6
            img = self.lab(t, level=0.0)
            spr, (hx, hy) = doctor(front='coffee', mouth='open' if tt < 1.0 else 'smile', blink=auto_blink(t, 2.3))
            ground_shadow(img, 62, 236, 18, light_x=90)
            paste(img, spr, 44, 236 - 64)
            vx, vy = 44 + hx - 1, 236 - 64 + hy - 10
            d = DR(img)
            d.rectangle([vx, vy, vx + 3, vy + 9], fill=rgba((210, 230, 236)))
            d.rectangle([vx, vy + 3, vx + 3, vy + 9], fill=rgba(GREY))
            d.rectangle([vx - 1, vy - 1, vx + 4, vy], fill=rgba((60, 60, 70)))
            glow(img, vx + 2, vy + 5, 8, (220, 224, 230), 0.2 + 0.1 * math.sin(t * 5))
            if tt > 0.8:
                once('thaumiel', 'hit', t=5.4)
                caption(layer, "CLASSE : THAUMIEL", 5.4, t, y=286, accent=(200, 200, 220), box=(40, 24, 50), glitch=True)
                fxd['tension'] = 0.35
            if t > 6.6 and int(t * 6) % 9 == 0:
                once(('buzz', int(t * 6)), 'buzz')
            cam = (1 + 0.25 * ease(tt / 3.0), 64, 200)
        return img, cam, layer, fxd


# ============================================================ S7 NIGHT ON DECK: a glance back, the lamp dies, À SUIVRE...
class E7:
    dur = 9.0

    def __init__(self):
        sky = dither_grad(W, 204, [(0, (6, 8, 24)), (0.7, (18, 24, 56)), (1, (34, 40, 80))], 10)
        img = new(W, H)
        img.alpha_composite(sky)
        sea = dither_grad(W, H - 200, [(0, (24, 30, 62)), (1, (4, 8, 20))], 10)
        img.alpha_composite(sea, (0, 200))
        d = DR(img)
        d.ellipse([130, 40, 150, 60], fill=rgba((230, 232, 210)))
        d.ellipse([136, 42, 154, 60], fill=rgba((10, 14, 34)))
        self.bg = img
        self.sub = sub_layer(night=True)
        self.music_set = False

    def frame(self, t):
        cut = max(7.2, self.dur - 3.8)
        if not self.music_set:
            SOUND["music"] = [m for m in SOUND["music"] if m[2] != 'cut'] + [(6, round(cut, 2), "cut")]
            self.music_set = True
        layer = new(W, H)
        fxd = {'vignette': 0.5, 'tension': 0.0}
        if t >= cut:                                           # cut to black, typed « À SUIVRE... »
            typewriter(layer, "À SUIVRE...", cut + 0.5, t, y=140)
            if t > cut + 2.2:
                for i, s in enumerate(("SCP-3000 : A RANDOM DAY,", "DJKAKTUS ET JORETH", "SCP WIKI - CC BY-SA 3.0")):
                    c = text_img(s, (150, 144, 160))
                    paste(layer, c, (W - c.width) // 2, 274 + 12 * i)
            return new(W, H, rgba((10, 8, 14))), None, layer, fxd
        img = self.bg.copy()
        d = DR(img)
        r = rng(77)
        for i in range(40):
            x, y = r.randrange(W), r.randrange(0, 180)
            if math.sin(t * 2.1 + i * 1.3) > -0.3:
                d.point((x, y), fill=rgba((200, 210, 240)))
        for i in range(14):                                    # moon path
            x = 140 + r.uniform(-10, 10)
            y = 204 + i * 3
            if math.sin(t * 3 + i) > 0:
                d.line([x, y, x + 4, y], fill=rgba((200, 210, 230), 150))
        # far out, a pale eye just under the surface
        eye = ease((t - 3.0) / 0.5) * (1 - ease((t - 4.8) / 0.3))
        if eye > 0:
            once('far', 'whisper', t=3.1)
            ex = 86 + math.sin(t * 0.6) * 3
            glow(img, ex, 214, 12, EYE, 0.2 * eye)
            d.ellipse([ex - 3, 211, ex + 3, 217], fill=rgba(EYE, int(230 * eye)))
            d.line([ex, 211, ex, 217], fill=rgba((20, 14, 10), int(230 * eye)))
        img.alpha_composite(self.sub)
        lamp_on = t < cut - 1.0
        if lamp_on:
            glow(img, 136, 192, 14 + math.sin(t * 5), AMBER, 0.25)
            d.polygon([(134, 194), (138, 194), (110, 236), (60, 236)], fill=(255, 200, 120, 30))
        else:
            once('off', 'switch', t=round(cut - 1.0, 2))
            fxd['tension'] = 0.5
        hatch(img, 0)
        # walk away from the hatch / stop, glance back / turn to the sea
        if t < 2.6:
            x = lerp(59, 8, t / 2.6)
            spr = doctor(phase=(-x / 26.0) % 1, prop='bag')[0].transpose(FLIP)
        elif t < 5.2:
            x = 8
            spr, _ = doctor(front='down', prop='bag', blink=False, mouth='open' if 3.2 < t < 4.8 else 'neutral',
                            bob=1 if 2.6 < t < 2.75 else 0)
            if not 2.9 < t < 5.0:
                spr = spr.transpose(FLIP)
        else:
            x = 8
            spr, _ = doctor(front='down', prop='bag', blink=auto_blink(t, 2.0), mouth='neutral')
        if not lamp_on:
            spr = dark_doc(spr, 0.6)
        ground_shadow(img, x + 18, 236, 18, light_x=136)
        paste(img, spr, x, 236 - 64)
        if not lamp_on:                                        # darkness... then, right beside the hull
            img.alpha_composite(new(W, H, (2, 4, 12, 150)))
            near = ease((t - (cut - 0.6)) / 0.2)
            if near > 0:
                once('near', 'reveal', t=round(cut - 0.6, 2))
                glow(img, 100, 262, 22, EYE, 0.35 * near)
                DR(img).ellipse([90, 255, 110, 269], fill=rgba(EYE, int(255 * near)))
                DR(img).rectangle([99, 255, 101, 269], fill=rgba((20, 14, 10), int(255 * near)))
                fxd['tension'] = 0.9
        sea_front(img, t, (14, 20, 44))
        if 3.3 < t < 4.6:                                      # x3 on the far water
            img = crop2(img, 56, 170, 60, 107)
            caption(layer, "TU L'AS VU AUSSI ?", 3.4, t, y=286, accent=EYE)
        else:
            caption(layer, "CAP SUR LA SURFACE", 0.4, t, y=22, accent=AMBER)
        return img, None, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

# transition at the end of each scene (len(SCENES) - 1): cross, wipe, door, black, flash
TRANSITIONS = [("black", 0.8), ("wipe", 0.5), ("cross", 0.6), ("black", 0.8), ("flash", 0.3), ("cross", 0.7)]

SOUND = {
    "surface": ["tile", "tile", "tile", "tile", "wood", "tile", "tile"],
    "ambience": ["wind", "hum", "hum", "muffled", "muffled", "hum", "wind"],
    "music": [(0, 0.4, "curious"), (1, 4.2, "box"), (1, 6.0, "silence"), (2, 0.4, "curious"), (2, 6.8, "silence"),
              (3, 6.6, "dark"), (6, 7.2, "cut")],
    "root": -3,
}

META = {
    "title": "Dr Pixel - Épisode 21 : Ce qui dort sous le golfe (SCP-3000)",
    "file": "DrPixel-EP021-SCP-3000.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et la murène géante SCP-3000",
    "caption": ("Une murène longue de 600 à 900 km dort au fond du golfe du Bengale... et la regarder efface ta mémoire 🐍🌊 "
                "Tu oserais descendre la voir, toi ? "
                "#scp #scpfoundation #scp3000 #pixelart #animation "
                "· SCP-3000 par A Random Day, djkaktus et Joreth, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, le docteur Pixel embarque dans le golfe du Bengale, dans une zone de trois cents kilomètres où personne n'a le droit de plonger."},
    {"text": "À bord du sous-marin Eremita, il descend à sept cents mètres sous la mer. Tout en bas, quelque chose attend dans le noir."},
    {"text": "Sur le sonar, une forme immense. SCP-3000, une sorte de murène géante, longue de six cents à neuf cents kilomètres.",
     "say": "Sur le sonar, une forme immense. S.C.P. trois mille, une sorte de murène géante, longue de six cents à neuf cents kilomètres."},
    {"text": "Sa tête mesure deux mètres et demi. Elle ne bouge presque jamais. Mais quand elle se tourne vers toi, mieux vaut ne pas la regarder."},
    {"text": "Car la voir provoque des maux de tête, de la peur, et surtout des pertes de mémoire. Le docteur relit ses notes et ne se souvient plus de les avoir écrites."},
    {"text": "Le plus étrange ? La Fondation en a besoin. Sa peau sécrète une substance grise, le Y-909, qui sert à fabriquer les produits qui effacent la mémoire. Elle est classée Thaumiel.",
     "say": "Le plus étrange ? La Fondation en a besoin. Sa peau sécrète une substance grise, le i grec neuf cent neuf, qui sert à fabriquer les produits qui effacent la mémoire. Elle est classée Thaumiel."},
    {"text": "Alors si un jour tu oublies pourquoi tu es entré dans une pièce, ne regarde pas vers le fond de la mer. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
