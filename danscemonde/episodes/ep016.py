"""Dans ce monde... #16 : « Les Cauchemars ».
Règle : chaque nuit, tes rêves s'affichent sur le mur de ta maison, et tout le village peut les voir.
Mila, onze ans, n'affiche que des cauchemars depuis cinq ans (un loup géant, des flammes). Le village la chasse.
Twist : la nuit de son départ, sa maison reste noire et toutes les autres s'allument de cauchemars ; sur la maison
du maire, le même loup. Ces cauchemars n'étaient pas les siens : Mila prenait ceux du village pour qu'ils dorment.
Loin de tous, elle s'endort et, pour la première fois, son vrai rêve s'affiche : un soleil.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Rue, Exterieur, Projecteur, SKIES
from core import (BW, BH, W, H, HORIZON, VPX, rgba, shade, mix, rng, clamp, back_out, grad_v, add_glow,
                  multiply_light, text_layer, paste_c)
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (255, 96, 96)
BLEU = (150, 210, 255)

# ---------------------------------------------------------------------- personnages
CAST = {
    "mila": Perso("Mila", cheveux="meche", couleur_cheveux=(40, 40, 70), accessoire="echarpe",
                  couleur_acc=(250, 200, 70), taille=0.7),
    "maire": Perso("Le maire", cheveux="court", couleur_cheveux=(150, 150, 160), accessoire="medaille",
                   couleur_acc=(240, 190, 60), chapeau="haut_de_forme", couleur_chapeau=(50, 40, 60)),
    "jules": Perso("Jules", cheveux="pic", couleur_cheveux=(200, 90, 40), chapeau="casquette",
                   couleur_chapeau=(220, 60, 80), taille=0.72),
    "rose": Perso("Rose", cheveux="chignon", couleur_cheveux=(120, 60, 40), accessoire="tablier",
                  couleur_acc=(250, 160, 190)),
}

# ---------------------------------------------------------------------- décor sur mesure
# Les trois maisons de la place, avec leur grand mur-écran où s'affichent les rêves (coordonnées monde).
ECRANS = {
    "mila": (110, 820, 450, 1070),
    "maire": (600, 760, 1020, 1070),
    "rose": (1170, 820, 1510, 1070),
}


class Village(Decor):
    """Place d'un village de montagne la nuit : ciel bleu canard, lune, pavés, trois maisons à colombages
    avec chacune un grand mur blanc encadré de bois, où s'affichent les rêves de ceux qui dorment."""

    def __init__(self, heure="nuit", seed=161):
        super().__init__(heure, seed)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (8, 26, 46)), (0.35, (20, 60, 90)), (0.5, (60, 80, 120)), (1, (70, 60, 90))])
        r = rng(self.seed)
        for _ in range(140):
            add_glow(a, r.uniform(0, BW), r.uniform(0, 520), r.uniform(2, 6), (255, 255, 240), 0.9)
        add_glow(a, BW * 0.82, 260, 90, (255, 250, 220), 1.6)
        d = self.canvas()
        # montagnes au loin
        for layer, col in enumerate(((40, 60, 100), (30, 46, 80))):
            pts = [(0, HORIZON)]
            for x in range(0, BW + 80, 80):
                pts.append((x, 520 + layer * 90 + 140 * abs(math.sin(x / (230 + layer * 70) + layer))))
            pts.append((BW, HORIZON))
            d.polygon(pts, fill=rgba(col))
        # pavés de la place
        d.rectangle([0, HORIZON + 60, BW, BH], fill=rgba((70, 66, 90)))
        self.flush()
        self.a[HORIZON + 60:] = grad_v(BW, BH - HORIZON - 60, [(0, (60, 58, 84)), (1, (110, 96, 120))])
        d = self.canvas()
        for row in range(26):
            y = HORIZON + 80 + row ** 1.5 * 9
            h = 14 + row * 3
            off = (row % 2) * 0.5
            n = 10 + row
            for c in range(n + 1):
                x = (c + off) / n * BW
                d.rounded_rectangle([x - BW / n * 0.42, y, x + BW / n * 0.42, y + h * 0.8], radius=6,
                                    fill=rgba(shade((96, 90, 120), r.uniform(-0.1, 0.12))))
        # maisons
        styles = {"mila": ((150, 160, 190), (70, 60, 80)), "maire": ((120, 190, 160), (110, 50, 60)),
                  "rose": ((240, 170, 140), (120, 70, 60))}
        for nom, (x0, y0, x1, y1) in ECRANS.items():
            mur, toit = styles[nom]
            hx0, hx1 = x0 - 40, x1 + 40
            top, bot = y0 - 60, HORIZON + 70
            self.box(hx0, top, hx1, bot, mur, k=0.0)
            d = self.canvas()
            d.polygon([(hx0 - 50, top), ((hx0 + hx1) / 2, top - 230), (hx1 + 50, top)], fill=rgba(toit))
            d.polygon([(hx0 - 50, top), ((hx0 + hx1) / 2, top - 230), ((hx0 + hx1) / 2, top - 200), (hx0 - 20, top)],
                      fill=rgba(shade(toit, 0.2)))
            # colombages
            for xx in (hx0 + 14, hx1 - 14):
                d.line([xx, top, xx, bot], fill=rgba((80, 56, 50)), width=16)
            # écran éteint, encadré de bois
            d.rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], fill=rgba((90, 62, 52)))
            d.rectangle([x0, y0, x1, y1], fill=rgba((44, 46, 66)))
            # porte et fenêtres éclairées en bas
            cx = (x0 + x1) / 2
            d.rounded_rectangle([cx - 60, bot - 200, cx + 60, bot], radius=34, fill=rgba(shade(toit, -0.2)))
            self.sphere(cx + 34, bot - 100, 9, (240, 200, 90))
            for wx in (hx0 + 60, hx1 - 60):
                d.rectangle([wx - 40, bot - 190, wx + 40, bot - 100], fill=rgba((255, 210, 130)))
                d.rectangle([wx - 40, bot - 190, wx + 40, bot - 100], outline=rgba((80, 56, 50)), width=8)
                self.glows.append((wx, bot - 145, 40, (255, 210, 130)))
        # horloge du maire
        self.sphere(810, 600, 50, (250, 240, 220), gloss=0.4)
        d = self.canvas()
        d.line([810, 600, 810, 564], fill=rgba((40, 30, 40)), width=7)
        d.line([810, 600, 836, 614], fill=rgba((40, 30, 40)), width=7)
        # fontaine et lampadaires
        self.box(VPX - 140, HORIZON + 260, VPX + 140, HORIZON + 330, (150, 150, 170), k=0.03)
        for xx in (70, BW - 70):
            self.lamp_post(xx, BH - 420, 1.3, col=(255, 200, 140))
        self.flush()
        multiply_light(self.a, VPX, HORIZON, 1600, self.light, 0.2)


