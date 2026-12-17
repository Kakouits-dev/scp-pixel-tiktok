"""Dans ce monde... #8 : « Les Gris ».
Règle : ta peau prend la couleur de ton humeur ; si tu restes gris trois jours, on t'envoie derrière le Mur.
Twist : derrière le Mur, tout est en couleurs (on y a le droit d'être triste, alors on guérit), la maman de Lila,
qu'on disait morte, y est vivante... et le père de Lila, qui l'a laissée partir sans un mot, est gris lui aussi
sous sa peinture jaune depuis un an.
"""
import math
from PIL import ImageDraw
import film
from stick import Perso
from decors import Decor, Interieur, Rue, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, FAR_Y, grad_v, add_glow, multiply_light, rgba, shade, mix, rng,
                  place, lerp, ease, clamp, font)
from film import Plan, A

JAUNE = (255, 214, 64)
ROUGE = (255, 96, 86)
BLEU_TXT = (150, 210, 255)

# ---------------------------------------------------------------------- couleur de peau = humeur
HUMEURS = {
    "jaune": (255, 210, 84), "orange": (255, 166, 96), "rose": (255, 158, 182), "vert": (150, 214, 122),
    "bleu": (126, 178, 242), "violet": (186, 142, 228), "gris": (160, 160, 168), "gris_fonce": (126, 126, 136),
}
CUR = {}
_actor_state = film.actor_state


def _actor_state_cur(ac, k):
    CUR["ac"], CUR["k"] = ac, k
    return _actor_state(ac, k)


film.actor_state = _actor_state_cur


def _num(v, k):
    if isinstance(v, str) and ">" in v:
        a, b = v.split(">", 1)
        return lerp(float(a), float(b), ease(k))
    return float(v or 0)


