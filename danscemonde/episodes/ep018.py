"""Dans ce monde... #18 : « Le Boiteux ».
Règle : quand tu te fais mal, c'est la personne qui t'aime le plus qui ressent la douleur à ta place.
Lucas, quatorze ans, casse-cou, ne sent jamais rien. Tout le monde croit que c'est sa mère, mais elle n'a
jamais un bleu. Au collège, il se moque chaque matin de Noé, « le boiteux », toujours couvert de bleus.
Lucas rate le saut interdit entre deux toits, se tord la jambe et ne sent rien. Lundi, Noé arrive la jambe
gauche cassée, comme la sienne. Son carnet note chaque chute de Lucas depuis neuf ans. Dernière page : un lac.
À cinq ans, Lucas a sorti de l'eau un petit garçon qui se noyait. Lucas l'avait oublié, Noé jamais.
Pour la première fois, Lucas a mal : au cœur.
"""
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Exterieur, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, rgba, shade, mix, rng, clamp, back_out, ease, grad_v, add_glow,
                  multiply_light, text_layer, paste_c, toward_vp, lerp)
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (255, 96, 96)
VIOLET = (190, 150, 255)

# ---------------------------------------------------------------------- personnages
CAST = {
    "lucas": Perso("Lucas", cheveux="pic", couleur_cheveux=(40, 34, 36), accessoire="sac",
                   couleur_acc=(250, 120, 40), chapeau="casquette", couleur_chapeau=(220, 40, 60), taille=0.85),
    "noe": Perso("Noé", cheveux="boucles", couleur_cheveux=(150, 96, 60), lunettes=True, accessoire="echarpe",
                 couleur_acc=(90, 190, 200), taille=0.78),
    "maman": Perso("Maman", cheveux="queue", couleur_cheveux=(120, 60, 40), accessoire="tablier",
                   couleur_acc=(250, 200, 220)),
    "kenza": Perso("Kenza", cheveux="long", couleur_cheveux=(30, 24, 30), accessoire="collier",
                   couleur_acc=(250, 220, 90), taille=0.82),
}


# ---------------------------------------------------------------------- décors sur mesure
class Skatepark(Exterieur):
    """Le skatepark au coucher du soleil : rampes en béton, mur de graffitis, rambardes jaunes."""

    def build(self):
        super().build()
        d = self.canvas()
        # mur de graffitis au fond
        self.box(VPX - 700, HORIZON - 260, VPX + 700, HORIZON + 120, (200, 196, 210), k=0.03)
        d = self.canvas()
        r = rng(self.seed)
        cols = [(255, 90, 140), (90, 210, 255), (255, 210, 60), (140, 240, 120), (200, 120, 255)]
        for k in range(9):
            cx, cy = VPX - 620 + k * 155, HORIZON - 80 + r.uniform(-60, 60)
            rr = r.uniform(60, 110)
            d.ellipse([cx - rr, cy - rr * 0.6, cx + rr, cy + rr * 0.6], fill=rgba(cols[k % 5]))
        self.flush()
        self.img = None
        self.canvas()
        paste_c(self.img, text_layer("SKATE", 120, fill=(255, 240, 250), max_w=900), VPX, HORIZON - 70)
        # rampes (quarter pipes) à gauche et à droite
        d = self.canvas()
        for side in (-1, 1):
            x0 = VPX + side * 520
            x1 = VPX + side * 1000
            top = HORIZON + 140
            bot = HORIZON + 520
            pts = [(x0, bot), (x1, top)]
            for i in range(11):
                t = i / 10
                pts.append((lerp(x1, x0, t), lerp(top, bot, t * t)))
            d.polygon([(x0, bot), (x1, bot), (x1, top)] + pts[2:], fill=rgba((176, 176, 190)))
            d.line([(x1, top - 10), (x1 - side * 30, top - 10)], fill=rgba((255, 210, 40)), width=14)
            d.line([(x1, top - 80), (x1, bot)], fill=rgba((255, 210, 40)), width=12)
        # sol en béton clair
        d.polygon([(VPX - 520, HORIZON + 520), (VPX + 520, HORIZON + 520), (BW + 200, BH), (-200, BH)],
                  fill=rgba((196, 190, 200)))
        for k in range(-6, 7):
            d.line([VPX + k * 90, HORIZON + 520, VPX + k * 400, BH], fill=rgba((176, 170, 182)), width=4)
        self.flush()
        multiply_light(self.a, VPX + 200, HORIZON, 1500, self.light, 0.2)


