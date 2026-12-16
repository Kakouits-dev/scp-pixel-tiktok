"""Dr Pixel - Episode 19: 'Les yeux qui roulent' (SCP-131, Site-19).
SCP-131 by Unknown Author, SCP Wiki, CC BY-SA 3.0."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

POD_A = (214, 96, 34)       # SCP-131-A : orange brûlé
POD_A_D = (160, 62, 22)
POD_A_L = (246, 150, 80)
POD_B = (214, 172, 50)      # SCP-131-B : jaune moutarde
POD_B_D = (160, 124, 30)
POD_B_L = (246, 214, 110)
EYE = (60, 140, 240)
EYE_D = (30, 80, 170)
EYE_GLOW = (120, 200, 255)
CORN = (70, 120, 60)
CORN_D = (44, 80, 44)


# ============================================================ characters
def pod(t, which='A', look=0, spin=0.0, lean=0, panic=False, glow_eye=False, dizzy=False):
    """SCP-131: teardrop creature, one big blue eye, a wheel at the base. 22x28 canvas, base at y=27."""
    col, col_d, col_l = (POD_A, POD_A_D, POD_A_L) if which == 'A' else (POD_B, POD_B_D, POD_B_L)
    img = new(22, 29)
    d = ImageDraw.Draw(img)
    # wheel
    d.ellipse([6, 20, 15, 28], fill=rgba((54, 56, 66)))
    d.ellipse([8, 22, 13, 26], fill=rgba((110, 114, 126)))
    a = spin * 2 * math.pi
    d.line([10.5 + math.cos(a) * 3, 24 + math.sin(a) * 3, 10.5 - math.cos(a) * 3, 24 - math.sin(a) * 3],
           fill=rgba((40, 40, 48)))
    # teardrop body
    d.polygon([(11, 1), (4, 12), (18, 12)], fill=rgba(col))
    d.ellipse([3, 6, 19, 23], fill=rgba(col))
    d.chord([3, 6, 19, 23], 300, 90, fill=rgba(col_d))
    d.ellipse([4, 7, 16, 21], fill=rgba(col))
    d.line([9, 4, 6, 10], fill=rgba(col_l))
    d.point((7, 9), fill=rgba(col_l))
    # eye (never blinks)
    ex = 11 + look
    d.ellipse([ex - 5, 9, ex + 4, 18], fill=rgba((250, 250, 252)))
    d.ellipse([ex - 3, 11, ex + 2, 16], fill=rgba(EYE_GLOW if glow_eye else EYE))
    if dizzy:
        d.point([(ex - 2, 12), (ex, 12), (ex - 1, 13), (ex - 2, 14), (ex, 14)], fill=rgba(OUT[:3]))
    else:
        d.rectangle([ex - 1 + (1 if look > 0 else 0), 12, ex + (1 if look > 0 else 0), 14], fill=rgba(EYE_D))
        d.point((ex - 2, 11), fill=rgba((255, 255, 255)))
    out = outline(img)
    if panic:
        d2 = ImageDraw.Draw(out)
        d2.line([2, 2, 4, 5], fill=rgba(P['red']))
        d2.line([19, 2, 17, 5], fill=rgba(P['red']))
    if lean:
        out = out.rotate(lean, resample=Image.NEAREST, expand=True)
    return out


def paste_pod(img, p, x, base):
    """Paste a pod sprite centred on x with its wheel resting on y=base."""
    paste(img, p, x - p.width / 2, base - p.height + 1)


def stalk(d, x, base, h, sway, col, col_l, ear):
    tx = x + sway
    d.line([x, base, tx, base - h], fill=rgba(col), width=2)
    for k, side in ((0.3, -1), (0.5, 1), (0.72, -1), (0.88, 1)):
        px = x + sway * k
        py = base - h * k
        d.line([px, py, px + side * 6 + sway * 0.3, py - 4], fill=rgba(col_l if side > 0 else col))
    if ear:
        px = x + sway * 0.55 + 2
        py = base - h * 0.55
        d.ellipse([px - 1, py - 5, px + 2, py + 1], fill=rgba((230, 200, 80)))
    # tassel
    d.line([tx, base - h, tx + 2, base - h - 3], fill=rgba((210, 180, 100)))


def speed_lines(img, x0, x1, y, seed, col=(255, 255, 255), a=150):
    d = DR(img)
    r = rng(seed)
    for i in range(5):
        yy = y + r.uniform(-10, 4)
        L = r.uniform(10, 26)
        xs = r.uniform(x0, x1)
        d.line([xs, yy, xs + L, yy], fill=rgba(col, a))


# ============================================================ S1 CORNFIELD AT NIGHT (flashback, title)
class E1:
    dur = 6.2

    def __init__(self):
        r = rng(131)
        sky = dither_grad(W, H, [(0, (14, 18, 44)), (0.35, (30, 44, 84)), (0.6, (60, 70, 96)), (1, (40, 46, 50))], 12)
        d = DR(sky)
        for i in range(40):
            d.point((r.randrange(W), r.randrange(0, 140)), fill=rgba((200, 210, 255)))
        # moon
        d.ellipse([122, 34, 152, 64], fill=rgba((240, 236, 210)))
        d.ellipse([130, 42, 136, 48], fill=rgba((214, 208, 186)))
        d.ellipse([140, 50, 145, 55], fill=rgba((214, 208, 186)))
        glow(sky, 137, 49, 30, (240, 236, 210), 0.18)
        # far hills + barn + silo silhouette
        d.polygon([(0, 178)] + [(x, 168 + math.sin(x * 0.04) * 6) for x in range(0, W + 10, 10)] + [(W, 200), (0, 200)],
                  fill=rgba((30, 38, 54)))
        d.polygon([(20, 176), (20, 156), (36, 146), (52, 156), (52, 176)], fill=rgba((22, 26, 40)))
        d.rectangle([56, 140, 66, 176], fill=rgba((22, 26, 40)))
        d.ellipse([56, 135, 66, 145], fill=rgba((22, 26, 40)))
        d.rectangle([32, 160, 38, 166], fill=rgba((255, 200, 110)))
        d.rectangle([0, 176, W, 200], fill=rgba((26, 32, 44)))
        self.sky = sky
        self.layers = []
        for base, h, n, col, coll in ((212, 38, 34, (40, 64, 50), (52, 80, 60)),
                                      (252, 52, 26, (50, 90, 56), (70, 112, 66)),
                                      (322, 70, 14, CORN, (96, 150, 76))):
            xs = []
            x = -4
            while x < W + 6:
                if not (base == 322 and 62 < x < 118):
                    xs.append((x, h + r.randint(-6, 6), r.random() < 0.35, r.random() * 6))
                x += r.randint(4, 8) if base < 322 else r.randint(8, 14)
            self.layers.append((base, xs, col, coll))
        self.flies = [(r.uniform(0, W), r.uniform(170, 300), r.random()) for _ in range(16)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        # cloud drifting over the moon
        cx = (t * 6) % 260 - 60
        d.ellipse([cx, 54, cx + 50, 64], fill=rgba((70, 80, 110), 200))
        d.ellipse([cx + 14, 48, cx + 40, 60], fill=rgba((70, 80, 110), 200))
        # dirt path toward the viewer
        d.polygon([(84, 252), (96, 252), (124, H), (56, H)], fill=rgba((84, 70, 54)))
        d.line([(90, 260), (88, 300)], fill=rgba((70, 58, 46)))
        wind = math.sin(t * 1.2) * 2
        for li, (base, xs, col, coll) in enumerate(self.layers):
            for (x, h, ear, ph) in xs:
                sw = math.sin(t * 1.6 + x * 0.09 + ph) * (2 + li) + wind
                stalk(d, x, base, h, sw, col, coll, ear)
            if li == 1:
                # two eyes watching from the corn, they never blink
                k = clamp((t - 2.8) / 0.6)
                if k > 0 and t < 4.4:
                    for ex, ey in ((70, 226), (110, 230)):
                        glow(img, ex, ey, 6 * k, EYE_GLOW, 0.4)
                        d.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=rgba((250, 250, 252)))
                        d.rectangle([ex - 1, ey - 1, ex, ey + 1], fill=rgba(EYE))
                if t > 4.2:
                    u = ease((t - 4.2) / 1.2)
                    for which, x0, x1 in (('A', 70, 80), ('B', 110, 100)):
                        x = lerp(x0, x1, u)
                        y = lerp(240, 298, u)
                        p = pod(t, which, look=1 if which == 'A' else -1, spin=t * 3)
                        paste_pod(img, p, x, y)
        # fireflies
        for (fx, fy, p) in self.flies:
            xx = fx + math.sin(t * 1.3 + p * 9) * 6
            yy = fy + math.cos(t * 1.1 + p * 7) * 4
            if math.sin(t * 4 + p * 20) > 0:
                d.point((xx, yy), fill=rgba((230, 255, 140)))
        if t < 2.8:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 80, yk) - ease((t - 2.2) / 0.6) * 150)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 19", POD_A_L, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "UN CHAMP, ANNÉE 19##", 3.0, t, y=24, accent=EYE)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=90, cy=280)
        return img


# ============================================================ S2 SITE-19 CORRIDOR (travelling)
class E2:
    dur = 6.4
    WW = 460

    def __init__(self):
        r = rng(19)
        bg = new(self.WW, H, rgba((222, 214, 190)))
        d = DR(bg)
        d.rectangle([0, 0, self.WW, 54], fill=rgba((70, 74, 86)))          # ceiling
        d.rectangle([0, 54, self.WW, 58], fill=rgba((110, 114, 126)))
        d.rectangle([0, 186, self.WW, 252], fill=rgba((118, 146, 132)))     # wainscot
        d.rectangle([0, 184, self.WW, 187], fill=rgba((90, 116, 104)))
        for x in range(0, self.WW, 16):
            d.line([x, 188, x, 251], fill=rgba((106, 134, 120)))
        # floor checker
        for y in range(252, H, 10):
            for x in range(0, self.WW, 10):
                c = (196, 196, 204) if ((x // 10 + y // 10) % 2) else (150, 152, 166)
                d.rectangle([x, y, x + 9, y + 9], fill=rgba(c))
        d.rectangle([0, 252, self.WW, 254], fill=rgba((80, 84, 96)))
        # doors with plates
        for i, dx in enumerate(range(30, self.WW - 30, 110)):
            d.rectangle([dx, 156, dx + 34, 252], fill=rgba((90, 98, 120)))
            d.rectangle([dx + 3, 159, dx + 31, 252], fill=rgba((130, 140, 164)))
            d.rectangle([dx + 10, 168, dx + 24, 184], fill=rgba((40, 50, 70)))
            d.line([dx + 11, 169, dx + 14, 169], fill=rgba((150, 180, 220)))
            d.rectangle([dx + 26, 204, dx + 29, 208], fill=rgba((230, 200, 80)))
            d.rectangle([dx + 2, 142, dx + 32, 152], fill=rgba((30, 34, 46)))
            bg.alpha_composite(text_img("B-1" + str(i + 1), (230, 230, 236)), (dx + 5, 141))
        # posters, extinguisher, water cooler, clock
        for px, colp in ((86, (200, 70, 70)), (300, (70, 120, 200))):
            d.rectangle([px, 90, px + 22, 122], fill=rgba((240, 236, 226)))
            d.rectangle([px + 2, 92, px + 20, 104], fill=rgba(colp))
            for k in range(3):
                d.line([px + 3, 108 + k * 4, px + 18, 108 + k * 4], fill=rgba((150, 150, 160)))
        d.ellipse([90, 93, 104, 103], fill=rgba((250, 250, 252)))
        d.ellipse([94, 95, 100, 101], fill=rgba(EYE))  # 'eye' safety poster
        d.rectangle([250, 210, 256, 232], fill=rgba(P['red']))
        d.rectangle([251, 206, 255, 210], fill=rgba((40, 40, 50)))
        d.rectangle([400, 206, 420, 252], fill=rgba((200, 206, 220)))
        d.rectangle([402, 180, 418, 206], fill=rgba((140, 190, 240)))
        d.ellipse([192, 70, 212, 90], fill=rgba((250, 250, 245)))
        d.line([202, 80, 202, 73], fill=rgba((40, 40, 50)))
        d.line([202, 80, 207, 80], fill=rgba((40, 40, 50)))
        self.bg = outline(bg)

    def frame(self, t):
        # doctor walks right, gets overtaken twice by the pods
        if t < 2.2:
            wx = lerp(30, 150, t / 2.2)
        elif t < 3.8:
            wx = 150
        else:
            wx = lerp(150, 260, ease((t - 3.8) / 2.4))
        cam = clamp(wx - 60, 0, self.WW - W)
        img = self.bg.crop((int(cam), 0, int(cam) + W, H))
        d = DR(img)
        # ceiling lights (one flickers)
        for i, lx in enumerate(range(10, self.WW, 70)):
            x = lx - cam
            if -30 < x < W + 30:
                on = not (i == 3 and int(t * 9) % 5 == 0)
                d.rectangle([x, 56, x + 24, 60], fill=rgba((255, 250, 220) if on else (120, 120, 110)))
                if on:
                    d.polygon([(x, 60), (x + 24, 60), (x + 36, 120), (x - 12, 120)], fill=rgba((255, 250, 220), 26))
        x = wx - cam
        if t < 2.2:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='clip', mouth='neutral', blink=(1.0 < t < 1.08))
        elif t < 3.8:
            surprised = t < 3.0
            spr, _ = doctor(front='point' if surprised else 'clip', prop=None if surprised else 'clip',
                            mouth='open' if surprised else 'smile', bob=-2 if 2.2 < t < 2.35 else 0)
            if surprised:
                spr = spr.transpose(FLIP)
        else:
            spr, _ = doctor(phase=(t * 2.4) % 1, prop='clip', mouth='smile')
        paste(img, spr, x, 252 - 64)
        if 2.2 < t < 3.0:
            d.rectangle([x + 17, 176, x + 19, 183], fill=rgba(P['red']))
            d.rectangle([x + 17, 185, x + 19, 186], fill=rgba(P['red']))
        # first pass (right to left) then second pass (left to right)
        for (t0, x0, x1, dirn) in ((2.0, W + 20, -40, -1), (3.4, -40, W + 40, 1)):
            if t0 < t < t0 + 0.7:
                u = (t - t0) / 0.7
                for k, which in enumerate(('A', 'B')):
                    px = lerp(x0, x1, u) - dirn * k * 22
                    p = pod(t, which, look=2 * dirn, spin=t * 12 * dirn, lean=-dirn * 12)
                    paste_pod(img, p, px, 252)
                    speed_lines(img, px - (30 if dirn > 0 else -8), px - (8 if dirn > 0 else -30), 236, int(t * 20) + k)
                    # dust puffs
                    d.ellipse([px - 6 - dirn * 10, 247, px + 2 - dirn * 10, 253], fill=rgba((230, 230, 236), 140))
        caption(img, "SITE-19 - AILE B", 0.5, t, y=24, accent=EYE)
        if t > 2.3:
            caption(img, "EXCÈS DE VITESSE !", 2.3, t, y=280, accent=P['red'])
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=x + 18, cy=220)
        return img


# ============================================================ S3 BREAK ROOM CRASH (meet SCP-131)
class E3:
    dur = 6.6

    def __init__(self):
        bg = new(W, H, rgba((170, 196, 210)))
        d = DR(bg)
        for y in range(40, 240, 12):
            for x in range(0 if (y // 12) % 2 else -6, W, 12):
                d.rectangle([x + 1, y + 1, x + 11, y + 11], fill=rgba((184, 208, 220)))
        d.rectangle([0, 0, W, 40], fill=rgba((60, 64, 78)))
        d.rectangle([0, 240, W, H], fill=rgba((120, 100, 86)))
        for x in range(0, W, 20):
            d.line([x, 240, x - 6, H], fill=rgba((104, 86, 74)))
        d.line([0, 240, W, 240], fill=rgba((80, 66, 58)))
        # vending machine
        d.rectangle([6, 140, 44, 240], fill=rgba((180, 50, 60)))
        d.rectangle([10, 146, 34, 214], fill=rgba((40, 50, 70)))
        for yy in range(150, 212, 12):
            for xx in range(12, 34, 7):
                d.rectangle([xx, yy, xx + 4, yy + 6], fill=rgba(random.Random(xx * yy).choice(
                    [(240, 200, 60), (90, 200, 120), (230, 110, 60), (120, 160, 240)])))
        d.rectangle([36, 160, 42, 190], fill=rgba((60, 60, 70)))
        d.rectangle([12, 222, 32, 232], fill=rgba((30, 30, 40)))
        # bulletin board
        d.rectangle([60, 70, 120, 110], fill=rgba((170, 120, 70)))
        for (nx, ny, nc) in ((64, 74, (250, 240, 140)), (84, 78, (250, 250, 250)), (102, 74, (160, 220, 250)), (72, 92, (250, 180, 200))):
            d.rectangle([nx, ny, nx + 13, ny + 12], fill=rgba(nc))
            d.point((nx + 6, ny + 1), fill=rgba(P['red']))
        # table + coffee machine
        d.rectangle([70, 206, 120, 210], fill=rgba((200, 190, 170)))
        d.rectangle([74, 210, 77, 240], fill=rgba((110, 110, 120)))
        d.rectangle([113, 210, 116, 240], fill=rgba((110, 110, 120)))
        d.rectangle([96, 188, 114, 206], fill=rgba((50, 50, 60)))
        d.rectangle([100, 196, 106, 206], fill=rgba((250, 250, 250)))
        # sign
        d.rectangle([132, 52, 174, 64], fill=rgba((30, 34, 46)))
        bg.alpha_composite(text_img("PAUSE", (240, 240, 240)), (139, 53))
        self.bg = outline(bg)

    def boxes(self, img, t):
        d = DR(img)
        hit = 1.6
        if t < hit:
            for (bx, by) in ((140, 222), (158, 222), (148, 204), (158, 186)):
                d.rectangle([bx, by, bx + 17, by + 17], fill=rgba((190, 150, 100)))
                d.rectangle([bx, by + 6, bx + 17, by + 8], fill=rgba((220, 196, 150)))
                d.rectangle([bx, by, bx + 17, by + 17], outline=rgba(OUT[:3]))
        else:
            u = t - hit
            for i, (bx, by, vx, vy, va) in enumerate(((140, 222, -10, -30, 0), (158, 222, 14, -20, 0),
                                                       (148, 204, -24, -70, 1), (158, 186, 20, -90, 1))):
                k = min(u, 0.8)
                x = bx + vx * k
                y = min(222, by + vy * k + 220 * k * k)
                ang = va * k * 140
                box = new(18, 18)
                bd = ImageDraw.Draw(box)
                bd.rectangle([0, 0, 17, 17], fill=rgba((190, 150, 100)), outline=rgba(OUT[:3]))
                bd.rectangle([1, 6, 16, 8], fill=rgba((220, 196, 150)))
                box = box.rotate(ang, resample=Image.NEAREST, expand=True)
                paste(img, box, x, y + 18 - box.height)
            # flying sheets of paper
            for i in range(6):
                k = u * 0.6 + i * 0.07
                if k < 1.4:
                    px = 150 + math.sin(i * 2.1) * 30 * k + math.sin(t * 5 + i) * 4
                    py = 200 - 60 * k + 70 * k * k
                    d.rectangle([px, py, px + 5, py + 3], fill=rgba((250, 250, 245)))

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # coffee steam
        for i in range(3):
            u = (t * 0.6 + i / 3) % 1
            d.point((103 + math.sin(u * 6 + i) * 2, 186 - u * 16), fill=rgba((255, 255, 255), 160))
        # vending machine blinking light
        if int(t * 2) % 2:
            d.rectangle([37, 150, 41, 153], fill=rgba((60, 255, 120)))
        self.boxes(img, t)
        # pods: zoom in from the left, crash, dizzy, then cheerful
        for k, which in enumerate(('A', 'B')):
            if t < 1.6:
                u = t / 1.6
                px = lerp(-30 - k * 24, 146 - k * 20, u * u)
                p = pod(t, which, look=2, spin=t * 10, lean=-14)
                paste_pod(img, p, px, 240)
                speed_lines(img, px - 30, px - 10, 226, int(t * 20) + k)
            else:
                u = t - 1.6
                bounce = abs(math.sin(min(u, 0.9) * 7)) * 10 * (1 - min(u, 0.9) / 0.9)
                px = (130 if which == 'A' else 108) - min(u, 0.6) * 20
                dizzy = u < 2.0
                p = pod(t, which, look=-1 if which == 'A' else 1, dizzy=dizzy,
                        lean=int(math.sin(t * 8 + k) * 8) if dizzy else 0, spin=0)
                paste_pod(img, p, px, 240 - bounce)
                if dizzy:
                    for s in range(3):
                        a = t * 6 + s * 2.1 + k
                        sx = px + math.cos(a) * 9
                        sy = 240 - 32 + math.sin(a) * 3
                        d.point([(sx, sy), (sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)], fill=rgba((255, 230, 90)))
                if t > 4.4:
                    lab = text_img("131-" + which, POD_A_L if which == 'A' else POD_B_L, shadow=(22, 18, 36))
                    paste(img, lab, px - lab.width / 2 + (8 if which == 'A' else -8), 196 if which == 'A' else 184)
        # doctor arrives and laughs
        if t > 2.2:
            dx = lerp(-36, 40, ease_out(clamp((t - 2.2) / 1.2)))
            if t < 3.4:
                spr, _ = doctor(phase=(t * 2.4) % 1, prop='clip')
            else:
                spr, _ = doctor(front='thumb' if t > 4.6 else 'down', prop=None if t > 4.6 else 'clip',
                                mouth='open' if t < 4.4 else 'smile', blink=(4.0 < t < 4.1))
            paste(img, spr, dx, 240 - 64)
        if 1.55 < t < 1.7:
            img = letterbox_flash(img, 0.6)
        caption(img, "SCP-131 - CLASSE : SÛR", 0.4, t, y=24, accent=POD_A)
        if t > 3.0:
            caption(img, "PAS DE FREINS !", 3.0, t, y=280, accent=P['red'])
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S4 EYE EXAM (medium shot x2)
class E4:
    dur = 6.6

    def __init__(self):
        bg = new(W, H, rgba((214, 232, 236)))
        d = DR(bg)
        for x in range(0, W, 10):
            d.line([x, 0, x, 290], fill=rgba((200, 222, 228)))
        for y in range(0, 290, 10):
            d.line([0, y, W, y], fill=rgba((200, 222, 228)))
        d.rectangle([0, 290, W, H], fill=rgba((96, 120, 140)))
        d.line([0, 290, W, 290], fill=rgba((70, 90, 110)))
        # eye chart
        d.rectangle([92, 156, 124, 200], fill=rgba((250, 250, 248)))
        rows = [("E", 2), ("FP", 1), ("TOZ", 1)]
        y = 158
        for s, sc in rows:
            ti = text_img(s, (30, 30, 40), scale=sc)
            if ti.width > 30:
                ti = text_img(s, (30, 30, 40))
            paste(bg, ti, 108 - ti.width / 2, y)
            y += 8 + 6 * sc
        # exam table
        d.rectangle([74, 252, 130, 258], fill=rgba((80, 160, 170)))
        d.rectangle([74, 258, 130, 262], fill=rgba((50, 110, 120)))
        d.rectangle([78, 262, 82, 290], fill=rgba((150, 156, 170)))
        d.rectangle([122, 262, 126, 290], fill=rgba((150, 156, 170)))
        # small wall clock
        d.ellipse([50, 158, 70, 178], fill=rgba((250, 250, 245)))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # clock hands race (hours pass)
        sp = 1 + 30 * ease((t - 3.0) / 1.0)
        a = t * sp
        d.line([60, 168, 60 + math.sin(a) * 7, 168 - math.cos(a) * 7], fill=rgba((40, 40, 50)))
        d.line([60, 168, 60 + math.sin(a / 12) * 4, 168 - math.cos(a / 12) * 4], fill=rgba((200, 50, 60)))
        # LED blink counter
        d.rectangle([94, 206, 122, 218], fill=rgba((20, 24, 30)))
        img.alpha_composite(text_img("0", (60, 255, 120)), (104, 206))
        hrs = min(18, int(max(0, t - 3.0) * 12))
        # pods on the table, staring
        for which, px in (('A', 92), ('B', 114)):
            p = pod(t, which, look=-1, glow_eye=(2.0 < t < 3.0))
            paste_pod(img, p, px, 252 + (1 if int(t * 3 + px) % 2 else 0))
        # doctor with penlight
        if t < 1.0:
            spr, hand = doctor(front='down', mouth='neutral')
        else:
            spr, hand = doctor(front='point', prop='pen', mouth='open' if 3.4 < t < 4.2 else 'neutral',
                               blink=(2.4 < t < 2.5 or 5.0 < t < 5.1))
        ox, oy = 46, 290 - 64
        paste(img, spr, ox, oy)
        if 1.2 < t < 3.2:
            hx, hy = ox + hand[0] + 4, oy + hand[1] - 2
            tx = 92 if t < 2.2 else 114
            d.polygon([(hx, hy), (tx - 6, 232), (tx + 6, 244)], fill=rgba((255, 250, 180), 70))
        view = img.crop((40, 146, 130, 306)).resize((W, H), Image.NEAREST)
        caption(view, "EXAMEN DE LA VUE", 0.3, t, y=22, accent=EYE)
        if t > 3.0:
            caption(view, str(hrs) + " H SANS CLIGNER !", 3.0, t, y=286, accent=(60, 255, 120))
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            view = iris(view, t - (self.dur - 0.4), 0.4, opening=False, cx=W / 2, cy=H / 2)
        return view


# ============================================================ S5 PORTRAIT: ADOPTED
class E5:
    dur = 6.0

    def __init__(self):
        self.bg = dither_grad(W, H, [(0, (60, 40, 70)), (0.5, (150, 90, 110)), (1, (240, 160, 120))], 10)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # floating question marks then hearts
        for i in range(8):
            u = (t * 0.18 + i / 8) % 1
            x = 12 + (i * 23) % 160 + math.sin(t + i) * 4
            y = 310 - u * 300
            if t < 2.6:
                ti = text_img("?", (255, 230, 140))
                paste(img, ti, x, y)
            else:
                c = (255, 110, 140)
                d.point([(x, y), (x + 2, y), (x - 1, y + 1), (x + 1, y + 1), (x + 3, y + 1),
                         (x, y + 2), (x + 1, y + 2), (x + 2, y + 2), (x + 1, y + 3)], fill=rgba(c))
        pt = portrait(brow='raise' if t < 2.6 else 'neutral', blink=(1.8 < t < 1.9 or 4.6 < t < 4.7),
                      mouth='neutral' if t < 2.6 else 'smile',
                      glint=((t - 3.0) / 0.6) if 3.0 < t < 3.6 else -1.0,
                      bubble='?' if 0.4 < t < 2.4 else None)
        px, py = (W - 100) // 2 - 4, H - 112 - 40
        paste(img, pt, px, py)
        # the pods pop up on the doctor's shoulders and nuzzle him
        k = ease((t - 2.4) / 0.5)
        if k > 0:
            for which, x, side in (('A', px + 2, 1), ('B', px + 104, -1)):
                hop = abs(math.sin(t * 5 + side)) * 3
                p = pod(t, which, look=side * 2, lean=int(side * -8 * math.sin(t * 6)))
                paste_pod(img, p, x, lerp(H + 30, py + 82, k) - hop)
        caption(img, "CURIEUX COMME DES CHATS", 0.4, t, y=22, accent=POD_B)
        if t > 2.8:
            caption(img, "FIDÈLES COMME DES CHIOTS", 2.8, t, y=290, accent=(255, 110, 140))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S6 THE STATUE'S CELL (suggested, never shown)
class E6:
    dur = 7.0

    def __init__(self):
        bg = new(W, H, rgba((88, 86, 92)))
        d = DR(bg)
        r = rng(173)
        for y in range(30, 250, 22):
            off = 0 if (y // 22) % 2 else 14
            for x in range(-off, W, 28):
                d.rectangle([x + 1, y + 1, x + 27, y + 21], fill=rgba((96, 94, 100)))
        for i in range(10):
            x, y = r.randrange(W), r.randrange(40, 240)
            d.line([x, y, x + r.randint(-4, 4), y + r.randint(6, 18)], fill=rgba((76, 74, 80)))
        d.rectangle([0, 0, W, 30], fill=rgba((50, 50, 56)))
        d.rectangle([0, 250, W, H], fill=rgba((64, 62, 66)))
        d.line([0, 250, W, 250], fill=rgba((44, 42, 48)))
        # heavy door frame on the left (opened)
        d.rectangle([0, 150, 30, 250], fill=rgba((40, 42, 50)))
        d.rectangle([2, 154, 26, 250], fill=rgba((230, 220, 190)))
        # hazard sign
        d.rectangle([60, 60, 120, 74], fill=rgba((240, 200, 40)))
        bg.alpha_composite(text_img("DANGER", (30, 30, 30)), (72, 61))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # the bulb flickers; darkness comes and goes
        lit = not (1.4 < t < 1.6 or 2.9 < t < 3.3 or 5.0 < t < 5.15 or (int(t * 11) % 7 == 0 and t > 3.4))
        # swinging bulb
        sw = math.sin(t * 1.4) * 6
        d.line([90, 30, 90 + sw, 50], fill=rgba((30, 30, 34)))
        d.ellipse([86 + sw, 48, 94 + sw, 56], fill=rgba((255, 240, 180) if lit else (70, 66, 60)))
        if lit:
            glow(img, 90 + sw, 54, 40, (255, 230, 160), 0.18)
        # statue silhouette in the corner: a dark shape, no detail, never moves while watched
        d.polygon([(140, 250), (138, 200), (134, 178), (140, 160), (150, 154), (160, 160), (166, 178),
                   (162, 200), (160, 250)], fill=rgba((26, 24, 30)))
        d.ellipse([140, 136, 160, 158], fill=rgba((26, 24, 30)))
        d.polygon([(134, 178), (126, 206), (130, 208), (138, 186)], fill=rgba((26, 24, 30)))
        d.polygon([(166, 178), (172, 206), (168, 208), (162, 186)], fill=rgba((26, 24, 30)))
        # long shadow on the floor
        d.polygon([(140, 250), (160, 250), (120 - sw * 2, 290), (96 - sw * 2, 290)], fill=rgba((20, 18, 24), 120))
        # pods sit facing it; then back out slowly without looking away
        back = ease((t - 4.4) / 2.2)
        for which, px in (('A', 84), ('B', 104)):
            x = px - back * 70
            p = pod(t, which, look=2, glow_eye=not lit)
            paste_pod(img, p, x, 266)
        # doctor in the doorway
        dx = 6 - back * 50
        spr, _ = doctor(front='down', mouth='open' if t < 2.4 else 'neutral', blink=False)
        paste(img, spr, dx, 250 - 64)
        if not lit:
            dark = new(W, H, (6, 6, 12, 236))
            img.alpha_composite(dark)
            d = DR(img)
            # in the dark only their eyes remain, wide open
            for px in (84, 104):
                ex = px - back * 70 + 2
                glow(img, ex, 254, 7, EYE_GLOW, 0.5)
                d.ellipse([ex - 3, 251, ex + 2, 256], fill=rgba((250, 250, 252)))
                d.rectangle([ex, 252, ex + 1, 254], fill=rgba(EYE))
        caption(img, "CELLULE CONFIDENTIELLE", 0.4, t, y=22, accent=P['red'])
        if t > 3.4:
            caption(img, "YEUX FIXÉS SUR LA STATUE", 3.4, t, y=290, accent=EYE)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=60, cy=250)
        return img


# ============================================================ S7 MAINTENANCE BAY: INTO THE VENTS (à suivre)
class E7:
    dur = 7.8

    def __init__(self):
        bg = dither_grad(W, H, [(0, (26, 30, 48)), (0.6, (44, 52, 74)), (1, (60, 64, 80))], 10)
        d = DR(bg)
        # metal wall panels with rivets
        for x in range(0, W, 30):
            d.rectangle([x + 1, 70, x + 29, 252], fill=rgba((58, 66, 88)))
            for y in (74, 248):
                d.point((x + 4, y), fill=rgba((110, 120, 140)))
                d.point((x + 26, y), fill=rgba((110, 120, 140)))
        # pipes
        d.rectangle([0, 40, W, 48], fill=rgba((170, 60, 50)))
        d.line([0, 41, W, 41], fill=rgba((220, 100, 80)))
        d.rectangle([0, 56, W, 61], fill=rgba((90, 110, 140)))
        d.rectangle([12, 48, 17, 252], fill=rgba((90, 110, 140)))
        for x in (40, 110):
            d.rectangle([x, 38, x + 6, 50], fill=rgba((120, 40, 34)))
        # vent opening
        d.rectangle([126, 96, 170, 126], fill=rgba((20, 22, 30)))
        d.rectangle([124, 94, 172, 96], fill=rgba((140, 150, 170)))
        d.rectangle([124, 126, 172, 128], fill=rgba((140, 150, 170)))
        d.rectangle([0, 252, W, H], fill=rgba((40, 44, 58)))
        d.line([0, 252, W, 252], fill=rgba((90, 100, 120)))
        for x in range(0, W, 12):
            d.line([x, 254, x + 6, H], fill=rgba((48, 52, 66)))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # steam puffs from a valve
        for i in range(4):
            u = (t * 0.7 + i / 4) % 1
            d.ellipse([44 + u * 10, 36 - u * 26, 50 + u * 18, 42 - u * 22], fill=rgba((220, 226, 240), int(140 * (1 - u))))
        # warning light
        if int(t * 2) % 2:
            glow(img, 164, 76, 8, (255, 160, 40), 0.5)
            d.rectangle([162, 74, 166, 78], fill=rgba((255, 190, 80)))
        # vent grille slats (behind the pods once they are inside)
        inside = t > 3.6
        if inside:
            for k, ex in enumerate((140, 156)):
                if not (int(t * 1.3 + k) % 4 == 0 and t > 5.0):
                    glow(img, ex, 111, 5, EYE_GLOW, 0.5)
                    d.ellipse([ex - 3, 108, ex + 3, 114], fill=rgba((250, 250, 252)))
                    d.rectangle([ex - 2, 110, ex - 1, 112], fill=rgba(EYE))
        for y in range(98, 126, 5):
            d.line([127, y, 169, y], fill=rgba((110, 120, 140)))
        # pods: roll around the doctor, then climb the wall into the vent
        for k, which in enumerate(('A', 'B')):
            if t < 1.6:
                a = t * 4 + k * math.pi
                x = 70 + math.cos(a) * 26
                p = pod(t, which, look=2 if math.sin(a) < 0 else -2, spin=t * 6)
                paste_pod(img, p, x, 252)
            elif t < 3.6:
                u = ease((t - 1.6 - k * 0.2) / 1.6)
                x = lerp(70 + (26 if k == 0 else -26) * 0, 140 + k * 16, clamp(u * 2))
                y = 252 - clamp(u * 2 - 1) * 128
                p = pod(t, which, look=-2, spin=t * 8, lean=90 if u > 0.5 else 0)
                paste_pod(img, p, x, y)
        # doctor waves goodbye
        if t < 5.0:
            spr, _ = doctor(front='wave' if int(t * 3) % 2 else 'thumb', mouth='smile', blink=(2.0 < t < 2.1))
            x = 36
        else:
            x = lerp(36, -44, ease((t - 5.0) / 1.8))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
            spr = spr.transpose(FLIP)
        paste(img, spr, x, 252 - 64)
        if t > 4.6:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.6) * 3) % 2 == 0 or t > 5.4:
                paste(img, ts, (W - ts.width) // 2, 150)
        caption(img, "2 GARDIENS QUI VEILLENT", 0.4, t, y=12, accent=EYE)
        c1 = text_img("SCP-131 : AUTEUR INCONNU", (220, 224, 236))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (220, 224, 236))
        for c, y in ((c1, 286), (c2, 298)):
            dd = DR(img)
            dd.rectangle([(W - c.width) // 2 - 2, y + 1, (W + c.width) // 2 + 1, y + 11], fill=rgba((22, 18, 36), 170))
            paste(img, c, (W - c.width) // 2, y)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=148, cy=111)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 19 : Les yeux qui roulent (SCP-131)",
    "file": "DrPixel-EP019-SCP-131.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et les Eye Pods SCP-131",
    "caption": ("Deux petites gouttes sur roues, un seul œil chacune... et elles ne clignent JAMAIS 👁️ "
                "Tu adopterais SCP-131 ? "
                "#scp #scpfoundation #scp131 #pixelart #animation "
                "· SCP-131 par auteur inconnu, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Il y a des années, dans un champ de maïs, la Fondation a trouvé deux petites créatures qui la regardaient sans bouger."},
    {"text": "Aujourd'hui, le docteur Pixel traverse le Site 19, quand deux bolides le frôlent à toute vitesse.",
     "say": "Aujourd'hui, le docteur Pixel traverse le site dix-neuf, quand deux bolides le frôlent à toute vitesse."},
    {"text": "Voici SCP-131, deux gouttes sur roues, hautes de trente centimètres, de classe Sûr. Elles filent comme des fusées, mais elles n'ont pas de freins.",
     "say": "Voici S.C.P. un trois un, deux gouttes sur roues, hautes de trente centimètres, de classe Sûr. Elles filent comme des fusées, mais elles n'ont pas de freins."},
    {"text": "Pendant l'examen, le docteur remarque un détail étrange. Leur grand œil bleu ne cligne jamais, même après dix-huit heures d'observation."},
    {"text": "Curieuses comme des chats, elles s'attachent aux gens comme des chiots. Et le docteur sent qu'elles viennent de l'adopter."},
    {"text": "Un jour, elles ont suivi un agent jusqu'à la cellule d'une statue qui ne bouge que si personne ne la regarde. Alors elles l'ont fixée, sans jamais détourner les yeux."},
    {"text": "Deux petites sentinelles qui veillent sur nous, depuis les conduits d'aération. Abonne-toi pour la prochaine visite du docteur Pixel."},
]