def _peau(v, k):
    if ">" in v:
        a, b = v.split(">", 1)
        c = mix(HUMEURS[a], HUMEURS[b], ease(clamp((k - 0.15) / 0.7)))
    else:
        c = HUMEURS[v]
    return tuple(int(x) // 6 * 6 for x in c)      # couleurs arrondies : moins de têtes à recalculer


def AA(*args, peau=None, coule=0, pinceau=False, **kw):
    """Acteur avec : peau (humeur, ou "jaune>gris"), coule (peinture jaune qui dégouline, 0..1 ou "0>1"),
    pinceau (tient un pinceau de peinture jaune près du visage)."""
    a = A(*args, **kw)
    a.peau, a.coule, a.pinceau = peau, coule, pinceau
    return a


class PersoHumeur(Perso):
    """Perso dont la tête prend la couleur de son humeur (lue sur l'acteur courant)."""

    def __init__(self, *args, humeur="jaune", **kw):
        super().__init__(*args, **kw)
        self.humeur = humeur

    def draw(self, dst, x, y, h, **kw):
        ac, k = CUR.get("ac"), CUR.get("k", 0)
        v = (getattr(ac, "peau", None) if ac is not None else None) or self.humeur
        self.skin = _peau(v, k)
        head = super().draw(dst, x, y, h, **kw)
        if not head or ac is None:
            return head
        hx, hy, R = head
        d = ImageDraw.Draw(dst, "RGBA")
        alpha = kw.get("alpha", 255)
        c = _num(getattr(ac, "coule", 0), k)
        if c > 0.01:
            pj = HUMEURS["jaune"]
            # reste de peinture sur le haut du crâne
            d.chord([hx - R * 0.97, hy - R * 0.97, hx + R * 0.97, hy + R * 0.97], 218, 322,
                    fill=rgba(pj, int(alpha * 0.92)))
            t = kw.get("t", 0)
            for i, (dx, L) in enumerate(((-0.9, 1.2), (-0.74, 0.8), (-0.2, 0.12), (0.18, 0.1), (0.74, 0.9),
                                          (0.9, 1.3))):
                x0 = hx + dx * R
                y0 = hy - R * math.sqrt(max(0.0, 1 - dx * dx)) * 0.62
                y1 = y0 + R * L * c * (1 + 0.06 * math.sin(t * 3 + i))
                w = R * (0.08 + 0.025 * (i % 2))
                d.line([(x0, y0), (x0, y1)], fill=rgba(pj, alpha), width=int(w * 2))
                d.ellipse([x0 - w * 1.25, y1 - w, x0 + w * 1.25, y1 + w * 1.6], fill=rgba(pj, alpha))
        if getattr(ac, "pinceau", False):
            lk = kw.get("look", 1)
            bx, by = hx + lk * R * 1.25, hy + R * 0.35
            ang = math.radians(-40)
            ex, ey = bx + lk * math.cos(ang) * R * 1.3, by - math.sin(ang) * R * 1.3
            d.line([(bx, by), (ex, ey)], fill=(140, 90, 60, alpha), width=max(3, int(R * 0.16)))
            d.ellipse([bx - R * 0.2, by - R * 0.2, bx + R * 0.2, by + R * 0.2], fill=(255, 210, 84, alpha),
                      outline=(90, 70, 50, alpha), width=max(2, int(R * 0.04)))
        return head


# ---------------------------------------------------------------------- personnages
CAST = {
    "lila": PersoHumeur("Lila", cheveux="boucles", couleur_cheveux=(214, 104, 52), accessoire="noeud",
                        couleur_acc=(80, 150, 230), taille=0.86, humeur="gris"),
    "papa": PersoHumeur("Papa", cheveux="court", couleur_cheveux=(86, 60, 46), accessoire="cravate",
                        couleur_acc=(70, 140, 110), taille=1.08, humeur="jaune"),
    "maman": PersoHumeur("Maman", cheveux="boucles", couleur_cheveux=(214, 104, 52), accessoire="collier",
                         couleur_acc=(250, 214, 110), humeur="rose"),
    "vieux": PersoHumeur("Le vieil homme", cheveux="chauve", lunettes=True, accessoire="echarpe",
                         couleur_acc=(200, 110, 190), taille=0.92, humeur="violet"),
    "eleve1": PersoHumeur("Élève", cheveux="pic", couleur_cheveux=(40, 36, 40), accessoire="sac",
                          couleur_acc=(230, 120, 60), taille=0.88, humeur="jaune"),
    "eleve2": PersoHumeur("Élève 2", cheveux="queue", couleur_cheveux=(244, 204, 90), accessoire="noeud",
                          couleur_acc=(230, 70, 90), taille=0.86, humeur="orange"),
    "garde1": PersoHumeur("Gardien", cheveux="court", couleur_cheveux=(30, 30, 34), chapeau="casquette",
                          couleur_chapeau=(64, 66, 80), accessoire="medaille", taille=1.14, humeur="jaune"),
    "garde2": PersoHumeur("Gardien 2", cheveux="court", couleur_cheveux=(30, 30, 34), chapeau="casquette",
                          couleur_chapeau=(64, 66, 80), accessoire="medaille", taille=1.14, humeur="jaune"),
    "passant": PersoHumeur("Passant", cheveux="meche", couleur_cheveux=(120, 70, 50), accessoire="sac",
                           couleur_acc=(90, 160, 120), humeur="rose"),
    "passante": PersoHumeur("Passante", cheveux="long", couleur_cheveux=(40, 30, 30), accessoire="collier",
                            couleur_acc=(255, 120, 150), taille=0.95, humeur="orange"),
    "homme_gris": PersoHumeur("Homme gris", cheveux="touffe", couleur_cheveux=(90, 90, 96), accessoire="echarpe",
                              couleur_acc=(110, 110, 120), humeur="gris"),
    "hab_bleu": PersoHumeur("Habitante bleue", cheveux="chignon", couleur_cheveux=(60, 50, 110), accessoire="noeud",
                            couleur_acc=(255, 200, 80), taille=0.95, humeur="bleu"),
    "hab_vert": PersoHumeur("Habitant vert", cheveux="pic", couleur_cheveux=(200, 120, 60), accessoire="tablier",
                            couleur_acc=(250, 240, 220), humeur="vert"),
}


# ---------------------------------------------------------------------- décors sur mesure
class PlaceSourires(Decor):
    """Place du matin, maisons bonbons, grand panneau « SOURIEZ ! », et au loin le Mur gris qui barre l'horizon."""

    def __init__(self, heure="jour", seed=81):
        super().__init__(heure, seed)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (110, 196, 232)), (0.42, (196, 236, 230)), (0.5, (255, 236, 204)),
                                  (1, (255, 236, 204))])
        add_glow(a, BW * 0.22, 420, 300, (255, 250, 220), 1.1)
        r = rng(self.seed)
        base = FAR_Y - 30
        d = self.canvas()
        # le Mur gris au loin, sur toute la largeur
        d.rectangle([0, HORIZON - 330, BW, base], fill=rgba((150, 152, 162)))
        for x in range(0, BW + 60, 60):
            d.rectangle([x, HORIZON - 360, x + 34, HORIZON - 330], fill=rgba((150, 152, 162)))
        for yy in range(HORIZON - 300, base, 46):
            d.line([0, yy, BW, yy], fill=rgba((134, 136, 146)), width=3)
        d.rectangle([VPX - 70, HORIZON - 160, VPX + 70, base], fill=rgba((92, 94, 106)))
        # maisons bonbons (laissent voir la porte du Mur au centre)
        cols = [(255, 160, 170), (255, 214, 120), (150, 220, 200), (190, 170, 240), (255, 190, 130), (160, 210, 250)]
        x, i = -30, 0
        while x < BW + 30:
            w = r.randint(200, 270)
            hgt = r.randint(420, 600)
            if abs(x + w / 2 - VPX) < 230:
                x += w
                continue
            c = cols[i % len(cols)]
            self.box(x, base - hgt, x + w, base, c, k=0.02)
            d = self.canvas()
            d.ellipse([x - 10, base - hgt - 150, x + w + 10, base - hgt + 90], fill=rgba(shade(c, -0.22)))
            d.rectangle([x, base - hgt + 20, x + w, base - hgt + 90], fill=rgba(c))
            for cc in range(2):
                wx = x + 38 + cc * (w - 130)
                wy = base - hgt + 120
                d.ellipse([wx, wy, wx + 74, wy + 74], fill=rgba((255, 250, 220)), outline=rgba((255, 255, 255)),
                          width=8)
            d.rounded_rectangle([x + w / 2 - 50, base - 190, x + w / 2 + 50, base], radius=48,
                                fill=rgba(shade(c, -0.35)))
            x += w + 8
            i += 1
        # sol : grandes dalles crème et pêche
        self.flush()
        a[base:] = grad_v(BW, BH - base, [(0, (240, 200, 180)), (1, (255, 226, 204))])
        d = self.canvas()
        for k in range(-12, 13):
            d.line([VPX + k * 70, base, VPX + k * 360, BH], fill=rgba((230, 182, 164)), width=5)
        y, step = base + 10, 30
        while y < BH:
            d.line([0, y, BW, y], fill=rgba((230, 182, 164)), width=5)
            step *= 1.3
            y += step
        # grand panneau « SOURIEZ ! » avec un soleil qui sourit
        px, py, s = place(0.84, 0.55)
        d.rectangle([px - 12 * s, py - 1050 * s, px + 12 * s, py], fill=rgba((80, 70, 90)))
        cx, cy, R = px, py - 1150 * s, 190 * s
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=rgba((255, 210, 70)), outline=rgba((230, 150, 40)),
                  width=int(14 * s) + 1)
        d.ellipse([cx - 80 * s, cy - 70 * s, cx - 40 * s, cy - 10 * s], fill=rgba((60, 40, 40)))
        d.ellipse([cx + 40 * s, cy - 70 * s, cx + 80 * s, cy - 10 * s], fill=rgba((60, 40, 40)))
        d.arc([cx - 110 * s, cy - 60 * s, cx + 110 * s, cy + 120 * s], 20, 160, fill=rgba((60, 40, 40)),
              width=int(18 * s) + 1)
        f = font(int(96 * s))
        txt = "SOURIEZ !"
        tw = d.textlength(txt, font=f)
        d.rectangle([cx - tw / 2 - 30 * s, cy + R + 20 * s, cx + tw / 2 + 30 * s, cy + R + 150 * s],
                    fill=rgba((230, 70, 90)))
        d.text((cx - tw / 2, cy + R + 28 * s), txt, font=f, fill=(255, 246, 220, 255))
        self.flush()
        for (tx, td) in ((0.06, 0.3), (0.12, 0.75)):
            fx, fy, s2 = place(tx, td)
            self.tree(fx, fy, s2 * 1.3, col=(110, 200, 120))
        multiply_light(self.a, BW * 0.3, 500, 2000, self.light, 0.2)


