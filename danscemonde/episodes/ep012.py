"""Dans ce monde... #12 : « La Musique ».
Règle : quand tu croises ton âme sœur, tu entends une musique que personne d'autre n'entend.
Lou, vingt-cinq ans, n'a « jamais rien entendu ». Toutes ses amies ont trouvé leur musique, elle multiplie les
rendez-vous ratés. Le seul qui ne se moque jamais, c'est Noé, son voisin et meilleur ami depuis le berceau.
Twist : le jour où Noé part vivre très loin, Lou entend pour la première fois le vrai silence. La petite mélodie
qu'elle prenait pour le silence, elle l'entendait depuis toujours : c'était Noé. Lui l'entend depuis vingt-cinq ans
et n'a jamais rien dit, parce qu'elle jurait n'entendre rien.
(Indice caché pour ceux qui revoient : de petites notes pâles flottent autour de Lou dans chaque plan avec Noé.)
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Rue, Projecteur, SKIES
from core import (BW, BH, W, H, HORIZON, VPX, FAR_Y, CHAR_H, place, rgba, shade, mix, rng, clamp, lerp, grad_v,
                  add_glow, multiply_light, toward_vp, font)
from film import Plan, A

OR = (255, 214, 64)
ROSE = (255, 140, 190)

# ---------------------------------------------------------------------- personnages
LOU_CHEV = (196, 96, 52)
NOE_CHEV = (70, 46, 36)
CAST = {
    "lou": Perso("Lou", cheveux="long", couleur_cheveux=LOU_CHEV, accessoire="echarpe", couleur_acc=(110, 210, 180)),
    "noe": Perso("Noé", cheveux="boucles", couleur_cheveux=NOE_CHEV, lunettes=True, accessoire="sac",
                 couleur_acc=(230, 150, 60), taille=1.05),
    "petite_lou": Perso("Petite Lou", cheveux="long", couleur_cheveux=LOU_CHEV, accessoire="echarpe",
                        couleur_acc=(110, 210, 180), taille=0.6),
    "petit_noe": Perso("Petit Noé", cheveux="boucles", couleur_cheveux=NOE_CHEV, lunettes=True, taille=0.62),
    "clara": Perso("Clara", cheveux="queue", couleur_cheveux=(240, 200, 90), accessoire="noeud",
                   couleur_acc=(240, 110, 160), taille=0.96),
    "malik": Perso("Malik", cheveux="court", couleur_cheveux=(30, 24, 30), accessoire="cravate",
                   couleur_acc=(70, 110, 200), taille=1.04),
    "hugo": Perso("Hugo", cheveux="meche", couleur_cheveux=(222, 190, 120), accessoire="cravate",
                  couleur_acc=(210, 60, 70)),
    "elle": Perso("Passante", cheveux="chignon", couleur_cheveux=(60, 40, 90), accessoire="collier",
                  couleur_acc=(250, 200, 70), taille=0.95),
    "lui": Perso("Passant", cheveux="pic", couleur_cheveux=(200, 70, 50), chapeau="chapeau",
                 couleur_chapeau=(70, 120, 110), taille=1.03),
}


# ---------------------------------------------------------------------- décors sur mesure
class Toit(Decor):
    """Toit-terrasse au crépuscule : ville violette aux fenêtres allumées, guirlande d'ampoules, cheminées."""

    def __init__(self, sol=(190, 120, 96), seed=121):
        super().__init__("soir", seed)
        self.sol = sol

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (70, 48, 130)), (0.25, (196, 96, 150)), (0.4, (255, 150, 110)),
                                  (0.5, (255, 206, 140)), (1, (255, 220, 160))])
        r = rng(self.seed)
        add_glow(a, BW * 0.64, HORIZON - 260, 420, (255, 200, 120), 1.0)
        d = self.canvas()
        for layer, (col, top, bot) in enumerate((((150, 96, 150), 500, 160), ((96, 60, 120), 380, 80))):
            x = -30
            while x < BW:
                w, hh = r.uniform(80, 170), r.uniform(bot, top)
                d.rectangle([x, HORIZON - 120 - hh + layer * 60, x + w, HORIZON + 40], fill=rgba(col))
                for wy in range(int(HORIZON - 100 - hh + layer * 60), HORIZON, 38):
                    for wx in range(int(x + 12), int(x + w - 16), 30):
                        if r.uniform(0, 1) < 0.4:
                            d.rectangle([wx, wy, wx + 13, wy + 18], fill=rgba((255, 214, 130)))
                x += w + r.uniform(0, 14)
        # sol du toit
        deck = FAR_Y - 70
        self.flush()
        a[deck:] = grad_v(BW, BH - deck, [(0, shade(self.sol, -0.3)), (1, shade(self.sol, 0.05))])
        d = self.canvas()
        for k in range(-16, 17):
            d.line([VPX + k * 80, deck, VPX + k * 330, BH], fill=rgba(shade(self.sol, -0.2)), width=4)
        y, step = deck, 28
        while y < BH:
            d.line([0, y, BW, y], fill=rgba(shade(self.sol, -0.2)), width=4)
            step = int(step * 1.27) + 2
            y += step
        # parapet du fond
        self.box(0, deck - 150, BW, deck, (230, 170, 140), k=0.0)
        d.rectangle([0, deck - 170, BW, deck - 140], fill=rgba((250, 200, 170)))
        # cheminées
        for cx, w, hh, col in ((170, 120, 360, (200, 110, 90)), (1420, 150, 300, (170, 120, 150))):
            self.box(cx - w / 2, deck - 150 - hh, cx + w / 2, deck - 120, col, k=0.03)
            d = self.canvas()
            d.rectangle([cx - w / 2 - 14, deck - 170 - hh, cx + w / 2 + 14, deck - 140 - hh],
                        fill=rgba(shade(col, -0.25)))
        # plantes en pot
        from core import place as _pl
        for x, dd, col in ((0.08, 0.75, (90, 170, 100)), (0.93, 0.7, (120, 180, 90))):
            fx, fy, s = _pl(x, dd)
            self.ground_shadow(fx, fy, 90 * s, 20 * s)
            d = self.canvas()
            d.polygon([(fx - 70 * s, fy - 150 * s), (fx + 70 * s, fy - 150 * s), (fx + 50 * s, fy), (fx - 50 * s, fy)],
                      fill=rgba((90, 120, 190)))
            for k in range(6):
                ang = -math.pi / 2 + (k - 2.5) * 0.36
                self.sphere(fx + math.cos(ang) * 95 * s, fy - 200 * s + math.sin(ang) * 120 * s, 64 * s,
                            shade(col, (k % 3) * 0.06), gloss=0.15)
        # guirlande d'ampoules
        cols = [(255, 214, 120), (255, 150, 170), (150, 220, 255), (190, 255, 160)]
        for (x0, y0, x1, y1) in ((0, 760, BW, 900), (0, 1000, BW, 860)):
            pts = []
            for i in range(19):
                u = i / 18
                pts.append((lerp(x0, x1, u), lerp(y0, y1, u) + math.sin(u * math.pi) * 120))
            d = self.canvas()
            d.line(pts, fill=rgba((50, 40, 60)), width=5)
            for i, (px, py) in enumerate(pts[1:-1]):
                c = cols[i % 4]
                d = self.canvas()
                d.ellipse([px - 14, py, px + 14, py + 34], fill=rgba(c))
                self.glow(px, py + 16, 80, c, 0.45)
                self.glows.append((px, py + 16, 40, c))
        self.flush()
        multiply_light(self.a, VPX, HORIZON, 1700, self.light, 0.22)


