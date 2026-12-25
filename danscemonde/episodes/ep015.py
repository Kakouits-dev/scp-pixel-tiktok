"""Dans ce monde... #15 : « Le Mensonge ».
Règle : chaque mensonge devient vrai, pour tout le monde sauf pour celui qui l'a dit.
Tom, douze ans, dont la mère ne le regarde jamais dans les yeux, ment un jour pour faire taire les moqueries :
« mon père viendra me chercher ». Un père apparaît, que tout le monde voit sauf lui.
Twist : sous le lit de Maman, une boîte : un bonnet de bébé et une lettre. Il y a douze ans, son bébé est mort
et elle a crié à tout le monde « mon fils est vivant ». Le mensonge, c'est Tom. Il est vrai pour tout le monde,
sauf pour celle qui l'a dit : sa mère ne l'a jamais vu. Elle ne le voit pas, mais elle sent sa main.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Rue, Projecteur, SKIES
from core import (BW, BH, W, H, HORIZON, VPX, place, rgba, shade, mix, rng, clamp, back_out, grad_v, add_glow,
                  multiply_light, toward_vp, text_layer, paste_c, scaled)
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (255, 96, 96)
MAUVE = (200, 160, 255)

# ---------------------------------------------------------------------- personnages
CAST = {
    "tom": Perso("Tom", cheveux="touffe", couleur_cheveux=(214, 120, 50), accessoire="echarpe",
                 couleur_acc=(80, 190, 150), taille=0.7),
    "maman": Perso("Maman", cheveux="chignon", couleur_cheveux=(70, 46, 40), accessoire="collier",
                   couleur_acc=(190, 120, 230)),
    "pere": Perso("Le père", cheveux="court", couleur_cheveux=(214, 120, 50), accessoire="cravate",
                  couleur_acc=(200, 70, 70), chapeau="chapeau", couleur_chapeau=(70, 60, 80)),
    "lucas": Perso("Lucas", cheveux="pic", couleur_cheveux=(40, 34, 30), chapeau="casquette",
                   couleur_chapeau=(60, 110, 220), taille=0.72),
    "ines": Perso("Inès", cheveux="boucles", couleur_cheveux=(60, 36, 30), accessoire="sac",
                  couleur_acc=(250, 170, 60), taille=0.68),
}


# ---------------------------------------------------------------------- décor sur mesure
class Ecole(Decor):
    """Cour d'école au coucher du soleil : façade en briques roses, horloge, marelle, arbres d'automne."""

    def __init__(self, heure="soir", brique=(214, 120, 110), seed=151):
        super().__init__(heure, seed)
        self.brique = brique

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, SKIES[self.heure])
        add_glow(a, VPX + 380, HORIZON - 260, 520, (255, 190, 120), 0.9)
        r = rng(self.seed)
        d = self.canvas()
        # sol de la cour
        d.polygon([(0, HORIZON + 40), (BW, HORIZON + 40), (BW, BH), (0, BH)], fill=rgba((150, 140, 160)))
        self.flush()
        self.a[HORIZON + 40:] = grad_v(BW, BH - HORIZON - 40, [(0, (140, 128, 150)), (1, (190, 176, 180))])
        # façade
        b = self.brique
        x0, x1, top, bot = 120, BW - 120, HORIZON - 820, HORIZON + 60
        self.box(x0, top, x1, bot, b, k=0.0)
        d = self.canvas()
        for yy in range(int(top) + 40, int(bot), 46):
            d.line([x0, yy, x1, yy], fill=rgba(shade(b, -0.1)), width=3)
        d.rectangle([x0 - 30, top - 60, x1 + 30, top], fill=rgba(shade(b, -0.35)))
        # fenêtres éclairées
        for row in range(2):
            for c in range(5):
                if c == 2:
                    continue
                wx0 = x0 + 70 + c * 270
                wy0 = top + 110 + row * 300
                d.rectangle([wx0, wy0, wx0 + 190, wy0 + 200], fill=rgba((255, 222, 160)))
                d.rectangle([wx0, wy0, wx0 + 190, wy0 + 200], outline=rgba((250, 244, 230)), width=12)
                d.line([wx0 + 95, wy0, wx0 + 95, wy0 + 200], fill=rgba((250, 244, 230)), width=8)
                self.glows.append((wx0 + 95, wy0 + 100, 60, (255, 220, 150)))
        # porte et enseigne
        cx = VPX
        d.rectangle([cx - 140, bot - 420, cx + 140, bot], fill=rgba((90, 70, 110)))
        d.rectangle([cx - 120, bot - 400, cx + 120, bot], fill=rgba((120, 170, 200)))
        d.line([cx, bot - 400, cx, bot], fill=rgba((90, 70, 110)), width=10)
        d.rounded_rectangle([cx - 230, top + 30, cx + 230, top + 120], radius=20, fill=rgba((255, 246, 226)))
        lay = text_layer("ÉCOLE", 70, fill=(120, 60, 90), shadow=False, sw=1)
        paste_c(self.img, lay, cx, top + 75)
        self.sphere(cx, top + 260, 90, (250, 244, 230), gloss=0.4)
        d = self.canvas()
        d.line([cx, top + 260, cx, top + 195], fill=rgba((40, 30, 40)), width=10)
        d.line([cx, top + 260, cx + 50, top + 280], fill=rgba((40, 30, 40)), width=10)
        # marelle
        cols = [(255, 140, 120), (120, 200, 230), (255, 214, 100), (170, 220, 140)]
        for k in range(6):
            y0 = HORIZON + 260 + k * 150
            w = 80 + k * 22
            d.rectangle([VPX - 420 - w, y0, VPX - 420 + w, y0 + 120], outline=rgba(cols[k % 4]), width=10)
        # arbres d'automne
        for x, y, s in ((60, HORIZON + 300, 1.3), (BW - 60, HORIZON + 380, 1.5), (BW - 240, HORIZON + 60, 0.8)):
            self.tree(x, y, s, col=(230, 130, 60), trunk=(110, 70, 50))
        # feuilles au sol
        d = self.canvas()
        for _ in range(120):
            x, y = r.uniform(0, BW), r.uniform(HORIZON + 80, BH)
            rr = r.uniform(6, 16) * (y - HORIZON) / 900
            d.ellipse([x - rr * 1.6, y - rr, x + rr * 1.6, y + rr], fill=rgba(r.choice([(240, 150, 60), (220, 90, 60),
                                                                                       (250, 200, 80)])))
        # grilles de l'école au premier plan
        for side in (-1, 1):
            gx = VPX + side * 760
            d.rectangle([gx - 26, BH - 1500, gx + 26, BH - 300], fill=rgba((60, 70, 90)))
            self.sphere(gx, BH - 1510, 40, (240, 200, 90))
        self.flush()
        multiply_light(self.a, VPX, HORIZON, 1600, self.light, 0.25)


# ---------------------------------------------------------------------- dessins sur mesure
def carte(lignes, fond=(255, 246, 226), encre=(70, 40, 60), apparait=0.1, y=0.4, taille=84):
    """Une feuille de papier (lettre, faire-part) qui apparaît en grand au centre de l'image."""
    cache = {}

    def dessin(img, t, ctx):
        if t < apparait:
            return
        k = back_out(clamp((t - apparait) / 0.3))
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * y
        w, h = 400 * k, (90 + 62 * len(lignes)) * k
        dr.rounded_rectangle([cx - w + 14, cy - h + 18, cx + w + 14, cy + h + 18], radius=26, fill=(0, 0, 0, 90))
        dr.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], radius=26, fill=fond + (255,),
                             outline=(160, 120, 110, 255), width=6)
        n = len(lignes)
        for i, ln in enumerate(lignes):
            if ln not in cache:
                cache[ln] = text_layer(ln, taille, fill=encre, shadow=False, sw=1, max_w=720)
            paste_c(img, scaled(cache[ln], k), cx, cy + (i - (n - 1) / 2) * 118 * k)
    return dessin