# ---------------------------------------------------------------------- les rêves projetés
def _motif(dr, kind, X, Y, t, rr):
    if kind == "gateaux":
        for i, (u, v) in enumerate(((0.22, 0.35), (0.55, 0.6), (0.8, 0.3), (0.35, 0.75))):
            v += 0.05 * math.sin(t * 3 + i)
            dr.rounded_rectangle([X(u - 0.1)[0], Y(v - 0.05)[1], X(u + 0.1)[0], Y(v + 0.1)[1]], radius=8,
                                 fill=(250, 170, 200, 255))
            dr.rectangle([X(u - 0.1)[0], Y(v - 0.05)[1], X(u + 0.1)[0], Y(v)[1]], fill=(255, 250, 240, 255))
            c = X(u)[0], Y(v - 0.1)[1]
            dr.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(230, 40, 60, 255))
    elif kind == "medailles":
        for i, (u, v) in enumerate(((0.25, 0.4), (0.5, 0.55), (0.75, 0.4))):
            c = X(u)[0], Y(v + 0.04 * math.sin(t * 2 + i))[1]
            R = rr * 3.2
            dr.polygon([(c[0] - R * 0.5, c[1] - R * 2.2), (c[0], c[1] - R), (c[0] + R * 0.5, c[1] - R * 2.2)],
                       fill=(200, 60, 80, 255))
            dr.ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], fill=(255, 210, 70, 255), outline=(200, 140, 30, 255),
                       width=max(2, int(R * 0.15)))
    elif kind == "soleil":
        c = X(0.5)[0], Y(0.55)[1]
        R = (X(0.22)[0] - X(0)[0])
        for i in range(12):
            ang = i / 12 * math.tau + t * 0.6
            dr.line([c[0] + math.cos(ang) * R * 1.2, c[1] + math.sin(ang) * R * 1.2,
                     c[0] + math.cos(ang) * R * 1.7, c[1] + math.sin(ang) * R * 1.7], fill=(255, 200, 60, 255),
                    width=max(3, int(R * 0.14)))
        dr.ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], fill=(255, 220, 80, 255))
        for u in (0.1, 0.3, 0.7, 0.9):  # fleurs
            f = X(u)[0], Y(0.92)[1]
            for k in range(5):
                a = k / 5 * math.tau
                dr.ellipse([f[0] + math.cos(a) * rr - rr * 0.7, f[1] + math.sin(a) * rr - rr * 0.7,
                            f[0] + math.cos(a) * rr + rr * 0.7, f[1] + math.sin(a) * rr + rr * 0.7],
                           fill=(255, 150, 200, 255))
            dr.ellipse([f[0] - rr * 0.6, f[1] - rr * 0.6, f[0] + rr * 0.6, f[1] + rr * 0.6], fill=(255, 240, 120, 255))


