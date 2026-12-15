"""Dans ce monde... #6 : « La Taille de la Peur ».
Règle : plus tu as peur, plus tu rétrécis.
Twist : Nino, minuscule, est terrorisé par Bastien, le géant de l'école qui n'a « jamais peur ». En le suivant, il
découvre que Bastien porte des échasses sous un long manteau : chez lui, il est encore plus petit que Nino. Nino
pourrait tout révéler ; il avoue « moi aussi, j'ai peur ». Bastien enlève ses échasses devant tout le monde, et
ils grandissent tous les deux : la peur rétrécit, mais l'avouer fait grandir.
"""
import copy
import math
from PIL import ImageDraw
import film
from stick import Perso
from decors import Decor, Interieur, Rue, Projecteur, SKIES
from core import (BW, BH, HORIZON, VPX, FAR_Y, CHAR_H, grad_v, add_glow, multiply_light, rgba, shade, mix, rng,
                  place, lerp, ease, font)
from film import Plan, A

JAUNE = (255, 214, 64)
VERT = (150, 255, 170)
ROUGE = (255, 90, 80)
OR = (255, 205, 90)

# ---------------------------------------------------------------------- taille animée ("1>0.3")
_actor_state = film.actor_state


def _actor_state_taille(ac, k):
    tl = ac.taille
    if isinstance(tl, str) and ">" in tl:
        a, b = tl.split(">", 1)
        ac2 = copy.copy(ac)
        ac2.taille = lerp(float(a), float(b), ease(k))
        return _actor_state(ac2, k)
    if isinstance(tl, str):
        ac2 = copy.copy(ac)
        ac2.taille = float(tl)
        return _actor_state(ac2, k)
    return _actor_state(ac, k)


film.actor_state = _actor_state_taille

# ---------------------------------------------------------------------- personnages
PETIT = 0.34      # Nino, rétréci par la peur
GEANT = 1.62      # Bastien sur ses échasses
MINI = 0.26       # Bastien sans ses échasses

CAST = {
    "nino": Perso("Nino", cheveux="meche", couleur_cheveux=(246, 196, 90), accessoire="sac",
                  couleur_acc=(70, 140, 230)),
    "bastien": Perso("Bastien", cheveux="pic", couleur_cheveux=(28, 24, 30), accessoire="cape",
                     couleur_acc=(110, 40, 70)),
    "ines": Perso("Inès", cheveux="queue", couleur_cheveux=(60, 36, 30), accessoire="noeud",
                  couleur_acc=(250, 120, 160), taille=0.94),
    "yanis": Perso("Yanis", cheveux="boucles", couleur_cheveux=(30, 22, 20), chapeau="casquette",
                   couleur_chapeau=(240, 150, 40)),
    "eva": Perso("Eva", cheveux="long", couleur_cheveux=(200, 90, 60), accessoire="echarpe",
                 couleur_acc=(90, 190, 140), taille=0.92),
    "passant": Perso("Passant", cheveux="chauve", chapeau="haut_de_forme", couleur_chapeau=(60, 60, 80),
                     accessoire="cravate", couleur_acc=(220, 70, 70)),
    "passante": Perso("Passante", cheveux="chignon", couleur_cheveux=(170, 170, 180), lunettes=True,
                      accessoire="sac", couleur_acc=(160, 110, 200)),
}