class Gare(Decor):
    """Quai de gare au soir : verrière en fer, horloge suspendue, colonnes, train bleu-vert le long du quai."""

    def __init__(self, quai=(176, 168, 186), train=(60, 150, 160), seed=122):
        super().__init__("soir", seed)
        self.quai, self.train = quai, train

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (40, 50, 110)), (0.3, (150, 90, 150)), (0.43, (255, 160, 110)),
                                  (1, (255, 200, 140))])
        add_glow(a, VPX, HORIZON - 80, 380, (255, 210, 140), 1.1)
        d = self.canvas()
        iron = (50, 44, 64)
        # verrière : arcs et montants
        for k in range(5):
            rr = 1500 - k * 230
            d.arc([VPX - rr, 120 + k * 150, VPX + rr, 120 + k * 150 + rr * 1.3], 180, 360, fill=rgba(iron), width=22 - k * 3)
        for x in range(-40, BW + 60, 135):
            d.line([(x, 0), (toward_vp(x, 0, 0.55)[0], toward_vp(x, 0, 0.55)[1])], fill=rgba(iron, 220), width=10)
        # tunnel lumineux au point de fuite
        d.rounded_rectangle([VPX - 150, HORIZON - 230, VPX + 150, HORIZON + 30], radius=120, fill=rgba((60, 40, 70)))
        self.glow(VPX, HORIZON - 80, 200, (255, 220, 160), 0.6)
        # quai (gauche) et voies (droite)
        d = self.canvas()
        d.polygon([(0, HORIZON), (VPX + 70, HORIZON), (BW + 380, BH), (0, BH)], fill=rgba(self.quai))
        d.polygon([(VPX + 70, HORIZON), (BW, HORIZON), (BW, BH), (BW + 380, BH)], fill=rgba((80, 70, 80)))
        for k in range(-12, 4):
            d.line([VPX + k * 70, HORIZON, VPX + k * 300, BH], fill=rgba(shade(self.quai, -0.12)), width=4)
        y, step = HORIZON, 18
        while y < BH:
            d.line([0, y, toward_vp(BW + 380, BH, 1 - (y - HORIZON) / (BH - HORIZON))[0], y],
                   fill=rgba(shade(self.quai, -0.12)), width=3)
            step = int(step * 1.25) + 2
            y += step
        # ligne jaune de sécurité
        for (u0, u1) in ((0.0, 1.0),):
            p0, p1 = (VPX + 40, HORIZON), (BW + 250, BH)
            p2, p3 = (VPX + 52, HORIZON), (BW + 320, BH)
            d.polygon([p0, p2, p3, p1], fill=rgba((250, 210, 60)))
        # train
        tc = self.train
        near_b, near_t = (BW + 40, BH - 380), (BW + 40, BH - 2200)
        far_b, far_t = toward_vp(*near_b, 0.93), toward_vp(*near_t, 0.93)
        d.polygon([near_b, far_b, far_t, near_t], fill=rgba(tc))
        for (u0, u1, v0, v1, c) in ((0, 1, 0.62, 0.7, (250, 220, 120)), (0, 1, 0.9, 1.0, shade(tc, -0.35))):
            pts = []
            for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
                bx, by = lerp(near_b[0], far_b[0], u ** 0.5), lerp(near_b[1], far_b[1], u ** 0.5)
                tx, ty = lerp(near_t[0], far_t[0], u ** 0.5), lerp(near_t[1], far_t[1], u ** 0.5)
                pts.append((lerp(tx, bx, v), lerp(ty, by, v)))
            d.polygon(pts, fill=rgba(c))
        for i in range(14):
            u0, u1 = (i + 0.15) / 14, (i + 0.75) / 14
            pts = []
            for (u, v) in ((u0, 0.2), (u1, 0.2), (u1, 0.5), (u0, 0.5)):
                bx, by = lerp(near_b[0], far_b[0], u ** 0.5), lerp(near_b[1], far_b[1], u ** 0.5)
                tx, ty = lerp(near_t[0], far_t[0], u ** 0.5), lerp(near_t[1], far_t[1], u ** 0.5)
                pts.append((lerp(tx, bx, v), lerp(ty, by, v)))
            d.polygon(pts, fill=rgba((255, 226, 160)))
        # colonnes en fonte avec lampes
        for k, x in ((0.1, 120), (0.38, 230), (0.6, 330), (0.75, 420)):
            bx, by = toward_vp(x, BH - 200, k)
            s = 1 - k
            d = self.canvas()
            d.rectangle([bx - 26 * s, -10, bx + 26 * s, by], fill=rgba(iron))
            d.rectangle([bx - 44 * s, by - 60 * s, bx + 44 * s, by], fill=rgba(shade(iron, 0.15)))
            self.glow(bx + 60 * s, by - 1200 * s, 260 * s, (255, 210, 140), 0.55)
            d = self.canvas()
            d.ellipse([bx + 30 * s, by - 1240 * s, bx + 90 * s, by - 1170 * s], fill=rgba((255, 230, 170)))
            self.glows.append((bx + 60 * s, by - 1205 * s, 80 * s, (255, 210, 140)))
        # horloge suspendue
        d = self.canvas()
        cx, cy = VPX - 40, 700
        d.line([cx, 0, cx, cy - 120], fill=rgba(iron), width=10)
        self.sphere(cx, cy, 120, (250, 244, 228), gloss=0.35)
        d = self.canvas()
        d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], outline=rgba(iron), width=16)
        d.line([cx, cy, cx, cy - 80], fill=rgba(iron), width=10)
        d.line([cx, cy, cx + 56, cy + 20], fill=rgba(iron), width=10)
        # panneau QUAI 3
        d.rounded_rectangle([cx - 210, 880, cx + 210, 990], radius=18, fill=rgba((40, 70, 130)))
        f = font(70)
        tw = d.textlength("QUAI 3", font=f)
        d.text((cx - tw / 2, 892), "QUAI 3", font=f, fill=(255, 250, 235, 255))
        self.flush()
        multiply_light(self.a, VPX, HORIZON, 1700, self.light, 0.25)