FONDS = {"loup": (190, 40, 40), "gateaux": (255, 236, 170), "medailles": (120, 170, 240),
         "soleil": (150, 210, 255), "noir": (20, 20, 30)}


def reves(quoi, allume=None):
    """quoi = {"mila": "loup", "maire": "medailles", ...} ; allume = {"maire": 0.4} : moment où l'écran s'allume."""
    allume = allume or {}

    def dessin(img, t, ctx):
        dr = ImageDraw.Draw(img, "RGBA")
        k = t / 2.4
        for nom, kind in quoi.items():
            x0, y0, x1, y1 = ECRANS[nom]
            a0, b0 = ctx.w2s(x0, y0)
            a1, b1 = ctx.w2s(x1, y1)
            if a1 < 0 or a0 > W or b1 < 0 or b0 > H:
                continue
            on = allume.get(nom, -1)
            if k < on:
                continue
            flick = clamp((k - on) / 0.08) if on >= 0 else 1
            if on >= 0 and flick < 1 and int(t * 30) % 2:
                continue
            fond = FONDS[kind]
            pad = 26 * ctx.zoom
            dr.rectangle([a0 - pad, b0 - pad, a1 + pad, b1 + pad], fill=fond + (50,))
            dr.rectangle([a0, b0, a1, b1], fill=fond + (255,))
            if kind == "noir":
                continue

            def X(u, a0=a0, a1=a1):
                return (a0 + (a1 - a0) * u, 0)

            def Y(v, b0=b0, b1=b1):
                return (0, b0 + (b1 - b0) * v)

            def XY(u, v):
                return (a0 + (a1 - a0) * u, b0 + (b1 - b0) * v)

            if kind == "loup":
                _loup_xy(dr, XY, t)
            else:
                _motif(dr, kind, X, Y, t, max(3, (a1 - a0) * 0.04))
    return dessin


def _loup_xy(dr, P, t):
    """Version (u, v) -> point de _loup, plus simple à appeler."""
    for i in range(9):
        u = 0.05 + i * 0.112
        hh = 0.35 + 0.15 * math.sin(t * 9 + i * 1.7)
        dr.polygon([P(u - 0.08, 1), P(u, 1 - hh), P(u + 0.08, 1)], fill=(255, 140, 40, 255))
        dr.polygon([P(u - 0.04, 1), P(u, 1 - hh * 0.55), P(u + 0.04, 1)], fill=(255, 230, 90, 255))
    noir = (24, 10, 26, 255)
    (ax, ay), (bx, by) = P(0.2, 0.42), P(0.74, 0.8)
    dr.ellipse([ax, ay, bx, by], fill=noir)
    dr.polygon([P(0.62, 0.5), P(0.7, 0.3), P(0.73, 0.1), P(0.79, 0.27), P(0.9, 0.33), P(0.98, 0.45),
                P(0.86, 0.52), P(0.76, 0.64)], fill=noir)
    dr.polygon([P(0.24, 0.55), P(0.03, 0.34), P(0.12, 0.64)], fill=noir)
    for u in (0.27, 0.38, 0.56, 0.66):
        (ax, ay), (bx, by) = P(u, 0.7), P(u + 0.05, 0.96)
        dr.rectangle([ax, ay, bx, by], fill=noir)
    ex, ey = P(0.82, 0.34)
    rr = max(3, P(0.03, 0)[0] - P(0, 0)[0])
    dr.ellipse([ex - rr * 1.8, ey - rr * 1.8, ex + rr * 1.8, ey + rr * 1.8], fill=(255, 40, 40, 110))
    dr.ellipse([ex - rr, ey - rr * 0.6, ex + rr, ey + rr * 0.6], fill=(255, 60, 40, 255))
    for i in range(3):
        u = 0.88 + i * 0.027
        dr.polygon([P(u, 0.45), P(u + 0.013, 0.53), P(u + 0.026, 0.45)], fill=(255, 255, 255, 255))


