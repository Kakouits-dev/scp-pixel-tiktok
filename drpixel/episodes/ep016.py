"""Dr Pixel - Episode 16: 'La boîte miracle' (SCP-500, la Panacée).
SCP-500 by snorlison, SCP Wiki, CC BY-SA 3.0."""
import math, random
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

PILL = (226, 40, 52)
PILL_D = (150, 20, 36)
PILL_L = (255, 150, 150)
ICE = (170, 220, 250)
ICE_D = (96, 150, 200)
NEON = (60, 255, 140)
CAN = (236, 236, 226)
CAN_D = (180, 180, 172)


# ============================================================ props
def pill_can(open_k=0.0, count=True):
    """SCP-500: small plastic can (24x30). open_k lifts the lid."""
    img = new(30, 40)
    d = ImageDraw.Draw(img)
    ox, oy = 3, 10
    d.rectangle([ox, oy, ox + 22, oy + 26], fill=rgba(CAN))
    d.rectangle([ox, oy, ox + 4, oy + 26], fill=rgba(CAN_D))
    d.rectangle([ox + 16, oy, ox + 18, oy + 26], fill=rgba((248, 248, 240)))
    # label
    d.rectangle([ox + 2, oy + 8, ox + 20, oy + 18], fill=rgba((250, 250, 250)))
    d.rectangle([ox + 2, oy + 8, ox + 20, oy + 9], fill=rgba(PILL))
    d.rectangle([ox + 9, oy + 11, ox + 13, oy + 16], fill=rgba(PILL))
    d.rectangle([ox + 7, oy + 12, ox + 15, oy + 14], fill=rgba(PILL))
    # pills visible at the top when open
    if open_k > 0:
        for i in range(5):
            d.ellipse([ox + 2 + i * 4, oy - 1, ox + 6 + i * 4, oy + 3], fill=rgba(PILL if i % 2 else PILL_D))
    ly = oy - 4 - int(open_k * 8)
    d.rectangle([ox - 1, ly, ox + 23, ly + 4], fill=rgba((200, 50, 60)))
    d.rectangle([ox - 1, ly, ox + 23, ly + 1], fill=rgba((240, 110, 110)))
    return outline(img)


def pill(d, x, y, col=PILL, col2=(250, 240, 240)):
    d.rounded_rectangle([x - 4, y - 2, x + 4, y + 2], radius=2, fill=rgba(col))
    d.rectangle([x, y - 2, x + 3, y + 1], fill=rgba(col2))
    d.point((x - 2, y - 1), fill=rgba((255, 255, 255)))


def microbe(d, x, y, t, col):
    r = 4 + math.sin(t * 5) * 0.8
    d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(col))
    for i in range(6):
        a = i * math.pi / 3 + t
        d.line([x + math.cos(a) * r, y + math.sin(a) * r, x + math.cos(a) * (r + 3), y + math.sin(a) * (r + 3)],
               fill=rgba(col))
    d.point((x - 1, y - 1), fill=rgba(OUT[:3]))
    d.point((x + 2, y - 1), fill=rgba(OUT[:3]))