DECORS = {
    "parvis": Rue(heure="jour", couleurs=((250, 170, 130), (130, 200, 190), (240, 226, 150), (200, 160, 220)),
                  sol=(150, 160, 170), seed=301),
    "fete": Interieur(mur=(150, 90, 170), sol=(80, 60, 96), plafond=(190, 140, 200), motif_sol="moquette",
                      heure="soir", lampe_plafond=False, seed=302, objets=[
                          ("guirlande",), ("banniere", 0.5, (240, 110, 160), "SOIRÉE"), ("fenetre", 0.12),
                          ("lampe", 0.07, 0.6, (255, 170, 210)), ("plante", 0.94, 0.6, (90, 170, 120)),
                          ("canape", 0.5, 0.85, (250, 190, 90))]),
    "cafe": Interieur(mur=(250, 214, 140), sol=(110, 170, 170), plafond=(255, 240, 210), motif_sol="carrelage",
                      heure="jour", seed=303, objets=[
                          ("fenetre", 0.22), ("fenetre", 0.78), ("horloge", 0.5), ("plante", 0.06, 0.7),
                          ("table", 0.5, 0.62, (200, 110, 80)), ("tableau", 0.98, (230, 120, 90))]),
    "toit": Toit(),
    "souvenir": Interieur(mur=(250, 220, 200), sol=(200, 170, 220), plafond=(255, 240, 230), motif_sol="moquette",
                          heure="jour", lampe_plafond=False, seed=304, objets=[
                              ("fenetre", 0.5), ("etagere", 0.12), ("tableau", 0.88, (150, 200, 240)),
                              ("tapis", 0.5, 0.4, (250, 190, 120)), ("lit", 0.86, 0.8, (170, 210, 250))]),
    "rue_depart": Rue(heure="soir", couleurs=((240, 150, 120), (110, 150, 200), (250, 200, 130), (170, 110, 160)),
                      sol=(120, 110, 130), seed=305),
    "silence": Projecteur(couleur=(200, 210, 230), fond=(30, 34, 48)),
    "revelation": Projecteur(couleur=(255, 214, 140), fond=(80, 40, 70)),
    "gare": Gare(),
    "question": Projecteur(couleur=(255, 170, 210), fond=(56, 26, 70)),
}