def grand_reve(kind, apparait=0.1, y=0.17, taille=0.8):
    """Un rêve en grand au centre de l'image (gros plan sur un mur-écran, ou dans le ciel)."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.3))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        w, h = 430 * k * taille, 330 * k * taille
        cx, cy = W / 2, H * y
        a0, b0, a1, b1 = cx - w, cy - h, cx + w, cy + h
        fond = FONDS[kind]
        if kind != "soleil":
            dr.rectangle([a0 - 22, b0 - 22, a1 + 22, b1 + 22], fill=(90, 62, 52, 255))
            dr.rectangle([a0, b0, a1, b1], fill=fond + (255,))

        def XY(u, v):
            return (a0 + (a1 - a0) * u, b0 + (b1 - b0) * v)
        if kind == "loup":
            _loup_xy(dr, XY, t)
        else:
            _motif(dr, kind, lambda u: (a0 + (a1 - a0) * u, 0), lambda v: (0, b0 + (b1 - b0) * v), t,
                   max(4, (a1 - a0) * 0.035))
    return dessin


def ombres_aspirees(apparait=0.0):
    """Des fumées sombres venues de partout qui filent vers la tête de Mila (elle prend les cauchemars)."""

    def dessin(img, t, ctx):
        dr = ImageDraw.Draw(img, "RGBA")
        r = rng(77)
        cx, cy = W / 2, H * 0.36
        for i in range(36):
            ang = r.uniform(0, math.tau)
            ph = (t * 0.55 + r.uniform(0, 1)) % 1
            dist = 260 + (1 - ph) * r.uniform(500, 800)
            x, y = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist * 0.9
            R = 18 + 46 * (1 - ph)
            dr.ellipse([x - R, y - R, x + R, y + R], fill=(40, 16, 60, int(200 * min(1, ph * 3, (1 - ph) * 4))))
            dr.ellipse([x - R * 0.35, y - R * 0.35, x + R * 0.35, y + R * 0.35], fill=(255, 70, 70, int(160 * min(1, (1 - ph) * 4))))
    return dessin


# ---------------------------------------------------------------------- décors
DECORS = {
    "village": Village(),
    "marche": Rue(heure="jour", couleurs=((170, 230, 210), (255, 180, 160), (255, 236, 150), (200, 180, 240)),
                  sol=(170, 150, 140), seed=162),
    "grenier": Interieur(mur=(90, 110, 170), sol=(160, 110, 80), plafond=(130, 150, 200), motif_sol="parquet",
                         heure="nuit", seed=163, lampe_plafond=False,
                         objets=[("fenetre", 0.3), ("tableau", 0.75, (250, 200, 70)),
                                 ("lit", 0.72, 0.7, (250, 200, 70)), ("lampe", 0.08, 0.6, (255, 190, 140)),
                                 ("tapis", 0.45, 0.35, (200, 90, 110))]),
    "route": Exterieur("campagne", heure="nuit", herbe=(90, 150, 130), seed=164, arbres=4,
                       objets=[("lampadaire", 0.85, 0.5)]),
    "revele": Projecteur(couleur=(255, 120, 120), fond=(40, 14, 30)),
    "question": Projecteur(couleur=(160, 210, 255), fond=(20, 30, 60)),
}

DOUX = {"mila": "noir", "maire": "medailles", "rose": "gateaux"}
HABITUEL = {"mila": "loup", "maire": "medailles", "rose": "gateaux"}
VILLAGE_FOULE = [A("rose", 0.15, 0.55, pose="attente", face="emerveille", look=1, regard=(0.3, -1)),
                 A("jules", 0.85, 0.45, pose="montre", face="rire", look=-1, regard=(-0.2, -1))]

# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, chaque nuit, tes *rêves* s'affichent sur ta maison.", "village", cam="recul",
         trans="noir", sfx="whoosh", cible="rose", dessin=reves({"maire": "medailles", "rose": "gateaux"}),
         acteurs=[A("rose", 0.5, 0.4, pose="joie", face="emerveille", regard=(0, -1))]),
    Plan("Et tout le village peut les *voir*.", "village", cam="large", sfx="ding", fx=["poussiere"],
         dessin=reves({"maire": "medailles", "rose": "gateaux"}),
         acteurs=[A("rose", 0.2, 0.5, pose="joie", face="rire", look=1, regard=(0.4, -1)),
                  A("jules", 0.78, 0.45, pose="salue", face="content", look=-1, regard=(-0.3, -1))]),
    Plan("Chez Rose, des gâteaux qui volent. Chez le maire, des *médailles*.", "village", cam="travelling",
         sfx="pop", cible="maire", dessin=reves({"maire": "medailles", "rose": "gateaux"}),
         acteurs=[A("maire", 0.5, 0.4, pose="triomphe", face="fier"),
                  A("rose", 0.85, 0.5, pose="joie", face="heureux", look=-1)]),
    # --- Mila
    Plan("Mais chez Mila, onze ans, c'est toujours *pareil*.", "village", cam="large", trans="whip", sfx="battement",
         cible="mila", dessin=reves(HABITUEL),
         acteurs=[A("mila", 0.28, 0.55, pose="attente", face="triste", regard=(-0.3, -1))]),
    Plan("Un loup géant. Des flammes. Des *cris*.", "village", cam="gros", sfx="glitch", fx=["rouge", "tremble"],
         dessin=grand_reve("loup", 0.05, 0.15), cible="mila",
         acteurs=[A("mila", 0.5, 0.35, pose="peur", face="peur", tremble=0.5)]),
    Plan("Toutes les nuits, depuis *cinq ans*.", "grenier", cam="moyen", trans="flash", sfx="tic",
         compteur=(0, 1825, " NUITS"), couleur_texte=ROUGE,
         acteurs=[A("mila", 0.45, 0.35, pose="assis", face="vide", regard=(0.3, 0.2))]),
    Plan("Au marché, on change de trottoir quand elle passe.", "marche", cam="large", trans="whip", sfx="whoosh",
         acteurs=[A("mila", 0.45, 0.4, marche=True, vers=(0.55, 0.4), face="triste"),
                  A("rose", 0.25, 0.5, pose="recule", face="mefiant", look=1),
                  A("maire", 0.8, 0.55, pose="bras_croises", face="mefiant", look=-1)]),
    Plan("Jules hurle : la fille aux *cauchemars* !", "marche", cam="reaction", sfx="boum", cible="jules",
         acteurs=[A("jules", 0.62, 0.35, pose="montre", face="malicieux", look=-1, parle=True),
                  A("mila", 0.3, 0.4, pose="attente", face="gene", look=1)]),
    Plan("On dit qu'un enfant qui rêve ça cache un cœur *noir*.", "marche", cam="tres_gros", sfx="battement",
         fx=["noir_blanc"], cible="mila",
         acteurs=[A("mila", 0.4, 0.4, pose="pleure", face="pleure")]),
    # --- le bannissement
    Plan("Un soir, le maire réunit tout le village.", "village", cam="plongee_lente", trans="noir", sfx="tic",
         dessin=reves({"mila": "noir", "maire": "noir", "rose": "noir"}),
         acteurs=[A("maire", 0.5, 0.55, pose="triomphe", face="determine"),
                  A("rose", 0.2, 0.35, pose="attente", face="inquiet", look=1),
                  A("jules", 0.8, 0.3, pose="bras_croises", face="mefiant", look=-1)]),
    Plan("Elle nous fait peur. Elle doit *partir*.", "village", cam="gros", sfx="boum", fx=["rouge"], cible="maire",
         acteurs=[A("maire", 0.5, 0.55, pose="montre", face="colere", parle=True, look=-1)]),
    Plan("Personne ne la défend. Pas une seule main.", "village", cam="moyen", sfx="battement",
         acteurs=[A("rose", 0.3, 0.4, pose="bras_croises", face="gene", look=1),
                  A("jules", 0.5, 0.45, pose="bras_croises", face="mefiant", look=1),
                  A("mila", 0.75, 0.3, pose="attente", face="pleure", look=-1)]),
    Plan("Mila fait sa petite valise, sans un mot.", "grenier", cam="gros", trans="whip", sfx="pop",
         acteurs=[A("mila", 0.45, 0.3, pose="genoux", face="triste", regard=(0, 1))]),
    Plan("Et elle quitte le village, seule, dans la *nuit*.", "route", cam="travelling", trans="noir",
         sfx="whoosh", fx=["poussiere"],
         acteurs=[A("mila", 0.35, 0.3, marche=True, vers=(0.6, 0.55), face="triste", look=1)]),
    # --- le retournement
    Plan("Cette nuit-là, sa maison reste *noire*.", "village", cam="recul", trans="flash", sfx="tic", cible="rose",
         dessin=reves({"mila": "noir", "maire": "noir", "rose": "noir"}),
         acteurs=[A("rose", 0.2, 0.45, pose="attente", face="inquiet", regard=(0, -1))]),
    Plan("Puis, une à une, les autres maisons s'*allument*.", "village", cam="large", sfx="glitch",
         dessin=reves({"mila": "noir", "maire": "loup", "rose": "loup"}, allume={"rose": 0.25, "maire": 0.6}),
         acteurs=[A("rose", 0.2, 0.45, pose="attente>choc", face="inquiet>choc", a=0.3, regard=(0.4, -1))]),
    Plan("Des loups. Des flammes. Des *cris* partout.", "village", cam="recul", sfx="boum", cible="jules",
         fx=["rouge", "clignote", "tremble"], dessin=reves({"mila": "noir", "maire": "loup", "rose": "loup"}),
         acteurs=[A("rose", 0.25, 0.45, pose="mains_tete", face="horreur"),
                  A("jules", 0.7, 0.4, pose="peur", face="peur", look=-1, tremble=0.6)]),
    Plan("Tout le village se réveille en *hurlant*.", "village", cam="reaction", sfx="glitch", cible="jules",
         fx=["tremble"], acteurs=[A("jules", 0.5, 0.4, pose="mains_tete", face="horreur", parle=True, tremble=0.5)]),
    Plan("Et sur la maison du maire, il y a *le loup*.", "village", cam="gros", trans="whip", sfx="battement",
         dessin=grand_reve("loup", 0.3, 0.15), cible="maire",
         acteurs=[A("maire", 0.5, 0.4, pose="debout>choc", face="choc", a=0.5, regard=(0, -1))]),
    Plan("Le même loup. Celui de *Mila*.", "village", cam="tres_gros", sfx="boum", fx=["rouge"], cible="maire",
         acteurs=[A("maire", 0.5, 0.4, pose="mains_tete", face="horreur", tremble=0.4)]),
    Plan("Ces cauchemars n'ont jamais été les *siens*.", "revele", cam="moyen", trans="flash", sfx="boum",
         acteurs=[A("mila", 0.5, 0.3, pose="attente", face="triste")]),
    Plan("Chaque nuit, Mila prenait les leurs, pour qu'ils dorment *en paix*.", "revele", cam="gros",
         sfx="whoosh", dessin=ombres_aspirees(), cible="mila",
         acteurs=[A("mila", 0.5, 0.3, pose="attente", face="endormi", etiquette="ATTRAPE-RÊVES",
                    couleur_etiquette=OR)]),
    # --- la fin
    Plan("Loin, au bord de la route, Mila s'endort enfin.", "route", cam="moyen", trans="noir", sfx="tic",
         acteurs=[A("mila", 0.45, 0.35, pose="assis", face="endormi")]),
    Plan("Et dans le ciel s'allume son premier vrai rêve. Un *soleil*.", "route", cam="recul", sfx="ding",
         fx=["lumiere"], dessin=grand_reve("soleil", 0.3, 0.2, 1.0), cible="mila",
         acteurs=[A("mila", 0.45, 0.35, pose="assis", face="heureux", aura=(255, 220, 140))]),
    Plan("Et toi, tu la laisserais *revenir* ?", "question", cam="zoom", trans="noir", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR, cible="mila",
         acteurs=[A("mila", 0.5, 0.3, pose="attente", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #16 : Les Cauchemars",
    "file": "DansCeMonde-016-LesCauchemars.mp4",
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, tes rêves s'affichent sur ta maison 🐺",
    "caption": ("Dans ce monde, chaque nuit, tes rêves s'affichent sur ta maison… et tout le village peut les voir. "
                "Mila n'affichait que des cauchemars. Ils l'ont chassée. Ils n'auraient jamais dû. "
                "Et toi, tu la laisserais revenir ? 🐺 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
