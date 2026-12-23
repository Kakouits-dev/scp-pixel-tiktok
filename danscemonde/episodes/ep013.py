"""Dans ce monde... #13 : « Le Reflet ».
Règle : ton reflet vit la vie que tu as refusée ; à minuit, si tu touches le miroir, vous échangez vos vies.
Hugo, cuisinier fauché, a refusé Paris il y a sept ans pour rester avec sa fille Léna. Chaque matin, son reflet,
devenu chef célèbre, lui montre la vie de rêve qu'il a laissée passer. Une nuit, Hugo touche le miroir.
Twist : la villa est vide. Sous le lit, un carnet de 2 555 croix : l'échange ne marche que si les DEUX touchent le
verre, et le reflet attendait chaque minuit depuis sept ans, la main contre le miroir. Ses sourires étaient faux :
c'est lui qui enviait Hugo. Désormais Hugo pose sa main chaque nuit sur le verre, et plus personne ne répond.
"""
import math
from PIL import Image, ImageDraw
from stick import Perso
from decors import Interieur, Projecteur
from core import BW, BH, W, H, place, rgba, shade, mix, rng, clamp, lerp, font, back_out
from film import Plan, A

OR = (255, 214, 64)
ROUGE = (255, 96, 96)
CIEL = (150, 220, 255)

# ---------------------------------------------------------------------- personnages
CHEV = (92, 60, 42)
CAST = {
    "hugo": Perso("Hugo", cheveux="meche", couleur_cheveux=CHEV, accessoire="tablier", couleur_acc=(214, 84, 64)),
    "reflet": Perso("Reflet de Hugo", cheveux="meche", couleur_cheveux=CHEV, accessoire="medaille",
                    couleur_acc=(255, 200, 60), lunettes=True),
    "lena": Perso("Léna", cheveux="queue", couleur_cheveux=CHEV, accessoire="noeud", couleur_acc=(110, 190, 255),
                  taille=0.6),
    "fan1": Perso("Fan", cheveux="boucles", couleur_cheveux=(230, 120, 60), accessoire="collier",
                  couleur_acc=(250, 120, 200), taille=0.95),
    "fan2": Perso("Fan 2", cheveux="court", couleur_cheveux=(40, 30, 50), chapeau="casquette",
                  couleur_chapeau=(80, 200, 160), taille=1.02),
}

# position du reflet dans le miroir (au fond de la pièce)
MX, MD = 0.5, 0.93


# ---------------------------------------------------------------------- décors sur mesure
class PieceMiroir(Interieur):
    """Intérieur avec un grand miroir sur pied au fond (cadre doré) et, en option, un lavabo et un lustre."""

    def __init__(self, cadre=(226, 176, 70), verre=(170, 200, 220), lavabo=False, lustre=False, **kw):
        super().__init__(**kw)
        self.cadre, self.verre, self.lavabo, self.lustre = cadre, verre, lavabo, lustre
        self.objets.append(("miroir",))

    def o_miroir(self, *_):
        fx, fy, s = place(MX, MD)
        hw, top, bot = 150, fy - 330, fy + 18
        d = self.canvas()
        self.ground_shadow(fx, bot, 200, 30)
        d = self.canvas()
        c = self.cadre
        d.rounded_rectangle([fx - hw - 34, top - 60, fx + hw + 34, bot + 12], radius=60, fill=rgba(shade(c, -0.3)))
        d.rounded_rectangle([fx - hw - 24, top - 50, fx + hw + 24, bot + 4], radius=54, fill=rgba(c))
        d.ellipse([fx - 40, top - 110, fx + 40, top - 30], fill=rgba(c))
        d.ellipse([fx - 20, top - 90, fx + 20, top - 50], fill=rgba(shade(c, 0.35)))
        v = self.verre
        d.rounded_rectangle([fx - hw, top - 26, fx + hw, bot - 10], radius=40, fill=rgba(v))
        # reflet du sol dans le verre
        d.rectangle([fx - hw + 10, bot - 70, fx + hw - 10, bot - 14], fill=rgba(shade(v, -0.12)))
        # éclats sur le verre
        for k, (a0, w0) in enumerate(((0.15, 26), (0.32, 12))):
            x0 = fx - hw + 2 * hw * a0
            d.polygon([(x0, top - 10), (x0 + w0, top - 10), (x0 + w0 - 90, bot - 30), (x0 - 90, bot - 30)],
                      fill=rgba(shade(v, 0.3), 150))
        # pieds
        for sx in (-1, 1):
            d.line([fx + sx * (hw + 10), bot, fx + sx * (hw + 50), bot + 26], fill=rgba(shade(c, -0.35)), width=12)
        self.glow(fx, top - 120, 90, (255, 230, 160), 0.3)
        if self.lavabo:
            lx, ly, ls = place(0.18, 0.8)
            self.box(lx - 110, ly - 260, lx + 110, ly, (240, 244, 248), k=0.06)
            d = self.canvas()
            d.ellipse([lx - 90, ly - 290, lx + 90, ly - 240], fill=rgba((200, 215, 225)))
            d.line([lx, ly - 340, lx, ly - 290], fill=rgba((170, 175, 185)), width=12)
        if self.lustre:
            cx = BW / 2
            d = self.canvas()
            d.line([cx, 0, cx, 330], fill=rgba((80, 70, 60)), width=6)
            for k in range(7):
                ang = math.pi * k / 6
                px, py = cx + math.cos(ang) * 190, 360 + math.sin(ang) * 60
                d.line([cx, 330, px, py], fill=rgba((220, 190, 110)), width=5)
                d.ellipse([px - 16, py - 30, px + 16, py + 10], fill=rgba((255, 240, 190)))
                self.glows.append((px, py - 10, 50, (255, 220, 150)))
            self.glow(cx, 380, 520, (255, 220, 150), 0.45)


