"""Dans ce monde... #17 : « Le Choix ».
Règle : à dix ans, chaque enfant peut changer de parents, une seule fois dans sa vie, lors de la Cérémonie du Choix.
Enzo, dix ans, a honte de son père Paul, ouvrier épuisé qui rate tout. Il choisit les Dumont, riches et souriants.
Twist : la juge lit le registre. Les Dumont ont déjà eu un fils, qui les a quittés à dix ans en changeant de parents.
Ce garçon s'appelait Paul : c'est son père. Il est né riche et il a tout quitté. Les sourires des Dumont ne bougent
jamais, et personne n'a jamais vu un Dumont pleurer. Le seul qui pleure dans la salle, c'est son père.
Enzo déchire le papier et court vers lui.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Exterieur, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, NEAR_Y, rgba, shade, mix, rng, clamp, back_out, ease, grad_v, add_glow,
                  multiply_light, text_layer, paste_c, toward_vp)
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (255, 96, 96)

# ---------------------------------------------------------------------- personnages
CAST = {
    "enzo": Perso("Enzo", cheveux="touffe", couleur_cheveux=(96, 62, 40), accessoire="sac",
                  couleur_acc=(80, 170, 230), taille=0.7),
    "papa": Perso("Paul", cheveux="court", couleur_cheveux=(58, 48, 44), accessoire="echarpe",
                  couleur_acc=(230, 80, 60), chapeau="bonnet", couleur_chapeau=(70, 96, 130)),
    "mdumont": Perso("Monsieur Dumont", cheveux="meche", couleur_cheveux=(236, 206, 120), accessoire="cravate",
                     couleur_acc=(236, 190, 60), chapeau="chapeau", couleur_chapeau=(250, 248, 240)),
    "mmedumont": Perso("Madame Dumont", cheveux="long", couleur_cheveux=(248, 224, 140), accessoire="collier",
                       couleur_acc=(250, 250, 255)),
    "juge": Perso("La juge", cheveux="chignon", couleur_cheveux=(160, 160, 172), lunettes=True,
                  accessoire="medaille", couleur_acc=(240, 190, 60), taille=0.95),
    "lou": Perso("Lou", cheveux="queue", couleur_cheveux=(220, 120, 60), accessoire="noeud",
                 couleur_acc=(120, 200, 120), taille=0.68),
}


# ---------------------------------------------------------------------- décors sur mesure
class Salle(Decor):
    """La salle de la Cérémonie du Choix : murs bleu nuit et or, grande verrière en arc, colonnes dorées,
    sol de marbre en damier, tapis rouge jusqu'à l'estrade où repose le registre, bannière dorée."""

    def __init__(self, heure="soir", seed=171):
        super().__init__(heure, seed)

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (30, 26, 70)), (0.3, (60, 52, 120)), (0.43, (84, 70, 140)), (1, (40, 30, 60))])
        d = self.canvas()
        # verrière en arc au fond
        cx, top, bot, half = VPX, 330, HORIZON - 30, 330
        d.rectangle([cx - half - 26, top + half - 26, cx + half + 26, bot], fill=rgba((200, 160, 70)))
        d.ellipse([cx - half - 26, top - 26, cx + half + 26, top + 2 * half + 26], fill=rgba((200, 160, 70)))
        d.rectangle([cx - half, top + half, cx + half, bot], fill=rgba((255, 196, 140)))
        d.ellipse([cx - half, top, cx + half, top + 2 * half], fill=rgba((255, 196, 140)))
        self.flush()
        add_glow(self.a, cx, top + half + 120, 420, (255, 170, 120), 0.9)
        d = self.canvas()
        for k in range(1, 4):
            x = cx - half + k * half / 2
            d.line([x, top + 30, x, bot], fill=rgba((180, 130, 60)), width=12)
        for y in (top + half, top + half + 300, top + half + 560):
            d.line([cx - half, y, cx + half, y], fill=rgba((180, 130, 60)), width=12)
        # sol de marbre en damier
        d.rectangle([0, HORIZON, BW, BH], fill=rgba((236, 226, 210)))
        rows = [HORIZON + 40 * (i ** 1.55) for i in range(0, 30)]
        for i in range(len(rows) - 1):
            y0, y1 = rows[i], rows[i + 1]
            if y0 > BH:
                break
            for j in range(-12, 13):
                if (i + j) % 2:
                    continue
                k0 = 1 - (y0 - HORIZON) / (BH - HORIZON)
                k1 = 1 - (y1 - HORIZON) / (BH - HORIZON)
                xs = [VPX + j * 260, VPX + (j + 1) * 260]
                p = [toward_vp(xs[0], BH, k0), toward_vp(xs[1], BH, k0), toward_vp(xs[1], BH, k1),
                     toward_vp(xs[0], BH, k1)]
                p = [(x, y0 if n < 2 else y1) for n, (x, _) in enumerate(p)]
                d.polygon(p, fill=rgba((170, 150, 190)))
        # tapis rouge vers l'estrade
        d.polygon([(VPX - 90, HORIZON + 60), (VPX + 90, HORIZON + 60), (VPX + 420, BH), (VPX - 420, BH)],
                  fill=rgba((190, 40, 60)))
        d.polygon([(VPX - 90, HORIZON + 60), (VPX - 70, HORIZON + 60), (VPX - 380, BH), (VPX - 420, BH)],
                  fill=rgba((240, 190, 70)))
        d.polygon([(VPX + 70, HORIZON + 60), (VPX + 90, HORIZON + 60), (VPX + 420, BH), (VPX + 380, BH)],
                  fill=rgba((240, 190, 70)))
        # estrade et pupitre du registre
        self.box(VPX - 300, HORIZON - 40, VPX + 300, HORIZON + 70, (120, 60, 70), k=0.04)
        self.box(VPX - 70, HORIZON - 230, VPX + 70, HORIZON - 40, (150, 90, 60), k=0.05)
        d = self.canvas()
        d.polygon([(VPX - 110, HORIZON - 250), (VPX + 110, HORIZON - 250), (VPX + 90, HORIZON - 220),
                   (VPX - 90, HORIZON - 220)], fill=rgba((250, 244, 226)))
        # colonnes dorées
        for x in (150, 420, BW - 420, BW - 150):
            self.box(x - 55, 180, x + 55, HORIZON + (60 if x in (150, BW - 150) else 20), (226, 180, 80), k=0.03)
            self.sphere(x, 170, 70, (240, 200, 100), gloss=0.5)
        # bannière
        d = self.canvas()
        d.rectangle([VPX - 470, 150, VPX + 470, 280], fill=rgba((150, 30, 50)))
        d.rectangle([VPX - 470, 150, VPX + 470, 280], outline=rgba((240, 190, 70)), width=10)
        self.flush()
        self.img = None
        d = self.canvas()
        paste_c(self.img, text_layer("CÉRÉMONIE DU CHOIX", 66, fill=OR, max_w=880), VPX, 215)
        # lustres
        for x in (VPX - 520, VPX + 520):
            d = self.canvas()
            d.line([x, 0, x, 120], fill=rgba((200, 160, 70)), width=6)
            self.glows.append((x, 140, 70, (255, 220, 150)))
            self.glow(x, 140, 200, (255, 220, 150), 0.8)
        self.flush()
        multiply_light(self.a, VPX, HORIZON, 1700, self.light, 0.2)


class Villa(Exterieur):
    """Le jardin des Dumont : pelouse émeraude, grande maison blanche à colonnes, piscine turquoise."""

    def build(self):
        super().build()
        d = self.canvas()
        x0, x1, y0, y1 = VPX - 560, VPX + 560, 640, HORIZON + 150
        self.box(x0, y0, x1, y1, (252, 248, 240), k=0.02)
        d = self.canvas()
        d.polygon([(x0 - 60, y0), (VPX, y0 - 240), (x1 + 60, y0)], fill=rgba((90, 120, 170)))
        for i in range(6):
            wx = x0 + 90 + i * 186
            d.rectangle([wx - 50, y0 + 90, wx + 50, y0 + 260], fill=rgba((150, 210, 240)))
            d.rectangle([wx - 50, y0 + 330, wx + 50, y0 + 500], fill=rgba((150, 210, 240)))
            d.rectangle([wx - 50, y0 + 90, wx + 50, y0 + 260], outline=rgba((210, 190, 140)), width=8)
            d.rectangle([wx - 50, y0 + 330, wx + 50, y0 + 500], outline=rgba((210, 190, 140)), width=8)
        d.rounded_rectangle([VPX - 80, y1 - 260, VPX + 80, y1], radius=60, fill=rgba((200, 160, 70)))
        # piscine en perspective, à gauche
        d.polygon([(90, HORIZON + 260), (560, HORIZON + 260), (700, HORIZON + 620), (-40, HORIZON + 620)],
                  fill=rgba((250, 250, 245)))
        d.polygon([(120, HORIZON + 285), (535, HORIZON + 285), (660, HORIZON + 595), (0, HORIZON + 595)],
                  fill=rgba((60, 200, 220)))
        for k in range(5):
            y = HORIZON + 320 + k * 55
            d.line([60 + k * 10, y, 600 - k * 4, y], fill=rgba((150, 240, 250)), width=4)
        self.flush()


# ---------------------------------------------------------------------- objets dessinés
def registre(apparait=0.1):
    """Le registre ouvert, en grand en haut de l'image."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.35))
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.12
        w, h = 400 * k, 200 * k
        dr.rounded_rectangle([cx - w - 18, cy - h - 18, cx + w + 18, cy + h + 18], radius=20, fill=(120, 40, 50, 255))
        dr.rectangle([cx - w, cy - h, cx + w, cy + h], fill=(252, 244, 222, 255))
        dr.line([cx, cy - h, cx, cy + h], fill=(190, 170, 140, 255), width=6)
        if k < 0.9:
            return
        lignes = [("FAMILLE DUMONT", 48, (120, 40, 50)), ("FILS : PAUL", 52, (30, 30, 40)),
                  ("10 ANS : PARTI", 52, (200, 40, 50))]
        for i, (s, size, col) in enumerate(lignes):
            lay = text_layer(s, size, fill=col, stroke=(252, 244, 222), sw=0, shadow=False, max_w=w * 1.7)
            paste_c(img, lay, cx, cy - h * 0.55 + i * h * 0.55)
    return dessin


