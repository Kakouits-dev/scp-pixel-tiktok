"""Dr Pixel - Episode 18: 'Pas plus de deux' (SCP-330, bureau du Dr Kondraki).
SCP-330 by Dr Kondraki, SCP Wiki, CC BY-SA 3.0."""
import math, random
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

STEEL = (200, 208, 222)
STEEL_D = (130, 140, 160)
STEEL_L = (246, 250, 255)
CANDY = [(240, 70, 90), (80, 170, 250), (250, 210, 60), (120, 220, 120), (230, 120, 230), (250, 150, 60)]
WOOD = (122, 78, 50)
WOOD_D = (88, 54, 36)
WOOD_L = (156, 104, 68)
LAMP = (255, 214, 140)
ALERT = (255, 60, 70)


# ============================================================ props
def candy(col, ang=0.0):
    """Wrapped candy, 11x5, twisted ends."""
    img = new(13, 7)
    d = ImageDraw.Draw(img)
    d.polygon([(0, 1), (3, 3), (0, 5)], fill=rgba(col))
    d.polygon([(12, 1), (9, 3), (12, 5)], fill=rgba(col))
    d.ellipse([3, 1, 9, 5], fill=rgba(col))
    d.point((5, 2), fill=rgba((255, 255, 255)))
    out = outline(img)
    if ang:
        out = out.rotate(ang, resample=Image.NEAREST, expand=True)
    return out


def bowl(t, n=9, seed=3, shine=True):
    """SCP-330: small round stainless steel bowl full of wrapped candies, with the taped note. 50x30."""
    img = new(52, 34)
    d = ImageDraw.Draw(img)
    r = rng(seed)
    # candies heap (behind rim)
    for i in range(n):
        cx = 10 + r.uniform(0, 28)
        cy = 6 + r.uniform(0, 7) + abs(cx - 24) * 0.12
        c = candy(CANDY[i % len(CANDY)], r.choice([0, 20, -20, 90]))
        img.alpha_composite(c, (int(cx), int(cy)))
    # bowl body
    d.chord([4, 2, 48, 32], 0, 180, fill=rgba(STEEL))
    d.chord([4, 10, 48, 32], 0, 180, fill=rgba(STEEL_D))
    d.chord([7, 8, 45, 29], 0, 180, fill=rgba(STEEL))
    d.ellipse([3, 14, 49, 20], outline=rgba(STEEL_L))
    d.rectangle([20, 29, 32, 32], fill=rgba(STEEL_D))
    # moving reflection
    if shine:
        sx = 10 + ((t * 0.5) % 1) * 30
        d.line([sx, 20, sx + 3, 26], fill=rgba(STEEL_L))
    # handwritten note taped on the side
    d.polygon([(30, 19), (44, 18), (45, 26), (31, 27)], fill=rgba((255, 250, 220)))
    d.line([32, 21, 42, 20], fill=rgba((60, 80, 180)))
    d.line([32, 23, 40, 23], fill=rgba((60, 80, 180)))
    d.line([41, 23, 42, 23], fill=rgba((230, 60, 60)))
    d.rectangle([35, 17, 39, 19], fill=rgba((230, 230, 200), 200))
    return outline(img)


def snow(img, t, seed, n=60, speed=14, wind=4, area=(0, 0, W, H)):
    d = DR(img)
    r = rng(seed)
    x0, y0, x1, y1 = area
    for i in range(n):
        fx, fy, s = r.uniform(0, 1), r.uniform(0, 1), r.uniform(0.6, 1.4)
        y = y0 + (fy * (y1 - y0) + t * speed * s) % (y1 - y0)
        x = x0 + (fx * (x1 - x0) + math.sin(t * 1.5 + i) * 3 + t * wind) % (x1 - x0)
        c = (240, 246, 255) if s > 1 else (190, 200, 225)
        d.point((x, y), fill=rgba(c))
        if s > 1.2:
            d.point((x + 1, y), fill=rgba(c))