class GrandMur(Decor):
    """Pied du Mur sous un ciel gris : pierres, deux tours de garde, porte d'acier « SECTEUR GRIS »."""

    PORTE = (VPX, FAR_Y - 40, 560, 1000)   # centre x, bas, largeur, hauteur

    def __init__(self, seed=83):
        super().__init__("jour", seed)
        self.light = (214, 220, 236)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (96, 104, 126)), (0.4, (160, 166, 182)), (1, (196, 198, 206))])
        r = rng(self.seed)

        def clouds(dd):
            for _ in range(9):
                cx, cy, sc = r.uniform(0, BW), r.uniform(60, 420), r.uniform(0.7, 1.4)
                for k in range(5):
                    rr = r.uniform(60, 120) * sc
                    dd.ellipse([cx + (k - 2) * 80 * sc - rr, cy - rr * 0.6, cx + (k - 2) * 80 * sc + rr,
                                cy + rr * 0.6], fill=(120, 124, 140, 200))
        self.soft(clouds, blur=20)
        px, base, pw, ph = self.PORTE
        top = 380
        d = self.canvas()
        stone = (128, 130, 142)
        d.rectangle([0, top, BW, base], fill=rgba(stone))
        row = 0
        for yy in range(top, base, 70):
            d.line([0, yy, BW, yy], fill=rgba(shade(stone, -0.18)), width=4)
            off = 70 if row % 2 else 0
            for xx in range(-off, BW, 140):
                d.line([xx, yy, xx, yy + 70], fill=rgba(shade(stone, -0.18)), width=4)
            row += 1
        for x in range(0, BW + 80, 110):
            d.rectangle([x, top - 70, x + 64, top], fill=rgba(stone))
        # coulures sombres
        for _ in range(14):
            x = r.uniform(0, BW)
            d.rectangle([x, top, x + r.uniform(8, 20), top + r.uniform(150, 500)], fill=rgba(shade(stone, -0.12)))
        # tours de garde
        for tx in (150, BW - 150):
            self.box(tx - 120, 180, tx + 120, base + 20, (110, 112, 124), k=0.02)
            d = self.canvas()
            d.rectangle([tx - 150, 150, tx + 150, 200], fill=rgba((90, 92, 104)))
            d.rectangle([tx - 40, 260, tx + 40, 360], fill=rgba((40, 42, 50)))
            d.ellipse([tx - 22, 290, tx + 22, 334], fill=rgba((255, 80, 70)))
            self.glows.append((tx, 312, 50, (255, 80, 70)))
        self.flush()
        for tx in (150, BW - 150):
            add_glow(self.a, tx, 312, 120, (255, 80, 70), 0.6)
        d = self.canvas()
        # la porte d'acier
        d.rectangle([px - pw / 2 - 40, base - ph - 40, px + pw / 2 + 40, base], fill=rgba((60, 62, 72)))
        d.rectangle([px - pw / 2, base - ph, px + pw / 2, base], fill=rgba((86, 90, 102)))
        d.line([px, base - ph, px, base], fill=rgba((40, 42, 50)), width=10)
        for yy in range(int(base - ph + 40), int(base), 90):
            for xx in (px - pw / 2 + 30, px - 30, px + 30, px + pw / 2 - 30):
                d.ellipse([xx - 9, yy - 9, xx + 9, yy + 9], fill=rgba((140, 144, 156)))
        d.rectangle([px - pw / 2 - 20, base - ph * 0.55, px + pw / 2 + 20, base - ph * 0.55 + 60],
                    fill=rgba((50, 52, 60)))
        f = font(74)
        txt = "SECTEUR GRIS"
        tw = d.textlength(txt, font=f)
        d.rectangle([px - tw / 2 - 30, base - ph - 200, px + tw / 2 + 30, base - ph - 80], fill=rgba((210, 60, 60)))
        d.text((px - tw / 2, base - ph - 190), txt, font=f, fill=(255, 240, 230, 255))
        # sol mouillé et flaques
        self.flush()
        a = self.a
        a[base:] = grad_v(BW, BH - base, [(0, (96, 98, 110)), (1, (140, 142, 152))])
        d = self.canvas()
        for _ in range(9):
            fx, fy, s = place(r.uniform(0.05, 0.95), r.uniform(0.05, 0.9))
            d.ellipse([fx - 200 * s, fy - 34 * s, fx + 200 * s, fy + 34 * s], fill=rgba((168, 174, 192)))
        self.flush()
        for xx in (0.25, 0.75):
            fx, fy, s = place(xx, 0.85)
            self.lamp_post(fx, fy, s * 1.2, (210, 226, 255))
        multiply_light(self.a, VPX, 600, 1800, self.light, 0.2)


