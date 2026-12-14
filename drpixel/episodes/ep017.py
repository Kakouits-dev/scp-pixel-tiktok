"""Dr Pixel - Episode 17: 'La machine à café' (SCP-294, salle de pause du 2e étage).
SCP-294 by Arcibi, SCP Wiki, CC BY-SA 3.0."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

CREAM = (230, 216, 186)
CREAM_D = (190, 172, 140)
CREAM_DD = (150, 132, 104)
PANEL = (52, 46, 58)
SCREEN = (20, 44, 36)
SCR_TXT = (120, 255, 170)
COFFEE = (110, 66, 38)
COFFEE_L = (160, 104, 60)
GOLD = (255, 200, 60)
GOLD_L = (255, 244, 170)
WALL = (246, 214, 150)
WALL_D = (226, 190, 124)
FLOOR = (150, 110, 84)
FLOOR_D = (128, 92, 70)

MX, MY = 96, 158          # machine position in the break room (sprite top-left)
FLOOR_Y = 240


# ============================================================ helpers
def machine(t, screen='idle', cup=0.0, fill=0.0, liquid=COFFEE, empty=False, dim=False):
    """SCP-294: a plain coffee vending machine. 46x84 sprite.
    screen: 'idle' | 'typing' | 'ok' | 'empty' ; cup: 0..1 cup drop ; fill: 0..1 liquid level."""
    img = new(46, 84)
    d = DR(img)
    # body
    d.rounded_rectangle([1, 1, 44, 82], radius=3, fill=rgba(CREAM))
    d.rectangle([36, 3, 44, 80], fill=rgba(CREAM_D))
    d.rectangle([1, 76, 44, 82], fill=rgba(CREAM_DD))
    # header band with logo
    d.rectangle([3, 3, 42, 11], fill=rgba((150, 40, 46)))
    img.alpha_composite(text_img("294", (255, 236, 200)), (13, 1))
    # backlit coffee picture (right column)
    lit = 0.5 + 0.5 * math.sin(t * 2.2) if not dim else 0.2
    d.rectangle([27, 14, 41, 40], fill=rgba(mix((120, 70, 40), (255, 200, 120), lit * 0.6 + 0.2)))
    d.rectangle([30, 26, 38, 36], fill=rgba((250, 250, 245)))
    d.rectangle([30, 26, 38, 28], fill=rgba(COFFEE))
    for i in range(2):
        u = (t * 0.8 + i * 0.5) % 1
        d.point((32 + i * 3, 24 - u * 6), fill=rgba((255, 255, 255)))
    # screen
    d.rectangle([3, 14, 25, 23], fill=rgba(PANEL))
    d.rectangle([4, 15, 24, 22], fill=rgba(SCREEN if screen != 'empty' else (50, 18, 20)))
    if screen == 'idle':
        if int(t * 2) % 2:
            d.rectangle([6, 17, 7, 20], fill=rgba(SCR_TXT))
    elif screen == 'typing':
        n = int(t * 8) % 7 + 1
        for i in range(n):
            d.rectangle([6 + i * 2, 18, 6 + i * 2, 20], fill=rgba(SCR_TXT))
    elif screen == 'ok':
        d.line([9, 19, 11, 21, 18, 16], fill=rgba(SCR_TXT))
    elif screen == 'empty':
        if int(t * 2) % 2:
            d.rectangle([12, 17, 16, 20], fill=rgba((255, 70, 70)))
    # keypad (QWERTY touch pad)
    d.rectangle([3, 26, 19, 40], fill=rgba(PANEL))
    for r in range(3):
        for c in range(4):
            on = (screen == 'typing' and (int(t * 9) + r * 4 + c) % 11 == 0)
            d.rectangle([5 + c * 4, 28 + r * 4, 6 + c * 4, 29 + r * 4],
                        fill=rgba((255, 255, 200) if on else (170, 170, 186)))
    # coin slot
    d.rectangle([21, 27, 24, 38], fill=rgba((96, 96, 110)))
    d.rectangle([22, 28, 23, 33], fill=rgba((20, 18, 24)))
    d.rectangle([21, 35, 24, 37], fill=rgba((230, 70, 70) if empty else (70, 220, 110)))
    # dispensing alcove
    d.rectangle([12, 46, 34, 70], fill=rgba((30, 26, 34)))
    d.rectangle([13, 47, 33, 49], fill=rgba((70, 66, 76)))
    d.rectangle([12, 68, 34, 70], fill=rgba((120, 120, 132)))  # drip grid
    for gx in range(13, 34, 3):
        d.point((gx, 69), fill=rgba((60, 60, 70)))
    if cup > 0:
        cy = int(lerp(50, 58, ease_out(cup)))
        # liquid stream
        if 0 < fill < 1:
            d.rectangle([22, 50, 23, cy + 2], fill=rgba(liquid))
            if liquid == GOLD:
                glow(img, 23, 60, 10, GOLD, 0.35)
        d.polygon([(18, cy), (28, cy), (27, cy + 10), (19, cy + 10)], fill=rgba((248, 246, 240)))
        d.rectangle([19, cy + 3, 27, cy + 4], fill=rgba((150, 40, 46)))
        if fill > 0:
            lv = int(round(fill * 7))
            if lv > 0:
                top = cy + 10 - lv
                d.rectangle([20, top, 26, cy + 9], fill=rgba(liquid))
                d.rectangle([20, top, 26, top], fill=rgba(COFFEE_L if liquid == COFFEE else GOLD_L))
    # vents
    for vy in range(73, 76, 2):
        d.line([6, vy, 30, vy], fill=rgba(CREAM_DD))
    out = outline(img)
    if dim:
        a = np.array(out).astype(np.float32)
        a[:, :, :3] *= 0.62
        out = Image.fromarray(a.astype(np.uint8))
    return out


def agent(blink=False, yawn=False, look=1):
    """Level-3 guard: navy uniform, peaked cap, earpiece. 28x60, faces right if look=1."""
    img = new(28, 60)
    d = ImageDraw.Draw(img)
    cx, by = 13, 3
    NV, NV2, NV3 = (38, 46, 84), (54, 64, 110), (24, 28, 52)
    for hx in (cx - 2, cx + 2):
        d.rectangle([hx - 2, by + 34, hx + 2, by + 51], fill=rgba(NV3))
        d.rectangle([hx - 2, by + 51, hx + 3, by + 54], fill=rgba((18, 16, 20)))
    d.rounded_rectangle([cx - 7, by + 15, cx + 7, by + 36], radius=3, fill=rgba(NV2))
    d.rectangle([cx - 7, by + 30, cx + 7, by + 32], fill=rgba((30, 28, 30)))           # belt
    d.rectangle([cx - 1, by + 30, cx + 1, by + 32], fill=rgba((220, 190, 80)))
    d.rectangle([cx + 2, by + 18, cx + 5, by + 21], fill=rgba((220, 190, 80)))         # badge
    d.line([cx, by + 15, cx, by + 29], fill=rgba(NV))
    limb(d, cx - 6, by + 18, 95, 8, 8, 8, 4, NV)
    if yawn:
        limb(d, cx + 6, by + 18, -40, 7, -110, 7, 4, NV2)
    else:
        limb(d, cx + 6, by + 18, 85, 8, -12, 8, 4, NV2)
    # head
    d.rectangle([cx - 2, by + 11, cx + 2, by + 15], fill=rgba((176, 120, 86)))
    d.rounded_rectangle([cx - 6, by + 1, cx + 6, by + 13], radius=4, fill=rgba((196, 140, 100)))
    # cap
    d.rectangle([cx - 7, by - 1, cx + 6, by + 3], fill=rgba(NV))
    d.rectangle([cx - 2, by + 2, cx + 9, by + 4], fill=rgba(NV3))
    d.rectangle([cx - 1, by, cx + 1, by + 1], fill=rgba((220, 190, 80)))
    # eye / mouth
    if blink or yawn:
        d.line([cx + 2, by + 7, cx + 4, by + 7], fill=rgba(OUT[:3]))
    else:
        d.rectangle([cx + 3, by + 6, cx + 4, by + 8], fill=rgba(OUT[:3]))
    if yawn:
        d.ellipse([cx + 2, by + 9, cx + 5, by + 12], fill=rgba((120, 40, 40)))
    else:
        d.line([cx + 3, by + 10, cx + 5, by + 10], fill=rgba((140, 90, 70)))
    # earpiece wire
    d.line([cx - 5, by + 7, cx - 6, by + 16], fill=rgba((20, 20, 24)))
    out = outline(img)
    return out if look > 0 else out.transpose(FLIP)


def steam(d, x, y, t, n=3, h=16, col=(255, 255, 255), a=150):
    for i in range(n):
        u = (t * 0.7 + i / n) % 1
        sx = x + math.sin(u * 6 + i * 2) * 2 + i - n // 2
        d.point((sx, y - u * h), fill=rgba(col, int(a * (1 - u))))


def build_breakroom():
    bg = new(W, H, rgba(WALL))
    d = DR(bg)
    # wallpaper stripes
    for x in range(0, W, 10):
        d.rectangle([x, 30, x + 4, FLOOR_Y], fill=rgba(WALL_D))
    # ceiling + cornice
    d.rectangle([0, 0, W, 30], fill=rgba((236, 232, 222)))
    d.rectangle([0, 30, W, 33], fill=rgba((196, 160, 110)))
    # wainscot
    d.rectangle([0, 200, W, FLOOR_Y], fill=rgba((176, 128, 90)))
    d.line([0, 200, W, 200], fill=rgba((130, 90, 62)))
    for x in range(0, W, 16):
        d.rectangle([x + 2, 204, x + 13, 236], fill=rgba((190, 142, 102)))
    # checker floor
    for y in range(FLOOR_Y, H, 10):
        for x in range(0, W, 10):
            if ((x // 10) + (y // 10)) % 2:
                d.rectangle([x, y, x + 9, y + 9], fill=rgba(FLOOR))
            else:
                d.rectangle([x, y, x + 9, y + 9], fill=rgba((214, 200, 176)))
    d.line([0, FLOOR_Y, W, FLOOR_Y], fill=rgba((110, 80, 60)))
    # window (city outside) - top left
    d.rectangle([8, 56, 70, 120], fill=rgba((120, 90, 60)))
    # counter with microwave + kettle (left)
    d.rectangle([4, 176, 66, 182], fill=rgba((90, 96, 110)))
    d.rectangle([6, 182, 64, FLOOR_Y], fill=rgba((214, 220, 226)))
    d.line([35, 184, 35, FLOOR_Y - 2], fill=rgba((170, 176, 186)))
    d.rectangle([30, 196, 33, 198], fill=rgba((120, 126, 140)))
    d.rectangle([37, 196, 40, 198], fill=rgba((120, 126, 140)))
    d.rectangle([8, 156, 36, 176], fill=rgba((236, 236, 240)))   # microwave
    d.rectangle([10, 158, 28, 174], fill=rgba((40, 44, 52)))
    d.rectangle([30, 160, 34, 172], fill=rgba((180, 186, 196)))
    d.rectangle([44, 164, 54, 176], fill=rgba((230, 80, 70)))      # kettle
    d.rectangle([46, 160, 52, 164], fill=rgba((230, 80, 70)))
    d.line([54, 166, 57, 168], fill=rgba((230, 80, 70)))
    # cork board with notes (right top)
    d.rectangle([146, 46, 176, 84], fill=rgba((180, 132, 80)))
    d.rectangle([148, 48, 174, 82], fill=rgba((206, 160, 104)))
    for i, (nx, ny, c) in enumerate(((150, 50, (255, 250, 150)), (161, 52, (170, 230, 255)),
                                      (152, 64, (255, 190, 210)), (163, 66, (255, 250, 150)))):
        d.rectangle([nx, ny, nx + 9, ny + 10], fill=rgba(c))
        d.point((nx + 4, ny + 1), fill=rgba(P['red']))
    # "do not" sign above the machine
    d.rectangle([MX - 2, 130, MX + 48, 146], fill=rgba((255, 255, 255)))
    d.rectangle([MX - 2, 130, MX + 48, 132], fill=rgba(P['red']))
    bg.alpha_composite(text_img("NIVEAU 2", (40, 40, 50)), (MX + 1, 132))
    # potted plant (right floor)
    d.polygon([(166, FLOOR_Y), (168, 224), (178, 224), (180, FLOOR_Y)], fill=rgba((190, 100, 60)))
    return bg


def city_window(img, t, night=0.0):
    d = DR(img)
    sky = mix((150, 200, 240), (24, 30, 70), night)
    d.rectangle([11, 59, 67, 117], fill=rgba(sky))
    r = rng(4)
    for i in range(7):  # towers
        bx = 11 + i * 8 + r.randint(-1, 1)
        bh = r.randint(18, 40)
        d.rectangle([bx, 117 - bh, bx + 6, 117], fill=rgba(mix((120, 140, 170), (40, 46, 80), night)))
        for wy in range(117 - bh + 3, 115, 5):
            if night > 0.3 and (i * 7 + wy) % 3:
                d.point((bx + 2, wy), fill=rgba((255, 230, 140)))
                d.point((bx + 4, wy), fill=rgba((255, 230, 140)))
    if night < 0.5:  # drifting cloud
        cx = 11 + (t * 6) % 70 - 10
        d.ellipse([cx, 66, cx + 14, 72], fill=rgba((255, 255, 255), 200))
    else:  # moon
        d.ellipse([54, 63, 61, 70], fill=rgba((250, 246, 220)))
    # frame cross
    d.rectangle([38, 59, 40, 117], fill=rgba((120, 90, 60)))
    d.rectangle([11, 86, 67, 88], fill=rgba((120, 90, 60)))
    d.polygon([(12, 60), (22, 60), (12, 74)], fill=rgba((255, 255, 255), 70))


def wall_clock(img, t, base_h=10.0):
    d = DR(img)
    cx, cy = 118, 60
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=rgba((60, 50, 44)))
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=rgba((252, 250, 240)))
    for k in range(12):
        a = k * math.pi / 6
        d.point((cx + math.cos(a) * 7, cy + math.sin(a) * 7), fill=rgba((60, 50, 44)))
    am = t * 1.2 - math.pi / 2
    ah = (base_h / 12) * 2 * math.pi + t * 0.1 - math.pi / 2
    d.line([cx, cy, cx + math.cos(am) * 7, cy + math.sin(am) * 7], fill=rgba((30, 30, 36)))
    d.line([cx, cy, cx + math.cos(ah) * 4, cy + math.sin(ah) * 4], fill=rgba((30, 30, 36)), width=2)
    d.point((cx, cy), fill=rgba(P['red']))


def table_set(img, t):
    """Round café table with chairs + a mug, in the foreground left-centre."""
    d = DR(img)
    for ch in (10, 62):
        d.rectangle([ch, 236, ch + 2, 262], fill=rgba((80, 60, 50)))
        d.rectangle([ch - 2, 244, ch + 8 if ch == 10 else ch + 4, 246], fill=rgba((200, 90, 70)))
    return img


# ============================================================ S1 DAWN, GLASS OFFICE TOWER (wide)
class E1:
    dur = 6.2

    def __init__(self):
        r = rng(17)
        sky = dither_grad(W, H, [(0, (70, 90, 160)), (0.35, (200, 140, 170)), (0.65, (255, 196, 150)), (1, (255, 226, 190))], 12)
        d = DR(sky)
        # distant skyline
        x = -4
        while x < W:
            w = r.randint(10, 22); h = r.randint(40, 110)
            d.rectangle([x, 250 - h, x + w, 250], fill=rgba((150, 120, 150)))
            x += w + r.randint(0, 3)
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # sidewalk + street
        bd.rectangle([0, 252, W, H], fill=rgba((96, 92, 104)))
        bd.rectangle([0, 252, W, 256], fill=rgba((170, 164, 170)))
        for x in range(0, W, 20):
            bd.rectangle([x, 290, x + 10, 292], fill=rgba((230, 220, 150)))
        # glass tower
        bd.rectangle([34, 70, 150, 252], fill=rgba((70, 110, 150)))
        bd.rectangle([34, 70, 46, 252], fill=rgba((54, 86, 122)))
        bd.rectangle([30, 62, 154, 70], fill=rgba((110, 120, 140)))
        for wy in range(76, 222, 12):
            for wx in range(50, 146, 12):
                bd.rectangle([wx, wy, wx + 9, wy + 9], fill=rgba((110, 160, 200)))
                bd.line([wx, wy + 9, wx + 9, wy], fill=rgba((150, 200, 230)))
        # entrance canopy + revolving door
        bd.rectangle([66, 222, 118, 228], fill=rgba((150, 40, 46)))
        bd.rectangle([74, 228, 110, 252], fill=rgba((40, 50, 66)))
        # name plate
        bd.rectangle([60, 172, 124, 184], fill=rgba((30, 34, 44)))
        b.alpha_composite(text_img("BUREAUX", (240, 240, 245)), (71, 172))
        # lamp post
        bd.rectangle([166, 180, 168, 252], fill=rgba((50, 52, 62)))
        bd.rectangle([160, 176, 172, 180], fill=rgba((50, 52, 62)))
        # little hedge
        for hx in range(4, 30, 8):
            bd.ellipse([hx, 236, hx + 12, 254], fill=rgba((70, 130, 80)))
        self.tower = outline(b)
        self.lit = [(50 + 12 * r.randint(0, 7), 76 + 12 * r.randint(0, 11), r.uniform(0, 5)) for _ in range(14)]
        self.birds = [(r.uniform(0, W), r.uniform(20, 60), r.uniform(10, 18)) for _ in range(5)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        # sun rising behind
        sy = 150 - t * 3
        glow(img, 140, sy, 26, (255, 230, 160), 0.4)
        d.ellipse([132, sy - 8, 148, sy + 8], fill=rgba((255, 244, 200)))
        img.alpha_composite(self.tower)
        # office lights switching on one by one
        for (wx, wy, ton) in self.lit:
            if t > ton:
                d.rectangle([wx, wy, wx + 9, wy + 9], fill=rgba((255, 232, 150)))
        # revolving door panels turning
        for k in range(3):
            a = t * 2 + k * 2.1
            px = 92 + math.cos(a) * 14
            d.line([px, 229, px, 251], fill=rgba((170, 210, 240)))
        # lamp turns off at dawn
        if t < 2.0:
            glow(img, 166, 182, 10, (255, 230, 150), 0.5)
            d.rectangle([162, 180, 170, 182], fill=rgba((255, 240, 170)))
        # birds flapping
        for (bx, by, sp) in self.birds:
            x = (bx + t * sp) % (W + 20) - 10
            f = int(t * 6 + bx) % 2
            d.line([x - 3, by + f, x, by + 1 - f, x + 3, by + f], fill=rgba((60, 50, 70)))
        # doctor walks to the door
        if t < 3.2:
            x = lerp(-34, 74, ease_out(t / 3.2))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 74
            spr, _ = doctor(front='down', prop='bag', mouth='smile', blink=(3.8 < t < 3.9))
            fade = clamp((t - 4.0) / 0.8)
            if fade > 0:
                a = np.array(spr).astype(np.float32)
                a[:, :, 3] *= (1 - fade)
                spr = Image.fromarray(a.astype(np.uint8))
        paste(img, spr, x, 252 - 64)
        # title
        if t < 3.0:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 30, yk) - ease((t - 2.4) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 17", COFFEE_L, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "BUREAUX DE LA FONDATION", 3.1, t, y=24, accent=(150, 40, 46))
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=92, cy=230)
        return img


# ============================================================ S2 OFFICE CORRIDOR, 2ND FLOOR (travelling)
class E2:
    dur = 6.6
    WW = 440

    def __init__(self):
        r = rng(23)
        w = new(self.WW, H, rgba((214, 222, 214)))
        d = DR(w)
        d.rectangle([0, 0, self.WW, 40], fill=rgba((240, 240, 236)))
        for x in range(0, self.WW, 40):  # ceiling tiles
            d.line([x, 0, x, 40], fill=rgba((220, 220, 214)))
        d.rectangle([0, 40, self.WW, 44], fill=rgba((170, 180, 170)))
        # carpet
        d.rectangle([0, 236, self.WW, H], fill=rgba((90, 104, 140)))
        for y in range(240, H, 8):
            for x in range(0, self.WW, 8):
                if (x // 8 + y // 8) % 3 == 0:
                    d.point((x + 3, y + 3), fill=rgba((110, 126, 166)))
        d.rectangle([0, 230, self.WW, 236], fill=rgba((120, 130, 120)))
        # office doors with name plates
        names = ["LABO", "ARCHIVES", "RH", "SÉCURITÉ"]
        for i, x in enumerate((20, 130, 240, 330)):
            d.rectangle([x, 140, x + 34, 230], fill=rgba((170, 120, 80)))
            d.rectangle([x + 4, 146, x + 30, 176], fill=rgba((180, 210, 220)))
            d.rectangle([x + 26, 190, x + 30, 192], fill=rgba((220, 200, 110)))
            plate = text_img(names[i], (40, 40, 50))
            d.rectangle([x + 17 - plate.width // 2 - 2, 124, x + 17 + plate.width // 2 + 2, 136], fill=rgba((250, 250, 245)))
            w.alpha_composite(plate, (x + 17 - plate.width // 2, 124))
        # water cooler
        d.rectangle([84, 190, 104, 230], fill=rgba((236, 236, 240)))
        d.rectangle([86, 160, 102, 190], fill=rgba((140, 200, 240)))
        d.rectangle([90, 156, 98, 160], fill=rgba((110, 170, 220)))
        d.rectangle([88, 196, 92, 200], fill=rgba((60, 120, 220)))
        d.rectangle([96, 196, 100, 200], fill=rgba((220, 60, 60)))
        # photocopier
        d.rectangle([184, 190, 224, 230], fill=rgba((200, 204, 210)))
        d.rectangle([184, 184, 224, 190], fill=rgba((150, 156, 166)))
        d.rectangle([188, 196, 220, 200], fill=rgba((90, 94, 104)))
        # posters
        d.rectangle([60, 70, 96, 110], fill=rgba((250, 250, 245)))
        d.rectangle([62, 72, 94, 92], fill=rgba((150, 40, 46)))
        w.alpha_composite(text_img("SCP", (255, 255, 255)), (69, 76))
        d.rectangle([280, 76, 316, 106], fill=rgba((255, 236, 150)))
        w.alpha_composite(text_img("CAFÉ", (110, 66, 38)), (287, 85))
        # plants
        for px in (116, 300, 420):
            d.polygon([(px, 230), (px + 2, 214), (px + 12, 214), (px + 14, 230)], fill=rgba((190, 100, 60)))
            for k in range(5):
                d.ellipse([px - 2 + k * 3, 196 + (k % 2) * 4, px + 6 + k * 3, 214], fill=rgba((70, 150, 80)))
        # arrow sign to the break room
        d.rectangle([384, 100, 432, 116], fill=rgba((46, 168, 160)))
        w.alpha_composite(text_img("PAUSE", (255, 255, 255)), (388, 102))
        d.polygon([(420, 102), (428, 108), (420, 114)], fill=rgba((255, 255, 255)))
        self.world = outline(w)
        self.lights = list(range(20, self.WW, 60))

    def frame(self, t):
        world = self.world.copy()
        d = DR(world)
        # ceiling fluorescent tubes, one flickers
        for i, lx in enumerate(self.lights):
            on = not (i == 3 and math.sin(t * 23) > 0.6)
            d.rectangle([lx, 40, lx + 30, 43], fill=rgba((255, 255, 240) if on else (150, 150, 140)))
            if on:
                d.polygon([(lx, 44), (lx + 30, 44), (lx + 42, 120), (lx - 12, 120)], fill=rgba((255, 255, 230), 28))
        # photocopier scanning light
        sx = 186 + (t * 30) % 36
        d.rectangle([sx, 186, sx + 2, 188], fill=rgba((120, 255, 160)))
        d.point((220, 194), fill=rgba((60, 255, 90) if int(t * 3) % 2 else (40, 80, 50)))
        # water cooler bubble
        u = (t * 0.8) % 1
        d.ellipse([93, 186 - u * 24, 95, 188 - u * 24], fill=rgba((230, 245, 255)))
        # paper sheets fluttering from the copier
        for k in range(2):
            v = (t * 0.5 + k * 0.5) % 1
            px = 226 + v * 30 + math.sin(v * 9) * 4
            py = 190 + v * 38
            d.rectangle([px, py, px + 4, py + 3], fill=rgba((255, 255, 255)))
        # doctor walks, camera follows
        x = lerp(-20, 360, clamp(t / (self.dur - 0.4)))
        spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', blink=(2.0 < t < 2.1))
        paste(world, spr, x, 236 - 64)
        cam = clamp(x + 18 - W / 2, 0, self.WW - W)
        img = world.crop((int(cam), 0, int(cam) + W, H))
        caption(img, "ÉTAGE 2 - SALLE DE PAUSE", 0.4, t, y=24, accent=(46, 168, 160))
        caption(img, "ACCRÉDITATION NIVEAU 2", 2.8, t, y=280, accent=(230, 180, 40))
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False)
        return img


# ============================================================ S3 THE BREAK ROOM: meet SCP-294 (wide)
class E3:
    dur = 6.6

    def __init__(self):
        self.bg = outline(build_breakroom())

    def scene(self, t, night=0.0, doc=None, mach=None, guards=None):
        img = self.bg.copy()
        city_window(img, t, night)
        wall_clock(img, t, base_h=10 if night < 0.5 else 18)
        d = DR(img)
        # microwave display blinking
        if int(t * 2) % 2:
            d.rectangle([14, 160, 20, 162], fill=rgba((90, 255, 120)))
        # kettle steam
        steam(d, 49, 158, t, n=3, h=14)
        m = mach if mach is not None else machine(t)
        paste(img, m, MX, FLOOR_Y - 84 + 2)
        # machine glow on the floor
        d.ellipse([MX - 4, FLOOR_Y - 2, MX + 50, FLOOR_Y + 6], fill=rgba((255, 230, 160), 40))
        g1, g2 = guards if guards else (agent(blink=(1.4 < t % 4 < 1.5), look=-1), agent(blink=(2.6 < t % 5 < 2.7)))
        paste(img, g1, 148, FLOOR_Y - 57)
        if doc is not None:
            spr, x = doc
            paste(img, spr, x, FLOOR_Y - 64)
        if night > 0:
            lay = new(W, H, (20, 24, 60, int(110 * night)))
            img.alpha_composite(lay)
        return img

    def frame(self, t):
        if t < 1.8:
            x = lerp(-34, 40, ease_out(t / 1.8))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 40
            surprised = 2.2 < t < 3.0
            spr, _ = doctor(front='point' if surprised else 'down', prop=None if surprised else 'bag',
                            mouth='open' if surprised else 'smile', blink=(4.2 < t < 4.3),
                            bob=-2 if 2.2 < t < 2.35 else 0)
        img = self.scene(t, doc=(spr, x))
        # second guard on the left, by the counter (drawn in front)
        g2 = agent(blink=(2.6 < t % 5 < 2.7))
        paste(img, g2, 4, FLOOR_Y - 57)
        d = DR(img)
        if 2.2 < t < 3.0:
            d.rectangle([x + 16, 158, x + 18, 165], fill=rgba(P['red']))
            d.rectangle([x + 16, 167, x + 18, 168], fill=rgba(P['red']))
        caption(img, "SCP-294 - CLASSE : EUCLIDE", 0.5, t, y=10, accent=(150, 40, 46))
        caption(img, "SURVEILLÉ PAR 2 GARDES", 3.2, t, y=280, accent=(54, 64, 110))
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S4 COIN, KEYS, A CUP OF COFFEE (close x2)
class E4:
    dur = 6.6

    def __init__(self):
        self.room = E3()

    def frame(self, t):
        # timeline: coin 0.5-1.2, typing 1.4-3.0, cup drop 3.1, pour 3.4-4.8, take cup 5.2
        if t < 1.4:
            scr = 'idle'
        elif t < 3.0:
            scr = 'typing'
        else:
            scr = 'ok'
        cup = clamp((t - 3.1) / 0.3) if t < 5.2 else 0.0
        fill = clamp((t - 3.4) / 1.4)
        m = machine(t, screen=scr, cup=cup, fill=fill if t < 5.2 else 0)
        typing = 1.4 < t < 3.0
        if t < 0.5:
            spr, _ = doctor(front='down', mouth='smile')
        elif t < 1.3:
            spr, _ = doctor(front='point', mouth='neutral')
        elif typing:
            spr, _ = doctor(front='point' if int(t * 8) % 2 else (-10, -20), mouth='neutral', blink=(2.2 < t < 2.3))
        elif t < 5.2:
            spr, _ = doctor(front='down', mouth='smile' if t > 4.6 else 'neutral')
        else:
            spr, _ = doctor(front='coffee', prop='coffee', mouth='smile', blink=(6.0 < t < 6.1))
        img = self.room.scene(t, doc=(spr, 62), mach=m)
        d = DR(img)
        # the 50-cent coin travels into the slot
        if 0.5 < t < 1.2:
            k = (t - 0.5) / 0.7
            cx = lerp(100, 118, k)
            cy = lerp(198, 190, k)
            d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=rgba((240, 200, 80)))
            d.point((cx - 1, cy - 1), fill=rgba((255, 250, 200)))
        if 1.1 < t < 1.4:
            d.rectangle([116, 184, 121, 185], fill=rgba((255, 250, 200)))
        # steam out of the cup
        if t > 4.0 and t < 5.2:
            steam(d, MX + 23, FLOOR_Y - 84 + 2 + 56, t, n=3, h=12)
        if t >= 5.2:
            steam(d, 62 + 34, FLOOR_Y - 64 + 22, t, n=3, h=12)
        view = img.crop((50, 148, 140, 308)).resize((W, H), Image.NEAREST)
        caption(view, "50 CENTIMES LE GOBELET", 0.3, t, y=16, accent=(240, 200, 80))
        caption(view, "N'IMPORTE QUEL LIQUIDE", 3.0, t, y=286, accent=COFFEE_L)
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            view = iris(view, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=220)
        return view


# ============================================================ S5 THE TOUCH PAD: diamond refused, gold served (native close-up)
class E5:
    dur = 7.4
    ROWS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]

    def __init__(self):
        bg = new(W, H, rgba(CREAM))
        d = DR(bg)
        d.rectangle([0, 0, 12, H], fill=rgba(CREAM_D))
        d.rectangle([168, 0, W, H], fill=rgba(CREAM_D))
        # big screen bezel
        d.rounded_rectangle([18, 44, 162, 100], radius=4, fill=rgba(PANEL))
        d.rectangle([24, 50, 156, 94], fill=rgba(SCREEN))
        for y in range(50, 94, 2):
            d.line([24, y, 156, y], fill=rgba((16, 36, 30)))
        # keyboard plate
        d.rounded_rectangle([18, 108, 162, 168], radius=3, fill=rgba(PANEL))
        # coin slot plate
        d.rectangle([140, 174, 162, 200], fill=rgba((96, 96, 110)))
        d.rectangle([149, 178, 152, 194], fill=rgba((20, 18, 24)))
        # alcove
        d.rectangle([44, 206, 136, 300], fill=rgba((30, 26, 34)))
        d.rectangle([46, 208, 134, 214], fill=rgba((70, 66, 76)))
        d.rectangle([44, 290, 136, 300], fill=rgba((120, 120, 132)))
        for gx in range(46, 136, 6):
            d.rectangle([gx, 293, gx + 2, 296], fill=rgba((60, 60, 70)))
        d.rectangle([84, 214, 96, 220], fill=rgba((90, 90, 100)))   # nozzle
        self.bg = outline(bg)

    def key_pos(self, ch):
        for r, row in enumerate(self.ROWS):
            if ch in row:
                c = row.index(ch)
                return 24 + r * 6 + c * 13, 113 + r * 17
        return 50, 147  # space bar

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # timeline
        word1, word2 = "UN DIAMANT", "UNE TASSE D'OR"
        t1, t2 = 0.4, 3.4
        pressed = None
        if t1 <= t < t1 + len(word1) * 0.14:
            i = int((t - t1) / 0.14)
            shown, pressed = word1[:i + 1], word1[i]
        elif t < t2:
            shown = word1
        elif t < t2 + len(word2) * 0.12:
            i = int((t - t2) / 0.12)
            shown, pressed = word2[:i + 1], word2[i]
        else:
            shown = word2
        typed_end1 = t1 + len(word1) * 0.14
        refused = typed_end1 + 0.3 < t < t2
        # keys
        for r, row in enumerate(self.ROWS):
            for c, ch in enumerate(row):
                kx, ky = 24 + r * 6 + c * 13, 113 + r * 17
                down = (pressed == ch)
                d.rectangle([kx, ky + (1 if down else 0), kx + 10, ky + 12], fill=rgba((255, 250, 200) if down else (190, 190, 204)))
                d.rectangle([kx, ky + 11, kx + 10, ky + 12], fill=rgba((120, 120, 136)))
                img.alpha_composite(text_img(ch, (40, 36, 50)), (kx + 2, ky + (1 if down else 0)))
        sp_down = pressed == ' '
        d.rectangle([60, 162 - 1, 120, 166], fill=rgba((255, 250, 200) if sp_down else (190, 190, 204)))
        # screen
        if refused:
            col = (255, 80, 80)
            d.rectangle([24, 50, 156, 94], fill=rgba((60, 14, 18)))
            if int(t * 4) % 2 == 0:
                tx = text_img("OUT OF RANGE", col, scale=1)
                paste(img, tx, 90 - tx.width // 2, 66)
            glow(img, 90, 72, 40, (255, 60, 60), 0.15)
        else:
            tx = text_img(shown, SCR_TXT)
            paste(img, tx, 30, 56)
            if int(t * 3) % 2:
                d.rectangle([31 + tx.width, 59, 33 + tx.width, 65], fill=rgba(SCR_TXT))
            if t > t2 + len(word2) * 0.12 + 0.2:
                ok = text_img("SERVI !", (255, 230, 120))
                paste(img, ok, 30, 76)
        # gold: cup drops, molten gold pours, cup stays intact
        tg = t2 + len(word2) * 0.12 + 0.2
        if t > tg:
            cy = lerp(214, 250, ease_out((t - tg) / 0.3))
            fillk = clamp((t - tg - 0.4) / 1.6)
            if 0 < fillk < 1:
                d.rectangle([88, 220, 92, cy + 4], fill=rgba(GOLD))
                d.line([89, 220, 89, cy + 4], fill=rgba(GOLD_L))
            glow(img, 90, cy + 20, 26 + 4 * math.sin(t * 6), (255, 180, 60), 0.25 + 0.2 * fillk)
            d.polygon([(70, cy), (110, cy), (106, cy + 38), (74, cy + 38)], fill=rgba((248, 246, 240)))
            d.rectangle([72, cy + 10, 108, cy + 14], fill=rgba((150, 40, 46)))
            lv = fillk * 28
            if lv > 0:
                d.rectangle([73, cy + 34 - lv, 107, cy + 34], fill=rgba(GOLD))
                d.rectangle([73, cy + 34 - lv, 107, cy + 35 - lv], fill=rgba(GOLD_L))
                d.polygon([(73, cy + 34), (107, cy + 34), (106, cy + 37), (74, cy + 37)], fill=rgba(GOLD))
            # sparks + heat shimmer
            r = rng(int(t * 12))
            for i in range(6):
                sx = r.uniform(72, 108)
                sy = cy - r.uniform(0, 26) * fillk
                d.point((sx, sy), fill=rgba(GOLD_L if i % 2 else (255, 140, 40)))
        caption(img, "UN DIAMANT ? OUT OF RANGE", 0.3, t, y=16, accent=(255, 80, 80))
        if t > tg + 1.0:
            caption(img, "OR FONDU, GOBELET INTACT", tg + 1.0, t, y=16, accent=GOLD)
        if refused and 0 < t - (typed_end1 + 0.3) < 0.12:
            img = letterbox_flash(img, 0.5, (255, 80, 80))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=250)
        return img


# ============================================================ S6 PORTRAIT: does it read your mind?
class E6:
    dur = 6.6

    def __init__(self):
        bg = dither_grad(W, H, [(0, (120, 70, 50)), (0.5, (200, 140, 90)), (1, (90, 56, 46))], 10)
        self.bg = bg
        r = rng(8)
        self.bokeh = [(r.uniform(0, W), r.uniform(0, H), r.uniform(3, 8), r.random()) for _ in range(16)]

    def drink_icon(self, d, kind, x, y):
        if kind == 0:   # hot cocoa mug + marshmallow
            d.rectangle([x - 6, y - 5, x + 5, y + 6], fill=rgba((230, 90, 80)))
            d.rectangle([x + 5, y - 2, x + 8, y + 3], fill=rgba((230, 90, 80)))
            d.rectangle([x - 5, y - 5, x + 4, y - 3], fill=rgba((110, 66, 38)))
            d.rectangle([x - 2, y - 7, x + 1, y - 5], fill=rgba((255, 255, 255)))
        elif kind == 1:  # lemonade glass with straw
            d.polygon([(x - 6, y - 7), (x + 6, y - 7), (x + 4, y + 7), (x - 4, y + 7)], fill=rgba((255, 240, 120)))
            d.line([x + 2, y - 11, x, y + 3], fill=rgba((255, 90, 140)), width=1)
            d.ellipse([x + 3, y - 10, x + 8, y - 5], fill=rgba((150, 220, 80)))
        else:  # grandma's milk with honey
            d.rectangle([x - 5, y - 6, x + 5, y + 7], fill=rgba((250, 250, 245)))
            d.rectangle([x - 5, y - 6, x + 5, y - 4], fill=rgba((255, 200, 80)))

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        for (bx, by, br, p) in self.bokeh:
            yy = (by - t * 4 * (0.5 + p)) % (H + 20) - 10
            d.ellipse([bx - br, yy - br, bx + br, yy + br], fill=rgba((255, 220, 160), int(40 + 40 * math.sin(t * 2 + p * 6) ** 2)))
        # thought cloud with the memory drink (sepia memory)
        if t > 2.4:
            k = ease_out((t - 2.4) / 0.4)
            cx, cy = 128, 72
            for (ox, oy, rr) in ((-14, 4, 12), (0, -4, 16), (16, 2, 13), (2, 10, 12)):
                rr = rr * k
                d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], fill=rgba((250, 236, 210)))
            for (ox, oy, rr) in ((-20, 30, 4), (-28, 42, 3)):
                d.ellipse([cx + ox - rr * k, cy + oy - rr * k, cx + ox + rr * k, cy + oy + rr * k], fill=rgba((250, 236, 210)))
            if k > 0.95:
                kind = int((t - 2.8) / 1.1) % 3
                self.drink_icon(d, kind, cx, cy + 2)
                for i in range(3):
                    u = (t * 0.8 + i / 3) % 1
                    hx, hy = cx - 22 + i * 18, cy - 14 - u * 12
                    d.point([(hx, hy), (hx + 2, hy), (hx + 1, hy + 1)], fill=rgba(P['red'], int(255 * (1 - u))))
        p = portrait(brow='raise' if t < 2.4 else 'neutral', blink=(3.9 < t < 4.0),
                     mouth='open' if t < 2.4 else 'smile',
                     glint=clamp((t - 0.3) / 0.8) if t < 1.2 else -1, bubble='?' if t < 2.4 else None)
        bob = math.sin(t * 3) * 1.5
        px = 14
        paste(img, p, px, 150 + bob)
        # cup of coffee steaming in front of the bust
        d.polygon([(70, 238), (92, 238), (90, 262), (72, 262)], fill=rgba((248, 246, 240)))
        d.rectangle([71, 244, 91, 247], fill=rgba((150, 40, 46)))
        d.rectangle([71, 238, 91, 240], fill=rgba(COFFEE))
        steam(d, 81, 234, t, n=4, h=20)
        caption(img, "ELLE LIT TES ENVIES ?", 0.4, t, y=16, accent=(46, 168, 160))
        caption(img, "LA BOISSON DE TON SOUVENIR", 3.0, t, y=290, accent=COFFEE_L)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=80, cy=200)
        return img


# ============================================================ S7 EVENING: out of stock, to be continued
class E7:
    dur = 7.8

    def __init__(self):
        self.room = E3()

    def frame(self, t):
        night = 0.85
        m = machine(t, screen='empty', empty=True, dim=True)
        if t < 3.2:
            spr, _ = doctor(front='coffee', prop='coffee', mouth='smile', blink=(1.4 < t < 1.5))
            x = 60
        elif t < 4.0:
            spr, _ = doctor(front='wave', mouth='smile')
            x = 60
        else:
            x = lerp(60, -40, ease((t - 4.0) / 1.8))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
            spr = spr.transpose(FLIP)
        g1 = agent(yawn=(2.0 < t < 3.0), look=-1)
        g2 = agent(blink=(4.4 < t < 4.5))
        img = self.room.scene(t, night=0.0, doc=(spr, x), mach=m, guards=(g1, g2))
        paste(img, g2, 4, FLOOR_Y - 57)
        # night tint, then lamp pools
        lay = new(W, H, (20, 24, 60, int(120 * night)))
        img.alpha_composite(lay)
        city_window(img, t, night=1.0)
        d = DR(img)
        # red "empty" light + counter of the refill
        glow(img, MX + 23, 196, 14 + 3 * math.sin(t * 4), (255, 60, 60), 0.35)
        mins = max(1, 90 - int(t * 3))
        tx = text_img(f"{mins} MIN", (255, 120, 120))
        paste(img, tx, MX + 23 - tx.width // 2, 146)
        caption(img, "50 GOBELETS, PUIS 90 MIN", 0.4, t, y=16, accent=(255, 80, 80))
        if t > 4.6:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.6) * 3) % 2 == 0 or t > 5.4:
                paste(img, ts, (W - ts.width) // 2, 92)
        c1 = text_img("SCP-294 : ARCIBI", (220, 224, 236))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (220, 224, 236))
        d.rectangle([0, 282, W, 312], fill=rgba((12, 10, 24), 170))
        paste(img, c1, (W - c1.width) // 2, 285)
        paste(img, c2, (W - c2.width) // 2, 297)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=MX + 23, cy=196)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 17 : La machine à café (SCP-294)",
    "file": "DrPixel-EP017-SCP-294.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et la machine SCP-294",
    "caption": ("Une machine à café qui sert n'importe quel liquide... même de l'or fondu ☕ "
                "Et toi, tu lui demanderais quoi ? "
                "#scp #scpfoundation #scp294 #pixelart #animation "
                "· SCP-294 par Arcibi, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce matin, le docteur Pixel n'a pas rendez-vous dans un bunker, mais dans un immeuble de bureaux tout à fait banal de la Fondation SCP.",
     "say": "Ce matin, le docteur Pixel n'a pas rendez-vous dans un bunker, mais dans un immeuble de bureaux tout à fait banal de la Fondation S.C.P."},
    {"text": "Direction le deuxième étage, la salle de pause. Ici, il faut une accréditation de niveau deux pour approcher le patient."},
    {"text": "Le voici. SCP-294, de classe Euclide. Une simple machine à café, surveillée en permanence par deux gardes.",
     "say": "Le voici. S.C.P. deux neuf quatre, de classe Euclide. Une simple machine à café, surveillée en permanence par deux gardes."},
    {"text": "On glisse cinquante centimes, on tape le nom de n'importe quel liquide sur son clavier, et le gobelet se remplit."},
    {"text": "Un diamant ? Refusé, elle ne sert que des liquides. Une tasse d'or ? Accepté. De l'or fondu, dans un gobelet en carton qui tient le coup."},
    {"text": "Le plus troublant, elle semble lire dans tes pensées. Demande-lui la meilleure boisson de ta vie, et elle te sert celle de ton souvenir."},
    {"text": "Après une cinquantaine de gobelets, elle se vide, et il faut attendre une heure et demie. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
