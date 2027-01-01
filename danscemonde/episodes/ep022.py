"""Dans ce monde... #22 : « Le Battement ».
Règle : les cœurs de deux vrais amoureux battent ensemble ; quand l'un s'arrête, l'autre s'arrête le même jour.
Rose et Albert, soixante ans de mariage, sont le couple modèle du village. Albert meurt un matin d'hiver, mais le
cœur de Rose continue de battre. Le village conclut qu'elle ne l'a jamais aimé : le maire arrache leur photo du
Mur des Amours, sa fille ne vient plus. Chaque nuit, Rose sent son cœur suivre le rythme d'Albert ; il la mène à
l'hôpital, chambre 12, jusqu'à Malik, un jeune inconnu : Albert avait donné ses organes, et son cœur bat dans la
poitrine de Malik. Leur amour ne s'est pas arrêté, il a déménagé.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Rue, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, NEAR_Y, CHAR_H, rgba, shade, mix, rng, clamp, back_out, grad_v,
                  add_glow, multiply_light, text_layer, paste_c, lerp, place)
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (255, 80, 90)
ROSE_C = (255, 120, 150)
LAVANDE = (185, 130, 225)

# ---------------------------------------------------------------------- personnages
CAST = {
    "rose": Perso("Rose", cheveux="chignon", couleur_cheveux=(238, 236, 242), lunettes=True,
                  accessoire="collier", couleur_acc=LAVANDE, taille=0.88),
    "albert": Perso("Albert", cheveux="court", couleur_cheveux=(220, 220, 226), accessoire="cravate",
                    couleur_acc=(150, 40, 60), chapeau="chapeau", couleur_chapeau=(120, 85, 60), taille=0.95),
    # les mêmes, jeunes (même collier lavande, même cravate bordeaux)
    "rose_jeune": Perso("Rose jeune", cheveux="long", couleur_cheveux=(200, 120, 60), accessoire="collier",
                        couleur_acc=LAVANDE, taille=0.9),
    "albert_jeune": Perso("Albert jeune", cheveux="meche", couleur_cheveux=(60, 40, 30), accessoire="cravate",
                          couleur_acc=(150, 40, 60)),
    "claire": Perso("Claire", cheveux="queue", couleur_cheveux=(120, 70, 45), accessoire="sac",
                    couleur_acc=(80, 170, 130)),
    "maire": Perso("Le maire", cheveux="chauve", accessoire="medaille", couleur_acc=(240, 190, 60),
                   chapeau="haut_de_forme", couleur_chapeau=(40, 40, 60)),
    "voisine": Perso("La voisine", cheveux="boucles", couleur_cheveux=(210, 90, 50), accessoire="tablier",
                     couleur_acc=(250, 230, 120), taille=0.92),
    "voisin": Perso("Le voisin", cheveux="touffe", couleur_cheveux=(90, 90, 100), chapeau="casquette",
                    couleur_chapeau=(70, 110, 200)),
    "malik": Perso("Malik", cheveux="pic", couleur_cheveux=(30, 25, 30), accessoire="echarpe",
                   couleur_acc=(60, 150, 230)),
    "infirmiere": Perso("L'infirmière", cheveux="queue", couleur_cheveux=(40, 30, 30), chapeau="bonnet",
                        couleur_chapeau=(250, 250, 255), accessoire="tablier", couleur_acc=(150, 220, 210)),
}

SKY = {
    "jour": [(0, (120, 200, 230)), (0.55, (190, 230, 235)), (1, (255, 225, 205))],
    "hiver": [(0, (70, 80, 140)), (0.5, (160, 150, 200)), (0.85, (240, 180, 170)), (1, (255, 215, 190))],
}


def heart_pts(cx, cy, r, n=48):
    """Contour d'un cœur centré en (cx, cy), de rayon r."""
    pts = []
    for i in range(n):
        a = i / n * math.tau
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * r / 16, cy - y * r / 16))
    return pts


