"""Dr Pixel - Episode 20: 'L'ourson du Site 24' (SCP-1048, Builder Bear).
SCP-1048 by trennerdios, SCP Wiki, CC BY-SA 3.0."""
import math
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

FUR = (176, 116, 66)
FUR_D = (128, 80, 44)
FUR_L = (232, 196, 150)
RUST = (120, 70, 46)
RUST_D = (70, 46, 36)
EYE_RED = (255, 50, 40)
SNOW = (236, 242, 255)


# ============================================================ characters
def bear(t=0.0, pose='stand', blink=False, phase=None, look=0, paper=False):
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


def snowflakes(img, t, seed, n=60, speed=14, area=(0, 0, W, H)):
    d = DR(img)
    r = rng(seed)
    x0, y0, x1, y1 = area
    for i in range(n):
        fx, fy, sp = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0.6, 1.4)
        y = y0 + (fy - y0 + t * speed * sp) % (y1 - y0)
        x = fx + math.sin(t * 1.3 + i) * 3
        c = SNOW if i % 3 else (190, 200, 230)
        d.point((x, y), fill=rgba(c))
        if i % 7 == 0:
            d.point((x + 1, y), fill=rgba(c))


# ============================================================ S1 SITE-24 IN THE SNOW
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
        # warm windows, one flickers
        for i, (wx, wy) in enumerate(self.windows):
            on = not (i == 3 and int(t * 6) % 9 == 0)
            col = (255, 214, 130) if on else (90, 70, 60)
            d.rectangle([wx + 1, wy + 1, wx + 17, wy + 13], fill=rgba(col))
            d.line([wx + 9, wy + 1, wx + 9, wy + 13], fill=rgba((90, 60, 50)))
            d.line([wx + 1, wy + 7, wx + 17, wy + 7], fill=rgba((90, 60, 50)))
            if on:
                glow(img, wx + 9, wy + 7, 14, (255, 200, 120), 0.12)
        # a tiny round-eared silhouette appears in the top-left window, then hides
        if 3.6 < t < 4.6:
            pk = math.sin((t - 3.6) / 1.0 * math.pi)
            sh = silhouette(bear(t, 'stand'), (60, 36, 28))
            lay = new(W, H)
            paste(lay, sh, 48, 191 - 11 * pk)
            win = lay.crop((51, 177, 68, 190))
            img.alpha_composite(win, (51, 177))
        # chimney smoke
        for i in range(5):
            u = (t * 0.25 + i / 5) % 1
            d.ellipse([133 + math.sin(u * 6 + i) * 4 - 3 * u, 124 - u * 50, 139 + 6 * u + math.sin(u * 6 + i) * 4, 128 - u * 50 + 3],
                      fill=rgba((200, 206, 226), int(120 * (1 - u))))
        # doctor walks in, stops at the sign, then goes to the door
        if t < 2.2:
            x = lerp(-34, 30, ease_out(t / 2.2))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        elif t < 3.6:
            x = 30
            spr, _ = doctor(front='point' if 2.5 < t < 3.3 else 'down', prop=None if 2.5 < t < 3.3 else 'bag',
                            mouth='open' if 2.6 < t < 3.3 else 'neutral', blink=(3.4 < t < 3.5))
        elif t < 5.0:
            x = lerp(30, 82, ease((t - 3.6) / 1.4))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 82
            spr, _ = doctor(front='down', prop='bag', mouth='smile')
        paste(img, spr, x, 248 - 64)
        if 2.6 < t < 3.3:
            d = DR(img)
            d.rectangle([x + 14, 168, x + 16, 175], fill=rgba(P['red']))
            d.rectangle([x + 14, 177, x + 16, 178], fill=rgba(P['red']))
        snowflakes(img, t, 11, 70, 16)
        # title
        if t < 3.0:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 54, yk) - ease((t - 2.4) / 0.6) * 130)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 20", FUR_L, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "SITE-24 - OURSONS INTERDITS", 3.2, t, y=22, accent=P['red'])
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=100, cy=226)
        return img