class JardinCouleurs(Decor):
    """Derrière le Mur : jardin du crépuscule, arcs-en-ciel doux, lanternes de papier, fleurs de toutes couleurs."""

    def __init__(self, seed=85):
        super().__init__("soir", seed)
        self.light = (255, 214, 190)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (80, 70, 170)), (0.3, (210, 120, 200)), (0.48, (255, 176, 150)),
                                  (1, (255, 220, 170))])
        add_glow(a, VPX, HORIZON - 100, 520, (255, 220, 160), 1.0)
        r = rng(self.seed)
        cx, cy = VPX, HORIZON + 300
        arcs = [(255, 110, 110), (255, 190, 90), (255, 240, 120), (130, 230, 140), (120, 190, 255), (190, 140, 255)]

        def rainbow(dd):
            for i, c in enumerate(arcs):
                rr = 1150 - i * 46
                dd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=c + (150,), width=46)
        self.soft(rainbow, blur=10)
        d = self.canvas()
        hills = [(170, 230, 200), (200, 190, 240), (150, 220, 170)]
        for layer, col in enumerate(hills):
            pts = [(0, BH)]
            b = HORIZON - 40 + layer * 80
            for x in range(0, BW + 60, 60):
                pts.append((x, b - 100 * math.sin(x / (260 + layer * 80) + layer * 1.7) - 40))
            pts.append((BW, BH))
            d.polygon(pts, fill=rgba(col))
        # petites maisons rondes sur les collines
        for (hx, hy, c) in ((260, HORIZON - 90, (255, 150, 170)), (520, HORIZON - 40, (120, 190, 255)),
                            (1120, HORIZON - 70, (255, 200, 100)), (1380, HORIZON - 20, (180, 140, 240))):
            d.rectangle([hx - 50, hy - 70, hx + 50, hy + 20], fill=rgba(c))
            d.pieslice([hx - 64, hy - 140, hx + 64, hy - 10], 180, 360, fill=rgba(shade(c, -0.25)))
            d.ellipse([hx - 16, hy - 50, hx + 16, hy - 18], fill=rgba((255, 236, 170)))
            self.glows.append((hx, hy - 34, 30, (255, 230, 160)))
        self.flush()
        a = self.a
        gy = HORIZON + 160
        a[gy:] = grad_v(BW, BH - gy, [(0, (120, 200, 140)), (1, (160, 226, 150))])
        d = self.canvas()
        d.polygon([(VPX - 40, gy), (VPX + 40, gy), (VPX + 560, BH), (VPX - 560, BH)], fill=rgba((255, 200, 196)))
        # parterres de fleurs
        fcols = [(255, 90, 110), (255, 200, 60), (120, 170, 255), (240, 120, 230), (255, 255, 255), (255, 140, 60)]
        for _ in range(260):
            side = r.choice((-1, 1))
            fx = VPX + side * r.uniform(300, 820)
            fy = r.uniform(gy + 40, BH)
            s = (fy - HORIZON) / 1000
            if abs(fx - VPX) < 120 + 540 * (fy - gy) / (BH - gy):
                continue
            rr = 14 * s + 3
            c = r.choice(fcols)
            d.ellipse([fx - rr, fy - rr, fx + rr, fy + rr], fill=rgba(c))
            d.ellipse([fx - rr * 0.35, fy - rr * 0.35, fx + rr * 0.35, fy + rr * 0.35], fill=rgba((255, 230, 120)))
        self.flush()
        for (tx, td, c) in ((0.05, 0.55, (255, 150, 190)), (0.95, 0.5, (130, 190, 255)),
                            (0.1, 0.9, (255, 190, 90)), (0.9, 0.88, (190, 150, 250))):
            fx, fy, s = place(tx, td)
            self.tree(fx, fy, s * 1.5, col=c, trunk=(130, 84, 70))
        # guirlandes de lanternes de papier
        d = self.canvas()
        lan = []
        for (y0, sag) in ((260, 160), (520, 120)):
            pts = [(lerp(-30, BW + 30, j / 12), y0 + sag * math.sin(math.pi * j / 12)) for j in range(13)]
            d.line(pts, fill=rgba((80, 50, 80)), width=4)
            for j, (lx, ly) in enumerate(pts[1:-1]):
                c = fcols[(j + int(y0)) % len(fcols)]
                d.line([lx, ly, lx, ly + 30], fill=rgba((80, 50, 80)), width=3)
                d.ellipse([lx - 34, ly + 30, lx + 34, ly + 110], fill=rgba(c))
                d.rectangle([lx - 18, ly + 26, lx + 18, ly + 36], fill=rgba((80, 50, 80)))
                lan.append((lx, ly + 70, c))
        self.flush()
        for (lx, ly, c) in lan:
            add_glow(self.a, lx, ly, 110, c, 0.45)
            self.glows.append((lx, ly, 50, c))
        multiply_light(self.a, VPX, HORIZON, 1700, self.light, 0.15)