def bonnet(apparait=0.1):
    """Un minuscule bonnet de bébé bleu, posé dans une boîte en carton ouverte."""

    def dessin(img, t, ctx):
        if t < apparait:
            return
        k = back_out(clamp((t - apparait) / 0.35))
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.88
        bw, bh = 330 * k, 170 * k
        dr.polygon([(cx - bw, cy - bh), (cx + bw, cy - bh), (cx + bw * 0.9, cy + bh), (cx - bw * 0.9, cy + bh)],
                   fill=(196, 150, 100, 255), outline=(60, 40, 40, 255))
        dr.polygon([(cx - bw, cy - bh), (cx - bw * 1.3, cy - bh * 1.8), (cx - bw * 0.2, cy - bh * 1.6)],
                   fill=(220, 176, 120, 255))
        dr.polygon([(cx + bw, cy - bh), (cx + bw * 1.3, cy - bh * 1.8), (cx + bw * 0.2, cy - bh * 1.6)],
                   fill=(220, 176, 120, 255))
        r = 120 * k
        dr.pieslice([cx - r, cy - bh - r * 0.9, cx + r, cy - bh + r * 1.1], 180, 360, fill=(150, 200, 250, 255),
                    outline=(40, 40, 60, 255), width=max(2, int(6 * k)))
        dr.ellipse([cx - 26 * k, cy - bh - r * 1.05, cx + 26 * k, cy - bh - r * 0.55], fill=(255, 255, 255, 255))
        for i in range(-3, 4):
            dr.line([cx + i * 32 * k, cy - bh - r * 0.7, cx + i * 34 * k, cy - bh + 6 * k],
                    fill=(120, 170, 230, 255), width=max(2, int(5 * k)))
    return dessin