def papier(dechire=0.35):
    """Le papier du choix, qui se déchire en deux et s'envole."""

    def dessin(img, t, ctx):
        dr = ImageDraw.Draw(img, "RGBA")
        k = ease(clamp((t / 2.4 - dechire) / 0.5))
        cx, cy = W / 2, H * 0.2
        w, h = 200, 260
        for side in (-1, 1):
            off = side * 220 * k
            rot = side * 0.4 * k
            pts = [(-w, -h), (0, -h), (side * 20 * (1 if side > 0 else -1), 0), (0, h), (-w, h)]
            if side > 0:
                pts = [(0, -h), (w, -h), (w, h), (0, h), (20, 0)]
            P = []
            for x, y in pts:
                X = x * math.cos(rot) - y * math.sin(rot)
                Y = x * math.sin(rot) + y * math.cos(rot)
                P.append((cx + X + off, cy + Y + 140 * k * k))
            dr.polygon(P, fill=(252, 248, 236, int(255 * (1 - 0.5 * k))))
            for j in range(4):
                yy = -h * 0.6 + j * h * 0.35
                a0 = (cx + off + (-w * 0.8 if side < 0 else w * 0.1), cy + yy + 140 * k * k)
                a1 = (cx + off + (-w * 0.1 if side < 0 else w * 0.8), cy + yy + 140 * k * k)
                dr.line([a0, a1], fill=(150, 150, 170, int(255 * (1 - 0.5 * k))), width=8)
        if k < 0.05:
            lay = text_layer("DUMONT", 56, fill=(200, 40, 50), stroke=(252, 248, 236), sw=0, shadow=False)
            paste_c(img, lay, cx, cy)
    return dessin