# ============================================================ S2 CORRIDOR TRAVELLING (wanted posters)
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

    def frame(self, t):
        WW = self.WW
        world = self.bg.copy()
        d = DR(world)
        # fluorescent lamps, one flickers
        for i, lx in enumerate(self.lamps):
            on = not (i == 4 and (int(t * 12) % 5 in (0, 2)))
            d.rectangle([lx, 80, lx + 26, 84], fill=rgba((255, 255, 230) if on else (120, 124, 110)))
            if on:
                d.polygon([(lx, 84), (lx + 26, 84), (lx + 40, 150), (lx - 14, 150)], fill=rgba((255, 255, 220), 26))
        # eyes blinking inside a vent behind the doctor
        if 2.8 < t < 4.6 and int(t * 3) % 4 != 0:
            vx, vy = self.vents[1]
            d.rectangle([vx + 4, vy + 5, vx + 5, vy + 6], fill=rgba((250, 250, 250)))
            d.rectangle([vx + 10, vy + 5, vx + 11, vy + 6], fill=rgba((250, 250, 250)))
        # doctor walks along, looking around
        k = clamp(t / 5.6)
        dx = lerp(-10, 420, k)
        if k < 1:
            look_back = 3.0 < t < 3.8
            spr, _ = doctor(phase=(t * 2.0) % 1, prop='bag', mouth='open' if look_back else 'neutral')
            if look_back:
                spr = spr.transpose(FLIP)
        else:
            spr, _ = doctor(front='clip', prop='clip', blink=(int(t * 2) % 5 == 0))
        paste(world, spr, dx, 248 - 64)
        camx = clamp(dx + 18 - W / 2, 0, WW - W)
        img = world.crop((int(camx), 0, int(camx) + W, H))
        # dust motes in the light
        dd = DR(img)
        r = rng(3)
        for i in range(16):
            x = (r.uniform(0, W) + t * 4) % W
            y = r.uniform(90, 240) + math.sin(t + i) * 4
            dd.point((x, y), fill=rgba((255, 255, 230), 150))
        caption(img, "SCP-1048 EN LIBERTÉ !", 0.5, t, y=22, accent=FUR)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S3 STAFF BREAK ROOM: the hug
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

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # clock hand
        a = t * 2
        d.line([107, 37, 107 + math.cos(a) * 5, 37 + math.sin(a) * 5], fill=rgba(OUT[:3]))
        # vending machine glow pulse
        glow(img, 148, 168, 22 + 2 * math.sin(t * 3), (140, 200, 255), 0.12)
        # snow outside the window
        snowflakes(img, t, 33, 18, 10, area=(24, 64, 76, 108))
        # doctor standing, then surprised, then melts
        hugged = t > 3.0
        startled = 2.9 < t < 3.6
        spr, _ = doctor(front='point' if startled else ('down' if not hugged else 'thumb'),
                        prop=None if (startled or hugged) else 'bag',
                        mouth='open' if startled else ('smile' if hugged else 'neutral'),
                        blink=(1.2 < t < 1.3), bob=-2 if 2.9 < t < 3.1 else 0)
        dx = 30
        paste(img, spr, dx, 236 - 64)
        # bear walks in from the right and hugs the doctor's lower leg
        if t < 2.8:
            bx = lerp(190, 64, ease_out(t / 2.8))
            b = bear(t, 'stand', phase=(t * 2.6) % 1, look=-1)
        else:
            bx = 56
            b = bear(t, 'hug', look=-1, blink=(4.2 < t < 4.4))
            b = b.transpose(FLIP)
        paste(img, b, bx, 236 - 26)
        if hugged:
            for i in range(4):
                u = ((t - 3.0) * 0.6 + i / 4) % 1
                hx = 62 + math.sin(u * 7 + i) * 8 + i * 4
                hy = 206 - u * 60
                c = (255, 110, 140)
                d.point([(hx, hy), (hx + 2, hy), (hx - 1, hy + 1), (hx + 1, hy + 1), (hx + 3, hy + 1),
                         (hx, hy + 2), (hx + 1, hy + 2), (hx + 2, hy + 2), (hx + 1, hy + 3)], fill=rgba(c))
        # second half: close shot x2 on the hug
        if t > 4.6:
            img = img.crop((10, 140, 100, 300)).resize((W, H), Image.NEAREST)
        caption(img, "SCP-1048 - 33 CM", 1.6, t, y=22, accent=FUR)
        if t > 3.4:
            caption(img, "CÂLIN AU MOLLET !", 3.4, t, y=286, accent=(255, 110, 140))
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=220)
        return img