# ---------------------------------------------------------------------- dessins sur mesure : les notes de musique
COULEURS_NOTES = [(255, 214, 64), (255, 130, 180), (130, 220, 255), (170, 250, 150), (255, 170, 90)]


def _note(dr, x, y, s, col, alpha, double=False, ang=0.0):
    """Une note de musique (croche ou double croche) de taille s, contour sombre pour la lisibilité."""
    if alpha <= 0 or s < 2:
        return
    ink = (40, 24, 50, int(alpha))
    c = rgba(col, alpha)
    lw = max(2, int(s * 0.16))
    heads = [(x, y)] + ([(x + s * 1.3, y - s * 0.35)] if double else [])
    for (hx, hy) in heads:
        dr.ellipse([hx - s * 0.62 - lw * 0.6, hy - s * 0.45 - lw * 0.6, hx + s * 0.62 + lw * 0.6,
                    hy + s * 0.45 + lw * 0.6], fill=ink)
        dr.ellipse([hx - s * 0.62, hy - s * 0.45, hx + s * 0.62, hy + s * 0.45], fill=c)
    for (hx, hy) in heads:
        dr.line([(hx + s * 0.52, hy), (hx + s * 0.52, hy - s * 2.1)], fill=ink, width=lw + 3)
        dr.line([(hx + s * 0.52, hy), (hx + s * 0.52, hy - s * 2.1)], fill=c, width=lw)
    if double:
        p0, p1 = (x + s * 0.52, y - s * 2.1), (x + s * 1.82, y - s * 2.45)
        dr.line([p0, p1], fill=ink, width=int(s * 0.42) + 3)
        dr.line([p0, p1], fill=c, width=int(s * 0.42))
    else:
        p0 = (x + s * 0.52, y - s * 2.1)
        dr.line([p0, (p0[0] + s * 0.7, p0[1] + s * 0.6), (p0[0] + s * 0.6, p0[1] + s * 1.1)], fill=ink, width=lw + 3)
        dr.line([p0, (p0[0] + s * 0.7, p0[1] + s * 0.6), (p0[0] + s * 0.6, p0[1] + s * 1.1)], fill=c, width=lw)