# ============================================================ S1 SNOWY MOUNTAIN DEPOT (night)
class E1:
    dur = 5.8

    def __init__(self):
        r = rng(16)
        sky = dither_grad(W, H, [(0, (10, 14, 40)), (0.45, (34, 44, 90)), (0.75, (80, 96, 140)), (1, (120, 130, 170))], 12)
        d = DR(sky)
        # aurora-free moon
        d.ellipse([128, 30, 152, 54], fill=rgba((236, 240, 255)))
        d.ellipse([134, 34, 156, 52], fill=rgba((30, 40, 84)))
        # snowy peaks
        pts = [(0, 200)]
        for x in range(0, W + 30, 30):
            pts.append((x, 110 + r.randint(-25, 25)))
        pts += [(W, 240), (0, 240)]
        d.polygon(pts, fill=rgba((70, 84, 126)))
        for i in range(1, len(pts) - 3):
            x, y = pts[i]
            d.polygon([(x - 8, y + 10), (x, y), (x + 8, y + 10)], fill=rgba((220, 230, 250)))
        pts = [(0, 210)] + [(x, 170 + r.randint(-12, 12)) for x in range(0, W + 20, 20)] + [(W, 250), (0, 250)]
        d.polygon(pts, fill=rgba((150, 166, 200)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        bd.rectangle([0, 250, W, H], fill=rgba((214, 226, 244)))
        for x in range(0, W, 14):
            bd.line([x, 256 + (x % 3), x + 6, 256 + (x % 3)], fill=rgba((186, 200, 228)))
        # low white depot building, flat roof covered in snow
        bd.rectangle([26, 176, 154, 250], fill=rgba((190, 196, 210)))
        bd.rectangle([26, 176, 40, 250], fill=rgba((160, 166, 184)))
        bd.rectangle([22, 168, 158, 177], fill=rgba((240, 246, 255)))
        for wx in (48, 124):  # frosted windows
            bd.rectangle([wx, 196, wx + 14, 208], fill=rgba((60, 80, 110)))
            bd.line([wx, 202, wx + 14, 202], fill=rgba((40, 50, 70)))
        # door
        bd.rectangle([76, 206, 104, 250], fill=rgba((90, 100, 120)))
        bd.rectangle([78, 208, 102, 250], fill=rgba((120, 130, 150)))
        bd.line([90, 208, 90, 250], fill=rgba((80, 90, 110)))
        # pharmacy cross sign frame
        bd.rectangle([78, 180, 102, 202], fill=rgba((40, 44, 56)))
        # fir trees
        for fx, fh in ((6, 46), (164, 40), (172, 30)):
            bd.polygon([(fx - 9, 252), (fx, 252 - fh), (fx + 9, 252)], fill=rgba((30, 70, 70)))
            bd.polygon([(fx - 5, 252 - fh * 0.5), (fx, 252 - fh), (fx + 5, 252 - fh * 0.5)], fill=rgba((236, 244, 255)))
        self.house = outline(b)
        self.snow = [(r.uniform(0, W), r.uniform(0, H), r.uniform(14, 30), r.random()) for _ in range(70)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        r = rng(4)
        for i in range(22):
            x, y = r.randrange(W), r.randrange(0, 100)
            if math.sin(t * 2.4 + i * 1.7) > -0.2:
                d.point((x, y), fill=rgba((220, 230, 255)))
        img.alpha_composite(self.house)
        # blinking green neon pharmacy cross
        on = (int(t * 3) % 5) != 0
        col = NEON if on else (30, 90, 60)
        if on:
            glow(img, 90, 191, 18, NEON, 0.35)
        d.rectangle([87, 182, 93, 200], fill=rgba(col))
        d.rectangle([81, 188, 99, 194], fill=rgba(col))
        # warm light from windows flicker
        for wx in (48, 124):
            if math.sin(t * 7 + wx) > -0.6:
                d.rectangle([wx + 1, 197, wx + 13, 201], fill=rgba((255, 230, 160), 120))
        # door opens near the end
        k = ease((t - 3.4) / 0.8)
        if k > 0:
            d.rectangle([90 - 12 * k, 208, 90 + 12 * k, 250], fill=rgba((230, 246, 255)))
            glow(img, 90, 230, 24 * k, ICE, 0.3)
        # doctor walks in through the snow, footprints
        if t < 2.8:
            x = lerp(-34, 72, ease_out(t / 2.8))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 72
            spr, _ = doctor(front='down', prop='bag', mouth='smile' if t > 3.4 else 'neutral',
                            blink=(3.0 < t < 3.1))
        for fx in range(-20, int(x), 9):
            d.rectangle([fx + 12, 251, fx + 14, 252], fill=rgba((170, 186, 216)))
        if t < 4.6:
            if t > 4.0:
                a = np.array(spr).astype(np.float32)
                a[:, :, 3] *= 1 - clamp((t - 4.0) / 0.6)
                spr = Image.fromarray(a.astype(np.uint8))
            paste(img, spr, x, 250 - 64)
        # breath vapor
        if t < 4.0:
            u = (t * 1.5) % 1
            d.ellipse([x + 30 + u * 6, 196 - u * 6, x + 34 + u * 8, 200 - u * 6], fill=rgba((255, 255, 255), int(140 * (1 - u))))
        # falling snow
        for (sx, sy, sp, p) in self.snow:
            yy = (sy + t * sp) % H
            xx = (sx + math.sin(t * 1.4 + p * 9) * 3) % W
            d.point((xx, yy), fill=rgba((255, 255, 255)))
            if p > 0.8:
                d.point((xx + 1, yy), fill=rgba((255, 255, 255)))
        # title
        if t < 2.8:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 64, yk) - ease((t - 2.2) / 0.6) * 140)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 16", PILL_L, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "DÉPÔT MÉDICAL SECRET", 3.0, t, y=24, accent=NEON)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=90, cy=228)
        return img


# ============================================================ S2 COLD CORRIDOR (tracking shot)
class E2:
    dur = 6.4
    WW = 420

    def __init__(self):
        r = rng(22)
        w = new(self.WW, H, rgba((40, 52, 72)))
        d = ImageDraw.Draw(w)
        d.rectangle([0, 0, self.WW, 60], fill=rgba((28, 36, 52)))
        d.rectangle([0, 236, self.WW, H], fill=rgba((70, 86, 110)))
        for x in range(0, self.WW, 20):
            d.line([x, 236, x - 14, H], fill=rgba((60, 74, 98)))
        d.line([0, 236, self.WW, 236], fill=rgba((120, 150, 180)))
        # refrigerated cabinets with frosted glass and boxes inside
        for cx in range(10, self.WW - 80, 58):
            d.rectangle([cx, 110, cx + 46, 236], fill=rgba((150, 164, 186)))
            d.rectangle([cx + 3, 114, cx + 43, 226], fill=rgba((70, 100, 130)))
            for sy in range(134, 226, 22):
                d.line([cx + 3, sy, cx + 43, sy], fill=rgba((180, 200, 220)))
                for bx in range(cx + 5, cx + 40, 8):
                    if r.random() < 0.75:
                        c = r.choice([(240, 240, 240), (230, 200, 120), (140, 200, 240), (240, 160, 170)])
                        d.rectangle([bx, sy - 7, bx + 5, sy - 1], fill=rgba(c))
            # frost on the glass corners
            d.polygon([(cx + 3, 114), (cx + 16, 114), (cx + 3, 130)], fill=rgba((220, 236, 250)))
            d.polygon([(cx + 43, 226), (cx + 30, 226), (cx + 43, 210)], fill=rgba((220, 236, 250)))
            d.rectangle([cx + 40, 160, cx + 42, 180], fill=rgba((210, 214, 224)))
        # thermometer panels
        for tx in range(40, self.WW - 80, 116):
            d.rectangle([tx, 76, tx + 26, 92], fill=rgba((20, 24, 34)))
        # security door at the end
        ex = self.WW - 70
        d.rectangle([ex, 90, ex + 60, 236], fill=rgba((90, 98, 116)))
        d.rectangle([ex + 6, 100, ex + 54, 236], fill=rgba((130, 138, 156)))
        for yy in range(104, 236, 10):
            d.line([ex + 6, yy, ex + 54, yy + 5], fill=rgba((230, 190, 50)))
        d.rectangle([ex + 18, 116, ex + 42, 128], fill=rgba((24, 26, 34)))
        self.world = outline(w)
        self.ex = ex

    def frame(self, t):
        world = self.world.copy()
        d = DR(world)
        # temperature readouts
        for i, tx in enumerate(range(40, self.WW - 80, 116)):
            temp = "4C" if int(t * 2 + i) % 3 else "5C"
            world.alpha_composite(text_img(temp, ICE), (tx + 6, 78))
        # flickering ceiling lights
        for i, lx in enumerate(range(20, self.WW, 60)):
            on = not (i == 3 and int(t * 9) % 4 == 0)
            d.rectangle([lx, 60, lx + 26, 64], fill=rgba((220, 240, 255) if on else (70, 80, 96)))
            if on:
                d.polygon([(lx, 64), (lx + 26, 64), (lx + 40, 140), (lx - 14, 140)], fill=rgba((200, 230, 255), 26))
        # badge reader on the door
        ex = self.ex
        ok = t > 4.4
        d.rectangle([ex - 12, 150, ex - 4, 164], fill=rgba((30, 32, 40)))
        d.rectangle([ex - 10, 152, ex - 6, 155], fill=rgba(NEON if ok else (255, 60, 60)))
        world.alpha_composite(text_img("NIV.4", (255, 220, 80)), (ex + 15, 116))
        # doctor walks, camera follows
        if t < 3.6:
            x = lerp(-10, ex - 44, ease(t / 3.6))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = ex - 44
            spr, _ = doctor(front='point' if 3.8 < t < 4.6 else 'down', prop=None if 3.8 < t < 4.6 else 'bag',
                            mouth='smile' if ok else 'neutral', blink=(5.2 < t < 5.3))
        paste(world, spr, x, 236 - 64)
        # cold breath
        u = (t * 1.3) % 1
        d.ellipse([x + 30 + u * 6, 184 - u * 8, x + 35 + u * 8, 188 - u * 8], fill=rgba((255, 255, 255), int(120 * (1 - u))))
        # drifting frost particles
        r = rng(5)
        for i in range(40):
            px = (r.uniform(0, self.WW) + t * r.uniform(4, 10)) % self.WW
            py = (r.uniform(60, 236) + math.sin(t + i) * 4)
            if (i + int(t * 4)) % 3:
                d.point((px, py), fill=rgba((230, 245, 255)))
        cam = clamp(x + 18 - W / 2, 0, self.WW - W)
        img = world.crop((int(cam), 0, int(cam) + W, H))
        caption(img, "NIVEAU 4 OBLIGATOIRE", 0.5, t, y=24, accent=(255, 220, 80))
        caption(img, "FROID, SEC ET SOMBRE", 2.2, t, y=280, accent=ICE)
        if ok:
            caption(img, "ACCÈS AUTORISÉ", 4.4, t, y=48, accent=NEON)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.12:
            img = letterbox_flash(img, 0.8)
        return img


# ============================================================ S3 THE VAULT (wide)
class E3:
    dur = 6.6

    def __init__(self):
        bg = new(W, H, rgba((18, 22, 34)))
        d = DR(bg)
        # riveted steel walls
        for y in range(40, 236, 24):
            d.line([0, y, W, y], fill=rgba((28, 34, 50)))
            for x in range(6, W, 20):
                d.point((x, y + 4), fill=rgba((50, 58, 80)))
        d.rectangle([0, 236, W, H], fill=rgba((34, 40, 56)))
        for x in range(0, W, 16):
            d.rectangle([x, 236, x + 14, 240], fill=rgba((44, 52, 72)))
        d.line([0, 236, W, 236], fill=rgba((80, 96, 130)))
        # pedestal
        d.rectangle([76, 196, 114, 236], fill=rgba((70, 80, 104)))
        d.rectangle([72, 190, 118, 198], fill=rgba((96, 108, 136)))
        d.rectangle([76, 198, 82, 236], fill=rgba((56, 64, 86)))
        # plaque
        d.rectangle([84, 210, 106, 220], fill=rgba((180, 150, 70)))
        self.bg = outline(bg)

    def vault_door(self, img, k):
        """Round vault door on the right wall swinging open (k 0..1)."""
        d = DR(img)
        cx, cy, R = 150, 150, 30
        d.ellipse([cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3], fill=rgba((60, 66, 84)))
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=rgba((8, 10, 16)))
        w = R * (1 - 0.85 * k)
        dx = cx + (R - w) * 0.0 - k * 6
        d.ellipse([dx - w, cy - R, dx + w, cy + R], fill=rgba((150, 156, 176)))
        d.ellipse([dx - w * 0.7, cy - R * 0.7, dx + w * 0.7, cy + R * 0.7], fill=rgba((120, 126, 146)))
        a = k * 6
        for i in range(3):
            aa = a + i * 2.09
            d.line([dx, cy, dx + math.cos(aa) * w * 0.6, cy + math.sin(aa) * R * 0.6], fill=rgba((220, 224, 236)), width=2)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # vault door open from the start, doctor entered from it
        self.vault_door(img, 1.0)
        # dim cold spotlight on the can (away from bright light)
        pulse = 0.22 + 0.05 * math.sin(t * 2)
        d.polygon([(88, 40), (102, 40), (124, 196), (66, 196)], fill=rgba((150, 200, 255), int(255 * pulse * 0.4)))
        d.rectangle([86, 36, 104, 40], fill=rgba((120, 160, 210)))
        can = pill_can(open_k=0.0)
        paste(img, can, 80, 190 - can.height + 2)
        glow(img, 95, 176, 16 + 2 * math.sin(t * 3), PILL, 0.15)
        # dust motes in the light
        for i in range(12):
            u = (t * 0.15 + i / 12) % 1
            mx = 80 + (i * 13) % 30 + math.sin(t + i) * 3
            my = 60 + u * 130
            d.point((mx, my), fill=rgba((220, 236, 255), 160))
        # doctor tiptoes from the vault door to the pedestal
        if t < 2.2:
            x = lerp(150, 34, ease(t / 2.2))
            spr, _ = doctor(phase=(t * 1.8) % 1, prop='bag')
            spr = spr.transpose(FLIP)
        else:
            x = 34
            spr, _ = doctor(front='point' if 2.6 < t < 3.8 else 'down', mouth='open' if 2.6 < t < 3.4 else 'smile',
                            blink=(4.6 < t < 4.7), prop=None if 2.6 < t < 3.8 else 'bag')
        paste(img, spr, x, 236 - 64)
        # counter of pills
        if t > 3.4:
            n = min(47, int((t - 3.4) * 40))
            ti = text_img(str(n), PILL_L, shadow=(22, 18, 36), scale=2)
            paste(img, ti, 95 - ti.width // 2, 112)
        caption(img, "SCP-500 - CLASSE : SÛR", 0.6, t, y=24, accent=PILL)
        caption(img, "47 PILULES ROUGES", 3.4, t, y=280, accent=PILL_L)
        img = iris(img, t, 0.4, opening=True, cx=150, cy=150)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S4 CLOSE-UP: one pill cures everything (x2)
class E4:
    dur = 6.6

    def __init__(self):
        self.base = E3().bg

    def frame(self, t):
        img = self.base.copy()
        d = DR(img)
        d.polygon([(88, 40), (102, 40), (124, 196), (66, 196)], fill=rgba((150, 200, 255), 40))
        # can opens, one pill rises and floats
        ok = ease((t - 0.4) / 0.6)
        can = pill_can(open_k=ok)
        paste(img, can, 80, 190 - can.height + 2)
        rise = ease((t - 1.0) / 1.0)
        py = lerp(176, 150, rise) + math.sin(t * 3) * 2
        if t > 1.0:
            glow(img, 95, py, 12, PILL, 0.4)
            pill(d, 95, py)
            # sparkles around the pill
            for i in range(4):
                a = t * 2 + i * 1.57
                sx, sy = 95 + math.cos(a) * 14, py + math.sin(a) * 10
                d.point((sx, sy), fill=rgba((255, 255, 255)))
        # doctor in medium shot, watching with stethoscope ready
        spr, _ = doctor(front='steth' if t > 3.0 else 'down', prop='steth' if t > 3.0 else None,
                        mouth='open' if 1.2 < t < 2.0 else 'smile', blink=(2.6 < t < 2.7))
        paste(img, spr, 44, 236 - 64)
        # microbes flee and pop into stars
        cols = [(120, 200, 80), (170, 110, 220), (240, 170, 60), (90, 180, 220)]
        for i in range(6):
            bx = 56 + (i * 23) % 66
            by = 124 + (i * 17) % 44
            pop = 2.2 + i * 0.35
            if t < pop:
                microbe(d, bx + math.sin(t * 3 + i) * 3, by + math.cos(t * 2 + i) * 3, t + i, cols[i % 4])
            elif t < pop + 0.4:
                k = (t - pop) / 0.4
                for j in range(4):
                    a = j * 1.57 + 0.78
                    d.point((bx + math.cos(a) * 6 * k, by + math.sin(a) * 6 * k), fill=rgba((255, 255, 200)))
        view = img.crop((40, 100, 130, 260)).resize((W, H), Image.NEAREST)
        caption(view, "1 PILULE : TOUT GUÉRI", 0.4, t, y=22, accent=PILL)
        caption(view, "EN 2 HEURES ENVIRON", 3.0, t, y=286, accent=NEON)
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            view = iris(view, t - (self.dur - 0.4), 0.4, opening=False)
        return view


# ============================================================ S5 PORTRAIT: the dream of every doctor
class E5:
    dur = 5.4

    def frame(self, t):
        # rotating sunburst of red and cream rays with drifting pills
        yy, xx = np.mgrid[0:H, 0:W]
        ang = np.arctan2(yy - 170, xx - 90) + t * 0.4
        band = ((ang / (math.pi / 8)).astype(int)) % 2
        a = np.zeros((H, W, 4), np.uint8)
        a[:, :, :3] = np.where(band[:, :, None] == 0, np.array([120, 30, 44]), np.array([150, 44, 58]))
        a[:, :, 3] = 255
        img = Image.fromarray(a.astype(np.uint8))
        d = DR(img)
        r = rng(55)
        for i in range(14):
            x0 = r.uniform(0, W)
            sp = r.uniform(10, 24)
            y = (r.uniform(0, H) - t * sp) % (H + 20) - 10
            pill(d, x0, y, col=(255, 210, 210) if i % 2 else PILL_L, col2=(255, 255, 255))
        p = portrait(brow='raise', blink=(3.6 < t < 3.7), mouth='open' if t < 2.2 else 'smile',
                     glint=clamp((t - 0.3) / 0.8) if t < 1.2 else -1, bubble='!' if t < 2.2 else None)
        bob = math.sin(t * 3) * 1.5
        paste(img, p, (W - p.width) // 2 + 6, 122 + bob)
        # hearts of delight
        if t > 2.2:
            for i in range(3):
                u = ((t - 2.2) * 0.6 + i / 3) % 1
                hx, hy = 130 + i * 8 + math.sin(u * 6) * 4, 140 - u * 50
                d.point([(hx, hy), (hx + 2, hy), (hx - 1, hy + 1), (hx + 1, hy + 1), (hx + 3, hy + 1),
                         (hx, hy + 2), (hx + 1, hy + 2), (hx + 2, hy + 2), (hx + 1, hy + 3)], fill=rgba((255, 230, 230)))
        caption(img, "LE RÊVE DE TOUT MÉDECIN", 0.5, t, y=40, accent=PILL_L)
        img = iris(img, t, 0.2, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False)
        return img


# ============================================================ S6 SYNTHESIS LAB: impossible to copy
class E6:
    dur = 6.6

    def __init__(self):
        bg = new(W, H, rgba((222, 230, 222)))
        d = DR(bg)
        # tiled lab wall
        for x in range(0, W, 12):
            d.line([x, 30, x, 200], fill=rgba((200, 212, 204)))
        for y in range(30, 200, 12):
            d.line([0, y, W, y], fill=rgba((200, 212, 204)))
        d.rectangle([0, 0, W, 30], fill=rgba((80, 96, 92)))
        d.rectangle([0, 236, W, H], fill=rgba((90, 110, 104)))
        # long bench
        d.rectangle([0, 200, W, 208], fill=rgba((60, 64, 72)))
        d.rectangle([0, 208, W, 236], fill=rgba((110, 116, 128)))
        for x in range(10, W, 40):
            d.rectangle([x, 212, x + 30, 232], fill=rgba((126, 132, 146)))
            d.rectangle([x + 13, 220, x + 17, 222], fill=rgba((200, 204, 214)))
        # shelf with flasks
        d.rectangle([10, 70, 80, 74], fill=rgba((120, 90, 60)))
        for i, c in enumerate(((120, 220, 120), (240, 200, 80), (140, 180, 250), (230, 120, 200))):
            fx = 16 + i * 16
            d.rectangle([fx + 3, 54, fx + 5, 60], fill=rgba((230, 240, 240)))
            d.polygon([(fx, 70), (fx + 3, 60), (fx + 5, 60), (fx + 8, 70)], fill=rgba(c))
        # the synthesis machine
        d.rectangle([104, 120, 166, 200], fill=rgba((150, 160, 176)))
        d.rectangle([108, 124, 162, 150], fill=rgba((30, 36, 46)))
        d.rectangle([120, 186, 150, 200], fill=rgba((60, 66, 80)))
        d.rectangle([112, 156, 120, 164], fill=rgba((220, 60, 60)))
        d.rectangle([124, 156, 132, 164], fill=rgba((60, 200, 90)))
        for px in (114, 140, 158):
            d.rectangle([px, 100, px + 4, 120], fill=rgba((120, 128, 146)))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # bubbling flasks on the bench
        for i, (fx, c) in enumerate(((20, (120, 220, 120)), (40, (140, 180, 250)), (60, (240, 200, 80)))):
            d.rectangle([fx + 3, 182, fx + 5, 190], fill=rgba((230, 240, 240)))
            d.polygon([(fx - 2, 200), (fx + 3, 190), (fx + 5, 190), (fx + 10, 200)], fill=rgba(c))
            u = (t * 1.2 + i * 0.33) % 1
            d.point((fx + 4, 188 - u * 14), fill=rgba(c))
        # machine screen progress bar
        prog = clamp(t / 2.6)
        fail = t > 2.6
        d.rectangle([112, 132, 112 + 46 * prog, 138], fill=rgba((255, 60, 60) if fail and int(t * 6) % 2 else NEON))
        if fail:
            img.alpha_composite(text_img("ERREUR", (255, 80, 80)), (116, 140))
        # machine shakes then puffs smoke
        shake = (int(t * 20) % 2) if 1.8 < t < 2.6 else 0
        if shake:
            d.rectangle([104, 118, 166, 120], fill=rgba((200, 210, 220)))
        if fail:
            for i in range(6):
                u = ((t - 2.6) * 0.5 + i / 6) % 1
                sx = 120 + i * 6 + math.sin(u * 5 + i) * 6
                sy = 100 - u * 70
                rr = 4 + u * 8
                d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=rgba((150, 150, 160), int(180 * (1 - u))))
            # a sad grey pill drops out
            gy = min(198, 186 + (t - 2.6) * 40)
            pill(d, 135, gy, col=(130, 130, 136), col2=(180, 180, 186))
        # doctor with clipboard, startled then sighs
        startled = 2.6 < t < 3.4
        spr, _ = doctor(front='clip', prop='clip', mouth='open' if startled else ('neutral' if t > 3.4 else 'smile'),
                        bob=-2 if 2.6 < t < 2.8 else 0, blink=(4.4 < t < 4.6))
        paste(img, spr, 54, 236 - 64)
        if startled:
            d.rectangle([72, 156, 74, 163], fill=rgba(P['red']))
            d.rectangle([72, 165, 74, 166], fill=rgba(P['red']))
        caption(img, "COPIE DE LA PILULE...", 0.4, t, y=24, accent=NEON)
        caption(img, "ÉCHEC DE SYNTHÈSE !", 2.7, t, y=280, accent=P['red'])
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=200)
        return img