def chaise_vide(x=0.7, d=0.4):
    """Petit halo pâle sur la chaise vide : la place du père que Tom ne voit pas."""

    def dessin(img, t, ctx):
        wx, wy, s = place(x, d)
        sx, sy = ctx.w2s(wx, wy)
        z = ctx.zoom * s
        dr = ImageDraw.Draw(img, "RGBA")
        dr.rectangle([sx - 90 * z, sy - 300 * z, sx - 70 * z, sy], fill=(120, 80, 60, 255))
        dr.rectangle([sx + 70 * z, sy - 160 * z, sx + 90 * z, sy], fill=(120, 80, 60, 255))
        dr.rectangle([sx - 90 * z, sy - 180 * z, sx + 90 * z, sy - 150 * z], fill=(150, 100, 70, 255))
        dr.rectangle([sx - 90 * z, sy - 320 * z, sx - 70 * z, sy - 150 * z], fill=(150, 100, 70, 255))
        for i in range(3):
            dr.rectangle([sx - 90 * z, sy - (300 - i * 50) * z, sx - 70 * z, sy - (280 - i * 50) * z],
                         fill=(170, 120, 80, 255))
    return dessin


# ---------------------------------------------------------------------- décors
DECORS = {
    "rue": Rue(heure="jour", couleurs=((250, 210, 230), (170, 220, 200), (255, 226, 160), (180, 190, 240)),
               sol=(150, 140, 150), seed=151),
    "ecole": Ecole(),
    "cuisine": Interieur(mur=(110, 190, 190), sol=(230, 200, 150), plafond=(220, 246, 240), motif_sol="carrelage",
                         heure="nuit", seed=152,
                         objets=[("fenetre", 0.2), ("horloge", 0.55), ("etagere", 0.82),
                                 ("table", 0.5, 0.55, (230, 120, 90)), ("plante", 0.06, 0.75, (80, 170, 110))]),
    "chambre": Interieur(mur=(250, 196, 120), sol=(120, 90, 120), plafond=(255, 236, 200), motif_sol="moquette",
                         heure="nuit", seed=153, lampe_plafond=False,
                         objets=[("fenetre", 0.75), ("tableau", 0.25, (130, 170, 230)),
                                 ("lit", 0.68, 0.7, (190, 120, 230)), ("lampe", 0.1, 0.65, (255, 200, 150)),
                                 ("tapis", 0.4, 0.35, (90, 170, 160))]),
    "revele": Projecteur(couleur=(220, 190, 255), fond=(40, 24, 60)),
    "question": Projecteur(couleur=(255, 200, 140), fond=(50, 30, 40)),
}

# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, chaque mensonge devient *vrai*.", "rue", cam="zoom", trans="noir", sfx="whoosh",
         fx=["poussiere"], texte_ecran="MENSONGE = VRAI", couleur_texte=OR, cible="tom",
         acteurs=[A("tom", 0.5, 0.4, face="neutre>choc", a=0.6),
                  A("ines", 0.15, 0.75, marche=True, vers=(0.35, 0.75), face="content"),
                  A("lucas", 0.9, 0.7, marche=True, vers=(0.72, 0.7), look=-1, face="rire")]),
    Plan("Pour tout le monde. Sauf pour celui qui l'a *dit*.", "rue", cam="tres_gros", sfx="boum",
         acteurs=[A("tom", 0.5, 0.4, pose="attente", face="inquiet", regard=(0.4, 0))]),
    # --- Tom
    Plan("Tom, douze ans, ne ment jamais.", "chambre", cam="moyen", trans="whip", sfx="pop", texte_ecran="12 ANS",
         couleur_texte=OR, acteurs=[A("tom", 0.4, 0.35, pose="bras_croises", face="fier")]),
    Plan("Mais sa maman ne le regarde *jamais* dans les yeux.", "cuisine", cam="large", trans="coupe",
         sfx="battement",
         acteurs=[A("maman", 0.65, 0.45, pose="attente", face="triste", look=1, regard=(0.8, -0.3)),
                  A("tom", 0.3, 0.3, pose="tend", face="triste", look=1)]),
    Plan("Il lui parle. Elle fixe le *mur*.", "cuisine", cam="gros", cible="maman",
         acteurs=[A("maman", 0.65, 0.45, pose="reflechit", face="vide", look=1, regard=(1, -0.2))]),
    # --- le mensonge
    Plan("À l'école, Lucas ricane : t'as même pas de *père* !", "ecole", cam="travelling", trans="whip",
         sfx="whoosh", cible="lucas",
         acteurs=[A("lucas", 0.3, 0.4, pose="montre", face="malicieux", parle=True),
                  A("ines", 0.12, 0.55, pose="joie", face="rire"),
                  A("tom", 0.68, 0.35, pose="attente", face="gene", look=-1)]),
    Plan("Tom serre les poings. Et il *ment*.", "ecole", cam="reaction", sfx="battement", fx=["rouge"],
         acteurs=[A("tom", 0.68, 0.35, pose="colere", face="colere", look=-1, tremble=0.4)]),
    Plan("Mon père viendra me chercher *ce soir* !", "ecole", cam="moyen", sfx="glitch", fx=["tremble"],
         acteurs=[A("tom", 0.6, 0.35, pose="triomphe", face="determine", look=-1, parle=True),
                  A("lucas", 0.28, 0.4, pose="recule", face="choc")]),
    # --- le père que tout le monde voit
    Plan("À seize heures, toute la cour se *fige*.", "ecole", cam="large", trans="flash", sfx="tic",
         texte_ecran="16H00", couleur_texte=OR,
         acteurs=[A("lucas", 0.2, 0.45, pose="choc", face="choc", look=1),
                  A("ines", 0.36, 0.55, pose="mains_tete", face="emerveille", look=1),
                  A("pere", 0.75, 0.6, pose="salue", face="heureux", look=-1)]),
    Plan("Un homme roux salue Tom. Il dit : *mon fils*.", "ecole", cam="zoom", sfx="ding", cible="pere",
         acteurs=[A("pere", 0.6, 0.5, pose="salue", face="heureux", look=-1, parle=True),
                  A("ines", 0.25, 0.4, pose="choc", face="emerveille", look=1)]),
    Plan("Mais Tom, lui, ne voit qu'un trottoir *vide*.", "ecole", cam="tres_gros", trans="whip", sfx="glitch",
         fx=["noir_blanc"],
         acteurs=[A("tom", 0.45, 0.35, pose="debout>choc", face="choc>horreur", a=0.4, look=1)]),
    Plan("Le soir, Maman met trois assiettes.", "cuisine", cam="recul", trans="noir", sfx="pop",
         compteur=(2, 3, " ASSIETTES"), couleur_texte=OR, dessin=chaise_vide(0.72, 0.5),
         acteurs=[A("maman", 0.45, 0.5, pose="donne", face="heureux", look=1)]),
    Plan("Elle rit avec la chaise *vide*. Tom a un père.", "cuisine", cam="moyen", sfx="tic",
         dessin=chaise_vide(0.72, 0.5),
         acteurs=[A("maman", 0.45, 0.5, pose="joie", face="rire", look=1, parle=True),
                  A("tom", 0.2, 0.3, pose="attente", face="vide", look=1)]),
    Plan("Un père qu'il ne verra *jamais*.", "revele", cam="gros", trans="flash", sfx="boum",
         fx=["poussiere"], acteurs=[A("tom", 0.5, 0.3, pose="pleure", face="pleure")]),
    # --- la boîte
    Plan("Cette nuit-là, sous le lit de Maman, il trouve une *boîte*.", "chambre", cam="plongee_lente",
         trans="noir", sfx="battement",
         acteurs=[A("tom", 0.45, 0.3, pose="genoux", face="inquiet", regard=(0, 1))]),
    Plan("Dedans, un bonnet de bébé. Et une date : *il y a douze ans*.", "chambre", cam="tres_gros", sfx="ding",
         dessin=bonnet(0.15), cible="tom",
         acteurs=[A("tom", 0.45, 0.3, pose="genoux", face="choc", regard=(0, 1))]),
    Plan("Puis une lettre, de la main de Maman.", "chambre", cam="zoom", sfx="whoosh", fx=["sepia"],
         dessin=carte(["Mon bébé est parti", "à trois jours."], apparait=0.2, y=0.22),
         acteurs=[A("tom", 0.45, 0.3, pose="genoux", face="peur", tremble=0.4)]),
    Plan("Alors j'ai crié à tout le monde : *mon fils est vivant*.", "chambre", cam="reaction", sfx="glitch",
         fx=["sepia", "tremble"], dessin=carte(["« Mon fils", "est vivant. »"], apparait=0.25, taille=96, y=0.22),
         acteurs=[A("tom", 0.45, 0.3, pose="genoux>choc", face="horreur", a=0.5)]),
    # --- le retournement
    Plan("Le mensonge, ce n'est pas son père.", "revele", cam="large", trans="flash", sfx="boum",
         acteurs=[A("tom", 0.5, 0.3, pose="mains_tete", face="horreur", tremble=0.5)]),
    Plan("Le mensonge, c'est *lui*.", "revele", cam="reaction", sfx="glitch", fx=["rouge", "clignote"],
         acteurs=[A("tom", 0.5, 0.3, pose="choc", face="vide", etiquette="MENSONGE", couleur_etiquette=ROUGE,
                    opacite="1>0.7")]),
    Plan("Vrai pour tout le monde. Sauf pour celle qui l'a dit.", "chambre", cam="travelling", trans="whip",
         sfx="whoosh", cible="maman",
         acteurs=[A("maman", 0.65, 0.45, pose="assis", face="triste", look=-1, regard=(-0.6, 0.4)),
                  A("tom", 0.3, 0.3, pose="attente", face="pleure", look=1)]),
    Plan("Depuis douze ans, Maman ne l'a *jamais vu*.", "chambre", cam="tres_gros", sfx="battement",
         compteur=(0, 12, " ANS"), couleur_texte=MAUVE,
         acteurs=[A("maman", 0.65, 0.45, pose="assis", face="pleure", look=-1, regard=(-1, 0.6))]),
    Plan("Elle borde un lit vide. Elle parle à une chambre *vide*.", "chambre", cam="moyen", fx=["poussiere"],
         acteurs=[A("maman", 0.6, 0.45, pose="tend", face="triste", look=-1, regard=(-1, 0.5), parle=True),
                  A("tom", 0.32, 0.3, pose="attente", face="pleure", look=1, opacite=0.85)]),
    Plan("Tom pose sa main sur la sienne. Elle *frissonne*.", "chambre", cam="gros", sfx="ding",
         fx=["lumiere"], cible="maman",
         acteurs=[A("tom", 0.42, 0.3, pose="tend", face="soulage", look=1, aura=(255, 220, 160)),
                  A("maman", 0.6, 0.45, pose="assis>tend", face="choc>pleure", a=0.5, look=-1,
                    aura=(255, 220, 160))]),
    Plan("Elle ne le voit pas. Mais elle murmure : *je te sens*.", "chambre", cam="moyen", sfx="battement",
         fx=["coeurs", "lumiere"],
         acteurs=[A("tom", 0.42, 0.3, pose="tend", face="pleure", look=1, aura=(255, 220, 160)),
                  A("maman", 0.6, 0.45, pose="tend", face="soulage", look=-1, regard=(-1, 0.5),
                    aura=(255, 220, 160), parle=True)]),
    Plan("Et toi, quel mensonge voudrais-tu rendre *vrai* ?", "question", cam="zoom", trans="noir", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR, cible="tom",
         acteurs=[A("tom", 0.5, 0.3, pose="montre", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #15 : Le Mensonge",
    "file": "DansCeMonde-015-LeMensonge.mp4",
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, chaque mensonge devient vrai 🤥",
    "caption": ("Dans ce monde, chaque mensonge devient vrai… pour tout le monde sauf pour celui qui l'a dit. "
                "Tom a menti une fois. Il n'aurait jamais dû ouvrir la boîte sous le lit. "
                "Et toi, quel mensonge voudrais-tu rendre vrai ? 🤥 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
