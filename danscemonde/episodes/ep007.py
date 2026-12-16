"""Dans ce monde... #7 : « Mille Mercis ».
Règle : chaque « merci » sincère te fait pousser une plume ; à mille plumes, tu t'envoles.
Twist : s'envoler n'est pas une récompense : personne n'est jamais redescendu du ciel. Malo, le garçon « ingrat »
à zéro plume, fuit les mercis parce que son grand frère s'est envolé il y a trois ans. Il sauve Zélie en lui
criant d'arracher ses plumes ; elle lui dit merci, il souffle sa toute première plume vers le ciel... et tout
là-haut, une main l'attrape.
"""
import math
from PIL import ImageDraw
import film
from stick import Perso
from decors import Decor, Rue, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, FAR_Y, CHAR_H, grad_v, add_glow, multiply_light, rgba, shade, mix,
                  rng, place, lerp, ease, clamp, font)
from film import Plan, A

JAUNE = (255, 214, 64)
ROUGE = (255, 96, 86)
BLEU = (150, 210, 255)
OR = (255, 214, 120)

# ---------------------------------------------------------------------- ailes et vol
# Chaque acteur peut porter : ailes (taille 0..1 ou "1>0.1"), vol (hauteur en tailles de personnage, ou "0>1").
CUR = {}
_actor_state = film.actor_state


def _anim(v, k):
    if isinstance(v, str) and ">" in v:
        a, b = v.split(">", 1)
        return lerp(float(a), float(b), ease(k))
    return float(v or 0)


def _actor_state_vol(ac, k):
    wx, wy, h = _actor_state(ac, k)
    v = _anim(getattr(ac, "vol", 0), k)
    CUR["ac"], CUR["k"] = ac, k
    return wx, wy - v * h, h


film.actor_state = _actor_state_vol

_camera = film.camera


def _camera_borne(plan, k, t, cast, shot_seed, mode=None):
    """Garde le cadre dans le décor, même quand l'effet « tremble » pousse la caméra au bord (vol très haut)."""
    x0, y0, z = _camera(plan, k, t, cast, shot_seed, mode)
    x0 = clamp(x0, 0.0, BW - W / z)
    y0 = clamp(y0, 0.0, BH - H / z)
    return x0, y0, z


film.camera = _camera_borne


def AA(*args, ailes=0, vol=0, battre=False, **kw):
    a = A(*args, **kw)
    a.ailes, a.vol, a.battre = ailes, vol, battre
    return a


def _plume(d, x, y, ang, L, w, alpha=255, col=(252, 252, 255), bord=(150, 172, 215)):
    """Une plume : losange allongé du point (x, y) vers l'angle ang (radians), longueur L, largeur w."""
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = -sa, ca
    tip = (x + ca * L, y + sa * L)
    m1 = (x + ca * L * 0.45 + px * w, y + sa * L * 0.45 + py * w)
    m2 = (x + ca * L * 0.45 - px * w, y + sa * L * 0.45 - py * w)
    d.polygon([(x, y), m1, tip, m2], fill=col + (alpha,), outline=bord + (alpha,))
    d.line([(x, y), tip], fill=bord + (int(alpha * 0.8),), width=max(1, int(w * 0.18)))


