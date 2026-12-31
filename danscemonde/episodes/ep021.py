"""Dans ce monde... #21 : « L'Alarme ».
Règle : une alarme sonne dans ta tête dix secondes avant la plus grosse erreur de ta vie.
Victor, vingt ans, n'a jamais désobéi à son alarme. Sur le vieux pont, il s'agenouille pour demander Lina
en mariage : l'alarme sonne. Il croit que l'erreur, c'est elle, et il s'enfuit ; l'alarme se tait, il se
croit sauvé. Cinquante ans plus tard, il lit dans le livret que l'alarme se tait quand l'erreur est commise :
l'erreur n'était pas de demander, c'était de fuir. Un matin, sur le même pont, Lina passe, seule elle aussi,
et l'alarme sonne de nouveau. Cette fois, il reste.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Rue, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, NEAR_Y, rgba, shade, mix, rng, clamp, back_out, grad_v, add_glow,
                  multiply_light, text_layer, paste_c, lerp)
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (255, 80, 80)
CORAIL = (255, 140, 120)
MENTHE = (130, 230, 200)

# ---------------------------------------------------------------------- personnages
CAST = {
    "victor": Perso("Victor", cheveux="meche", couleur_cheveux=(90, 55, 35), accessoire="echarpe",
                    couleur_acc=(230, 170, 40)),
    "lina": Perso("Lina", cheveux="long", couleur_cheveux=(170, 70, 40), accessoire="collier",
                  couleur_acc=(255, 120, 110), taille=0.92),
    # les mêmes, cinquante ans plus tard (même écharpe moutarde, même collier corail)
    "victor_vieux": Perso("Victor âgé", cheveux="court", couleur_cheveux=(225, 225, 230), lunettes=True,
                          accessoire="echarpe", couleur_acc=(230, 170, 40), taille=0.94),
    "lina_vieille": Perso("Lina âgée", cheveux="chignon", couleur_cheveux=(235, 232, 238), lunettes=True,
                          accessoire="collier", couleur_acc=(255, 120, 110), taille=0.88),
    "boulanger": Perso("Le boulanger", cheveux="chauve", accessoire="tablier", couleur_acc=(245, 245, 240),
                       chapeau="bonnet", couleur_chapeau=(250, 250, 250)),
    "passante": Perso("Passante", cheveux="queue", couleur_cheveux=(40, 30, 30), accessoire="sac",
                      couleur_acc=(90, 140, 220)),
    "passant": Perso("Passant", cheveux="boucles", couleur_cheveux=(220, 170, 60), chapeau="casquette",
                     couleur_chapeau=(70, 160, 110)),
}

SKY = {
    "soir": [(0, (70, 40, 120)), (0.35, (200, 90, 150)), (0.75, (255, 150, 110)), (1, (255, 205, 140))],
    "nuit": [(0, (8, 10, 30)), (0.6, (24, 30, 70)), (1, (55, 50, 95))],
    "jour": [(0, (150, 190, 235)), (0.6, (215, 225, 240)), (1, (250, 225, 200))],
}
EAU = {"soir": ((120, 70, 130), (240, 140, 120)), "nuit": ((14, 20, 50), (40, 50, 100)),
       "jour": ((90, 140, 180), (190, 210, 225))}


# ---------------------------------------------------------------------- décor sur mesure
class Pont(Decor):
    """Le vieux pont de pierre vu dans l'axe : tablier pavé qui file vers l'horizon, parapets de pierre,
    lanternes, rivière des deux côtés, ville lointaine. heure : soir (coucher de soleil rose),
    nuit (lune, lanternes) ou jour (matin d'automne, arbres orange)."""

    def __init__(self, heure="soir", seed=211):
        super().__init__(heure, seed)
        self.light = {"soir": (255, 190, 160), "nuit": (190, 190, 255), "jour": (255, 240, 220)}[heure]

    def edge(self, side, y):
        """x du bord du tablier à la hauteur y (side -1 gauche, 1 droite)."""
        t = (y - HORIZON) / (BH - HORIZON)
        return VPX + side * (30 + t * (BW / 2 + 380))

    def build(self):
        a = self.a
        h = self.heure
        a[:, :] = grad_v(BW, BH, SKY[h])
        r = rng(self.seed)
        if h == "nuit":
            for _ in range(170):
                add_glow(a, r.uniform(0, BW), r.uniform(0, HORIZON * 0.85), r.uniform(3, 7), (255, 255, 255), 0.9)
            add_glow(a, BW * 0.27, 430, 110, (255, 255, 230), 1.6)
        elif h == "soir":
            add_glow(a, VPX + 40, HORIZON - 60, 620, (255, 170, 110), 1.0)
            add_glow(a, VPX + 40, HORIZON - 70, 150, (255, 235, 180), 1.6)
        else:
            add_glow(a, BW * 0.75, 380, 260, (255, 250, 230), 0.9)
        d = self.canvas()
        # ville lointaine
        haze = mix(SKY[h][-1][1], (110, 90, 140), 0.4)
        x = 0
        while x < BW:
            w = r.randint(50, 120)
            hg = r.randint(80, 300)
            d.rectangle([x, HORIZON - hg, x + w, HORIZON + 10], fill=rgba(haze))
            if h != "jour" and r.random() < 0.6:
                d.rectangle([x + 14, HORIZON - hg + 30, x + 26, HORIZON - hg + 44], fill=rgba((255, 220, 150)))
            x += w + r.randint(0, 30)
        if h == "jour":
            for _ in range(16):
                tx = r.uniform(0, BW)
                if abs(tx - VPX) < 120:
                    continue
                tr = r.uniform(40, 80)
                d.ellipse([tx - tr, HORIZON - tr * 1.6, tx + tr, HORIZON + 10],
                          fill=rgba(((240, 140, 60), (230, 100, 50), (250, 190, 80))[r.randint(0, 2)]))
        # rivière
        top, bot = EAU[h]
        self.flush()
        a = self.a
        a[HORIZON:, :] = grad_v(BW, BH - HORIZON, [(0, bot), (1, top)])
        d = self.canvas()
        y, step = HORIZON + 8, 10
        while y < BH:
            for _ in range(int(6 + (y - HORIZON) / 120)):
                xx = r.uniform(0, BW)
                ln = r.uniform(20, 90) * (1 + (y - HORIZON) / 500)
                d.line([xx, y, xx + ln, y], fill=rgba(mix(bot, (255, 255, 255), 0.35)), width=3)
            step *= 1.18
            y += step
        self.flush()
        if h == "soir":
            for k in range(14):
                yy = HORIZON + 20 + k * 60
                add_glow(self.a, VPX + 40 + r.uniform(-30, 30), yy, 60 + k * 6, (255, 200, 140), 0.5)
        if h == "nuit":
            for k in range(10):
                add_glow(self.a, BW * 0.27 + r.uniform(-20, 20), HORIZON + 40 + k * 70, 40, (220, 220, 255), 0.35)
        d = self.canvas()
        # tablier pavé
        deck = shade((175, 140, 120), {"soir": -0.05, "nuit": -0.5, "jour": 0.05}[h])
        pts = [(self.edge(-1, HORIZON), HORIZON), (self.edge(1, HORIZON), HORIZON),
               (self.edge(1, BH), BH), (self.edge(-1, BH), BH)]
        d.polygon(pts, fill=rgba(deck))
        joint = shade(deck, -0.18)
        for k in range(-9, 10):
            d.line([VPX + k * 6, HORIZON, VPX + k * 130, BH], fill=rgba(joint), width=3)
        y, step = HORIZON + 4, 6
        while y < BH:
            d.line([self.edge(-1, y), y, self.edge(1, y), y], fill=rgba(joint), width=3)
            step *= 1.22
            y += step
        # parapets de pierre
        stone = shade((205, 170, 140), {"soir": -0.08, "nuit": -0.5, "jour": 0.0}[h])
        for side in (-1, 1):
            def top_y(y):
                return y - 300 * (y - HORIZON) / (NEAR_Y - HORIZON)
            poly = [(self.edge(side, HORIZON), HORIZON), (self.edge(side, BH), BH),
                    (self.edge(side, BH) + side * 60, top_y(BH)), (self.edge(side, HORIZON), HORIZON - 1)]
            d.polygon(poly, fill=rgba(stone))
            # dessus du parapet (couvertine claire)
            d.line([(self.edge(side, HORIZON), HORIZON), (self.edge(side, BH) + side * 60, top_y(BH))],
                   fill=rgba(shade(stone, 0.25)), width=26)
            # joints de pierre
            for k in range(1, 14):
                yy = HORIZON + (BH - HORIZON) * (k / 14) ** 1.6
                d.line([(self.edge(side, yy), yy), (self.edge(side, yy) + side * 60 * (yy - HORIZON) / (BH - HORIZON),
                                                     top_y(yy))], fill=rgba(shade(stone, -0.22)), width=4)
        self.flush()
        # lanternes le long des parapets
        lamp = (255, 210, 130) if h != "jour" else (250, 240, 210)
        for k in (0.98, 0.7, 0.52, 0.4, 0.31):
            for side in (-1, 1):
                yy = HORIZON + (BH - HORIZON) * k ** 1.6
                s = (yy - HORIZON) / (NEAR_Y - HORIZON)
                xx = self.edge(side, yy) + side * 30 * s
                self.lamp_post(xx, yy - 300 * s, s * 0.9, lamp)
        if h != "jour":
            multiply_light(self.a, VPX, HORIZON + 300, 1600, self.light, 0.2)
        else:
            multiply_light(self.a, VPX, HORIZON, 1700, self.light, 0.12)


# ---------------------------------------------------------------------- objets dessinés
def reveil(apparait=0.05, y=0.16):
    """Un gros réveil rouge qui sonne et tremble en haut de l'écran, avec des ondes."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.25))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2 + math.sin(t * 55) * 10 * k, H * y
        R = 150 * k
        for g in range(3):
            rr = R * (1.3 + ((t * 2 + g / 3) % 1) * 0.9)
            al = int(200 * (1 - ((t * 2 + g / 3) % 1)))
            dr.arc([cx - rr, cy - rr, cx + rr, cy + rr], 200, 340, fill=(255, 230, 120, al), width=12)
        for sd in (-1, 1):
            bx = cx + sd * R * 0.72
            dr.ellipse([bx - R * 0.42, cy - R * 1.25, bx + R * 0.42, cy - R * 0.45], fill=(255, 205, 70, 255),
                       outline=(40, 20, 30, 255), width=7)
        dr.line([cx - R * 0.6, cy + R * 0.8, cx - R * 0.85, cy + R * 1.15], fill=(40, 20, 30, 255), width=14)
        dr.line([cx + R * 0.6, cy + R * 0.8, cx + R * 0.85, cy + R * 1.15], fill=(40, 20, 30, 255), width=14)
        dr.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(235, 60, 60, 255), outline=(40, 20, 30, 255), width=9)
        dr.ellipse([cx - R * 0.8, cy - R * 0.8, cx + R * 0.8, cy + R * 0.8], fill=(255, 250, 240, 255))
        for i in range(12):
            an = i / 12 * math.tau
            dr.ellipse([cx + math.cos(an) * R * 0.66 - 6, cy + math.sin(an) * R * 0.66 - 6,
                        cx + math.cos(an) * R * 0.66 + 6, cy + math.sin(an) * R * 0.66 + 6], fill=(40, 20, 30, 255))
        an = -math.pi / 2 + t * 6
        dr.line([cx, cy, cx + math.cos(an) * R * 0.6, cy + math.sin(an) * R * 0.6], fill=(220, 40, 40, 255), width=8)
        dr.line([cx, cy, cx, cy - R * 0.4], fill=(40, 20, 30, 255), width=12)
        dr.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(40, 20, 30, 255))
    return dessin


def ecrin(apparait=0.1):
    """L'écrin ouvert avec la bague, qui brille."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.3))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.17
        s = k
        pulse = 0.5 + 0.5 * math.sin(t * 5)
        for g in range(5, 0, -1):
            rr = 160 * s * (1 + g * 0.15)
            dr.ellipse([cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8], fill=(255, 220, 150, int(14 + 8 * pulse)))
        # couvercle ouvert
        dr.rounded_rectangle([cx - 150 * s, cy - 190 * s, cx + 150 * s, cy - 40 * s], radius=int(30 * s + 1),
                             fill=(150, 30, 60, 255), outline=(40, 10, 20, 255), width=7)
        dr.rounded_rectangle([cx - 128 * s, cy - 170 * s, cx + 128 * s, cy - 60 * s], radius=int(22 * s + 1),
                             fill=(250, 235, 230, 255))
        # boîte
        dr.rounded_rectangle([cx - 160 * s, cy - 40 * s, cx + 160 * s, cy + 110 * s], radius=int(30 * s + 1),
                             fill=(170, 40, 70, 255), outline=(40, 10, 20, 255), width=7)
        dr.rounded_rectangle([cx - 120 * s, cy - 30 * s, cx + 120 * s, cy + 30 * s], radius=int(20 * s + 1),
                             fill=(90, 20, 40, 255))
        # bague
        dr.ellipse([cx - 55 * s, cy - 95 * s, cx + 55 * s, cy + 15 * s], outline=(250, 200, 70, 255), width=int(14 * s + 1))
        dr.polygon([(cx, cy - 150 * s), (cx + 30 * s, cy - 115 * s), (cx, cy - 88 * s), (cx - 30 * s, cy - 115 * s)],
                   fill=(200, 245, 255, 255), outline=(255, 255, 255, 255))
        for i in range(4):
            an = i * math.pi / 2 + t * 2
            ln = 40 + 20 * pulse
            dr.line([cx + math.cos(an) * 30, cy - 120 * s + math.sin(an) * 30,
                     cx + math.cos(an) * (30 + ln), cy - 120 * s + math.sin(an) * (30 + ln)],
                    fill=(255, 255, 255, 200), width=5)
    return dessin


def livret(surligne=False, apparait=0.05):
    """Le vieux livret des alarmes, ouvert ; la dernière ligne peut être surlignée."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.3))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.19
        w, h = 400 * k, 250 * k
        dr.rounded_rectangle([cx - w - 16, cy - h - 10, cx + w + 16, cy + h + 22], radius=24, fill=(120, 60, 50, 255))
        dr.rectangle([cx - w, cy - h, cx - 6, cy + h], fill=(250, 240, 215, 255), outline=(150, 120, 90, 255), width=4)
        dr.rectangle([cx + 6, cy - h, cx + w, cy + h], fill=(250, 240, 215, 255), outline=(150, 120, 90, 255), width=4)
        if k < 0.9:
            return
        lay = text_layer("L'ALARME", 54, fill=(120, 60, 50), stroke=(250, 240, 215), sw=0, shadow=False)
        paste_c(img, lay, cx - w / 2, cy - h + 50)
        for i in range(5):
            yy = cy - h + 110 + i * 42
            dr.line([cx - w + 40, yy, cx - 40, yy], fill=(170, 150, 130, 255), width=8)
            dr.line([cx + 40, yy - 60, cx + w - 40, yy - 60], fill=(170, 150, 130, 255), width=8)
        dr.line([cx + 40, cy + h - 160, cx + w - 120, cy + h - 160], fill=(170, 150, 130, 255), width=8)
        if surligne:
            kk = clamp((t - apparait - 0.35) / 0.5)
            dr.rectangle([cx + 26, cy + h - 120, cx + 26 + (w - 46) * kk, cy + h - 30], fill=(255, 225, 60, 200))
        small = text_layer("elle se tait quand", 34, fill=(60, 40, 40), stroke=(250, 240, 215), sw=0, shadow=False)
        small2 = text_layer("l'erreur est commise", 34, fill=(60, 40, 40), stroke=(250, 240, 215), sw=0, shadow=False)
        paste_c(img, small, cx + w / 2, cy + h - 98)
        paste_c(img, small2, cx + w / 2, cy + h - 54)
    return dessin


def flammes(apparait=0.0):
    """Des flammes qui dansent en haut de l'écran (la boulangerie qui brûle)."""

    def dessin(img, t, ctx):
        k = clamp((t - apparait) / 0.3)
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        base = H * 0.33
        for i in range(9):
            fx = W * (0.08 + i * 0.105)
            hh = (180 + 80 * math.sin(t * 7 + i * 1.7)) * k
            ww = 70 + 15 * math.sin(t * 5 + i)
            for col, f in (((255, 90, 40, 230), 1.0), ((255, 170, 50, 240), 0.7), ((255, 240, 150, 250), 0.4)):
                dr.polygon([(fx - ww * f, base), (fx + ww * f, base),
                            (fx + 10 * math.sin(t * 9 + i), base - hh * f)], fill=col)
    return dessin


# ---------------------------------------------------------------------- décors
DECORS = {
    "ville": Rue(heure="jour", couleurs=((150, 215, 200), (255, 170, 150), (200, 180, 235), (250, 225, 150)),
                 sol=(140, 130, 140), seed=212),
    "feu": Rue(heure="nuit", couleurs=((120, 80, 90), (90, 70, 110), (140, 90, 70), (80, 90, 120)),
               sol=(70, 60, 70), seed=213, pluie_sol=True),
    "alarme": Projecteur(couleur=(255, 100, 90), fond=(70, 12, 24)),
    "pont_soir": Pont("soir"),
    "pont_nuit": Pont("nuit", seed=214),
    "pont_matin": Pont("jour", seed=215),
    "ecrin": Projecteur(couleur=(255, 220, 160), fond=(50, 30, 60)),
    "maison": Interieur(mur=(140, 155, 185), sol=(105, 78, 72), plafond=(200, 200, 215), motif_sol="parquet",
                        heure="soir", lampe_plafond=False, seed=216,
                        objets=[("fenetre", 0.25), ("horloge", 0.55), ("etagere", 0.82),
                                ("canape", 0.3, 0.72, (200, 150, 80)), ("lampe", 0.08, 0.6, (255, 200, 130)),
                                ("tapis", 0.5, 0.35, (120, 80, 140))]),
    "livret": Projecteur(couleur=(250, 235, 200), fond=(30, 44, 56)),
    "question": Projecteur(couleur=(255, 130, 110), fond=(50, 18, 40)),
}

# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, une *alarme* sonne dans ta tête.", "alarme", cam="recul", trans="noir", sfx="ding",
         fx=["tremble"], dessin=reveil(0.05, 0.24), cible="victor",
         acteurs=[A("victor", 0.5, 0.45, pose="mains_tete", face="choc", regard=(0, -0.7))]),
    Plan("Dix secondes avant la plus grosse *erreur* de ta vie.", "ville", cam="plongee_lente", trans="flash", sfx="tic",
         compteur=(10, 0, " SECONDES"), couleur_texte=ROUGE,
         acteurs=[A("passante", 0.3, 0.4, pose="choc", face="peur", look=1),
                  A("passant", 0.7, 0.45, pose="mains_tete", face="inquiet", look=-1)]),
    Plan("Ceux qui l'ignorent finissent toujours *ruinés*.", "feu", cam="large", trans="whip", sfx="boum",
         fx=["rouge", "tremble"], dessin=flammes(0.0), cible="boulanger",
         acteurs=[A("boulanger", 0.5, 0.45, pose="genoux", face="pleure", look=1)]),
    Plan("Alors ici, tout le monde *obéit*. Sans réfléchir.", "ville", cam="travelling", trans="coupe",
         sfx="whoosh",
         acteurs=[A("passante", 0.25, 0.4, pose="recule", face="peur", look=-1),
                  A("passant", 0.55, 0.5, pose="court", court=True, vers=(0.85, 0.5), face="peur", look=1),
                  A("victor", 0.4, 0.25, pose="attente", face="mefiant", look=1)]),
    Plan("Victor, vingt ans, n'a jamais désobéi. *Jamais*.", "ville", cam="gros", trans="coupe", sfx="pop",
         cible="victor",
         acteurs=[A("victor", 0.45, 0.25, pose="bras_croises", face="fier", look=1)]),
    # --- le pont
    Plan("Ce soir, sur le vieux pont, il attend *Lina*.", "pont_soir", cam="recul", trans="noir", sfx="whoosh",
         fx=["poussiere"], cible="victor",
         acteurs=[A("victor", 0.4, 0.3, pose="attente", face="content", look=1),
                  A("lina", 0.75, 0.75, marche=True, vers=(0.6, 0.35), face="heureux", look=-1)]),
    Plan("Dans sa poche, une bague. Son cœur *cogne*.", "ecrin", cam="large", trans="zoom", sfx="battement",
         dessin=ecrin(0.08), cible="victor",
         acteurs=[A("victor", 0.5, 0.6, pose="tend", face="gene", regard=(0, -0.6))]),
    Plan("Il pose un genou à terre devant elle.", "pont_soir", cam="travelling", trans="coupe", sfx="ding",
         fx=["coeurs"], cible="lina",
         acteurs=[A("victor", 0.38, 0.32, pose="debout>genoux", a=0.4, face="heureux", look=1),
                  A("lina", 0.64, 0.35, pose="debout>mains_tete", a=0.5, face="choc>emerveille", look=-1)]),
    Plan("Et soudain, l'alarme *sonne*.", "alarme", cam="reaction", trans="flash", sfx="glitch",
         fx=["clignote", "tremble"], dessin=reveil(0.02), cible="victor",
         acteurs=[A("victor", 0.5, 0.45, pose="genoux>mains_tete", a=0.3, face="horreur", tremble=0.4)]),
    Plan("Dix. Neuf. Il comprend : l'erreur, c'est *elle*.", "pont_soir", cam="gros", trans="coupe",
         sfx="tic", fx=["rouge"], cible="victor",
         acteurs=[A("victor", 0.4, 0.3, pose="genoux", face="peur", look=1, tremble=0.3,
                    etiquette="9", couleur_etiquette=ROUGE),
                  A("lina", 0.64, 0.35, pose="tend", face="inquiet", look=-1)]),
    Plan("Il se relève et s'enfuit, sans un *mot*.", "pont_soir", cam="large", trans="whip", sfx="whoosh",
         acteurs=[A("victor", 0.42, 0.3, pose="court", court=True, vers=(0.05, 0.05), face="peur", look=-1),
                  A("lina", 0.64, 0.35, pose="tend>choc", a=0.4, face="choc", look=-1)]),
    Plan("Dès qu'il court, l'alarme se *tait*. Il se croit sauvé.", "ville", cam="zoom", trans="coupe",
         sfx="pop", cible="victor",
         acteurs=[A("victor", 0.45, 0.3, pose="debout", face="soulage", look=1)]),
    Plan("Lina, elle, reste seule sur le pont jusqu'à la *nuit*.", "pont_nuit", cam="plongee_lente",
         trans="noir", sfx="battement", fx=["pluie"], cible="lina",
         acteurs=[A("lina", 0.5, 0.4, pose="pleure", face="pleure", look=-1)]),
    # --- les années
    Plan("Les années passent. Lina épouse un *autre*.", "pont_matin", cam="moyen", trans="flash", sfx="ding",
         fx=["confettis", "sepia"], cible="lina",
         acteurs=[A("lina", 0.42, 0.4, pose="salue", face="content", look=1),
                  A("passant", 0.62, 0.42, pose="joie", face="heureux", look=-1)]),
    Plan("Victor vieillit seul, dans une maison trop *calme*.", "maison", cam="recul", trans="noir", sfx="tic",
         fx=["poussiere"], cible="victor_vieux",
         acteurs=[A("victor_vieux", 0.32, 0.62, pose="assis", face="triste", look=1)]),
    Plan("À soixante-dix ans, il relit le livret des *alarmes*.", "livret", cam="large", trans="zoom",
         sfx="whoosh", dessin=livret(False, 0.05), cible="victor_vieux",
         acteurs=[A("victor_vieux", 0.5, 0.4, pose="reflechit", face="neutre", regard=(0, -0.6))]),
    Plan("Tout en bas, une ligne qu'il n'avait jamais *lue*.", "livret", cam="gros", trans="coupe",
         sfx="battement", dessin=livret(True, 0.0), cible="victor_vieux",
         acteurs=[A("victor_vieux", 0.5, 0.4, pose="debout", face="mefiant>choc", a=0.6, regard=(0, -0.6))]),
    # --- le retournement
    Plan("L'alarme se tait quand l'erreur est *commise*.", "maison", cam="reaction", trans="flash", sfx="boum",
         fx=["tremble"], texte_ecran="COMMISE", couleur_texte=ROUGE, cible="victor_vieux",
         acteurs=[A("victor_vieux", 0.5, 0.35, pose="choc", face="horreur", look=-1)]),
    Plan("Ce soir-là, elle s'est tue au moment où il est *parti*.", "pont_soir", cam="travelling",
         trans="whip", sfx="glitch", fx=["noir_blanc"],
         acteurs=[A("victor", 0.35, 0.3, pose="court", court=True, vers=(0.1, 0.15), face="peur", look=-1),
                  A("lina", 0.64, 0.35, pose="tend", face="pleure", look=-1)]),
    Plan("L'erreur, ce n'était pas de demander. C'était de *fuir*.", "maison", cam="tres_gros", trans="coupe",
         sfx="boum", fx=["clignote"], cible="victor_vieux",
         acteurs=[A("victor_vieux", 0.5, 0.35, pose="mains_tete", face="pleure", look=1, tremble=0.3)]),
    Plan("Cinquante ans de solitude, pour neuf *secondes*.", "maison", cam="large", trans="coupe", sfx="tic",
         compteur=(0, 50, " ANS"), couleur_texte=OR, cible="victor_vieux",
         acteurs=[A("victor_vieux", 0.4, 0.4, pose="effondre", face="vide", look=1)]),
    # --- la dernière chance
    Plan("Un matin, sur le pont, une vieille dame passe. *Lina*.", "pont_matin", cam="recul", trans="noir",
         sfx="whoosh", fx=["poussiere"], cible="lina_vieille",
         acteurs=[A("victor_vieux", 0.35, 0.3, pose="attente", face="choc", look=1),
                  A("lina_vieille", 0.72, 0.6, marche=True, vers=(0.6, 0.4), face="triste", look=-1)]),
    Plan("Et dans la tête de Victor, l'alarme *sonne*.", "pont_matin", cam="reaction", trans="flash",
         sfx="glitch", fx=["rouge", "tremble"], dessin=reveil(0.05, 0.13), cible="victor_vieux",
         acteurs=[A("victor_vieux", 0.38, 0.3, pose="peur", face="peur", look=1, tremble=0.3),
                  A("lina_vieille", 0.62, 0.38, pose="debout", face="inquiet", look=-1)]),
    Plan("Cette fois, il ne part pas. Il pose un *genou*.", "pont_matin", cam="moyen", trans="coupe",
         sfx="ding", fx=["lumiere"], cible="lina_vieille",
         acteurs=[A("victor_vieux", 0.38, 0.3, pose="debout>genoux", a=0.45, face="determine", look=1),
                  A("lina_vieille", 0.62, 0.35, pose="debout>mains_tete", a=0.6, face="choc>emerveille",
                    look=-1)]),
    Plan("Et toi, tu partirais, ou tu *resterais* ?", "question", cam="gros", trans="noir", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR, cible="victor_vieux",
         acteurs=[A("victor_vieux", 0.5, 0.35, pose="attente", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #21 : L'Alarme",
    "file": "DansCeMonde-021-LAlarme.mp4",
    "voice": "Orus",
    "musique": "tension",
    "tiktok_title": "Dans ce monde, une alarme te prévient ⏰",
    "caption": ("Dans ce monde, une alarme sonne dans ta tête dix secondes avant la plus grosse erreur de ta vie. "
                "Victor l'a toujours écoutée… même le soir où il allait demander Lina en mariage. "
                "Et toi, tu partirais ou tu resterais ? 👀 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
