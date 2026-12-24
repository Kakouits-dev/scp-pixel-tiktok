"""Dans ce monde... #14 : « Occupé ».
Règle : chaque vivant a droit à un seul appel vers les morts, un seul de toute sa vie, depuis une cabine bleue.
Nora perd sa maman à neuf ans. Tout le monde lui dit d'appeler vite ; elle garde son appel pour le jour parfait.
Vingt ans passent. La nuit de neige où naît sa fille Lili, elle court à la cabine, compose... occupé. Appel perdu.
Twist : les morts aussi n'ont droit qu'à un seul appel. Là-haut, Maman a attendu vingt ans le même jour parfait,
la naissance de Lili, et a appelé à la même seconde. Elles se sont appelées en même temps : deux mots sur l'écran,
« appel manqué ». Vingt ans d'attente pour une sonnerie occupée.
"""
import math
from PIL import Image, ImageDraw
from stick import Perso
from decors import Decor, Interieur, Rue, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, CHAR_H, place, rgba, shade, mix, rng, clamp, lerp, font, back_out,
                  grad_v, add_glow, text_layer, paste_c, scaled)
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (255, 96, 96)
BLEU = (120, 200, 255)
TURQ = (60, 176, 196)

# ---------------------------------------------------------------------- personnages
CHEV = (120, 66, 44)
CAST = {
    "petite": Perso("Nora enfant", cheveux="queue", couleur_cheveux=CHEV, accessoire="echarpe", couleur_acc=TURQ,
                    taille=0.62),
    "nora": Perso("Nora", cheveux="queue", couleur_cheveux=CHEV, accessoire="echarpe", couleur_acc=TURQ),
    "maman": Perso("Maman", cheveux="long", couleur_cheveux=(170, 92, 60), accessoire="collier",
                   couleur_acc=(255, 210, 90)),
    "karim": Perso("Karim", cheveux="touffe", couleur_cheveux=(40, 30, 30), chapeau="casquette",
                   couleur_chapeau=(230, 90, 60), taille=0.64),
    "theo": Perso("Théo", cheveux="court", couleur_cheveux=(70, 50, 40), accessoire="cravate",
                  couleur_acc=(90, 110, 190)),
}


# ---------------------------------------------------------------------- décors sur mesure
def dessine_cabine(dec, x, dd, col=(60, 130, 230), dore=False, allumee=True):
    """Cabine téléphonique posée au sol en (x, profondeur) : toit arrondi, vitres, téléphone, enseigne."""
    fx, fy, s = place(x, dd)
    hw, hh = 230 * s, 1060 * s
    x0, x1, top = fx - hw, fx + hw, fy - hh
    dec.ground_shadow(fx, fy, hw * 1.3, 40 * s)
    dec.box(x0, top, x1, fy, col, k=0.05)
    d = dec.canvas()
    d.rounded_rectangle([x0 - 16 * s, top - 70 * s, x1 + 16 * s, top + 30 * s], radius=40 * s,
                        fill=rgba(shade(col, -0.25)))
    # enseigne
    d.rounded_rectangle([x0 + 30 * s, top - 50 * s, x1 - 30 * s, top + 10 * s], radius=14 * s,
                        fill=rgba((255, 248, 220) if not dore else (255, 244, 200)))
    lay = text_layer("APPEL", int(52 * s), fill=shade(col, -0.35), shadow=False, sw=1)
    paste_c(dec.img, lay, fx, top - 20 * s)
    # vitres
    glass = (190, 225, 250) if not dore else (255, 240, 200)
    for c in range(2):
        for r_ in range(3):
            gx0 = x0 + 36 * s + c * (hw - 18 * s)
            gy0 = top + 70 * s + r_ * 250 * s
            d.rectangle([gx0, gy0, gx0 + hw - 54 * s, gy0 + 220 * s], fill=rgba(glass, 235))
            d.polygon([(gx0 + 20 * s, gy0 + 200 * s), (gx0 + 70 * s, gy0 + 20 * s), (gx0 + 100 * s, gy0 + 20 * s),
                       (gx0 + 50 * s, gy0 + 200 * s)], fill=rgba(shade(glass, 0.5), 160))
    # téléphone à l'intérieur
    px, py = fx + 40 * s, top + 360 * s
    d.rounded_rectangle([px - 70 * s, py, px + 70 * s, py + 190 * s], radius=20 * s, fill=rgba((40, 40, 56)))
    d.ellipse([px - 46 * s, py + 50 * s, px + 46 * s, py + 142 * s], fill=rgba((230, 230, 240)))
    d.rounded_rectangle([px - 100 * s, py - 40 * s, px + 100 * s, py + 10 * s], radius=22 * s, fill=rgba((30, 30, 44)))
    d.line([px + 70 * s, py + 150 * s, px + 110 * s, py + 260 * s, px + 60 * s, py + 330 * s],
           fill=rgba((30, 30, 44)), width=max(2, int(10 * s)))
    if allumee:
        dec.glow(fx, top + 300 * s, 420 * s, (255, 240, 190) if dore else (170, 220, 255), 0.45)
        dec.glows.append((fx, top - 20 * s, 90 * s, (255, 240, 200)))