DECORS = {
    "sdb": PieceMiroir(mur=(120, 200, 196), sol=(236, 236, 228), plafond=(220, 246, 240), motif_sol="carrelage",
                       heure="jour", lampe_plafond=False, lavabo=True, seed=131,
                       objets=[("fenetre", 0.86), ("plante", 0.9, 0.7, (90, 170, 110))]),
    "sdb_nuit": PieceMiroir(mur=(52, 84, 110), sol=(110, 118, 140), plafond=(70, 90, 120), motif_sol="carrelage",
                            heure="nuit", lampe_plafond=False, lavabo=True, verre=(120, 150, 190), seed=132,
                            objets=[("horloge", 0.85), ("lampe", 0.92, 0.82, (180, 200, 255))]),
    "resto": Interieur(mur=(250, 246, 236), sol=(70, 120, 110), plafond=(255, 250, 240), motif_sol="carrelage",
                       heure="jour", seed=133, objets=[
                           ("banniere", 0.5, (214, 84, 64), "CHEZ HUGO"), ("etagere", 0.15), ("horloge", 0.85),
                           ("table", 0.5, 0.6, (190, 190, 200)), ("plante", 0.06, 0.75, (110, 180, 90))]),
    "appart": Interieur(mur=(240, 196, 110), sol=(150, 96, 70), plafond=(250, 230, 190), heure="soir", seed=134,
                        objets=[("fenetre", 0.25), ("tableau", 0.72, (120, 180, 240)), ("table", 0.5, 0.62, (180, 120, 80)),
                                ("lampe", 0.08, 0.7, (255, 190, 120)), ("tapis", 0.5, 0.35, (110, 170, 200))]),
    "scene": Projecteur(couleur=(255, 206, 110), fond=(96, 34, 64)),
    "villa": PieceMiroir(mur=(232, 228, 240), sol=(60, 58, 80), plafond=(250, 248, 255), motif_sol="carrelage",
                         heure="nuit", lampe_plafond=False, lustre=True, cadre=(210, 210, 225), verre=(150, 160, 190),
                         seed=135, objets=[("fenetre", 0.12), ("ecran", 0.78), ("canape", 0.22, 0.6, (240, 240, 250)),
                                           ("plante", 0.94, 0.65, (70, 140, 110))]),
    "vide": Projecteur(couleur=(180, 200, 255), fond=(24, 28, 50)),
    "question": Projecteur(couleur=(150, 220, 255), fond=(40, 30, 70)),
}