# ============================================================ S7 NIGHT THIEF (suggested, shadows only)
class E7:
    dur = 6.6

    def __init__(self):
        self.base = E3().bg

    def frame(self, t):
        img = self.base.copy()
        d = DR(img)
        alarm = t > 2.4
        # darkness, then red alarm light sweeping
        dark = new(W, H, rgba((4, 4, 12), 150))
        img.alpha_composite(dark)
        can = pill_can()
        paste(img, can, 80, 190 - can.height + 2)
        # shadow of a sneaking silhouette on the wall (only a shape)
        k = ease(t / 2.2)
        sx = lerp(-30, 40, k)
        sh = new(W, H)
        sd = ImageDraw.Draw(sh)
        sd.ellipse([sx, 86, sx + 22, 110], fill=rgba((0, 0, 0)))
        sd.rounded_rectangle([sx - 4, 106, sx + 26, 176], radius=8, fill=rgba((0, 0, 0)))
        reach = ease((t - 1.4) / 0.8) * (1 - ease((t - 2.5) / 0.3))
        sd.line([sx + 24, 120, sx + 24 + 30 * reach, 140 + 14 * reach], fill=rgba((0, 0, 0)), width=5)
        # thin flashlight beam sweeping toward the can (the thief stays a shadow)
        if t < 2.5:
            bx0, by0 = sx + 26, 124
            d.polygon([(bx0, by0), (96 + math.sin(t * 2) * 10 - 14, 200), (96 + math.sin(t * 2) * 10 + 14, 200)],
                      fill=rgba((255, 250, 210), 45))
        a = np.array(sh)
        a[:, :, 3] = (a[:, :, 3] * 0.55).astype(np.uint8)
        img.alpha_composite(Image.fromarray(a))
        if alarm:
            ang = t * 5
            for s in (1, -1):
                x2 = 90 + math.cos(ang * s) * 200
                d.polygon([(90, 44), (x2 - 30, H), (x2 + 30, H)], fill=rgba((255, 40, 40), 50))
            d.rectangle([84, 38, 96, 44], fill=rgba((255, 60, 60) if int(t * 6) % 2 else (140, 20, 20)))
            glow(img, 90, 42, 14, (255, 40, 40), 0.4)
        # doctor arrives in the morning light with his coffee, shakes head
        if t > 3.4:
            dk = ease((t - 3.4) / 0.6)
            img.alpha_composite(new(W, H, rgba((255, 220, 200), int(40 * dk))))
            no = int(t * 4) % 2
            spr, _ = doctor(front='coffee', prop='coffee', mouth='neutral', blink=(5.0 < t < 5.1))
            if no:
                spr = spr.transpose(FLIP)
            paste(img, spr, lerp(-40, 30, dk), 236 - 64)
        caption(img, "VOL DE PILULE DÉTECTÉ", 2.5, t, y=24, accent=(255, 60, 60))
        caption(img, "PAS POUR LA GUEULE DE BOIS", 3.8, t, y=280, accent=(240, 200, 80))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=95, cy=176)
        return img