# ============================================================ S4 CHECK-UP, DANCE AND A DRAWING (x2)
class E4:
    dur = 6.8

    def __init__(self):
        self.bg = break_room()

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        glow(img, 148, 168, 22 + 2 * math.sin(t * 3), (140, 200, 255), 0.12)
        # doctor examines with stethoscope, then receives a drawing
        if t < 2.6:
            spr, _ = doctor(front='steth', prop='steth', mouth='neutral' if t < 1.4 else 'smile', blink=(0.8 < t < 0.9))
        elif t < 4.2:
            spr, _ = doctor(front='down', mouth='smile', blink=(3.4 < t < 3.5))
        else:
            spr, _ = doctor(front='clip', mouth='smile', blink=(5.6 < t < 5.7))
        paste(img, spr, 44, 236 - 64)
        # bear: dances and jumps, then holds out its drawing
        if t < 1.4:
            b = bear(t, 'stand', look=-1)
            hop = 0
        elif t < 4.0:
            hop = abs(math.sin(t * 7)) * 6
            b = bear(t, 'dance', look=-1 + int(t * 3) % 3)
        else:
            hop = 0
            b = bear(t, 'hold', look=-1, paper=t < 4.4)
        b = b.transpose(FLIP)
        paste(img, b, 86, 236 - 26 - hop)
        # music notes while dancing
        if 1.4 < t < 4.0:
            for i in range(3):
                u = ((t - 1.4) * 0.8 + i / 3) % 1
                nx, ny = 100 + i * 10 + math.sin(u * 6) * 3, 206 - u * 40
                d.rectangle([nx, ny, nx + 1, ny + 5], fill=rgba(OUT[:3]))
                d.rectangle([nx - 2, ny + 4, nx + 1, ny + 6], fill=rgba(OUT[:3]))
                d.line([nx + 1, ny, nx + 3, ny + 1], fill=rgba(OUT[:3]))
        # the drawing floats up to the doctor's clipboard hand
        if t > 4.2:
            k = ease((t - 4.2) / 0.6)
            dr = drawing()
            paste(img, dr, lerp(90, 64, k), lerp(214, 190, k))
        view = img.crop((30, 150, 120, 310)).resize((W, H), Image.NEAREST)
        caption(view, "IL DANSE ET IL DESSINE", 0.5, t, y=22, accent=FUR)
        if t > 4.4:
            caption(view, "CLASSE : KETER", 4.4, t, y=286, accent=P['red'], box=(60, 10, 20))
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.08:
            view = letterbox_flash(view, 0.8)
        return view