# ---------------------------------------------------------------------- dessins sur mesure
def cadre_miroir(teinte=(170, 210, 255)):
    """Le plan est vu À TRAVERS le miroir : cadre doré aux bords de l'écran, voile bleuté, éclats de lumière."""

    def dessin(img, t, ctx):
        over = Image.new("RGBA", img.size, (0, 0, 0, 0))
        lay = ImageDraw.Draw(over, "RGBA")
        lay.rectangle([0, 0, W, H], fill=rgba(teinte, 34))
        # éclats diagonaux qui glissent
        for k in range(3):
            x0 = (k * 420 + t * 160) % (W + 900) - 500
            w0 = (70, 30, 120)[k]
            lay.polygon([(x0, 0), (x0 + w0, 0), (x0 + w0 - 520, H), (x0 - 520, H)], fill=(255, 255, 255, 34))
        ink, gold, light = (90, 60, 20, 255), (232, 182, 72, 255), (255, 230, 150, 255)
        m = 46
        for (w_, col) in ((m + 16, ink), (m + 6, gold)):
            lay.rectangle([0, 0, W, w_], fill=col)
            lay.rectangle([0, H - w_, W, H], fill=col)
            lay.rectangle([0, 0, w_, H], fill=col)
            lay.rectangle([W - w_, 0, W, H], fill=col)
        lay.rounded_rectangle([m + 16, m + 16, W - m - 16, H - m - 16], radius=90, outline=ink, width=10)
        lay.rounded_rectangle([m + 4, m + 4, W - m - 4, H - m - 4], radius=96, outline=light, width=6)
        for (cx, cy) in ((m, m), (W - m, m), (m, H - m), (W - m, H - m)):
            lay.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=ink)
            lay.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=gold)
            lay.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=light)
        img.alpha_composite(over)
    return dessin


def carnet(n_croix=60, apparait=0.0):
    """Le carnet du reflet : des pages couvertes de croix, qui se remplissent."""

    def dessin(img, t, ctx):
        k = back_out(clamp((t - apparait) / 0.35)) if t >= apparait else 0
        if k <= 0:
            return
        dr = ImageDraw.Draw(img, "RGBA")
        cx, cy = W / 2, H * 0.47
        pw, ph = 380 * k, 470 * k
        dr.rounded_rectangle([cx - pw - 18, cy - ph / 2 - 18, cx + pw + 18, cy + ph / 2 + 18], radius=26,
                             fill=(90, 50, 40, 255))
        for sgn in (-1, 1):
            x0, x1 = (cx - pw, cx - 6) if sgn < 0 else (cx + 6, cx + pw)
            dr.rectangle([x0, cy - ph / 2, x1, cy + ph / 2], fill=(250, 244, 226, 255))
            for row in range(9):
                yy = cy - ph / 2 + 30 * k + row * 48 * k
                dr.line([x0 + 10, yy + 40 * k, x1 - 10, yy + 40 * k], fill=(170, 200, 230, 255), width=2)
        shown = int(n_croix * clamp((t - apparait) / 1.6))
        r = rng(77)
        for i in range(shown):
            page, j = divmod(i, 30)
            row, col = divmod(j, 6)
            base = cx - pw + 30 * k if page % 2 == 0 else cx + 30 * k
            x = base + col * 56 * k + r.uniform(-4, 4)
            y = cy - ph / 2 + 40 * k + row * 82 * k + r.uniform(-4, 4)
            s = 18 * k
            dr.line([x - s, y - s, x + s, y + s], fill=(200, 40, 50, 255), width=max(2, int(6 * k)))
            dr.line([x - s, y + s, x + s, y - s], fill=(200, 40, 50, 255), width=max(2, int(6 * k)))
    return dessin


def ensemble(*fns):
    def dessin(img, t, ctx):
        for f in fns:
            f(img, t, ctx)
    return dessin


VERRE = cadre_miroir()

# acteurs du miroir (salle de bain)
def H_(**kw):
    base = dict(x=0.72, d=0.85, look=-1)
    base.update(kw)
    return A("hugo", **base)


def R_(**kw):
    base = dict(x=MX, d=MD, look=1, opacite=0.92)
    base.update(kw)
    return A("reflet", **base)