def _tete(nom, x, d):
    fx, fy, s = place(x, d)
    h = CHAR_H * s * CAST[nom].size
    return fx, fy - h * 0.98, h


def notes(*specs):
    """specs : dicts
       {nom, x, d}              notes qui montent au-dessus d'une tête
       {nom, x, d, vers=(nom2, x2, d2)}  flot de notes entre deux têtes (le lien entre âmes sœurs)
       {ecran=True}             pluie de notes sur tout l'écran
       mode : "plein" | "pale" (indice discret) | "apparait" (à t = a s) | "fond" (s'efface à t = a s)
       force : multiplicateur de taille et de nombre."""

    def dessin(img, t, ctx):
        dr = ImageDraw.Draw(img, "RGBA")
        for j, sp in enumerate(specs):
            mode = sp.get("mode", "plein")
            a_ = sp.get("a", 0.5)
            alpha = 1.0
            if mode == "apparait":
                alpha = clamp((t - a_) / 0.5)
            elif mode == "fond":
                alpha = 1 - clamp((t - a_) / 0.7)
            pale = mode == "pale"
            if pale:
                alpha = 0.32
            if alpha <= 0:
                continue
            force = sp.get("force", 1.0)
            rr = rng(31 + j * 17)
            if sp.get("ecran"):
                n = int(26 * force)
                for i in range(n):
                    ph = (rr.uniform(0, 1) + t * rr.uniform(0.25, 0.45)) % 1
                    x = rr.uniform(40, W - 40) + math.sin(t * 2 + i) * 40
                    y = H * 1.05 - ph * H * 1.15
                    fa = clamp(min(ph / 0.1, (1 - ph) / 0.15))
                    _note(dr, x, y, rr.uniform(26, 44) * force, COULEURS_NOTES[i % 5], 255 * alpha * fa,
                          double=i % 3 == 0)
                continue
            hx, hy, h = _tete(sp["nom"], sp["x"], sp["d"])
            hy += sp.get("baisse", 0.0) * h
            z = ctx.zoom
            if sp.get("vers"):
                n2, x2, d2 = sp["vers"]
                bx, by, h2 = _tete(n2, x2, d2)
                by += sp.get("baisse", 0.0) * h2
                n = int(9 * force)
                for i in range(n):
                    u = (i / n + t * 0.28) % 1
                    wx = lerp(hx, bx, u)
                    wy = lerp(hy, by, u) - math.sin(u * math.pi) * h * 0.32 + math.sin(t * 3 + i) * h * 0.02
                    sx, sy = ctx.w2s(wx, wy)
                    fa = clamp(min(u / 0.12, (1 - u) / 0.12))
                    _note(dr, sx, sy, h * 0.045 * z * force, COULEURS_NOTES[i % 5], 255 * alpha * fa,
                          double=i % 2 == 0)
                continue
            n = int((5 if pale else 7) * force)
            for i in range(n):
                ph = (i / n + t * 0.32) % 1
                side = -1 if i % 2 else 1
                wx = hx + side * h * (0.12 + 0.18 * ph) + math.sin(t * 2.5 + i) * h * 0.03
                wy = hy - ph * h * 0.42
                sx, sy = ctx.w2s(wx, wy)
                fa = clamp(min(ph / 0.15, (1 - ph) / 0.25))
                col = (250, 248, 255) if pale else COULEURS_NOTES[i % 5]
                size = h * (0.03 if pale else 0.045) * z * force * (0.8 + 0.4 * ph)
                _note(dr, sx, sy, size, col, 255 * alpha * fa, double=i % 3 == 1)
    return dessin


