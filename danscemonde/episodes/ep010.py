"""Dans ce monde... #10 : « Le Dessin ».
Règle : quand tu meurs, ton âme se réveille dans l'objet que tu as le plus aimé ; ta famille a trois jours pour
le trouver, sinon l'âme s'éteint pour toujours.
Twist : Papi Lucien, le grincheux du quartier, n'est dans aucun de ses objets (fauteuil, guitare, pipe, montre).
Au dernier soir, Romy trouve dans son portefeuille le dessin qu'elle lui a fait à quatre ans : le petit bonhomme
bâton cligne des yeux. Ce qu'il aimait le plus au monde, ce n'était pas un objet : c'était elle.
"""
import math
from PIL import Image, ImageDraw
from stick import Perso
from decors import Interieur, Rue, Exterieur, Projecteur
from core import W, H, place, rgba, shade, mix, rng, lerp, clamp, ease, font
from film import Plan, A

OR = (255, 214, 64)

# ---------------------------------------------------------------------- personnages
CHEVEUX_ROUX = (196, 86, 48)
CAST = {
    "romy": Perso("Romy", cheveux="boucles", couleur_cheveux=CHEVEUX_ROUX, accessoire="noeud",
                  couleur_acc=(80, 200, 170), taille=0.8),
    "papi": Perso("Papi Lucien", cheveux="touffe", couleur_cheveux=(238, 238, 244), lunettes=True,
                  chapeau="chapeau", couleur_chapeau=(120, 80, 50), accessoire="cravate",
                  couleur_acc=(60, 110, 90), taille=0.97),
    "maman": Perso("Maman", cheveux="long", couleur_cheveux=CHEVEUX_ROUX, accessoire="collier",
                   couleur_acc=(250, 200, 80)),
    "odile": Perso("Tante Odile", cheveux="chignon", couleur_cheveux=(52, 36, 64), lunettes=True,
                   accessoire="medaille", couleur_acc=(230, 190, 60), taille=1.06),
    "brocanteur": Perso("Brocanteur", cheveux="court", couleur_cheveux=(90, 70, 50), chapeau="casquette",
                        couleur_chapeau=(70, 70, 90), accessoire="tablier", couleur_acc=(150, 110, 70), taille=1.05),
    "voisine": Perso("Voisine", cheveux="queue", couleur_cheveux=(40, 30, 30), accessoire="echarpe",
                     couleur_acc=(230, 90, 120)),
    "petit": Perso("Petit voisin", cheveux="pic", couleur_cheveux=(110, 70, 40), accessoire="sac",
                   couleur_acc=(90, 140, 230), taille=0.72),
    # repère invisible (jamais dessiné) : sert de cible à la caméra pour cadrer la théière
    "repere": Perso("Repère", taille=0.55),
}