# ---------------------------------------------------------------------- plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, ton *reflet* vit la vie que tu as refusée.", "sdb", cam="zoom", trans="noir",
         sfx="whoosh", cible="reflet", dessin=VERRE,
         acteurs=[H_(face="neutre>choc", a=0.6), R_(pose="debout>triomphe", face="content>fier", a=0.5)]),
    Plan("Et à minuit, si tu touches le miroir, vous *échangez*.", "sdb_nuit", cam="gros", sfx="tic",
         texte_ecran="00:00", couleur_texte=CIEL, cible="reflet", dessin=VERRE,
         acteurs=[H_(pose="tend", face="inquiet"), R_(pose="tend", face="malicieux")]),
    # --- Hugo
    Plan("Hugo, cuisinier, a dit *non* à Paris il y a sept ans.", "resto", cam="moyen", trans="whip",
         sfx="pop", texte_ecran="PARIS ? NON.", couleur_texte=OR,
         acteurs=[A("hugo", 0.45, 0.35, pose="donne", face="content", look=1)]),
    Plan("Pour rester avec Léna, sa *fille*.", "appart", cam="large", trans="coupe", sfx="ding", fx=["coeurs"],
         acteurs=[A("hugo", 0.38, 0.4, pose="tend", face="heureux"),
                  A("lena", 0.6, 0.38, pose="joie", face="rire", look=-1, saut=True)]),
    Plan("Mais chaque matin, son reflet lui montre l'autre *vie*.", "sdb", cam="gros", trans="whip",
         sfx="whoosh", cible="reflet", dessin=VERRE,
         acteurs=[H_(pose="attente", face="triste"), R_(pose="triomphe", face="rire")]),
    Plan("Le reflet est un *chef* célèbre. Il brille. Il rit.", "scene", cam="travelling", trans="flash",
         sfx="boum", fx=["confettis"], dessin=VERRE, cible="reflet",
         acteurs=[A("fan1", 0.18, 0.5, pose="joie", face="rire", saut=True),
                  A("reflet", 0.5, 0.3, pose="triomphe", face="rire"),
                  A("fan2", 0.82, 0.5, pose="joie", face="emerveille", look=-1)]),
    Plan("Des villas. Des caméras. Des *millions* de fans.", "villa", cam="recul", sfx="ding",
         fx=["billets"], dessin=VERRE,
         acteurs=[A("reflet", 0.45, 0.35, pose="salue", face="fier")]),
    Plan("Hugo, lui, compte ses pièces pour le *loyer*.", "appart", cam="tres_gros", trans="whip",
         sfx="tic", texte_ecran="LOYER EN RETARD", couleur_texte=ROUGE,
         acteurs=[A("hugo", 0.45, 0.35, pose="reflechit", face="inquiet", regard=(0, 1))]),
    Plan("Léna demande : papa, pourquoi tu ne souris *jamais* ?", "appart", cam="reaction", sfx="battement",
         cible="lena",
         acteurs=[A("hugo", 0.34, 0.38, pose="reflechit", face="triste"),
                  A("lena", 0.6, 0.36, pose="attente", face="triste", look=-1, parle=True)]),
    # --- l'échange
    Plan("Cette nuit-là, l'horloge sonne *minuit*.", "sdb_nuit", cam="large", trans="noir", sfx="tic",
         texte_ecran="00:00", couleur_texte=CIEL,
         acteurs=[A("hugo", 0.9, 0.6, marche=True, vers=(0.72, 0.85), look=-1, face="determine"),
                  R_(face="neutre")]),
    Plan("Hugo pose sa main sur le *miroir*.", "sdb_nuit", cam="tres_gros", sfx="battement", fx=["tremble"],
         cible="hugo", acteurs=[H_(pose="tend", face="determine", tremble=0.3), R_(pose="tend", face="neutre")]),
    Plan("De l'autre côté, le reflet *sourit*. Trop vite.", "sdb_nuit", cam="reaction", sfx="glitch",
         fx=["clignote"], cible="reflet", dessin=VERRE,
         acteurs=[H_(pose="tend", face="choc"), R_(pose="tend", face="neutre>malicieux", a=0.3)]),
    Plan("*Flash*. Hugo se réveille dans la villa.", "villa", cam="recul", trans="flash", sfx="boum",
         acteurs=[A("hugo", 0.5, 0.35, pose="choc", face="choc")]),
    Plan("Tout est à lui. L'argent. La gloire. Le *silence*.", "villa", cam="large", sfx="whoosh", fx=["billets"],
         acteurs=[A("hugo", 0.45, 0.4, pose="joie>attente", face="rire>vide", a=0.55)]),
    Plan("Pas un dessin sur le frigo. Pas un *rire*.", "villa", cam="moyen", sfx="tic", fx=["noir_blanc"],
         acteurs=[A("hugo", 0.62, 0.5, pose="attente", face="triste", look=-1)]),
    # --- à travers le miroir
    Plan("Dans le grand miroir, il voit sa vieille cuisine.", "appart", cam="zoom", trans="zoom", sfx="ding",
         dessin=VERRE, cible="reflet",
         acteurs=[A("reflet", 0.38, 0.4, pose="genoux", face="soulage"),
                  A("lena", 0.6, 0.38, pose="debout", face="content", look=-1)]),
    Plan("Son reflet serre Léna. Et il *pleure*.", "appart", cam="gros", fx=["coeurs"],
         sfx="battement", dessin=VERRE, cible="reflet",
         acteurs=[A("reflet", 0.42, 0.4, pose="tend", face="pleure"),
                  A("lena", 0.56, 0.38, pose="joie", face="heureux", look=-1)]),
    # --- la révélation
    Plan("Sous le lit du reflet, Hugo trouve un *carnet*.", "villa", cam="plongee_lente", trans="whip",
         sfx="whoosh", dessin=carnet(24, apparait=0.9),
         acteurs=[A("hugo", 0.5, 0.45, pose="genoux", face="inquiet", regard=(0, 1))]),
    Plan("Une croix par nuit. Deux mille cinq cent cinquante-cinq.", "vide", cam="moyen", sfx="tic",
         compteur=(0, 2555, " NUITS"), couleur_texte=ROUGE, dessin=carnet(60),
         acteurs=[A("hugo", 0.5, 0.25, pose="mains_tete", face="horreur")]),
    Plan("L'échange ne marche que si les *deux* touchent le verre.", "sdb_nuit", cam="large", trans="flash",
         sfx="boum", texte_ecran="LES DEUX", couleur_texte=OR,
         acteurs=[H_(pose="tend", face="choc"), R_(pose="tend", face="neutre")]),
    Plan("Depuis sept ans, son reflet attendait, la main sur la vitre.", "sdb_nuit", cam="zoom", fx=["sepia"],
         sfx="battement", cible="reflet", dessin=VERRE,
         acteurs=[R_(pose="tend", face="triste", opacite=0.95)]),
    Plan("Ses sourires étaient faux. C'est *lui* qui enviait Hugo.", "scene", cam="reaction", sfx="glitch",
         fx=["noir_blanc"], dessin=VERRE,
         acteurs=[A("reflet", 0.5, 0.3, pose="triomphe>pleure", face="rire>pleure", a=0.45)]),
    # --- la fin
    Plan("Maintenant, chaque minuit, Hugo pose sa main sur le verre.", "villa", cam="moyen", trans="noir",
         sfx="tic", texte_ecran="00:00", couleur_texte=CIEL,
         acteurs=[H_(x=0.62, pose="tend", face="triste")]),
    Plan("Mais de l'autre côté, plus *personne* ne répond.", "villa", cam="tres_gros", sfx="boum",
         fx=["rouge", "tremble"],
         acteurs=[H_(x=0.62, pose="tend>mains_tete", face="triste>horreur", a=0.4, tremble=0.4)]),
    Plan("Et toi, tu toucherais le *miroir* ?", "question", cam="gros", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=OR,
         acteurs=[A("hugo", 0.5, 0.25, pose="montre", face="mefiant", regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #13 : Le Reflet",
    "file": "DansCeMonde-013-LeReflet.mp4",
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, ton reflet vit ta vie rêvée 🪞",
    "caption": ("Dans ce monde, ton reflet vit la vie que tu as refusée… et à minuit, tu peux échanger. "
                "Hugo a touché le miroir. Grosse erreur. Et toi, tu toucherais le miroir ? 🪞 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
