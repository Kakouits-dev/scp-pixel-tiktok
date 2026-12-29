"""Dans ce monde... #19 : « L'Effacée ».
Règle : chaque 31 décembre à minuit, la ville vote pour effacer une personne ; le lendemain, plus personne
ne se souvient d'elle.
Gabin, douze ans, fait campagne contre la vieille Odette, « la folle du phare », qui parle toute seule et
met des assiettes pour personne. Le soir du vote, il monte au phare pour se moquer : neuf assiettes, neuf
prénoms, les effacés, qu'Odette est la seule à ne pas oublier. Sur la dernière : Clara, sept ans, sa grande
sœur, effacée il y a cinq ans, et le premier à voter contre elle, c'était lui, pour un jouet cassé.
Il court changer son vote : trop tard, l'horloge affiche ODETTE. Au matin, la ville a oublié, sauf Gabin,
qui a le carnet. Ce soir, c'est lui qui met dix assiettes au phare, et c'est lui qu'on appelle le fou.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Rue, Exterieur, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, rgba, shade, mix, rng, clamp, back_out, ease, grad_v, add_glow,
                  multiply_light, text_layer, paste_c, toward_vp, lerp, place)
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (255, 96, 96)
GLACE = (170, 220, 255)
ROSE = (255, 160, 200)

# ---------------------------------------------------------------------- personnages
CAST = {
    "gabin": Perso("Gabin", cheveux="meche", couleur_cheveux=(200, 120, 50), accessoire="echarpe",
                   couleur_acc=(60, 170, 120), chapeau="bonnet", couleur_chapeau=(230, 60, 70), taille=0.82),
    "odette": Perso("Odette", cheveux="chignon", couleur_cheveux=(235, 235, 245), lunettes=True,
                    accessoire="cape", couleur_acc=(130, 80, 170), taille=0.88),
    "clara": Perso("Clara", cheveux="queue", couleur_cheveux=(200, 120, 50), accessoire="noeud",
                   couleur_acc=(255, 120, 170), taille=0.72),
    "maire": Perso("Le maire", cheveux="chauve", accessoire="medaille", couleur_acc=(250, 200, 60),
                   chapeau="haut_de_forme", couleur_chapeau=(40, 36, 60)),
    "voisine": Perso("Voisine", cheveux="boucles", couleur_cheveux=(60, 40, 40), accessoire="echarpe",
                     couleur_acc=(250, 170, 60), chapeau="bonnet", couleur_chapeau=(80, 120, 220), taille=0.95),
}


# ---------------------------------------------------------------------- décors sur mesure
class PlaceHorloge(Decor):
    """La grande place enneigée la nuit du réveillon : tour de l'horloge en briques, cadran lumineux,
    guirlandes, toits enneigés, urne du vote."""

    def __init__(self, heure="nuit", seed=191):
        super().__init__(heure, seed)
        self.light = (200, 210, 255)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (16, 20, 60)), (0.35, (50, 50, 120)), (0.45, (110, 80, 140)),
                                   (1, (60, 50, 90))])
        r = rng(self.seed)
        for _ in range(140):
            add_glow(a, r.uniform(0, BW), r.uniform(0, HORIZON - 200), r.uniform(3, 7), (255, 255, 255), 0.9)
        d = self.canvas()
        # maisons des deux côtés, toits enneigés, fenêtres chaudes
        for side in (-1, 1):
            for k in range(4):
                x0 = VPX + side * (360 + k * 300) - 140
                h = 420 + r.uniform(-80, 160)
                col = [(180, 90, 90), (90, 120, 170), (200, 150, 90), (120, 90, 150)][(k + (side > 0)) % 4]
                d.rectangle([x0, HORIZON + 140 - h, x0 + 280, HORIZON + 160], fill=rgba(col))
                d.polygon([(x0 - 20, HORIZON + 140 - h), (x0 + 140, HORIZON + 20 - h - 120),
                           (x0 + 300, HORIZON + 140 - h)], fill=rgba((240, 244, 255)))
                for j in range(2):
                    for i in range(2):
                        wx = x0 + 50 + i * 120
                        wy = HORIZON + 160 - h + 70 + j * 150
                        if wy < HORIZON + 100:
                            d.rectangle([wx, wy, wx + 60, wy + 80], fill=rgba((255, 210, 130)))
        self.flush()
        # tour de l'horloge
        tx0, tx1 = VPX - 210, VPX + 210
        self.box(tx0, HORIZON - 980, tx1, HORIZON + 180, (170, 86, 70), k=0.03)
        d = self.canvas()
        for yy in range(int(HORIZON - 940), int(HORIZON + 170), 70):
            d.line([tx0, yy, tx1, yy], fill=rgba((140, 66, 56)), width=4)
        d.polygon([(tx0 - 50, HORIZON - 980), (VPX, HORIZON - 1300), (tx1 + 50, HORIZON - 980)],
                  fill=rgba((70, 60, 110)))
        d.polygon([(tx0 - 50, HORIZON - 980), (VPX, HORIZON - 1300), (VPX - 40, HORIZON - 1240),
                   (tx0 + 10, HORIZON - 990)], fill=rgba((240, 244, 255)))
        d.rectangle([VPX - 70, HORIZON + 0, VPX + 70, HORIZON + 180], fill=rgba((70, 40, 40)))
        self.flush()
        cy = HORIZON - 700
        self.glow(VPX, cy, 420, (255, 230, 160), 0.7)
        self.sphere(VPX, cy, 165, (255, 248, 225), gloss=0.35)
        d = self.canvas()
        d.ellipse([VPX - 165, cy - 165, VPX + 165, cy + 165], outline=rgba((90, 60, 50)), width=16)
        for i in range(12):
            ang = i / 12 * math.tau
            d.line([VPX + math.sin(ang) * 130, cy - math.cos(ang) * 130,
                    VPX + math.sin(ang) * 150, cy - math.cos(ang) * 150], fill=rgba((60, 40, 50)), width=8)
        d.line([VPX, cy, VPX - 6, cy - 120], fill=rgba((40, 30, 40)), width=14)
        d.line([VPX, cy, VPX + 8, cy - 85], fill=rgba((40, 30, 40)), width=18)
        self.glows.append((VPX, cy, 160, (255, 230, 160)))
        # guirlandes de la tour vers les maisons
        for side in (-1, 1):
            pts = [(lerp(VPX + side * 200, VPX + side * 900, i / 12),
                    HORIZON - 420 + 260 * (i / 12) + 80 * math.sin(i / 12 * math.pi)) for i in range(13)]
            d = self.canvas()
            d.line(pts, fill=rgba((40, 30, 50)), width=4)
            for i, (px, py) in enumerate(pts):
                c = [(255, 200, 90), (255, 110, 130), (140, 220, 255)][i % 3]
                d.ellipse([px - 11, py - 4, px + 11, py + 20], fill=rgba(c))
                self.glows.append((px, py + 8, 36, c))
        # sol enneigé
        self.flush()
        self.a[HORIZON + 160:] = grad_v(BW, BH - HORIZON - 160, [(0, (200, 210, 240)), (1, (235, 240, 255))])
        d = self.canvas()
        for k in range(26):
            x, y = r.uniform(0, BW), r.uniform(HORIZON + 200, BH)
            d.ellipse([x - 60, y - 8, x + 60, y + 8], fill=rgba((215, 222, 248)))
        # urne du vote devant la tour
        self.flush()
        fx, fy, s = place(0.5, 0.78)
        self.ground_shadow(fx, fy, 130 * s, 26 * s)
        self.box(fx - 110 * s, fy - 220 * s, fx + 110 * s, fy, (90, 70, 160), k=0.05)
        d = self.canvas()
        d.rectangle([fx - 60 * s, fy - 222 * s, fx + 60 * s, fy - 208 * s], fill=rgba((20, 16, 30)))
        for x in (BW * 0.12, BW * 0.88):
            self.lamp_post(x, BH - 520, 1.25, (255, 214, 150))
        self.flush()
        multiply_light(self.a, VPX, HORIZON - 400, 1700, self.light, 0.15)


class PhareNuit(Decor):
    """Le phare sur sa falaise enneigée, mer sombre, faisceau jaune qui balaie le ciel turquoise."""

    def __init__(self, heure="nuit", seed=192):
        super().__init__(heure, seed)
        self.light = (180, 230, 230)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (10, 30, 50)), (0.4, (30, 90, 110)), (0.5, (60, 130, 140)), (1, (20, 40, 60))])
        r = rng(self.seed)
        for _ in range(120):
            add_glow(a, r.uniform(0, BW), r.uniform(0, HORIZON - 300), r.uniform(3, 6), (230, 255, 255), 0.9)
        d = self.canvas()
        # mer
        d.rectangle([0, HORIZON - 30, BW, HORIZON + 300], fill=rgba((20, 60, 90)))
        for k in range(10):
            y = HORIZON - 20 + k * 30
            d.line([0, y, BW, y], fill=rgba((40, 100, 130)), width=3)
        # falaise enneigée
        d.polygon([(-100, HORIZON + 120), (BW * 0.55, HORIZON - 60), (BW + 100, HORIZON + 80), (BW + 100, BH),
                   (-100, BH)], fill=rgba((90, 100, 120)))
        self.flush()
        self.a[HORIZON + 260:] = grad_v(BW, BH - HORIZON - 260, [(0, (190, 210, 230)), (1, (230, 240, 250))])
        # le phare, rayé rouge et blanc
        cx = BW * 0.66
        base, top = HORIZON + 470, HORIZON - 380
        d = self.canvas()
        for i in range(8):
            y0 = lerp(top, base, i / 8)
            y1 = lerp(top, base, (i + 1) / 8)
            w0 = lerp(80, 150, i / 8)
            w1 = lerp(80, 150, (i + 1) / 8)
            col = (230, 70, 70) if i % 2 == 0 else (250, 246, 240)
            d.polygon([(cx - w0, y0), (cx + w0, y0), (cx + w1, y1), (cx - w1, y1)], fill=rgba(col))
        d.rectangle([cx - 110, top - 170, cx + 110, top], fill=rgba((50, 60, 70)))
        d.rectangle([cx - 85, top - 150, cx + 85, top - 20], fill=rgba((255, 236, 150)))
        d.polygon([(cx - 130, top - 170), (cx, top - 280), (cx + 130, top - 170)], fill=rgba((40, 40, 60)))
        d.rectangle([cx - 50, base - 170, cx + 50, base], fill=rgba((90, 60, 50)))
        d.rectangle([cx - 35, top + 260, cx + 15, top + 330], fill=rgba((255, 220, 140)))
        self.flush()

        def beam(dd):
            dd.polygon([(cx, top - 100), (-200, top - 500), (-200, top + 60)], fill=(255, 240, 170, 80))
        self.soft(beam, blur=30)
        self.glow(cx, top - 100, 420, (255, 236, 150), 0.9)
        self.glows.append((cx, top - 100, 160, (255, 236, 150)))
        self.flush()
        multiply_light(self.a, cx, HORIZON, 1600, self.light, 0.15)


class SallePhare(Interieur):
    """La salle ronde du phare : pierre bleu-vert, bougies, hublot sur la mer, longue table aux assiettes."""

    def o_hublot(self, x, *_):
        cx = self.wx(x)
        self.flush()
        d = self.canvas()
        d.ellipse([cx - 170, 560, cx + 170, 900], fill=rgba((20, 50, 90)))
        d.rectangle([cx - 150, 760, cx + 150, 830], fill=rgba((30, 80, 120)))
        d.ellipse([cx + 40, 610, cx + 90, 660], fill=rgba((250, 250, 220)))
        d.ellipse([cx - 170, 560, cx + 170, 900], outline=rgba((200, 160, 80)), width=24)

    def o_bougies(self, x, *_):
        cx = self.wx(x)
        d = self.canvas()
        for k, dx in enumerate((-60, 0, 60)):
            hh = 120 + k * 30
            d.rectangle([cx + dx - 14, 980 - hh, cx + dx + 14, 980], fill=rgba((250, 240, 220)))
            d.ellipse([cx + dx - 10, 980 - hh - 34, cx + dx + 10, 980 - hh - 4], fill=rgba((255, 200, 90)))
            self.glows.append((cx + dx, 980 - hh - 20, 50, (255, 200, 110)))
        d.rectangle([cx - 100, 980, cx + 100, 1000], fill=rgba((120, 90, 60)))
        self.glow(cx, 860, 300, (255, 190, 110), 0.55)

    def o_assiettes(self, x, depth=0.6, n=9, *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 560 * s, 70 * s)
        col = (130, 80, 60)
        d = self.canvas()
        for lx in (-480, 480):
            d.rectangle([fx + (lx - 14) * s, fy - 300 * s, fx + (lx + 14) * s, fy], fill=rgba(shade(col, -0.3)))
        self.box(fx - 520 * s, fy - 340 * s, fx + 520 * s, fy - 290 * s, col, k=0.08)
        d = self.canvas()
        d.rectangle([fx - 520 * s, fy - 346 * s, fx + 520 * s, fy - 330 * s], fill=rgba((250, 240, 230)))
        for i in range(n):
            px = fx + (-440 + i * 880 / (n - 1)) * s
            py = fy - 352 * s
            c = (255, 150, 190) if i == n - 1 else (240, 244, 250)
            d.ellipse([px - 44 * s, py - 13 * s, px + 44 * s, py + 13 * s], fill=rgba(shade(c, -0.15)))
            d.ellipse([px - 34 * s, py - 9 * s, px + 34 * s, py + 9 * s], fill=rgba(c))
            d.rectangle([px - 22 * s, py - 50 * s, px + 22 * s, py - 22 * s], fill=rgba((250, 230, 170)))


# ---------------------------------------------------------------------- objets dessinés
def affiche(apparait=0.1):
    """Les affiches de Gabin collées sur l'écran : « EFFACEZ ODETTE »."""

    def dessin(img, t, ctx):
        dr = ImageDraw.Draw(img, "RGBA")
        for j, (cx, cy, ang, dl) in enumerate(((W * 0.27, H * 0.2, -6, 0.0), (W * 0.73, H * 0.24, 5, 0.18))):
            k = back_out(clamp((t - apparait - dl) / 0.3))
            if k <= 0:
                continue
            w, h = 210 * k, 270 * k
            dr.rectangle([cx - w, cy - h, cx + w, cy + h], fill=(250, 244, 220, 255), outline=(60, 40, 40, 255),
                         width=6)
            dr.line([cx - w * 0.5, cy - h * 0.6, cx + w * 0.5, cy + h * 0.05], fill=(200, 30, 40, 255), width=14)
            dr.line([cx + w * 0.5, cy - h * 0.6, cx - w * 0.5, cy + h * 0.05], fill=(200, 30, 40, 255), width=14)
            if k > 0.9:
                lay = text_layer("EFFACEZ", 56, fill=(200, 30, 40), stroke=(250, 244, 220), sw=0, shadow=False,
                                 max_w=w * 1.8)
                paste_c(img, lay, cx, cy + h * 0.4)
                lay = text_layer("ODETTE", 66, fill=(40, 30, 40), stroke=(250, 244, 220), sw=0, shadow=False,
                                 max_w=w * 1.8)
                paste_c(img, lay, cx, cy + h * 0.72)
    return dessin