# ---------------------------------------------------------------------- décors
DECORS = {
    "salle": Salle(),
    "appart": Interieur(mur=(110, 150, 140), sol=(120, 84, 110), plafond=(170, 200, 190), motif_sol="moquette",
                        heure="nuit", lampe_plafond=False, seed=172,
                        objets=[("fenetre", 0.2), ("horloge", 0.55), ("etagere", 0.82),
                                ("table", 0.5, 0.6, (160, 110, 80)), ("lampe", 0.92, 0.6, (255, 200, 120))]),
    "spectacle": Interieur(mur=(200, 70, 90), sol=(140, 90, 60), plafond=(230, 140, 150), motif_sol="parquet",
                           heure="soir", seed=173,
                           objets=[("guirlande",), ("banniere", 0.5, (250, 200, 70), "SPECTACLE"),
                                   ("porte", 0.08, (120, 60, 70))]),
    "villa": Villa("parc", heure="jour", herbe=(110, 210, 140), seed=174, arbres=4, chemin=False),
    "revele": Projecteur(couleur=(200, 170, 255), fond=(30, 20, 60)),
    "question": Projecteur(couleur=(255, 190, 120), fond=(50, 24, 20)),
}

# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, à dix ans, tu peux *changer* de parents.", "salle", cam="recul", trans="noir",
         sfx="whoosh", cible="lou",
         acteurs=[A("lou", 0.5, 0.35, pose="montre", face="emerveille", look=1),
                  A("juge", 0.5, 0.95, pose="attente", face="neutre")]),
    Plan("Une seule fois. Pour *toute* ta vie.", "salle", cam="gros", sfx="boum", texte_ecran="1 SEULE FOIS",
         couleur_texte=OR, cible="juge", fx=["poussiere"],
         acteurs=[A("juge", 0.5, 0.5, pose="montre", face="mefiant", parle=True)]),
    # --- Enzo et son père
    Plan("Enzo a dix ans demain. Et il a déjà *choisi*.", "appart", cam="moyen", trans="whip", sfx="tic",
         acteurs=[A("enzo", 0.42, 0.3, pose="bras_croises", face="determine", look=1)]),
    Plan("Son père rentre de l'usine à minuit, *épuisé*.", "appart", cam="large", sfx="tic",
         acteurs=[A("papa", 0.1, 0.5, marche=True, vers=(0.55, 0.45), face="endormi", pose="attente"),
                  A("enzo", 0.82, 0.3, pose="bras_croises", face="colere", look=-1)]),
    Plan("Encore une fois, il a raté son *spectacle*.", "spectacle", cam="travelling", trans="flash",
         sfx="battement", cible="enzo",
         acteurs=[A("enzo", 0.5, 0.4, pose="salue>attente", a=0.4, face="content>triste", look=-1),
                  A("lou", 0.2, 0.2, pose="joie", face="rire", look=1)]),
    Plan("Chez les Dumont, au contraire, tout est *parfait*.", "villa", cam="large", trans="whip", sfx="ding",
         fx=["lumiere"],
         acteurs=[A("mdumont", 0.62, 0.45, pose="salue", face="heureux", look=-1),
                  A("mmedumont", 0.8, 0.45, pose="salue", face="heureux", look=-1),
                  A("enzo", 0.3, 0.3, pose="debout", face="emerveille", look=1)]),
    Plan("Des cadeaux, une piscine, des sourires *partout*.", "villa", cam="travelling", sfx="pop",
         fx=["confettis"], cible="enzo",
         acteurs=[A("enzo", 0.3, 0.3, pose="joie", face="rire", saut=True),
                  A("mdumont", 0.62, 0.45, pose="donne", face="heureux", look=-1)]),
    Plan("Madame Dumont lui murmure : choisis-*nous*.", "villa", cam="reaction", sfx="whoosh", cible="mmedumont",
         acteurs=[A("mmedumont", 0.55, 0.35, pose="tend", face="heureux", look=-1, parle=True),
                  A("enzo", 0.3, 0.3, pose="debout", face="emerveille", look=1)]),
    Plan("Ce soir-là, Enzo ne dit *rien* à son père.", "appart", cam="moyen", trans="noir", sfx="tic",
         acteurs=[A("enzo", 0.3, 0.3, pose="bras_croises", face="gene", look=-1),
                  A("papa", 0.65, 0.4, pose="assis", face="endormi", look=-1)]),
    Plan("Mais son père a tout *compris*.", "appart", cam="tres_gros", sfx="battement", cible="papa",
         acteurs=[A("papa", 0.65, 0.4, pose="assis", face="triste", look=-1, regard=(-0.6, 0))]),
    # --- la Cérémonie
    Plan("Le jour de la Cérémonie, la salle est *pleine*.", "salle", cam="plongee_lente", trans="flash",
         sfx="whoosh", cible="enzo",
         acteurs=[A("juge", 0.5, 0.95, pose="attente", face="neutre"),
                  A("enzo", 0.5, 0.2, pose="attente", face="inquiet", look=1),
                  A("papa", 0.12, 0.45, pose="attente", face="triste", look=1),
                  A("mdumont", 0.82, 0.45, pose="bras_croises", face="heureux", look=-1),
                  A("mmedumont", 0.95, 0.55, pose="salue", face="heureux", look=-1)]),
    Plan("Enzo, avance. Et dis-nous ton *choix*.", "salle", cam="gros", sfx="tic", cible="juge",
         acteurs=[A("juge", 0.5, 0.6, pose="montre", face="neutre", parle=True)]),
    Plan("Il regarde son père une *dernière* fois.", "salle", cam="reaction", sfx="battement", cible="papa",
         acteurs=[A("papa", 0.4, 0.3, pose="attente", face="triste", look=1, tremble=0.2)]),
    Plan("Puis il dit : je choisis les *Dumont*.", "salle", cam="moyen", sfx="boum", fx=["tremble"], cible="enzo",
         acteurs=[A("enzo", 0.35, 0.3, pose="montre", face="determine", look=1, parle=True),
                  A("mmedumont", 0.72, 0.4, pose="joie", face="rire", look=-1)]),
    Plan("Son père sourit. Et lui tend son *écharpe*.", "salle", cam="gros", sfx="ding", cible="papa",
         acteurs=[A("papa", 0.45, 0.3, pose="donne", face="content", look=1),
                  A("enzo", 0.8, 0.3, pose="attente", face="gene", look=-1)]),
    # --- le retournement
    Plan("Mais la juge ouvre le *registre*. Et pâlit.", "salle", cam="zoom", trans="whip", sfx="glitch",
         cible="juge", dessin=registre(0.2),
         acteurs=[A("juge", 0.5, 0.75, pose="reflechit>choc", a=0.6, face="mefiant>choc")]),
    Plan("Les Dumont ont déjà eu un fils. Il les a *quittés*.", "revele", cam="moyen", trans="flash", sfx="boum",
         dessin=registre(0.0), cible="mdumont",
         acteurs=[A("mdumont", 0.4, 0.45, pose="bras_croises", face="heureux"),
                  A("mmedumont", 0.62, 0.5, pose="attente", face="heureux")]),
    Plan("À dix ans, il a changé de parents. Ce garçon, c'était *Paul*.", "salle", cam="reaction",
         sfx="battement", fx=["rouge"], cible="enzo",
         acteurs=[A("enzo", 0.5, 0.3, pose="debout>choc", a=0.5, face="choc>horreur")]),
    Plan("Son *père*. Né riche. Il a tout quitté.", "salle", cam="tres_gros", sfx="boum", cible="papa",
         acteurs=[A("papa", 0.45, 0.3, pose="attente", face="pleure", tremble=0.3)]),
    Plan("Enzo se retourne. Les sourires des Dumont ne *bougent* pas.", "salle", cam="gros", sfx="glitch",
         fx=["noir_blanc", "clignote"], cible="mmedumont",
         acteurs=[A("mmedumont", 0.45, 0.35, pose="debout", face="heureux", regard=(0, 0)),
                  A("mdumont", 0.7, 0.4, pose="debout", face="heureux", regard=(0, 0))]),
    Plan("Personne n'a jamais vu un Dumont *pleurer*.", "revele", cam="recul", sfx="battement",
         fx=["noir_blanc"], cible="mmedumont",
         acteurs=[A("mmedumont", 0.4, 0.35, pose="debout", face="heureux"),
                  A("mdumont", 0.62, 0.4, pose="debout", face="heureux")]),
    Plan("Dans cette salle, un seul homme *pleure*. Son père.", "salle", cam="tres_gros", trans="zoom",
         sfx="ding", cible="papa",
         acteurs=[A("papa", 0.45, 0.3, pose="pleure", face="pleure")]),
    Plan("Alors Enzo *déchire* le papier.", "salle", cam="moyen", sfx="boum", fx=["tremble"],
         dessin=papier(0.3), cible="enzo",
         acteurs=[A("enzo", 0.5, 0.3, pose="tend>colere", a=0.3, face="determine>colere")]),
    Plan("Et il court se jeter dans les bras de son *père*.", "salle", cam="travelling", trans="whip",
         sfx="whoosh", fx=["lumiere", "coeurs"], cible="enzo",
         acteurs=[A("enzo", 0.8, 0.3, court=True, vers=(0.45, 0.3), face="pleure", look=-1),
                  A("papa", 0.3, 0.3, pose="tend>joie", a=0.6, face="pleure>heureux", look=1,
                    aura=(255, 210, 150))]),
    Plan("Et toi, tu aurais *changé* de parents ?", "question", cam="zoom", trans="noir", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR, cible="enzo",
         acteurs=[A("enzo", 0.5, 0.3, pose="attente", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #17 : Le Choix",
    "file": "DansCeMonde-017-LeChoix.mp4",
    "voice": "Orus",
    "musique": "tension",
    "tiktok_title": "Dans ce monde, tu peux changer de parents 👨‍👦",
    "caption": ("Dans ce monde, à dix ans, tu peux changer de parents. Une seule fois. "
                "Enzo a choisi la famille parfaite… sans savoir qui l'avait déjà quittée. "
                "Et toi, tu aurais changé de parents ? 👀 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