# ---------------------------------------------------------------------- décor sur mesure : la maison de Papi
class MaisonPapi(Interieur):
    """Intérieur avec les objets de Papi Lucien : fauteuil de cuir, guitare au mur, cartons du grenier."""

    def o_guitare(self, x, *_):
        cx = self.wx(x)
        d = self.canvas()
        wood, dark = (214, 132, 60), (110, 60, 30)
        d.rectangle([cx - 14, 560, cx + 14, 820], fill=rgba(dark))
        d.rounded_rectangle([cx - 26, 520, cx + 26, 580], radius=8, fill=rgba(shade(dark, -0.2)))
        d.ellipse([cx - 80, 790, cx + 80, 930], fill=rgba(wood))
        d.ellipse([cx - 105, 880, cx + 105, 1080], fill=rgba(wood))
        d.ellipse([cx - 60, 900, cx + 40, 980], fill=rgba(shade(wood, 0.2)))
        d.ellipse([cx - 26, 880, cx + 26, 932], fill=rgba(shade(dark, -0.4)))
        d.rectangle([cx - 40, 1010, cx + 40, 1024], fill=rgba(dark))
        for k in (-8, -3, 3, 8):
            d.line([(cx + k, 540), (cx + k, 1017)], fill=rgba((240, 230, 200)), width=2)
        d.ellipse([cx - 8, 500, cx + 8, 516], fill=rgba((90, 80, 80)))

    def o_fauteuil(self, x, depth=0.6, col=(176, 108, 58), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 230 * s, 50 * s)
        self.box(fx - 190 * s, fy - 470 * s, fx + 190 * s, fy - 150 * s, shade(col, -0.1), k=0.05)
        self.box(fx - 190 * s, fy - 180 * s, fx + 190 * s, fy - 40 * s, col, k=0.08)
        for sx in (-1, 1):
            self.box(fx + sx * 200 * s - 45 * s, fy - 300 * s, fx + sx * 200 * s + 45 * s, fy - 40 * s,
                     shade(col, -0.16), k=0.08)
        d = self.canvas()
        for lx in (-170, 170):
            d.rectangle([fx + (lx - 12) * s, fy - 40 * s, fx + (lx + 12) * s, fy], fill=rgba((70, 45, 30)))
        for bx in range(-150, 170, 75):     # capitons
            d.ellipse([fx + (bx - 6) * s, fy - 400 * s, fx + (bx + 6) * s, fy - 388 * s], fill=rgba(shade(col, -0.35)))
            d.ellipse([fx + (bx - 6) * s, fy - 300 * s, fx + (bx + 6) * s, fy - 288 * s], fill=rgba(shade(col, -0.35)))

    def o_carton(self, x, depth=0.6, col=(200, 160, 100), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 160 * s, 36 * s)
        self.box(fx - 140 * s, fy - 210 * s, fx + 140 * s, fy, col, k=0.08)
        d = self.canvas()
        d.rectangle([fx - 140 * s, fy - 210 * s, fx + 140 * s, fy - 186 * s], fill=rgba(shade(col, -0.12)))
        d.rectangle([fx - 20 * s, fy - 210 * s, fx + 20 * s, fy - 120 * s], fill=rgba((230, 210, 160)))


DECORS = {
    "cuisine_jeanne": Interieur(mur=(250, 196, 206), sol=(110, 178, 172), plafond=(255, 226, 232),
                                motif_sol="carrelage", heure="jour", lampe_plafond=False, seed=101, objets=[
                                    ("fenetre", 0.2), ("horloge", 0.62), ("etagere", 0.88),
                                    ("table", 0.5, 0.5, (236, 236, 246)), ("plante", 0.94, 0.62, (90, 170, 110))]),
    "salon": MaisonPapi(mur=(70, 112, 92), sol=(150, 58, 62), plafond=(216, 204, 160), motif_sol="moquette",
                        heure="jour", seed=102, objets=[
                            ("fenetre", 0.12), ("guitare", 0.42), ("tableau", 0.66, (220, 170, 90)),
                            ("etagere", 0.9), ("fauteuil", 0.6, 0.55), ("lampe", 0.06, 0.6, (255, 214, 150)),
                            ("tapis", 0.5, 0.35, (214, 170, 80))]),
    "salon_soir": MaisonPapi(mur=(70, 112, 92), sol=(150, 58, 62), plafond=(216, 204, 160), motif_sol="moquette",
                             heure="soir", lampe_plafond=False, seed=103, objets=[
                                 ("fenetre", 0.12), ("guitare", 0.42), ("tableau", 0.66, (220, 170, 90)),
                                 ("etagere", 0.9), ("fauteuil", 0.6, 0.55), ("lampe", 0.06, 0.6, (255, 170, 100)),
                                 ("tapis", 0.5, 0.35, (214, 170, 80))]),
    "grenier": MaisonPapi(mur=(140, 98, 66), sol=(104, 76, 58), plafond=(80, 56, 40), heure="nuit",
                          lampe_plafond=True, seed=104, objets=[
                              ("etagere", 0.25), ("fenetre", 0.7), ("carton", 0.2, 0.7), ("carton", 0.82, 0.6,
                                                                                         (214, 176, 112)),
                              ("carton", 0.88, 0.85), ("lampe", 0.05, 0.4, (255, 200, 120))]),
    "rue": Rue(heure="jour", couleurs=((250, 170, 120), (120, 190, 170), (250, 220, 120), (200, 150, 200)),
               sol=(150, 140, 130), seed=105),
    "jardin": Exterieur("campagne", heure="jour", herbe=(140, 200, 100), seed=106,
                        objets=[("arbre", 0.15, 0.55, (230, 150, 170)), ("banc", 0.8, 0.5, (90, 140, 200))]),
    "jardin_soir": Exterieur("campagne", heure="soir", herbe=(150, 160, 90), seed=107,
                             objets=[("arbre", 0.15, 0.55, (230, 150, 170)), ("banc", 0.8, 0.5, (90, 140, 200))]),
    "noir": Projecteur(couleur=(255, 206, 140), fond=(58, 34, 24)),
    "question": Projecteur(couleur=(200, 186, 255), fond=(34, 24, 64)),
}


