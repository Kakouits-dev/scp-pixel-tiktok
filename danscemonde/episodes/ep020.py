"""Dans ce monde... #20 : « Le Marché des Souvenirs ».
Règle : tes souvenirs se vendent au marché, en bocaux ; un souvenir vendu, tu l'oublies pour toujours.
Nino, douze ans, vend chaque samedi ses souvenirs pour payer les soins de sa mamie Jo, qui oublie tout.
Une mystérieuse acheteuse en noir n'achète que ses souvenirs avec Mamie, et Mamie va de mieux en mieux.
Quand il vend le dernier (son premier mot : « Mamie »), il reconnaît la bague : l'acheteuse, c'est Mamie Jo.
Elle rachetait les souvenirs avec ses propres économies (l'argent des soins, c'était le sien) et chaque
nuit elle en ouvrait un pour se souvenir de lui. Ce soir, c'est Nino qui a tout oublié : elle lui tend
le premier bocal, « il était une fois, toi ».
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Exterieur, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, rgba, shade, mix, rng, clamp, back_out, ease, grad_v, add_glow,
                  multiply_light, text_layer, paste_c, toward_vp, lerp, place)
from film import Plan, A

OR = (255, 214, 64)
AMBRE = (255, 180, 90)
TURQ = (120, 230, 220)
ROUGE = (255, 96, 96)
MAUVE = (200, 160, 255)

JARS = [(255, 180, 90), (120, 230, 220), (255, 130, 180), (180, 150, 255), (170, 240, 130), (255, 220, 120)]

# ---------------------------------------------------------------------- personnages
CAST = {
    "nino": Perso("Nino", cheveux="touffe", couleur_cheveux=(40, 30, 30), accessoire="sac",
                  couleur_acc=(240, 140, 50), taille=0.82),
    "mamie": Perso("Mamie Jo", cheveux="chignon", couleur_cheveux=(235, 232, 240), lunettes=True,
                   accessoire="echarpe", couleur_acc=(60, 150, 140), taille=0.88),
    # la même Mamie Jo, déguisée : grand chapeau noir et cape noire
    "acheteuse": Perso("L'acheteuse", cheveux="chauve", accessoire="cape", couleur_acc=(40, 34, 56),
                       chapeau="chapeau", couleur_chapeau=(30, 26, 40), taille=0.88),
    "marchand": Perso("Le marchand", cheveux="pic", couleur_cheveux=(200, 90, 40), accessoire="tablier",
                      couleur_acc=(120, 80, 160), lunettes=True),
}


# ---------------------------------------------------------------------- décors sur mesure
class MarcheBocaux(Decor):
    """Le marché des souvenirs au crépuscule : ciel violet-orangé, étals à auvents rayés,
    étagères de bocaux lumineux de toutes les couleurs, guirlandes, comptoir central plein de bocaux."""

    def __init__(self, heure="soir", seed=201):
        super().__init__(heure, seed)
        self.light = (255, 200, 170)

    def jar(self, x, y, s, col):
        d = self.canvas()
        d.rounded_rectangle([x - 26 * s, y - 70 * s, x + 26 * s, y], radius=12 * s, fill=rgba(mix(col, (255, 255, 255), 0.25)))
        d.rounded_rectangle([x - 20 * s, y - 60 * s, x + 20 * s, y - 8 * s], radius=9 * s, fill=rgba(col))
        d.rectangle([x - 22 * s, y - 84 * s, x + 22 * s, y - 70 * s], fill=rgba((150, 100, 60)))
        self.glows.append((x, y - 35 * s, 40 * s, col))

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (50, 30, 90)), (0.25, (120, 60, 130)), (0.4, (240, 130, 110)),
                                   (0.45, (255, 190, 130)), (1, (120, 70, 80))])
        r = rng(self.seed)
        for _ in range(50):
            add_glow(a, r.uniform(0, BW), r.uniform(0, HORIZON - 600), r.uniform(3, 6), (255, 240, 255), 0.8)
        add_glow(a, VPX, HORIZON - 80, 500, (255, 170, 110), 0.8)
        d = self.canvas()
        # sol pavé
        d.polygon([(0, HORIZON), (BW, HORIZON), (BW, BH), (0, BH)], fill=rgba((150, 110, 110)))
        for k in range(-12, 13):
            d.line([VPX + k * 40, HORIZON, VPX + k * 300, BH], fill=rgba((125, 90, 95)), width=4)
        y, step = HORIZON, 30
        while y < BH:
            d.line([0, y, BW, y], fill=rgba((125, 90, 95)), width=4)
            step *= 1.3
            y += step
        self.flush()
        # étals des deux côtés, du fond vers l'avant
        stripes = [((230, 70, 90), (255, 240, 225)), ((60, 150, 160), (255, 240, 225)),
                   ((240, 170, 60), (255, 245, 230)), ((140, 90, 180), (255, 240, 230))]
        for side in (-1, 1):
            for i, k in enumerate((0.78, 0.62, 0.42, 0.12)):
                xo = VPX + side * 1150
                fx, fy = toward_vp(xo, BH + 100, k)
                s = 1 - k
                w = 520 * s
                x0, x1 = (fx - w, fx + w * 0.2) if side < 0 else (fx - w * 0.2, fx + w)
                top = fy - 900 * s
                self.box(x0, top + 160 * s, x1, fy, (120, 80, 60), k=0.04)
                d = self.canvas()
                d.rectangle([x0 + 20 * s, top + 200 * s, x1 - 20 * s, fy - 300 * s], fill=rgba((60, 40, 50)))
                # étagères de bocaux
                for row in range(3):
                    yy = top + 330 * s + row * 170 * s
                    d = self.canvas()
                    d.rectangle([x0 + 20 * s, yy, x1 - 20 * s, yy + 14 * s], fill=rgba((170, 120, 80)))
                    n = max(2, int((x1 - x0) / (70 * s)))
                    for j in range(n):
                        jx = lerp(x0 + 50 * s, x1 - 50 * s, j / max(1, n - 1))
                        self.jar(jx, yy, s * 0.9, JARS[(i + j + row) % len(JARS)])
                # auvent rayé
                c1, c2 = stripes[(i + (side > 0)) % 4]
                d = self.canvas()
                nst = 7
                for j in range(nst):
                    sx0 = lerp(x0 - 30 * s, x1 + 30 * s, j / nst)
                    sx1 = lerp(x0 - 30 * s, x1 + 30 * s, (j + 1) / nst)
                    d.polygon([(sx0, top), (sx1, top), (sx1 + 10 * s, top + 180 * s), (sx0 + 10 * s, top + 180 * s)],
                              fill=rgba(c1 if j % 2 == 0 else c2))
                    d.pieslice([sx0 + 10 * s, top + 140 * s, sx1 + 10 * s, top + 220 * s], 0, 180,
                               fill=rgba(c1 if j % 2 == 0 else c2))
        self.flush()
        # guirlandes au-dessus de l'allée
        for row in range(3):
            yb = HORIZON - 700 + row * 260
            pts = [(lerp(-40, BW + 40, i / 14), yb + 120 * math.sin(i / 14 * math.pi)) for i in range(15)]
            d = self.canvas()
            d.line(pts, fill=rgba((50, 30, 50)), width=4)
            for i, (px, py) in enumerate(pts):
                c = JARS[(i + row) % len(JARS)]
                d.ellipse([px - 12, py - 4, px + 12, py + 22], fill=rgba(c))
                self.glows.append((px, py + 8, 40, c))
        # comptoir central du marchand
        fx, fy, s = place(0.5, 0.86)
        self.ground_shadow(fx, fy, 420 * s, 50 * s)
        self.box(fx - 380 * s, fy - 300 * s, fx + 380 * s, fy, (150, 90, 70), k=0.05)
        d = self.canvas()
        d.rectangle([fx - 380 * s, fy - 300 * s, fx + 380 * s, fy - 270 * s], fill=rgba((200, 140, 90)))
        for j in range(8):
            self.jar(fx - 320 * s + j * 91 * s, fy - 300 * s, s * 1.3, JARS[j % len(JARS)])
        self.flush()
        for (gx, gy, gr, gc) in list(self.glows):
            add_glow(self.a, gx, gy, gr * 2.2, gc, 0.35)
        multiply_light(self.a, VPX, HORIZON, 1700, self.light, 0.18)


# ---------------------------------------------------------------------- objets dessinés
def bocal(titre, couleur=AMBRE, motif="crepe", apparait=0.05, prix=None):
    """Un grand bocal lumineux en haut de l'écran, avec le souvenir dedans et son étiquette."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.35))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.155
        w, h = 185 * k, 225 * k
        pulse = 0.5 + 0.5 * math.sin(t * 4)
        for g in range(6, 0, -1):
            rr = 1 + g * 0.09
            dr.ellipse([cx - w * rr * 1.1, cy - h * rr, cx + w * rr * 1.1, cy + h * rr],
                       fill=couleur + (int(14 + 6 * pulse),))
        dr.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], radius=int(70 * k + 1),
                             fill=mix(couleur, (255, 255, 255), 0.55) + (235,), outline=(250, 250, 255, 255), width=8)
        dr.rounded_rectangle([cx - w * 0.82, cy - h * 0.78, cx + w * 0.82, cy + h * 0.86], radius=int(50 * k + 1),
                             fill=couleur + (255,))
        dr.rectangle([cx - w * 0.9, cy - h - 50 * k, cx + w * 0.9, cy - h + 6], fill=(150, 100, 60, 255))
        if k < 0.9:
            return
        # le souvenir dans le bocal
        if motif == "crepe":
            for j in range(4):
                yy = cy + 60 - j * 30
                dr.ellipse([cx - 120, yy - 22, cx + 120, yy + 22], fill=(250, 200, 110, 255), outline=(200, 140, 60, 255),
                           width=4)
            dr.ellipse([cx - 40, cy - 70, cx + 40, cy - 40], fill=(255, 245, 230, 255))
        elif motif == "coeur":
            s = 90 + 8 * pulse
            dr.ellipse([cx - s, cy - s * 0.7, cx, cy + s * 0.3], fill=(255, 80, 120, 255))
            dr.ellipse([cx, cy - s * 0.7, cx + s, cy + s * 0.3], fill=(255, 80, 120, 255))
            dr.polygon([(cx - s, cy - s * 0.1), (cx + s, cy - s * 0.1), (cx, cy + s * 1.1)], fill=(255, 80, 120, 255))
        elif motif == "vague":
            for j in range(3):
                yy = cy + j * 55 - 30
                dr.arc([cx - 150, yy - 40, cx, yy + 40], 200, 340, fill=(250, 255, 255, 255), width=12)
                dr.arc([cx, yy - 40, cx + 150, yy + 40], 200, 340, fill=(250, 255, 255, 255), width=12)
        # étiquette
        lay = text_layer(titre, 64, fill=(70, 40, 30), stroke=(252, 238, 190), sw=0, shadow=False, max_w=w * 2.2)
        lw, lh = lay.width / 2 + 30, lay.height / 2 + 14
        ly = cy + h * 0.55
        dr.rounded_rectangle([cx - lw, ly - lh, cx + lw, ly + lh], radius=14, fill=(252, 238, 190, 255),
                             outline=(150, 110, 60, 255), width=5)
        paste_c(img, lay, cx, ly)
        if prix and t > apparait + 0.4:
            kk = back_out(clamp((t - apparait - 0.4) / 0.25))
            from core import scaled
            tam = text_layer(prix, 90, fill=ROUGE, stroke=(255, 255, 255))
            paste_c(img, scaled(tam, 0.4 + 0.6 * kk), cx + w * 0.7, cy - h * 0.05)
    return dessin