def carte(prenom, age, apparait=0.05, couleur=(255, 150, 190)):
    """Le petit carton posé sur l'assiette rose : « CLARA · 7 ANS »."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.35))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.2
        w, h = 360 * k, 170 * k
        dr.ellipse([cx - w * 1.25, cy + h * 0.2, cx + w * 1.25, cy + h * 1.5], fill=couleur + (255,),
                   outline=shade(couleur, -0.3) + (255,), width=10)
        dr.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], radius=18, fill=(252, 238, 190, 255),
                             outline=(150, 110, 60, 255), width=6)
        if k > 0.9:
            paste_c(img, text_layer(prenom, 110, fill=(180, 40, 90), stroke=(252, 238, 190), sw=0, shadow=False,
                                    max_w=w * 1.8), cx, cy - h * 0.25)
            paste_c(img, text_layer(age, 60, fill=(70, 50, 40), stroke=(252, 238, 190), sw=0, shadow=False,
                                    max_w=w * 1.8), cx, cy + h * 0.5)
    return dessin


def carnet(page=1, apparait=0.05):
    """Le carnet d'Odette : la liste des effacés (page 1), la dernière ligne (page 2)."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.35))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.19
        w, h = 400 * k, 270 * k
        dr.rounded_rectangle([cx - w - 16, cy - h - 16, cx + w + 16, cy + h + 16], radius=22,
                             fill=(120, 70, 150, 255))
        dr.rectangle([cx - w, cy - h, cx + w, cy + h], fill=(250, 244, 226, 255))
        for j in range(8):
            y = cy - h + 40 + j * (2 * h - 60) / 7
            dr.line([cx - w + 20, y, cx + w - 20, y], fill=(200, 210, 235, 255), width=3)
        if k < 0.9:
            return
        if page == 1:
            noms = ["LÉON", "MIRA", "PAUL", "SUZON", "ABEL", "NINA", "JULES", "ROSE", "CLARA"]
            for i, n in enumerate(noms):
                col = (180, 40, 90) if n == "CLARA" else (40, 40, 60)
                x = cx - w * 0.5 + (i % 2) * w
                y = cy - h * 0.72 + (i // 2) * h * 0.36
                if i == 8:
                    x = cx
                paste_c(img, text_layer(n, 52, fill=col, stroke=(250, 244, 226), sw=0, shadow=False), x, y)
        else:
            paste_c(img, text_layer("ODETTE", 96, fill=(120, 70, 150), stroke=(250, 244, 226), sw=0,
                                    shadow=False, max_w=w * 1.7), cx, cy - h * 0.35)
            paste_c(img, text_layer("NE M'OUBLIE PAS", 64, fill=(200, 40, 60), stroke=(250, 244, 226), sw=0,
                                    shadow=False, max_w=w * 1.8), cx, cy + h * 0.35)
    return dessin


# ---------------------------------------------------------------------- décors
DECORS = {
    "place": PlaceHorloge(),
    "rue": Rue(heure="soir", couleurs=((150, 190, 230), (240, 170, 190), (190, 220, 170), (250, 210, 150)),
               sol=(200, 206, 226), seed=193),
    "phare": PhareNuit(),
    "salle": SallePhare(mur=(70, 120, 130), sol=(150, 100, 70), plafond=(60, 90, 100), motif_sol="parquet",
                        heure="nuit", lampe_plafond=False, seed=194,
                        objets=[("hublot", 0.5), ("bougies", 0.12), ("bougies", 0.88),
                                ("tableau", 0.3, (120, 90, 160)), ("tableau", 0.7, (200, 120, 90)),
                                ("assiettes", 0.5, 0.62, 9), ("tapis", 0.5, 0.25, (150, 60, 90))]),
    "souvenir": Exterieur("campagne", heure="jour", herbe=(160, 200, 110), seed=195, arbres=4, chemin=True),
    "carnet": Projecteur(couleur=(200, 170, 255), fond=(40, 24, 70)),
    "carte": Projecteur(couleur=(255, 170, 200), fond=(60, 20, 50)),
    "question": Projecteur(couleur=(170, 220, 255), fond=(20, 30, 60)),
}

# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, chaque 31 décembre à *minuit*,", "place", cam="recul", trans="noir", sfx="tic",
         fx=["neige"], cible="maire", texte_ecran="23:59", couleur_texte=GLACE,
         acteurs=[A("maire", 0.5, 0.5, pose="triomphe", face="fier", look=1),
                  A("voisine", 0.2, 0.25, pose="joie", face="content", look=1),
                  A("gabin", 0.82, 0.2, pose="debout", face="content", look=-1)]),
    Plan("la ville vote pour *effacer* une personne.", "place", cam="gros", trans="flash", sfx="boum",
         fx=["neige", "tremble"], cible="maire", texte_ecran="EFFACÉE", couleur_texte=ROUGE,
         acteurs=[A("maire", 0.5, 0.4, pose="montre", face="malicieux", look=1, parle=True)]),
    Plan("Le lendemain, plus personne ne se *souvient* d'elle.", "rue", cam="large", trans="whip",
         sfx="whoosh", fx=["neige"],
         acteurs=[A("voisine", 0.3, 0.3, pose="debout", face="vide", look=1),
                  A("odette", 0.65, 0.35, pose="tend", face="triste", look=-1, opacite="1>0.15")]),
    # --- Gabin et sa cible
    Plan("Cette année, Gabin, douze ans, a choisi sa *cible*.", "rue", cam="moyen", trans="coupe", sfx="pop",
         fx=["neige"], cible="gabin",
         acteurs=[A("gabin", 0.45, 0.25, pose="bras_croises", face="malicieux", look=1)]),
    Plan("La vieille Odette. La folle du *phare*.", "phare", cam="large", trans="whip", sfx="whoosh",
         fx=["neige"], cible="odette",
         acteurs=[A("odette", 0.25, 0.25, pose="attente", face="neutre", look=1)]),
    Plan("Elle parle toute seule et met des *assiettes* pour personne.", "salle", cam="travelling",
         trans="flash", sfx="tic", cible="odette",
         acteurs=[A("odette", 0.25, 0.45, pose="donne", face="content", look=1, parle=True)]),
    Plan("Sur tous les murs, Gabin colle ses *affiches*.", "rue", cam="plongee_lente", trans="whip",
         sfx="pop", fx=["neige"], dessin=affiche(0.08), cible="gabin",
         acteurs=[A("gabin", 0.5, 0.3, pose="tend", face="malicieux", look=1)]),
    Plan("Toute la ville *rit*. Odette a déjà perdu.", "place", cam="large", trans="coupe", sfx="ding",
         fx=["neige", "confettis"],
         acteurs=[A("voisine", 0.22, 0.3, pose="joie", face="rire", look=1),
                  A("maire", 0.5, 0.45, pose="montre", face="rire", look=1),
                  A("gabin", 0.78, 0.25, pose="triomphe", face="fier", look=-1, saut=True)]),
    # --- le phare
    Plan("Le soir du vote, il monte au phare pour se *moquer*.", "phare", cam="travelling", trans="noir",
         sfx="whoosh", fx=["neige"], cible="gabin",
         acteurs=[A("gabin", 0.15, 0.2, marche=True, vers=(0.45, 0.3), face="malicieux", look=1)]),
    Plan("Sur la table, neuf assiettes. Neuf *prénoms*.", "salle", cam="large", trans="coupe", sfx="tic",
         acteurs=[A("gabin", 0.15, 0.2, pose="reflechit", face="mefiant", look=1)]),
    Plan("Odette murmure : ce sont les *effacés*.", "salle", cam="gros", sfx="battement", cible="odette",
         acteurs=[A("odette", 0.6, 0.3, pose="attente", face="triste", look=-1, parle=True)]),
    Plan("Chaque soir, je lis leurs noms. Moi seule m'en *souviens*.", "carnet", cam="recul", trans="zoom",
         sfx="whoosh", dessin=carnet(1, 0.05), cible="odette",
         acteurs=[A("odette", 0.5, 0.45, pose="attente", face="soulage", look=1, aura=(200, 170, 255))]),
    # --- la dernière assiette
    Plan("Gabin ricane. Puis il voit la dernière *assiette*.", "salle", cam="reaction", trans="flash",
         sfx="battement", cible="gabin",
         acteurs=[A("gabin", 0.4, 0.25, pose="bras_croises>debout", a=0.45, face="rire>choc", look=1)]),
    Plan("Un prénom : *Clara*. Sept ans.", "carte", cam="tres_gros", trans="zoom", sfx="ding",
         dessin=carte("CLARA", "7 ANS", 0.05), cible="gabin",
         acteurs=[A("gabin", 0.5, 0.45, pose="debout", face="choc", regard=(0, -0.6))]),
    Plan("C'est ta grande *sœur*, dit Odette.", "salle", cam="travelling", trans="coupe", sfx="boum",
         fx=["tremble"], cible="odette",
         acteurs=[A("odette", 0.62, 0.3, pose="tend", face="triste", look=-1, parle=True),
                  A("gabin", 0.32, 0.25, pose="recule", face="horreur", look=1)]),
    Plan("Effacée il y a cinq ans. Par le *vote*.", "souvenir", cam="moyen", trans="flash", sfx="whoosh",
         fx=["sepia", "lumiere"],
         acteurs=[A("clara", 0.4, 0.3, pose="joie", face="heureux", look=1),
                  A("gabin", 0.6, 0.3, pose="debout", face="content", look=-1, taille=0.85)]),
    Plan("Et le premier à voter contre elle, c'était *toi*.", "souvenir", cam="gros", sfx="boum",
         fx=["sepia", "rouge"], cible="gabin",
         acteurs=[A("gabin", 0.5, 0.3, pose="montre", face="colere", look=-1, taille=0.85, parle=True)]),
    Plan("Pour un simple jouet *cassé*.", "salle", cam="tres_gros", trans="flash", sfx="glitch",
         fx=["clignote"], cible="gabin",
         acteurs=[A("gabin", 0.45, 0.25, pose="mains_tete", face="pleure", look=1, tremble=0.4)]),
    # --- minuit
    Plan("Odette lui tend son *carnet*. Gabin court vers la place.", "phare", cam="moyen", trans="whip",
         sfx="whoosh", fx=["neige"], cible="gabin",
         acteurs=[A("odette", 0.62, 0.35, pose="donne", face="soulage", look=-1),
                  A("gabin", 0.45, 0.25, court=True, vers=(0.05, 0.2), face="determine", look=-1)]),
    Plan("Il veut changer son vote. Minuit *sonne*.", "place", cam="plongee_lente", trans="coupe",
         sfx="boum", fx=["neige", "tremble"], cible="gabin", compteur=(10, 0, ""), couleur_texte=GLACE,
         acteurs=[A("gabin", 0.3, 0.3, court=True, vers=(0.45, 0.4), face="peur", look=1)]),
    Plan("Sur l'horloge, un seul nom : *Odette*.", "place", cam="reaction", trans="flash", sfx="glitch",
         fx=["neige", "clignote"], cible="gabin", texte_ecran="ODETTE", couleur_texte=ROUGE,
         acteurs=[A("gabin", 0.45, 0.35, pose="debout>effondre", a=0.4, face="choc>horreur", look=1)]),
    # --- le retournement
    Plan("Au matin, toute la ville a *oublié*. Sauf Gabin.", "rue", cam="travelling", trans="noir",
         sfx="tic", fx=["neige"], cible="gabin",
         acteurs=[A("voisine", 0.25, 0.4, pose="debout", face="content", look=1),
                  A("gabin", 0.7, 0.25, pose="attente", face="triste", look=-1)]),
    Plan("Dernière page du carnet : ne m'oublie *pas*.", "carnet", cam="zoom", trans="flash", sfx="battement",
         dessin=carnet(2, 0.05), cible="gabin",
         acteurs=[A("gabin", 0.5, 0.45, pose="attente", face="pleure", look=1)]),
    Plan("Ce soir, Gabin met dix assiettes. Et c'est lui, le *fou*.", "salle", cam="recul", trans="coupe",
         sfx="ding", cible="gabin",
         acteurs=[A("gabin", 0.5, 0.35, pose="donne", face="determine", look=1, parle=True,
                    etiquette="LE FOU", couleur_etiquette=ROUGE)]),
    Plan("Et toi, qui as-tu déjà *oublié* ?", "question", cam="gros", trans="noir", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR, cible="gabin",
         acteurs=[A("gabin", 0.5, 0.35, pose="attente", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #19 : L'Effacée",
    "file": "DansCeMonde-019-LEffacee.mp4",
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, la ville vote pour t'effacer 🕛",
    "caption": ("Dans ce monde, chaque 31 décembre à minuit, la ville vote pour effacer une personne de toutes "
                "les mémoires. Gabin fait campagne contre la vieille folle du phare… "
                "Et toi, qui as-tu déjà oublié ? 👀 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