def N(nom, x, d, mode="plein", **kw):
    return dict(nom=nom, x=x, d=d, mode=mode, **kw)


# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, quand tu croises ton *âme sœur*,", "parvis", cam="zoom", trans="noir", sfx="whoosh",
         dessin=notes(N("elle", 0.42, 0.35, "apparait", a=1.0, vers=("lui", 0.6, 0.35))),
         acteurs=[A("elle", 0.25, 0.35, marche=True, vers=(0.42, 0.35), face="neutre>emerveille", a=0.6),
                  A("lui", 0.78, 0.35, marche=True, vers=(0.6, 0.35), look=-1, face="neutre>choc", a=0.6)],
         cible="elle"),
    Plan("tu entends une *musique* que personne d'autre n'entend.", "parvis", cam="gros", sfx="ding",
         dessin=notes(N("elle", 0.42, 0.35, vers=("lui", 0.6, 0.35)), N("elle", 0.42, 0.35)),
         acteurs=[A("elle", 0.42, 0.35, pose="joie", face="emerveille", regard=(0.4, -0.5)),
                  A("lui", 0.6, 0.35, pose="debout", face="heureux", look=-1)], cible="elle"),
    # --- Lou
    Plan("Lou a vingt-cinq ans. Elle n'a *jamais* rien entendu.", "parvis", cam="large", trans="whip",
         sfx="tic", compteur=(0, 25, " ANS"), couleur_texte=OR,
         dessin=notes(N("elle", 0.16, 0.7, vers=("lui", 0.3, 0.7))),
         acteurs=[A("elle", 0.16, 0.7, pose="joie", face="rire"),
                  A("lui", 0.3, 0.7, pose="debout", face="heureux", look=-1),
                  A("lou", 0.58, 0.25, pose="attente", face="triste", look=-1, regard=(-0.5, 0))]),
    Plan("Toutes ses amies ont trouvé leur *musique*.", "fete", cam="travelling", trans="whip", sfx="pop",
         dessin=notes(N("clara", 0.2, 0.5, vers=("malik", 0.4, 0.5)), N("clara", 0.2, 0.5)),
         acteurs=[A("clara", 0.2, 0.5, pose="joie", face="rire", saut=True),
                  A("malik", 0.4, 0.5, pose="tend", face="heureux", look=-1),
                  A("lou", 0.76, 0.3, pose="bras_croises", face="gene", look=-1)], cible="lou"),
    Plan("Lou essaie tout. Les fêtes. Les rendez-vous. Les *inconnus*.", "cafe", cam="moyen", trans="coupe",
         sfx="tic",
         acteurs=[A("lou", 0.34, 0.42, pose="tend", face="content", parle=True),
                  A("hugo", 0.68, 0.46, pose="reflechit", face="rire", look=-1, parle=True)]),
    Plan("Toujours le même *silence*.", "cafe", cam="reaction", sfx="glitch", fx=["noir_blanc"],
         acteurs=[A("lou", 0.34, 0.42, pose="tend>attente", face="content>vide", a=0.3),
                  A("hugo", 0.68, 0.46, pose="reflechit", face="rire", look=-1, parle=True)], cible="lou"),
    # --- Noé
    Plan("Le seul qui ne se moque jamais d'elle, c'est *Noé*.", "toit", cam="recul", trans="flash",
         sfx="whoosh", dessin=notes(N("lou", 0.32, 0.32, "pale")),
         acteurs=[A("noe", 0.62, 0.36, pose="salue", face="heureux", look=-1),
                  A("lou", 0.32, 0.32, pose="hausse", face="triste")], cible="noe"),
    Plan("Son voisin. Son meilleur ami depuis le *berceau*.", "souvenir", cam="moyen", trans="flash",
         sfx="ding", fx=["sepia", "poussiere"],
         dessin=notes(N("petite_lou", 0.38, 0.38, "pale", baisse=0.22)),
         acteurs=[A("petite_lou", 0.38, 0.38, pose="assis", face="rire"),
                  A("petit_noe", 0.6, 0.4, pose="assis>joie", face="heureux", look=-1, a=0.4)]),
    Plan("Chaque soir, il l'écoute raconter ses rendez-vous *ratés*.", "toit", cam="travelling", trans="whip",
         sfx="whoosh", dessin=notes(N("lou", 0.36, 0.42, "pale", baisse=0.22)),
         acteurs=[A("lou", 0.36, 0.42, pose="assis", face="colere", parle=True),
                  A("noe", 0.62, 0.44, pose="assis", face="rire", look=-1)], cible="lou"),
    Plan("Un soir, elle lui demande : et toi, tu l'as *entendue* ?", "toit", cam="gros", sfx="tic",
         dessin=notes(N("lou", 0.36, 0.42, "pale", baisse=0.22)),
         acteurs=[A("lou", 0.36, 0.42, pose="assis", face="inquiet", parle=True, regard=(0.5, 0)),
                  A("noe", 0.62, 0.44, pose="assis", face="neutre", look=-1)], cible="lou"),
    Plan("Noé baisse les yeux. Il ne répond *rien*.", "toit", cam="tres_gros", sfx="battement",
         acteurs=[A("noe", 0.62, 0.44, pose="assis", face="triste", look=-1, regard=(0, 1))], cible="noe"),
    # --- le départ
    Plan("Le lendemain, il annonce qu'il *part*. Très loin.", "rue_depart", cam="moyen", trans="noir",
         sfx="boum", texte_ecran="IL PART", couleur_texte=ROSE,
         dessin=notes(N("lou", 0.36, 0.35, "pale")),
         acteurs=[A("noe", 0.62, 0.38, pose="attente", face="triste", look=-1, parle=True),
                  A("lou", 0.36, 0.35, pose="debout>choc", face="neutre>choc", a=0.45)]),
    Plan("Lou sourit. Elle dit : c'est *bien* pour toi.", "rue_depart", cam="reaction", sfx="tic",
         dessin=notes(N("lou", 0.36, 0.35, "pale")),
         acteurs=[A("lou", 0.36, 0.35, pose="attente", face="content", parle=True, tremble=0.2),
                  A("noe", 0.62, 0.38, pose="attente", face="triste", look=-1)], cible="lou"),
    Plan("Mais quand il disparaît au bout de la rue,", "rue_depart", cam="large", trans="whip", sfx="whoosh",
         dessin=notes(N("lou", 0.36, 0.3, "fond", a=1.2)),
         acteurs=[A("noe", 0.6, 0.4, marche=True, vers=(0.54, 0.96), look=-1, face="triste", opacite="1>0.4"),
                  A("lou", 0.36, 0.3, pose="salue>attente", face="content>triste", a=0.6)]),
    # --- le silence
    Plan("Lou entend, pour la première fois de sa vie,", "rue_depart", cam="gros", sfx="battement",
         fx=["noir_blanc"],
         acteurs=[A("lou", 0.36, 0.3, pose="attente>mains_tete", face="triste>choc", a=0.4)], cible="lou"),
    Plan("le vrai *silence*.", "silence", cam="recul", trans="flash", sfx="glitch", fx=["noir_blanc", "tremble"],
         texte_ecran="...", acteurs=[A("lou", 0.5, 0.3, pose="mains_tete", face="horreur", tremble=0.5)]),
    # --- la révélation
    Plan("Et elle comprend. Cette petite mélodie au fond d'elle,", "souvenir", cam="zoom", trans="zoom",
         sfx="ding", fx=["sepia"],
         dessin=notes(N("petite_lou", 0.4, 0.38, "apparait", a=0.6, baisse=0.22)),
         acteurs=[A("petite_lou", 0.4, 0.38, pose="assis", face="heureux"),
                  A("petit_noe", 0.6, 0.4, pose="assis", face="rire", look=-1)], cible="petite_lou"),
    Plan("elle l'entendait depuis *toujours*. Elle croyait que c'était le silence.", "revelation",
         cam="tres_gros", sfx="boum", fx=["lumiere"],
         dessin=notes(N("lou", 0.5, 0.3, "apparait", a=0.3, force=1.3)),
         acteurs=[A("lou", 0.5, 0.3, pose="mains_tete", face="choc>emerveille", a=0.4, regard=(0, -0.6),
                    aura=(255, 220, 150))]),
    Plan("Elle venait de *Noé*. Depuis le berceau.", "souvenir", cam="moyen", trans="flash", sfx="ding",
         fx=["sepia", "coeurs"],
         dessin=notes(N("petite_lou", 0.4, 0.38, vers=("petit_noe", 0.6, 0.4), force=1.2, baisse=0.22)),
         acteurs=[A("petite_lou", 0.4, 0.38, pose="assis", face="rire"),
                  A("petit_noe", 0.6, 0.4, pose="assis>tend", face="heureux", look=-1, a=0.3)]),
    # --- la course
    Plan("Lou court jusqu'à la *gare*.", "gare", cam="travelling", trans="whip", sfx="whoosh",
         acteurs=[A("lou", 0.15, 0.3, court=True, vers=(0.6, 0.35), face="determine")], cible="lou"),
    Plan("Et à chaque pas, la musique *revient*. Plus forte.", "gare", cam="zoom", sfx="ding", fx=["lumiere"],
         dessin=notes(dict(ecran=True, mode="apparait", a=0.3)),
         acteurs=[A("lou", 0.35, 0.3, court=True, vers=(0.5, 0.36), face="emerveille")], cible="lou"),
    Plan("Sur le quai, Noé l'attend. Il l'entend depuis *vingt-cinq ans*.", "gare", cam="large", trans="flash",
         sfx="boum", compteur=(0, 25, " ANS"), couleur_texte=OR,
         dessin=notes(N("lou", 0.36, 0.34, vers=("noe", 0.62, 0.4), force=1.3)),
         acteurs=[A("lou", 0.36, 0.34, pose="choc", face="emerveille"),
                  A("noe", 0.62, 0.4, pose="debout", face="soulage", look=-1)]),
    Plan("Il n'a jamais rien dit. Parce qu'elle jurait n'entendre *rien*.", "gare", cam="gros", sfx="battement",
         dessin=notes(N("noe", 0.62, 0.4)),
         acteurs=[A("noe", 0.62, 0.4, pose="tend", face="pleure", look=-1, parle=True),
                  A("lou", 0.36, 0.34, pose="choc", face="pleure")], cible="noe"),
    Plan("Cette fois, leur musique remplit *toute* la gare.", "gare", cam="moyen", trans="flash", sfx="ding",
         fx=["coeurs"],
         dessin=notes(N("lou", 0.42, 0.34, vers=("noe", 0.58, 0.36), force=1.4), dict(ecran=True)),
         acteurs=[A("lou", 0.42, 0.34, pose="joie", face="rire", saut=True),
                  A("noe", 0.58, 0.36, pose="joie", face="heureux", look=-1)]),
    Plan("Et toi, quelle musique tu entends sans même la *remarquer* ?", "question", cam="gros", trans="zoom",
         sfx="pop", texte_ecran="ET TOI ?", couleur_texte=OR,
         dessin=notes(N("lou", 0.5, 0.3, "pale")),
         acteurs=[A("lou", 0.5, 0.3, pose="montre", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #12 : La Musique",
    "file": "DansCeMonde-012-LaMusique.mp4",
    "voice": "Orus",
    "musique": "espoir",
    "tiktok_title": "Dans ce monde, l'amour a une musique 🎵",
    "caption": ("Dans ce monde, quand tu croises ton âme sœur, tu entends une musique que personne d'autre n'entend… "
                "Lou n'a jamais rien entendu. Du moins, c'est ce qu'elle croyait. Et toi, quelle musique tu entends "
                "sans même la remarquer ? 🎵 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
