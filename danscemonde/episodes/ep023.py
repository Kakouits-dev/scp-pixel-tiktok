"""Dans ce monde... #23 : « Le Murmure ».
Règle : chaque fois que quelqu'un dit ton prénom, tu l'entends, où que tu sois (plus la voix est proche, plus
c'est fort).
Ava, la star du lycée, entend son prénom mille fois par jour. Nils, lui, ne l'entend jamais, même son père
l'appelle « toi ». Sauf une fois par nuit, à trois heures pile : une voix de vieil homme murmure « Nils... pardon »,
depuis quinze ans. Il suit la voix jusqu'à la maison d'à côté, celle de Monsieur Albin, le vieux grincheux qui lui
crie dessus depuis toujours. Dedans, des centaines de photos de Nils : Albin est son grand-père, chassé par le père
à sa naissance et déclaré mort ; il a acheté la maison voisine pour le voir grandir, et criait pour ne pas être
chassé encore. Nils le serre dans ses bras et murmure « Papi ».
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Projecteur, SKIES
from core import (BW, BH, W, H, HORIZON, VPX, rgba, shade, mix, rng, clamp, back_out, grad_v, add_glow,
                  multiply_light, text_layer, paste_c, scaled, lerp, toward_vp)
from film import Plan, A

OR = (255, 214, 64)
CYAN = (120, 235, 255)
NILS_CHEVEUX = (70, 110, 200)

# ---------------------------------------------------------------------- personnages
CAST = {
    "nils": Perso("Nils", cheveux="meche", couleur_cheveux=NILS_CHEVEUX, accessoire="echarpe",
                  couleur_acc=(250, 150, 60)),
    "pere": Perso("Le père", cheveux="court", couleur_cheveux=(70, 55, 45), accessoire="cravate",
                  couleur_acc=(60, 70, 90)),
    "albin": Perso("Monsieur Albin", cheveux="touffe", couleur_cheveux=(235, 235, 240), lunettes=True,
                   accessoire="echarpe", couleur_acc=(140, 40, 50), chapeau="bonnet",
                   couleur_chapeau=(90, 110, 80), taille=0.9),
    "ava": Perso("Ava", cheveux="queue", couleur_cheveux=(250, 200, 80), accessoire="collier",
                 couleur_acc=(255, 110, 180)),
    "eleve1": Perso("Élève", cheveux="boucles", couleur_cheveux=(40, 30, 30), chapeau="casquette",
                    couleur_chapeau=(230, 70, 70)),
    "eleve2": Perso("Élève 2", cheveux="long", couleur_cheveux=(150, 60, 40), accessoire="sac",
                    couleur_acc=(90, 170, 120)),
}


# ---------------------------------------------------------------------- décors sur mesure
class CourLycee(Decor):
    """La cour du lycée en plein soleil : façade ocre avec horloge, marquages colorés au sol, arbres."""

    def __init__(self, heure="jour", seed=231):
        super().__init__(heure, seed)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (90, 190, 240)), (0.5, (170, 225, 245)), (1, (255, 235, 200))])
        add_glow(a, BW * 0.2, 330, 260, (255, 250, 225), 1.0)
        d = self.canvas()
        sol = (150, 160, 180)
        d.rectangle([0, 1440, BW, BH], fill=rgba(sol))
        # marquages au sol
        for k, col in enumerate(((255, 120, 120), (255, 210, 90), (110, 200, 255))):
            yy = 1700 + k * 260
            d.line([0, yy, BW, yy + 40], fill=rgba(col), width=10)
        d.ellipse([VPX - 360, 1900, VPX + 360, 2160], outline=rgba((255, 255, 255)), width=10)
        # le bâtiment
        L, R, T, B = 60, BW - 60, 520, 1450
        mur = (240, 175, 110)
        self.box(L, T, R, B, mur, k=0.02)
        d = self.canvas()
        d.polygon([(L - 40, T), (R + 40, T), (R - 60, T - 150), (L + 60, T - 150)], fill=rgba((200, 90, 80)))
        for row in range(3):
            for c in range(6):
                x0 = L + 70 + c * 240
                y0 = T + 170 + row * 250
                if row == 2 and c in (2, 3):
                    continue
                d.rectangle([x0, y0, x0 + 150, y0 + 170], fill=rgba((250, 240, 225)))
                d.rectangle([x0 + 12, y0 + 12, x0 + 138, y0 + 158], fill=rgba((120, 180, 220)))
                d.line([x0 + 75, y0 + 12, x0 + 75, y0 + 158], fill=rgba((250, 240, 225)), width=8)
        # grande porte
        d.rectangle([VPX - 190, B - 330, VPX + 190, B], fill=rgba((110, 70, 60)))
        d.rectangle([VPX - 170, B - 310, VPX + 170, B], fill=rgba((150, 95, 70)))
        d.line([VPX, B - 310, VPX, B], fill=rgba((110, 70, 60)), width=8)
        lay = text_layer("LYCÉE", 90, fill=(255, 250, 240), stroke=(170, 80, 60), sw=6, shadow=False)
        self.img.alpha_composite(lay, (int(VPX - lay.width / 2), T + 30))
        self.flush()
        self.sphere(VPX, T - 60, 70, (250, 245, 230), gloss=0.4)
        d = self.canvas()
        d.ellipse([VPX - 70, T - 130, VPX + 70, T + 10], outline=rgba((90, 60, 50)), width=10)
        d.line([VPX, T - 60, VPX, T - 110], fill=rgba((40, 30, 40)), width=8)
        d.line([VPX, T - 60, VPX + 35, T - 45], fill=rgba((40, 30, 40)), width=8)
        for x, y, s in ((120, 1950, 1.2), (BW - 120, 1950, 1.2)):
            self.tree(x, y, s, col=(110, 190, 90))
        multiply_light(self.a, VPX, 1100, 1700, self.light, 0.12)


class Impasse(Decor):
    """L'impasse : la maison bleue de Nils à gauche, celle de Monsieur Albin à droite (vert sapin, lierre,
    une fenêtre allumée la nuit), une haie entre les deux, un réverbère."""

    def __init__(self, heure="nuit", seed=232):
        super().__init__(heure, seed)

    def build(self):
        a = self.a
        nuit = self.heure == "nuit"
        a[:, :] = grad_v(BW, BH, SKIES["nuit"] if nuit else
                         [(0, (120, 185, 235)), (0.6, (200, 225, 240)), (1, (250, 225, 200))])
        r = rng(self.seed)
        if nuit:
            for _ in range(150):
                add_glow(a, r.uniform(0, BW), r.uniform(0, 900), r.uniform(3, 7), (255, 255, 255), 0.9)
            add_glow(a, BW * 0.22, 330, 80, (255, 250, 225), 1.6)
        d = self.canvas()
        k = -0.5 if nuit else 0.0
        # trottoir et route
        d.rectangle([0, 1440, BW, BH], fill=rgba(shade((175, 165, 160), k)))
        d.rectangle([0, 2350, BW, BH], fill=rgba(shade((90, 90, 105), k)))
        for yy in range(1500, 2350, 110):
            d.line([0, yy, BW, yy], fill=rgba(shade((150, 140, 140), k)), width=4)
        houses = ((60, 760, (90, 140, 215)), (860, 1560, (70, 130, 95)))
        for i, (x0, x1, col) in enumerate(houses):
            c = shade(col, k)
            self.box(x0, 760, x1, 1460, c, k=0.03)
            d = self.canvas()
            d.polygon([(x0 - 50, 770), (x1 + 50, 770), ((x0 + x1) / 2, 470)], fill=rgba(shade((170, 80, 70), k)))
            cx = (x0 + x1) / 2
            d.rectangle([cx - 80, 1160, cx + 80, 1460], fill=rgba(shade((120, 80, 60), k)))
            d.ellipse([cx + 40, 1300, cx + 60, 1320], fill=rgba((240, 200, 90)))
            for wxx in (x0 + 80, x1 - 250):
                lit = nuit and i == 1 and wxx == x1 - 250
                wc = (255, 200, 120) if lit else shade((140, 190, 225), k - 0.1)
                d.rectangle([wxx, 860, wxx + 170, 1060], fill=rgba(shade((245, 240, 230), k)))
                d.rectangle([wxx + 12, 872, wxx + 158, 1048], fill=rgba(wc))
                d.line([wxx + 85, 872, wxx + 85, 1048], fill=rgba(shade((245, 240, 230), k)), width=8)
                if lit:
                    self.glows.append((wxx + 85, 960, 130, (255, 200, 120)))
            if i == 1:   # le lierre
                for _ in range(26):
                    yy = r.uniform(780, 1440)
                    xx = x0 + 10 + r.uniform(0, 60) if r.random() < 0.6 else x1 - r.uniform(10, 70)
                    self.flush()
                    self.sphere(xx, yy, r.uniform(22, 38), shade((60, 140, 70), k + r.uniform(-0.1, 0.1)),
                                gloss=0.1)
        if nuit:
            self.glow(1560 - 165, 960, 260, (255, 190, 110), 0.7)
        # la haie entre les deux maisons
        for xx in range(700, 940, 40):
            self.sphere(xx, 1420, 60, shade((70, 150, 80), k), gloss=0.1)
        self.lamp_post(VPX, 1520, 0.9, (255, 210, 140) if nuit else (250, 240, 220))
        multiply_light(self.a, VPX, 1300, 1500, self.light, 0.25 if nuit else 0.1)


class ChambreNils(Interieur):
    """La chambre de Nils : le réveil rouge qui affiche 03:00, un poster de fusée."""

    def o_reveil(self, x, depth=0.6, *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.box(fx - 110 * s, fy - 260 * s, fx + 110 * s, fy, (120, 80, 60), k=0.06)
        d = self.canvas()
        d.rounded_rectangle([fx - 95 * s, fy - 400 * s, fx + 95 * s, fy - 265 * s], radius=int(20 * s),
                            fill=rgba((25, 20, 30)))
        lay = text_layer("03:00", int(80 * s), fill=(255, 60, 60), stroke=(25, 20, 30), sw=0, shadow=False)
        self.img.alpha_composite(lay, (int(fx - lay.width / 2), int(fy - 332 * s - lay.height / 2)))
        self.glows.append((fx, fy - 332 * s, 90 * s, (255, 60, 60)))
        self.glow(fx, fy - 332 * s, 200 * s, (255, 60, 60), 0.35)

    def o_poster(self, x, *_):
        cx = self.wx(x)
        d = self.canvas()
        d.rectangle([cx - 110, 600, cx + 110, 900], fill=rgba((40, 50, 110)))
        d.polygon([(cx, 640), (cx + 40, 760), (cx - 40, 760)], fill=rgba((240, 240, 250)))
        d.rectangle([cx - 40, 760, cx + 40, 830], fill=rgba((220, 80, 70)))
        d.polygon([(cx - 30, 830), (cx + 30, 830), (cx, 880)], fill=rgba((255, 190, 80)))
        for sx, sy in ((cx - 80, 650), (cx + 70, 700), (cx - 60, 850)):
            d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=rgba((255, 255, 220)))


class MaisonAlbin(Interieur):
    """Chez Monsieur Albin : le mur du fond couvert de photos de Nils à tous les âges, un fauteuil."""

    def o_photos(self, *_):
        L, R, T, B = self.wall
        r = rng(77)
        d = self.canvas()
        rows = (470, 700, 930, 1160)
        for j, yy in enumerate(rows):
            for i in range(6):
                cx = L + 90 + i * 168 + r.uniform(-12, 12)
                cy = yy + r.uniform(-15, 15)
                w, h = 62, 78
                d.rectangle([cx - w - 4, cy - h - 4, cx + w + 4, cy + h + 26], fill=rgba((60, 45, 40)))
                d.rectangle([cx - w, cy - h, cx + w, cy + h + 22], fill=rgba((250, 246, 235)))
                bg = mix((150, 200, 230), (250, 200, 150), r.random())
                d.rectangle([cx - w + 10, cy - h + 10, cx + w - 10, cy + h - 10], fill=rgba(bg))
                # le petit Nils, plus grand à chaque rangée
                sc = 0.55 + 0.15 * j
                hy = cy + h - 10 - 95 * sc
                d.line([cx, hy, cx, cy + h - 30 * sc], fill=rgba((40, 30, 40)), width=4)
                d.line([cx, cy + h - 30 * sc, cx - 14 * sc, cy + h - 10], fill=rgba((40, 30, 40)), width=4)
                d.line([cx, cy + h - 30 * sc, cx + 14 * sc, cy + h - 10], fill=rgba((40, 30, 40)), width=4)
                rr = 26 * sc + 6
                d.ellipse([cx - rr, hy - 2 * rr, cx + rr, hy], fill=rgba((252, 240, 225)), outline=rgba((40, 30, 40)),
                          width=3)
                d.chord([cx - rr, hy - 2 * rr - 3, cx + rr, hy - rr * 0.6], 180, 360, fill=rgba(NILS_CHEVEUX))
                if (i + j) % 5 == 2:   # un gâteau d'anniversaire
                    d.rectangle([cx + 14, cy + h - 40, cx + 50, cy + h - 14], fill=rgba((240, 120, 150)))
                    d.line([cx + 32, cy + h - 40, cx + 32, cy + h - 56], fill=rgba((255, 200, 80)), width=4)
        # fils rouges entre les photos
        for yy in rows:
            d.line([L + 20, yy - 90, R - 20, yy - 80], fill=rgba((200, 60, 60)), width=3)

    def o_fauteuil(self, x, depth=0.6, col=(150, 90, 70), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 230 * s, 50 * s)
        self.box(fx - 190 * s, fy - 470 * s, fx + 190 * s, fy - 150 * s, shade(col, -0.1), k=0.05)
        self.box(fx - 190 * s, fy - 180 * s, fx + 190 * s, fy - 40 * s, col, k=0.08)
        for sx in (-1, 1):
            self.box(fx + sx * 200 * s - 45 * s, fy - 300 * s, fx + sx * 200 * s + 45 * s, fy - 40 * s,
                     shade(col, -0.16), k=0.08)


# ---------------------------------------------------------------------- objets dessinés
def murmure(mots, fort=1.0, apparait=0.1, col=CYAN):
    """Des prénoms murmurés qui flottent à l'écran avec des ondes sonores.
    mots : liste de (texte, x, y) en fractions d'écran ; fort : taille (plus la voix est proche, plus c'est
    grand)."""

    def dessin(img, t, ctx):
        dr = ImageDraw.Draw(img, "RGBA")
        for i, (mot, x, y) in enumerate(mots):
            k = back_out(clamp((t - apparait - i * 0.18) / 0.3))
            if k <= 0:
                continue
            cx, cy = W * x, H * y + math.sin(t * 2.5 + i) * 10
            for g in range(3):
                ph = (t * 1.2 + g / 3) % 1
                rr = (80 + 160 * ph) * fort
                al = int(150 * (1 - ph) * min(1, k))
                dr.arc([cx - rr * 1.6, cy - rr, cx + rr * 1.6, cy + rr], 0, 360, fill=col + (al,), width=5)
            lay = text_layer(mot, int(86 * fort), fill=col, stroke=(20, 30, 60), sw=6)
            paste_c(img, scaled(lay, k), cx, cy)
    return dessin


# ---------------------------------------------------------------------- décors
DECORS = {
    "voix": Projecteur(couleur=(120, 225, 255), fond=(20, 40, 80)),
    "cour": CourLycee("jour"),
    "cuisine": Interieur(mur=(245, 205, 110), sol=(80, 140, 140), plafond=(250, 235, 200), motif_sol="carrelage",
                         heure="soir", lampe_plafond=True, seed=233,
                         objets=[("fenetre", 0.78), ("horloge", 0.25), ("etagere", 0.5),
                                 ("table", 0.5, 0.6, (120, 80, 60)), ("plante", 0.06, 0.6)]),
    "chambre": ChambreNils(mur=(70, 80, 140), sol=(90, 70, 80), plafond=(110, 110, 160), motif_sol="moquette",
                           heure="nuit", lampe_plafond=False, seed=234,
                           objets=[("fenetre", 0.2), ("poster", 0.62), ("lit", 0.6, 0.75, (250, 150, 60)),
                                   ("reveil", 0.9, 0.62)]),
    "impasse": Impasse("nuit"),
    "impasse_jour": Impasse("jour", seed=235),
    "albin": MaisonAlbin(mur=(150, 120, 95), sol=(95, 65, 50), plafond=(170, 150, 130), motif_sol="parquet",
                         heure="nuit", lampe_plafond=False, seed=236,
                         objets=[("photos",), ("lampe", 0.08, 0.6, (255, 190, 110)),
                                 ("fauteuil", 0.7, 0.5, (140, 60, 60)), ("tapis", 0.5, 0.35, (170, 130, 70))]),
    "passe": Projecteur(couleur=(255, 220, 160), fond=(70, 50, 35), seed=237),
    "question": Projecteur(couleur=(120, 225, 255), fond=(25, 20, 60), seed=238),
}

# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, chaque fois qu'on dit ton *prénom*, tu l'entends.", "voix", cam="recul", trans="noir",
         sfx="whoosh", cible="ava", dessin=murmure([("Ava ?", 0.22, 0.3), ("AVA !", 0.78, 0.38)], 0.9),
         acteurs=[A("ava", 0.5, 0.35, pose="debout>choc", a=0.3, face="content>choc", look=1,
                    regard=(0.5, -0.5))]),
    Plan("Où que tu sois. Plus la voix est proche, plus c'est *fort*.", "voix", cam="gros", trans="flash",
         sfx="boum", fx=["tremble"], cible="ava", dessin=murmure([("AVA !!", 0.5, 0.24)], 1.6),
         acteurs=[A("ava", 0.5, 0.35, pose="mains_tete", face="rire", look=-1)]),
    Plan("Ava, la star du lycée, l'entend mille fois par *jour*.", "cour", cam="travelling", trans="whip",
         sfx="ding", compteur=(0, 1000, " FOIS"), couleur_texte=OR, fx=["confettis"], cible="ava",
         acteurs=[A("eleve1", 0.25, 0.4, pose="salue", face="rire", look=1, parle=True),
                  A("ava", 0.5, 0.3, pose="triomphe", face="heureux", look=1),
                  A("eleve2", 0.75, 0.4, pose="joie", face="heureux", look=-1, parle=True)]),
    Plan("Nils, lui, ne l'entend *jamais*.", "cour", cam="zoom", trans="coupe", sfx="pop", texte_ecran="0 FOIS",
         cible="nils",
         acteurs=[A("ava", 0.2, 0.6, pose="joie", face="rire", look=1),
                  A("nils", 0.72, 0.3, pose="attente", face="triste", look=-1)]),
    Plan("Même son père l'appelle juste : *toi*.", "cuisine", cam="moyen", trans="coupe", sfx="tic",
         cible="pere",
         acteurs=[A("pere", 0.35, 0.45, pose="montre", face="mefiant", look=1, parle=True),
                  A("nils", 0.68, 0.4, pose="attente", face="gene", look=-1)]),
    # --- la voix de la nuit
    Plan("Sauf une fois. Chaque nuit. À trois heures *pile*.", "chambre", cam="large", trans="noir",
         sfx="tic", texte_ecran="03:00", couleur_texte=(255, 80, 80), cible="nils",
         acteurs=[A("nils", 0.5, 0.55, pose="assis>choc", a=0.6, face="endormi>choc", look=1)]),
    Plan("Une voix de vieil homme murmure : *Nils*.", "chambre", cam="tres_gros", trans="coupe",
         sfx="glitch", cible="nils", dessin=murmure([("Nils...", 0.28, 0.2)], 1.1, 0.25),
         acteurs=[A("nils", 0.5, 0.55, pose="peur", face="peur", look=-1, tremble=0.3)]),
    Plan("Puis toujours le même mot : *pardon*.", "chambre", cam="reaction", trans="coupe", sfx="battement",
         cible="nils", dessin=murmure([("pardon...", 0.7, 0.22)], 1.1, 0.15),
         acteurs=[A("nils", 0.5, 0.55, pose="mains_tete", face="horreur", look=1, regard=(0.6, -0.4))]),
    Plan("Depuis quinze ans. Toutes les nuits, sans *exception*.", "voix", cam="recul", trans="flash",
         sfx="tic", compteur=(0, 5475, " NUITS"), couleur_texte=CYAN, cible="nils",
         acteurs=[A("nils", 0.5, 0.4, pose="reflechit", face="inquiet", look=1, regard=(0, -0.6))]),
    Plan("Quand il en parle, son père devient tout *pâle*.", "cuisine", cam="gros", trans="whip", sfx="boum",
         fx=["noir_blanc"], cible="pere",
         acteurs=[A("pere", 0.35, 0.45, pose="debout>recule", a=0.4, face="choc>peur", look=1),
                  A("nils", 0.68, 0.4, pose="tend", face="inquiet", look=-1, parle=True)]),
    # --- il suit la voix
    Plan("Cette nuit, Nils décide de suivre la *voix*.", "impasse", cam="large", trans="noir", sfx="whoosh",
         cible="nils",
         acteurs=[A("nils", 0.2, 0.2, marche=True, vers=(0.5, 0.35), face="determine", look=1)]),
    Plan("Dehors, elle est plus forte. Encore plus *forte*.", "impasse", cam="travelling", trans="coupe",
         sfx="battement", fx=["tremble"], cible="nils",
         dessin=murmure([("Nils...", 0.3, 0.22), ("NILS...", 0.72, 0.3)], 1.3),
         acteurs=[A("nils", 0.5, 0.35, pose="peur", face="peur", look=1, tremble=0.2)]),
    Plan("Elle vient d'à côté. De chez Monsieur *Albin*.", "impasse", cam="zoom", trans="coupe",
         sfx="ding", cible="nils",
         acteurs=[A("nils", 0.42, 0.45, pose="montre", face="choc", look=1)]),
    Plan("Le vieux grincheux qui lui crie dessus depuis *toujours*.", "impasse_jour", cam="moyen", trans="flash",
         sfx="boum", cible="albin",
         acteurs=[A("albin", 0.68, 0.4, pose="colere", face="colere", look=-1, parle=True, tremble=0.2),
                  A("nils", 0.32, 0.35, pose="recule", face="peur", look=1)]),
    Plan("Par la fenêtre, Nils le voit, assis dans le *noir*.", "albin", cam="large", trans="noir", sfx="tic",
         cible="albin",
         acteurs=[A("albin", 0.7, 0.5, pose="assis", face="triste", look=-1)]),
    Plan("Il serre une photo et murmure : Nils, *pardon*.", "albin", cam="tres_gros", trans="coupe",
         sfx="battement", cible="albin", dessin=murmure([("Nils... pardon", 0.5, 0.2)], 0.9, 0.3),
         acteurs=[A("albin", 0.7, 0.5, pose="assis", face="pleure", look=-1, parle=True)]),
    # --- la révélation
    Plan("Nils pousse la porte. Et se *fige*.", "albin", cam="reaction", trans="whip", sfx="pop", cible="nils",
         acteurs=[A("nils", 0.28, 0.3, pose="debout>choc", a=0.5, face="inquiet>choc", look=1),
                  A("albin", 0.7, 0.5, pose="assis", face="choc", look=-1)]),
    Plan("Sur les murs, des centaines de photos. De *lui*.", "albin", cam="recul", trans="flash",
         sfx="boum", fx=["tremble"], cible="nils",
         acteurs=[A("nils", 0.5, 0.35, pose="mains_tete", face="horreur", look=1, regard=(0, -0.7))]),
    Plan("Son premier jour d'école. Son vélo. Ses seize *bougies*.", "albin", cam="plongee_lente",
         trans="coupe", sfx="tic", fx=["poussiere"], cible="nils",
         acteurs=[A("nils", 0.5, 0.55, pose="tend", face="emerveille", look=1, regard=(0, -0.8))]),
    Plan("Le vieil homme tremble. Je suis ton *grand-père*.", "albin", cam="gros", trans="zoom", sfx="boum",
         texte_ecran="GRAND-PÈRE", couleur_texte=OR, cible="albin",
         acteurs=[A("albin", 0.62, 0.4, pose="genoux", face="pleure", look=-1, parle=True, tremble=0.3),
                  A("nils", 0.3, 0.35, pose="choc", face="choc", look=1)]),
    Plan("Ton père m'a chassé. Il t'a dit que j'étais *mort*.", "passe", cam="travelling",
         trans="flash", sfx="glitch", fx=["sepia"], cible="pere",
         acteurs=[A("pere", 0.35, 0.4, pose="colere", face="colere", look=1, parle=True),
                  A("albin", 0.68, 0.45, pose="supplie", face="pleure", look=-1)]),
    Plan("Alors j'ai acheté la maison d'à côté, pour te voir *grandir*.", "impasse_jour", cam="large",
         trans="whip", sfx="whoosh", fx=["sepia"], cible="albin",
         acteurs=[A("albin", 0.75, 0.45, pose="reflechit", face="triste", look=-1),
                  A("nils", 0.3, 0.3, pose="joie", face="rire", look=1, taille=0.6, saut=True)]),
    Plan("Et je criais, pour qu'il ne me chasse pas *encore*.", "albin", cam="tres_gros", trans="coupe",
         sfx="battement", cible="albin",
         acteurs=[A("albin", 0.62, 0.4, pose="pleure", face="pleure", look=-1),
                  A("nils", 0.3, 0.35, pose="attente", face="pleure", look=1)]),
    Plan("Nils le serre dans ses bras et murmure : *Papi*.", "albin", cam="moyen", trans="flash", sfx="ding",
         fx=["lumiere", "coeurs"], cible="albin", dessin=murmure([("Papi.", 0.5, 0.2)], 1.2, 0.4, OR),
         acteurs=[A("nils", 0.42, 0.35, pose="tend", face="pleure", look=1),
                  A("albin", 0.58, 0.35, pose="tend", face="soulage", look=-1)]),
    Plan("Et toi, qui murmure ton prénom chaque *nuit* ?", "question", cam="zoom", trans="noir",
         sfx="battement", texte_ecran="ET TOI ?", couleur_texte=CYAN, cible="nils",
         acteurs=[A("nils", 0.5, 0.35, pose="attente", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #23 : Le Murmure",
    "file": "DansCeMonde-023-LeMurmure.mp4",
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, tu entends ton prénom 👂",
    "caption": ("Dans ce monde, chaque fois qu'on dit ton prénom, tu l'entends. Nils ne l'entend jamais… "
                "sauf à 3 h du matin, quand une voix murmure « pardon ». "
                "Et toi, qui murmure ton prénom chaque nuit ? 💬 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