class Toits(Decor):
    """Deux toits d'immeubles séparés par un grand vide, ciel violet et orange, antennes et château d'eau."""

    def __init__(self, heure="soir", seed=182):
        super().__init__(heure, seed)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (60, 40, 120)), (0.35, (200, 90, 150)), (0.5, (255, 160, 90)),
                                   (1, (90, 60, 90))])
        add_glow(a, VPX, HORIZON - 120, 420, (255, 200, 120), 1.0)
        d = self.canvas()
        r = rng(self.seed)
        # ville lointaine
        for k in range(16):
            x = k * 110 - 40
            h = r.uniform(180, 520)
            d.rectangle([x, HORIZON - h, x + 100, HORIZON + 200], fill=rgba((80, 50, 100)))
            for j in range(int(h / 70)):
                if r.random() < 0.5:
                    d.rectangle([x + 20, HORIZON - h + 30 + j * 70, x + 40, HORIZON - h + 55 + j * 70],
                                fill=rgba((255, 210, 140)))
        # toit de gauche (où se tient Lucas) et toit de droite, le vide au milieu
        d.polygon([(-100, HORIZON + 220), (VPX - 160, HORIZON + 220), (VPX - 260, BH), (-100, BH)],
                  fill=rgba((150, 110, 120)))
        d.polygon([(VPX + 160, HORIZON + 220), (BW + 100, HORIZON + 220), (BW + 100, BH), (VPX + 260, BH)],
                  fill=rgba((140, 104, 120)))
        d.polygon([(VPX - 160, HORIZON + 220), (VPX + 160, HORIZON + 220), (VPX + 260, BH), (VPX - 260, BH)],
                  fill=rgba((30, 20, 40)))
        # rebords
        d.line([(VPX - 160, HORIZON + 220), (VPX - 260, BH)], fill=rgba((230, 190, 160)), width=18)
        d.line([(VPX + 160, HORIZON + 220), (VPX + 260, BH)], fill=rgba((230, 190, 160)), width=18)
        self.flush()
        # château d'eau et antennes
        self.box(160, HORIZON - 120, 380, HORIZON + 160, (170, 120, 90), k=0.04)
        self.sphere(270, HORIZON - 140, 120, (190, 130, 100), gloss=0.3)
        d = self.canvas()
        for x in (BW - 260, BW - 420):
            d.line([x, HORIZON - 260, x, HORIZON + 230], fill=rgba((60, 40, 60)), width=10)
            d.line([x - 60, HORIZON - 200, x + 60, HORIZON - 200], fill=rgba((60, 40, 60)), width=8)
        self.glows.append((BW - 260, HORIZON - 270, 26, (255, 80, 80)))
        self.flush()
        multiply_light(self.a, VPX, HORIZON, 1600, self.light, 0.22)


class College(Interieur):
    """Le couloir du collège : murs orange et sarcelle, rangée de casiers bleus."""

    def o_casiers(self, x, n=4, col=(70, 120, 200), *_):
        L, R, T, B = self.wall
        cx = self.wx(x)
        w = 120
        x0 = cx - n * w / 2
        for i in range(n):
            self.box(x0 + i * w + 4, B - 640, x0 + (i + 1) * w - 4, B - 4, col, k=0.02)
            d = self.canvas()
            xx = x0 + i * w
            for k in range(4):
                d.line([xx + 30, B - 600 + k * 22, xx + 90, B - 600 + k * 22], fill=rgba(shade(col, -0.3)), width=6)
            d.rectangle([xx + 88, B - 330, xx + 100, B - 280], fill=rgba((230, 230, 240)))