def guard(blink=False):
    img = new(30, 62)
    d = ImageDraw.Draw(img)
    cx, by = 14, 4
    NV, NV2 = (40, 48, 70), (58, 68, 96)
    for hipx in (cx - 2, cx + 2):
        d.rectangle([hipx - 2, by + 36, hipx + 2, by + 52], fill=rgba(NV))
        d.rectangle([hipx - 2, by + 52, hipx + 3, by + 55], fill=rgba((20, 20, 26)))
    d.rounded_rectangle([cx - 8, by + 16, cx + 8, by + 38], radius=3, fill=rgba(NV2))
    d.rectangle([cx - 2, by + 22, cx + 3, by + 26], fill=rgba((230, 200, 80)))
    limb(d, cx + 6, by + 19, 95, 8, -10, 8, 4, NV2)
    limb(d, cx - 6, by + 19, 85, 8, 10, 8, 4, NV)
    d.rectangle([cx - 1, by + 13, cx + 3, by + 16], fill=rgba((150, 100, 70)))
    d.rounded_rectangle([cx - 6, by + 1, cx + 6, by + 14], radius=4, fill=rgba((176, 120, 86)))
    d.rectangle([cx - 7, by, cx + 7, by + 4], fill=rgba(NV))
    d.rectangle([cx, by + 3, cx + 9, by + 4], fill=rgba(NV))
    if not blink:
        d.point((cx + 3, by + 8), fill=rgba(OUT[:3]))
    return outline(img)