def beat(t, bpm=72):
    """Pulsation 'boum-boum' entre 0 et 1."""
    ph = (t * bpm / 60) % 1
    return max(math.exp(-((ph - 0.05) / 0.05) ** 2), 0.7 * math.exp(-((ph - 0.25) / 0.05) ** 2))


# ---------------------------------------------------------------------- décors sur mesure
class MurDesAmours(Decor):
    """La place du village : un grand mur de briques couvert de cadres en forme de cœur (les couples du
    village), un emplacement vide au centre pour la photo de Rose et Albert, des cerisiers en fleurs.
    heure : "jour" (printemps, turquoise et rose) ou "soir" (hiver, neige et lumière mauve)."""

    def __init__(self, heure="jour", seed=221):
        super().__init__(heure, seed)
        self.hiver = heure != "jour"
        self.light = (255, 200, 210) if self.hiver else (255, 245, 230)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, SKY["hiver" if self.hiver else "jour"])
        r = rng(self.seed)
        if self.hiver:
            add_glow(a, VPX, 700, 700, (255, 180, 200), 0.6)
        else:
            add_glow(a, BW * 0.8, 380, 280, (255, 250, 230), 1.0)
        d = self.canvas()
        # sol pavé
        sol = (205, 200, 215) if self.hiver else (215, 175, 150)
        d.rectangle([0, 1440, BW, BH], fill=rgba(sol))
        for k in range(-12, 13):
            d.line([VPX + k * 70, 1440, VPX + k * 330, BH], fill=rgba(shade(sol, -0.12)), width=4)
        y, step = 1450, 30
        while y < BH:
            d.line([0, y, BW, y], fill=rgba(shade(sol, -0.12)), width=4)
            step *= 1.25
            y += step
        # le grand mur de briques
        L, R, T, B = 120, BW - 120, 560, 1450
        brick = (200, 110, 95) if not self.hiver else (150, 95, 110)
        self.box(L, T, R, B, brick, k=0.02)
        d = self.canvas()
        for row, yy in enumerate(range(T + 40, B, 44)):
            d.line([L, yy, R, yy], fill=rgba(shade(brick, -0.18)), width=4)
            off = 45 if row % 2 else 0
            for xx in range(L + off, R, 90):
                d.line([xx, yy, xx, yy + 44], fill=rgba(shade(brick, -0.18)), width=4)
        # couvertine
        d.rectangle([L - 30, T - 40, R + 30, T + 10], fill=rgba(shade(brick, 0.3) if not self.hiver
                                                                  else (240, 240, 250)))
        # inscription
        lay = text_layer("MUR DES AMOURS", 58, fill=(255, 240, 215), stroke=shade(brick, -0.4), sw=5, shadow=False)
        self.img.alpha_composite(lay, (int(VPX - lay.width / 2), T + 30))
        d = self.canvas()
        # les cadres des couples
        fr = [(255, 200, 80), (255, 150, 170), (150, 210, 250), (190, 240, 170), (240, 170, 250)]
        for yy in (760, 1000, 1240):
            for xx in range(L + 110, R - 60, 170):
                if abs(xx - VPX) < 200 and 820 < yy < 1200:
                    continue
                rr = 62
                col = fr[r.randint(0, len(fr) - 1)]
                d.polygon(heart_pts(xx, yy, rr + 10), fill=rgba(shade(col, -0.3)))
                d.polygon(heart_pts(xx, yy, rr), fill=rgba(col))
                d.polygon(heart_pts(xx, yy + 4, rr - 14), fill=rgba((250, 245, 235)))
                for sx in (-1, 1):
                    d.ellipse([xx + sx * 17 - 13, yy - 14, xx + sx * 17 + 13, yy + 12], fill=rgba((250, 215, 180)),
                              outline=rgba((40, 30, 40)), width=3)
        # l'emplacement central (vide : la photo est dessinée à part)
        d.polygon(heart_pts(VPX, 1010, 190), fill=rgba((245, 200, 90)))
        d.polygon(heart_pts(VPX, 1014, 165), fill=rgba(shade(brick, -0.35)))
        self.flush()
        # cerisiers
        tcol = (255, 170, 200) if not self.hiver else (240, 235, 250)
        for x, y, s in ((150, 1900, 1.15), (BW - 150, 1900, 1.15), (330, 1560, 0.6), (BW - 330, 1560, 0.6)):
            self.tree(x, y, s, col=tcol, trunk=(110, 70, 60))
        for x, y, s in ((420, 1700, 0.7), (BW - 420, 1700, 0.7)):
            self.lamp_post(x, y, s, (255, 215, 160))
        if self.hiver:
            multiply_light(self.a, VPX, 1000, 1500, self.light, 0.25)
        else:
            multiply_light(self.a, VPX, 1000, 1700, self.light, 0.12)