# ---------------------------------------------------------------------- dessins sur mesure
def _yeux(d, cx, cy, r, t, gap, ink=(30, 20, 30), blink_at=None, closed=False):
    """Deux grands yeux de dessin animé ; cligne régulièrement (ou au moment blink_at)."""
    shut = closed
    if blink_at is None:
        shut = shut or (t * 0.9) % 2.6 < 0.13
    else:
        shut = shut or (blink_at <= t < blink_at + 0.22)
    for sx in (-1, 1):
        ex = cx + sx * gap
        if shut:
            d.arc([ex - r, cy - r * 0.6, ex + r, cy + r * 0.6], 20, 160, fill=ink + (255,), width=max(2, int(r * 0.25)))
        else:
            d.ellipse([ex - r, cy - r * 1.15, ex + r, cy + r * 1.15], fill=(255, 255, 255, 255), outline=ink + (255,),
                      width=max(2, int(r * 0.16)))
            pr = r * 0.52
            d.ellipse([ex - pr + r * 0.12, cy - pr, ex + pr + r * 0.12, cy + pr], fill=ink + (255,))
            d.ellipse([ex - pr * 0.1, cy - pr * 0.75, ex + pr * 0.45, cy - pr * 0.2], fill=(255, 255, 255, 255))


def theiere(x=0.5, d=0.5, verse=False):
    """La théière vivante de Mamie Jeanne, posée sur la table (x, d) ; verse=True : elle sert le thé."""

    def dessin(img, t, ctx):
        fx, fy, s = place(x, d)
        bx, by = ctx.w2s(fx - 40 * s, fy - 330 * s)
        z = ctx.zoom * s
        R = 120 * z
        dr = ImageDraw.Draw(img, "RGBA")
        body, dark = (120, 186, 236), (60, 110, 170)
        lift = math.sin(t * 5) * 6 * z if verse else 0
        cy = by - R * 0.95 - lift
        # anse et bec
        dr.arc([bx - R * 1.45, cy - R * 0.55, bx - R * 0.55, cy + R * 0.55], 90, 270, fill=rgba(dark), width=int(R * 0.18))
        dr.polygon([(bx + R * 0.75, cy + R * 0.1), (bx + R * 1.55, cy - R * 0.75), (bx + R * 1.72, cy - R * 0.62),
                    (bx + R * 0.85, cy + R * 0.45)], fill=rgba(body))
        # corps
        dr.ellipse([bx - R, cy - R * 0.92, bx + R, cy + R * 0.92], fill=rgba(dark))
        dr.ellipse([bx - R * 0.96, cy - R * 0.92, bx + R * 0.9, cy + R * 0.82], fill=rgba(body))
        dr.ellipse([bx - R * 0.7, cy - R * 0.75, bx - R * 0.25, cy - R * 0.35], fill=(255, 255, 255, 150))
        # couvercle
        dr.ellipse([bx - R * 0.55, cy - R * 1.08, bx + R * 0.55, cy - R * 0.78], fill=rgba(shade(body, 0.15)))
        dr.ellipse([bx - R * 0.14, cy - R * 1.3, bx + R * 0.14, cy - R * 1.02], fill=rgba(OR))
        # fleurs peintes
        for (px, py) in ((-0.55, 0.35), (0.5, 0.45)):
            for k in range(5):
                a_ = k * math.tau / 5
                ex, ey = bx + px * R + math.cos(a_) * R * 0.1, cy + py * R + math.sin(a_) * R * 0.1
                dr.ellipse([ex - R * 0.07, ey - R * 0.07, ex + R * 0.07, ey + R * 0.07], fill=(255, 150, 180, 255))
        # visage
        _yeux(dr, bx - R * 0.02, cy - R * 0.12, R * 0.2, t, R * 0.3)
        mo = 0.12 + 0.1 * abs(math.sin(t * 9)) if verse else 0.0
        dr.arc([bx - R * 0.28, cy + R * 0.05 - R * mo, bx + R * 0.28, cy + R * 0.42 + R * mo], 10, 170,
               fill=(40, 20, 30, 255), width=max(2, int(R * 0.07)))
        dr.ellipse([bx - R * 0.62, cy + R * 0.08, bx - R * 0.4, cy + R * 0.22], fill=(255, 140, 150, 150))
        dr.ellipse([bx + R * 0.36, cy + R * 0.08, bx + R * 0.58, cy + R * 0.22], fill=(255, 140, 150, 150))
        # vapeur
        for k in range(3):
            f = (t * 0.6 + k / 3) % 1
            sx_, sy_ = bx + R * 1.65 + math.sin(t * 2 + k) * R * 0.2, cy - R * 0.8 - f * R * 1.4
            rr = R * (0.12 + f * 0.18)
            dr.ellipse([sx_ - rr, sy_ - rr, sx_ + rr, sy_ + rr], fill=(255, 255, 255, int(150 * (1 - f))))
        # tasse et filet de thé
        tx, ty = bx + R * 2.4, by
        dr.polygon([(tx - R * 0.45, ty - R * 0.6), (tx + R * 0.45, ty - R * 0.6), (tx + R * 0.32, ty),
                    (tx - R * 0.32, ty)], fill=(255, 250, 245, 255), outline=rgba(dark), width=max(2, int(R * 0.05)))
        dr.arc([tx + R * 0.25, ty - R * 0.5, tx + R * 0.7, ty - R * 0.1], 270, 90, fill=rgba(dark), width=int(R * 0.08))
        if verse:
            dr.line([(bx + R * 1.68, cy - R * 0.66), (tx - R * 0.05, ty - R * 0.55)], fill=(190, 110, 50, 230),
                    width=max(3, int(R * 0.09)))
    return dessin