# ============================================================ S1 SNOWY OFFICE WING (night)
class E1:
    dur = 6.0

    def __init__(self):
        r = rng(180)
        sky = dither_grad(W, H, [(0, (14, 18, 40)), (0.45, (34, 44, 80)), (0.8, (70, 78, 116)), (1, (90, 96, 130))], 12)
        d = DR(sky)
        for i in range(30):
            d.point((r.randrange(W), r.randrange(0, 110)), fill=rgba((200, 210, 255)))
        # distant snowy hills
        pts = [(0, 200)] + [(x, 176 + r.randint(-8, 8)) for x in range(0, W + 20, 20)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((150, 160, 196)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # brick office wing with pitched snowy roof
        bd.rectangle([18, 120, 162, 252], fill=rgba((120, 64, 58)))
        for y in range(124, 252, 6):
            off = 0 if (y // 6) % 2 else 6
            for x in range(18 + off, 162, 12):
                bd.line([x, y, x, y + 5], fill=rgba((96, 50, 46)))
            bd.line([18, y, 162, y], fill=rgba((104, 56, 50)))
        bd.polygon([(10, 122), (90, 84), (170, 122)], fill=rgba((70, 62, 80)))
        bd.polygon([(10, 122), (90, 84), (170, 122), (162, 118), (90, 90), (18, 118)], fill=rgba((236, 242, 255)))
        # chimney with snow cap
        bd.rectangle([128, 86, 138, 106], fill=rgba((110, 58, 52)))
        bd.rectangle([126, 84, 140, 88], fill=rgba((236, 242, 255)))
        # windows (lit or dark), 3 floors
        self.wins = []
        for row, y in enumerate((132, 166)):
            for x in (28, 58, 108, 138):
                bd.rectangle([x, y, x + 16, y + 20], fill=rgba((44, 40, 56)))
                self.wins.append((x, y))
        # entrance
        bd.rectangle([74, 198, 106, 252], fill=rgba((60, 40, 34)))
        bd.rectangle([78, 202, 102, 252], fill=rgba((255, 220, 150)))
        bd.line([90, 202, 90, 252], fill=rgba((150, 110, 70)))
        bd.rectangle([70, 190, 110, 198], fill=rgba((80, 70, 90)))
        bd.rectangle([70, 188, 110, 190], fill=rgba((236, 242, 255)))
        # plaque
        bd.rectangle([58, 108, 122, 120], fill=rgba((30, 30, 44)))
        b.alpha_composite(text_img("AILE B", (240, 230, 200)), (73, 109))
        # snowy ground
        bd.rectangle([0, 250, W, H], fill=rgba((214, 222, 244)))
        bd.rectangle([0, 250, W, 252], fill=rgba((246, 250, 255)))
        for x in range(0, W, 7):
            bd.point((x + (x % 3), 262 + (x * 7) % 30), fill=rgba((180, 190, 220)))
        # lamp posts
        for lx in (14, 160):
            bd.rectangle([lx, 196, lx + 2, 252], fill=rgba((40, 40, 54)))
            bd.rectangle([lx - 3, 190, lx + 5, 196], fill=rgba((60, 60, 76)))
            bd.rectangle([lx - 3, 188, lx + 5, 189], fill=rgba((236, 242, 255)))
        # pine trees with snow
        for tx in (2, 168):
            for k, w in enumerate((10, 8, 6)):
                y = 232 - k * 10
                bd.polygon([(tx - w + 6, y + 12), (tx + 6, y - 6), (tx + w + 6, y + 12)], fill=rgba((30, 70, 60)))
                bd.line([tx + 6 - w // 2, y + 4, tx + 6, y - 4], fill=rgba((236, 242, 255)))
        self.house = outline(b)

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        img.alpha_composite(self.house)
        # windows light up one by one / flicker
        for i, (x, y) in enumerate(self.wins):
            on = (i in (1, 2, 5, 6)) or (i == 3 and t > 2.0) or (i == 7 and int(t * 1.3 + i) % 3)
            if on:
                d.rectangle([x + 1, y + 1, x + 15, y + 19], fill=rgba((255, 214, 140)))
                d.line([x + 8, y + 1, x + 8, y + 19], fill=rgba((150, 100, 60)))
                d.line([x + 1, y + 10, x + 15, y + 10], fill=rgba((150, 100, 60)))
                if i == 3:  # Kondraki's office: a curious silhouette of a bowl
                    d.chord([x + 4, y + 13, x + 12, y + 21], 180, 360, fill=rgba((120, 120, 140)))
        # chimney smoke
        for i in range(4):
            u = (t * 0.35 + i / 4) % 1
            d.ellipse([131 + math.sin(u * 6 + i) * 4 - u * 4, 80 - u * 50, 137 + u * 6, 84 - u * 50 + u * 4],
                      fill=rgba((180, 186, 210), int(140 * (1 - u))))
        # lamp glow
        for lx in (14, 160):
            glow(img, lx + 1, 194, 12 + math.sin(t * 3 + lx) * 1.5, LAMP, 0.35)
        glow(img, 90, 226, 22, LAMP, 0.25)
        # doctor walks in the snow toward the door, leaving footprints
        if t < 3.2:
            x = lerp(-34, 74, ease_out(t / 3.2))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', blink=(1.0 < t < 1.1))
        else:
            x = 74
            spr, _ = doctor(front='wave' if 3.6 < t < 4.4 else 'down', prop=None if 3.6 < t < 4.4 else 'bag',
                            mouth='smile', blink=(4.8 < t < 4.9))
        for fx in range(-20, int(x) + 10, 9):
            if fx > 0:
                d.rectangle([fx, 253 + (fx // 9) % 2 * 2, fx + 2, 254 + (fx // 9) % 2 * 2], fill=rgba((170, 180, 214)))
        paste(img, spr, x, 252 - 64)
        snow(img, t, 5, n=70)
        # title
        if t < 3.0:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 30, yk) - ease((t - 2.4) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 18", CANDY[0], shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "AILE DES BUREAUX - 23 H", 3.1, t, y=24, accent=CANDY[1])
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=90, cy=226)
        return img


# ============================================================ S2 CORRIDOR TRAVELLING (camera follows)
class E2:
    dur = 6.4
    WORLD = 420

    def __init__(self):
        Wd = self.WORLD
        bg = new(Wd, H, rgba((70, 88, 84)))
        d = DR(bg)
        # wainscot + wallpaper stripes
        for x in range(0, Wd, 8):
            d.line([x, 60, x, 200], fill=rgba((78, 98, 94)))
        d.rectangle([0, 200, Wd, 236], fill=rgba((96, 66, 48)))
        d.line([0, 200, Wd, 200], fill=rgba((130, 92, 64)))
        for x in range(0, Wd, 20):
            d.rectangle([x + 2, 206, x + 17, 231], outline=rgba((80, 54, 40)))
        # checkered floor
        for x in range(0, Wd, 12):
            for y in range(236, H, 12):
                if ((x // 12) + (y // 12)) % 2:
                    d.rectangle([x, y, x + 11, y + 11], fill=rgba((214, 210, 196)))
                else:
                    d.rectangle([x, y, x + 11, y + 11], fill=rgba((60, 60, 72)))
        d.rectangle([0, 0, Wd, 60], fill=rgba((40, 44, 56)))
        # office doors with name plates
        names = ["ARCHIVES", "DR GEARS", "DR CLEF", "", "DR KONDRAKI"]
        for i, nm in enumerate(names):
            x = 40 + i * 76
            if i == 3:  # notice board + clock
                d.rectangle([x - 4, 110, x + 40, 160], fill=rgba((160, 120, 80)))
                for k in range(5):
                    d.rectangle([x + k * 8, 116 + (k % 2) * 10, x + k * 8 + 6, 126 + (k % 2) * 10],
                                fill=rgba(((250, 250, 220), (255, 200, 200), (200, 230, 255))[k % 3]))
                continue
            col = (110, 70, 46) if i < 4 else (140, 40, 50)
            d.rectangle([x, 120, x + 30, 236], fill=rgba(col))
            d.rectangle([x + 4, 126, x + 26, 170], fill=rgba(mix(col, (0, 0, 0), 0.2)))
            d.rectangle([x + 23, 180, x + 26, 183], fill=rgba((230, 200, 90)))
            if nm:
                ti = text_img(nm, (230, 220, 180))
                d.rectangle([x + 15 - ti.width // 2 - 2, 104, x + 15 + ti.width // 2 + 2, 116], fill=rgba((30, 30, 40)))
                bg.alpha_composite(ti, (x + 15 - ti.width // 2, 104))
        # keypad by Kondraki's door
        d.rectangle([382, 160, 390, 172], fill=rgba((40, 40, 50)))
        # potted plant
        d.rectangle([20, 222, 30, 236], fill=rgba((150, 80, 50)))
        d.ellipse([14, 200, 36, 224], fill=rgba((50, 120, 70)))
        self.bg = outline(bg)

    def frame(self, t):
        Wd = self.WORLD
        dx = lerp(-30, 340, ease(clamp(t / 4.4)))
        world = self.bg.copy()
        d = DR(world)
        # ceiling neons, one flickers
        for i, x in enumerate(range(30, Wd, 70)):
            on = not (i == 3 and int(t * 9) % 5 == 0)
            if on:
                d.rectangle([x, 60, x + 30, 63], fill=rgba((230, 255, 240)))
                d.polygon([(x, 64), (x + 30, 64), (x + 44, 200), (x - 14, 200)], fill=rgba((230, 255, 240), 18))
        # keypad LED
        led = (60, 255, 120) if t > 4.8 else ALERT
        d.rectangle([384, 162, 388, 164], fill=rgba(led))
        # guard posted by the door
        world.alpha_composite(guard(blink=(2.2 < t < 2.3)), (398, 236 - 59))
        # doctor walking
        moving = t < 4.4
        if moving:
            spr, _ = doctor(phase=(t * 2.4) % 1, prop='bag')
        else:
            spr, _ = doctor(front='point' if 4.6 < t < 5.2 else 'down', prop=None if 4.6 < t < 5.2 else 'bag',
                            mouth='smile' if t > 5.0 else 'neutral', blink=(5.6 < t < 5.7))
        paste(world, spr, dx, 236 - 64)
        # dust motes
        r = rng(7)
        for i in range(16):
            mx = (r.uniform(0, Wd) + t * 3) % Wd
            my = 80 + (r.uniform(0, 120) + math.sin(t + i) * 4)
            d.point((mx, my), fill=rgba((220, 230, 220), 120))
        cam = clamp(dx - 70, 0, Wd - W)
        img = world.crop((int(cam), 0, int(cam) + W, H))
        caption(img, "ACCÈS NIVEAU 2 REQUIS", 0.5, t, y=24, accent=ALERT)
        if t > 4.8:
            caption(img, "ACCÈS AUTORISÉ", 4.8, t, y=280, accent=(60, 255, 120))
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=150, cy=200)
        return img


# ============================================================ S3 KONDRAKI'S OFFICE: meet SCP-330
def office_bg():
    bg = new(W, H, rgba((150, 120, 96)))
    d = DR(bg)
    # wallpaper diamonds
    for y in range(40, 230, 12):
        for x in range((y // 12) % 2 * 6, W, 12):
            d.point((x, y), fill=rgba((170, 138, 110)))
    d.rectangle([0, 0, W, 40], fill=rgba((90, 70, 60)))
    # window with snowy night
    d.rectangle([108, 56, 168, 124], fill=rgba((60, 40, 30)))
    d.rectangle([112, 60, 164, 120], fill=rgba((24, 30, 60)))
    d.rectangle([112, 108, 164, 120], fill=rgba((200, 210, 240)))
    d.line([138, 60, 138, 120], fill=rgba((60, 40, 30)), width=2)
    d.line([112, 90, 164, 90], fill=rgba((60, 40, 30)), width=2)
    # bookshelf
    d.rectangle([8, 60, 54, 196], fill=rgba(WOOD_D))
    for k, y in enumerate((64, 98, 132, 166)):
        d.rectangle([10, y + 28, 52, y + 31], fill=rgba(WOOD))
        x = 12
        rr = rng(k + 40)
        while x < 50:
            w = rr.randint(3, 5)
            h = rr.randint(18, 26)
            d.rectangle([x, y + 28 - h, x + w - 1, y + 27], fill=rgba(rr.choice([(160, 50, 50), (60, 90, 150), (200, 170, 80), (70, 120, 80), (110, 80, 140)])))
            x += w + 1
    # framed photo (camera) on the wall
    d.rectangle([66, 70, 96, 94], fill=rgba((200, 170, 90)))
    d.rectangle([69, 73, 93, 91], fill=rgba((60, 80, 90)))
    d.rectangle([75, 79, 87, 87], fill=rgba((30, 30, 36)))
    d.ellipse([78, 80, 84, 86], fill=rgba((120, 160, 200)))
    # floor carpet
    d.rectangle([0, 236, W, H], fill=rgba((110, 40, 48)))
    for x in range(0, W, 10):
        d.line([x, 236, x - 10, H], fill=rgba((96, 34, 42)))
    d.line([0, 236, W, 236], fill=rgba((70, 26, 32)))
    # desk
    d.rectangle([60, 196, 176, 204], fill=rgba(WOOD_L))
    d.rectangle([64, 204, 172, 240], fill=rgba(WOOD))
    d.rectangle([140, 208, 168, 238], fill=rgba(WOOD_D))
    for y in (214, 226):
        d.rectangle([150, y, 158, y + 2], fill=rgba((220, 190, 90)))
    # papers + mug on desk
    d.polygon([(70, 194), (90, 192), (92, 196), (72, 197)], fill=rgba((250, 250, 240)))
    d.rectangle([150, 184, 158, 196], fill=rgba((240, 240, 250)))
    d.arc([156, 186, 162, 192], 270, 90, fill=rgba((240, 240, 250)))
    # desk lamp
    d.rectangle([160, 194, 172, 196], fill=rgba((40, 80, 60)))
    d.line([166, 194, 160, 172], fill=rgba((40, 80, 60)), width=2)
    d.polygon([(152, 170), (166, 166), (164, 176)], fill=rgba((40, 120, 80)))
    return outline(bg)


class E3:
    dur = 6.6

    def __init__(self):
        self.bg = office_bg()

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        snow(img, t, 11, n=18, speed=10, area=(112, 60, 164, 108))
        glow(img, 156, 182, 26, LAMP, 0.35)
        # bowl on desk, gentle mysterious pulse
        b = bowl(t)
        paste(img, b, 92, 196 - 30)
        if t > 2.6:
            glow(img, 118, 178, 18 + math.sin(t * 4) * 3, (255, 160, 200), 0.18)
        # door opens on the left, doctor enters, notices the bowl
        dk = ease(t / 0.5) * (1 - ease((t - 1.6) / 0.5))
        d.rectangle([0, 120, 4 + 18 * (1 - dk), 236], fill=rgba((140, 40, 50)))
        x = lerp(-34, 40, ease_out(clamp((t - 0.2) / 1.4)))
        surprised = 2.4 < t < 3.4
        if t < 1.6:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            spr, _ = doctor(front='point' if surprised else ('clip' if t > 4.2 else 'down'),
                            prop='clip' if t > 4.2 else (None if surprised else 'bag'),
                            mouth='open' if surprised else 'smile', bob=-2 if 2.4 < t < 2.6 else 0,
                            blink=(2.0 < t < 2.08 or 5.4 < t < 5.48))
        paste(img, spr, x, 236 - 64)
        if surprised:
            d.rectangle([x + 16, 158, x + 18, 165], fill=rgba(P['red']))
            d.rectangle([x + 16, 167, x + 18, 168], fill=rgba(P['red']))
        # sparkles over candies
        r = rng(int(t * 6))
        for i in range(3):
            sx, sy = r.uniform(98, 140), r.uniform(160, 176)
            d.line([sx - 1, sy, sx + 1, sy], fill=rgba((255, 255, 255)))
            d.line([sx, sy - 1, sx, sy + 1], fill=rgba((255, 255, 255)))
        caption(img, "SCP-330 - CLASSE : SÛR", 0.6, t, y=24, accent=CANDY[0])
        caption(img, "UN BOL DE BONBONS ?", 3.6, t, y=280, accent=CANDY[2])
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S4 CLOSE-UP ON THE NOTE (x2)
class E4:
    dur = 6.4

    def __init__(self):
        self.bg = office_bg()

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        glow(img, 156, 182, 26 + math.sin(t * 2) * 2, LAMP, 0.35)
        b = bowl(t, shine=True)
        paste(img, b, 92, 196 - 30)
        spr, _ = doctor(front='clip', prop='clip', mouth='neutral' if t < 3.4 else 'smile',
                        blink=(1.2 < t < 1.28 or 4.4 < t < 4.48))
        paste(img, spr, 58, 236 - 64)
        # zoom x2 on desk area
        view = img.crop((54, 120, 144, 280)).resize((W, H), Image.NEAREST)
        vd = DR(view)
        # handwritten note card pops up large
        k = ease_out((t - 1.0) / 0.5)
        if k > 0:
            cw, ch = 150, 54
            cy = int(lerp(H, 46, k))
            cx = (W - cw) // 2
            tilt = math.sin(t * 1.5) * 1
            vd.rectangle([cx + 3, cy + 3, cx + cw + 3, cy + ch + 3], fill=rgba((22, 18, 36), 120))
            vd.rectangle([cx, cy, cx + cw, cy + ch], fill=rgba((255, 250, 220)))
            for ly in range(cy + 12, cy + ch, 10):
                vd.line([cx + 4, ly, cx + cw - 4, ly], fill=rgba((200, 210, 240)))
            vd.rectangle([cx + 60, cy - 5, cx + 90, cy + 4], fill=rgba((230, 230, 200), 200))
            l1 = text_img("PAS PLUS DE DEUX,", (50, 70, 170))
            l2 = text_img("SVP !!", (210, 50, 60))
            paste(view, l1, (W - l1.width) // 2, cy + 14 + tilt)
            paste(view, l2, (W - l2.width) // 2, cy + 30 - tilt)
            # little hand-drawn heart
            hx, hy = cx + cw - 22, cy + 32
            vd.point([(hx, hy), (hx + 2, hy), (hx - 1, hy + 1), (hx + 1, hy + 1), (hx + 3, hy + 1),
                      (hx, hy + 2), (hx + 1, hy + 2), (hx + 2, hy + 2), (hx + 1, hy + 3)], fill=rgba((210, 50, 60)))
        # wrapper twinkles
        r = rng(int(t * 5))
        for i in range(4):
            sx, sy = r.uniform(80, 170), r.uniform(150, 200)
            vd.line([sx - 2, sy, sx + 2, sy], fill=rgba((255, 255, 255)))
            vd.line([sx, sy - 2, sx, sy + 2], fill=rgba((255, 255, 255)))
        caption(view, "UN MOT ÉCRIT À LA MAIN", 0.3, t, y=22, accent=CANDY[1])
        if t > 3.6:
            caption(view, "RÈGLE : DEUX MAXIMUM", 3.6, t, y=286, accent=CANDY[0])
        view = iris(view, t, 0.3, opening=True)
        return view


# ============================================================ S5 THE COUNT (and the forbidden third)
class E5:
    dur = 7.4

    def __init__(self):
        self.bg = office_bg()

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        snow(img, t, 11, n=18, speed=10, area=(112, 60, 164, 108))
        glow(img, 156, 182, 26, LAMP, 0.35)
        taken = 0 if t < 1.0 else (1 if t < 2.2 else 2)
        b = bowl(t, n=9 - taken)
        paste(img, b, 92, 196 - 30)
        # doctor picks one, then two candies, pockets them
        reach = (0.7 < t < 1.1) or (1.9 < t < 2.3)
        spr, (hx, hy) = doctor(front='point' if reach else ('thumb' if 2.4 < t < 3.4 else 'down'),
                               mouth='smile' if t < 3.6 else 'open', blink=(3.0 < t < 3.08))
        paste(img, spr, 62, 236 - 64)
        # counter badges
        for i in range(taken):
            c = candy(CANDY[i], 0)
            paste(img, c, 66 + i * 16, 118)
        num = text_img(str(taken) if t < 3.6 else "3 ?", (255, 255, 255) if t < 3.6 else ALERT, shadow=(22, 18, 36), scale=3)
        if t > 1.0:
            paste(img, num, (W - num.width) // 2 + 4, 132)
        # 3.6+ : a shadowy hand creeps toward the bowl from off-screen (silhouette only)
        if t > 3.6:
            k = ease((t - 3.6) / 1.0)
            sh = new(W, H)
            sd = ImageDraw.Draw(sh)
            ex = lerp(W + 10, 132, k)
            sd.line([W + 20, 150, ex, 170], fill=(10, 8, 18, 200), width=6)
            sd.ellipse([ex - 5, 165, ex + 3, 175], fill=(10, 8, 18, 200))
            for f in range(3):
                sd.line([ex - 3, 167 + f * 3, ex - 9, 165 + f * 4], fill=(10, 8, 18, 200), width=2)
            img.alpha_composite(sh)
        # 4.6+ : lights cut out, red alarm, darkness
        if t > 4.6:
            dark = 0.82 if int((t - 4.6) * 12) % 4 else 0.6
            lay = new(W, H, (8, 6, 16, int(255 * dark)))
            img.alpha_composite(lay)
            a = (t - 4.6) * 5
            glow(img, 90, 30, 40 + 14 * abs(math.sin(a)), ALERT, 0.35)
            dd = DR(img)
            dd.rectangle([86, 26, 94, 32], fill=rgba(ALERT))
            # only the bowl's rim glints in the dark, a candy rolls on the carpet
            if t > 5.2:
                rx = lerp(120, 40, ease((t - 5.2) / 1.4))
                c = candy(CANDY[5], (t * 300) % 360)
                paste(img, c, rx, 244)
        if 4.6 < t < 4.72:
            img = letterbox_flash(img, 0.9)
        caption(img, "1 BONBON, 2 BONBONS...", 0.9, t, y=24, accent=CANDY[2])
        if t > 4.8:
            caption(img, "LE 3E EST INTERDIT !", 4.8, t, y=280, accent=ALERT)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=118, cy=180)
        return img


# ============================================================ S6 PORTRAIT CLOSE-UP (the experiment, the reset)
class E6:
    dur = 6.8

    def __init__(self):
        bg = dither_grad(W, H, [(0, (40, 30, 50)), (0.5, (90, 60, 70)), (1, (150, 100, 90))], 10)
        self.bg = bg

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # big wall clock spinning 24h behind
        cx, cy, R = 90, 92, 46
        d.ellipse([cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3], fill=rgba(WOOD_D))
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=rgba((250, 244, 224)))
        for h in range(12):
            a = math.radians(h * 30)
            d.rectangle([cx + math.sin(a) * (R - 5) - 1, cy - math.cos(a) * (R - 5) - 1,
                         cx + math.sin(a) * (R - 5) + 1, cy - math.cos(a) * (R - 5) + 1], fill=rgba((60, 40, 40)))
        spin = ease(clamp((t - 2.6) / 2.6))
        ah = math.radians(spin * 720)
        am = math.radians(spin * 720 * 12)
        d.line([cx, cy, cx + math.sin(ah) * 22, cy - math.cos(ah) * 22], fill=rgba((40, 30, 30)), width=3)
        d.line([cx, cy, cx + math.sin(am) * 36, cy - math.cos(am) * 36], fill=rgba((40, 30, 30)), width=2)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=rgba(CANDY[0]))
        # floating candies drifting
        for i in range(6):
            u = (t * 0.15 + i / 6) % 1
            c = candy(CANDY[i], (t * 60 + i * 50) % 360)
            paste(img, c, 10 + (i * 31) % 160, 300 - u * 330)
        worried = t < 2.6
        pt = portrait(brow='frown' if worried else 'raise', blink=(1.6 < t < 1.7 or 5.2 < t < 5.3),
                      mouth='open' if worried else ('smile' if t > 5.4 else 'neutral'),
                      glint=((t - 3.2) / 0.6) if 3.2 < t < 3.8 else -1.0,
                      bubble='!' if 0.6 < t < 1.6 else None)
        paste(img, pt, (W - pt.width) // 2 - 4, H - pt.height - 32)
        caption(img, "MÊME LES MAINS ARTIFICIELLES", 0.4, t, y=22, accent=ALERT)
        if t > 3.0:
            caption(img, "24 H PLUS TARD : REMISE À 0", 3.0, t, y=292, accent=(60, 255, 120))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S7 GOODBYE (snowy window, à suivre)
class E7:
    dur = 7.6

    def __init__(self):
        self.out = E1()

    def frame(self, t):
        img = self.out.sky.copy()
        d = DR(img)
        img.alpha_composite(self.out.house)
        for i, (x, y) in enumerate(self.out.wins):
            on = i in (1, 2, 3, 5) and not (i == 3 and t > 5.0)
            if on:
                d.rectangle([x + 1, y + 1, x + 15, y + 19], fill=rgba((255, 214, 140)))
                d.line([x + 8, y + 1, x + 8, y + 19], fill=rgba((150, 100, 60)))
                d.line([x + 1, y + 10, x + 15, y + 10], fill=rgba((150, 100, 60)))
            if i == 3:
                # the bowl silhouette stays visible... and glints even after the light goes out
                d.chord([x + 4, y + 13, x + 12, y + 21], 180, 360, fill=rgba((120, 120, 140)))
                if t > 5.4 and int(t * 3) % 2:
                    d.point((x + 8, y + 15), fill=rgba((255, 160, 200)))
        for lx in (14, 160):
            glow(img, lx + 1, 194, 12 + math.sin(t * 3 + lx) * 1.5, LAMP, 0.35)
        # doctor leaves, waving, eating one candy
        if t < 3.6:
            x = 80
            spr, _ = doctor(front='wave' if int(t * 3) % 2 else 'thumb', mouth='smile', blink=(1.4 < t < 1.5))
        else:
            x = lerp(80, -44, ease((t - 3.6) / 2.2))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
            spr = spr.transpose(FLIP)
        paste(img, spr, x, 252 - 64)
        if t < 3.6:  # the two candies above his head
            for i in range(2):
                c = candy(CANDY[i], 0)
                paste(img, c, x + 6 + i * 14, 172 + math.sin(t * 4 + i) * 2)
        snow(img, t, 5, n=70)
        if t > 4.6:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.6) * 3) % 2 == 0 or t > 5.4:
                paste(img, ts, (W - ts.width) // 2, 50)
        caption(img, "2 BONBONS ET 2 MAINS !", 0.4, t, y=22, accent=CANDY[2])
        c1 = text_img("SCP-330 : DR KONDRAKI", (240, 236, 230))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (240, 236, 230))
        for c, y in ((c1, 286), (c2, 298)):
            dd = DR(img)
            dd.rectangle([(W - c.width) // 2 - 2, y + 1, (W + c.width) // 2 + 1, y + 11], fill=rgba((22, 18, 36), 170))
            paste(img, c, (W - c.width) // 2, y)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=74, cy=152)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 18 : Pas plus de deux (SCP-330)",
    "file": "DrPixel-EP018-SCP-330.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et le bol SCP-330",
    "caption": ("Un bol de bonbons en libre-service... mais gare à celui qui en prend un de trop 🍬 "
                "Et toi, tu t'arrêterais à deux ? "
                "#scp #scpfoundation #scp330 #pixelart #animation "
                "· SCP-330 par Dr Kondraki, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Cette nuit, sous la neige, le docteur Pixel est appelé dans l'aile des bureaux de la Fondation SCP. Pas de bunker, cette fois.",
     "say": "Cette nuit, sous la neige, le docteur Pixel est appelé dans l'aile des bureaux de la Fondation S.C.P. Pas de bunker, cette fois."},
    {"text": "Au bout du couloir, une porte protégée par une accréditation de niveau deux. Le bureau du docteur Kondraki."},
    {"text": "Son patient du jour est posé sur le bureau. SCP-330, classe Sûr. Un petit bol en inox, rempli de bonbons emballés.",
     "say": "Son patient du jour est posé sur le bureau. S.C.P. trois trois zéro, classe Sûr. Un petit bol en inox, rempli de bonbons emballés."},
    {"text": "Sur le côté, un mot écrit à la main. N'en prenez pas plus de deux, s'il vous plaît !"},
    {"text": "Un bonbon, deux bonbons, aucun souci. Mais celui qui ose en prendre un troisième perd aussitôt ses deux mains, et personne ne sait comment."},
    {"text": "Même un sujet aux mains artificielles a dû les retirer de force, pris de brûlures. Puis, au bout de vingt-quatre heures, le compteur repart à zéro."},
    {"text": "Le docteur repart avec deux bonbons, et ses deux mains. Et toi, tu en prendrais combien ? Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