def bague(apparait=0.1):
    """Gros plan dessiné : la main ridée et la bague verte que Nino connaît."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.3))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.15
        s = k * 0.8
        dr.rounded_rectangle([cx - 150 * s, cy - 40 * s, cx + 150 * s, cy + 160 * s], radius=int(60 * s + 1),
                             fill=(250, 236, 222, 255), outline=(38, 30, 50, 255), width=8)
        for j in range(4):
            fx = cx - 110 * s + j * 72 * s
            dr.rounded_rectangle([fx - 28 * s, cy - 200 * s, fx + 28 * s, cy], radius=int(26 * s + 1),
                                 fill=(250, 236, 222, 255), outline=(38, 30, 50, 255), width=8)
            for l in range(2):
                yy = cy - 150 * s + l * 50 * s
                dr.arc([fx - 18 * s, yy - 8 * s, fx + 18 * s, yy + 8 * s], 200, 340, fill=(190, 160, 150, 255),
                       width=4)
        rx = cx - 38 * s
        dr.rectangle([rx - 32 * s, cy - 70 * s, rx + 32 * s, cy - 50 * s], fill=(240, 200, 80, 255))
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        dr.ellipse([rx - 30 * s, cy - 110 * s, rx + 30 * s, cy - 50 * s], fill=(60, 200, 160, 255),
                   outline=(240, 200, 80, 255), width=6)
        dr.ellipse([rx - 60 * s, cy - 140 * s, rx + 60 * s, cy - 20 * s], outline=(120, 255, 210, int(120 * pulse)),
                   width=6)
    return dessin


# ---------------------------------------------------------------------- décors
DECORS = {
    "marche": MarcheBocaux(),
    "chambre": Interieur(mur=(160, 196, 170), sol=(130, 90, 110), plafond=(230, 220, 200), motif_sol="moquette",
                         heure="soir", seed=202,
                         objets=[("fenetre", 0.22), ("tableau", 0.62, (240, 150, 120)), ("horloge", 0.85),
                                 ("lit", 0.76, 0.72, (60, 150, 140)), ("lampe", 0.1, 0.6),
                                 ("plante", 0.93, 0.5), ("tapis", 0.45, 0.3, (230, 170, 90))]),
    "chambre_nuit": Interieur(mur=(90, 120, 130), sol=(80, 60, 90), plafond=(70, 80, 100), motif_sol="moquette",
                              heure="nuit", lampe_plafond=False, seed=203,
                              objets=[("fenetre", 0.22), ("tableau", 0.62, (240, 150, 120)), ("horloge", 0.85),
                                      ("lit", 0.76, 0.72, (60, 150, 140)), ("lampe", 0.1, 0.6),
                                      ("tapis", 0.45, 0.3, (230, 170, 90))]),
    "plage": Exterieur("plage", heure="jour", seed=204),
    "bocal": Projecteur(couleur=(255, 190, 110), fond=(70, 34, 30)),
    "bocal2": Projecteur(couleur=(140, 230, 230), fond=(20, 50, 60)),
    "bague": Projecteur(couleur=(150, 255, 210), fond=(20, 40, 40)),
    "question": Projecteur(couleur=(255, 170, 200), fond=(50, 20, 50)),
}

# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, tes souvenirs se *vendent* au marché.", "marche", cam="recul", trans="noir", sfx="ding",
         fx=["poussiere"], cible="marchand", texte_ecran="À VENDRE", couleur_texte=OR,
         acteurs=[A("marchand", 0.5, 0.55, pose="montre", face="malicieux", look=1, parle=True)]),
    Plan("Un souvenir vendu, et tu l'oublies pour *toujours*.", "bocal", cam="large", trans="flash", sfx="boum",
         fx=["tremble"], dessin=bocal("VENDU", AMBRE, "coeur", 0.05), cible="marchand",
         acteurs=[A("marchand", 0.5, 0.45, pose="tend", face="mefiant", look=1)]),
    # --- Nino et Mamie
    Plan("Nino, douze ans, a besoin d'*argent*. Vite.", "chambre", cam="moyen", trans="whip", sfx="whoosh",
         cible="nino",
         acteurs=[A("nino", 0.35, 0.3, pose="reflechit", face="inquiet", look=1)]),
    Plan("Sa mamie Jo est malade. Elle *oublie* tout.", "chambre", cam="large", trans="coupe", sfx="tic",
         acteurs=[A("mamie", 0.65, 0.45, pose="assis", face="vide", look=-1),
                  A("nino", 0.3, 0.3, pose="tend", face="triste", look=1)]),
    Plan("Certains soirs, même son *prénom* à lui.", "chambre", cam="reaction", sfx="battement", cible="nino",
         acteurs=[A("mamie", 0.65, 0.45, pose="assis", face="mefiant", look=-1, parle=True),
                  A("nino", 0.3, 0.3, pose="debout", face="pleure", look=1)]),
    Plan("Ses soins coûtent cher. Alors Nino vend ses *souvenirs*.", "marche", cam="travelling", trans="whip",
         sfx="whoosh", fx=["poussiere"], cible="nino",
         acteurs=[A("nino", 0.2, 0.25, marche=True, vers=(0.45, 0.35), face="determine", look=1),
                  A("marchand", 0.62, 0.5, pose="salue", face="content", look=-1)]),
    Plan("Et chaque samedi, une acheteuse en *noir* l'attend.", "marche", cam="zoom", trans="coupe",
         sfx="battement", cible="acheteuse",
         acteurs=[A("acheteuse", 0.7, 0.45, pose="attente", face="mefiant", look=-1),
                  A("nino", 0.3, 0.3, pose="debout", face="choc", look=1)]),
    Plan("Elle n'achète qu'une chose : ses souvenirs avec *Mamie*.", "marche", cam="gros", trans="flash",
         sfx="pop", cible="acheteuse",
         acteurs=[A("acheteuse", 0.6, 0.4, pose="tend", face="triste", look=-1, parle=True)]),
    # --- les souvenirs partent
    Plan("Les crêpes du dimanche. *Vendu*.", "bocal", cam="recul", trans="zoom", sfx="ding", fx=["billets"],
         dessin=bocal("CRÊPES", AMBRE, "crepe", 0.05, "VENDU"), cible="nino",
         acteurs=[A("nino", 0.5, 0.4, pose="donne", face="triste", look=1)]),
    Plan("Le jour où elle lui a appris à nager. *Vendu*.", "plage", cam="moyen", trans="flash", sfx="whoosh",
         fx=["sepia"],
         acteurs=[A("mamie", 0.4, 0.3, pose="joie", face="rire", look=1, opacite="1>0.05"),
                  A("nino", 0.62, 0.3, pose="joie", face="heureux", look=-1, taille=0.8, saut=True)]),
    Plan("Bocal après bocal, Nino *oublie* sa mamie.", "marche", cam="tres_gros", trans="coupe", sfx="glitch",
         fx=["clignote"], cible="nino",
         acteurs=[A("nino", 0.45, 0.3, pose="debout", face="triste>vide", a=0.5, look=1)]),
    Plan("Mais elle, étrangement, va de mieux en *mieux*.", "chambre", cam="plongee_lente", trans="whip",
         sfx="ding", fx=["coeurs"], cible="mamie",
         acteurs=[A("mamie", 0.6, 0.4, pose="joie", face="heureux", look=-1, saut=True),
                  A("nino", 0.3, 0.3, pose="hausse", face="gene", look=1)]),
    Plan("Elle rit. Elle l'appelle de nouveau par son *prénom*.", "chambre", cam="gros", trans="coupe",
         sfx="pop", cible="mamie",
         acteurs=[A("mamie", 0.6, 0.4, pose="salue", face="rire", look=-1, parle=True,
                    etiquette="NINO !", couleur_etiquette=OR)]),
    # --- le dernier bocal
    Plan("Il ne reste à Nino qu'un seul souvenir d'elle.", "marche", cam="recul", trans="noir", sfx="tic",
         cible="nino",
         acteurs=[A("nino", 0.45, 0.35, pose="donne", face="inquiet", look=1),
                  A("acheteuse", 0.72, 0.45, pose="attente", face="neutre", look=-1)]),
    Plan("Son tout premier mot. C'était *Mamie*.", "bocal2", cam="moyen", trans="zoom", sfx="battement",
         dessin=bocal("MAMIE", TURQ, "coeur", 0.05), cible="nino",
         acteurs=[A("nino", 0.5, 0.45, pose="debout", face="pleure", regard=(0, -0.6))]),
    Plan("Il le pose. La main de l'acheteuse *tremble*.", "marche", cam="travelling", trans="coupe", sfx="pop",
         cible="acheteuse",
         acteurs=[A("nino", 0.35, 0.35, pose="donne", face="triste", look=1),
                  A("acheteuse", 0.62, 0.42, pose="tend", face="pleure", look=-1, tremble=0.5)]),
    Plan("Une main ridée. Et une bague qu'il *connaît*.", "bague", cam="reaction", trans="flash", sfx="ding",
         dessin=bague(0.08), cible="nino",
         acteurs=[A("nino", 0.5, 0.45, pose="debout>choc", a=0.55, face="mefiant>choc", regard=(0, -0.6))]),
    # --- le retournement
    Plan("Nino soulève le chapeau. C'est Mamie *Jo*.", "marche", cam="gros", trans="flash", sfx="boum",
         fx=["tremble"], cible="mamie",
         acteurs=[A("nino", 0.32, 0.35, pose="choc", face="horreur", look=1),
                  A("mamie", 0.6, 0.42, pose="pleure", face="pleure", look=-1)]),
    Plan("Elle rachetait ses souvenirs avec ses propres *économies*.", "marche", cam="travelling", trans="whip",
         sfx="whoosh", fx=["billets"], cible="mamie",
         acteurs=[A("mamie", 0.58, 0.42, pose="donne", face="triste", look=-1, parle=True),
                  A("nino", 0.3, 0.35, pose="recule", face="choc", look=1)]),
    Plan("L'argent qui payait ses soins, c'était le *sien*.", "bocal", cam="zoom", trans="coupe", sfx="glitch",
         fx=["clignote"], compteur=(0, 2400, " €"), couleur_texte=OR, cible="nino",
         acteurs=[A("nino", 0.5, 0.4, pose="mains_tete", face="horreur", look=1, tremble=0.3)]),
    Plan("Chaque nuit, elle ouvrait un bocal pour se souvenir de *lui*.", "chambre_nuit", cam="recul",
         trans="noir", sfx="battement", fx=["poussiere"], cible="mamie",
         acteurs=[A("mamie", 0.45, 0.35, pose="tend", face="heureux", look=1, aura=TURQ)]),
    Plan("Ce soir, c'est Nino qui ne se souvient plus d'*elle*.", "chambre_nuit", cam="tres_gros", trans="flash",
         sfx="tic", cible="nino",
         acteurs=[A("nino", 0.45, 0.3, pose="attente", face="vide", look=1),
                  A("mamie", 0.7, 0.4, pose="attente", face="triste", look=-1)]),
    Plan("Alors elle lui tend le premier bocal : il était une fois *toi*.", "chambre_nuit", cam="moyen",
         trans="coupe", sfx="ding", fx=["lumiere"], cible="mamie",
         acteurs=[A("mamie", 0.62, 0.4, pose="donne", face="content", look=-1, parle=True, aura=AMBRE),
                  A("nino", 0.35, 0.32, pose="tend", face="emerveille", look=1)]),
    Plan("Et toi, quel souvenir ne vendrais-tu *jamais* ?", "question", cam="gros", trans="noir", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR, cible="nino",
         acteurs=[A("nino", 0.5, 0.35, pose="attente", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #20 : Le Marché des Souvenirs",
    "file": "DansCeMonde-020-LeMarcheDesSouvenirs.mp4",
    "voice": "Orus",
    "musique": "triste",
    "tiktok_title": "Dans ce monde, tes souvenirs se vendent 🫙",
    "caption": ("Dans ce monde, tes souvenirs se vendent au marché, et un souvenir vendu est oublié pour toujours. "
                "Nino vend les siens pour sauver sa mamie… mais qui les achète ? "
                "Et toi, quel souvenir ne vendrais-tu jamais ? 👀 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