class RueCabine(Rue):
    """Rue enneigée avec une cabine bleue au bord du trottoir."""

    def __init__(self, cabine=(0.24, 0.55), col_cab=(60, 130, 230), neige_sol=True, **kw):
        super().__init__(**kw)
        self.cab, self.col_cab, self.neige_sol = cabine, col_cab, neige_sol

    def build(self):
        super().build()
        if self.neige_sol:
            r = rng(self.seed + 5)

            def neige(dd):
                for _ in range(70):
                    x, y = r.uniform(-100, BW + 100), r.uniform(HORIZON + 60, BH)
                    rr = r.uniform(80, 260) * (y - HORIZON) / (BH - HORIZON)
                    dd.ellipse([x - rr * 2, y - rr * 0.4, x + rr * 2, y + rr * 0.4], fill=(250, 252, 255, 150))
            self.soft(neige, blur=18)
        dessine_cabine(self, *self.cab, col=self.col_cab)


class AuDela(Decor):
    """Le pays des morts : ciel rose et or, mer de nuages, lanternes flottantes, cabine dorée."""

    def __init__(self, ciel=((120, 90, 170), (240, 150, 190), (255, 214, 170)), cabine=(0.7, 0.6), seed=141):
        super().__init__("soir", seed)
        self.ciel, self.cab = ciel, cabine
        self.light = (255, 226, 200)

    def build(self):
        a = self.a
        c0, c1, c2 = self.ciel
        a[:, :] = grad_v(BW, BH, [(0, c0), (0.38, c1), (0.6, c2), (1, shade(c2, 0.3))])
        r = rng(self.seed)
        for _ in range(90):
            add_glow(a, r.uniform(0, BW), r.uniform(0, HORIZON * 0.8), r.uniform(3, 7), (255, 255, 240), 0.8)
        add_glow(a, VPX, HORIZON - 200, 700, (255, 230, 170), 0.9)

        def nuages(dd):
            for row in range(9):
                y = HORIZON - 60 + row * 190
                for _ in range(10):
                    x = r.uniform(-200, BW + 200)
                    rr = r.uniform(140, 300) * (0.5 + row * 0.12)
                    tone = 255 - row * 4
                    dd.ellipse([x - rr, y - rr * 0.45, x + rr, y + rr * 0.45], fill=(tone, 240 - row * 6, 250, 235))
        self.soft(nuages, blur=10)
        # lanternes flottantes
        for _ in range(16):
            x, y = r.uniform(80, BW - 80), r.uniform(250, HORIZON - 100)
            s = r.uniform(0.5, 1.1)
            d = self.canvas()
            d.rounded_rectangle([x - 22 * s, y - 34 * s, x + 22 * s, y + 34 * s], radius=12 * s,
                                fill=rgba((255, 200, 110)))
            self.glow(x, y, 110 * s, (255, 200, 120), 0.6)
            self.glows.append((x, y, 50 * s, (255, 210, 140)))
        dessine_cabine(self, *self.cab, col=(226, 176, 70), dore=True)