class PersoAile(Perso):
    """Perso capable de porter des ailes de plumes et de voler (lit l'acteur courant dans CUR)."""

    def draw(self, dst, x, y, h, pose="debout", face="neutre", t=0.0, look=1, gaze=(0, 0), talk=False,
             light=(255, 236, 210), shadow=True, tremble=0.0, mouth_open=None, blink_seed=0, alpha=255):
        ac, k = CUR.get("ac"), CUR.get("k", 0)
        ailes = _anim(getattr(ac, "ailes", 0), k) if ac is not None else 0
        vol = _anim(getattr(ac, "vol", 0), k) if ac is not None else 0
        if vol > 0.04:
            shadow = False
        if ailes > 0.02:
            hh = h * self.size
            d = ImageDraw.Draw(dst, "RGBA")
            sx, sy = x, y - 0.5 * hh
            flap = math.sin(t * 9) * 0.22 if (getattr(ac, "battre", False) or vol > 0.04) else math.sin(t * 2) * 0.04
            span = 0.7 * hh * (0.25 + 0.75 * ailes)
            n = max(3, int(4 + 6 * ailes))
            for side in (-1, 1):
                for i in range(n):
                    f = i / max(1, n - 1)
                    base = -math.pi / 2 + side * (0.8 + 1.1 * f) - side * flap
                    ang = base if side > 0 else base
                    L = span * (1.0 - 0.45 * f) * (0.9 + 0.1 * math.sin(i * 1.7))
                    w = max(3, hh * 0.045 * (0.6 + 0.6 * ailes))
                    ox = sx + side * hh * 0.04
                    _plume(d, ox, sy, ang, L, w, alpha=int(alpha * 0.96))
            # petit halo doré autour des grandes ailes
        return super().draw(dst, x, y, h, pose=pose, face=face, t=t, look=look, gaze=gaze, talk=talk, light=light,
                            shadow=shadow, tremble=tremble, mouth_open=mouth_open, blink_seed=blink_seed,
                            alpha=alpha)


# ---------------------------------------------------------------------- personnages
CAST = {
    "zelie": PersoAile("Zélie", cheveux="long", couleur_cheveux=(246, 204, 96), accessoire="collier",
                       couleur_acc=(236, 96, 150), taille=0.95),
    "malo": PersoAile("Malo", cheveux="touffe", couleur_cheveux=(44, 32, 30), accessoire="echarpe",
                      couleur_acc=(70, 160, 210), chapeau="bonnet", couleur_chapeau=(210, 64, 60)),
    "frere": PersoAile("Le frère", cheveux="touffe", couleur_cheveux=(44, 32, 30), accessoire="echarpe",
                       couleur_acc=(70, 160, 210), taille=1.1),
    "dame": PersoAile("Madame Odile", cheveux="chignon", couleur_cheveux=(214, 214, 222), lunettes=True,
                      accessoire="sac", couleur_acc=(150, 90, 170), taille=0.9),
    "petit": PersoAile("Petit garçon", cheveux="boucles", couleur_cheveux=(130, 76, 44), chapeau="casquette",
                       couleur_chapeau=(90, 200, 120), taille=0.62),
    "boulanger": PersoAile("Boulanger", cheveux="chauve", accessoire="tablier", couleur_acc=(246, 244, 236)),
    "fille": PersoAile("Passante", cheveux="queue", couleur_cheveux=(34, 30, 30), accessoire="noeud",
                       couleur_acc=(250, 170, 60), taille=0.93),
    "garcon": PersoAile("Passant", cheveux="pic", couleur_cheveux=(196, 116, 60), accessoire="cravate",
                        couleur_acc=(60, 90, 170)),
}