class MaisonRose(Interieur):
    """La maison de Rose et Albert : mur vert sauge, la photo de mariage, deux fauteuils côte à côte."""

    def o_portrait(self, x, *_):
        cx = self.wx(x)
        d = self.canvas()
        d.rounded_rectangle([cx - 150, 560, cx + 150, 900], radius=20, fill=rgba((200, 160, 80)))
        d.rectangle([cx - 122, 588, cx + 122, 872], fill=rgba((250, 235, 215)))
        d.polygon(heart_pts(cx, 660, 34), fill=rgba((240, 110, 140)))
        for sx, hc in ((-1, (200, 120, 60)), (1, (60, 40, 30))):
            hx = cx + sx * 50
            d.ellipse([hx - 38, 700, hx + 38, 776], fill=rgba((250, 215, 180)), outline=rgba((40, 30, 40)), width=4)
            d.chord([hx - 40, 692, hx + 40, 760], 180, 360, fill=rgba(hc))
            d.line([hx, 776, hx, 860], fill=rgba((40, 30, 40)), width=6)

    def o_fauteuil(self, x, depth=0.6, col=(176, 108, 58), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 230 * s, 50 * s)
        self.box(fx - 190 * s, fy - 470 * s, fx + 190 * s, fy - 150 * s, shade(col, -0.1), k=0.05)
        self.box(fx - 190 * s, fy - 180 * s, fx + 190 * s, fy - 40 * s, col, k=0.08)
        for sx in (-1, 1):
            self.box(fx + sx * 200 * s - 45 * s, fy - 300 * s, fx + sx * 200 * s + 45 * s, fy - 40 * s,
                     shade(col, -0.16), k=0.08)


class Chambre12(Interieur):
    """La chambre 12 de l'hôpital : mur menthe, moniteur cardiaque au mur, numéro sur la porte."""

    def o_moniteur(self, x, *_):
        cx = self.wx(x)
        d = self.canvas()
        d.rounded_rectangle([cx - 170, 600, cx + 170, 830], radius=18, fill=rgba((60, 70, 80)))
        d.rectangle([cx - 145, 622, cx + 145, 808], fill=rgba((15, 30, 30)))
        pts = []
        for i in range(0, 291, 6):
            xx = cx - 145 + i
            ph = (i % 97) / 97
            yy = 715 - (70 if 0.45 < ph < 0.5 else (-30 if 0.5 <= ph < 0.55 else 0))
            pts.append((xx, yy))
        d.line(pts, fill=rgba((90, 255, 150)), width=6)
        self.glows.append((cx, 715, 120, (90, 255, 150)))

    def o_numero(self, x, *_):
        cx = self.wx(x)
        self.o_porte(x, (120, 170, 190))
        d = self.canvas()
        d.rounded_rectangle([cx - 70, 700, cx + 70, 790], radius=14, fill=rgba((250, 250, 250)))
        lay = text_layer("12", 64, fill=(40, 90, 110), stroke=(250, 250, 250), sw=0, shadow=False)
        self.img.alpha_composite(lay, (int(cx - lay.width / 2), int(745 - lay.height / 2)))