class SalleDeBain(Interieur):
    """Salle de bain : carrelage turquoise, grand miroir rond, lavabo blanc."""

    def o_miroir(self, x, *_):
        cx = self.wx(x)
        d = self.canvas()
        d.ellipse([cx - 230, 520, cx + 230, 1060], fill=rgba((230, 200, 140)))
        d.ellipse([cx - 205, 545, cx + 205, 1035], fill=rgba((196, 226, 236)))
        d.polygon([(cx - 120, 600), (cx - 60, 600), (cx - 190, 860), (cx - 205, 800)], fill=rgba((240, 250, 255)))
        d.polygon([(cx - 20, 600), (cx + 10, 600), (cx - 150, 950), (cx - 175, 920)], fill=rgba((228, 244, 250)))

    def o_lavabo(self, x, depth=0.8, *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 160 * s, 30 * s)
        d = self.canvas()
        d.rectangle([fx - 50 * s, fy - 330 * s, fx + 50 * s, fy], fill=rgba((236, 236, 240)))
        self.box(fx - 190 * s, fy - 400 * s, fx + 190 * s, fy - 320 * s, (248, 248, 252), k=0.06)
        d = self.canvas()
        d.rectangle([fx - 10 * s, fy - 470 * s, fx + 10 * s, fy - 400 * s], fill=rgba((190, 196, 210)))
        d.rectangle([fx - 10 * s, fy - 470 * s, fx + 60 * s, fy - 450 * s], fill=rgba((190, 196, 210)))