DECORS = {
    "rue": RueCabine(heure="jour", couleurs=((250, 196, 170), (150, 206, 214), (246, 230, 170), (196, 170, 220)),
                     sol=(196, 200, 214), seed=141, cabine=(0.24, 0.55)),
    "rue_nuit": RueCabine(heure="nuit", couleurs=((80, 100, 150), (120, 90, 140), (70, 120, 140), (110, 110, 160)),
                          sol=(150, 160, 190), seed=142, cabine=(0.7, 0.45)),
    "chambre": Interieur(mur=(196, 176, 226), sol=(150, 110, 96), plafond=(236, 226, 246), heure="soir", seed=143,
                         objets=[("fenetre", 0.25), ("tableau", 0.72, (250, 170, 120)), ("lit", 0.74, 0.75, TURQ),
                                 ("lampe", 0.08, 0.7, (255, 200, 140)), ("tapis", 0.5, 0.35, (240, 150, 170))]),
    "appart": Interieur(mur=(246, 214, 150), sol=(110, 150, 140), plafond=(255, 240, 210), motif_sol="moquette",
                        heure="jour", seed=144, lampe_plafond=False,
                        objets=[("fenetre", 0.7), ("horloge", 0.25), ("etagere", 0.5),
                                ("canape", 0.3, 0.8, (230, 110, 90)), ("plante", 0.92, 0.7, (80, 170, 110))]),
    "mariage": Interieur(mur=(252, 236, 240), sol=(214, 180, 140), plafond=(255, 248, 250), heure="soir", seed=145,
                         objets=[("guirlande",), ("banniere", 0.5, (230, 120, 150), "VIVE LES MARIÉS"),
                                 ("table", 0.18, 0.7, (255, 255, 255)), ("table", 0.82, 0.7, (255, 255, 255)),
                                 ("plante", 0.04, 0.8, (110, 180, 120))]),
    "maternite": Interieur(mur=(170, 226, 210), sol=(226, 232, 236), plafond=(236, 250, 246), motif_sol="carrelage",
                           heure="nuit", seed=146, objets=[("fenetre", 0.25), ("horloge", 0.6),
                                                           ("lit", 0.62, 0.7, (250, 250, 255)),
                                                           ("lampe", 0.92, 0.75, (255, 230, 180))]),
    "audela": AuDela(),
    "audela2": AuDela(ciel=((70, 60, 130), (190, 120, 180), (250, 190, 170)), cabine=(0.3, 0.6), seed=147),
    "entre": Projecteur(couleur=(255, 220, 180), fond=(50, 40, 80)),
    "question": Projecteur(couleur=(140, 210, 255), fond=(30, 40, 70)),
}


# ---------------------------------------------------------------------- dessins sur mesure
def bebe(nom_x=0.5, nom_d=0.4, dx=0.16, dy=0.44):
    """Lili, emmaillotée dans une couverture, dans les bras de Nora assise."""

    def dessin(img, t, ctx):
        wx, wy, s = place(nom_x, nom_d)
        h = CHAR_H * s
        sx, sy = ctx.w2s(wx + h * dx, wy - h * dy)
        z = ctx.zoom * s
        dr = ImageDraw.Draw(img, "RGBA")
        rx, ry = 120 * z, 74 * z
        dr.ellipse([sx - rx, sy - ry, sx + rx, sy + ry], fill=(255, 214, 226, 255), outline=(38, 30, 50, 255),
                   width=max(2, int(7 * z)))
        hr = 50 * z
        hx = sx - rx * 0.55
        dr.ellipse([hx - hr, sy - hr - 10 * z, hx + hr, sy + hr - 10 * z], fill=(252, 246, 236, 255),
                   outline=(38, 30, 50, 255), width=max(2, int(6 * z)))
        for e in (-1, 1):
            ex = hx + e * 18 * z
            dr.arc([ex - 10 * z, sy - 24 * z, ex + 10 * z, sy - 4 * z], 200, 340, fill=(38, 30, 50, 255),
                   width=max(2, int(5 * z)))
        dr.arc([hx - 14 * z, sy, hx + 14 * z, sy + 20 * z], 20, 160, fill=(38, 30, 50, 255), width=max(2, int(5 * z)))
    return dessin