# ---------------------------------------------------------------------- objets dessinés
def carnet(page=1, apparait=0.05):
    """Le carnet de Noé ouvert en haut de l'image : les chutes de Lucas (page 1), le lac (page 2)."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.35))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.17
        w, h = 400 * k, 250 * k
        dr.rounded_rectangle([cx - w - 16, cy - h - 16, cx + w + 16, cy + h + 16], radius=22, fill=(60, 130, 140, 255))
        dr.rectangle([cx - w, cy - h, cx + w, cy + h], fill=(252, 248, 230, 255))
        for j in range(8):
            y = cy - h + 40 + j * (2 * h - 60) / 7
            dr.line([cx - w + 20, y, cx + w - 20, y], fill=(190, 210, 235, 255), width=3)
        dr.line([cx, cy - h, cx, cy + h], fill=(180, 160, 130, 255), width=6)
        if k < 0.9:
            return
        if page == 1:
            lignes = [("LUCAS", 54, (40, 90, 120)), ("RAMPE : GENOU", 44, (30, 30, 40)),
                      ("ESCALIER : BRAS", 44, (30, 30, 40)), ("TOIT : JAMBE", 50, (200, 40, 50))]
            for i, (s, size, col) in enumerate(lignes):
                lay = text_layer(s, size, fill=col, stroke=(252, 248, 230), sw=0, shadow=False, max_w=w * 1.75)
                paste_c(img, lay, cx, cy - h * 0.68 + i * h * 0.45)
        else:
            # un petit lac dessiné au crayon et une phrase
            dr.ellipse([cx - w * 0.6, cy - h * 0.55, cx + w * 0.6, cy + h * 0.15], fill=(120, 190, 230, 255),
                       outline=(60, 110, 160, 255), width=6)
            for j in range(3):
                yy = cy - h * 0.35 + j * 40
                dr.arc([cx - 120 + j * 30, yy - 20, cx - 40 + j * 30, yy + 20], 200, 340, fill=(250, 250, 255, 255),
                       width=5)
            lay = text_layer("5 ANS : IL M'A SAUVÉ", 46, fill=(200, 40, 50), stroke=(252, 248, 230), sw=0,
                             shadow=False, max_w=w * 1.8)
            paste_c(img, lay, cx, cy + h * 0.55)
    return dessin


# ---------------------------------------------------------------------- décors
DECORS = {
    "skate": Skatepark("parc", heure="soir", herbe=(120, 170, 110), seed=181, arbres=2, chemin=False),
    "toits": Toits(),
    "cuisine": Interieur(mur=(150, 220, 200), sol=(230, 200, 150), plafond=(230, 245, 235), motif_sol="carrelage",
                         heure="jour", seed=183,
                         objets=[("fenetre", 0.3), ("horloge", 0.72), ("etagere", 0.92),
                                 ("table", 0.45, 0.6, (240, 140, 90)), ("plante", 0.08, 0.7, (70, 170, 110))]),
    "college": College(mur=(250, 160, 80), sol=(120, 190, 190), plafond=(255, 220, 180), motif_sol="carrelage",
                       heure="jour", seed=184,
                       objets=[("casiers", 0.18, 4), ("banniere", 0.62, (40, 120, 130), "COLLÈGE"),
                               ("casiers", 0.86, 3), ("horloge", 0.62)]),
    "lac": Exterieur("plage", heure="jour", seed=185),
    "carnet": Projecteur(couleur=(170, 230, 230), fond=(20, 40, 60)),
    "coeur": Projecteur(couleur=(255, 150, 160), fond=(60, 20, 40)),
    "question": Projecteur(couleur=(255, 200, 120), fond=(40, 24, 50)),
}

# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, quand tu te fais *mal*,", "skate", cam="recul", trans="noir", sfx="whoosh", cible="lucas",
         acteurs=[A("lucas", 0.45, 0.3, pose="court>effondre", a=0.45, face="content>choc", look=1)]),
    Plan("c'est la personne qui t'aime le plus qui a *mal*.", "cuisine", cam="gros", trans="flash", sfx="boum",
         fx=["tremble"], cible="maman", texte_ecran="SA DOULEUR", couleur_texte=ROUGE,
         acteurs=[A("maman", 0.5, 0.4, pose="debout>mains_tete", a=0.25, face="neutre>choc")]),
    # --- Lucas, l'invincible
    Plan("Lucas, quatorze ans, ne sent *jamais* rien.", "skate", cam="moyen", trans="whip", sfx="pop",
         cible="lucas",
         acteurs=[A("lucas", 0.5, 0.3, pose="triomphe", face="fier", look=-1)]),
    Plan("Il saute des rampes, des murs, des *escaliers*.", "skate", cam="travelling", sfx="whoosh",
         fx=["poussiere"], cible="lucas",
         acteurs=[A("lucas", 0.2, 0.35, court=True, vers=(0.75, 0.3), face="rire", saut=True),
                  A("kenza", 0.85, 0.5, pose="joie", face="emerveille", look=-1)]),
    Plan("Tout le monde dit : sa mère l'aime *énormément*.", "skate", cam="gros", sfx="tic", cible="kenza",
         acteurs=[A("kenza", 0.5, 0.4, pose="montre", face="malicieux", look=-1, parle=True)]),
    Plan("Mais sa mère n'a jamais eu un seul *bleu*.", "cuisine", cam="large", trans="whip", sfx="ding",
         acteurs=[A("maman", 0.62, 0.45, pose="bras_croises", face="content", look=-1),
                  A("lucas", 0.3, 0.3, pose="reflechit", face="mefiant", look=1)]),
    Plan("Alors qui a mal à sa *place* ?", "cuisine", cam="reaction", sfx="battement", cible="lucas",
         acteurs=[A("lucas", 0.4, 0.3, pose="reflechit", face="inquiet", regard=(0.5, -0.3))]),
    # --- Noé, le boiteux
    Plan("Au collège, il y a Noé. Le *boiteux*.", "college", cam="large", trans="flash", sfx="tic",
         acteurs=[A("noe", 0.15, 0.4, marche=True, vers=(0.45, 0.4), pose="attente", face="triste", tremble=0.3),
                  A("lucas", 0.72, 0.3, pose="montre", face="rire", look=-1),
                  A("kenza", 0.9, 0.45, pose="joie", face="rire", look=-1)]),
    Plan("Toujours couvert de bleus. Il dit qu'il *tombe*.", "college", cam="tres_gros", sfx="battement",
         cible="noe",
         acteurs=[A("noe", 0.45, 0.4, pose="attente", face="gene", regard=(0, 0.6))]),
    Plan("Et chaque matin, Lucas se *moque* de lui.", "college", cam="moyen", sfx="pop", cible="lucas",
         acteurs=[A("lucas", 0.35, 0.3, pose="montre", face="malicieux", look=1, parle=True),
                  A("noe", 0.7, 0.35, pose="recule", face="triste", look=-1)]),
    # --- le saut interdit
    Plan("Un samedi soir, Lucas tente le saut *interdit*.", "toits", cam="plongee_lente", trans="noir",
         sfx="whoosh", cible="lucas", texte_ecran="LE GRAND SAUT", couleur_texte=OR,
         acteurs=[A("lucas", 0.3, 0.4, pose="attente", face="determine", look=1)]),
    Plan("Il rate le bord. Sa jambe se *tord*.", "toits", cam="moyen", sfx="boum", fx=["tremble", "rouge"],
         cible="lucas",
         acteurs=[A("lucas", 0.5, 0.35, pose="court>effondre", a=0.35, face="determine>choc", look=1)]),
    Plan("Et pourtant, il ne sent *rien*. Comme toujours.", "toits", cam="gros", sfx="ding", cible="lucas",
         acteurs=[A("lucas", 0.38, 0.35, pose="assis>hausse", a=0.4, face="choc>soulage", look=1)]),
    # --- le lundi
    Plan("Lundi, Noé arrive en *béquilles*.", "college", cam="travelling", trans="whip", sfx="tic", cible="noe",
         acteurs=[A("noe", 0.2, 0.4, marche=True, vers=(0.5, 0.4), pose="attente", face="triste", tremble=0.5,
                    etiquette="JAMBE CASSÉE", couleur_etiquette=ROUGE),
                  A("lucas", 0.82, 0.3, pose="debout", face="neutre", look=-1)]),
    Plan("La jambe gauche. *Exactement* comme la sienne.", "college", cam="reaction", sfx="battement",
         fx=["clignote"], cible="lucas",
         acteurs=[A("lucas", 0.5, 0.3, pose="debout>choc", a=0.3, face="mefiant>horreur", look=-1)]),
    Plan("Noé fait tomber un carnet. Lucas le *ramasse*.", "college", cam="moyen", sfx="pop", cible="lucas",
         acteurs=[A("noe", 0.3, 0.35, pose="peur", face="peur", look=1),
                  A("lucas", 0.65, 0.3, pose="tend", face="mefiant", look=-1)]),
    Plan("Chaque page, une date. Et une chute de *Lucas*.", "carnet", cam="zoom", trans="flash", sfx="glitch",
         dessin=carnet(1, 0.1), cible="lucas",
         acteurs=[A("lucas", 0.5, 0.45, pose="reflechit>choc", a=0.6, face="mefiant>choc")]),
    Plan("Depuis neuf ans, Noé a mal à sa *place*.", "college", cam="tres_gros", sfx="boum",
         compteur=(0, 347, " CHUTES"), couleur_texte=ROUGE, cible="noe",
         acteurs=[A("noe", 0.45, 0.4, pose="attente", face="triste", tremble=0.2)]),
    Plan("Mais pourquoi ? Ils ne se *parlent* même pas.", "college", cam="gros", sfx="tic", cible="lucas",
         acteurs=[A("lucas", 0.45, 0.3, pose="mains_tete", face="inquiet", look=-1)]),
    # --- le retournement
    Plan("Dernière page : un *lac*. Lucas avait cinq ans.", "carnet", cam="recul", trans="zoom", sfx="whoosh",
         dessin=carnet(2, 0.05), cible="noe",
         acteurs=[A("noe", 0.5, 0.45, pose="debout", face="soulage", look=-1)]),
    Plan("Ce jour-là, il a sorti de l'eau un petit garçon qui se *noyait*.", "lac", cam="moyen", trans="flash",
         sfx="whoosh", fx=["sepia", "lumiere"], cible="lucas",
         acteurs=[A("lucas", 0.4, 0.2, pose="tend", face="determine", look=1, taille=0.75),
                  A("noe", 0.6, 0.2, pose="supplie", face="pleure", look=-1, taille=0.7)]),
    Plan("Lucas l'avait *oublié*. Noé, jamais.", "college", cam="reaction", trans="flash", sfx="ding",
         fx=["coeurs"], cible="noe",
         acteurs=[A("noe", 0.45, 0.4, pose="attente", face="content", look=1, aura=(170, 230, 230))]),
    Plan("Lucas tombe à genoux devant celui qu'il appelait le *boiteux*.", "college", cam="moyen", sfx="boum",
         cible="lucas",
         acteurs=[A("lucas", 0.35, 0.3, pose="genoux", face="pleure", look=1),
                  A("noe", 0.65, 0.4, pose="attente", face="choc", look=-1)]),
    Plan("Et pour la première fois de sa vie, il a *mal*. Au cœur.", "coeur", cam="tres_gros", trans="zoom",
         sfx="battement", fx=["rouge"], cible="lucas",
         acteurs=[A("lucas", 0.5, 0.35, pose="pleure", face="pleure", tremble=0.3)]),
    Plan("Et toi, qui a mal à ta place sans rien *dire* ?", "question", cam="zoom", trans="noir", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR, cible="noe",
         acteurs=[A("noe", 0.5, 0.35, pose="attente", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #18 : Le Boiteux",
    "file": "DansCeMonde-018-LeBoiteux.mp4",
    "voice": "Orus",
    "musique": "triste",
    "tiktok_title": "Dans ce monde, quelqu'un a mal à ta place 🩹",
    "caption": ("Dans ce monde, quand tu te fais mal, c'est la personne qui t'aime le plus qui a mal à ta place. "
                "Lucas ne sent jamais rien… et il se moque du garçon couvert de bleus. "
                "Et toi, qui a mal à ta place sans rien dire ? 👀 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
