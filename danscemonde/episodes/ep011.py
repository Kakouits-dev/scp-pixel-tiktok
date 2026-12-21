"""Dans ce monde... #11 : « Le Nuage ».
Règle (telle que tout le monde la croit) : quand tu dois un pardon, un petit nuage pleut au-dessus de ta tête.
Élio, dix ans, a un nuage depuis un an : à l'école on l'appelle « le coupable ». Sa mère aussi a un nuage, qu'elle
cache sous un parapluie sans jamais dire pourquoi. Élio demande pardon à tout le monde, rien n'y fait ; il croit que
son père est parti à cause de lui.
Twist : à minuit, son père revient, à genoux, et lui demande pardon : les deux nuages disparaissent. La pluie ne
tombe pas sur les coupables : elle tombe sur ceux qui attendent un pardon.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Interieur, Rue, Exterieur, Projecteur
from core import CHAR_H, place, rgba, shade, rng, clamp, lerp, font
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (240, 70, 70)

# ---------------------------------------------------------------------- personnages
CHEVEUX = (52, 40, 70)
CAST = {
    "elio": Perso("Élio", cheveux="touffe", couleur_cheveux=CHEVEUX, accessoire="echarpe",
                  couleur_acc=(250, 196, 60), taille=0.8),
    "maman": Perso("Maman", cheveux="queue", couleur_cheveux=(150, 84, 50), accessoire="collier",
                   couleur_acc=(90, 190, 230)),
    "papa": Perso("Papa", cheveux="court", couleur_cheveux=CHEVEUX, accessoire="sac",
                  couleur_acc=(110, 140, 90), taille=1.06),
    "maitresse": Perso("Maîtresse", cheveux="chignon", couleur_cheveux=(190, 120, 60), lunettes=True,
                       accessoire="noeud", couleur_acc=(210, 80, 150)),
    "voisin": Perso("Voisin", cheveux="chauve", lunettes=True, accessoire="tablier", couleur_acc=(90, 150, 100),
                    taille=1.04),
    "jules": Perso("Jules", cheveux="pic", couleur_cheveux=(230, 180, 70), chapeau="casquette",
                   couleur_chapeau=(230, 80, 60), taille=0.82),
    "ines": Perso("Inès", cheveux="long", couleur_cheveux=(30, 24, 30), chapeau="bonnet",
                  couleur_chapeau=(90, 110, 220), taille=0.8),
    "passant": Perso("Passant", cheveux="court", couleur_cheveux=(120, 90, 60), chapeau="haut_de_forme",
                     couleur_chapeau=(70, 60, 80), accessoire="cravate", couleur_acc=(200, 60, 70)),
    "dame": Perso("Dame", cheveux="boucles", couleur_cheveux=(200, 200, 210), accessoire="sac",
                  couleur_acc=(230, 140, 60), taille=0.95),
}


# ---------------------------------------------------------------------- décor sur mesure : la salle de classe
class Classe(Interieur):
    """Salle de classe : grand tableau noir écrit à la craie, pupitres en bois."""

    def o_tableau_noir(self, x, *_):
        cx = self.wx(x)
        d = self.canvas()
        d.rectangle([cx - 300, 560, cx + 300, 960], fill=rgba((150, 100, 60)))
        d.rectangle([cx - 282, 578, cx + 282, 942], fill=rgba((44, 84, 70)))
        d.rectangle([cx - 300, 960, cx + 300, 984], fill=rgba((130, 86, 50)))
        f = font(64)
        for k, (txt, yy) in enumerate((("Lundi", 610), ("Dictée :", 700), ("le pardon", 790))):
            d.text((cx - 240, yy), txt, font=f, fill=(236, 240, 228, 230))
        d.rectangle([cx + 150, 950, cx + 200, 962], fill=rgba((250, 250, 250)))   # craie

    def o_pupitre(self, x, depth=0.7, col=(214, 160, 96), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 200 * s, 40 * s)
        d = self.canvas()
        for lx in (-150, 150):
            d.rectangle([fx + (lx - 10) * s, fy - 260 * s, fx + (lx + 10) * s, fy], fill=rgba((80, 80, 96)))
        self.box(fx - 190 * s, fy - 300 * s, fx + 190 * s, fy - 250 * s, col, k=0.06)
        self.box(fx - 170 * s, fy - 250 * s, fx + 170 * s, fy - 200 * s, shade(col, -0.2), k=0.04)


DECORS = {
    "place": Rue(heure="jour", couleurs=((150, 200, 232), (250, 186, 200), (186, 228, 176), (250, 220, 150)),
                 sol=(160, 150, 172), seed=201),
    "cour": Exterieur("parc", heure="jour", herbe=(196, 196, 110), seed=202,
                      objets=[("arbre", 0.12, 0.62, (240, 160, 80)), ("banc", 0.82, 0.55, (220, 90, 70))]),
    "classe": Classe(mur=(160, 214, 200), sol=(226, 188, 120), plafond=(244, 242, 226), motif_sol="parquet",
                     heure="jour", seed=203, objets=[
                         ("tableau_noir", 0.5), ("horloge", 0.0), ("plante", 0.95, 0.72, (120, 180, 90)),
                         ("pupitre", 0.14, 0.72), ("pupitre", 0.86, 0.72)]),
    "rue_soir": Rue(heure="soir", couleurs=((120, 170, 190), (214, 140, 120), (160, 140, 204), (230, 190, 120)),
                    sol=(112, 108, 130), seed=204),
    "maison_nuit": Interieur(mur=(222, 140, 100), sol=(100, 80, 130), plafond=(240, 200, 170), motif_sol="moquette",
                             heure="nuit", lampe_plafond=False, seed=205, objets=[
                                 ("fenetre", 0.12), ("porte", 0.88, (70, 140, 150)), ("tableau", 0.5, (240, 200, 90)),
                                 ("canape", 0.5, 0.82, (90, 130, 170)), ("lampe", 0.07, 0.55, (255, 190, 120))]),
    "entree": Interieur(mur=(196, 206, 236), sol=(170, 110, 70), heure="nuit", lampe_plafond=True, seed=206,
                        objets=[("porte", 0.5, (200, 80, 60)), ("horloge", 0.12), ("tableau", 0.88, (120, 190, 150)),
                                ("plante", 0.92, 0.62, (90, 160, 110)), ("tapis", 0.5, 0.4, (230, 180, 70))]),
    "entree_passe": Interieur(mur=(196, 206, 236), sol=(170, 110, 70), heure="jour", lampe_plafond=False, seed=207,
                              objets=[("porte", 0.5, (200, 80, 60)), ("horloge", 0.12),
                                      ("tableau", 0.88, (120, 190, 150)), ("plante", 0.92, 0.62, (90, 160, 110)),
                                      ("tapis", 0.5, 0.4, (230, 180, 70))]),
    "rue_nuit": Rue(heure="nuit", couleurs=((90, 100, 150), (130, 90, 140), (70, 120, 140)), sol=(60, 60, 80),
                    seed=208, pluie_sol=True),
    "drame": Projecteur(couleur=(150, 190, 255), fond=(20, 30, 62)),
    "aube": Projecteur(couleur=(255, 214, 150), fond=(96, 56, 40)),
    "question": Projecteur(couleur=(170, 236, 210), fond=(18, 52, 54)),
}


# ---------------------------------------------------------------------- dessins sur mesure : nuages, parapluie
def _taille(nom, taille=1.0):
    return CAST[nom].size * taille


def _cloud(dr, cx, cy, r, alpha, sombre=False):
    base = (96, 104, 128) if sombre else (150, 160, 184)
    puffs = [(-0.78, 0.12, 0.44), (-0.4, -0.18, 0.58), (0.1, -0.32, 0.66), (0.58, -0.1, 0.52), (0.86, 0.14, 0.4),
             (0.0, 0.16, 0.6), (-0.42, 0.2, 0.46), (0.45, 0.2, 0.46)]
    for (px, py, pr) in puffs:     # ombre du dessous
        x, y, rr = cx + px * r, cy + py * r + r * 0.12, pr * r
        dr.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=rgba(shade(base, -0.3), alpha))
    for (px, py, pr) in puffs:
        x, y, rr = cx + px * r, cy + py * r, pr * r
        dr.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=rgba(base, alpha))
    for (px, py, pr) in puffs[1:4]:  # reflets du dessus
        x, y, rr = cx + px * r - r * 0.08, cy + py * r - r * 0.14, pr * r * 0.55
        dr.ellipse([x - rr, y - rr * 0.6, x + rr, y + rr * 0.6], fill=rgba(shade(base, 0.28), int(alpha * 0.8)))


def nuages(*specs, arc_en_ciel=False):
    """specs : dicts {nom, x, d, mode, taille, baisse, parapluie, a}
    mode : "pluie", "orage", "apparait" (à t = a secondes), "fond" (disparaît à t = a secondes)."""

    def dessin(img, t, ctx):
        dr = ImageDraw.Draw(img, "RGBA")
        if arc_en_ciel and t > 0.35:
            k = clamp((t - 0.35) / 0.6)
            cols = [(240, 70, 70), (250, 150, 50), (250, 220, 70), (110, 200, 90), (70, 150, 230), (140, 90, 210)]
            for i, c in enumerate(cols):
                rr = 620 - i * 34
                dr.arc([540 - rr, 640 - rr, 540 + rr, 640 + rr], 180, 180 + 180 * k, fill=rgba(c, 170), width=34)
        for sp in specs:
            fx, fy, s = place(sp["x"], sp["d"])
            h = CHAR_H * s * _taille(sp["nom"], sp.get("taille", 1.0))
            low = sp.get("baisse", 0.0) * h
            mode = sp.get("mode", "pluie")
            a_ = sp.get("a", 0.4)
            alpha = 1.0
            if mode == "apparait":
                alpha = clamp((t - a_) / 0.35)
            elif mode == "fond":
                alpha = 1 - clamp((t - a_) / 0.5)
            if alpha <= 0:
                continue
            para = sp.get("parapluie", False)
            cyw = fy - h * (1.52 if para else 1.2) + low + math.sin(t * 2.2 + fx) * h * 0.012
            cx, cy = ctx.w2s(fx, cyw)
            z = ctx.zoom
            r = h * 0.22 * z * (0.7 + 0.3 * alpha)
            sombre = mode == "orage"
            # pluie
            if mode != "fond" or t < a_ + 0.1:
                top = cy + r * 0.35
                bottom = ctx.w2s(fx, fy - h * (1.1 if para else 0.5) + low)[1]
                L = max(10, bottom - top)
                rr = rng(int(fx) + 7)
                n = 22 if sombre else 14
                for i in range(n):
                    dx = rr.uniform(-0.85, 0.85) * r
                    ph = rr.uniform(0, 1)
                    f = (ph + t * (2.6 if sombre else 1.8)) % 1
                    y = top + f * L
                    ln = r * 0.22
                    dr.line([(cx + dx, y), (cx + dx - ln * 0.12, y + ln)], fill=(150, 200, 255, int(220 * alpha)),
                            width=max(2, int(r * 0.045)))
                if para:   # éclaboussures sur le parapluie
                    for i in range(6):
                        f = (rr.uniform(0, 1) + t * 3) % 1
                        sx_ = cx + rr.uniform(-0.7, 0.7) * r
                        dr.ellipse([sx_ - r * 0.05 * f - 2, bottom - r * 0.05 - 2, sx_ + r * 0.05 * f + 2,
                                    bottom - r * 0.05 + 2], fill=(190, 225, 255, int(200 * (1 - f) * alpha)))
            if para:
                ux, uy = ctx.w2s(fx, fy - h * 1.1 + low)
                ur = h * 0.5 * z
                hx_, hy_ = ctx.w2s(fx, fy - h * 0.55 + low)
                dr.line([(ux, uy - ur * 0.1), (hx_, hy_)], fill=(60, 50, 60, 255), width=max(3, int(ur * 0.04)))
                dr.arc([hx_ - ur * 0.14, hy_ - ur * 0.12, hx_ + ur * 0.02, hy_ + ur * 0.1], 0, 180,
                       fill=(60, 50, 60, 255), width=max(3, int(ur * 0.04)))
                dr.pieslice([ux - ur, uy - ur * 0.62, ux + ur, uy + ur * 0.62], 180, 360, fill=(70, 120, 200, 255))
                for k in range(-2, 3):
                    dr.line([(ux, uy - ur * 0.6), (ux + k * ur * 0.42, uy)], fill=(50, 90, 160, 255),
                            width=max(2, int(ur * 0.025)))
                for k in range(-2, 2):     # festons
                    x0 = ux + k * ur * 0.5
                    dr.chord([x0, uy - ur * 0.09, x0 + ur * 0.5, uy + ur * 0.09], 0, 180, fill=(70, 120, 200, 255))
            _cloud(dr, cx, cy, r, int(255 * alpha), sombre)
            if sombre and (t % 0.9) < 0.12:   # éclair
                pts = [(cx, cy + r * 0.4), (cx - r * 0.18, cy + r * 0.75), (cx + r * 0.05, cy + r * 0.75),
                       (cx - r * 0.12, cy + r * 1.15)]
                dr.line(pts, fill=(255, 240, 120, 255), width=max(3, int(r * 0.07)))
    return dessin


def N(nom, x, d, mode="pluie", **kw):
    return dict(nom=nom, x=x, d=d, mode=mode, **kw)


# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, quand tu dois un *pardon*,", "place", cam="zoom", trans="noir", sfx="whoosh",
         dessin=nuages(N("passant", 0.5, 0.35)),
         acteurs=[A("passant", 0.5, 0.35, pose="attente", face="gene", look=-1),
                  A("dame", 0.16, 0.55, pose="montre", face="mefiant", look=1),
                  A("voisin", 0.86, 0.6, pose="bras_croises", face="mefiant", look=-1)], cible="passant"),
    Plan("un *nuage* pleut au-dessus de ta tête.", "place", cam="gros", sfx="boum",
         dessin=nuages(N("passant", 0.5, 0.35, "orage")),
         acteurs=[A("passant", 0.5, 0.35, pose="mains_tete", face="triste>pleure", look=-1, a=0.4)],
         cible="passant"),
    Plan("Comme ça, tout le monde sait qui a fait du *mal*.", "place", cam="large", trans="whip", sfx="tic",
         dessin=nuages(N("passant", 0.5, 0.35)),
         acteurs=[A("passant", 0.5, 0.35, pose="peur", face="gene", look=-1),
                  A("dame", 0.16, 0.55, pose="montre", face="colere", look=1, parle=True),
                  A("voisin", 0.86, 0.6, pose="montre", face="malicieux", look=-1, parle=True)]),
    # --- Élio
    Plan("Élio, dix ans, a un nuage depuis *un an*.", "cour", cam="moyen", trans="flash", sfx="battement",
         compteur=(0, 365, " JOURS"), couleur_texte=OR,
         dessin=nuages(N("elio", 0.5, 0.35)),
         acteurs=[A("elio", 0.5, 0.35, pose="attente", face="triste", look=1)]),
    Plan("Personne ne sait ce qu'il a fait. Même pas *lui*.", "cour", cam="reaction", sfx="tic",
         dessin=nuages(N("elio", 0.5, 0.35)),
         acteurs=[A("elio", 0.5, 0.35, pose="reflechit>hausse", face="inquiet", look=1, a=0.55)]),
    Plan("À l'école, on l'appelle *le coupable*.", "classe", cam="travelling", trans="whip", sfx="whoosh",
         texte_ecran="COUPABLE", couleur_texte=ROUGE,
         dessin=nuages(N("elio", 0.74, 0.32)),
         acteurs=[A("jules", 0.22, 0.48, pose="montre", face="rire", look=1, parle=True),
                  A("ines", 0.42, 0.52, pose="joie", face="rire", look=1),
                  A("elio", 0.74, 0.32, pose="attente", face="triste", look=-1)], cible="elio"),
    Plan("Personne ne veut s'asseoir à côté de lui.", "classe", cam="large", sfx="pop",
         dessin=nuages(N("elio", 0.5, 0.45, baisse=0.24)),
         acteurs=[A("elio", 0.5, 0.45, pose="assis", face="pleure", look=1),
                  A("jules", 0.12, 0.38, pose="recule", face="mefiant", look=1),
                  A("ines", 0.88, 0.36, pose="bras_croises", face="mefiant", look=-1)]),
    Plan("Sa mère aussi a un nuage. Elle le cache sous un *parapluie*.", "rue_soir", cam="zoom", trans="noir",
         sfx="whoosh",
         dessin=nuages(N("maman", 0.6, 0.38, parapluie=True), N("elio", 0.32, 0.3)),
         acteurs=[A("maman", 0.6, 0.38, pose="attente", face="triste", look=-1),
                  A("elio", 0.32, 0.3, pose="debout", face="inquiet", look=1, regard=(0.4, -0.6))], cible="maman"),
    Plan("Et elle refuse de lui dire *pourquoi*.", "rue_soir", cam="gros", sfx="battement",
         dessin=nuages(N("maman", 0.6, 0.38, parapluie=True)),
         acteurs=[A("maman", 0.6, 0.38, pose="attente", face="triste>pleure", look=1, regard=(0.7, 0.2), a=0.6)],
         cible="maman"),
    # --- la quête du pardon
    Plan("Alors Élio décide de demander pardon. À *tout le monde*.", "place", cam="recul", trans="whip",
         sfx="whoosh",
         dessin=nuages(N("elio", 0.45, 0.3)),
         acteurs=[A("elio", 0.45, 0.3, pose="triomphe", face="determine", look=1)]),
    Plan("À la maîtresse. Au voisin. À des *inconnus*.", "classe", cam="moyen", trans="coupe", sfx="pop",
         dessin=nuages(N("elio", 0.36, 0.34, baisse=0.2)),
         acteurs=[A("elio", 0.36, 0.34, pose="supplie", face="pleure", look=1, parle=True),
                  A("maitresse", 0.68, 0.4, pose="choc", face="choc", look=-1)], cible="elio"),
    Plan("Il s'excuse même pour des choses qu'il n'a pas faites.", "place", cam="travelling", trans="whip",
         sfx="whoosh",
         dessin=nuages(N("elio", 0.36, 0.32, baisse=0.2)),
         acteurs=[A("elio", 0.36, 0.32, pose="supplie", face="triste", look=1, parle=True),
                  A("voisin", 0.68, 0.38, pose="hausse", face="mefiant", look=-1),
                  A("dame", 0.88, 0.62, pose="recule", face="choc", look=-1)], cible="elio"),
    Plan("Mais la pluie continue de *tomber*. Plus fort.", "cour", cam="plongee_lente", sfx="glitch",
         fx=["noir_blanc"],
         dessin=nuages(N("elio", 0.5, 0.4, "orage", baisse=0.2)),
         acteurs=[A("elio", 0.5, 0.4, pose="genoux", face="pleure", look=1)]),
    # --- la nuit
    Plan("Un soir, il entend sa mère au téléphone : il a besoin de *toi* !", "maison_nuit", cam="zoom",
         trans="noir", sfx="battement",
         dessin=nuages(N("maman", 0.58, 0.45), N("elio", 0.16, 0.22)),
         acteurs=[A("maman", 0.58, 0.45, pose="reflechit", face="pleure", look=-1, parle=True),
                  A("elio", 0.16, 0.22, pose="peur", face="choc", look=1)], cible="maman"),
    Plan("C'est son *père*. Parti il y a un an, sans un mot.", "entree_passe", cam="recul", trans="flash",
         sfx="whoosh", fx=["sepia"],
         acteurs=[A("papa", 0.5, 0.3, marche=True, vers=(0.5, 0.86), face="triste", look=1, opacite="1>0.4"),
                  A("elio", 0.2, 0.25, pose="tend", face="choc", look=1)], cible="papa"),
    Plan("Le jour même où le nuage est *apparu*.", "entree_passe", cam="reaction", sfx="boum", fx=["sepia"],
         dessin=nuages(N("elio", 0.2, 0.25, "apparait", a=0.5)),
         acteurs=[A("elio", 0.2, 0.25, pose="tend>choc", face="choc>horreur", look=1, a=0.45)], cible="elio"),
    Plan("Élio croit comprendre : c'est *sa faute*.", "drame", cam="tres_gros", trans="zoom", sfx="glitch",
         fx=["rouge"],
         dessin=nuages(N("elio", 0.5, 0.3, "orage")),
         acteurs=[A("elio", 0.5, 0.3, pose="mains_tete", face="pleure", look=1, tremble=0.4)]),
    Plan("Il hurle sous la pluie : pardon, Papa ! *Pardon* !", "rue_nuit", cam="zoom", trans="whip",
         sfx="whoosh",
         dessin=nuages(N("elio", 0.5, 0.32, "orage", baisse=0.2)),
         acteurs=[A("elio", 0.5, 0.32, pose="supplie", face="horreur", look=1, parle=True)], cible="elio"),
    Plan("Mais le nuage *gronde* encore plus fort.", "rue_nuit", cam="gros", sfx="boum", fx=["tremble"],
         dessin=nuages(N("elio", 0.5, 0.32, "orage", baisse=0.2)),
         acteurs=[A("elio", 0.5, 0.32, pose="supplie", face="pleure", look=1, tremble=0.5)], cible="elio"),
    # --- le retournement
    Plan("Minuit. Quelqu'un sonne à la *porte*.", "entree", cam="moyen", trans="noir", sfx="ding",
         texte_ecran="MINUIT", couleur_texte=OR,
         dessin=nuages(N("elio", 0.3, 0.3), N("maman", 0.72, 0.36)),
         acteurs=[A("elio", 0.3, 0.3, pose="debout", face="choc", look=1, regard=(0.2, -0.4)),
                  A("maman", 0.72, 0.36, pose="choc", face="choc", look=-1)], cible="elio"),
    Plan("Son père. Trempé. À *genoux*.", "entree", cam="large", sfx="battement", fx=["poussiere"],
         dessin=nuages(N("elio", 0.24, 0.3), N("maman", 0.8, 0.36)),
         acteurs=[A("papa", 0.52, 0.55, pose="genoux", face="pleure", look=-1),
                  A("elio", 0.24, 0.3, pose="debout", face="choc", look=1),
                  A("maman", 0.8, 0.36, pose="mains_tete", face="choc", look=-1)]),
    Plan("Il murmure : *pardon*, Élio. Je n'aurais jamais dû partir.", "entree", cam="gros", sfx="battement",
         acteurs=[A("papa", 0.52, 0.55, pose="genoux", face="pleure", look=-1, parle=True)], cible="papa"),
    Plan("Et les deux nuages *disparaissent*.", "entree", cam="moyen", trans="flash", sfx="ding",
         fx=["lumiere", "confettis"],
         dessin=nuages(N("elio", 0.3, 0.3, "fond", a=0.35), N("maman", 0.72, 0.36, "fond", a=0.55), arc_en_ciel=True),
         acteurs=[A("elio", 0.3, 0.3, pose="choc>joie", face="choc>emerveille", look=1, a=0.4),
                  A("maman", 0.72, 0.36, pose="choc>joie", face="choc>rire", look=-1, a=0.6)]),
    Plan("Parce qu'ici, la pluie ne tombe pas sur les *coupables*.", "aube", cam="zoom", trans="zoom", sfx="boum",
         acteurs=[A("elio", 0.5, 0.3, pose="debout", face="emerveille", look=1, aura=(255, 226, 160))]),
    Plan("Elle tombe sur ceux qui *attendent* un pardon.", "entree", cam="large", trans="flash", sfx="ding",
         fx=["coeurs"],
         acteurs=[A("papa", 0.52, 0.5, pose="tend", face="soulage", look=-1),
                  A("elio", 0.26, 0.3, pose="joie", face="rire", look=1, saut=True),
                  A("maman", 0.78, 0.36, pose="joie", face="heureux", look=-1)]),
    Plan("Et toi, de qui tu attends encore un *pardon* ?", "question", cam="gros", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR,
         acteurs=[A("elio", 0.5, 0.3, pose="montre", face="mefiant", look=1, regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #11 : Le Nuage",
    "file": "DansCeMonde-011-LeNuage.mp4",
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, il pleut sur ta tête 🌧️",
    "caption": ("Dans ce monde, quand tu dois un pardon, un nuage pleut au-dessus de ta tête… du moins c'est ce que "
                "tout le monde croit. Et toi, de qui tu attends encore un pardon ? 🌧️ Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
