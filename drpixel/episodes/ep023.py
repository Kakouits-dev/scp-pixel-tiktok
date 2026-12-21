"""Dr Pixel - Épisode 23 : « La clé bleue » (SCP-860, Blue Key). FORMAT v3 « horreur rétro ».
Construit sur le modèle ep020.py : caméra HD, calque de textes, effets, transitions, bruitages, SOUND.
SCP-860 by Enma Ai, SCP Wiki, CC BY-SA 3.0."""
import math
from PIL import Image, ImageDraw
from lib import *
from chars import portrait
import fx
from fx import (doctor, caption, typewriter, ev, once, auto_blink, ground_shadow, snow_layers, smoke, crop2,
                shake, crt, magnetic)

FORMAT = "v3"

KEY = (52, 86, 176)
KEY_D = (28, 46, 110)
KEY_L = (130, 170, 250)
MIST = (120, 160, 232)
NIGHT = (14, 22, 46)
CONC = (118, 122, 130)
CONC_D = (92, 96, 106)
WARM = (255, 222, 160)
WOOD = (120, 82, 52)
WOOD_D = (86, 58, 38)


# ============================================================ props
def key_sprite(scale=1, glow_k=0.0):
    """SCP-860: a dark blue key of unremarkable shape (26x11 at x1)."""
    img = new(27, 12)
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, 10, 10], fill=rgba(KEY))
    d.ellipse([3, 3, 7, 7], fill=(0, 0, 0, 0))
    d.point([(2, 2), (3, 1), (1, 4)], fill=rgba(KEY_L))
    d.rectangle([10, 4, 25, 6], fill=rgba(KEY))
    d.line([11, 4, 24, 4], fill=rgba(KEY_L))
    d.line([11, 6, 25, 6], fill=rgba(KEY_D))
    d.rectangle([17, 7, 18, 9], fill=rgba(KEY))
    d.rectangle([21, 7, 22, 8], fill=rgba(KEY))
    d.rectangle([24, 7, 25, 10], fill=rgba(KEY))
    out = outline(img, rgba((12, 18, 40)))
    if scale > 1:
        out = out.resize((out.width * scale, out.height * scale), Image.NEAREST)
    return out


def held_key(img, x, gy, t=0.0):
    """The key in the doctor's hand (pose 'cast', sprite pasted at (x, gy - 64))."""
    k = key_sprite()
    k = k.resize((14, 6), Image.NEAREST)
    paste(img, k, x + 31, gy - 64 + 25 + math.sin(t * 3) * 0.4)
    glow(img, x + 38, gy - 64 + 28, 8, KEY_L, 0.12)


def box_sprite(lid=0.0):
    """Small wooden box (34x22); lid opens (0..1)."""
    img = new(36, 30)
    d = ImageDraw.Draw(img)
    d.rectangle([1, 12, 34, 28], fill=rgba(WOOD))
    for y in range(15, 28, 4):
        d.line([2, y, 33, y], fill=rgba(WOOD_D))
    d.rectangle([15, 14, 20, 18], fill=rgba((200, 170, 90)))
    h = int(round(8 * (1 - lid)))
    if lid > 0.05:
        d.rectangle([3, 12, 32, 14], fill=rgba((90, 20, 30)))
        d.rectangle([1, 12 - 10 * lid, 34, 12], fill=rgba(WOOD_D))
    else:
        d.rectangle([0, 8, 35, 12], fill=rgba(WOOD))
        d.line([0, 12, 35, 12], fill=rgba(WOOD_D))
    return outline(img)