# ---------------------------------------------------------------------- décor sur mesure : cour d'école
class CourEcole(Decor):
    """Cour d'école au petit matin : bâtiment de briques au fond, préau, marelle peinte, panier de basket."""

    def __init__(self, brique=(196, 104, 78), sol=(150, 152, 166), heure="jour", seed=66):
        super().__init__(heure, seed)
        self.brique, self.sol = brique, sol

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, SKIES[self.heure])
        add_glow(a, BW * 0.78, 430, 280, (255, 246, 210), 1.0)
        r = rng(self.seed)
        d = self.canvas()
        base = FAR_Y - 40
        # bâtiment de briques
        bx0, bx1, top = 110, BW - 110, HORIZON - 760
        self.box(bx0, top, bx1, base, self.brique, k=0.03)
        d = self.canvas()
        for yy in range(int(top) + 30, int(base), 34):
            d.line([bx0, yy, bx1, yy], fill=rgba(shade(self.brique, -0.12)), width=3)
        # toit
        d.polygon([(bx0 - 60, top), (bx1 + 60, top), (bx1 - 40, top - 150), (bx0 + 40, top - 150)],
                  fill=rgba((90, 70, 90)))
        # fenêtres
        for row in range(2):
            for c in range(5):
                wx = lerp(bx0 + 90, bx1 - 230, c / 4)
                wy = top + 80 + row * 290
                d.rectangle([wx, wy, wx + 140, wy + 190], fill=rgba((250, 240, 225)))
                d.rectangle([wx + 12, wy + 12, wx + 128, wy + 178], fill=rgba((150, 205, 240)))
                d.line([wx + 70, wy + 12, wx + 70, wy + 178], fill=rgba((250, 240, 225)), width=8)
        # horloge et enseigne
        cx = VPX
        d.ellipse([cx - 70, top - 130, cx + 70, top + 10], fill=rgba((250, 245, 230)),
                  outline=rgba((60, 50, 60)), width=10)
        d.line([cx, top - 60, cx, top - 110], fill=rgba((40, 30, 40)), width=8)
        d.line([cx, top - 60, cx + 35, top - 50], fill=rgba((40, 30, 40)), width=8)
        f = font(70)
        txt = "ÉCOLE"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([cx - tw / 2 - 30, base - 330, cx + tw / 2 + 30, base - 230], radius=18,
                            fill=rgba((40, 90, 140)))
        d.text((cx - tw / 2, base - 322), txt, font=f, fill=(255, 245, 225, 255))
        # porte du préau
        d.rectangle([cx - 120, base - 210, cx + 120, base], fill=rgba((70, 110, 90)))
        # sol de la cour (bitume)
        self.flush()
        a[base:] = grad_v(BW, BH - base, [(0, shade(self.sol, -0.2)), (1, shade(self.sol, 0.08))])
        d = self.canvas()
        # marelle peinte en perspective
        cols = [(250, 210, 70), (250, 120, 120), (120, 200, 250), (140, 220, 130), (230, 140, 230)]
        for i in range(6):
            dd0, dd1 = 0.82 - i * 0.13, 0.82 - (i + 1) * 0.13
            x0a, y0, _ = place(0.44, max(0, dd0))
            x1a, _, _ = place(0.56, max(0, dd0))
            x0b, y1, _ = place(0.44, max(0, dd1))
            x1b, _, _ = place(0.56, max(0, dd1))
            d.polygon([(x0a, y0), (x1a, y0), (x1b, y1), (x0b, y1)], outline=rgba(cols[i % 5]), width=8)
            fn = font(max(24, int((y1 - y0) * 0.5)))
            d.text(((x0a + x1b) / 2 - 12, (y0 + y1) / 2 - 20), str(i + 1), font=fn, fill=rgba(cols[i % 5]))
        # panier de basket à droite
        px, py, s = place(0.92, 0.62)
        d.rectangle([px - 10 * s, py - 760 * s, px + 10 * s, py], fill=rgba((70, 70, 80)))
        d.rectangle([px - 150 * s, py - 900 * s, px + 40 * s, py - 740 * s], fill=rgba((250, 250, 250)),
                    outline=rgba((220, 70, 50)), width=int(8 * s) + 1)
        d.ellipse([px - 130 * s, py - 760 * s, px - 30 * s, py - 730 * s], outline=rgba((240, 120, 40)),
                  width=int(8 * s) + 1)
        self.ground_shadow(px, py, 60 * s, 14 * s)
        # arbres sur les côtés
        for (x, dd) in ((0.04, 0.55), (0.98, 0.3)):
            tx, ty, s = place(x, dd)
            self.tree(tx, ty, s * 1.5, col=(110, 170, 80))
        # petits papiers au sol
        d = self.canvas()
        for _ in range(14):
            fx, fy, s = place(r.uniform(0.05, 0.95), r.uniform(0.0, 0.9))
            d.rectangle([fx - 14 * s, fy - 8 * s, fx + 14 * s, fy + 8 * s],
                        fill=rgba(mix((255, 255, 255), (250, 220, 150), r.random())))
        self.flush()
        multiply_light(self.a, BW * 0.7, HORIZON - 200, 1700, self.light, 0.25)


DECORS = {
    "ville": Rue(heure="jour", couleurs=((255, 170, 90), (110, 190, 170), (240, 130, 150), (250, 225, 150)),
                 sol=(160, 150, 140), enseignes=("PRIMEUR",), seed=93),
    "peur": Projecteur(couleur=VERT, fond=(16, 40, 34)),
    "cour": CourEcole(),
    "rue_soir": Rue(heure="soir", couleurs=((200, 110, 120), (230, 170, 110), (120, 110, 170), (160, 130, 110)),
                    sol=(110, 100, 110), seed=95),
    "chambre": Interieur(mur=(196, 120, 80), sol=(96, 70, 60), plafond=(220, 170, 130), motif_sol="parquet",
                         objets=[("fenetre", 0.12), ("porte", 0.82, (90, 60, 50)), ("tableau", 0.45, (70, 90, 150)),
                                 ("lit", 0.3, 0.72, (60, 110, 160)), ("lampe", 0.92, 0.6, (255, 190, 110))],
                         heure="nuit", lampe_plafond=False),
    "verite": Projecteur(couleur=(255, 196, 210), fond=(60, 30, 66)),
}