def _papier(t, wpx, blink_at=None, wave=False, plie=False):
    """Le dessin d'enfant : Papi en bonhomme bâton (lunettes de travers, chapeau) qui tient la main de Romy."""
    hp = int(wpx * 0.78)
    lay = Image.new("RGBA", (wpx + 40, hp + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([28, 30, wpx + 28, hp + 30], fill=(0, 0, 0, 80))
    d.rectangle([14, 14, wpx + 14, hp + 14], fill=(252, 246, 228, 255))
    ox, oy, u = 14, 14, wpx
    pli = (222, 212, 190, 255)
    d.line([(ox + u / 2, oy), (ox + u / 2, oy + hp)], fill=pli, width=3)
    d.line([(ox, oy + hp / 2), (ox + u, oy + hp / 2)], fill=pli, width=3)
    if plie:
        return lay
    lw = max(3, int(u * 0.014))
    P = lambda a, b: (ox + a * u, oy + b * hp)
    # soleil
    sx, sy = P(0.12, 0.16)
    d.ellipse([sx - u * 0.06, sy - u * 0.06, sx + u * 0.06, sy + u * 0.06], fill=(255, 210, 60, 255))
    for k in range(8):
        a_ = k * math.tau / 8
        d.line([(sx + math.cos(a_) * u * 0.08, sy + math.sin(a_) * u * 0.08),
                (sx + math.cos(a_) * u * 0.12, sy + math.sin(a_) * u * 0.12)], fill=(255, 190, 40, 255), width=lw)
    # herbe
    for k in range(18):
        gx = ox + u * (0.05 + k * 0.05)
        d.line([(gx, oy + hp * 0.9), (gx + u * 0.015, oy + hp * 0.83)], fill=(90, 180, 80, 255), width=lw)
    blue = (50, 80, 200, 255)
    # Papi
    hx, hy, hr = ox + u * 0.36, oy + hp * 0.36, u * 0.085
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], outline=blue, width=lw)
    d.line([(hx, hy + hr), (hx, oy + hp * 0.7)], fill=blue, width=lw)
    d.line([(hx, oy + hp * 0.7), (hx - u * 0.06, oy + hp * 0.87)], fill=blue, width=lw)
    d.line([(hx, oy + hp * 0.7), (hx + u * 0.06, oy + hp * 0.87)], fill=blue, width=lw)
    d.line([(hx, oy + hp * 0.55), (hx - u * 0.09, oy + hp * 0.62)], fill=blue, width=lw)
    ang = -0.9 + 0.5 * math.sin(t * 9) if wave else 0.35
    d.line([(hx, oy + hp * 0.55), (hx + math.cos(ang) * u * 0.11, oy + hp * 0.55 + math.sin(ang) * u * 0.11)],
           fill=blue, width=lw)
    # chapeau de travers
    br = (130, 80, 40, 255)
    d.polygon([(hx - hr * 1.3, hy - hr * 0.7), (hx + hr * 1.2, hy - hr * 1.15), (hx + hr * 1.24, hy - hr * 0.95),
               (hx - hr * 1.26, hy - hr * 0.5)], fill=br)
    d.polygon([(hx - hr * 0.75, hy - hr * 0.8), (hx + hr * 0.7, hy - hr * 1.05), (hx + hr * 0.55, hy - hr * 1.85),
               (hx - hr * 0.8, hy - hr * 1.6)], fill=br)
    # lunettes de travers + yeux
    blink = blink_at is not None and blink_at <= t < blink_at + 0.25
    for k, (ex, ey) in enumerate(((hx - hr * 0.42, hy - hr * 0.05), (hx + hr * 0.42, hy + hr * 0.18))):
        rr = hr * 0.36
        d.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], outline=(40, 40, 40, 255), width=max(2, lw - 1))
        if blink:
            d.line([(ex - rr * 0.6, ey), (ex + rr * 0.6, ey)], fill=(20, 20, 20, 255), width=max(2, lw - 1))
        else:
            d.ellipse([ex - rr * 0.32, ey - rr * 0.32, ex + rr * 0.32, ey + rr * 0.32], fill=(20, 20, 20, 255))
    d.line([(hx - hr * 0.06, hy + hr * 0.05), (hx + hr * 0.06, hy + hr * 0.12)], fill=(40, 40, 40, 255), width=2)
    d.arc([hx - hr * 0.45, hy + hr * 0.1, hx + hr * 0.45, hy + hr * 0.7], 15, 165, fill=(220, 50, 60, 255), width=lw)
    # Romy
    orange = (240, 120, 40, 255)
    rx, ry, rr = ox + u * 0.64, oy + hp * 0.5, u * 0.06
    for k in range(9):
        a_ = math.pi + k * math.pi / 8
        cx_, cy_ = rx + math.cos(a_) * rr * 1.05, ry + math.sin(a_) * rr * 1.05
        d.ellipse([cx_ - rr * 0.35, cy_ - rr * 0.35, cx_ + rr * 0.35, cy_ + rr * 0.35], outline=orange, width=lw)
    d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], outline=orange, width=lw)
    d.ellipse([rx - rr * 0.45, ry - rr * 0.2, rx - rr * 0.2, ry + rr * 0.05], fill=(20, 20, 20, 255))
    d.ellipse([rx + rr * 0.2, ry - rr * 0.2, rx + rr * 0.45, ry + rr * 0.05], fill=(20, 20, 20, 255))
    d.arc([rx - rr * 0.5, ry, rx + rr * 0.5, ry + rr * 0.6], 15, 165, fill=(220, 50, 60, 255), width=lw)
    d.line([(rx, ry + rr), (rx, oy + hp * 0.75)], fill=orange, width=lw)
    d.polygon([(rx, oy + hp * 0.6), (rx - u * 0.06, oy + hp * 0.78), (rx + u * 0.06, oy + hp * 0.78)],
              outline=orange, fill=(250, 180, 200, 255))
    d.line([(rx - u * 0.02, oy + hp * 0.78), (rx - u * 0.04, oy + hp * 0.87)], fill=orange, width=lw)
    d.line([(rx + u * 0.02, oy + hp * 0.78), (rx + u * 0.04, oy + hp * 0.87)], fill=orange, width=lw)
    d.line([(rx, oy + hp * 0.63), (hx + u * 0.1, oy + hp * 0.6)], fill=orange, width=lw)  # main dans la main
    d.line([(rx, oy + hp * 0.63), (rx + u * 0.08, oy + hp * 0.56)], fill=orange, width=lw)
    # cœur
    hx2, hy2, s = ox + u * 0.52, oy + hp * 0.2, u * 0.045
    d.ellipse([hx2 - s, hy2 - s * 0.6, hx2, hy2 + s * 0.4], fill=(235, 50, 80, 255))
    d.ellipse([hx2, hy2 - s * 0.6, hx2 + s, hy2 + s * 0.4], fill=(235, 50, 80, 255))
    d.polygon([(hx2 - s, hy2), (hx2 + s, hy2), (hx2, hy2 + s * 1.2)], fill=(235, 50, 80, 255))
    # prénoms en lettres de couleurs
    cols = [(220, 60, 60), (60, 120, 220), (60, 170, 80), (240, 150, 30)]
    f = font(int(u * 0.07))
    for word, (wx_, wy_) in (("PAPI", (0.27, 0.92)), ("ROMY", (0.57, 0.92))):
        x_ = ox + u * wx_
        for i, ch in enumerate(word):
            d.text((x_, oy + hp * wy_ - u * 0.06 + (i % 2) * u * 0.012), ch, font=f, fill=cols[i % 4] + (255,))
            x_ += d.textlength(ch, font=f) + u * 0.006
    return lay