def mist_bands(img, t, y0, y1, n=7, col=MIST, alpha=46, speed=6, seed=0):
    """Blue mist: long soft ellipses drifting sideways, breathing."""
    d = DR(img)
    r = rng(860 + seed)
    for i in range(n):
        y = r.uniform(y0, y1)
        w = r.uniform(60, 140)
        sp = speed * r.uniform(0.6, 1.4) * (1 if i % 2 else -1)
        x = (r.uniform(0, W + w) + t * sp) % (W + w * 2) - w
        h = r.uniform(5, 12) + math.sin(t * 0.8 + i) * 2
        a = int(alpha * (0.7 + 0.3 * math.sin(t * 0.9 + i * 1.7)))
        d.ellipse([x, y - h, x + w, y + h], fill=rgba(col, a))
        d.ellipse([x + w * 0.2, y - h * 0.5, x + w * 0.8, y + h * 0.5], fill=rgba(mix(col, (220, 235, 255), 0.4), a // 2))


def tree(d, x, base, w, h, col, col_l=None, seed=0):
    r = rng(seed)
    d.rectangle([x, base - h, x + w, base], fill=rgba(col))
    if col_l:
        d.line([x + 1, base - h, x + 1, base], fill=rgba(col_l))
    for k in range(4):
        by = base - h + r.uniform(10, h * 0.7)
        side = 1 if k % 2 else -1
        L = r.uniform(8, 18)
        x0 = x + (w if side > 0 else 0)
        d.line([x0, by, x0 + side * L, by - L * 0.6], fill=rgba(col), width=2)
    # roots
    d.polygon([(x - 3, base), (x, base - 6), (x + w, base - 6), (x + w + 3, base)], fill=rgba(col))


def concrete(d, x0, y0, x1, y1, seed=1):
    d.rectangle([x0, y0, x1, y1], fill=rgba(CONC))
    r = rng(seed)
    for y in range(y0, y1, 20):
        d.line([x0, y, x1, y], fill=rgba(CONC_D))
    for i in range(int((x1 - x0) * (y1 - y0) / 90)):
        d.point((r.uniform(x0, x1), r.uniform(y0, y1)), fill=rgba(CONC_D))


def eyes(d, img, x, y, a=255, col=(255, 240, 190)):
    for ex in (x, x + 5):
        d.rectangle([ex, y, ex + 1, y], fill=rgba(col, a))
    glow(img, x + 3, y, 6, col, 0.10 * a / 255)


# ============================================================ S1 THE VAULT: wide, cut-in on the box, the lid opens
class E1:
    dur = 8.4

    def __init__(self):
        bg = dither_grad(W, H, [(0, (20, 26, 40)), (0.6, (40, 48, 64)), (1, (54, 60, 76))], 10)
        d = DR(bg)
        # steel wall panels with rivets
        for x in range(0, W, 30):
            d.rectangle([x, 40, x + 28, 236], fill=rgba((46, 54, 70)))
            d.line([x, 40, x, 236], fill=rgba((30, 36, 50)))
            for y in range(48, 236, 24):
                d.point([(x + 3, y), (x + 25, y)], fill=rgba((90, 100, 120)))
        # floor
        d.rectangle([0, 236, W, H], fill=rgba((58, 60, 70)))
        for x in range(0, W, 20):
            d.line([x, 236, x - 30, H], fill=rgba((48, 50, 60)))
        for y in (250, 270, 296):
            d.line([0, y, W, y], fill=rgba((48, 50, 60)))
        d.line([0, 236, W, 236], fill=rgba((30, 32, 40)))
        # the great round vault door, open, in the back left
        d.ellipse([-30, 110, 50, 236], fill=rgba((30, 34, 44)))
        d.ellipse([-24, 116, 44, 230], fill=rgba((12, 14, 22)))
        d.ellipse([34, 112, 70, 234], fill=rgba((150, 156, 170)))
        d.ellipse([40, 120, 64, 226], fill=rgba((120, 126, 140)))
        for a in range(0, 360, 45):
            d.ellipse([52 + math.cos(math.radians(a)) * 9 - 2, 173 + math.sin(math.radians(a)) * 40 - 2,
                       52 + math.cos(math.radians(a)) * 9 + 2, 173 + math.sin(math.radians(a)) * 40 + 2],
                      fill=rgba((90, 96, 110)))
        # lockers on the right
        for i in range(3):
            for j in range(4):
                x, y = 122 + i * 19, 96 + j * 30
                d.rectangle([x, y, x + 17, y + 28], fill=rgba((70, 80, 96)))
                d.rectangle([x + 7, y + 12, x + 10, y + 14], fill=rgba((150, 156, 170)))
                bg.alpha_composite(text_img(f"{8 + i}{j + 5}", (130, 140, 160)), (x + 3, y + 2))
        # pedestal table in the middle
        d.rectangle([84, 214, 140, 219], fill=rgba((80, 86, 100)))
        d.rectangle([108, 219, 116, 236], fill=rgba((64, 70, 84)))
        d.rectangle([98, 234, 126, 237], fill=rgba((64, 70, 84)))
        # warning stripes on the floor
        for x in range(80, 146, 8):
            d.polygon([(x, 240), (x + 4, 240), (x + 1, 244), (x - 3, 244)], fill=rgba((200, 170, 40)))
        # sign
        d.rectangle([62, 54, 118, 66], fill=rgba((24, 26, 34)))
        bg.alpha_composite(text_img("COFFRE 860", (220, 226, 236)), (63, 55))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # one cold lamp above the pedestal, gently swinging
        sw = math.sin(t * 1.3) * 4
        lx = 112 + sw
        d.line([112, 0, lx, 80], fill=rgba((20, 22, 28)))
        d.polygon([(lx - 7, 86), (lx + 7, 86), (lx + 4, 80), (lx - 4, 80)], fill=rgba((70, 80, 70)))
        fl = 0.9 + 0.1 * math.sin(t * 19) * math.sin(t * 5.3)
        d.polygon([(lx - 7, 86), (lx + 7, 86), (lx + 46, 240), (lx - 46, 240)], fill=(200, 220, 255, int(34 * fl)))
        glow(img, lx, 88, 12, (210, 230, 255), 0.25 * fl)
        # the wooden box on the pedestal
        lid = ease((t - 6.0) / 0.9)
        if t >= 6.0:
            once('lid', 'creak', t=6.0)
        if t >= 6.9:
            once('chime', 'chime', t=6.9)
        bx = box_sprite(lid)
        paste(img, bx, 94, 214 - 29)
        if lid > 0.2:
            glow(img, 112, 196, 14 + 4 * math.sin(t * 4), KEY_L, 0.22 * lid)
            for i in range(5):
                u = (t * 0.6 + i / 5) % 1
                d.point((100 + i * 6 + math.sin(t * 2 + i) * 2, 196 - u * 26), fill=rgba(KEY_L, int(200 * (1 - u))))
        # the doctor: walks in from the vault door, stops by the pedestal
        if t < 3.4:
            x = lerp(-30, 56, t / 3.4)
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        else:
            x = 56
            k = t > 5.6
            spr, _ = doctor(front='cast' if k else 'down', prop=None if k else 'bag',
                            mouth='open' if t > 6.9 else 'neutral', blink=auto_blink(t, 2.4),
                            bob=1 if 3.4 < t < 3.55 else 0)
        ground_shadow(img, x + 18, 237, 18, light_x=lx)
        paste(img, spr, x, 237 - 64)
        snow_layers(img, t, 61, area=(60, 80, 160, 236), dens=0.25)   # dust in the lamp beam
        layer = new(W, H)
        cam = None
        if 3.4 <= t < 5.4:                             # cut-in x3 on the box
            img = crop2(img, 82, 150, 60, 107)
            caption(layer, "BOÎTE EN BOIS", 3.5, t, y=286, accent=WOOD)
        else:
            if t < 3.0:
                ti = text_img("DR PIXEL", (244, 242, 236), shadow=(22, 18, 36), scale=3)
                ty = int(lerp(-40, 70, ease_out(t / 0.6)) - ease((t - 2.4) / 0.6) * 150)
                paste(layer, ti, (W - ti.width) // 2, ty)
                if t > 0.6:
                    st = text_img("ÉPISODE 23", KEY_L, shadow=(22, 18, 36))
                    paste(layer, st, (W - st.width) // 2, ty + 44)
            if t >= 5.4:
                caption(layer, "COFFRE - SECTEUR ##", 5.5, t, y=22, accent=KEY)
                cam = (1 + 0.3 * ease((t - 5.6) / 3.0), 104, 200)
        img = iris(img, t, 0.6, opening=True)
        return img, cam, layer, {'vignette': 0.45}


# ============================================================ S2 THE KEY: macro, glint, the numbers appear, his face
class E2:
    dur = 10.0

    def __init__(self):
        bg = dither_grad(W, H, [(0, (60, 14, 26)), (0.5, (96, 24, 40)), (1, (50, 10, 22))], 10)
        d = DR(bg)
        r = rng(86)
        for i in range(500):                          # velvet texture
            d.point((r.randrange(W), r.randrange(H)), fill=rgba((120, 36, 54)))
        d.rectangle([0, 0, W, 10], fill=rgba(WOOD))
        d.rectangle([0, H - 10, W, H], fill=rgba(WOOD))
        self.bg = bg
        self.key = key_sprite(5)

    def macro(self, t, digits=0.0):
        img = self.bg.copy()
        k = self.key
        x, y = (W - k.width) // 2, 150 + math.sin(t * 0.9) * 1.5
        sh = fx.silhouette(k, (30, 4, 12), 140)
        paste(img, sh, x + 4, y + 6)
        paste(img, k, x, y)
        glow(img, W // 2, y + 30, 70, KEY_L, 0.08 + 0.03 * math.sin(t * 2))
        d = DR(img)
        g = ((t * 0.45) % 1.6) - 0.3                  # a glint sweeping along the blade
        if 0 < g < 1:
            gx = x + 55 + g * 70
            d.line([gx, y + 22, gx + 4, y + 26], fill=rgba((235, 245, 255)))
            d.line([gx + 2, y + 22, gx + 6, y + 26], fill=rgba((235, 245, 255), 120))
        if digits > 0:                                # UTM coordinates surfacing on the blade
            r = rng(int(t * 8))
            s = "".join(str(r.randrange(10)) for _ in range(10))
            n = int(len(s) * digits)
            ti = text_img(s[:n], (190, 230, 255))
            glow(img, x + 92, y + 26, 40, (150, 210, 255), 0.18 * digits)
            paste(img, ti, x + 56, y + 21)
        snow_layers(img, t, 22, dens=0.35)
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.5, 'tension': 0.0}
        cam = None
        if t < 3.4:                                   # macro, slow push-in
            img = self.macro(t)
            cam = (1 + 0.25 * ease(t / 3.4), 96, 180)
            caption(layer, "SCP-860 - LA CLÉ BLEUE", 0.4, t, y=22, accent=KEY)
            if t > 1.8:
                caption(layer, "CLASSE : SÛRE", 1.8, t, y=286, accent=(90, 200, 120), box=(14, 40, 24))
                once('safe', 'boop', t=1.8)
        elif t < 6.4:                                 # the numbers appear: static, distortion
            once('nums', 'static', t=3.4)
            once('nums2', 'static', t=4.6)
            img = self.macro(t, digits=ease((t - 3.4) / 1.2))
            img = magnetic(img, t)
            img = crop2(img, 40, 76, 120, 213) if t > 4.6 else img
            if int(t * 7) % 9 == 0:
                once(('st', int(t * 7)), 'static')
            caption(layer, "DES COORDONNÉES ?", 3.6, t, y=286, accent=KEY_L, glitch=True)
            fxd['tension'] = 0.35
        else:                                         # his face, the blue glow on his glasses
            tt = t - 6.4
            img = dither_grad(W, H, [(0, (20, 26, 50)), (1, (40, 30, 60))], 8)
            glow(img, 140, 250, 80, KEY_L, 0.16 + 0.03 * math.sin(t * 5))
            paste(img, portrait(brow='raise', blink=auto_blink(tt, 2.5, 1.0), mouth='neutral' if tt < 1.4 else 'open',
                                glint=((tt - 0.4) / 0.7) if 0.4 < tt < 1.1 else -1.0,
                                bubble='?' if tt > 1.6 else None), (W - 100) // 2 - 4, H - 142)
            if tt > 1.6:
                once('q', 'boing', t=6.4 + 1.6)
            cam = (1 + 0.2 * ease(tt / 4.0), 90, 220)
            caption(layer, "UNE PORTE, QUELQUE PART", 6.8, t, y=22, accent=KEY)
        return img, cam, layer, fxd


# ============================================================ S3 THE DOOR: travelling, POV keyhole, the door opens on blue
class E3:
    dur = 8.2
    WW = 420

    def __init__(self):
        WW = self.WW
        bg = new(WW, H, rgba((214, 196, 160)))
        d = DR(bg)
        d.rectangle([0, 0, WW, 50], fill=rgba((170, 150, 120)))
        for x in range(0, WW, 8):                     # wallpaper
            d.line([x, 50, x, 200], fill=rgba((204, 186, 150)))
        d.rectangle([0, 196, WW, 248], fill=rgba((140, 100, 70)))   # wainscot
        for x in range(0, WW, 20):
            d.rectangle([x + 2, 200, x + 17, 244], outline=rgba((120, 84, 58)))
        d.rectangle([0, 248, WW, H], fill=rgba((110, 76, 56)))
        for y in range(252, H, 9):
            d.line([0, y, WW, y], fill=rgba((96, 64, 46)))
        d.line([0, 248, WW, 248], fill=rgba((70, 48, 36)))
        # framed pictures
        for px in (30, 150, 340):
            d.rectangle([px, 100, px + 30, 124], fill=rgba((90, 60, 40)))
            d.rectangle([px + 3, 103, px + 27, 121], fill=rgba((150, 180, 160)))
            d.polygon([(px + 3, 121), (px + 12, 110), (px + 20, 121)], fill=rgba((80, 120, 90)))
        # the ordinary office door
        self.dx = 250
        dx = self.dx
        d.rectangle([dx - 3, 148, dx + 33, 248], fill=rgba((80, 56, 40)))
        d.rectangle([dx, 152, dx + 30, 248], fill=rgba((168, 120, 80)))
        d.rectangle([dx + 4, 158, dx + 26, 196], outline=rgba((140, 98, 64)))
        d.rectangle([dx + 4, 204, dx + 26, 242], outline=rgba((140, 98, 64)))
        d.rectangle([dx + 24, 198, dx + 28, 206], fill=rgba((200, 170, 90)))
        d.point((dx + 26, 205), fill=rgba((40, 30, 20)))
        bg.alpha_composite(text_img("B-12", (60, 40, 30)), (dx + 5, 140))
        # a plant and a bench
        d.rectangle([90, 226, 104, 248], fill=rgba((150, 80, 50)))
        d.ellipse([84, 200, 110, 230], fill=rgba((60, 120, 70)))
        d.rectangle([180, 232, 220, 236], fill=rgba((90, 60, 40)))
        d.rectangle([184, 236, 186, 248], fill=rgba((90, 60, 40)))
        d.rectangle([214, 236, 216, 248], fill=rgba((90, 60, 40)))
        self.bg = outline(bg)
        self.lamps = [20 + i * 80 for i in range(6)]

    def world(self, t, x, walk, pose='down', open_k=0.0):
        w = self.bg.copy()
        d = DR(w)
        for i, lx in enumerate(self.lamps):           # warm ceiling lamps
            d.ellipse([lx, 52, lx + 20, 58], fill=rgba((255, 236, 190)))
            glow(w, lx + 10, 58, 26, (255, 220, 160), 0.10)
        dx = self.dx
        if open_k > 0:                                # behind the door: blue mist and dark trunks
            d.rectangle([dx, 152, dx + 30, 248], fill=rgba((40, 70, 130)))
            d.rectangle([dx + 6, 152, dx + 10, 248], fill=rgba((16, 26, 50)))
            d.rectangle([dx + 20, 152, dx + 23, 248], fill=rgba((20, 32, 60)))
            d.polygon([(dx, 248), (dx + 30, 248), (dx + 30 + 40 * open_k, 290), (dx - 40 * open_k, 290)],
                      fill=rgba(MIST, int(90 * open_k)))
            glow(w, dx + 15, 210, 40 * open_k + 10, MIST, 0.35 * open_k)
            ww = 30 * (1 - open_k)
            if ww >= 1:
                d.rectangle([dx, 152, dx + ww, 248], fill=rgba((168, 120, 80)))
                d.line([dx + ww, 152, dx + ww, 248], fill=rgba(OUT[:3]))
            r = rng(int(t * 6))
            for i in range(int(30 * open_k)):          # mist pouring out across the floor
                u = (t * 0.4 + i / 30) % 1
                mx = dx + 15 + (r.uniform(-1, 1)) * 70 * u
                d.ellipse([mx - 4, 250 + u * 30, mx + 4, 254 + u * 30], fill=rgba(MIST, int(110 * (1 - u))))
        if walk:
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        else:
            spr, _ = doctor(front=pose, prop=None if pose == 'cast' else 'bag', blink=auto_blink(t, 2.6),
                            mouth='open' if open_k > 0.3 else 'neutral')
        ground_shadow(w, x + 18, 249, 18, light_x=dx + 15 if open_k > 0 else None)
        paste(w, spr, x, 249 - 64)
        if not walk and pose == 'cast':
            held_key(w, x, 249, t)
        camx = clamp(x + 18 - W / 2 + 30, 0, self.WW - W)
        img = w.crop((int(camx), 0, int(camx) + W, H))
        dl = DR(img)
        for k in range(3):                            # foreground coat rack / pillars, parallax x1.8
            px = (k * 170 + 40 - camx * 1.8) % 510 - 60
            dl.rectangle([px, 0, px + 14, H], fill=rgba((52, 36, 28)))
            dl.rectangle([px + 2, 0, px + 4, H], fill=rgba((76, 54, 40)))
        return img

    def keyhole(self, t):
        """POV: the brass plate, the blue key slides in and turns."""
        tt = t - 2.8
        img = dither_grad(W, H, [(0, (176, 126, 84)), (1, (140, 98, 64))], 8)
        d = DR(img)
        for y in range(0, H, 14):
            d.line([0, y + int(math.sin(y) * 2), W, y], fill=rgba((156, 110, 72)))
        d.rounded_rectangle([60, 80, 120, 250], radius=8, fill=rgba((200, 170, 90)))
        d.rounded_rectangle([64, 84, 116, 246], radius=6, fill=rgba((222, 194, 110)))
        d.ellipse([80, 170, 100, 190], fill=rgba((30, 22, 18)))
        d.polygon([(84, 186), (96, 186), (100, 214), (80, 214)], fill=rgba((30, 22, 18)))
        ins = ease(tt / 0.8)
        turn = ease((tt - 1.1) / 0.4)
        if tt >= 1.1:
            once('turn', 'key', t=2.8 + 1.1)
            once('clunk', 'clank', t=2.8 + 1.45)
        # key seen from behind: the bow, getting bigger as it slides in, then turning (squashed)
        s = lerp(1.6, 1.0, ins)
        bw = 44 * s * (1 - 0.8 * turn) + 8 * turn
        bh = 44 * s
        cx, cy = 90, 192
        d.ellipse([cx - bw / 2, cy - bh - 4, cx + bw / 2, cy - 4], fill=rgba(KEY))
        d.ellipse([cx - bw / 4, cy - bh * 0.75 - 4, cx + bw / 4, cy - bh * 0.25 - 4], fill=rgba((222, 194, 110)))
        d.rectangle([cx - 3 * s, cy - 6, cx + 3 * s, cy + 4], fill=rgba(KEY_D))
        d.line([cx - bw / 2 + 3, cy - bh * 0.6, cx - bw / 2 + 3, cy - bh * 0.3], fill=rgba(KEY_L))
        glow(img, cx, cy - 20, 30, KEY_L, 0.12)
        img = shake(img, t, 1) if 1.4 < tt < 1.6 else img
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.35, 'tension': 0.0}
        cam = None
        dx = self.dx
        if t < 2.8:                                   # travelling along the corridor
            x = lerp(40, dx - 30, t / 2.8)
            img = self.world(t, x, True)
            caption(layer, "BUREAU B-12, SITE-##", 0.4, t, y=22, accent=WOOD)
        elif t < 4.6:                                 # POV on the lock
            img = self.keyhole(t)
            caption(layer, "ELLE TOURNE...", 3.2, t, y=286, accent=KEY)
        else:                                         # the door opens: blue light, mist pours out
            k = ease((t - 4.9) / 1.0)
            if t >= 4.9:
                once('open', 'creak', t=4.9)
                once('whoosh', 'whisper', t=4.9)
            img = self.world(t, dx - 30, False, pose='cast' if t < 4.9 else 'down', open_k=k)
            cam = (1 + 0.35 * ease((t - 4.9) / 3.0), 120, 210)
            fxd['tension'] = 0.25 * k
            caption(layer, "PAS LA PIÈCE PRÉVUE", 5.6, t, y=22, accent=MIST, glitch=True)
        return img, cam, layer, fxd


# ============================================================ S4 THE FOREST: low angle, the door slams, an endless wall
class E4:
    dur = 9.0

    def __init__(self):
        sky = dither_grad(W, H, [(0, (8, 12, 30)), (0.5, (20, 34, 70)), (1, (50, 80, 130))], 12)
        d = DR(sky)
        r = rng(4)
        for i in range(40):
            d.point((r.randrange(W), r.randrange(0, 140)), fill=rgba((180, 200, 240)))
        self.sky = sky
        # wide shot: clearing, path vanishing between trees, concrete wall on the left with the door
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        r = rng(41)
        for x in range(30, W, 11):                    # far trees (pale in the mist)
            h = r.randint(120, 170)
            tree(bd, x, 230, 4, h, (40, 60, 100), seed=x)
        bd.rectangle([0, 228, W, H], fill=rgba((26, 40, 46)))
        for i in range(200):
            bd.point((r.randrange(W), r.randrange(232, H)), fill=rgba((40, 60, 60)))
        bd.polygon([(30, 300), (110, 300), (100, 232), (92, 232)], fill=rgba((96, 84, 70)))   # the 80 cm path
        for i in range(60):
            bd.point((r.uniform(40, 104), r.uniform(240, 300)), fill=rgba((120, 106, 88)))
        for x in (60, 150, 170):                      # near trees
            tree(bd, x, 300 if x != 60 else 236, 9, 300, (12, 18, 30), (30, 44, 70), seed=x)
        self.far = outline(b, rgba((8, 12, 22)))
        w = new(W, H)
        wd = DR(w)
        concrete(wd, 0, 0, 32, 300, 3)
        wd.rectangle([32, 0, 34, 300], fill=rgba(CONC_D))
        wd.rectangle([6, 200, 30, 296], fill=rgba((150, 110, 74)))
        wd.rectangle([22, 246, 26, 252], fill=rgba((200, 170, 90)))
        self.wall = outline(w)

    def lowangle(self, t):
        img = self.sky.copy()
        d = DR(img)
        d.ellipse([110, 30, 128, 48], fill=rgba((210, 220, 245)))
        glow(img, 119, 39, 40, (180, 200, 255), 0.12)
        for k in range(-4, 5):                        # trunks converging upward: we look UP
            bx = 90 + k * 34
            tx = 90 + k * 9 + math.sin(t * 0.6 + k) * 2
            col = (12, 18, 30) if k % 2 else (24, 34, 56)
            d.polygon([(bx - 9, H), (bx + 9, H), (tx + 2, -10), (tx - 2, -10)], fill=rgba(col))
        mist_bands(img, t, 160, 320, 9, alpha=60, speed=5, seed=1)
        return img

    def wide(self, t, door_k, dx, pose='down', rattle=False):
        img = self.sky.copy()
        img.alpha_composite(self.far)
        mist_bands(img, t, 170, 240, 6, alpha=50, seed=2)
        img.alpha_composite(self.wall)
        d = DR(img)
        if door_k > 0:                                # the door, open: a warm rectangle of the old corridor
            d.rectangle([6, 200, 30, 296], fill=rgba(WARM))
            glow(img, 18, 250, 30 * door_k, WARM, 0.3 * door_k)
            ww = 24 * (1 - door_k)
            d.rectangle([6, 200, 6 + ww, 296], fill=rgba((150, 110, 74)))
        if dx is not None:
            if pose == 'walk':
                spr, _ = doctor(phase=(dx / 26.0) % 1, prop='bag')
            else:
                spr, _ = doctor(front=pose, prop='bag' if pose == 'down' else None, blink=auto_blink(t, 2.2),
                                mouth='open' if pose != 'down' else 'neutral')
                if pose == 'cast':
                    spr = spr.transpose(FLIP)
            ox = (1 if int(t * 20) % 2 else -1) if rattle else 0
            ground_shadow(img, dx + 18, 297, 18, light_x=18)
            paste(img, spr, dx + ox, 297 - 64)
        mist_bands(img, t, 270, 320, 5, alpha=70, speed=9, seed=3)
        snow_layers(img, t, 44, dens=0.25)            # spores drifting
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.55, 'tension': 0.1}
        cam = None
        if t < 2.6:                                   # low angle: the forest towers over us
            img = self.lowangle(t)
            cam = (1 + 0.1 * t / 2.6, 90, 160)
            caption(layer, "SCP-860-1", 0.5, t, y=22, accent=MIST)
            if t > 0.8:
                once('owl', 'whisper', t=0.8)
        elif t < 4.8:                                 # wide: he steps out... SLAM behind him
            tt = t - 2.6
            dk = 1 - ease((tt - 1.0) / 0.15)
            dx = lerp(8, 44, ease(tt / 1.0))
            if tt >= 1.15:
                once('slam', 'slam', t=2.6 + 1.15)
            img = self.wide(t, dk, dx, 'walk' if tt < 1.0 else 'down')
            if 1.15 < tt < 1.5:
                img = shake(img, t, 2)
                fxd['tension'] = 0.6
            caption(layer, "BRUME BLEUE", 0.2 + 2.6, t, y=286, accent=MIST)
        elif t < 7.0:                                 # x2 on the wall: he rattles the door, locked; the wall never ends
            tt = t - 4.8
            rat = 0.4 < tt < 1.2
            if tt > 0.4:
                once('r1', 'clank', t=4.8 + 0.45)
                once('r2', 'clank', t=4.8 + 0.85)
            img = self.wide(t, 0, 30, 'cast', rattle=rat)
            img = crop2(img, 0, int(lerp(150, 40, ease((tt - 1.2) / 0.8))), 90, 160)
            caption(layer, "UN MUR SANS FIN", 1.4 + 4.8, t, y=22, accent=CONC, glitch=True)
            fxd['tension'] = 0.3
        else:                                         # his face in the blue, slow push-in
            tt = t - 7.0
            img = dither_grad(W, H, [(0, (10, 16, 36)), (1, (30, 50, 90))], 8)
            mist_bands(img, t, 200, 320, 6, alpha=70, seed=4)
            paste(img, portrait(brow='frown', blink=auto_blink(tt, 2.8, 0.5), mouth='neutral'), (W - 100) // 2 - 4, H - 142)
            mist_bands(img, t + 3, 280, 320, 4, alpha=60, seed=5)
            cam = (1 + 0.25 * ease(tt / 3.5), 88, 220)
            once('breath', 'breath', t=7.0)
            fxd['tension'] = 0.25
        return img, cam, layer, fxd


# ============================================================ S5 THE PATH: travelling, eyes, a voice, footprints leaving the path
class E5:
    dur = 10.0
    WW = 600

    def __init__(self):
        WW = self.WW
        far = new(WW, H)
        d = ImageDraw.Draw(far)
        r = rng(51)
        for x in range(0, WW, 9):
            tree(d, x, 240, 4, r.randint(150, 230), (34, 52, 92), seed=x + 1)
        self.far = far
        mid = new(WW, H)
        d = ImageDraw.Draw(mid)
        for x in range(10, WW, 37):
            tree(d, x + r.randint(-6, 6), 250, 7, 260, (18, 28, 50), (34, 48, 80), seed=x + 2)
        self.mid = outline(mid, rgba((8, 12, 22)))
        gr = new(WW, H)
        d = ImageDraw.Draw(gr)
        d.rectangle([0, 248, WW, H], fill=rgba((22, 36, 42)))
        d.rectangle([0, 256, WW, 270], fill=rgba((96, 84, 70)))       # the footpath
        for i in range(500):
            d.point((r.uniform(0, WW), r.uniform(256, 270)), fill=rgba((120, 106, 88)))
            d.point((r.uniform(0, WW), r.uniform(272, H)), fill=rgba((34, 54, 58)))
        for x in range(0, WW, 13):                    # ferns
            d.line([x, 256, x - 3, 250], fill=rgba((30, 60, 60)))
            d.line([x, 256, x + 3, 251], fill=rgba((30, 60, 60)))
        # footprints leaving the path into the trees (around x=360), then nothing
        for k in range(8):
            fxp, fy = 336 + k * 6, 266 - k * 3 + (k % 2) * 2
            d.rectangle([fxp, fy, fxp + 2, fy + 1], fill=rgba((30, 24, 22)))
            d.point((fxp + 3, fy), fill=rgba((30, 24, 22)))
        self.ground = gr
        self.sky = dither_grad(W, H, [(0, (8, 12, 28)), (1, (30, 50, 90))], 10)

    def view(self, t, x, mode='walk', eyes_a=0, face=1):
        camx = clamp(x + 18 - W / 2, 0, self.WW - W)
        img = self.sky.copy()
        img.alpha_composite(self.far.crop((int(camx * 0.4), 0, int(camx * 0.4) + W, H)))
        mist_bands(img, t, 150, 230, 6, alpha=50, seed=6)
        img.alpha_composite(self.mid.crop((int(camx * 0.7), 0, int(camx * 0.7) + W, H)))
        d = DR(img)
        if eyes_a > 0:                                # eyes in the dark, between the trunks
            bl = int(t * 3) % 5 == 0
            if not bl:
                eyes(d, img, 132, 196, eyes_a)
                eyes(d, img, 28, 214, int(eyes_a * 0.6))
        img.alpha_composite(self.ground.crop((int(camx), 0, int(camx) + W, H)))
        d = DR(img)
        sx = x - camx
        if mode == 'walk':
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        else:
            spr, _ = doctor(front='down', prop='bag', blink=auto_blink(t, 2.4), mouth='open' if mode == 'scared' else 'neutral')
        if face < 0:
            spr = spr.transpose(FLIP)
        ground_shadow(img, sx + 18, 264, 16)
        paste(img, spr, sx, 264 - 64)
        mist_bands(img, t, 250, 300, 6, alpha=60, speed=8, seed=7)
        dl = DR(img)
        for k in range(3):                            # big foreground trunks, parallax x1.8
            px = (k * 220 - camx * 1.8) % 660 - 60
            dl.rectangle([px, 0, px + 22, H], fill=rgba((6, 8, 16)))
            dl.rectangle([px + 3, 0, px + 5, H], fill=rgba((20, 26, 44)))
        snow_layers(img, t, 55, dens=0.25)
        return img, camx

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.6, 'tension': 0.15}
        cam = None
        if t < 2.8:                                   # walking the path
            img, _ = self.view(t, lerp(20, 150, t / 2.8))
            caption(layer, "LE SENTIER - 80 CM", 0.4, t, y=22, accent=MIST)
        elif t < 4.6:                                 # jump cut: he stops; eyes; a howl
            once('howl', 'reveal', t=3.0)
            once('howl2', 'whisper', t=3.1)
            img, _ = self.view(t, 220, 'stop', eyes_a=int(255 * ease((t - 3.0) / 0.5)))
            if 3.0 < t < 3.35:
                img = shake(img, t, 2)
            caption(layer, "UN HURLEMENT", 3.1, t, y=286, accent=P['red'], glitch=True)
            fxd['tension'] = 0.55
        elif t < 6.2:                                 # silent close-up: a voice calls him
            tt = t - 4.6
            img = dither_grad(W, H, [(0, (8, 12, 28)), (1, (26, 40, 76))], 8)
            mist_bands(img, t, 220, 320, 6, alpha=70, seed=8)
            paste(img, portrait(brow='raise', blink=False, mouth='neutral', bubble='?' if tt > 0.8 else None),
                  (W - 100) // 2 - 4, H - 142)
            once('call', 'whisper', t=4.7)
            once('call2', 'whisper', t=5.4)
            cam = (1 + 0.12 * tt, 90, 220)
            caption(layer, "QUELQU'UN APPELLE ?", 4.8, t, y=22, accent=MIST)
            fxd['tension'] = 0.3
        elif t < 8.2:                                 # cut-in: footprints leave the path... and stop
            img, camx = self.view(t, 300, 'stop', face=-1)
            img = crop2(img, int(330 - camx) - 6, 210, 60, 107)
            caption(layer, "DISPARUE 7 MOIS", 6.4, t, y=286, accent=P['red'], glitch=True)
            fxd['tension'] = 0.5
            once('drip', 'drip', t=6.6)
        else:                                         # he walks on, faster; the eyes behind him
            tt = t - 8.2
            x = min(300 + 34 * tt, self.WW - 40)
            img, _ = self.view(t, x, 'walk', eyes_a=180)
            caption(layer, "NE QUITTE PAS LE CHEMIN", 8.4, t, y=22, accent=MIST)
            fxd['tension'] = 0.4
        return img, cam, layer, fxd


# ============================================================ S6 THE WAY OUT: a second door, warm light, relief
class E6:
    dur = 6.4

    def __init__(self):
        sky = dither_grad(W, H, [(0, (8, 12, 30)), (1, (36, 56, 100))], 10)
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        for x in range(-4, 120, 12):
            tree(bd, x, 248, 5, 200 + (x * 7) % 50, (26, 40, 72), seed=x + 9)
        bd.rectangle([0, 248, W, H], fill=rgba((22, 36, 42)))
        bd.polygon([(0, 256), (140, 256), (140, 270), (0, 270)], fill=rgba((96, 84, 70)))
        self.bg = sky
        self.bg.alpha_composite(outline(b, rgba((8, 12, 22))))
        w = new(W, H)
        wd = DR(w)
        concrete(wd, 140, 0, W, 300, 6)
        wd.rectangle([138, 0, 140, 300], fill=rgba(CONC_D))
        wd.rectangle([146, 172, 172, 270], fill=rgba((150, 110, 74)))
        wd.rectangle([148, 216, 152, 222], fill=rgba((200, 170, 90)))
        self.bg.alpha_composite(outline(w))

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        layer = new(W, H)
        mist_bands(img, t, 180, 250, 6, alpha=45, seed=9)
        k = ease((t - 2.8) / 0.8)
        if t >= 2.8:
            once('open', 'creak', t=2.8)
        # warm light around the closed door, then pouring out
        glow(img, 159, 220, 20 + 40 * k, WARM, 0.12 + 0.35 * k)
        d.line([146, 172, 146, 270], fill=rgba(WARM, 120))
        if k > 0:
            d.rectangle([146, 172, 172, 270], fill=rgba(WARM))
            ww = 26 * (1 - k)
            d.rectangle([172 - ww, 172, 172, 270], fill=rgba((150, 110, 74)))
            d.polygon([(146, 270), (172, 270), (172, 300), (100 - 30 * k, 300)], fill=rgba(WARM, int(90 * k)))
        if t < 2.2:
            x = lerp(-30, 100, t / 2.2)
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        elif t < 4.2:
            x = 100
            spr, _ = doctor(front='thumb' if t > 3.0 else 'down', prop=None if t > 3.0 else 'bag',
                            mouth='smile', blink=auto_blink(t, 2.0), bob=1 if 2.2 < t < 2.35 else 0)
            if t > 3.0:
                once('ok', 'boing', t=3.0)
        else:
            x = lerp(100, 140, ease((t - 4.2) / 1.2))
            spr, _ = doctor(phase=(x / 26.0) % 1, prop='bag')
        fade = clamp((t - 4.8) / 0.8)
        if fade > 0:
            a = np.array(spr).astype(np.float32)
            a[:, :, :3] = a[:, :, :3] * (1 - fade) + np.array(WARM) * fade
            a[:, :, 3] *= (1 - fade * fade)
            spr = Image.fromarray(a.astype(np.uint8))
        ground_shadow(img, x + 18, 264, 16, light_x=159, strength=int(90 * (1 - fade)))
        paste(img, spr, x, 264 - 64)
        mist_bands(img, t, 260, 310, 4, alpha=60, speed=7, seed=10)
        snow_layers(img, t, 66, dens=0.2)
        caption(layer, "LA SORTIE !", 2.4, t, y=22, accent=WARM)
        cam = (1 + 0.15 * ease((t - 3.0) / 2.5), 130, 220)
        return img, cam, layer, {'vignette': 0.4}


# ============================================================ S7 THE OFFICE: coffee, the key comes back, the lamp dies
class E7:
    dur = 13.0

    def __init__(self):
        bg = new(W, H, rgba((70, 76, 96)))
        d = DR(bg)
        for x in range(0, W, 16):
            d.line([x, 0, x, 236], fill=rgba((64, 70, 90)))
        d.rectangle([0, 236, W, H], fill=rgba((78, 58, 48)))
        for y in range(240, H, 8):
            d.line([0, y, W, y], fill=rgba((66, 48, 40)))
        # window: pale dawn
        d.rectangle([16, 60, 70, 130], fill=rgba((60, 50, 44)))
        d.rectangle([20, 64, 66, 126], fill=rgba((150, 160, 200)))
        d.rectangle([20, 104, 66, 126], fill=rgba((230, 180, 160)))
        d.line([43, 64, 43, 126], fill=rgba((60, 50, 44)), width=2)
        # filing cabinet, the office door on the right
        d.rectangle([150, 150, 176, 236], fill=rgba((110, 96, 80)))
        d.rectangle([150, 152, 176, 154], fill=rgba((90, 78, 64)))
        for y in (170, 196, 222):
            d.rectangle([158, y, 168, y + 2], fill=rgba((180, 170, 150)))
        d.rectangle([110, 140, 140, 236], fill=rgba((150, 108, 72)))
        d.rectangle([113, 144, 137, 236], fill=rgba((170, 124, 84)))
        d.rectangle([132, 186, 135, 192], fill=rgba((200, 170, 90)))
        # desk
        d.rectangle([40, 206, 108, 212], fill=rgba(WOOD))
        d.rectangle([44, 212, 48, 236], fill=rgba(WOOD_D))
        d.rectangle([100, 212, 104, 236], fill=rgba(WOOD_D))
        d.rectangle([52, 198, 70, 206], fill=rgba((240, 236, 220)))   # papers
        d.line([54, 201, 66, 201], fill=rgba((150, 150, 160)))
        d.line([54, 203, 64, 203], fill=rgba((150, 150, 160)))
        self.bg = outline(bg)

    def office(self, t, lamp=1.0, key_k=0.0, mist=0.0, turned=False, look=False):
        img = self.bg.copy()
        d = DR(img)
        # desk lamp
        d.line([96, 206, 92, 184], fill=rgba((40, 40, 50)), width=2)
        d.polygon([(84, 178), (98, 178), (96, 186), (86, 186)], fill=rgba((40, 110, 70)))
        if lamp > 0:
            fl = lamp * (0.92 + 0.08 * math.sin(t * 13))
            d.polygon([(86, 186), (96, 186), (110, 206), (66, 206)], fill=rgba(WARM, int(60 * fl)))
            glow(img, 90, 192, 34, WARM, 0.3 * fl)
        # the key on the desk, materialising
        if key_k > 0:
            ks = key_sprite()
            a = np.array(ks)
            a[:, :, 3] = (a[:, :, 3] * key_k).astype(np.uint8)
            if key_k < 1 and int(t * 20) % 3 == 0:
                a = np.roll(a, 2, axis=1)
            paste(img, Image.fromarray(a), 72, 194)
            glow(img, 85, 200, 12, KEY_L, 0.25 * key_k)
        if mist > 0:                                  # blue mist creeping under the office door
            glow(img, 125, 236, 30 * mist, MIST, 0.25 * mist)
            mist_bands(img, t, 232, 250, 5, alpha=int(80 * mist), speed=4, seed=11)
        # the doctor at his desk with a coffee
        if turned:
            spr, _ = doctor(front='down', mouth='open', blink=False)
        else:
            spr, _ = doctor(front='coffee', prop='coffee', mouth='smile' if not look else 'open',
                            blink=auto_blink(t, 2.7))
            spr = spr.transpose(FLIP)
        x = 6
        ground_shadow(img, x + 18, 237, 18, light_x=90 if lamp > 0 else None)
        paste(img, spr, x, 237 - 64)
        if not turned:
            smoke(img, t, x + 10, 190, 8)
        if lamp < 1:
            img.alpha_composite(new(W, H, (4, 6, 16, int(200 * (1 - lamp)))))
            if key_k > 0:
                glow(img, 85, 200, 14, KEY_L, 0.35)
            if mist > 0:
                glow(img, 125, 240, 34, MIST, 0.22 * mist)
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.4, 'tension': 0.0}
        cam = None
        T_BLACK = 10.6
        T_OFF = 9.0
        if t >= T_BLACK:                              # cut to black, typed « À SUIVRE... »
            typewriter(layer, "À SUIVRE...", T_BLACK + 0.4, t, y=140)
            if t > T_BLACK + 2.2:
                for i, s in enumerate(("SCP-860 : ENMA AI", "SCP WIKI - CC BY-SA 3.0")):
                    c = text_img(s, (150, 144, 160))
                    paste(layer, c, (W - c.width) // 2, 286 + 12 * i)
            return new(W, H, rgba((10, 8, 14))), None, layer, fxd
        if t < 2.8:                                   # morning coffee
            img = self.office(t)
            caption(layer, "UN MATIN, AU BUREAU", 0.4, t, y=22, accent=WARM)
        elif t < 5.0:                                 # x3 on the desk: the key appears out of nowhere
            k = ease((t - 3.0) / 1.0)
            if t >= 3.0:
                once('appear', 'static', t=3.0)
                once('appear2', 'chime', t=3.9)
            img = crop2(self.office(t, key_k=k), 50, 150, 60, 107)
            caption(layer, "LE COFFRE ÉTAIT FERMÉ", 3.4, t, y=286, accent=P['red'], glitch=True)
            fxd['tension'] = 0.4
        elif t < 6.6:                                 # his face: !
            img = new(W, H, rgba((20, 22, 40)))
            glow(img, 150, 260, 70, KEY_L, 0.18)
            paste(img, portrait(brow='raise', blink=False, mouth='open', bubble='!'), (W - 100) // 2 - 4, H - 142)
            img = shake(img, t, 2 if t < 5.4 else 1)
            once('hit', 'hit', t=5.0)
            fxd['tension'] = 0.7
        else:                                         # wide again: mist under the door, the lamp dies, he turns
            tt = t - 6.6
            mist = ease(tt / 2.0)
            lamp = 1.0 if t < T_OFF else 0.0
            if t >= T_OFF:
                once('off', 'switch', t=T_OFF)
            img = self.office(t, lamp=lamp, key_k=1.0, mist=mist, turned=t > T_OFF + 0.5, look=True)
            cam = (1 + 0.2 * ease(tt / 4.0), 80, 210)
            caption(layer, "NE L'ESSAIE PAS.", 6.8, t, y=22, accent=KEY_L)
            fxd['tension'] = 0.3 + 0.3 * (t > T_OFF)
            once('drips', 'drip', t=6.9)
        return img, cam, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("cross", 0.6), ("wipe", 0.5), ("flash", 0.3), ("black", 0.8), ("cross", 0.6), ("door", 0.8)]

SOUND = {
    "surface": ["tile", "tile", "wood", "snow", "snow", "snow", "wood"],
    "ambience": ["hum", "hum", "hum", "forest", "forest", "forest", "hum"],
    "music": [(0, 0.4, "curious"), (2, 2.8, "silence"), (3, 0.2, "dark"), (4, 4.5, "silence"), (4, 6.3, "dark"),
              (5, 2.4, "box"), (6, 4.9, "silence"), (6, 6.6, "dark"), (6, 10.6, "cut")],
    "root": -2,
}

META = {
    "title": "Dr Pixel - Épisode 23 : La clé bleue (SCP-860)",
    "file": "DrPixel-EP023-SCP-860.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et la clé bleue SCP-860",
    "caption": ("Une simple clé bleue... qui ouvre n'importe quelle porte sur une forêt plongée dans la brume 🗝️🌲 "
                "Tu oserais quitter le sentier, toi ? "
                "#scp #scpfoundation #scp860 #pixelart #animation "
                "· SCP-860 par Enma Ai, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, le docteur Pixel descend dans un coffre-fort de la Fondation. Dans une petite boîte en bois dort SCP-860.",
     "say": "Ce soir, le docteur Pixel descend dans un coffre-fort de la Fondation. Dans une petite boîte en bois dort S.C.P. huit six zéro."},
    {"text": "Une simple clé bleu foncé, classée Sûre. Mais parfois, des chiffres apparaissent sur sa lame. Des coordonnées, qui désignent une porte quelque part dans le monde."},
    {"text": "Glisse-la dans la serrure de cette porte, et elle tourne comme la vraie clé. Sauf que derrière, il n'y a pas la pièce prévue."},
    {"text": "Il y a une forêt, un petit sentier, et une brume bleue. Dès que tu entres, la porte se referme, accrochée à un mur de béton sans fin."},
    {"text": "Sur ce sentier, des explorateurs ont entendu un hurlement, puis une voix qui appelle. L'une d'eux a quitté le chemin, et a disparu pendant sept mois."},
    {"text": "Au bout du sentier, une autre porte te ramène enfin là où tu voulais aller. Ouf."},
    {"text": "Et un jour, la clé est apparue toute seule sur le bureau d'un docteur, sans que personne n'ouvre son coffre. Si tu trouves une clé bleue, ne l'essaie pas. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