# ---------------------------------------------------------------------- dessins sur mesure
def echasses(x, d, apparait=0.0, manteau=True):
    """Deux échasses en bois appuyées au mur et le long manteau de Bastien suspendu à côté."""

    def dessin(img, t, ctx):
        if t < apparait:
            return
        wx, wy, s = place(x, d)
        dr = ImageDraw.Draw(img, "RGBA")
        z = ctx.zoom
        hgt = CHAR_H * s * 1.25
        for k, dx in enumerate((-0.07, 0.04)):
            bx, by = ctx.w2s(wx + dx * CHAR_H * s, wy)
            tx, ty = ctx.w2s(wx + (dx + 0.1) * CHAR_H * s, wy - hgt)
            w = max(6, int(22 * s * z))
            dr.line([(bx, by), (tx, ty)], fill=(150, 98, 60, 255), width=w)
            dr.line([(bx + w * 0.3, by), (tx + w * 0.3, ty)], fill=(186, 128, 80, 255), width=max(2, w // 3))
            # repose-pied
            fx, fy = ctx.w2s(wx + (dx + 0.02) * CHAR_H * s, wy - hgt * 0.32)
            dr.rectangle([fx - w * 1.6, fy - w * 0.5, fx + w * 0.4, fy + w * 0.5], fill=(110, 70, 46, 255))
            # sangle
            sx, sy = ctx.w2s(wx + (dx + 0.03) * CHAR_H * s, wy - hgt * 0.45)
            dr.rectangle([sx - w, sy - w * 0.35, sx + w, sy + w * 0.35], fill=(60, 40, 40, 255))
        if manteau:
            mx, my = ctx.w2s(wx + 0.3 * CHAR_H * s, wy - hgt * 1.02)
            L = hgt * 0.95 * z
            W_ = 0.22 * CHAR_H * s * z
            dr.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(80, 70, 70, 255))
            col = (110, 40, 70, 255)
            dr.polygon([(mx - W_ * 0.4, my + 10), (mx + W_ * 0.4, my + 10), (mx + W_ * 0.75, my + L),
                        (mx - W_ * 0.75, my + L)], fill=col)
            dr.polygon([(mx - W_ * 0.4, my + 10), (mx, my + 10), (mx - W_ * 0.1, my + L), (mx - W_ * 0.75, my + L)],
                       fill=(86, 30, 56, 255))
            dr.line([(mx, my + 20), (mx, my + L)], fill=(70, 24, 46, 255), width=max(2, int(4 * z)))

    return dessin


def echasses_tenues(x, d, look=1):
    """Les échasses posées au sol aux pieds de Bastien, dans la cour (fin)."""

    def dessin(img, t, ctx):
        wx, wy, s = place(x, d)
        dr = ImageDraw.Draw(img, "RGBA")
        z = ctx.zoom
        L = CHAR_H * s * 0.75
        for k in range(2):
            y = wy - 10 * s - k * 22 * s
            a = ctx.w2s(wx - look * 0.05 * CHAR_H * s, y)
            b = ctx.w2s(wx + look * (L - 0.05 * CHAR_H * s), y - 12 * s)
            dr.line([a, b], fill=(150, 98, 60, 255), width=max(6, int(20 * s * z)))

    return dessin


# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, plus tu as *peur*, plus tu rétrécis.", "ville", cam="zoom", trans="noir", sfx="whoosh",
         fx=["poussiere"],
         acteurs=[A("passant", 0.25, 0.4, pose="debout", face="content", look=1),
                  A("passante", 0.75, 0.45, pose="bras_croises", face="neutre", look=-1),
                  A("nino", 0.5, 0.15, pose="peur", face="peur", look=1, taille="1>0.55", tremble=0.4)],
         cible="nino"),
    Plan("Un frisson ? Tu perds *un centimètre*.", "peur", cam="gros", trans="flash", sfx="boum",
         fx=["tremble"],
         acteurs=[A("passant", 0.5, 0.3, pose="debout>peur", face="neutre>horreur", a=0.3, taille="1>0.7",
                    etiquette="-1 CM", couleur_etiquette=VERT)]),
    Plan("Nino, douze ans, mesure *dix centimètres*.", "cour", cam="moyen", trans="whip", sfx="pop",
         texte_ecran="10 CM", couleur_texte=JAUNE,
         acteurs=[A("nino", 0.55, 0.2, pose="attente", face="inquiet", look=-1, taille=PETIT)], cible="nino"),
    Plan("Parce qu'à l'école, il y a *Bastien*.", "cour", cam="plongee_lente", sfx="boum", fx=["tremble"],
         acteurs=[A("bastien", 0.3, 0.5, marche=True, vers=(0.5, 0.42), face="malicieux", look=1, taille=GEANT),
                  A("nino", 0.72, 0.15, pose="recule", face="peur", look=-1, taille=PETIT)], cible="bastien"),
    Plan("Le seul élève qui n'a *jamais* peur. Trois mètres.", "cour", cam="reaction", sfx="battement",
         acteurs=[A("bastien", 0.5, 0.42, pose="bras_croises", face="malicieux", look=1, taille=GEANT)]),
    Plan("Chaque matin, il le traite comme un *jouet*.", "cour", cam="large", sfx="whoosh",
         acteurs=[A("bastien", 0.42, 0.4, pose="tend", face="rire", look=1, parle=True, taille=GEANT),
                  A("nino", 0.66, 0.2, pose="peur", face="horreur", look=-1, taille=PETIT, tremble=0.5)],
         cible="nino"),
    Plan("Et toute la cour *éclate* de rire.", "cour", cam="travelling", trans="whip", sfx="pop",
         acteurs=[A("ines", 0.2, 0.4, pose="joie", face="rire", look=1),
                  A("yanis", 0.4, 0.5, pose="montre", face="rire", look=1, parle=True),
                  A("eva", 0.85, 0.45, pose="hausse", face="rire", look=-1),
                  A("nino", 0.62, 0.2, pose="mains_tete", face="pleure", look=-1, taille=PETIT)], cible="nino"),
    Plan("Nino rétrécit encore. *Cinq* centimètres.", "cour", cam="tres_gros", sfx="tic",
         compteur=(10, 5, " CM"), couleur_texte=ROUGE,
         acteurs=[A("nino", 0.5, 0.2, pose="pleure", face="pleure", look=1, taille=f"{PETIT}>0.24")]),
    Plan("Bientôt, plus personne ne pourra le *voir*.", "peur", cam="recul", sfx="battement",
         fx=["noir_blanc", "poussiere"],
         acteurs=[A("nino", 0.5, 0.12, pose="genoux", face="vide", look=1, taille="0.3>0.2")]),
    # --- la filature
    Plan("Alors un soir, Nino suit Bastien *jusque chez lui*.", "rue_soir", cam="large", trans="noir",
         sfx="whoosh",
         acteurs=[A("bastien", 0.45, 0.55, marche=True, vers=(0.6, 0.85), face="neutre", look=1, taille=GEANT),
                  A("nino", 0.15, 0.2, court=True, vers=(0.35, 0.4), face="determine", look=1, taille=PETIT)],
         cible="nino"),
    Plan("Il cherche sa faiblesse. N'importe *laquelle*.", "rue_soir", cam="gros",
         acteurs=[A("nino", 0.4, 0.3, pose="reflechit", face="determine", look=1, regard=(0.6, -0.4),
                    taille=PETIT)]),
    Plan("Par la fenêtre, il voit Bastien ôter son long *manteau*.", "chambre", cam="moyen", trans="flash",
         sfx="tic",
         acteurs=[A("bastien", 0.55, 0.45, pose="debout>hausse", face="inquiet", look=-1, a=0.5, taille=GEANT)],
         cible="bastien"),
    Plan("Dessous, des *échasses*.", "chambre", cam="zoom", trans="zoom", sfx="boum",
         acteurs=[A("bastien", 0.3, 0.4, pose="debout", face="triste", look=1, taille=MINI)],
         dessin=echasses(0.42, 0.5), cible="bastien"),
    Plan("Le géant de l'école est plus petit que *Nino*.", "chambre", cam="tres_gros", sfx="ding",
         acteurs=[A("bastien", 0.38, 0.4, pose="attente", face="triste", look=1, taille=MINI)]),
    Plan("Une porte claque. Une grosse voix *gronde*.", "chambre", cam="moyen", trans="flash", sfx="boum",
         fx=["tremble", "rouge"],
         acteurs=[A("bastien", 0.38, 0.4, pose="peur", face="horreur", look=1, taille=f"{MINI}>0.17",
                    tremble=0.7)],
         dessin=echasses(0.62, 0.55)),
    Plan("Bastien n'a jamais été sans peur. Il a *toujours* peur.", "peur", cam="gros",
         sfx="battement", fx=["poussiere"],
         acteurs=[A("bastien", 0.5, 0.2, pose="genoux", face="pleure", look=-1, taille=0.2)]),
    # --- le choix
    Plan("Le lendemain, Nino connaît son *secret*.", "cour", cam="zoom", trans="noir", sfx="tic",
         acteurs=[A("bastien", 0.3, 0.55, pose="bras_croises", face="inquiet", look=1, taille=GEANT),
                  A("nino", 0.62, 0.2, pose="debout", face="malicieux", look=-1, taille=PETIT)], cible="nino"),
    Plan("Un seul mot, et toute l'école se *moquera* de lui.", "cour", cam="large", sfx="whoosh",
         acteurs=[A("ines", 0.12, 0.6, pose="attente", face="mefiant", look=1),
                  A("yanis", 0.88, 0.62, pose="bras_croises", face="mefiant", look=-1),
                  A("eva", 0.72, 0.75, pose="reflechit", face="inquiet", look=-1),
                  A("bastien", 0.35, 0.5, pose="attente", face="peur", look=1, taille=GEANT),
                  A("nino", 0.6, 0.2, pose="montre", face="determine", look=-1, taille=PETIT)], cible="nino"),
    Plan("Bastien le fixe. Ses yeux le *supplient*.", "cour", cam="reaction", sfx="battement",
         acteurs=[A("bastien", 0.35, 0.5, pose="attente", face="peur", look=1, taille=GEANT, tremble=0.4)]),
    Plan("Nino inspire et dit : *moi aussi*, j'ai peur.", "cour", cam="gros", trans="zoom", sfx="ding",
         texte_ecran="« MOI AUSSI »", couleur_texte=JAUNE,
         acteurs=[A("nino", 0.6, 0.2, pose="tend", face="soulage", look=-1, parle=True, taille=PETIT)]),
    Plan("Alors Bastien enlève ses échasses. Devant *tout le monde*.", "cour", cam="moyen", sfx="boum",
         acteurs=[A("ines", 0.15, 0.6, pose="choc", face="choc", look=1),
                  A("yanis", 0.85, 0.62, pose="choc", face="choc", look=-1),
                  A("bastien", 0.38, 0.3, pose="debout", face="gene", look=1, taille=MINI),
                  A("nino", 0.6, 0.2, pose="debout", face="content", look=-1, taille=PETIT)],
         dessin=echasses_tenues(0.08, 0.32), cible="bastien"),
    Plan("Et l'impossible arrive : ils *grandissent*, tous les deux.", "verite", cam="recul", trans="flash",
         sfx="ding", fx=["lumiere", "poussiere"],
         acteurs=[A("bastien", 0.36, 0.3, pose="debout>joie", face="choc>rire", look=1, a=0.5,
                    taille=f"{MINI}>1", aura=OR),
                  A("nino", 0.64, 0.3, pose="debout>joie", face="choc>rire", look=-1, a=0.5,
                    taille=f"{PETIT}>1", aura=OR)]),
    Plan("Avoir peur rétrécit. Mais l'*avouer* fait grandir.", "cour", cam="large", trans="whip", sfx="pop",
         fx=["confettis"],
         acteurs=[A("ines", 0.15, 0.6, pose="joie", face="heureux", look=1),
                  A("yanis", 0.85, 0.62, pose="salue", face="rire", look=-1),
                  A("bastien", 0.4, 0.3, pose="triomphe", face="rire", look=1, saut=True),
                  A("nino", 0.62, 0.3, pose="joie", face="heureux", look=-1, saut=True)], cible="nino"),
    Plan("Et toi, tu aurais *révélé* son secret ?", "verite", cam="gros", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=JAUNE,
         acteurs=[A("nino", 0.5, 0.3, pose="montre", face="mefiant", look=1, regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #6 : La Taille de la Peur",
    "file": "DansCeMonde-006-LaTailleDeLaPeur.mp4",
    "voice": "Orus",
    "musique": "tension",
    "tiktok_title": "Dans ce monde, la peur te fait rétrécir 😨",
    "caption": ("Dans ce monde, plus tu as peur, plus tu rétrécis… Nino mesure 10 cm, et le géant de l'école cache "
                "un secret. Et toi, tu aurais révélé son secret ? 🤫 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