# ---------------------------------------------------------------------- décors sur mesure
class PlaceFete(Decor):
    """Place pavée en fin d'après-midi : clocher au fond, façades pastel, guirlandes de fanions, podium rond."""

    def __init__(self, heure="soir", seed=77):
        super().__init__(heure, seed)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (90, 120, 200)), (0.3, (250, 160, 130)), (0.46, (255, 205, 150)),
                                  (1, (255, 230, 190))])
        add_glow(a, BW * 0.2, HORIZON - 380, 360, (255, 220, 160), 0.9)
        r = rng(self.seed)
        d = self.canvas()
        base = FAR_Y - 30
        # façades du fond (de part et d'autre du clocher)
        cols = [(236, 150, 120), (250, 214, 140), (150, 190, 200), (214, 150, 190), (180, 210, 150)]
        x = -40
        i = 0
        while x < BW + 40:
            w = r.randint(220, 300)
            hgt = r.randint(520, 760)
            if abs(x + w / 2 - VPX) < 260:
                x += w
                continue
            c = cols[i % len(cols)]
            self.box(x, base - hgt, x + w, base, c, k=0.02)
            d = self.canvas()
            d.polygon([(x - 14, base - hgt), (x + w + 14, base - hgt), (x + w / 2, base - hgt - 120)],
                      fill=rgba(shade(c, -0.3)))
            for row in range(3):
                for cc in range(2):
                    wx = x + 40 + cc * (w - 120)
                    wy = base - hgt + 70 + row * 170
                    if wy + 110 < base - 40:
                        d.rectangle([wx, wy, wx + 70, wy + 100], fill=rgba((255, 226, 160)))
                        d.rectangle([wx - 8, wy + 100, wx + 78, wy + 112], fill=rgba(shade(c, -0.2)))
            x += w + 6
            i += 1
        # clocher central
        tw = 300
        tx0, tx1 = VPX - tw / 2, VPX + tw / 2
        ttop = base - 1180
        self.box(tx0, ttop, tx1, base, (226, 200, 170), k=0.02)
        d = self.canvas()
        d.polygon([(tx0 - 30, ttop), (tx1 + 30, ttop), (VPX, ttop - 300)], fill=rgba((120, 70, 80)))
        # cloche
        d.rectangle([VPX - 80, ttop + 50, VPX + 80, ttop + 230], fill=rgba((80, 60, 70)))
        d.pieslice([VPX - 60, ttop + 70, VPX + 60, ttop + 230], 180, 360, fill=rgba((240, 190, 80)))
        d.rectangle([VPX - 60, ttop + 148, VPX + 60, ttop + 172], fill=rgba((240, 190, 80)))
        # horloge
        cy = ttop + 420
        d.ellipse([VPX - 100, cy - 100, VPX + 100, cy + 100], fill=rgba((252, 246, 232)),
                  outline=rgba((90, 60, 60)), width=12)
        d.line([VPX, cy, VPX, cy - 70], fill=rgba((40, 30, 40)), width=10)
        d.line([VPX, cy, VPX + 50, cy + 20], fill=rgba((40, 30, 40)), width=10)
        # porte du clocher
        d.rounded_rectangle([VPX - 80, base - 260, VPX + 80, base], radius=70, fill=rgba((110, 70, 60)))
        # sol pavé
        self.flush()
        a[base:] = grad_v(BW, BH - base, [(0, (176, 150, 140)), (1, (214, 186, 160))])
        d = self.canvas()
        y = base + 10
        step = 22
        row = 0
        while y < BH:
            d.line([0, y, BW, y], fill=rgba((150, 124, 116)), width=3)
            off = (row % 2) * 0.5
            n = 18
            for c in range(n + 1):
                xx = lerp(-200, BW + 200, (c + off) / n)
                xx = VPX + (xx - VPX) * (0.5 + 0.5 * (y - base) / (BH - base)) * 1.3
                d.line([xx, y, xx, y + step], fill=rgba((158, 132, 122)), width=3)
            step *= 1.18
            y += step
            row += 1
        # podium rond (centre)
        px, py, s = place(0.5, 0.5)
        d.ellipse([px - 330 * s, py - 70 * s, px + 330 * s, py + 70 * s], fill=rgba((200, 60, 70)))
        d.ellipse([px - 300 * s, py - 58 * s, px + 300 * s, py + 58 * s], outline=rgba((255, 214, 120)),
                  width=int(8 * s) + 1)
        # banderole « 1000 MERCIS » entre deux mâts
        for mx in (0.2, 0.8):
            fx, fy, s2 = place(mx, 0.62)
            d.rectangle([fx - 8 * s2, fy - 900 * s2, fx + 8 * s2, fy], fill=rgba((90, 70, 80)))
            self.ground_shadow(fx, fy, 40 * s2, 10 * s2)
        d = self.canvas()
        l, ly, s3 = place(0.2, 0.62)
        rr, _, _ = place(0.8, 0.62)
        top = ly - 880 * s3
        d.rectangle([l, top, rr, top + 150 * s3], fill=rgba((40, 110, 170)))
        f = font(int(110 * s3))
        txt = "1000 MERCIS"
        tw_ = d.textlength(txt, font=f)
        d.text(((l + rr) / 2 - tw_ / 2, top + 14 * s3), txt, font=f, fill=(255, 236, 170, 255))
        # guirlandes de fanions
        cols_f = [(255, 90, 90), (255, 210, 70), (90, 190, 255), (140, 220, 120), (240, 130, 220)]
        for (y0, sag) in ((330, 140), (560, 110)):
            pts = [(lerp(-20, BW + 20, j / 20), y0 + sag * math.sin(math.pi * j / 20)) for j in range(21)]
            d.line(pts, fill=rgba((70, 60, 70)), width=4)
            for j, (fx, fy) in enumerate(pts[:-1]):
                c = cols_f[j % len(cols_f)]
                d.polygon([(fx + 8, fy + 4), (fx + 70, fy + 4), (fx + 39, fy + 80)], fill=rgba(c))
        # lanternes chaudes sur les façades
        for (lx, ly2) in ((260, base - 380), (BW - 260, base - 420), (520, base - 300), (BW - 520, base - 320)):
            d.ellipse([lx - 26, ly2 - 26, lx + 26, ly2 + 26], fill=rgba((255, 214, 140)))
            self.glows.append((lx, ly2, 60, (255, 210, 140)))
        self.flush()
        for (lx, ly2) in ((260, base - 380), (BW - 260, base - 420), (520, base - 300), (BW - 520, base - 320)):
            add_glow(self.a, lx, ly2, 160, (255, 200, 130), 0.5)
        multiply_light(self.a, BW * 0.3, HORIZON - 300, 1800, self.light, 0.22)


