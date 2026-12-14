"""Dans ce monde... #5 : « Les Mots Comptés ».
Règle : on naît avec dix mille mots. Quand ton compteur tombe à zéro, tu ne peux plus jamais parler.
Twist : Max parle sans arrêt et son compteur ne baisse jamais ; son père, lui, n'a jamais dit un mot et Max croit
qu'il le déteste. Au Bureau des Mots, il apprend qu'il est né avec zéro mot : chaque nuit depuis seize ans, son père
lui a donné les siens. Il en a gardé deux, pour ce soir : « mon fils ».
"""
import math
from PIL import Image
from stick import Perso
from decors import Interieur, Rue, Exterieur, Projecteur
from core import CHAR_H, place, lerp, rgba, shade, mix, rng, text_layer, scaled
from film import Plan, A

OR = (255, 200, 70)
JAUNE = (255, 214, 64)
ROUGE = (255, 90, 80)
BLEU = (150, 210, 255)

CAST = {
    "max": Perso("Max", cheveux="touffe", couleur_cheveux=(226, 112, 40), accessoire="echarpe",
                 couleur_acc=(60, 170, 130), taille=0.94),
    "papa": Perso("Paul", cheveux="court", couleur_cheveux=(120, 110, 104), lunettes=True, accessoire="cravate",
                  couleur_acc=(150, 60, 70), taille=1.04),
    "lou": Perso("Lou", cheveux="queue", couleur_cheveux=(140, 90, 200), accessoire="noeud",
                 couleur_acc=(255, 180, 60), taille=0.9),
    "tom": Perso("Tom", cheveux="meche", couleur_cheveux=(30, 26, 34), chapeau="casquette",
                 couleur_chapeau=(60, 110, 210)),
    "employee": Perso("Employée", cheveux="chignon", couleur_cheveux=(96, 62, 50), lunettes=True,
                      accessoire="collier", couleur_acc=(40, 170, 170)),
    "passante": Perso("Passante", cheveux="long", couleur_cheveux=(240, 206, 120), accessoire="sac",
                      couleur_acc=(220, 90, 120)),
    "passant": Perso("Passant", cheveux="chauve", chapeau="chapeau", couleur_chapeau=(70, 70, 90),
                     accessoire="echarpe", couleur_acc=(240, 150, 60)),
}


# ====================================================================== décor sur mesure
class BureauDesMots(Interieur):
    """Administration feutrée : mur couvert de petits casiers étiquetés, long guichet en bois, lampes vertes."""

    def build(self):
        super().build()
        L, R, T, B = self.wall
        d = self.canvas()
        r = rng(505)
        # casiers sur tout le mur
        top, bot = 640, B - 330
        cw, ch = 110, 78
        y = top
        while y + ch <= bot:
            x = L + 30
            while x + cw <= R - 30:
                col = shade((176, 132, 86), r.uniform(-0.08, 0.06))
                d.rectangle([x, y, x + cw - 8, y + ch - 8], fill=rgba(col))
                d.rectangle([x + 30, y + 22, x + cw - 38, y + 38], fill=rgba((246, 236, 210)))
                d.ellipse([x + cw / 2 - 12, y + 46, x + cw / 2 + 4, y + 62], fill=rgba((210, 170, 80)))
                x += cw
            y += ch
        # long guichet au fond (profondeur 0.88)
        x0, y0, s0 = place(0.08, 0.9)
        x1, _, _ = place(0.92, 0.9)
        self.box(x0, y0 - 300 * s0, x1, y0, (120, 70, 50), k=0.05)
        d = self.canvas()
        d.rectangle([x0, y0 - 300 * s0, x1, y0 - 270 * s0], fill=rgba((90, 50, 36)))
        # lampes de banquier vertes sur le guichet
        for u in (0.25, 0.75):
            lx = lerp(x0, x1, u)
            ly = y0 - 300 * s0
            d = self.canvas()
            d.rectangle([lx - 5, ly - 90, lx + 5, ly], fill=rgba((180, 150, 70)))
            d.chord([lx - 70, ly - 140, lx + 70, ly - 60], 180, 360, fill=rgba((40, 140, 90)))
            self.glow(lx, ly - 70, 260, (255, 230, 150), 0.5)
            self.glows.append((lx, ly - 70, 90, (255, 230, 150)))
        # piles de dossiers sur le guichet
        d = self.canvas()
        for u in (0.45, 0.55):
            px = lerp(x0, x1, u)
            py = y0 - 300 * s0
            for k in range(5):
                c = mix((240, 226, 190), (200, 120, 90), (k % 2) * 0.5)
                d.rectangle([px - 60 + k * 3, py - 18 * (k + 1), px + 60 + k * 3, py - 18 * k], fill=rgba(c))