DECORS = {
    "ville": PlaceSourires(),
    "mur": GrandMur(),
    "sdb": SalleDeBain(mur=(120, 206, 200), sol=(236, 236, 230), plafond=(240, 250, 248), motif_sol="carrelage",
                       objets=[("miroir", 0.5), ("lavabo", 0.5, 0.85), ("plante", 0.92, 0.6)], heure="jour",
                       lampe_plafond=False),
    "rue_pluie": Rue(heure="soir", couleurs=((150, 120, 170), (110, 140, 170), (170, 130, 130), (120, 150, 140)),
                     sol=(84, 84, 100), seed=88, pluie_sol=True),
    "noir": Projecteur(couleur=(190, 196, 214), fond=(16, 16, 24)),
    "jardin": JardinCouleurs(),
    "sdb_nuit": SalleDeBain(mur=(70, 120, 130), sol=(150, 156, 160), plafond=(90, 110, 120), motif_sol="carrelage",
                            objets=[("miroir", 0.5), ("lavabo", 0.5, 0.85), ("lampe", 0.1, 0.7)], heure="nuit",
                            lampe_plafond=False),
    "question": Projecteur(couleur=(255, 190, 210), fond=(60, 40, 90)),
}


# ---------------------------------------------------------------------- dessins sur mesure
def porte_qui_souvre():
    """La porte d'acier du Mur s'entrouvre : une fente de lumière arc-en-ciel s'élargit."""

    def dessin(img, t, ctx):
        k = CUR.get("k", 0)
        px, base, pw, ph = GrandMur.PORTE
        g = pw * 0.9 * ease(clamp((k - 0.1) / 0.8))
        if g < 2:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cols = [(255, 110, 110), (255, 190, 90), (255, 240, 120), (130, 230, 140), (120, 190, 255), (190, 140, 255)]
        x0 = px - g / 2
        n = len(cols)
        for i, c in enumerate(cols):
            a0 = ctx.w2s(x0 + g * i / n, base - ph)
            a1 = ctx.w2s(x0 + g * (i + 1) / n, base)
            dr.rectangle([a0[0], a0[1], a1[0], a1[1]], fill=c + (255,))
    return dessin


# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, ta peau prend la couleur de ton *humeur*.", "ville", cam="zoom", trans="noir",
         sfx="whoosh", fx=["poussiere"],
         acteurs=[AA("passant", 0.25, 0.4, pose="salue", face="heureux", look=1, peau="jaune>rose"),
                  AA("passante", 0.72, 0.45, pose="bras_croises", face="colere", look=-1, peau="jaune>orange"),
                  AA("eleve1", 0.5, 0.2, pose="debout>joie", face="content>rire", look=1, peau="bleu>jaune",
                     a=0.5)], cible="eleve1"),
    Plan("Si tu restes *gris* trois jours, on t'envoie derrière le Mur.", "mur", cam="travelling", trans="flash",
         sfx="boum", texte_ecran="3 JOURS", couleur_texte=ROUGE,
         acteurs=[AA("garde1", 0.32, 0.45, marche=True, vers=(0.42, 0.75), face="determine", look=1),
                  AA("homme_gris", 0.48, 0.45, marche=True, vers=(0.56, 0.75), face="pleure", look=1)],
         cible="homme_gris"),
    Plan("Ce qu'il y a derrière, personne ne le *sait*.", "mur", cam="recul", sfx="battement", fx=["tremble"],
         acteurs=[AA("garde2", 0.78, 0.25, pose="bras_croises", face="mefiant", look=-1)]),
    # --- le secret de Lila
    Plan("Lila est grise depuis que sa maman est *morte*.", "sdb", cam="moyen", trans="whip", sfx="whoosh",
         acteurs=[AA("lila", 0.5, 0.4, pose="attente", face="triste", look=1, regard=(0, -0.6))], cible="lila"),
    Plan("Alors chaque matin, elle se *peint* en jaune.", "sdb", cam="tres_gros", sfx="pop",
         acteurs=[AA("lila", 0.5, 0.4, pose="tend", face="determine", look=1, peau="gris>jaune", pinceau=True)]),
    Plan("Un grand sourire. Des joues roses. Personne ne voit *rien*.", "ville", cam="moyen", trans="whip",
         sfx="pop",
         acteurs=[AA("eleve1", 0.25, 0.4, pose="salue", face="rire", look=1),
                  AA("lila", 0.5, 0.35, pose="salue", face="heureux", look=-1, peau="jaune"),
                  AA("eleve2", 0.75, 0.42, pose="joie", face="heureux", look=-1)], cible="lila"),
    # --- la pluie
    Plan("Mais le troisième jour, il se met à *pleuvoir*.", "rue_pluie", cam="plongee_lente", trans="noir",
         sfx="tic", fx=["pluie"], texte_ecran="JOUR 3", couleur_texte=BLEU_TXT,
         acteurs=[AA("eleve1", 0.3, 0.42, pose="mains_tete", face="inquiet", look=1),
                  AA("lila", 0.52, 0.35, pose="peur", face="peur", look=1, peau="jaune"),
                  AA("eleve2", 0.74, 0.45, pose="debout", face="neutre", look=-1)], cible="lila"),
    Plan("La peinture coule. Le gris *apparaît*.", "rue_pluie", cam="tres_gros", sfx="glitch",
         fx=["pluie", "tremble"],
         acteurs=[AA("lila", 0.52, 0.35, pose="peur", face="inquiet>horreur", look=1, peau="jaune>gris",
                     coule="0>1", a=0.4, tremble=0.4)]),
    Plan("Les élèves reculent. Quelqu'un hurle : une *Grise* !", "rue_pluie", cam="moyen", sfx="boum",
         fx=["pluie"],
         acteurs=[AA("eleve1", 0.24, 0.42, pose="montre", face="colere", look=1, parle=True),
                  AA("lila", 0.52, 0.35, pose="mains_tete", face="peur", look=-1, coule=1, tremble=0.3),
                  AA("eleve2", 0.8, 0.45, pose="recule", face="horreur", look=-1)], cible="lila"),
    Plan("Les gardiens l'emmènent devant toute la ville.", "rue_pluie", cam="travelling", trans="whip",
         sfx="whoosh", fx=["pluie"],
         acteurs=[AA("garde1", 0.22, 0.3, marche=True, vers=(0.6, 0.45), face="determine", look=1),
                  AA("lila", 0.35, 0.3, marche=True, vers=(0.72, 0.45), face="pleure", look=-1, coule=1),
                  AA("garde2", 0.48, 0.3, marche=True, vers=(0.86, 0.45), face="determine", look=1)],
         cible="lila"),
    Plan("Son père ne dit rien. Il baisse les *yeux*.", "rue_pluie", cam="reaction", sfx="battement",
         fx=["pluie"],
         acteurs=[AA("papa", 0.45, 0.3, pose="attente", face="triste>vide", look=1, regard=(0.2, 1),
                     coule=0.18)]),
    # --- le Mur
    Plan("La porte du Mur s'ouvre dans un *grincement*.", "mur", cam="large", trans="flash", sfx="boum",
         fx=["tremble"], dessin=porte_qui_souvre(),
         acteurs=[AA("garde1", 0.13, 0.3, pose="montre", face="mefiant", look=1),
                  AA("lila", 0.5, 0.32, pose="peur", face="peur", look=1, regard=(0, -0.4), coule=1),
                  AA("garde2", 0.87, 0.3, pose="bras_croises", face="determine", look=-1)], cible="lila"),
    Plan("Lila ferme les yeux. Elle s'attend au *pire*.", "mur", cam="gros", sfx="battement",
         acteurs=[AA("lila", 0.5, 0.15, pose="peur", face="pleure", look=1, coule=1, tremble=0.3)]),
    Plan("Mais quand elle les rouvre...", "noir", cam="zoom", trans="noir",
         acteurs=[AA("lila", 0.5, 0.3, pose="peur", face="endormi>choc", look=1, a=0.75)]),
    # --- derrière le Mur
    Plan("tout est en *couleurs*.", "jardin", cam="large", trans="flash", sfx="ding", fx=["lumiere", "confettis"],
         acteurs=[AA("hab_bleu", 0.22, 0.5, pose="salue", face="content", look=1),
                  AA("lila", 0.5, 0.25, pose="choc", face="emerveille", look=1, coule=0.6),
                  AA("hab_vert", 0.8, 0.55, pose="joie", face="rire", look=-1)], cible="lila"),
    Plan("Ici, les gens pleurent, ils sont bleus, violets, gris...", "jardin", cam="travelling", sfx="whoosh",
         acteurs=[AA("hab_bleu", 0.2, 0.42, pose="pleure", face="pleure", look=1),
                  AA("vieux", 0.42, 0.5, pose="debout", face="triste", look=1),
                  AA("homme_gris", 0.64, 0.45, pose="assis", face="triste", look=-1),
                  AA("hab_vert", 0.84, 0.4, pose="tend", face="content", look=-1)], cible="vieux"),
    Plan("et pourtant, ils *sourient*.", "jardin", cam="gros", sfx="pop", fx=["coeurs"],
         acteurs=[AA("hab_bleu", 0.4, 0.4, pose="pleure>joie", face="pleure>rire", look=1, a=0.4)]),
    Plan("Un vieil homme murmure : ici, on a le droit d'être *triste*.", "jardin", cam="moyen", trans="whip",
         acteurs=[AA("vieux", 0.36, 0.35, pose="donne", face="soulage", look=1, parle=True),
                  AA("lila", 0.62, 0.3, pose="attente", face="choc", look=-1, coule=0.6)], cible="vieux"),
    Plan("Alors, on finit par *guérir*.", "jardin", cam="zoom", sfx="ding", fx=["lumiere"],
         acteurs=[AA("homme_gris", 0.55, 0.4, pose="assis>joie", face="triste>heureux", look=-1, a=0.45,
                     peau="gris>vert", aura=(200, 255, 190))]),
    Plan("Puis une voix l'appelle. Une voix qu'elle connaît par cœur.", "jardin", cam="reaction", trans="zoom",
         sfx="battement",
         acteurs=[AA("lila", 0.5, 0.3, pose="debout>choc", face="neutre>choc", look=-1, regard=(-0.8, 0),
                     coule=0.6, a=0.3)]),
    Plan("Sa maman. *Vivante*.", "jardin", cam="gros", trans="flash", sfx="ding", fx=["lumiere", "poussiere"],
         acteurs=[AA("maman", 0.4, 0.4, pose="tend>joie", face="pleure>heureux", look=1, a=0.5,
                     aura=(255, 210, 220))]),
    Plan("Elle n'est jamais morte. On l'a envoyée ici, *grise*.", "jardin", cam="moyen", fx=["coeurs"],
         acteurs=[AA("maman", 0.42, 0.35, pose="donne", face="pleure", look=1, parle=True),
                  AA("lila", 0.56, 0.3, pose="tend", face="pleure", look=-1, peau="gris>rose", coule="0.6>0.2")],
         cible="lila"),
    # --- le retournement final
    Plan("Et soudain, Lila repense à son *père*.", "jardin", cam="tres_gros", trans="zoom", sfx="boum",
         acteurs=[AA("lila", 0.56, 0.3, pose="reflechit>choc", face="reflechit>horreur", look=-1, a=0.5,
                     peau="rose", regard=(0.4, -0.5))]),
    Plan("Chaque soir, il s'enferme pour se laver le visage.", "sdb_nuit", cam="moyen", trans="noir", sfx="tic",
         acteurs=[AA("papa", 0.5, 0.4, pose="donne", face="triste", look=1, regard=(0, 0.6), coule="0.1>0.5")],
         cible="papa"),
    Plan("Sous sa peinture jaune, il est gris. Depuis *un an*.", "sdb_nuit", cam="reaction", sfx="glitch",
         fx=["tremble"], texte_ecran="DEPUIS 1 AN", couleur_texte=JAUNE,
         acteurs=[AA("papa", 0.5, 0.4, pose="mains_tete", face="pleure", look=1, peau="jaune>gris",
                     coule="0.5>1", tremble=0.3)]),
    Plan("Et toi, tu cacherais ta *tristesse* pour rester ?", "question", cam="gros", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=JAUNE,
         acteurs=[AA("lila", 0.5, 0.3, pose="montre", face="mefiant", look=1, regard=(0.6, 0), peau="bleu")]),
]

META = {
    "title": "Dans ce monde #8 : Les Gris",
    "file": "DansCeMonde-008-LesGris.mp4",
    "voice": "Orus",
    "musique": "tension",
    "tiktok_title": "Dans ce monde, la tristesse est interdite 🩶",
    "caption": ("Dans ce monde, ta peau prend la couleur de ton humeur… et ceux qui restent gris trois jours "
                "sont envoyés derrière le Mur. Et toi, tu cacherais ta tristesse pour rester ? 👀 "
                "Dis-le en commentaire. #danscemonde #histoire #animation #stickman #storytime #fyp"),
}