class Ciel(Decor):
    """En plein ciel au-dessus de la ville : nuages dorés, soleil bas, toits minuscules tout en bas."""

    def __init__(self, heure="soir", seed=71, sombre=False):
        super().__init__(heure, seed)
        self.sombre = sombre

    def build(self):
        a = self.a
        if self.sombre:
            stops = [(0, (40, 46, 110)), (0.5, (120, 120, 190)), (1, (230, 180, 170))]
        else:
            stops = [(0, (70, 130, 220)), (0.45, (150, 196, 245)), (0.8, (255, 210, 170)), (1, (255, 186, 140))]
        a[:, :] = grad_v(BW, BH, stops)
        add_glow(a, BW * 0.8, 700, 380, (255, 244, 210), 1.1)
        r = rng(self.seed)

        def clouds(dd):
            for _ in range(11):
                cx, cy = r.uniform(-100, BW + 100), r.uniform(150, BH - 700)
                sc = r.uniform(0.6, 1.4)
                for k in range(6):
                    rr = r.uniform(60, 130) * sc
                    ox = (k - 2.5) * 80 * sc
                    dd.ellipse([cx + ox - rr, cy - rr * 0.6, cx + ox + rr, cy + rr * 0.6],
                               fill=(255, 246, 236, 215))
        self.soft(clouds, blur=16)
        # ville minuscule tout en bas
        d = self.canvas()
        gy = BH - 420
        d.rectangle([0, gy, BW, BH], fill=rgba((150, 130, 150)))
        x = 0
        cols = [(236, 150, 120), (250, 214, 140), (150, 190, 200), (214, 150, 190)]
        i = 0
        while x < BW:
            w = r.randint(50, 90)
            hgt = r.randint(60, 140)
            c = cols[i % 4]
            d.rectangle([x, gy - hgt, x + w, gy + 30], fill=rgba(c))
            d.polygon([(x - 4, gy - hgt), (x + w + 4, gy - hgt), (x + w / 2, gy - hgt - 40)],
                      fill=rgba(shade(c, -0.35)))
            x += w + r.randint(4, 16)
            i += 1
        d.rectangle([VPX - 22, gy - 300, VPX + 22, gy], fill=rgba((226, 200, 170)))
        d.polygon([(VPX - 34, gy - 300), (VPX + 34, gy - 300), (VPX, gy - 360)], fill=rgba((120, 70, 80)))
        self.flush()
        # brume au-dessus de la ville
        self.soft(lambda dd: dd.rectangle([0, gy - 200, BW, gy + 60], fill=(255, 236, 220, 120)), blur=50)
        multiply_light(self.a, BW * 0.8, 700, 2200, self.light, 0.2)