DECORS = {
    "place": Rue(heure="jour", couleurs=((150, 210, 220), (250, 180, 150), (230, 220, 150), (190, 170, 230)),
                 sol=(176, 170, 186), enseignes=("LIBRAIRIE",), seed=81),
    "silence": Projecteur(couleur=(170, 205, 255), fond=(22, 30, 56)),
    "cour": Exterieur("parc", heure="jour", herbe=(150, 196, 96), seed=83,
                      objets=[("banc", 0.2, 0.55, (90, 120, 170)), ("arbre", 0.86, 0.7, (240, 160, 70))]),
    "cuisine": Interieur(mur=(84, 150, 150), sol=(176, 120, 80), plafond=(220, 232, 220), motif_sol="parquet",
                         objets=[("fenetre", 0.2), ("horloge", 0.62), ("etagere", 0.85),
                                 ("table", 0.5, 0.6, (190, 120, 70)), ("lampe", 0.07, 0.6, (255, 196, 120)),
                                 ("plante", 0.93, 0.62, (90, 170, 100))], heure="soir"),
    "neige": Rue(heure="nuit", couleurs=((90, 110, 160), (120, 100, 150), (80, 130, 150), (140, 120, 170)),
                 sol=(170, 176, 200), seed=87),
    "bureau": BureauDesMots(mur=(214, 196, 150), sol=(90, 70, 64), plafond=(236, 226, 196), motif_sol="carrelage",
                            objets=[("banniere", 0.5, (40, 90, 80), "BUREAU DES MOTS")], heure="soir",
                            lampe_plafond=False),
    "chambre": Interieur(mur=(52, 60, 110), sol=(110, 84, 90), plafond=(90, 96, 140), motif_sol="moquette",
                         objets=[("fenetre", 0.18), ("etagere", 0.82), ("lit", 0.66, 0.72, (250, 190, 90)),
                                 ("lampe", 0.1, 0.65, (255, 180, 110)), ("tapis", 0.45, 0.4, (90, 160, 150))],
                         heure="nuit", lampe_plafond=False),
    "verite": Projecteur(couleur=(255, 196, 110), fond=(50, 30, 40)),
}


# ====================================================================== mots qui volent
def mots_volants(x1, d1, x2, d2, mots=("bonjour", "bravo", "courage", "dors bien", "je suis là", "merci"),
                 vitesse=0.42, col=OR, haut1=0.86, haut2=0.8, arc=260, taille=1.0):
    """Des mots lumineux s'envolent de la bouche d'un personnage (x1, d1) vers un autre (x2, d2)."""
    cache = {}

    def dessin(img, t, ctx):
        ax, ay, s1 = place(x1, d1)
        bx, by, s2 = place(x2, d2)
        ay -= CHAR_H * s1 * haut1
        by -= CHAR_H * s2 * haut2
        n = len(mots)
        for k, m in enumerate(mots):
            u = (t * vitesse + k / n) % 1.0
            wx = lerp(ax, bx, u)
            wy = lerp(ay, by, u) - math.sin(u * math.pi) * arc
            sx, sy = ctx.w2s(wx, wy)
            size = max(20, int(44 * ctx.zoom * taille))
            key = (m, size)
            lay = cache.get(key)
            if lay is None:
                lay = text_layer(m, size, fill=col, stroke=(60, 30, 10))
                cache[key] = lay
            a = math.sin(u * math.pi) ** 0.6
            if a < 0.03:
                continue
            l2 = lay.copy()
            l2.putalpha(l2.split()[3].point(lambda v, a=a: int(v * a)))
            img.alpha_composite(l2, (int(sx - l2.width / 2), int(sy - l2.height / 2)))

    return dessin