# ============================================================ S5 SECRET WORKSHOP: shadows on the wall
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

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # hanging lamp swinging
        sw = math.sin(t * 1.6) * 8
        lit = not (2.2 < t < 2.4 or 3.6 < t < 4.4 or 5.4 < t < 5.6 or (t > 4.4 and int(t * 10) % 9 == 0))
        lx, ly = 110 + sw, 52
        d.line([110, 0, lx, ly], fill=rgba((24, 22, 26)))
        d.polygon([(lx - 6, ly + 6), (lx + 6, ly + 6), (lx + 3, ly), (lx - 3, ly)], fill=rgba((60, 70, 60)))
        if lit:
            d.polygon([(lx - 6, ly + 6), (lx + 6, ly + 6), (lx + 60, 236), (lx - 60, 236)], fill=rgba((255, 230, 160), 34))
            d.rectangle([lx - 2, ly + 6, lx + 2, ly + 8], fill=rgba((255, 240, 180)))
        # the giant shadow of a little bear, working, cast on the wall (never the bear itself)
        work = math.sin(t * 8)
        sh = silhouette(bear(t, 'up' if work > 0 else 'stand', look=1), (20, 16, 24), 200)
        sh = sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST)
        shx = 46 - sw * 1.5
        paste(img, sh, shx, 126)
        # hammer in the shadow's hand
        hx = shx + 56
        hy = 120 if work > 0 else 150
        d.line([hx, hy + 14, hx + 4, hy], fill=rgba((20, 16, 24), 200), width=3)
        d.rectangle([hx - 2, hy - 4, hx + 10, hy + 2], fill=rgba((20, 16, 24), 200))
        # sparks on the bench at each hit
        if work < -0.6 and lit:
            r = rng(int(t * 20))
            for i in range(6):
                sx, sy = 130 + r.uniform(-8, 8), 200 - r.uniform(0, 12)
                d.point((sx, sy), fill=rgba((255, 220, 120)))
        # doctor peeks in from the doorway
        k = ease((t - 0.6) / 0.8)
        spr, _ = doctor(front='down', mouth='open' if t > 1.6 else 'neutral', blink=False)
        paste(img, spr, lerp(-36, 2, k), 236 - 64)
        if not lit:
            dark = new(W, H, (6, 4, 10, 238))
            img.alpha_composite(dark)
            d = DR(img)
            # in the dark: a jagged scrap-metal shape with two red eyes near the bench
            if t > 3.6:
                cx = 150
                pts = [(cx - 9, 236), (cx - 10, 222), (cx - 7, 216), (cx - 9, 208), (cx - 4, 210), (cx, 206),
                       (cx + 4, 210), (cx + 9, 208), (cx + 7, 216), (cx + 10, 222), (cx + 9, 236)]
                d.polygon(pts, fill=rgba((26, 18, 16)))
                d.polygon([(cx - 9, 208), (cx - 11, 202), (cx - 6, 206)], fill=rgba((26, 18, 16)))
                d.polygon([(cx + 9, 208), (cx + 11, 202), (cx + 6, 206)], fill=rgba((26, 18, 16)))
                glow(img, cx, 213, 9, EYE_RED, 0.35)
                d.rectangle([cx - 4, 212, cx - 3, 213], fill=rgba(EYE_RED))
                d.rectangle([cx + 3, 212, cx + 4, 213], fill=rgba(EYE_RED))
            # the doctor's glasses catch a glint
            d.point((lerp(-36, 2, k) + 25, 236 - 64 + 15), fill=rgba((200, 230, 255)))
        caption(img, "ATELIER SECRET", 0.5, t, y=22, accent=RUST)
        if t > 3.8:
            caption(img, "SES COPIES SONT HOSTILES", 3.8, t, y=286, accent=EYE_RED, box=(40, 8, 12))
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.9)
        return img


