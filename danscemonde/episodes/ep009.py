"""Dans ce monde... #9 : « Le Silence ».
Règle : le jour de tes douze ans, ton toi du futur te parle une seule fois, une seule phrase, dans le Grand Cornet.
Twist : Nathan n'entend que le silence, tout le monde croit qu'il mourra jeune ; il vit donc chaque jour à fond
et arrive à quatre-vingts ans. Quand vient son tour de parler au petit Nathan, il sait quoi dire... et choisit de
se taire : le silence, c'est lui qui l'a choisi, parce que c'est ce silence qui lui a appris à vivre.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Exterieur, Projecteur
from core import (BW, BH, W, H, HORIZON, VPX, FAR_Y, grad_v, add_glow, multiply_light, rgba, shade, mix, rng,
                  place, lerp, ease, clamp, font, toward_vp)
from film import Plan, A

OR = (255, 214, 64)
BLEU_TXT = (150, 210, 255)
ROSE_TXT = (255, 150, 180)

# ---------------------------------------------------------------------- personnages
ECHARPE = (240, 140, 60)
CAST = {
    "nathan": Perso("Nathan", cheveux="meche", couleur_cheveux=(58, 42, 40), accessoire="echarpe",
                    couleur_acc=ECHARPE, taille=0.86),
    "vieux": Perso("Nathan à 80 ans", cheveux="meche", couleur_cheveux=(236, 236, 242), lunettes=True,
                   accessoire="echarpe", couleur_acc=ECHARPE, taille=0.95),
    "maman": Perso("Maman", cheveux="chignon", couleur_cheveux=(120, 70, 50), accessoire="collier",
                   couleur_acc=(60, 190, 180)),
    "papa": Perso("Papa", cheveux="court", couleur_cheveux=(58, 42, 40), accessoire="cravate",
                  couleur_acc=(120, 70, 160), taille=1.08),
    "jade": Perso("Jade", cheveux="queue", couleur_cheveux=(240, 190, 80), accessoire="noeud",
                  couleur_acc=(230, 70, 90), taille=0.85),
    "hugo": Perso("Hugo", cheveux="pic", couleur_cheveux=(150, 80, 40), chapeau="casquette",
                  couleur_chapeau=(60, 120, 220), taille=0.88),
    "lina": Perso("Lina", cheveux="long", couleur_cheveux=(30, 26, 30), accessoire="sac",
                  couleur_acc=(110, 190, 110), taille=0.86),
    "eleve": Perso("Élève", cheveux="boucles", couleur_cheveux=(200, 110, 60), accessoire="noeud",
                   couleur_acc=(250, 200, 70), taille=0.87),
    "gardien": Perso("Gardien du Cornet", cheveux="chauve", chapeau="haut_de_forme", couleur_chapeau=(90, 50, 120),
                     accessoire="cape", couleur_acc=(110, 60, 150), taille=1.1),
    "petit1": Perso("Petite-fille", cheveux="queue", couleur_cheveux=(58, 42, 40), accessoire="noeud",
                    couleur_acc=(255, 120, 160), taille=0.72),
    "petit2": Perso("Petit-fils", cheveux="touffe", couleur_cheveux=(240, 190, 80), accessoire="echarpe",
                    couleur_acc=(90, 170, 230), taille=0.75),
}


# ---------------------------------------------------------------------- décor sur mesure : la Salle des Voix
class SalleDesVoix(Decor):
    """Grande salle à arcades ; au fond, sur un socle, le Grand Cornet doré qui transmet la voix du futur.
    palette "nuit" (cérémonie bleu nuit, bougies) ou "matin" (soixante-huit ans plus tard, lumière pêche)."""

    BASE = FAR_Y - 20
    BELL = (VPX, FAR_Y - 20 - 330, 180)      # centre x, centre y, rayon du pavillon

    def __init__(self, palette="nuit", seed=91):
        super().__init__("nuit" if palette == "nuit" else "jour", seed)
        self.pal = palette
        self.light = (180, 200, 255) if palette == "nuit" else (255, 222, 180)

    def build(self):
        nuit = self.pal == "nuit"
        wall = (54, 66, 128) if nuit else (250, 200, 160)
        col_ = shade(wall, -0.18)
        sky = ([(0, (12, 16, 46)), (1, (46, 60, 130))] if nuit else
               [(0, (130, 190, 240)), (0.7, (255, 214, 180)), (1, (255, 236, 200))])
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, shade(wall, -0.35)), (0.45, wall), (1, wall)])
        base = self.BASE
        r = rng(self.seed)
        d = self.canvas()
        # arcades vitrées
        xs = [150, 470, 1150, 1470]
        for x in xs:
            x0, x1, y0, y1 = x - 115, x + 115, 470, 1180
            d.rectangle([x0 - 26, y0 - 26, x1 + 26, y1 + 26], fill=rgba(col_))
            d.ellipse([x0 - 26, y0 - 140, x1 + 26, y0 + 110], fill=rgba(col_))
        self.flush()
        for x in xs:
            x0, x1, y0, y1 = x - 115, x + 115, 470, 1180
            d = self.canvas()
            d.ellipse([x0, y0 - 115, x1, y0 + 115], fill=rgba(sky[0][1]))
            self.flush()
            self.a[y0:y1, x0:x1] = grad_v(x1 - x0, y1 - y0, sky)
            d = self.canvas()
            d.line([(x, y0 - 110), (x, y1)], fill=rgba(shade(col_, -0.2)), width=10)
            d.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], fill=rgba(shade(col_, -0.2)), width=10)
            if nuit:
                for _ in range(12):
                    sx, sy = r.uniform(x0 + 10, x1 - 10), r.uniform(y0 - 60, y1 - 20)
                    d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=rgba((255, 255, 230)))
            self.flush()
            if not nuit:
                add_glow(self.a, x, (y0 + y1) / 2, 260, (255, 240, 210), 0.45)
        # frise dorée
        d = self.canvas()
        d.rectangle([0, 330, BW, 380], fill=rgba((210, 160, 70)))
        for x in range(0, BW, 80):
            d.ellipse([x + 26, 342, x + 54, 370], fill=rgba((255, 220, 120)))
        # sol de marbre en damier
        self.flush()
        fa, fb = ((58, 66, 112), (94, 102, 154)) if nuit else ((236, 206, 176), (255, 238, 214))
        self.a[base:] = grad_v(BW, BH - base, [(0, shade(fa, -0.1)), (1, fb)])
        d = self.canvas()
        for k in range(-14, 15):
            d.line([VPX + k * 80, base, VPX + k * 380, BH], fill=rgba(shade(fb, 0.12)), width=5)
        y, step = base, 34
        while y < BH:
            d.line([0, y, BW, y], fill=rgba(shade(fb, 0.12)), width=5)
            step *= 1.3
            y += step
        # tapis rouge et or vers le cornet
        tc = (190, 50, 70) if nuit else (210, 80, 90)
        d.polygon([(VPX - 120, base), (VPX + 120, base), (VPX + 470, BH), (VPX - 470, BH)], fill=rgba(tc))
        d.line([(VPX - 100, base), (VPX - 410, BH)], fill=rgba((240, 190, 80)), width=10)
        d.line([(VPX + 100, base), (VPX + 410, BH)], fill=rgba((240, 190, 80)), width=10)
        # socle
        self.flush()
        self.ground_shadow(VPX, base, 190, 40)
        marbre = (236, 232, 244) if nuit else (250, 244, 236)
        self.box(VPX - 120, base - 30, VPX + 120, base, shade(marbre, -0.1), k=0.03)
        self.box(VPX - 70, base - 150, VPX + 70, base - 30, marbre, k=0.03)
        # le Grand Cornet
        bx, by, R = self.BELL
        gold, dark = (236, 180, 70), (90, 50, 30)
        d = self.canvas()
        d.rectangle([bx - 26, by, bx + 26, base - 150], fill=rgba(shade(gold, -0.25)))
        d.rectangle([bx - 40, base - 170, bx + 40, base - 150], fill=rgba(shade(gold, -0.1)))
        self.flush()
        add_glow(self.a, bx, by, R * 2.6, (255, 210, 120) if nuit else (255, 236, 170), 0.55)
        d = self.canvas()
        n = 9
        for i in range(n):
            k = i / (n - 1)
            rr = R * lerp(1.0, 0.16, k)
            c = mix(shade(gold, 0.15), dark, k ** 0.8)
            d.ellipse([bx - rr, by - rr * 0.94, bx + rr, by + rr * 0.94], fill=rgba(c))
        d.ellipse([bx - R, by - R * 0.94, bx + R, by + R * 0.94], outline=rgba((255, 236, 160)), width=12)
        d.arc([bx - R * 0.85, by - R * 0.8, bx + R * 0.85, by + R * 0.8], 200, 260, fill=rgba((255, 250, 220)),
              width=10)
        self.glows.append((bx, by, 80, (255, 220, 140)))
        # chandeliers (nuit) ou plantes (matin)
        self.flush()
        for (tx, td) in ((0.08, 0.55), (0.92, 0.55), (0.03, 0.1), (0.97, 0.1)):
            fx, fy, s = place(tx, td)
            if nuit:
                d = self.canvas()
                d.rectangle([fx - 10 * s, fy - 420 * s, fx + 10 * s, fy], fill=rgba((200, 150, 60)))
                d.ellipse([fx - 60 * s, fy - 20 * s, fx + 60 * s, fy + 10 * s], fill=rgba((200, 150, 60)))
                for dx in (-60, 0, 60):
                    d.rectangle([fx + (dx - 12) * s, fy - 500 * s, fx + (dx + 12) * s, fy - 420 * s],
                                fill=rgba((250, 244, 230)))
                    d.ellipse([fx + (dx - 10) * s, fy - 545 * s, fx + (dx + 10) * s, fy - 500 * s],
                              fill=rgba((255, 210, 100)))
                d.line([(fx - 60 * s, fy - 420 * s), (fx + 60 * s, fy - 420 * s)], fill=rgba((200, 150, 60)),
                       width=int(10 * s) + 1)
                self.glow(fx, fy - 520 * s, 260 * s, (255, 190, 100), 0.5)
                self.glows.append((fx, fy - 520 * s, 70 * s, (255, 200, 110)))
            else:
                self.tree(fx, fy, s * 0.9, col=(110, 190, 120), trunk=(150, 100, 70))
        self.flush()
        multiply_light(self.a, VPX, 1000, 1700, self.light, 0.2)


DECORS = {
    "salle": SalleDesVoix("nuit"),
    "salle_matin": SalleDesVoix("matin", seed=93),
    "classe": Interieur(mur=(176, 222, 204), sol=(186, 140, 100), plafond=(240, 248, 240), objets=[
        ("fenetre", 0.12), ("banniere", 0.55, (50, 120, 100), "6e B"), ("horloge", 0.92),
        ("table", 0.2, 0.62, (220, 170, 110)), ("table", 0.8, 0.62, (220, 170, 110)), ("plante", 0.95, 0.5)],
        heure="jour", lampe_plafond=False, seed=21),
    "cuisine": Interieur(mur=(150, 120, 196), sol=(120, 80, 70), plafond=(170, 150, 210), motif_sol="carrelage",
                         objets=[("fenetre", 0.75), ("horloge", 0.3), ("table", 0.5, 0.6, (200, 130, 80)),
                                 ("lampe", 0.1, 0.6, (255, 190, 120))], heure="nuit", seed=22),
    "chambre": Interieur(mur=(74, 92, 150), sol=(110, 76, 60), plafond=(90, 100, 160), objets=[
        ("fenetre", 0.3), ("etagere", 0.8), ("lit", 0.8, 0.75, ECHARPE), ("lampe", 0.06, 0.55, (255, 200, 130))],
        heure="nuit", lampe_plafond=False, seed=23),
    "plage": Exterieur("plage", heure="soir", seed=24),
    "parc": Exterieur("parc", heure="jour", herbe=(110, 196, 150), seed=25,
                      objets=[("banc", 0.8, 0.45, (200, 110, 80))]),
    "parc_soir": Exterieur("campagne", heure="soir", herbe=(170, 170, 90), seed=26,
                           objets=[("arbre", 0.12, 0.5, (230, 130, 90)), ("banc", 0.72, 0.5, (150, 95, 60))]),
    "noir": Projecteur(couleur=(255, 214, 150), fond=(30, 26, 60)),
    "question": Projecteur(couleur=(170, 220, 255), fond=(20, 50, 70)),
}


# ---------------------------------------------------------------------- dessins sur mesure
def ondes(col=(255, 226, 130)):
    """Ondes dorées qui sortent du Grand Cornet : une voix arrive du futur."""

    def dessin(img, t, ctx):
        bx, by, R = SalleDesVoix.BELL
        dr = ImageDraw.Draw(img, "RGBA")
        for i in range(4):
            f = (t * 0.9 + i / 4) % 1
            rr = R * (1.05 + f * 1.8) * ctx.zoom
            cx, cy = ctx.w2s(bx, by)
            al = int(220 * (1 - f))
            wd = max(3, int(14 * ctx.zoom * (1 - f * 0.6)))
            dr.arc([cx - rr, cy - rr * 0.94, cx + rr, cy + rr * 0.94], 0, 360, fill=col + (al,), width=wd)
    return dessin


# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, à douze ans, ton toi du futur te *parle*.", "salle", cam="zoom", trans="noir",
         sfx="whoosh", fx=["poussiere"], dessin=ondes(),
         acteurs=[A("gardien", 0.82, 0.62, pose="montre", face="mefiant", look=-1),
                  A("hugo", 0.3, 0.45, pose="attente", face="inquiet", look=1, regard=(0.3, -0.6)),
                  A("lina", 0.5, 0.3, pose="debout", face="choc", look=1, regard=(0, -0.8)),
                  A("nathan", 0.7, 0.2, pose="attente", face="emerveille", look=-1, regard=(-0.3, -0.8))],
         cible="lina"),
    Plan("Une seule phrase, une seule fois, dans le *Grand Cornet*.", "salle", cam="recul", sfx="boum",
         texte_ecran="1 SEULE PHRASE", couleur_texte=OR,
         acteurs=[A("gardien", 0.72, 0.7, pose="tend", face="fier", look=-1)]),
    Plan("Hugo entend : *deviens pilote*.", "salle", cam="gros", trans="whip", sfx="ding", dessin=ondes(),
         texte_ecran="« DEVIENS PILOTE »", couleur_texte=BLEU_TXT,
         acteurs=[A("hugo", 0.26, 0.85, pose="debout>joie", face="choc>rire", look=1, regard=(0.6, -0.4), a=0.45)]),
    Plan("Lina entend : ne prends jamais le bus *rouge*.", "salle", cam="moyen", sfx="ding", dessin=ondes(),
         texte_ecran="« PAS LE BUS ROUGE »", couleur_texte=ROSE_TXT,
         acteurs=[A("lina", 0.3, 0.8, pose="mains_tete", face="peur", look=1, regard=(0.6, -0.4)),
                  A("hugo", 0.12, 0.45, pose="joie", face="heureux", look=1)], cible="lina"),
    # --- le silence
    Plan("Puis vient le tour de *Nathan*.", "salle", cam="large", trans="flash", sfx="battement",
         acteurs=[A("hugo", 0.12, 0.35, pose="bras_croises", face="content", look=1),
                  A("nathan", 0.3, 0.4, marche=True, vers=(0.27, 0.82), face="inquiet", look=1),
                  A("lina", 0.88, 0.35, pose="attente", face="inquiet", look=-1),
                  A("gardien", 0.72, 0.72, pose="montre", face="neutre", look=-1)], cible="nathan"),
    Plan("Il colle son oreille au cornet. Et il attend.", "salle", cam="tres_gros", sfx="tic",
         acteurs=[A("nathan", 0.26, 0.85, pose="reflechit", face="inquiet", look=1, regard=(0.8, -0.3))]),
    Plan("Rien. Pas un mot. Juste le *silence*.", "salle", cam="reaction", sfx="glitch", fx=["noir_blanc"],
         texte_ecran="...", couleur_texte=(255, 255, 255),
         acteurs=[A("nathan", 0.26, 0.85, pose="reflechit>choc", face="inquiet>choc", look=1, a=0.55)]),
    Plan("Dans la salle, quelqu'un murmure : il n'a pas de *futur*.", "salle", cam="travelling", sfx="whoosh",
         acteurs=[A("hugo", 0.15, 0.4, pose="recule", face="peur", look=1, parle=True),
                  A("eleve", 0.35, 0.5, pose="montre", face="mefiant", look=1, parle=True),
                  A("lina", 0.6, 0.38, pose="mains_tete", face="horreur", look=1),
                  A("gardien", 0.85, 0.62, pose="bras_croises", face="triste", look=-1)], cible="eleve"),
    Plan("Pas de voix, ça veut dire que tu meurs *avant*.", "salle", cam="zoom", sfx="boum",
         fx=["rouge", "tremble"],
         acteurs=[A("gardien", 0.75, 0.7, pose="bras_croises", face="triste", look=-1),
                  A("nathan", 0.4, 0.55, pose="choc>mains_tete", face="horreur", look=1, tremble=0.4, a=0.3)],
         cible="nathan"),
    # --- la peur
    Plan("À l'école, plus personne ne s'assoit à côté de lui.", "classe", cam="large", trans="whip",
         sfx="whoosh",
         acteurs=[A("nathan", 0.2, 0.25, pose="attente", face="triste", look=1),
                  A("hugo", 0.62, 0.22, pose="bras_croises", face="gene", look=1),
                  A("eleve", 0.8, 0.15, pose="montre", face="mefiant", look=-1, parle=True),
                  A("lina", 0.88, 0.35, pose="attente", face="inquiet", look=-1)], cible="nathan"),
    Plan("Sa mère pleure en cachette dans la cuisine.", "cuisine", cam="moyen", trans="noir", sfx="battement",
         acteurs=[A("maman", 0.55, 0.45, pose="pleure", face="pleure", look=-1),
                  A("nathan", 0.12, 0.75, pose="attente", face="triste", look=1, opacite=0.95)], cible="maman"),
    Plan("Nathan a peur. Chaque matin, il compte les *jours*.", "chambre", cam="gros", trans="whip", sfx="tic",
         texte_ecran="J - ?", couleur_texte=OR,
         acteurs=[A("nathan", 0.4, 0.4, pose="peur", face="peur", look=1, tremble=0.3)]),
    Plan("Puis un soir, il se dit : si je n'ai pas de demain...", "chambre", cam="plongee_lente", sfx="whoosh",
         acteurs=[A("nathan", 0.4, 0.4, pose="reflechit", face="reflechit", look=1, regard=(0.5, -0.6))]),
    Plan("alors je vis *aujourd'hui*.", "chambre", cam="reaction", trans="flash", sfx="ding", fx=["lumiere"],
         acteurs=[A("nathan", 0.4, 0.4, pose="reflechit>triomphe", face="determine", look=1, a=0.3,
                    aura=(255, 210, 130))]),
    # --- vivre
    Plan("Il avoue enfin à Jade qu'il l'*aime*.", "plage", cam="zoom", trans="whip", sfx="pop",
         fx=["coeurs"],
         acteurs=[A("nathan", 0.36, 0.3, pose="tend", face="gene", look=1, parle=True),
                  A("jade", 0.62, 0.32, pose="debout>joie", face="choc>heureux", look=-1, a=0.5)], cible="jade"),
    Plan("Il pardonne à son père. Il rit. Il ose *tout*.", "parc", cam="moyen", trans="whip", sfx="pop",
         fx=["confettis"],
         acteurs=[A("papa", 0.6, 0.35, pose="tend>joie", face="pleure>rire", look=-1, a=0.4),
                  A("nathan", 0.38, 0.3, pose="joie", face="rire", look=1, saut=True)], cible="nathan"),
    Plan("Les jours passent. Puis les années.", "noir", cam="gros", trans="noir", sfx="tic",
         compteur=(12, 80, " ANS"), couleur_texte=OR, fx=["poussiere"],
         acteurs=[A("nathan", 0.5, 0.3, pose="debout", face="content", look=1, opacite="1>0"),
                  A("vieux", 0.5, 0.3, pose="debout", face="soulage", look=1, opacite="0>1")]),
    Plan("Nathan ne meurt pas. Il fête ses *quatre-vingts* ans.", "parc_soir", cam="large", trans="flash",
         sfx="ding", fx=["confettis"],
         acteurs=[A("petit1", 0.3, 0.35, pose="joie", face="rire", look=1, saut=True),
                  A("vieux", 0.5, 0.3, pose="triomphe", face="heureux", look=1),
                  A("petit2", 0.7, 0.35, pose="salue", face="heureux", look=-1)], cible="vieux"),
    # --- le retournement
    Plan("Et ce matin, c'est à lui de parler au petit *Nathan*.", "salle_matin", cam="travelling", trans="noir",
         sfx="whoosh", fx=["poussiere"],
         acteurs=[A("vieux", 0.2, 0.4, marche=True, vers=(0.28, 0.78), face="soulage", look=1)], cible="vieux"),
    Plan("Il se penche vers le Grand Cornet.", "salle_matin", cam="moyen", sfx="battement",
         acteurs=[A("vieux", 0.27, 0.82, pose="debout>tend", face="neutre", look=1, regard=(0.6, -0.3))]),
    Plan("Il sait exactement quoi dire. Il ouvre la bouche...", "salle_matin", cam="gros", sfx="tic",
         acteurs=[A("vieux", 0.27, 0.82, pose="tend", face="determine", look=1, parle=True,
                    regard=(0.6, -0.3))]),
    Plan("et il se *tait*.", "salle_matin", cam="tres_gros", trans="zoom", sfx="boum",
         acteurs=[A("vieux", 0.27, 0.82, pose="tend>debout", face="soulage", look=1, a=0.3)]),
    Plan("Ce silence, c'est *lui* qui l'a choisi.", "salle_matin", cam="recul", sfx="glitch", fx=["lumiere"],
         texte_ecran="C'ÉTAIT LUI", couleur_texte=OR,
         acteurs=[A("vieux", 0.27, 0.82, pose="debout", face="fier", look=-1),
                  A("nathan", 0.62, 0.45, pose="choc", face="emerveille", look=-1, opacite=0.5,
                    aura=(255, 220, 150))], cible="vieux"),
    Plan("Parce que c'est ce silence qui lui a appris à *vivre*.", "salle_matin", cam="large", sfx="ding",
         fx=["lumiere", "poussiere"],
         acteurs=[A("vieux", 0.38, 0.4, pose="salue", face="heureux", look=1),
                  A("nathan", 0.62, 0.42, pose="joie", face="rire", look=-1, opacite=0.55,
                    aura=(255, 220, 150))], cible="vieux"),
    Plan("Et toi, que dirais-tu à ton toi de *douze ans* ?", "question", cam="gros", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR,
         acteurs=[A("nathan", 0.5, 0.3, pose="montre", face="mefiant", look=1, regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #9 : Le Silence",
    "file": "DansCeMonde-009-LeSilence.mp4",
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, ton futur toi te parle 🔮",
    "caption": ("Dans ce monde, à douze ans, ton toi du futur te dit une seule phrase… Nathan, lui, n'entend que "
                "le silence. Et toi, que dirais-tu à ton toi de 12 ans ? 👀 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