# ---------------------------------------------------------------------- objets dessinés
def deux_coeurs(mode="sync", y=0.2, apparait=0.05):
    """Deux cœurs côte à côte qui battent ensemble. mode : sync (ils battent), stop (ils s'arrêtent et
    grisent ensemble), fantome (celui de gauche est un contour doré, celui de droite bat en rythme)."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.25))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cy = H * y
        stop = mode == "stop" and t > 1.0
        b = 0 if stop else beat(t)
        for i, cx in enumerate((W * 0.33, W * 0.67)):
            R = (120 + 26 * b) * k
            if stop:
                col = (150, 140, 150, 255)
            else:
                col = (235, 60, 90, 255)
            if mode == "fantome" and i == 0:
                for g in range(4, 0, -1):
                    dr.polygon(heart_pts(cx, cy, R * (1 + g * 0.06)), fill=(255, 210, 120, int(25 + 30 * b)))
                dr.line(heart_pts(cx, cy, R) + [heart_pts(cx, cy, R)[0]], fill=(255, 215, 110, 255), width=9)
                continue
            for g in range(4, 0, -1):
                dr.polygon(heart_pts(cx, cy, R * (1 + g * 0.07)), fill=(255, 120, 140, int((10 + 40 * b) * (not stop))))
            dr.polygon(heart_pts(cx, cy, R + 8), fill=(60, 15, 30, 255))
            dr.polygon(heart_pts(cx, cy, R), fill=col)
            dr.ellipse([cx - R * 0.55, cy - R * 0.45, cx - R * 0.2, cy - R * 0.1], fill=(255, 255, 255, 110))
        # la ligne du pouls entre les deux
        x0, x1 = W * 0.08, W * 0.92
        pts = []
        for i in range(61):
            u = i / 60
            xx = lerp(x0, x1, u)
            ph = (u * 3 - t * 1.2) % 1
            amp = 0 if stop else 60
            yy = cy + 230 * k - (amp if 0.4 < ph < 0.45 else (-amp * 0.5 if 0.45 <= ph < 0.5 else 0))
            pts.append((xx, yy))
        dr.line(pts, fill=(255, 255, 255, 220) if not stop else (170, 170, 180, 220), width=8)
    return dessin


def coeur_torse(x, d, haut=0.5, apparait=0.2, taille=1.0):
    """Un cœur lumineux qui bat dans la poitrine du personnage placé en (x, d)."""

    def dessin(img, t, ctx):
        k = clamp((t - apparait) / 0.3)
        if k <= 0:
            return
        wx, wy, s = place(x, d)
        sx, sy = ctx.w2s(wx, wy - CHAR_H * s * taille * haut)
        b = beat(t)
        R = (22 + 8 * b) * s * ctx.zoom * taille * k
        dr = ImageDraw.Draw(img, "RGBA")
        for g in range(6, 0, -1):
            dr.polygon(heart_pts(sx, sy, R * (1 + g * 0.35)), fill=(255, 140, 160, int(20 + 20 * b)))
        dr.polygon(heart_pts(sx, sy, R), fill=(240, 60, 90, 255), outline=(255, 230, 235, 255))
    return dessin


def photo(etat="ok", apparait=0.0):
    """La photo de Rose et Albert dans l'emplacement central du Mur des Amours (coordonnées monde).
    etat : ok, arrache (elle s'envole vers la gauche et tombe), retour (elle revient en brillant)."""

    def dessin(img, t, ctx):
        k = clamp((t - apparait) / 0.4)
        cxw, cyw = VPX, 1014
        rot = 0
        if etat == "arrache":
            kk = clamp((t - 0.6) / 0.9)
            cxw -= 420 * kk
            cyw += 700 * kk ** 2
            rot = 50 * kk
            if kk >= 1:
                return
        cx, cy = ctx.w2s(cxw, cyw)
        R = 160 * ctx.zoom
        if etat == "retour":
            R *= back_out(k)
            if R <= 1:
                return
        dr = ImageDraw.Draw(img, "RGBA")
        if etat == "retour":
            for g in range(5, 0, -1):
                dr.polygon(heart_pts(cx, cy, R * (1 + g * 0.12)), fill=(255, 230, 150, 40))
        dr.polygon(heart_pts(cx, cy, R), fill=(250, 240, 225, 255), outline=(200, 150, 70, 255))
        tilt = math.radians(rot)
        for sx, hc in ((-1, (238, 236, 242)), (1, (220, 220, 226))):
            hx = cx + sx * R * 0.3 * math.cos(tilt)
            hy = cy + sx * R * 0.3 * math.sin(tilt) - R * 0.05
            rr = R * 0.2
            dr.ellipse([hx - rr, hy - rr, hx + rr, hy + rr], fill=(250, 215, 180, 255), outline=(40, 30, 40, 255),
                       width=max(2, int(R * 0.03)))
            dr.chord([hx - rr, hy - rr * 1.1, hx + rr, hy + rr * 0.6], 180, 360, fill=hc + (255,))
            for ex in (-0.35, 0.35):
                dr.ellipse([hx + ex * rr - rr * 0.1, hy - rr * 0.05, hx + ex * rr + rr * 0.1, hy + rr * 0.2],
                           fill=(40, 30, 40, 255))
            dr.arc([hx - rr * 0.4, hy + rr * 0.1, hx + rr * 0.4, hy + rr * 0.6], 20, 160, fill=(40, 30, 40, 255),
                   width=max(2, int(R * 0.03)))
    return dessin


def carte_donneur(apparait=0.1):
    """La carte de donneur signée par Albert."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.3))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.2
        w, h = 330 * k, 200 * k
        dr.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], radius=int(30 * k + 1), fill=(250, 250, 245, 255),
                             outline=(60, 40, 50, 255), width=7)
        dr.rounded_rectangle([cx - w, cy - h, cx + w, cy - h + 90 * k], radius=int(30 * k + 1),
                             fill=(230, 70, 100, 255))
        if k < 0.9:
            return
        lay = text_layer("DON D'ORGANES", 50, fill=(255, 255, 255), stroke=(230, 70, 100), sw=0, shadow=False)
        paste_c(img, lay, cx, cy - h + 45)
        dr.polygon(heart_pts(cx - w + 90, cy + 20, 50), fill=(230, 70, 100, 255))
        lay2 = text_layer("Albert", 60, fill=(40, 60, 150), stroke=(250, 250, 245), sw=0, shadow=False)
        sg = clamp((t - apparait - 0.3) / 0.6)
        if sg > 0:
            crop = lay2.crop((0, 0, max(1, int(lay2.width * sg)), lay2.height))
            img.alpha_composite(crop, (int(cx - 60), int(cy + 20 - lay2.height / 2)))
        dr.line([cx - 70, cy + 80, cx + w - 50, cy + 80], fill=(120, 110, 120, 255), width=4)
    return dessin


# ---------------------------------------------------------------------- décors
DECORS = {
    "coeurs": Projecteur(couleur=(255, 140, 160), fond=(70, 14, 40)),
    "place": MurDesAmours("jour"),
    "place_hiver": MurDesAmours("soir", seed=222),
    "chambre": MaisonRose(mur=(150, 185, 150), sol=(120, 85, 70), plafond=(225, 230, 215), motif_sol="parquet",
                          heure="jour", lampe_plafond=False, seed=223,
                          objets=[("fenetre", 0.2), ("portrait", 0.55), ("horloge", 0.85),
                                  ("fauteuil", 0.32, 0.72, (190, 90, 110)), ("fauteuil", 0.68, 0.72, (90, 120, 170)),
                                  ("tapis", 0.5, 0.35, (230, 190, 110)), ("plante", 0.93, 0.6)]),
    "chambre_nuit": MaisonRose(mur=(90, 110, 130), sol=(80, 60, 60), plafond=(140, 150, 170), motif_sol="parquet",
                               heure="nuit", lampe_plafond=False, seed=224,
                               objets=[("fenetre", 0.2), ("portrait", 0.55), ("lampe", 0.9, 0.6, (255, 190, 120)),
                                       ("fauteuil", 0.32, 0.72, (150, 70, 90)),
                                       ("fauteuil", 0.68, 0.72, (70, 95, 140))]),
    "salon_dimanche": MaisonRose(mur=(250, 200, 160), sol=(160, 110, 80), plafond=(250, 235, 215),
                                 motif_sol="parquet", heure="jour", lampe_plafond=True, seed=225,
                                 objets=[("fenetre", 0.8), ("portrait", 0.35), ("plante", 0.06, 0.6),
                                         ("table", 0.5, 0.55, (200, 130, 80)), ("tapis", 0.5, 0.3, (120, 170, 150))]),
    "rue_neige": Rue(heure="nuit", couleurs=((110, 120, 170), (150, 110, 160), (90, 140, 160), (170, 130, 120)),
                     sol=(170, 170, 195), seed=226),
    "hopital": Chambre12(mur=(200, 238, 228), sol=(220, 225, 235), plafond=(245, 250, 250), motif_sol="carrelage",
                         heure="jour", lampe_plafond=True, seed=227,
                         objets=[("numero", 0.12), ("moniteur", 0.5), ("fenetre", 0.86),
                                 ("lit", 0.62, 0.72, (150, 210, 230)), ("plante", 0.95, 0.6)]),
    "signature": Projecteur(couleur=(255, 225, 170), fond=(60, 45, 35)),
    "question": Projecteur(couleur=(255, 120, 150), fond=(50, 15, 45)),
}

# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, les cœurs de deux vrais amoureux battent *ensemble*.", "coeurs", cam="recul",
         trans="noir", sfx="battement", dessin=deux_coeurs("sync", 0.2), cible="rose_jeune",
         acteurs=[A("albert_jeune", 0.38, 0.4, pose="tend", face="heureux", look=1),
                  A("rose_jeune", 0.62, 0.4, pose="tend", face="heureux", look=-1)]),
    Plan("Quand l'un s'arrête, l'autre s'arrête aussi. Le même *jour*.", "coeurs", cam="moyen", trans="flash",
         sfx="boum", dessin=deux_coeurs("stop", 0.2), fx=["noir_blanc"], cible="rose_jeune",
         acteurs=[A("albert_jeune", 0.38, 0.4, pose="tend>effondre", a=0.45, face="heureux>endormi", look=1),
                  A("rose_jeune", 0.62, 0.4, pose="tend>effondre", a=0.45, face="heureux>endormi", look=-1)]),
    Plan("Ici, c'est la *preuve* du grand amour.", "place", cam="travelling", trans="whip", sfx="whoosh",
         fx=["coeurs"], dessin=photo("ok"),
         acteurs=[A("voisine", 0.3, 0.45, pose="joie", face="emerveille", look=1),
                  A("voisin", 0.72, 0.5, pose="montre", face="content", look=-1)]),
    Plan("Rose et Albert, soixante ans de mariage, le couple *modèle*.", "place", cam="moyen", trans="coupe",
         sfx="ding", compteur=(0, 60, " ANS"), couleur_texte=OR, fx=["confettis"], dessin=photo("ok"),
         cible="rose",
         acteurs=[A("albert", 0.4, 0.3, pose="salue", face="fier", look=1),
                  A("rose", 0.6, 0.3, pose="joie", face="rire", look=-1),
                  A("voisine", 0.15, 0.55, pose="joie", face="heureux", look=1),
                  A("voisin", 0.87, 0.55, pose="joie", face="content", look=-1)]),
    # --- la mort d'Albert
    Plan("Un matin d'hiver, Albert ne se réveille *pas*.", "chambre", cam="recul", trans="noir", sfx="battement",
         cible="albert",
         acteurs=[A("albert", 0.32, 0.62, pose="assis", face="endormi", look=1),
                  A("rose", 0.68, 0.35, pose="tend>choc", a=0.5, face="inquiet>horreur", look=-1)]),
    Plan("Tout le village attend que le cœur de Rose s'*arrête*.", "place_hiver", cam="large", trans="coupe",
         sfx="tic", fx=["neige"], dessin=photo("ok"),
         acteurs=[A("maire", 0.3, 0.4, pose="bras_croises", face="mefiant", look=1),
                  A("voisine", 0.5, 0.5, pose="attente", face="inquiet", look=1),
                  A("voisin", 0.72, 0.45, pose="reflechit", face="mefiant", look=-1)]),
    Plan("Une heure. Un jour. Une semaine. Il bat *toujours*.", "chambre", cam="gros", trans="coupe",
         sfx="tic", compteur=(1, 7, " JOURS"), couleur_texte=ROUGE, cible="rose",
         dessin=coeur_torse(0.5, 0.3, haut=0.47, taille=0.88),
         acteurs=[A("rose", 0.5, 0.3, pose="attente", face="triste", look=1)]),
    # --- le village la rejette
    Plan("Alors on murmure : elle ne l'a jamais *aimé*.", "place_hiver", cam="travelling", trans="whip",
         sfx="whoosh", fx=["neige"], dessin=photo("ok"),
         acteurs=[A("voisine", 0.3, 0.35, pose="reflechit", face="malicieux", look=1, parle=True),
                  A("voisin", 0.48, 0.38, pose="bras_croises", face="mefiant", look=-1),
                  A("rose", 0.8, 0.6, pose="attente", face="triste", look=-1)]),
    Plan("Le maire arrache leur photo du *Mur*.", "place_hiver", cam="plongee_lente", trans="coupe", sfx="boum",
         fx=["tremble", "neige"], dessin=photo("arrache"), cible="maire",
         acteurs=[A("maire", 0.42, 0.55, pose="tend>colere", a=0.5, face="colere", look=-1),
                  A("rose", 0.75, 0.3, pose="supplie", face="pleure", look=-1)]),
    Plan("Même sa fille Claire ne vient plus la *voir*.", "chambre", cam="large", trans="coupe", sfx="pop",
         cible="claire",
         acteurs=[A("claire", 0.72, 0.4, pose="bras_croises>recule", a=0.5, face="colere", look=-1),
                  A("rose", 0.35, 0.35, pose="supplie", face="pleure", look=1)]),
    Plan("Rose finit par le croire. Soixante ans de *mensonge* ?", "coeurs", cam="tres_gros", trans="flash",
         sfx="glitch", fx=["clignote"], cible="rose",
         acteurs=[A("rose", 0.5, 0.4, pose="pleure", face="pleure", look=1, tremble=0.2)]),
    # --- le rythme
    Plan("Mais chaque nuit, son cœur suit un rythme *étrange*.", "chambre_nuit", cam="zoom", trans="noir",
         sfx="battement", cible="rose", dessin=coeur_torse(0.5, 0.3, haut=0.47, taille=0.88),
         acteurs=[A("rose", 0.5, 0.3, pose="reflechit", face="mefiant", look=1, regard=(0, 0.5))]),
    Plan("Un rythme qu'elle connaît par cœur. Celui d'*Albert*.", "coeurs", cam="recul", trans="zoom",
         sfx="battement", dessin=deux_coeurs("fantome", 0.2), cible="rose",
         acteurs=[A("rose", 0.5, 0.4, pose="mains_tete", face="choc>emerveille", a=0.5, look=1)]),
    Plan("Plus elle marche vers la ville, plus il bat *fort*.", "rue_neige", cam="travelling", trans="whip",
         sfx="whoosh", fx=["neige"], cible="rose",
         acteurs=[A("rose", 0.3, 0.2, marche=True, vers=(0.6, 0.45), face="determine", look=1)]),
    Plan("Il la mène jusqu'à l'hôpital. Chambre *douze*.", "hopital", cam="large", trans="coupe", sfx="ding",
         texte_ecran="CHAMBRE 12", couleur_texte=OR, cible="rose",
         acteurs=[A("rose", 0.15, 0.4, marche=True, vers=(0.32, 0.4), face="inquiet", look=1)]),
    Plan("Dans le lit, un jeune homme qu'elle n'a jamais *vu*.", "hopital", cam="moyen", trans="coupe",
         sfx="pop", cible="malik",
         acteurs=[A("rose", 0.3, 0.35, pose="debout>choc", a=0.4, face="choc", look=1),
                  A("malik", 0.62, 0.62, pose="assis", face="gene", look=-1)]),
    Plan("Malik. Opéré du cœur il y a trois *semaines*.", "hopital", cam="gros", trans="coupe", sfx="tic",
         cible="malik",
         acteurs=[A("infirmiere", 0.85, 0.5, pose="montre", face="content", look=-1, parle=True),
                  A("malik", 0.62, 0.62, pose="assis", face="content", look=-1)]),
    # --- le retournement
    Plan("Il a reçu le cœur d'un vieil homme, mort un matin d'*hiver*.", "hopital", cam="reaction",
         trans="flash", sfx="boum", fx=["tremble"], cible="rose",
         dessin=coeur_torse(0.62, 0.62, haut=0.42),
         acteurs=[A("rose", 0.3, 0.35, pose="choc", face="horreur", look=1),
                  A("malik", 0.62, 0.62, pose="assis", face="inquiet", look=-1)]),
    Plan("Albert avait signé pour *donner* ses organes.", "signature", cam="plongee_lente", trans="whip",
         sfx="whoosh", fx=["sepia"], dessin=carte_donneur(0.1), cible="albert",
         acteurs=[A("albert", 0.5, 0.35, pose="donne", face="content", regard=(0, -0.5))]),
    Plan("Son cœur n'est pas mort. Il bat *ici*. Et celui de Rose le *suit*.", "hopital", cam="travelling",
         trans="coupe", sfx="battement", fx=["coeurs", "lumiere"], cible="malik",
         dessin=coeur_torse(0.62, 0.62, haut=0.42),
         acteurs=[A("rose", 0.42, 0.45, pose="tend", face="pleure>soulage", a=0.5, look=1),
                  A("malik", 0.62, 0.62, pose="assis", face="emerveille", look=-1)]),
    Plan("Le village apprend la vérité. La photo revient au *Mur*.", "place", cam="moyen", trans="flash",
         sfx="ding", fx=["confettis"], dessin=photo("retour", 0.15), cible="rose",
         acteurs=[A("maire", 0.3, 0.4, pose="genoux", face="gene", look=1),
                  A("claire", 0.55, 0.3, pose="joie", face="pleure", look=1),
                  A("rose", 0.75, 0.3, pose="joie", face="heureux", look=-1)]),
    Plan("Depuis, chaque dimanche, Malik prend le thé chez *Rose*.", "salon_dimanche", cam="large",
         trans="noir", sfx="pop", fx=["poussiere"], cible="rose",
         acteurs=[A("rose", 0.35, 0.45, pose="assis", face="rire", look=1),
                  A("malik", 0.65, 0.45, pose="assis", face="content", look=-1)]),
    Plan("Et toi, tu donnerais ton cœur pour que ton amour *continue* ?", "question", cam="gros", trans="noir",
         sfx="battement", texte_ecran="ET TOI ?", couleur_texte=OR, cible="rose",
         dessin=coeur_torse(0.5, 0.4, haut=0.47, taille=0.88),
         acteurs=[A("rose", 0.5, 0.4, pose="attente", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #22 : Le Battement",
    "file": "DansCeMonde-022-LeBattement.mp4",
    "voice": "Orus",
    "musique": "triste",
    "tiktok_title": "Dans ce monde, les cœurs battent ensemble ❤️",
    "caption": ("Dans ce monde, les cœurs de deux vrais amoureux battent ensemble… et s'arrêtent le même jour. "
                "Alors pourquoi le cœur de Rose bat encore ? "
                "Et toi, tu donnerais ton cœur pour que ton amour continue ? 💬 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