def dessin_ecran(blink_at=None, wave=False, plie=False, taille=0.74, y=0.42, apparait=0.0, lueur=False):
    """Insert plein écran sur le dessin (en espace écran), qui apparaît en grandissant."""

    def dessin(img, t, ctx):
        k = clamp((t - apparait) / 0.25)
        if k <= 0:
            return
        wpx = int(W * taille * (0.6 + 0.4 * ease(k)))
        lay = _papier(t, wpx, blink_at=blink_at, wave=wave, plie=plie)
        lay = lay.rotate(-3 + math.sin(t * 1.5) * 1.5, resample=Image.BICUBIC, expand=True)
        if lueur:
            from core import ball
            g = ball(lay.width * 0.62, lay.height * 0.62, (255, 220, 140), gloss=0.0, light=(0, 0))
            img.paste(g, (int(W / 2 - g.width / 2), int(H * y - g.height / 2)), g)
        img.paste(lay, (int(W / 2 - lay.width / 2), int(H * y - lay.height / 2 + math.sin(t * 2) * 6)), lay)
    return dessin


def portefeuille(x=0.6, d=0.58, ouvert=False):
    """Le vieux portefeuille de Papi qui glisse du coussin du fauteuil et tombe aux pieds de Romy."""

    def dessin(img, t, ctx):
        fx, fy, s = place(x, d)
        z = ctx.zoom * s
        k = ease(clamp((t - 0.25) / 0.55))
        wx_ = fx + lerp(60, 230, k) * s
        wy_ = fy - lerp(170, 30, k) * s + math.sin(k * math.pi) * -60 * s
        cx, cy = ctx.w2s(wx_, wy_)
        lay = Image.new("RGBA", (int(150 * z) + 8, int(110 * z) + 8), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        dd.rounded_rectangle([4, 4, 150 * z, 104 * z], radius=int(14 * z), fill=(120, 70, 40, 255),
                             outline=(70, 40, 20, 255), width=max(2, int(5 * z)))
        dd.rounded_rectangle([14 * z, 14 * z, 140 * z, 94 * z], radius=int(10 * z), outline=(240, 200, 140, 255),
                             width=max(1, int(3 * z)))
        dd.rectangle([20 * z, 0, 90 * z, 30 * z], fill=(252, 246, 228, 255))  # papier qui dépasse
        lay = lay.rotate(lerp(0, 200, k), resample=Image.BICUBIC, expand=True)
        img.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)
    return dessin


# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, quand tu meurs, tu revis dans ton objet *préféré*.", "cuisine_jeanne", cam="zoom",
         trans="noir", sfx="whoosh", fx=["poussiere"], dessin=theiere(0.5, 0.5),
         acteurs=[A("voisine", 0.2, 0.4, pose="choc", face="emerveille", look=1),
                  A("petit", 0.78, 0.35, pose="joie", face="rire", look=-1, saut=True),
                  A("repere", 0.47, 0.5, opacite=0)], cible="repere"),
    Plan("Mamie Jeanne est devenue sa *théière*. Elle sert encore le thé.", "cuisine_jeanne", cam="moyen",
         sfx="pop", fx=["coeurs"], dessin=theiere(0.5, 0.5, verse=True),
         acteurs=[A("voisine", 0.22, 0.4, pose="tend", face="heureux", look=1),
                  A("petit", 0.8, 0.35, pose="joie", face="rire", look=-1)], cible="voisine"),
    Plan("Mais la famille n'a que *trois jours* pour le trouver.", "noir", cam="recul", trans="flash", sfx="boum",
         texte_ecran="3 JOURS", couleur_texte=OR,
         acteurs=[A("romy", 0.5, 0.3, pose="peur", face="inquiet", look=1)]),
    Plan("Sinon, son âme s'éteint pour *toujours*.", "noir", cam="reaction", sfx="glitch", fx=["noir_blanc"],
         acteurs=[A("romy", 0.5, 0.3, pose="peur>mains_tete", face="peur>horreur", look=1, a=0.4, tremble=0.4)]),
    # --- Papi
    Plan("Ce matin, Papi Lucien, le grincheux du quartier, est *parti*.", "salon", cam="zoom", trans="noir",
         sfx="battement", fx=["poussiere"],
         acteurs=[A("papi", 0.6, 0.58, pose="assis", face="endormi", look=-1, opacite="1>0.25",
                    aura=(255, 230, 170))], cible="papi"),
    Plan("Grincheux avec tout le monde. Sauf avec *Romy*, dix ans.", "jardin", cam="moyen", trans="whip",
         sfx="pop", fx=["sepia"],
         acteurs=[A("papi", 0.38, 0.3, pose="bras_croises>joie", face="colere>rire", look=1, a=0.45),
                  A("romy", 0.64, 0.32, pose="joie", face="rire", look=-1, saut=True)], cible="papi"),
    Plan("La famille fonce chez lui. Le compte à rebours *commence*.", "rue", cam="travelling", trans="whip",
         sfx="whoosh", texte_ecran="72 HEURES", couleur_texte=OR,
         acteurs=[A("maman", 0.1, 0.4, court=True, vers=(0.6, 0.4), face="inquiet", look=1),
                  A("romy", 0.2, 0.25, court=True, vers=(0.75, 0.25), face="determine", look=1),
                  A("odile", 0.0, 0.55, marche=True, vers=(0.35, 0.55), face="mefiant", look=1)], cible="romy"),
    Plan("Son fauteuil ? Rien. Sa *guitare* ? Rien.", "salon", cam="moyen", trans="coupe", sfx="tic",
         acteurs=[A("maman", 0.3, 0.5, pose="tend", face="inquiet", look=-1, regard=(-0.4, -0.6)),
                  A("romy", 0.75, 0.45, pose="tend>hausse", face="inquiet>triste", look=-1, a=0.5)], cible="romy"),
    Plan("Sa pipe, sa montre en or, son chapeau. Toujours *rien*.", "salon", cam="gros", sfx="tic",
         acteurs=[A("romy", 0.75, 0.45, pose="reflechit>mains_tete", face="inquiet>peur", look=-1, a=0.6)]),
    Plan("Tante Odile ricane : ce vieux n'aimait *personne*.", "salon", cam="reaction", trans="whip", sfx="boum",
         acteurs=[A("odile", 0.3, 0.4, pose="bras_croises", face="malicieux", look=1, parle=True),
                  A("romy", 0.72, 0.45, pose="debout", face="colere", look=-1)], cible="odile"),
    Plan("Et elle commence déjà à tout *vendre*.", "salon", cam="large", sfx="pop", fx=["billets"],
         acteurs=[A("odile", 0.3, 0.45, pose="donne", face="rire", look=1),
                  A("brocanteur", 0.52, 0.5, pose="tend", face="content", look=-1),
                  A("romy", 0.82, 0.3, pose="colere", face="colere", look=-1, tremble=0.3)], cible="odile"),
    # --- la recherche
    Plan("Jour deux. Romy fouille le grenier, la cave, le jardin.", "grenier", cam="travelling", trans="whip",
         sfx="whoosh", texte_ecran="JOUR 2", couleur_texte=OR,
         acteurs=[A("romy", 0.2, 0.45, marche=True, vers=(0.7, 0.5), face="determine", look=1)], cible="romy"),
    Plan("Elle supplie chaque tasse, chaque *caillou*. Réponds-moi, Papi !", "jardin", cam="zoom", trans="coupe",
         sfx="battement",
         acteurs=[A("romy", 0.45, 0.3, pose="supplie", face="pleure", look=1, parle=True)], cible="romy"),
    Plan("Mais rien ne bouge. Pas un seul *clignement*.", "jardin", cam="plongee_lente", sfx="tic",
         fx=["noir_blanc"],
         acteurs=[A("romy", 0.45, 0.3, pose="genoux", face="triste", look=1)]),
    Plan("Troisième soir. Le soleil se *couche*.", "jardin_soir", cam="large", trans="noir", sfx="battement",
         texte_ecran="DERNIER SOIR", couleur_texte=(255, 150, 120),
         acteurs=[A("romy", 0.5, 0.6, pose="attente", face="triste", look=1)]),
    Plan("Romy s'effondre en larmes dans le vieux fauteuil.", "salon_soir", cam="zoom", trans="whip",
         acteurs=[A("romy", 0.6, 0.58, pose="assis", face="pleure", look=1)], cible="romy"),
    Plan("Un *portefeuille* glisse du coussin et tombe à ses pieds.", "salon_soir", cam="moyen", sfx="pop",
         dessin=portefeuille(0.6, 0.58),
         acteurs=[A("romy", 0.6, 0.58, pose="assis", face="pleure>choc", look=1, a=0.6)], cible="romy"),
    # --- le retournement
    Plan("Pas un billet. Juste un vieux papier plié.", "salon_soir", cam="large", sfx="whoosh",
         dessin=dessin_ecran(plie=True, taille=0.5, y=0.3, apparait=0.1),
         acteurs=[A("romy", 0.6, 0.58, pose="tend", face="mefiant", look=1, regard=(0.2, -0.6))]),
    Plan("Un dessin qu'elle lui a fait à *quatre ans*.", "noir", cam="recul", trans="zoom", sfx="ding",
         dessin=dessin_ecran(taille=0.82, y=0.38), fx=["poussiere"],
         acteurs=[A("romy", 0.5, 0.3, pose="tend", face="choc", look=1)]),
    Plan("Un bonhomme bâton, avec des lunettes de *travers*.", "noir", cam="gros",
         dessin=dessin_ecran(taille=0.9, y=0.38),
         acteurs=[A("romy", 0.5, 0.3, pose="tend", face="triste", look=1)]),
    Plan("Et soudain, le petit bonhomme *cligne des yeux*.", "noir", cam="tres_gros", trans="flash", sfx="ding",
         fx=["lumiere"], dessin=dessin_ecran(taille=0.9, y=0.38, blink_at=1.0, lueur=True),
         acteurs=[A("romy", 0.5, 0.3, pose="tend", face="choc", look=1)]),
    Plan("Ce qu'il aimait le plus au monde, ce n'était pas un *objet*.", "salon_soir", cam="reaction",
         trans="zoom", sfx="boum",
         acteurs=[A("romy", 0.45, 0.4, pose="choc", face="choc>emerveille", look=1, a=0.5,
                    aura=(255, 220, 150))], cible="romy"),
    Plan("C'était *elle*. Sa petite Romy.", "salon_soir", cam="large", trans="flash", sfx="ding",
         fx=["coeurs", "lumiere"], dessin=dessin_ecran(taille=0.5, y=0.3, wave=True, lueur=True),
         acteurs=[A("papi", 0.3, 0.32, pose="salue", face="heureux", look=1, opacite="0>0.45",
                    aura=(255, 226, 160)),
                  A("romy", 0.64, 0.28, pose="joie", face="rire", look=-1, saut=True)], cible="romy"),
    Plan("Et toi, dans quel objet tu *reviendrais* ?", "question", cam="gros", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR,
         acteurs=[A("romy", 0.5, 0.3, pose="montre", face="mefiant", look=1, regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #10 : Le Dessin",
    "file": "DansCeMonde-010-LeDessin.mp4",
    "voice": "Orus",
    "musique": "triste",
    "tiktok_title": "Dans ce monde, on revit dans son objet préféré 🧸",
    "caption": ("Dans ce monde, quand tu meurs, tu revis dans l'objet que tu as le plus aimé… et ta famille n'a "
                "que 3 jours pour te trouver. Et toi, dans quel objet tu reviendrais ? 👀 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