# ====================================================================== plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, on naît avec *dix mille* mots.", "place", cam="zoom", trans="noir", sfx="whoosh",
         fx=["poussiere"],
         acteurs=[A("passante", 0.28, 0.4, pose="salue", face="content", look=1, etiquette="10 000"),
                  A("passant", 0.72, 0.45, pose="debout", face="neutre", look=-1, etiquette="10 000"),
                  A("max", 0.5, 0.15, pose="montre", face="emerveille", look=1, etiquette="10 000")],
         cible="max"),
    Plan("À zéro, tu ne pourras plus *jamais* parler.", "silence", cam="gros", trans="flash", sfx="boum",
         fx=["noir_blanc"],
         acteurs=[A("passant", 0.5, 0.3, pose="mains_tete", face="vide", look=1, etiquette="0",
                    couleur_etiquette=ROUGE)]),
    Plan("Alors chacun compte ses mots. Sauf *Max*.", "cour", cam="moyen", trans="whip", sfx="pop",
         acteurs=[A("lou", 0.22, 0.45, pose="bras_croises", face="mefiant", look=1, etiquette="7 210"),
                  A("tom", 0.78, 0.5, pose="hausse", face="gene", look=-1, etiquette="6 984"),
                  A("max", 0.5, 0.3, pose="joie", face="rire", look=1, parle=True, etiquette="9 812")],
         cible="max"),
    Plan("Max parle sans arrêt. Et son compteur ne baisse *jamais*.", "cour", cam="tres_gros", sfx="tic",
         acteurs=[A("max", 0.5, 0.3, pose="montre", face="content", look=-1, parle=True, etiquette="9 812",
                    regard=(-0.4, 0))]),
    # --- le père muet
    Plan("Son père, lui, n'a jamais dit *un seul* mot.", "cuisine", cam="large", trans="noir", sfx="tic",
         acteurs=[A("papa", 0.3, 0.45, pose="bras_croises", face="neutre", look=1),
                  A("max", 0.7, 0.35, pose="debout", face="mefiant", look=-1, parle=True)], cible="papa"),
    Plan("Pas un bonjour. Pas un bravo. *Rien*.", "cuisine", cam="reaction", sfx="battement",
         acteurs=[A("papa", 0.3, 0.45, pose="reflechit", face="triste", look=1, regard=(0, 1))]),
    Plan("Au-dessus de sa tête, un chiffre : *deux*.", "cuisine", cam="zoom", sfx="ding",
         acteurs=[A("papa", 0.3, 0.45, pose="debout", face="inquiet", look=1, etiquette="2",
                    couleur_etiquette=ROUGE)], cible="papa"),
    Plan("Max en est sûr : son père le *déteste*.", "cuisine", cam="gros", sfx="boum",
         acteurs=[A("max", 0.7, 0.35, pose="bras_croises", face="colere", look=-1)]),
    Plan("Le soir de ses seize ans, Max *explose*.", "cuisine", cam="moyen", trans="flash", sfx="boum",
         fx=["tremble"], texte_ecran="16 ANS", couleur_texte=JAUNE,
         acteurs=[A("papa", 0.3, 0.45, pose="debout", face="choc", look=1),
                  A("max", 0.66, 0.35, pose="colere", face="colere", look=-1, parle=True, tremble=0.4)],
         cible="max"),
    Plan("Tu gardes tes mots pour qui ? Pas pour *moi* !", "cuisine", cam="reaction", sfx="glitch",
         fx=["rouge"],
         acteurs=[A("max", 0.66, 0.35, pose="montre", face="pleure", look=-1, parle=True, tremble=0.6)]),
    Plan("Son père ouvre la bouche. Puis la *referme*.", "cuisine", cam="tres_gros", sfx="battement",
         acteurs=[A("papa", 0.3, 0.45, pose="tend>attente", face="choc>triste", look=1, a=0.55, parle=True,
                    etiquette="2", couleur_etiquette=ROUGE)]),
    Plan("Max claque la porte et fuit sous la *neige*.", "neige", cam="travelling", trans="whip", sfx="whoosh",
         fx=["neige"],
         acteurs=[A("max", 0.15, 0.3, court=True, vers=(0.8, 0.4), face="pleure", look=1)], cible="max"),
    # --- le Bureau des Mots
    Plan("Il entre au *Bureau des Mots* pour comprendre.", "bureau", cam="large", trans="noir", sfx="ding",
         acteurs=[A("employee", 0.62, 0.72, pose="debout", face="neutre", look=-1),
                  A("max", 0.3, 0.4, marche=True, vers=(0.42, 0.5), face="determine", look=1)], cible="max"),
    Plan("L'employée ouvre son dossier et *pâlit*.", "bureau", cam="moyen", sfx="tic",
         acteurs=[A("employee", 0.62, 0.65, pose="reflechit>choc", face="neutre>choc", look=-1, a=0.5),
                  A("max", 0.4, 0.5, pose="attente", face="inquiet", look=1)], cible="employee"),
    Plan("Max Leroy. À la naissance : *zéro* mot.", "bureau", cam="tres_gros", sfx="glitch",
         fx=["clignote"], compteur=(10000, 0, " MOT"), couleur_texte=ROUGE,
         acteurs=[A("max", 0.4, 0.5, pose="choc", face="horreur", look=1)]),
    Plan("Il est né muet. Condamné au *silence*.", "silence", cam="recul", sfx="battement",
         fx=["noir_blanc", "poussiere"],
         acteurs=[A("max", 0.5, 0.12, pose="genoux", face="vide", look=1, etiquette="0", couleur_etiquette=ROUGE)]),
    Plan("Mais chaque nuit, quelqu'un lui a *donné* ses mots.", "chambre", cam="plongee_lente", trans="noir",
         sfx="ding", fx=["lumiere"],
         acteurs=[A("papa", 0.36, 0.55, pose="tend", face="heureux", look=1, parle=True, aura=OR),
                  A("max", 0.66, 0.62, pose="assis", face="endormi", look=-1, taille=0.62)],
         dessin=mots_volants(0.36, 0.55, 0.66, 0.62, haut1=0.86 * 1.04, haut2=0.45)),
    Plan("Un par un. Pendant seize ans. Presque *dix mille*.", "chambre", cam="moyen", sfx="tic",
         compteur=(0, 9998, " MOTS"), couleur_texte=OR,
         acteurs=[A("papa", 0.36, 0.55, pose="tend", face="content", look=1, parle=True, aura=OR)],
         dessin=mots_volants(0.36, 0.55, 0.75, 0.6, mots=("je t'aime", "bravo", "pardon", "courage", "bonne nuit"),
                             haut1=0.86 * 1.04, haut2=0.4, vitesse=0.6)),
    Plan("Le donneur s'appelle Paul Leroy. Son *père*.", "bureau", cam="reaction", trans="flash", sfx="boum",
         fx=["tremble"], texte_ecran="SON PÈRE", couleur_texte=JAUNE,
         acteurs=[A("max", 0.4, 0.5, pose="mains_tete", face="pleure", look=1, tremble=0.5)]),
    # --- le retour
    Plan("Max court dans la neige jusqu'à la maison.", "neige", cam="travelling", trans="whip", sfx="whoosh",
         fx=["neige"],
         acteurs=[A("max", 0.85, 0.45, court=True, vers=(0.2, 0.25), face="pleure", look=-1)], cible="max"),
    Plan("Son père l'attend. Il ne lui reste que *deux* mots.", "cuisine", cam="zoom", trans="noir",
         sfx="battement",
         acteurs=[A("papa", 0.36, 0.45, pose="attente", face="inquiet", look=1, etiquette="2",
                    couleur_etiquette=ROUGE),
                  A("max", 0.7, 0.35, pose="debout", face="pleure", look=-1)], cible="papa"),
    Plan("Deux mots gardés seize ans. Pour *ce soir*.", "cuisine", cam="gros", sfx="ding",
         acteurs=[A("papa", 0.36, 0.45, pose="tend", face="heureux", look=1, etiquette="2",
                    couleur_etiquette=OR)]),
    Plan("Il murmure : *mon fils*. Le compteur tombe à zéro.", "verite", cam="moyen", trans="flash", sfx="ding",
         fx=["lumiere", "coeurs"], texte_ecran="« MON FILS »", couleur_texte=OR,
         acteurs=[A("papa", 0.32, 0.3, pose="tend", face="pleure", look=1, parle=True, aura=OR, etiquette="0",
                    couleur_etiquette=OR),
                  A("max", 0.68, 0.28, pose="supplie>joie", face="pleure>heureux", look=-1, a=0.5)]),
    Plan("Depuis, Max parle *pour deux*.", "cour", cam="large", trans="whip", sfx="pop", fx=["confettis"],
         acteurs=[A("papa", 0.34, 0.4, pose="joie", face="rire", look=1, etiquette="0", couleur_etiquette=OR),
                  A("max", 0.62, 0.35, pose="triomphe", face="rire", look=-1, parle=True, saut=True)],
         cible="max"),
    Plan("Et toi, à qui donnerais-tu tes *derniers* mots ?", "verite", cam="gros", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=JAUNE,
         acteurs=[A("max", 0.5, 0.3, pose="montre", face="mefiant", look=1, regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #5 : Les Mots Comptés",
    "file": "DansCeMonde-005-LesMotsComptes.mp4",
    "voice": "Orus",
    "musique": "triste",
    "tiktok_title": "Dans ce monde, tes mots sont comptés 🤐",
    "caption": ("Dans ce monde, on naît avec 10 000 mots. À zéro, tu ne parles plus jamais… Le père de Max n'a "
                "jamais dit un mot. Et toi, à qui donnerais-tu tes derniers mots ? 💬 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