_lcd_cache = {}


def ecran(lignes, col=(150, 255, 170), apparait=0.15, clignote=False):
    """Petit écran de la cabine, en très grand au centre de l'image."""

    def dessin(img, t, ctx):
        if t < apparait:
            return
        k = back_out(clamp((t - apparait) / 0.3))
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.44
        w, h = 430 * k, 150 * k + 70 * k * len(lignes)
        dr.rounded_rectangle([cx - w - 26, cy - h - 26, cx + w + 26, cy + h + 26], radius=46, fill=(40, 44, 60, 255))
        dr.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], radius=30, fill=(18, 40, 30, 255))
        if clignote and int(t * 3) % 2 == 1:
            return
        n = len(lignes)
        for i, ln in enumerate(lignes):
            key = (ln, col)
            if key not in _lcd_cache:
                _lcd_cache[key] = text_layer(ln, 92, fill=col, shadow=False, max_w=760)
            lay = scaled(_lcd_cache[key], k)
            paste_c(img, lay, cx, cy + (i - (n - 1) / 2) * 130 * k)
    return dessin


def fil(casse_a=0.55, yy=0.42):
    """Un fil téléphonique ondulant entre Nora (gauche) et Maman (droite), qui se brise en son milieu."""

    def dessin(img, t, ctx):
        dr = ImageDraw.Draw(img, "RGBA")
        y0 = H * yy
        pts_l, pts_r = [], []
        brk = t >= casse_a
        gap = 0 if not brk else min(160, (t - casse_a) * 500)
        for i in range(61):
            u = i / 60
            x = 140 + u * (W - 280)
            y = y0 + math.sin(u * 22 + t * 9) * 26
            if x < W / 2 - gap:
                pts_l.append((x, y))
            elif x > W / 2 + gap:
                pts_r.append((x, y))
        for pts in (pts_l, pts_r):
            if len(pts) > 1:
                dr.line(pts, fill=(40, 30, 50, 255), width=16)
                dr.line(pts, fill=(255, 226, 120, 255), width=8)
        if brk and t - casse_a < 0.4:
            for k in range(10):
                ang = k * math.tau / 10
                rr = (t - casse_a) * 700
                dr.line([W / 2, y0, W / 2 + math.cos(ang) * rr, y0 + math.sin(ang) * rr], fill=(255, 240, 160, 220),
                        width=6)
    return dessin


# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, tu as droit à *un seul* appel vers les morts.", "rue", cam="zoom", trans="noir",
         sfx="whoosh", fx=["neige"], texte_ecran="1 APPEL", couleur_texte=BLEU, cible="petite",
         acteurs=[A("petite", 0.42, 0.5, face="neutre>choc", a=0.6, look=-1)]),
    Plan("Un seul. Pour toute ta *vie*.", "rue", cam="tres_gros", sfx="tic", fx=["neige"],
         acteurs=[A("petite", 0.42, 0.5, pose="attente", face="inquiet", look=-1)]),
    # --- Nora enfant
    Plan("Nora a neuf ans quand sa maman *meurt*.", "chambre", cam="moyen", trans="whip", sfx="battement",
         fx=["sepia"], texte_ecran="9 ANS", couleur_texte=OR,
         acteurs=[A("petite", 0.45, 0.35, pose="pleure", face="pleure")]),
    Plan("Tout le monde lui dit : appelle-la, *vite* !", "rue", cam="large", trans="coupe", sfx="pop",
         acteurs=[A("karim", 0.34, 0.25, pose="montre", face="content", parle=True),
                  A("petite", 0.56, 0.3, pose="attente", face="triste", look=-1)]),
    Plan("Mais Nora garde son appel pour un jour *parfait*.", "chambre", cam="gros", trans="whip", sfx="ding",
         acteurs=[A("petite", 0.45, 0.35, pose="bras_croises", face="determine")]),
    Plan("Son ami Karim gâche le sien pour des numéros de *loto*.", "rue", cam="travelling", sfx="pop",
         fx=["billets"], cible="karim",
         acteurs=[A("karim", 0.26, 0.48, pose="joie", face="rire", saut=True),
                  A("petite", 0.6, 0.35, pose="hausse", face="gene", look=-1)]),
    # --- vingt ans d'attente
    Plan("Nora, elle, attend. Dix ans. Vingt ans.", "appart", cam="recul", trans="whip", sfx="tic",
         compteur=(9, 29, " ANS"), couleur_texte=OR,
         acteurs=[A("nora", 0.5, 0.35, pose="attente", face="inquiet", look=-1)]),
    Plan("À son mariage, elle hésite. *Pas encore*.", "mariage", cam="moyen", trans="flash", sfx="ding",
         fx=["confettis"], texte_ecran="PAS ENCORE", couleur_texte=ROUGE,
         acteurs=[A("theo", 0.34, 0.4, pose="joie", face="rire"),
                  A("nora", 0.6, 0.4, pose="reflechit", face="inquiet", look=-1)]),
    Plan("Puis, une nuit de neige, sa fille Lili *naît*.", "maternite", cam="large", trans="flash", sfx="ding",
         fx=["coeurs"], dessin=bebe(0.5, 0.4),
         acteurs=[A("nora", 0.5, 0.4, pose="assis", face="heureux")]),
    Plan("Cette fois, c'est le jour. Le jour *parfait*.", "maternite", cam="tres_gros", sfx="battement",
         dessin=bebe(0.5, 0.4),
         acteurs=[A("nora", 0.5, 0.4, pose="assis", face="emerveille>determine", a=0.5)]),
    # --- l'appel
    Plan("Elle court pieds nus jusqu'à la *cabine bleue*.", "rue_nuit", cam="travelling", trans="whip",
         sfx="whoosh", fx=["neige"], cible="nora",
         acteurs=[A("nora", 0.15, 0.2, court=True, vers=(0.5, 0.42), face="determine")]),
    Plan("Ses doigts tremblent sur le cadran.", "rue_nuit", cam="gros", sfx="battement", fx=["neige"],
         acteurs=[A("nora", 0.52, 0.42, pose="tend", face="inquiet", tremble=0.5)]),
    Plan("Vingt ans de mots qu'elle n'a jamais dits.", "rue_nuit", cam="zoom", fx=["neige", "lumiere"],
         acteurs=[A("nora", 0.52, 0.42, pose="tend", face="pleure", aura=(170, 220, 255))]),
    Plan("Elle compose le numéro. Ça sonne.", "rue_nuit", cam="moyen", sfx="tic", fx=["neige"],
         texte_ecran="DRING...", couleur_texte=BLEU,
         acteurs=[A("nora", 0.52, 0.42, pose="reflechit", face="soulage")]),
    Plan("Et puis : *occupé*.", "rue_nuit", cam="reaction", sfx="boum", fx=["rouge", "tremble"],
         texte_ecran="OCCUPÉ", couleur_texte=ROUGE,
         acteurs=[A("nora", 0.52, 0.42, pose="reflechit>choc", face="choc", a=0.3)]),
    Plan("Le combiné s'éteint. Son seul appel est *perdu*.", "rue_nuit", cam="recul", sfx="glitch",
         fx=["neige", "clignote"], dessin=ecran(["APPEL", "UTILISÉ"], col=ROUGE),
         acteurs=[A("nora", 0.52, 0.42, pose="effondre", face="pleure")]),
    Plan("Mais qui peut bien appeler une *morte* ?", "rue_nuit", cam="tres_gros", sfx="battement", fx=["neige"],
         acteurs=[A("nora", 0.47, 0.42, pose="genoux", face="horreur", regard=(0, -1))]),
    # --- la révélation
    Plan("Très loin, au-dessus des nuages, il y a une autre cabine.", "audela", cam="large", trans="flash",
         sfx="whoosh", fx=["poussiere"],
         acteurs=[A("maman", 0.4, 0.5, pose="attente", face="triste", aura=(255, 230, 170))]),
    Plan("Et Maman tient le combiné, en larmes.", "audela", cam="gros", sfx="battement",
         acteurs=[A("maman", 0.4, 0.5, pose="reflechit", face="pleure", aura=(255, 230, 170))]),
    Plan("Car les morts aussi n'ont droit qu'à *un seul* appel.", "audela2", cam="zoom", trans="whip",
         sfx="ding", texte_ecran="1 APPEL", couleur_texte=OR, cible="maman",
         acteurs=[A("maman", 0.55, 0.5, pose="tend", face="choc", look=-1, aura=(255, 230, 170))]),
    Plan("Pendant vingt ans, elle a gardé le sien pour le jour *parfait*.", "audela2", cam="moyen", sfx="tic",
         fx=["sepia"], compteur=(0, 20, " ANS"), couleur_texte=OR,
         acteurs=[A("maman", 0.55, 0.5, pose="attente", face="inquiet", look=-1, aura=(255, 230, 170))]),
    Plan("La naissance de Lili. La même nuit. La même *seconde*.", "entre", cam="large", trans="flash",
         sfx="battement", texte_ecran="MÊME SECONDE", couleur_texte=OR, dessin=fil(9.0),
         acteurs=[A("nora", 0.22, 0.3, pose="tend", face="determine"),
                  A("maman", 0.78, 0.3, pose="tend", face="determine", look=-1, aura=(255, 230, 170))]),
    Plan("Elles se sont appelées *en même temps*.", "entre", cam="moyen", sfx="glitch",
         fx=["clignote"], dessin=fil(0.5, 0.2),
         acteurs=[A("nora", 0.22, 0.3, pose="tend>choc", face="determine>horreur", a=0.5),
                  A("maman", 0.78, 0.3, pose="tend>choc", face="determine>horreur", a=0.5, look=-1,
                    aura=(255, 230, 170))]),
    Plan("Sur l'écran de la cabine, deux mots : *appel manqué*.", "rue_nuit", cam="plongee_lente",
         trans="zoom", sfx="tic", fx=["neige"], dessin=ecran(["APPEL MANQUÉ", "MAMAN"], clignote=True),
         acteurs=[A("nora", 0.52, 0.42, pose="genoux", face="pleure")]),
    Plan("Vingt ans d'attente, pour une sonnerie *occupée*.", "audela", cam="reaction", sfx="boum",
         fx=["rouge"], cible="maman",
         acteurs=[A("maman", 0.4, 0.5, pose="mains_tete", face="pleure", aura=(255, 230, 170))]),
    Plan("Et toi, ton seul appel, ce serait pour *qui* ?", "question", cam="gros", trans="noir", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR,
         acteurs=[A("nora", 0.5, 0.25, pose="montre", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #14 : Occupé",
    "file": "DansCeMonde-014-Occupe.mp4",
    "voice": "Orus",
    "musique": "triste",
    "tiktok_title": "Dans ce monde, un seul appel vers les morts 📞",
    "caption": ("Dans ce monde, tu as droit à un seul appel vers les morts. Un seul, de toute ta vie. "
                "Nora a attendu vingt ans le jour parfait… et c'était occupé. "
                "Et toi, ton seul appel, ce serait pour qui ? 📞 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