# ============================================================ S6 SECURITY ROOM: close-up portrait
class E6:
    dur = 6.4

    def frame(self, t):
        img = new(W, H, rgba((18, 22, 30)))
        d = DR(img)
        # wall of monitors behind the doctor
        r = rng(int(t * 12))
        for i in range(3):
            for j in range(3):
                mx, my = 10 + i * 56, 34 + j * 42
                d.rectangle([mx, my, mx + 48, my + 34], fill=rgba((50, 54, 66)))
                d.rectangle([mx + 3, my + 3, mx + 45, my + 31], fill=rgba((20, 40, 34)))
                # static noise
                for k in range(26):
                    d.point((mx + 3 + r.randrange(42), my + 3 + r.randrange(28)), fill=rgba((90, 150, 120)))
                d.line([mx + 3, my + 3 + int(t * 20 + i * 7 + j * 11) % 28, mx + 45, my + 3 + int(t * 20 + i * 7 + j * 11) % 28],
                       fill=rgba((110, 190, 150)))
        # centre monitor: a little bear walks across, then is gone
        mx, my = 66, 76
        if t < 2.4:
            bx = lerp(mx + 4, mx + 30, t / 2.4)
            sb = silhouette(bear(t, 'stand', phase=(t * 2.6) % 1), (150, 230, 180))
            sb = sb.resize((11, 13), Image.NEAREST)
            paste(img, sb, bx, my + 16)
        elif int(t * 2) % 2 == 0:
            img.alpha_composite(text_img("?", (150, 230, 180)), (mx + 20, my + 12))
        # red alarm light
        if int(t * 2) % 2:
            glow(img, 168, 18, 12, (255, 60, 60), 0.4)
        pt = portrait(brow='frown' if t > 2.4 else 'raise', blink=(1.6 < t < 1.7 or 4.8 < t < 4.9),
                      mouth='open' if 2.4 < t < 3.2 else 'neutral',
                      glint=((t - 4.0) / 0.6) if 4.0 < t < 4.6 else -1.0,
                      bubble='?' if 0.6 < t < 2.2 else ('!' if 2.6 < t < 3.6 else None))
        px, py = (W - 100) // 2 - 4, H - 112 - 30
        # desk edge
        d.rectangle([0, 290, W, H], fill=rgba((60, 50, 44)))
        paste(img, pt, px, py)
        d = DR(img)
        d.rectangle([0, 300, W, H], fill=rgba((70, 58, 50)))
        d.line([0, 300, W, 300], fill=rgba((100, 84, 70)))
        caption(img, "STATUT : INTROUVABLE", 2.6, t, y=12, accent=P['red'])
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=86, cy=200)
        return img


# ============================================================ S7 DAWN, LEAVING (à suivre)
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
        img = self.sky.copy()
        img.alpha_composite(self.fg)
        d = DR(img)
        # the little bear waves from the window behind the doctor's back
        k = ease((t - 1.2) / 0.6)
        b = bear(t, 'wave' if t > 1.8 else 'stand', look=-2, blink=(3.0 < t < 3.2))
        sh = b.crop((0, 0, 22, 18))
        paste(img, sh, 132, lerp(190, 171, k))
        d.rectangle([129, 189, 157, 189], fill=rgba((90, 64, 50)))
        d.rectangle([126, 190, 160, 196], fill=rgba(SNOW))
        # doctor walks away to the left, the drawing in his hand
        if t < 1.0:
            x = 70
            spr, _ = doctor(front='clip', prop='clip', mouth='smile')
            spr = spr.transpose(FLIP)
        else:
            x = lerp(70, -44, ease((t - 1.0) / 3.4))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
            spr = spr.transpose(FLIP)
        paste(img, spr, x, 252 - 64)
        snowflakes(img, t, 77, 40, 8)
        caption(img, "PATIENT : INTROUVABLE", 0.4, t, y=22, accent=FUR)
        if t > 4.4:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.4) * 3) % 2 == 0 or t > 5.2:
                paste(img, ts, (W - ts.width) // 2, 92)
        c1 = text_img("SCP-1048 : TRENNERDIOS", (60, 54, 80))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (60, 54, 80))
        paste(img, c1, (W - c1.width) // 2, 286)
        paste(img, c2, (W - c2.width) // 2, 298)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=143, cy=176)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 20 : L'ourson du Site 24 (SCP-1048)",
    "file": "DrPixel-EP020-SCP-1048.mp4",
    "voice": "Charon",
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