DECORS = {
    "place": PlaceFete(),
    "regle": Projecteur(couleur=BLEU, fond=(22, 40, 86)),
    "ruelle": Rue(heure="nuit", couleurs=((70, 140, 150), (150, 100, 150), (176, 96, 80), (90, 110, 170)),
                  sol=(66, 70, 96), seed=71, pluie_sol=True),
    "ciel": Ciel(),
    "ciel_sombre": Ciel(sombre=True, seed=73),
    "souvenir": Projecteur(couleur=(255, 226, 170), fond=(76, 52, 40)),
}


# ---------------------------------------------------------------------- dessins sur mesure
def velo(x, d):
    """Un vélo posé au sol (roues, cadre, guidon)."""

    def dessin(img, t, ctx):
        wx, wy, s = place(x, d)
        dr = ImageDraw.Draw(img, "RGBA")
        z = ctx.zoom
        R = 95 * s
        lw = max(3, int(12 * s * z))
        c1 = ctx.w2s(wx - 150 * s, wy - R)
        c2 = ctx.w2s(wx + 150 * s, wy - R)
        rr = R * z
        for (cx, cy) in (c1, c2):
            dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(40, 40, 50, 255), width=lw)
            dr.ellipse([cx - rr * 0.12, cy - rr * 0.12, cx + rr * 0.12, cy + rr * 0.12], fill=(120, 120, 130, 255))
        sel = ctx.w2s(wx - 40 * s, wy - R * 2.2)
        gui = ctx.w2s(wx + 110 * s, wy - R * 2.5)
        ped = ctx.w2s(wx, wy - R)
        col = (220, 70, 70, 255)
        dr.line([c1, ped, sel, c1], fill=col, width=lw)
        dr.line([ped, (gui[0] - 20 * z * s, gui[1] + 30 * z * s), c2], fill=col, width=lw)
        dr.line([sel, (gui[0] - 20 * z * s, gui[1] + 30 * z * s)], fill=col, width=lw)
        dr.line([(gui[0] - 50 * z * s, gui[1]), (gui[0] + 30 * z * s, gui[1])], fill=(40, 40, 50, 255), width=lw)
        dr.ellipse([sel[0] - 40 * z * s, sel[1] - 14 * z * s, sel[0] + 40 * z * s, sel[1] + 14 * z * s],
                   fill=(40, 40, 50, 255))

    return dessin


def plumes_qui_tombent(n=26, seed=5):
    """Des plumes arrachées qui tombent en tournoyant (coordonnées écran)."""

    def dessin(img, t, ctx):
        dr = ImageDraw.Draw(img, "RGBA")
        r = rng(seed)
        for _ in range(n):
            x0, y0, sp = r.uniform(W * 0.15, W * 0.85), r.uniform(-H * 0.2, H * 0.4), r.uniform(160, 360)
            y = y0 + t * sp
            x = x0 + math.sin(t * 2.2 + x0) * 60
            ang = math.pi / 2 + math.sin(t * 3 + y0) * 0.9
            _plume(dr, x, y, ang, 70, 14, alpha=235)

    return dessin


def plume_et_main():
    """La plume de Malo monte vers les nuages ; tout là-haut, une main sort d'un nuage et l'attrape."""

    def dessin(img, t, ctx):
        k = CUR.get("k", 0)
        dr = ImageDraw.Draw(img, "RGBA")
        # nuage du haut
        for (cx, cy, rr) in ((W * 0.42, 230, 150), (W * 0.6, 200, 170), (W * 0.76, 250, 130), (W * 0.3, 270, 110)):
            dr.ellipse([cx - rr, cy - rr * 0.6, cx + rr, cy + rr * 0.6], fill=(255, 250, 244, 245))
        # la plume monte
        kk = clamp(k / 0.75)
        px = lerp(W * 0.48, W * 0.6, ease(kk)) + math.sin(t * 3) * 30 * (1 - kk)
        py = lerp(H * 0.62, 390, ease(kk))
        if k < 0.97:
            _plume(dr, px, py + 80, -math.pi / 2 + math.sin(t * 4) * 0.4, 160, 28, alpha=255,
                   col=(255, 246, 214), bord=(230, 180, 80))
            dr.ellipse([px - 60, py - 10, px + 60, py + 110], outline=(255, 220, 120, 90), width=6)
        # la main qui sort du nuage
        if k > 0.55:
            m = ease(clamp((k - 0.55) / 0.3))
            hx, hy = W * 0.6, lerp(240, 400, m)
            dr.line([(W * 0.6, 200), (hx, hy)], fill=(40, 30, 40, 255), width=62)
            dr.line([(W * 0.6, 200), (hx, hy)], fill=(255, 214, 180, 255), width=50)
            dr.ellipse([hx - 70, hy - 50, hx + 70, hy + 80], fill=(255, 214, 180, 255), outline=(40, 30, 40, 255),
                       width=7)
            for fdx in (-50, -18, 18, 50):
                dr.line([(hx + fdx, hy + 50), (hx + fdx * 1.2, hy + 50 + 70 * m)], fill=(255, 214, 180, 255),
                        width=22)
            # manche avec l'écharpe bleue (comme celle de Malo)
            dr.rectangle([W * 0.6 - 44, 190, W * 0.6 + 44, 250], fill=(70, 160, 210, 255))

    return dessin


# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, chaque *merci* te fait pousser une plume.", "place", cam="zoom", trans="noir",
         sfx="whoosh", fx=["poussiere"],
         acteurs=[AA("dame", 0.28, 0.35, pose="donne", face="heureux", look=1, parle=True),
                  AA("zelie", 0.6, 0.35, pose="debout>joie", face="content>rire", look=-1, a=0.5,
                     ailes="0.55>0.75", etiquette="+1 PLUME")], cible="zelie"),
    Plan("À *mille* plumes, tu t'envoles. Tout le monde en rêve.", "regle", cam="gros", trans="flash", sfx="ding",
         fx=["lumiere", "poussiere"],
         acteurs=[AA("garcon", 0.5, 0.3, pose="joie", face="emerveille", look=1, ailes=1, vol="0>0.35",
                     battre=True, aura=BLEU)]),
    Plan("Zélie en a *neuf cent quatre-vingt-dix-neuf*.", "place", cam="moyen", trans="whip", sfx="pop",
         compteur=(0, 999, " PLUMES"), couleur_texte=JAUNE,
         acteurs=[AA("zelie", 0.5, 0.45, pose="triomphe", face="fier", look=1, ailes=0.97)]),
    Plan("Toute la ville l'*adore*.", "place", cam="large", sfx="pop", fx=["coeurs"],
         acteurs=[AA("boulanger", 0.18, 0.3, pose="joie", face="rire", look=1),
                  AA("fille", 0.82, 0.32, pose="salue", face="heureux", look=-1),
                  AA("dame", 0.3, 0.62, pose="joie", face="heureux", look=1),
                  AA("garcon", 0.72, 0.65, pose="joie", face="rire", look=-1),
                  AA("zelie", 0.5, 0.48, pose="salue", face="heureux", look=1, ailes=0.97)], cible="zelie"),
    Plan("Malo, lui, n'a *aucune* plume. Zéro.", "place", cam="reaction", sfx="boum",
         texte_ecran="0 PLUME", couleur_texte=ROUGE,
         acteurs=[AA("malo", 0.82, 0.25, pose="attente", face="triste", look=-1)]),
    # --- le secret de Malo
    Plan("Pourtant, la nuit, il aide tout le monde en *cachette*.", "ruelle", cam="travelling", trans="noir",
         sfx="whoosh", fx=["neige"],
         acteurs=[AA("malo", 0.25, 0.3, marche=True, vers=(0.62, 0.4), face="determine", look=1)], cible="malo"),
    Plan("Il répare un vélo. Il rend un portefeuille perdu.", "ruelle", cam="moyen", sfx="tic", fx=["neige"],
         acteurs=[AA("malo", 0.36, 0.3, pose="genoux", face="content", look=1)], dessin=velo(0.66, 0.32),
         cible="malo"),
    Plan("Et il *s'enfuit* avant qu'on lui dise merci.", "ruelle", cam="large", trans="whip", sfx="whoosh",
         fx=["neige"],
         acteurs=[AA("dame", 0.72, 0.42, pose="salue", face="choc", look=-1, parle=True),
                  AA("malo", 0.45, 0.3, court=True, vers=(0.02, 0.15), face="gene", look=-1)], cible="dame"),
    Plan("On le traite de *bizarre*. D'ingrat.", "place", cam="moyen", trans="flash", sfx="pop",
         acteurs=[AA("fille", 0.25, 0.4, pose="montre", face="malicieux", look=1, parle=True),
                  AA("boulanger", 0.45, 0.48, pose="bras_croises", face="mefiant", look=1),
                  AA("malo", 0.74, 0.3, pose="attente", face="triste", look=-1)], cible="malo"),
    # --- le grand jour
    Plan("Ce matin, Zélie va recevoir son *millième* merci.", "place", cam="plongee_lente", trans="noir",
         sfx="ding", fx=["confettis"], texte_ecran="999 / 1000", couleur_texte=JAUNE,
         acteurs=[AA("zelie", 0.5, 0.5, pose="joie", face="rire", look=1, ailes=0.98)]),
    Plan("Toute la ville vient la voir *décoller*.", "place", cam="travelling", sfx="pop", fx=["confettis"],
         acteurs=[AA("boulanger", 0.15, 0.25, pose="joie", face="rire", look=1),
                  AA("dame", 0.35, 0.2, pose="salue", face="heureux", look=1),
                  AA("fille", 0.68, 0.22, pose="joie", face="rire", look=-1),
                  AA("garcon", 0.86, 0.28, pose="montre", face="emerveille", look=-1),
                  AA("zelie", 0.5, 0.5, pose="salue", face="heureux", look=1, ailes=0.98)], cible="zelie"),
    Plan("Soudain, Malo hurle : ne la remerciez *pas* !", "place", cam="tres_gros", trans="flash", sfx="boum",
         fx=["tremble"],
         acteurs=[AA("malo", 0.2, 0.3, pose="tend", face="colere", look=1, parle=True, tremble=0.4)]),
    Plan("La foule le *hue*. Même Zélie lui tourne le dos.", "place", cam="moyen", sfx="glitch",
         acteurs=[AA("boulanger", 0.62, 0.3, pose="colere", face="colere", look=-1, parle=True),
                  AA("fille", 0.8, 0.35, pose="montre", face="colere", look=-1),
                  AA("zelie", 0.5, 0.5, pose="bras_croises", face="mefiant", look=1, ailes=0.98),
                  AA("malo", 0.24, 0.3, pose="recule", face="peur", look=1)], cible="malo"),
    Plan("Un petit garçon s'avance et dit : *merci*, Zélie.", "place", cam="gros", trans="zoom", sfx="ding",
         acteurs=[AA("zelie", 0.62, 0.45, pose="debout", face="content", look=-1, ailes=0.98),
                  AA("petit", 0.4, 0.3, pose="tend", face="heureux", look=1, parle=True)], cible="petit"),
    Plan("Ses ailes s'ouvrent. Elle *s'envole* sous les bravos.", "place", cam="recul", trans="flash",
         sfx="whoosh", fx=["confettis", "lumiere"],
         acteurs=[AA("dame", 0.2, 0.25, pose="joie", face="rire", look=1),
                  AA("petit", 0.38, 0.2, pose="joie", face="emerveille", look=1),
                  AA("boulanger", 0.8, 0.28, pose="joie", face="rire", look=-1),
                  AA("zelie", 0.55, 0.5, pose="triomphe", face="rire", look=1, ailes=1, vol="0>0.9",
                     aura=OR)], cible="zelie"),
    Plan("Elle monte. Plus haut. *Encore* plus haut.", "ciel", cam="zoom", trans="whip", sfx="whoosh",
         acteurs=[AA("zelie", 0.5, 0.3, pose="joie", face="rire", look=1, ailes=1, vol="0.4>1.0")]),
    Plan("Puis son sourire s'efface. Elle ne peut plus *redescendre*.", "ciel_sombre", cam="gros", sfx="battement",
         fx=["tremble"],
         acteurs=[AA("zelie", 0.5, 0.3, pose="debout>peur", face="content>horreur", look=1, a=0.35, ailes=1,
                     vol="1.0>1.3", tremble=0.4)]),
    # --- la révélation
    Plan("Personne n'est jamais *revenu* du ciel.", "place", cam="large", trans="flash", sfx="boum",
         fx=["noir_blanc"],
         acteurs=[AA("dame", 0.22, 0.35, pose="choc", face="choc", look=1),
                  AA("boulanger", 0.78, 0.38, pose="mains_tete", face="horreur", look=-1),
                  AA("petit", 0.45, 0.2, pose="peur", face="peur", look=1),
                  AA("malo", 0.62, 0.25, pose="attente", face="triste", look=-1)], cible="malo"),
    Plan("Malo le sait : son frère s'est envolé il y a *trois ans*.", "souvenir", cam="moyen", trans="noir",
         sfx="battement", fx=["sepia", "poussiere"], texte_ecran="IL Y A 3 ANS", couleur_texte=OR,
         acteurs=[AA("frere", 0.58, 0.35, pose="salue", face="soulage", look=-1, ailes=1, vol="0.05>0.4"),
                  AA("malo", 0.36, 0.25, pose="tend", face="pleure", look=1, taille=0.8)], cible="malo"),
    Plan("Voilà pourquoi il fuit *tous* les mercis.", "place", cam="reaction", trans="zoom", sfx="battement",
         acteurs=[AA("malo", 0.5, 0.25, pose="pleure", face="pleure", look=1)]),
    # --- le sauvetage
    Plan("Il crie : Zélie, *arrache* tes plumes !", "place", cam="gros", trans="whip", sfx="boum", fx=["tremble"],
         acteurs=[AA("malo", 0.45, 0.25, pose="tend", face="determine", look=1, parle=True, regard=(0.4, -1))]),
    Plan("Elle hésite. Puis elle les arrache, une par une.", "ciel_sombre", cam="moyen", sfx="pop",
         acteurs=[AA("zelie", 0.5, 0.3, pose="mains_tete", face="pleure", look=1, ailes="1>0.05", vol="1.2>1.1",
                     tremble=0.3)], dessin=plumes_qui_tombent()),
    Plan("Et elle tombe, droit dans les *bras* de Malo.", "place", cam="plongee_lente", trans="whip", sfx="boum",
         fx=["poussiere"],
         acteurs=[AA("malo", 0.42, 0.3, pose="tend", face="peur", look=1, regard=(0.3, -1)),
                  AA("zelie", 0.55, 0.3, pose="choc", face="horreur", look=-1, vol="1.4>0.05")], cible="malo"),
    Plan("Elle murmure merci. Une plume pousse sur *Malo*.", "place", cam="gros", sfx="ding",
         fx=["lumiere"],
         acteurs=[AA("malo", 0.42, 0.3, pose="debout", face="choc>content", look=1, a=0.5, ailes="0>0.12",
                     etiquette="+1 PLUME"),
                  AA("zelie", 0.6, 0.3, pose="genoux", face="soulage", look=-1, parle=True)], cible="malo"),
    # --- le retournement final
    Plan("Il la souffle au vent. Tout là-haut, une main l'*attrape*.", "ciel", cam="large", trans="flash",
         sfx="ding", fx=["poussiere"],
         acteurs=[AA("malo", 0.25, 0.0, pose="tend", face="emerveille", look=1, regard=(0.4, -1), vol=0.1,
                     ailes=0.12)],
         dessin=plume_et_main(), cible="malo"),
    Plan("Et toi, tu crois que son *frère* est vivant là-haut ?", "regle", cam="gros", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=JAUNE,
         acteurs=[AA("malo", 0.5, 0.3, pose="montre", face="mefiant", look=1, regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #7 : Mille Mercis",
    "file": "DansCeMonde-007-MilleMercis.mp4",
    "rev": 2,
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, chaque merci te donne une plume 🪶",
    "caption": ("Dans ce monde, chaque merci te fait pousser une plume… et à mille, tu t'envoles. Mais personne "
                "n'est jamais redescendu. Et toi, tu crois que le frère de Malo est vivant là-haut ? 👀 "
                "Dis-le en commentaire. #danscemonde #histoire #animation #stickman #storytime #fyp"),
}