# ============================================================ S8 GOODBYE: closing the vault
class E8:
    dur = 7.2

    def __init__(self):
        self.base = E3().bg
        self.v = E3()

    def frame(self, t):
        img = self.base.copy()
        d = DR(img)
        # empty pedestal: doctor carries the can back to the vault
        if t < 2.0:
            x = lerp(40, 112, ease(t / 2.0))
            spr, _ = doctor(phase=(t * 2) % 1, prop=None)
            paste(img, spr, x, 236 - 64)
            c = pill_can()
            paste(img, c.resize((c.width // 2 * 1, c.height // 2 * 1), Image.NEAREST), x + 28, 236 - 44)
            self.v.vault_door(img, 1.0)
        else:
            k = 1 - ease((t - 2.4) / 1.2)
            self.v.vault_door(img, k)
            x = 112 - ease((t - 2.0) / 1.0) * 60
            spr, _ = doctor(front='wave' if t > 3.6 and int(t * 3) % 2 else 'thumb', mouth='smile',
                            blink=(4.4 < t < 4.5))
            if t < 3.0:
                spr, _ = doctor(phase=(t * 2) % 1)
                spr = spr.transpose(FLIP)
            paste(img, spr, x, 236 - 64)
            if 3.5 < t < 3.7:
                img = letterbox_flash(img, 0.4)
        # lock lights
        for i in range(3):
            on = t > 3.6 + i * 0.2
            d.rectangle([140 + i * 8, 190, 144 + i * 8, 194], fill=rgba(NEON if on else (80, 30, 30)))
        caption(img, "SCP-500 : BIEN AU FROID", 0.4, t, y=22, accent=ICE)
        if t > 4.2:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.2) * 3) % 2 == 0 or t > 5.0:
                paste(img, ts, (W - ts.width) // 2, 96)
        c1 = text_img("SCP-500 : SNORLISON", (200, 204, 220))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (200, 204, 220))
        paste(img, c1, (W - c1.width) // 2, 286)
        paste(img, c2, (W - c2.width) // 2, 298)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=150, cy=150)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7, E8]


META = {
    "title": "Dr Pixel - Épisode 16 : La boîte miracle (SCP-500)",
    "file": "DrPixel-EP016-SCP-500.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et SCP-500",
    "caption": ("Une seule pilule guérit toutes les maladies... et il n'en reste que 47 💊 "
                "Toi, tu la garderais pour quoi ? "
                "#scp #scpfoundation #scp500 #pixelart #animation "
                "· SCP-500 par snorlison, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, le docteur Pixel a rendez-vous dans la pharmacie la plus secrète du monde, une réserve enneigée de la Fondation SCP.",
     "say": "Ce soir, le docteur Pixel a rendez-vous dans la pharmacie la plus secrète du monde, une réserve enneigée de la Fondation S.C.P."},
    {"text": "Pour entrer, il faut une accréditation de niveau quatre. Ici, tout est froid, sec et loin de la lumière vive, comme l'exigent les procédures."},
    {"text": "Au fond du coffre, une simple boîte en plastique. Voici SCP-500, de classe Sûr, et ses quarante-sept pilules rouges.",
     "say": "Au fond du coffre, une simple boîte en plastique. Voici S.C.P. cinq zéro zéro, de classe Sûr, et ses quarante-sept pilules rouges."},
    {"text": "Une seule pilule guérit toutes les maladies du patient, en deux heures environ."},
    {"text": "Le docteur Pixel en reste bouche bée. C'est le rêve de tout médecin."},
    {"text": "Le problème, personne n'a jamais réussi à les reproduire. Chaque tentative de synthèse échoue, alors chaque pilule compte."},
    {"text": "Et non, interdit de s'en servir contre la gueule de bois. Un employé a essayé, et la Fondation n'a pas du tout apprécié."},
    {"text": "Le docteur referme le coffre, avec un petit pincement au cœur. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
