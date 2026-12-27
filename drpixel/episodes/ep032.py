"""Dr Pixel - Épisode 32 : « Le voleur de sommeil » (SCP-966, Sleep Killer). FORMAT v3 « horreur rétro ».
Faits tirés de l'article : quatre spécimens dans une salle d'acier doublée de plomb, visibles seulement dans l'infrarouge (700 à 900 nm), 1,4 à 1,6 m, 30 kg, os creux,
longues griffes fragiles, visage allongé et dents en aiguilles, 20 kg de viande par mois ; une onde (portée 20 m, arrêtée par le plomb) supprime pour toujours le sommeil ;
ils suivent leur proie, font des bruits exprès, la victime hallucine, puis s'effondre ; ils se figent sans raison trois à cinq minutes ; il en reste en liberté dans le monde.
Mise en scène inventée : la chambre du début, la victime du métro, le paravent de plomb du docteur, le quatrième derrière lui, les moutons.
Registre « suggérer sans montrer » : aucune goutte de sang, l'attaque reste hors champ (lumière coupée), donc pas de carton d'avertissement.
Idée visuelle : à l'œil nu tout est vide ; dans l'infrarouge (rose et pourpre), ils sont là.
SCP-966 by Enma Ai, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import *
import face
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, crop2, shake, closeup, reaction, epaule, faisceau, poussieres,
                titre, quand, minutage, rim_light)
from decor import matiere, sol, salir, fissures, ombrer, eclairer, reflet, brume, bruit, en_couleurs

FORMAT = "v3"

BLACK = (10, 8, 14)
INK = (18, 16, 28)
AMBER = (255, 204, 120)
COLD = (190, 220, 255)
LUNE = (150, 186, 255)
NEON = (255, 74, 92)
IR = (255, 132, 128)
IRL = (255, 226, 196)
ROUGE = (226, 58, 70)
PLOMB = (150, 160, 180)

LUI = face.personne(coiffure='court', cheveux=(84, 56, 40), tenue='pull', tissu=(196, 142, 62), chemise=(228, 224, 214), iris=(96, 128, 78), barbe=.35, nez=.74)
LIT = dict(lumiere=(-.55, .60, .60), ambiance=.32, force=.74, teinte=((.52, .56, .84), (.86, .92, 1.08)), contre=(((.90, .30, -.30), (150, 180, 255), .8),))
LAVERIE = dict(lumiere=(-.30, .55, .80), ambiance=.28, force=.82, teinte=((.54, .44, .70), (1.06, .86, .98)), contre=(((.90, .30, -.35), (255, 110, 190), .9),))
VISEUR = dict(lumiere=(.30, -.25, .88), ambiance=.38, force=.74, teinte=((.66, .48, .68), (1.08, .84, .86)), contre=(((-.88, .42, -.35), (120, 160, 255), .85),))


# ============================================================ outils
def _masque(f, w=W, h=H):
    m = Image.new("L", (w, h), 0); f(ImageDraw.Draw(m)); return m


def _coller(dst, tex, masque, at=(0, 0)):
    t = tex.copy(); t.putalpha(masque); dst.alpha_composite(t, at)


def pal(x, n=4):
    return round(clamp(x) * n) / n


def voile(img, col, a):
    if a > 0:
        img.alpha_composite(new(img.width, img.height, rgba(col, int(255 * clamp(a)))))
    return img


def poly(d, pts, col):
    d.polygon(pts, fill=rgba(col))


_IRP = np.array([(12, 6, 26), (40, 14, 60), (86, 20, 84), (150, 30, 92), (214, 58, 88), (250, 116, 96), (255, 184, 134), (255, 240, 214)], np.float32)


def ir(img, gain=1.0, t=0.0, bandes=11):
    """Le monde vu par la caméra infrarouge : une seule échelle de tons, du violet nuit au rose brûlant."""
    a = np.asarray(img)
    v = (a[:, :, 0] * .44 + a[:, :, 1] * .36 + a[:, :, 2] * .20) / 255.0 * gain
    v = np.clip(v, 0, 1) ** .85
    h, w = v.shape
    q = np.clip(np.floor(v * bandes + BAYER[np.arange(h) % 4][:, np.arange(w) % 4]) / bandes, 0, 1) * (len(_IRP) - 1)
    i = np.minimum(q.astype(int), len(_IRP) - 2); k = (q - i)[:, :, None]
    out = np.full((h, w, 4), 255, np.uint8)
    out[:, :, :3] = _IRP[i] * (1 - k) + _IRP[i + 1] * k
    return Image.fromarray(out)


def grain(img, t, k=1.0):
    """Lignes de balayage, neige et bande qui roule : l'image vient d'une caméra."""
    a = np.array(img).astype(np.float32)
    a[::2, :, :3] *= .90
    r = np.random.RandomState(int(t * 15) + 3)
    n = r.rand(*a.shape[:2]); a[n > 1 - .006 * k, :3] += 70
    y = int((t * 46) % (H + 40)) - 20
    a[max(0, y):max(0, y + 14), :, :3] *= 1.12
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return fx.magnetic(img, t) if k > 1 else img


def viseur(layer, t, txt="IR 850 NM", rec=True, note=None):
    """L'habillage du caméscope (sur le calque de textes) : coins, REC, longueur d'onde."""
    d = DR(layer); c = rgba((255, 214, 204))
    for x, sx in ((8, 1), (171, -1)):
        for y, sy in ((8, 1), (311, -1)):
            d.line([x, y, x + 14 * sx, y], fill=c); d.line([x, y, x, y + 14 * sy], fill=c)
    if rec and int(t * 2) % 2 == 0:
        d.ellipse([14, 293, 19, 298], fill=rgba((255, 60, 60)))
    layer.alpha_composite(text_img("REC", (255, 214, 204)), (22, 289)); im = text_img(txt, (255, 214, 204)); layer.alpha_composite(im, (166 - im.width, 289))
    if note:
        layer.alpha_composite(text_img(note, (255, 214, 204)), (14, 12))


# ============================================================ SCP-966 en pied : visible seulement dans l'infrarouge
C966 = ((52, 10, 50), (122, 26, 74), (206, 70, 88), (250, 138, 112), (255, 202, 160), (255, 244, 220))          # du creux à l'arête

POSES = {   # bassin, torse, tête, jambes (genou, jarret, pointe), bras (coude, poignet, bout des griffes) ; unités : 100 = sa hauteur, y vers le haut
    'debout':   dict(b=(0, 45), c=(0, 72), h=(0, 90), j=(((-10, 30), (-6, 14), (-11, 0)), ((10, 30), (6, 14), (11, 0))), a=(((-19, 55), (-16, 34), (-13, 14)), ((19, 55), (16, 34), (13, 14)))),
    'accroupi': dict(b=(0, 18), c=(0, 42), h=(0, 60), j=(((-20, 32), (-12, 12), (-17, 0)), ((20, 32), (12, 12), (17, 0))), a=(((-21, 30), (-11, 14), (-6, -3)), ((21, 30), (11, 14), (6, -3)))),
    'assis':    dict(b=(0, 22), c=(-2, 50), h=(-9, 68), j=(((-9, 21), (-6, 10), (-10, 0)), ((9, 21), (6, 10), (10, 0))), a=(((-18, 36), (-12, 24), (-9, 8)), ((14, 36), (12, 23), (12, 7)))),
    'marche0':  dict(b=(-8, 45), c=(4, 66), h=(19, 78), prof=1, j=(((4, 34), (-12, 18), (-8, 0)), ((2, 32), (4, 14), (12, 0))), a=(((8, 48), (18, 38), (28, 24)), ((0, 50), (4, 34), (6, 16)))),
    'marche1':  dict(b=(-8, 46), c=(4, 67), h=(19, 79), prof=1, j=(((3, 32), (-4, 14), (2, 0)), ((4, 34), (-8, 16), (0, 5))), a=(((6, 48), (12, 34), (18, 18)), ((4, 50), (12, 38), (20, 24)))),
    'marche2':  dict(b=(-8, 45), c=(4, 66), h=(19, 78), prof=1, j=(((2, 32), (4, 14), (12, 0)), ((4, 34), (-12, 18), (-8, 0))), a=(((0, 50), (4, 34), (6, 16)), ((8, 48), (18, 38), (28, 24)))),
    'marche3':  dict(b=(-8, 46), c=(4, 67), h=(19, 79), prof=1, j=(((4, 34), (-8, 16), (0, 5)), ((3, 32), (-4, 14), (2, 0))), a=(((4, 50), (12, 38), (20, 24)), ((6, 48), (12, 34), (18, 18)))),
    'penche':   dict(b=(-12, 48), c=(-2, 78), h=(15, 93), prof=1, j=(((-2, 33), (-15, 16), (-9, 0)), ((-6, 33), (-20, 16), (-16, 0))), a=(((12, 72), (24, 78), (36, 66)), ((8, 62), (22, 58), (34, 46)))),
    'bond':     dict(b=(-4, 52), c=(0, 74), h=(0, 88), j=(((-20, 44), (-16, 24), (-24, 12)), ((20, 44), (16, 24), (24, 12))), a=(((-24, 84), (-34, 98), (-26, 116)), ((24, 84), (34, 98), (26, 116)))),
    'mur':      dict(b=(0, 44), c=(0, 68), h=(0, 84), j=(((-24, 40), (-20, 22), (-30, 10)), ((24, 40), (20, 22), (30, 10))), a=(((-24, 72), (-30, 90), (-34, 106)), ((24, 72), (30, 90), (34, 106)))),
}


def _os(d, p, q, w0, w1, c, cl, cd):
    """Un segment de membre effilé, avec son arête claire et son ombre."""
    a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = -math.sin(a), math.cos(a)
    d.polygon([(p[0] + nx * w0, p[1] + ny * w0), (q[0] + nx * w1, q[1] + ny * w1), (q[0] - nx * w1, q[1] - ny * w1), (p[0] - nx * w0, p[1] - ny * w0)], fill=rgba(c))
    s = 1 if nx < 0 or (abs(nx) < .1 and ny < 0) else -1
    if w0 > 1.2:
        d.line([(p[0] + s * nx * w0 * .7, p[1] + s * ny * w0 * .7), (q[0] + s * nx * w1 * .7, q[1] + s * ny * w1 * .7)], fill=rgba(cl))
        d.line([(p[0] - s * nx * w0 * .9, p[1] - s * ny * w0 * .9), (q[0] - s * nx * w1 * .9, q[1] - s * ny * w1 * .9)], fill=rgba(cd))
    d.ellipse([q[0] - w1, q[1] - w1, q[0] + w1, q[1] + w1], fill=rgba(c))


@lru_cache(160)
def bete(pose='debout', s=1.0, flip=False, oeil=1.0, gueule_=.2, tete=0):
    """SCP-966 en pied, à l'échelle s (pixels par centième de hauteur). Rend l'image ; .pied = (x, y) du sol, .tete = centre de la tête.
    tete = -1, 0, 1 : la tête penchée d'un côté."""
    P_ = POSES[pose]; w, h = int(100 * s) + 8, int(124 * s) + 10
    ox, oy = w // 2, h - 6 - int(5 * s)
    im = new(w, h); d = ImageDraw.Draw(im)
    C = C966
    def q(p):
        return (ox + p[0] * s, oy - p[1] * s)
    prof = P_.get('prof', 0)
    b, c = P_['b'], P_['c']
    ep = 0 if prof else 1
    def griffes(e, m, col, cl):
        a = math.atan2(-(m[1] - e[1]), m[0] - e[0]); L = math.hypot(m[0] - e[0], m[1] - e[1])
        X, Y = q(e); d.ellipse([X - 1.8 * s, Y - 1.8 * s, X + 1.8 * s, Y + 1.8 * s], fill=rgba(col))
        for i in range(5):                                                         # cinq longues griffes
            an = a + (i - 2) * .17; l = L * (1 - .08 * abs(i - 2)) * s
            mx, my = X + math.cos(an) * l * .5, Y + math.sin(an) * l * .5
            d.line([X + math.cos(an + .3) * 1.4 * s, Y + math.sin(an + .3) * 1.4 * s, mx, my], fill=rgba(col), width=max(1, int(1.5 * s)))
            d.line([mx, my, X + math.cos(an - .05) * l, Y + math.sin(an - .05) * l], fill=rgba(cl))
    def jambe(i, tons):
        g, k, p = P_['j'][i]; hip = (b[0] + ep * (-6 if i == 0 else 6), b[1])
        _os(d, q(hip), q(g), 4.6 * s, 2.6 * s, *tons); _os(d, q(g), q(k), 2.8 * s, 1.5 * s, *tons); _os(d, q(k), q((p[0], p[1] + 2)), 1.6 * s, 1.3 * s, *tons)
        X, Y = q(p); av = 1 if prof else (-1 if i == 0 else 1)
        d.polygon([(X - 2 * s, Y - 3 * s), (X + 5 * s * av, Y - 1 * s), (X + 7 * s * av, Y + .6 * s), (X - 2 * s, Y + .6 * s)], fill=rgba(tons[0]))
    def bras(i, tons):
        e, k, m = P_['a'][i]; ep_ = (c[0] + ep * (-11 if i == 0 else 11), c[1] + 3)
        _os(d, q(ep_), q(e), 2.8 * s, 1.8 * s, *tons); _os(d, q(e), q(k), 1.9 * s, 1.3 * s, *tons); griffes(k, m, tons[0], C[5] if i or not prof else C[4])
    loin, pres = (C[1], C[2], C[0]), (C[3], C[5], C[2])
    if prof:
        jambe(1, loin); bras(1, loin)
    else:
        jambe(0, (C[3], C[4], C[1])); jambe(1, (C[2], C[4], C[1]))
    # torse : cage saillante, ventre creux
    B, K = q(b), q(c); dx, dy = K[0] - B[0], K[1] - B[1]; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    def T(u, v):
        return (B[0] + dx * u + nx * v * s, B[1] + dy * u + ny * v * s)
    lg = 12.5 if not prof else 8.5
    d.polygon([T(-.10, -7), T(-.10, 7), T(.28, 4.4), T(.52, lg * .72), T(.92, lg), T(1.18, lg * .55), T(1.18, -lg * .55), T(.92, -lg), T(.52, -lg * .72), T(.28, -4.4)], fill=rgba(C[2]))
    d.polygon([T(-.06, -6), T(.28, -3.6), T(.52, -lg * .66), T(.92, -lg * .9), T(1.12, -lg * .4), T(1.05, 0), T(.4, 0), T(.1, 0)], fill=rgba(C[3]))
    for i in range(4 if s < 1 else 5):                                              # côtes
        u = .52 + i * (.13 if s < 1 else .105)
        d.line([T(u, -lg * (.62 + .07 * i)), T(u - .05, -1.4)], fill=rgba(C[1])); d.line([T(u, lg * (.62 + .07 * i)), T(u - .05, 1.4)], fill=rgba(C[0]))
        if s > .9:
            d.line([T(u + .03, -lg * (.60 + .07 * i)), T(u - .02, -1.6)], fill=rgba(C[4]))
    d.line([T(.98, -lg * .9), T(1.04, -1)], fill=rgba(C[5])); d.line([T(.98, lg * .9), T(1.04, 1)], fill=rgba(C[4]))
    if prof:
        jambe(0, pres); bras(0, pres)
    else:
        bras(0, (C[3], C[5], C[1])); bras(1, (C[2], C[4], C[1]))
    # cou et tête allongée
    hx, hy = q(P_['h']); _os(d, q((c[0], c[1] + 5)), (hx, hy + 4 * s), 2.6 * s, 2.4 * s, C[2], C[4], C[1])
    t = tete * .30 + (.0 if not prof else 0); ca, sa = math.cos(t), math.sin(t)
    def R(x, y):
        return (hx + (x * ca - y * sa) * s, hy + (x * sa + y * ca) * s)
    if not prof:
        d.polygon([R(-5.4, -9), R(-2, -12), R(2, -12), R(5.4, -9), R(6, -3), R(4.4, 4), R(3, 12), R(0, 14), R(-3, 12), R(-4.4, 4), R(-6, -3)], fill=rgba(C[4]))
        d.polygon([R(2, -12), R(5.4, -9), R(6, -3), R(4.4, 4), R(3, 12), R(0, 14), R(2.2, 4), R(3.4, -3)], fill=rgba(C[3]))
        for sx in (-1, 1):
            x0, y0 = R(sx * 2.9, -2.4); r = 1.9 * s; d.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=rgba(C[0]))
            if oeil > .2:
                r2 = max(0, .55 * s - .3); d.ellipse([x0 - r2, y0 - r2, x0 + r2, y0 + r2], fill=rgba((255, 255, 246)))
        o = 1 + 5 * gueule_; d.polygon([R(-3, 5.5), R(0, 4.4), R(3, 5.5), R(2.4, 6 + o), R(0, 7 + o), R(-2.4, 6 + o)], fill=rgba((30, 6, 34)))
        if s > .8:
            for i in range(-2, 3):
                d.line([R(i * 1.05, 5), R(i * 1.05, 5 + 1.8 + o * .4)], fill=rgba(C[5]))
    else:
        d.polygon([R(-7, -5), R(-5, -10), R(0, -13), R(5, -11), R(8, -6), R(8.6, -1), R(12, 4), R(12, 7), R(4, 7), R(-2, 5), R(-7, 1)], fill=rgba(C[4]))
        d.polygon([R(-7, -5), R(-5, -9), R(-2, -4), R(-1, 4), R(-7, 1)], fill=rgba(C[3])); d.line([R(-4, -11), R(0, -12.6), R(4.6, -10.6)], fill=rgba(C[5]))
        o = 1 + 5 * gueule_; d.polygon([R(-2, 5), R(4, 7 + o), R(10.6, 7 + o * 1.4), R(9.6, 10.5 + o * 1.4), R(2, 10 + o * .7), R(-3.4, 6)], fill=rgba(C[3]))
        d.polygon([R(1.5, 6), R(12, 6.4), R(10.4, 7.4 + o * 1.4), R(4, 7.4 + o)], fill=rgba((30, 6, 34)))
        for i in range(5):
            d.line([R(3.4 + i * 1.9, 6.4), R(3.6 + i * 1.9, 8.4 + o * .6)], fill=rgba(C[5]))
        d.polygon([R(1, 1), R(5, 3), R(3, 6), R(-1, 4)], fill=rgba(C[2]))
        x0, y0 = R(4.4, -3.4); r = 2.0 * s; d.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=rgba(C[0]))
        if oeil > .2:
            r2 = max(0, .5 * s - .3); d.ellipse([x0 - r2, y0 - r2, x0 + r2, y0 + r2], fill=rgba((255, 255, 246)))
    im = outline(im, (26, 6, 34, 255))
    px, tx = ox, hx
    if flip:
        im = im.transpose(FLIP); px, tx = w - 1 - ox, w - 1 - hx
    im.pied, im.tete = (px, oy), (tx, hy)
    return im


def poser(img, x, y, pose='debout', s=1.0, halo=.45, k=1.0, **kw):
    """Pose SCP-966, pieds en (x, y), avec sa chaleur autour de lui. k = opacité."""
    b = bete(pose, s, **kw); px, py = b.pied
    if halo:
        glow(img, x, y - 52 * s, 58 * s, (255, 96, 110), halo * k)
    lay = new(img.width, img.height); lay.paste(b, (int(x - px), int(y - py)))
    if k < 1:
        a = np.array(lay); a[:, :, 3] = (a[:, :, 3] * k).astype(np.uint8); lay = Image.fromarray(a)
    img.alpha_composite(lay)
    return x - px + b.tete[0], y - py + b.tete[1]


@lru_cache(64)
def gueule(o=0.0, regard=0, paup=1.0):
    """Le visage de SCP-966, à plat (demi-taille puis x2) : un crâne trop long, deux points au fond des orbites, des dents en aiguilles. o 0..1 = gueule ouverte."""
    im = new(90, 180); d = ImageDraw.Draw(im); C = [rgba(c) for c in C966]; N = rgba((28, 6, 32)); cx = 45; j = int(26 * o)
    d.polygon([(34, 104), (56, 104), (60, 136), (84, 150), (90, 180), (0, 180), (6, 150), (30, 136)], fill=C[1])                        # cou, épaules
    d.line([(38, 110), (40, 148)], fill=C[2], width=2); d.line([(52, 110), (50, 148)], fill=C[2], width=2); d.line([(10, 150), (38, 144)], fill=C[3]); d.line([(52, 144), (80, 150)], fill=C[2])
    d.polygon([(33, 92), (57, 92), (56, 108 + j), (50, 121 + j), (45, 123 + j), (40, 121 + j), (34, 108 + j)], fill=C[2])                    # mâchoire
    d.polygon([(33, 92), (40, 94), (42, 119 + j), (40, 121 + j), (34, 108 + j)], fill=C[3]); d.line([(41, 120 + j), (45, 122 + j), (49, 120 + j)], fill=C[4])
    d.polygon([(24, 40), (30, 24), (40, 16), (50, 16), (60, 24), (66, 40), (65, 58), (60, 72), (58, 88), (55, 97), (35, 97), (32, 88), (30, 72), (25, 58)], fill=C[3])      # crâne
    d.polygon([(50, 16), (60, 24), (66, 40), (65, 58), (60, 72), (58, 88), (55, 97), (47, 97), (51, 84), (54, 66), (57, 46), (54, 28)], fill=C[2])
    d.polygon([(30, 26), (40, 18), (46, 18), (42, 30), (31, 38)], fill=C[4]); d.line([(31, 28), (40, 19), (46, 18)], fill=C[5])
    for pts, c in (([(40, 18), (38, 28), (41, 36)], 2), ([(52, 20), (54, 30), (51, 40)], 1), ([(27, 44), (31, 48)], 2), ([(62, 44), (60, 50)], 1)):                                # veines
        d.line(pts, fill=C[c])
    d.polygon([(29, 66), (38, 71), (37, 88), (33, 88)], fill=C[1]); d.polygon([(61, 66), (52, 71), (53, 88), (57, 88)], fill=C[0])                                                # joues creuses
    d.polygon([(26, 61), (38, 66), (39, 70), (29, 67)], fill=C[5]); d.polygon([(64, 61), (52, 66), (51, 70), (61, 67)], fill=C[3])
    for sx in (-1, 1):
        x = cx + sx * 10
        d.polygon([(x - 8, 50), (x - 3, 45), (x + 5, 45), (x + 8, 51), (x + 5, 62), (x - 4, 62)], fill=C[0]); d.ellipse([x - 6, 47, x + 6, 61], fill=N)
        d.line([(x - 8, 49 + (sx > 0)), (x - 2, 44), (x + 5, 44), (x + 8, 50 - (sx > 0) + 1)], fill=C[5 if sx < 0 else 4])
        if paup > .1:
            d.ellipse([x - 2 + regard, 53, x + 1 + regard, 56], fill=rgba((255, 250, 232)))
    d.polygon([(43, 70), (41, 78), (44, 77)], fill=C[0]); d.polygon([(47, 70), (49, 78), (46, 77)], fill=C[0]); d.line([(45, 58), (44, 70)], fill=C[4])                                   # deux fentes
    y0, y1 = 88, 95 + j                                                                                                                                                          # la bouche : des aiguilles
    d.polygon([(32, 86), (38, 84), (45, 83), (52, 84), (58, 86), (57, 98 + j), (51, 108 + j), (45, 110 + j), (39, 108 + j), (33, 98 + j)], fill=N)
    if o > .3:
        d.polygon([(40, 100 + j), (45, 94 + j * .7), (50, 100 + j), (48, 107 + j), (42, 107 + j)], fill=C[1])
    d.line([(33, 86), (38, 84), (45, 83), (52, 84), (57, 86)], fill=C[2]); d.line([(34, 99 + j), (39, 108 + j), (45, 110 + j), (51, 108 + j), (56, 99 + j)], fill=C[2])           # gencives
    for i in range(-4, 5):                                                                                                                                                       # chaque aiguille est séparée
        x = cx + round(i * 2.7); b = 84.6 + abs(i) * .4; L = (11, 7, 15, 9, 13, 8, 16, 10, 12)[i + 4] * (.60 + .55 * o)
        d.line([(x, b), (x, b + L * .55)], fill=C[5]); d.line([(x - 1, b), (x - 1, b + L * .3)], fill=C[4]); d.line([(x, b + L * .55), (x, b + L)], fill=C[4])
        if abs(i) < 4:
            x = cx + round(i * 2.7) + 1; y = 108 + j - abs(i) * 1.8; L = (9, 14, 8, 12, 15, 9, 11)[i + 3] * (.5 + .5 * o)
            d.line([(x, y), (x, y - L * .5)], fill=C[4]); d.line([(x + 1, y), (x + 1, y - L * .25)], fill=C[3]); d.line([(x, y - L * .5), (x, y - L)], fill=C[5])
    im = outline(im, (22, 4, 30, 255), diag=True)
    out = im.resize((180, 360), Image.NEAREST)
    out.yeux = [((cx + sx * 10) * 2 - 1 + regard * 2, 109) for sx in (-1, 1)]
    return out


def face966(fond, tt, o=0.0, dy=0, regard=0, paup=1.0, k=1.0):
    """Son visage plein cadre, dans la caméra infrarouge."""
    im = fx.flouter(fond, 4.0)
    g = gueule(pal(o, 6), regard, paup)
    if k != 1:
        g2 = g.resize((int(g.width * k), int(g.height * k)), Image.NEAREST); g2.yeux = [(x * k, y * k) for x, y in g.yeux]; g = g2
    x0, y0 = (W - g.width) // 2, int(dy + round(math.sin(tt * 2.0)))
    lay = new(W, H); lay.paste(g, (x0, y0)); im.alpha_composite(lay)
    if paup > .1:
        for x, y in g.yeux:
            glow(im, x0 + x, y0 + y, 12, (255, 240, 214), .8)
    return im


# ============================================================ caméscope tenu par le docteur (au premier plan de ses gros plans)
@lru_cache(None)
def _camescope():
    im = new(120, 84); d = ImageDraw.Draw(im)
    d.rounded_rectangle([54, 20, 108, 78], 5, fill=rgba((44, 46, 60))); d.rectangle([56, 22, 106, 28], fill=rgba((70, 74, 94))); d.line([57, 22, 105, 22], fill=rgba((128, 136, 160)))
    d.rounded_rectangle([98, 34, 118, 62], 3, fill=rgba((30, 30, 42))); d.rectangle([113, 36, 118, 60], fill=rgba((92, 40, 66))); d.line([99, 35, 112, 35], fill=rgba((110, 116, 138)))
    d.rectangle([0, 22, 58, 70], fill=rgba((30, 32, 44))); d.line([1, 22, 57, 22], fill=rgba((104, 110, 134))); d.rectangle([4, 26, 54, 64], fill=rgba(BLACK))
    d.rectangle([64, 10, 94, 20], fill=rgba((54, 58, 76))); d.line([64, 10, 94, 10], fill=rgba((128, 136, 160)))
    for i in range(4):                                                             # ses doigts, à plat comme dans face.py
        y = 32 + i * 11
        d.rounded_rectangle([72, y, 98 - i * 2, y + 9], 4, fill=rgba(P['skin'])); d.line([75, y + 1, 94 - i * 2, y + 1], fill=rgba(P['skin_l'])); d.line([74, y + 9, 96 - i * 2, y + 9], fill=rgba(P['skin_d']))
    return outline(im)


def camescope(img, contenu, x=22, y=238, bruit_=0):
    """Pose le caméscope ; contenu = image infrarouge (180x320 ou autre) recadrée sur le petit écran."""
    c = _camescope(); x, y = int(x), int(y)
    glow(img, x + 30, y + 44, 60, (255, 110, 120), .45)
    lay = new(W, H); lay.paste(c, (x, y)); img.alpha_composite(lay)
    e = contenu.resize((50, 38), Image.BILINEAR) if contenu.size != (50, 38) else contenu
    lay = new(W, H); lay.paste(e.convert('RGBA'), (x + 5, y + 27)); img.alpha_composite(lay)
    return img


# ============================================================ S1 : une chambre vide
def _bandes(t=0.0):
    """La lumière de l'enseigne à travers le store, projetée en biais."""
    im = new(W, H); d = ImageDraw.Draw(im)
    for i in range(9):
        y = 92 + i * 13
        d.polygon([(66, y), (150, y + 20), (150, y + 26), (66, y + 6)], fill=(255, 120, 126, 66))
    for i in range(6):
        y = 226 + i * 12
        d.polygon([(44 - i * 3, y), (140 + i * 3, y + 8), (141 + i * 3, y + 13), (43 - i * 3, y + 5)], fill=(255, 120, 126, 54))
    return im


@lru_cache(None)
def _chambre():
    im = new(W, H); im.paste(matiere('brique', W, 216, (102, 112, 134), 5, taille=8), (0, 0)); im.paste(sol('planches', 108, (96, 70, 66), 4), (0, 212))
    salir(im, (70, 84, 104), .60, 3, 24, (0, 0, W, 212)); fissures(im, 3, 8, (90, 20, W, 160), 44)
    ombrer(im, (0, 0, W, 212), 'haut', .6, 60); d = DR(im)
    d.rectangle([0, 206, W, 213], fill=rgba((62, 66, 86))); d.line([0, 206, W, 206], fill=rgba((126, 134, 158)))
    d.rectangle([10, 66, 66, 176], fill=rgba((36, 38, 54))); d.rectangle([14, 70, 62, 172], fill=rgba((84, 30, 58)))                                   # fenêtre et store
    for y in range(72, 172, 6):
        d.rectangle([14, y, 62, y + 3], fill=rgba((146, 152, 172))); d.line([14, y, 62, y], fill=rgba((206, 210, 224))); d.line([14, y + 4, 62, y + 4], fill=rgba((255, 110, 120)))
    d.line([54, 70, 54, 178], fill=rgba((210, 214, 226))); d.rectangle([6, 174, 70, 179], fill=rgba((122, 128, 150))); d.line([6, 174, 70, 174], fill=rgba((186, 192, 210)))
    d.rectangle([84, 84, 116, 128], fill=rgba((30, 28, 40))); d.rectangle([87, 87, 113, 125], fill=rgba((214, 204, 180))); d.ellipse([92, 94, 108, 110], fill=rgba((226, 118, 84)))     # une affiche
    d.rectangle([91, 113, 109, 114], fill=rgba((60, 60, 90))); d.rectangle([94, 117, 106, 118], fill=rgba((60, 60, 90)))
    d.rectangle([146, 104, 180, 212], fill=rgba((26, 24, 36))); d.rectangle([152, 110, 180, 212], fill=rgba((12, 10, 20)))                                      # la porte entrouverte
    d.polygon([(166, 110), (180, 104), (180, 230), (166, 212)], fill=rgba((92, 82, 92))); d.line([(166, 110), (166, 212)], fill=rgba((150, 140, 150))); d.ellipse([169, 160, 173, 164], fill=rgba((220, 190, 110)))
    # le lit, vu du pied
    lit = new(W, H); b = DR(lit)
    b.rounded_rectangle([42, 176, 134, 226], 4, fill=rgba((96, 62, 54))); b.line([46, 177, 130, 177], fill=rgba((168, 118, 92))); b.rectangle([48, 183, 128, 222], fill=rgba((74, 46, 46)))
    b.polygon([(44, 214), (132, 214), (152, 288), (24, 288)], fill=rgba((206, 210, 226)))
    for x in (50, 92):
        b.rounded_rectangle([x, 200, x + 36, 220], 6, fill=rgba((232, 234, 244))); b.chord([x, 200, x + 36, 222], 20, 160, fill=rgba((168, 176, 204))); b.line([x + 6, 202, x + 28, 202], fill=rgba((255, 255, 255)))
    b.polygon([(41, 232), (120, 230), (137, 240), (153, 290), (157, 308), (19, 308), (23, 288)], fill=rgba((72, 88, 142)))
    b.polygon([(41, 232), (120, 230), (137, 240), (100, 238), (40, 240)], fill=rgba((196, 202, 222)))
    for q in (((52, 246), (40, 304)), ((78, 244), (74, 306)), ((104, 246), (112, 306)), ((128, 250), (144, 304))):
        b.line(q, fill=rgba((50, 62, 108))); b.line([(q[0][0] + 1, q[0][1]), (q[1][0] + 1, q[1][1])], fill=rgba((110, 128, 184)))
    b.line([23, 288, 154, 288], fill=rgba((104, 122, 178))); b.rectangle([19, 306, 157, 309], fill=rgba((44, 54, 96)))
    im.alpha_composite(outline(lit))
    d.rectangle([138, 214, 166, 252], fill=rgba((28, 22, 32))); im.alpha_composite(matiere('bois', 24, 33, (112, 78, 62), 3, taille=11), (140, 218)); d.line([138, 214, 166, 214], fill=rgba((176, 130, 100)))
    d.rectangle([141, 203, 163, 214], fill=rgba((20, 18, 28))); d.line([141, 203, 163, 203], fill=rgba((90, 92, 110)))
    return im


def chambre(t, creux=0.0, heure="3:12", infra=False, neon=1.0):
    im = _chambre().copy(); d = DR(im)
    if creux > 0:                                                                 # quelque chose pèse sur le lit
        d.ellipse([58, 246, 118, 272], fill=(30, 36, 78, int(170 * creux))); d.arc([56, 244, 120, 276], 20, 160, fill=(130, 148, 206, int(220 * creux)), width=2)
        d.line([62, 262, 48, 274], fill=(30, 36, 78, int(200 * creux))); d.line([114, 262, 128, 276], fill=(30, 36, 78, int(200 * creux)))
    if not infra:
        a = np.array(_bandes()); a[:, :, 3] = (a[:, :, 3] * neon).astype(np.uint8); im.alpha_composite(Image.fromarray(a))
        eclairer(im, [(40, 120, 120, NEON, .62 * neon), (92, 250, 110, (255, 150, 160), .34 * neon), (96, 150, 130, LUNE, .55)], (.30, .36, .58))
    else:
        eclairer(im, [(92, 210, 170, (255, 255, 255), .55)], (.52, .52, .52))
    if heure:
        ti = text_img(heure, (255, 74, 74)); im.alpha_composite(ti, (141 + (23 - ti.width) // 2, 202)); glow(im, 152, 209, 15, (255, 60, 60), .5)
    return im


# ============================================================ la cellule : acier doublé de plomb
@lru_cache(None)
def _cellule():
    im = new(W, H); im.paste(matiere('metal', W, H, (112, 122, 138), 9, taille=30, n=9), (0, 0)); d = DR(im)
    fond_ = matiere('metal', 112, 118, (128, 138, 152), 4, taille=28, n=9); im.paste(fond_, (34, 86))
    im.paste(sol('metal', 116, (100, 108, 122), 6, taille=36), (0, 204))
    _coller(im, matiere('metal', W, H, (80, 88, 106), 12, taille=20), _masque(lambda m: (m.polygon([(0, 20), (34, 86), (34, 204), (0, 300)], fill=255), m.polygon([(180, 20), (146, 86), (146, 204), (180, 300)], fill=255))))
    _coller(im, matiere('beton', W, H, (58, 64, 82), 2), _masque(lambda m: m.polygon([(0, 0), (180, 0), (180, 20), (146, 86), (34, 86), (0, 20)], fill=255)))
    for q in (((0, 20), (34, 86)), ((180, 20), (146, 86)), ((34, 86), (146, 86)), ((34, 86), (34, 204)), ((146, 86), (146, 204)), ((0, 300), (34, 204)), ((180, 300), (146, 204)), ((34, 204), (146, 204))):
        d.line(q, fill=rgba((34, 38, 54)), width=2); d.line([(q[0][0] + 1, q[0][1] + 1), (q[1][0] + 1, q[1][1] + 1)], fill=rgba((150, 160, 178)))
    d.polygon([(66, 26), (114, 26), (106, 48), (74, 48)], fill=rgba((40, 44, 60))); d.polygon([(69, 28), (111, 28), (104, 46), (76, 46)], fill=rgba((232, 246, 255)))              # plafonnier
    r = rng(966)
    for gx, gy, n in ((52, 150, 5), (104, 122, 5), (122, 172, 4), (14, 190, 5), (166, 160, 4), (74, 186, 4)):                                                                        # coups de griffes
        a = r.uniform(1.1, 1.9)
        for i in range(n):
            L = r.uniform(12, 20); x, y = gx + i * 3, gy + r.uniform(-2, 2); q = [x, y, x + math.cos(a) * L, y + math.sin(a) * L]
            d.line(q, fill=rgba((44, 48, 64))); d.line([q[0] + 1, q[1], q[2] + 1, q[3]], fill=rgba((190, 200, 214)))
    d.ellipse([72, 246, 108, 258], fill=rgba((40, 44, 58))); d.ellipse([74, 247, 106, 256], fill=rgba((66, 72, 90)))
    for x in range(78, 104, 5):
        d.line([x, 248, x, 255], fill=rgba((26, 28, 40)))
    salir(im, (84, 92, 104), .62, 7, 20, (0, 80, W, H), .5)
    d.rectangle([128, 92, 140, 99], fill=rgba((212, 218, 226))); d.rectangle([125, 94, 128, 98], fill=rgba((28, 28, 40))); d.rectangle([133, 88, 135, 92], fill=rgba((90, 98, 116)))      # caméra
    return im


@lru_cache(None)
def _viande(n=0):
    """Un jambon pendu ; n = nombre de bouchées déjà prises par rien du tout."""
    im = new(44, 66); d = ImageDraw.Draw(im)
    d.polygon([(20, 6), (26, 6), (28, 18), (38, 34), (40, 50), (32, 62), (14, 62), (5, 50), (8, 34), (18, 18)], fill=rgba((196, 88, 84)))
    d.polygon([(26, 14), (28, 18), (38, 34), (40, 50), (32, 62), (24, 62), (32, 48), (30, 32)], fill=rgba((146, 54, 66))); d.polygon([(18, 20), (10, 34), (8, 46), (13, 46), (16, 32)], fill=rgba((240, 178, 158)))
    d.line([(12, 50), (18, 56), (28, 57)], fill=rgba((238, 190, 170))); d.line([(20, 28), (18, 42)], fill=rgba((226, 130, 116))); d.rectangle([20, 2, 25, 10], fill=rgba((238, 228, 208)))
    a = np.array(im); yy, xx = np.mgrid[0:66, 0:44]
    for i, (x, y, r) in enumerate(((40, 40, 8), (4, 48, 8), (34, 58, 9), (14, 62, 9), (38, 27, 7), (8, 34, 7))[:n]):
        a[np.hypot(xx - x, yy - y) < r] = 0
    return outline(Image.fromarray(a))


def cellule(t, lum=1.0, infra=False, actors=(), viande=None, ambiance=(.30, .36, .50), extra=(), avant=()):
    im = _cellule().copy()
    if viande is not None:
        n, bal = viande; x = 90 + bal; d = DR(im)
        d.line([90, 40, x, 116], fill=rgba((40, 44, 58)), width=2); d.line([91, 40, x + 1, 116], fill=rgba((170, 178, 192))); ground_shadow(im, x, 240, 30)
        paste(im, _viande(n), x - 23, 112)
    for f in actors:
        f(im)
    reflet(im, 206, .30)
    if infra:
        eclairer(im, [(90, 130, 170, (255, 255, 255), .5)], (.50, .50, .50))
    else:
        eclairer(im, [(90, 50, 150, COLD, .95 * lum), (90, 246, 100, COLD, .60 * lum, .5)] + list(extra), ambiance)
        faisceau(im, 90, 46, math.pi / 2, 220, .42, COLD, .16 * lum, 14); poussieres(im, t, 5, 24)
    return im


def cellule_ir(t, betes=(), viande=None, gain=.72, actors=()):
    """La même cellule, dans l'infrarouge. betes = [(x, y, pose, échelle, réglages)]."""
    im = ir(cellule(t, infra=True, viande=viande, actors=actors), gain)
    for (x, y, pose, s, kw) in betes:
        if pose != 'mur':
            d = DR(im); d.ellipse([x - 16 * s, y - 2.5 * s, x + 16 * s, y + 3 * s], fill=(20, 6, 36, 150))
        poser(im, x, y, pose, s, **kw)
    return im


# ============================================================ S2 : la salle d'observation, le négatoscope, la griffe
@lru_cache(None)
def _obs():
    """Le mur de la salle d'observation : une grande vitre plombée, un pupitre. La vitre est transparente."""
    im = new(W, H); im.paste(matiere('beton', W, 262, (92, 102, 122), 15, taille=44), (0, 0)); im.paste(sol('carrelage', 66, (88, 98, 118), 7), (0, 254))
    salir(im, (60, 72, 92), .60, 5, 24, (0, 0, W, 254)); ombrer(im, (0, 0, W, 254), 'haut', .6, 60); d = DR(im)
    d.rounded_rectangle([12, 48, 168, 206], 6, fill=rgba((40, 44, 60))); im.alpha_composite(_enc(156, 158), (12, 48)); a = np.array(im); a[60:194, 24:156] = 0; im = Image.fromarray(a); d = DR(im)
    for x in (18, 162):
        for y in range(56, 204, 24):
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=rgba((66, 72, 92))); d.arc([x - 3, y - 3, x + 3, y + 3], 180, 300, fill=rgba((196, 206, 222)))
    d.rectangle([24, 60, 155, 193], outline=rgba((20, 22, 34)))
    d.rectangle([0, 206, W, 254], fill=rgba((52, 58, 78))); im.alpha_composite(matiere('metal', W, 40, (82, 92, 112), 5, taille=36), (0, 214)); d = DR(im)
    d.rectangle([0, 206, W, 213], fill=rgba((118, 128, 150))); d.line([0, 206, W, 206], fill=rgba((190, 200, 218)))
    for i in range(16):
        x = 104 + (i % 8) * 9; y = 220 + i // 8 * 10
        d.rectangle([x, y, x + 5, y + 5], fill=rgba((30, 34, 48)))
    d.rectangle([84, 36, 96, 42], fill=rgba((40, 44, 60))); d.rectangle([86, 37, 94, 41], fill=rgba((255, 80, 80)))
    return im


@lru_cache(None)
def _enc(w, h):
    m = matiere('metal', w, h, (104, 114, 134), 8, taille=40); a = np.array(m); a[7:h - 7, 7:w - 7, 3] = 0; return Image.fromarray(a)


def observation(t, n=0, x=None, phase=None, bal=0.0, lum=1.0, **kw):
    fond_ = cellule(t, lum, viande=(n, bal))
    im = new(W, H); im.paste(fond_.crop((24, 72, 156, 206)), (24, 60)); d = DR(im)
    for q in ((40, 60, 78, 194), (92, 60, 104, 194)):
        d.polygon([(q[0] + 26, 60), (q[2] + 26, 60), (q[2] - 14, 194), (q[0] - 14, 194)], fill=(200, 226, 255, 22))
    im.alpha_composite(_obs()); d = DR(im)
    for i in range(16):
        if (int(t * 3) + i * 7) % 5 < 2:
            x_ = 105 + (i % 8) * 9; y = 221 + i // 8 * 10; c = ((255, 90, 90), (110, 230, 190), (255, 204, 120))[i % 3]; d.rectangle([x_, y, x_ + 3, y + 3], fill=rgba(c))
    if x is not None:
        spr, _ = doctor(phase=phase, rim=(COLD, 'droite'), **kw); ground_shadow(im, x + 18, 290, 22); paste(im, spr, x, 290 - 64)
    reflet(im, 256, .30)
    eclairer(im, [(90, 130, 130, COLD, .85 * lum), (90, 268, 100, COLD, .45 * lum, .4), (90, 38, 40, (255, 110, 110), .5), (136, 226, 44, (180, 220, 255), .35)], (.32, .36, .52)); poussieres(im, t, 8, 14)
    return im


@lru_cache(None)
def _radio():
    """Un négatoscope : la radio d'une main à cinq griffes et d'un os creux, coupé en deux."""
    im = matiere('beton', W, H, (70, 80, 100), 21, taille=60); d = DR(im)
    d.rounded_rectangle([12, 44, 168, 286], 5, fill=rgba((150, 160, 180))); d.line([15, 45, 165, 45], fill=rgba((226, 232, 242))); d.rectangle([17, 52, 163, 278], fill=rgba((222, 238, 255)))
    f = new(W, H); g = DR(f)
    f.paste(en_couleurs(np.clip(.42 + (bruit(W, H, 50, 6, 3) - .5) * .5, 0, .99).astype(np.float32), (28, 58, 104), 8, eclat=.4), (0, 0)); g = DR(f)
    def os_(p, q, w, c=1.0):
        a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = -math.sin(a), math.cos(a); cl, cr = rgba(mix((28, 58, 104), (206, 232, 255), c)), rgba((14, 30, 62))
        g.line([p, q], fill=cl, width=w); r = w * .72
        for e in (p, q):
            g.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=cl)
        if w > 3:
            g.line([(p[0] + math.cos(a) * 3, p[1] + math.sin(a) * 3), (q[0] - math.cos(a) * 3, q[1] - math.sin(a) * 3)], fill=cr, width=max(1, w - 4))             # creux !
    os_((70, 262), (74, 206), 7); os_((82, 262), (84, 206), 6, .8)
    for i, (a, L1, L2) in enumerate(((-2.35, 26, 20), (-1.95, 34, 24), (-1.60, 38, 26), (-1.26, 34, 24), (-.86, 26, 20))):
        x0, y0 = 66 + i * 6, 200 - (4 - abs(i - 2) * 2)
        x1, y1 = x0 + math.cos(a) * L1, y0 + math.sin(a) * L1; os_((x0, y0), (x1, y1), 5)
        x2, y2 = x1 + math.cos(a) * L2 * .5, y1 + math.sin(a) * L2 * .5; os_((x1, y1), (x2, y2), 4, .9)
        b = a + (.18 if i > 2 else -.18 if i < 2 else 0); L = 46
        ex, ey = x2 + math.cos(b) * L, y2 + math.sin(b) * L; mx, my = x2 + math.cos(a) * L * .5, y2 + math.sin(a) * L * .5
        g.polygon([(x2 - 3 * math.sin(a), y2 + 3 * math.cos(a)), (mx - 2 * math.sin(a), my + 2 * math.cos(a)), (ex, ey), (mx + 2 * math.sin(a), my - 2 * math.cos(a)), (x2 + 3 * math.sin(a), y2 - 3 * math.cos(a))], fill=rgba((236, 248, 255)))
        g.line([(x2, y2), (mx, my)], fill=rgba((130, 170, 214)))
    os_((130, 268), (136, 178), 11); g.ellipse([128, 164, 146, 180], fill=rgba((196, 224, 250))); g.ellipse([131, 167, 143, 177], fill=rgba((8, 18, 44)))
    g.rectangle([22, 58, 62, 70], fill=rgba((206, 232, 255))); f.alpha_composite(text_img("30 KG", (20, 40, 84)), (26, 57))
    _coller(im, f, _masque(lambda m: m.polygon([(24, 56), (158, 58), (156, 274), (22, 272)], fill=255)))
    d.rectangle([52, 48, 66, 60], fill=rgba((90, 98, 116))); d.rectangle([114, 48, 128, 60], fill=rgba((90, 98, 116))); d.line([52, 48, 66, 48], fill=rgba((206, 214, 228))); d.line([114, 48, 128, 48], fill=rgba((206, 214, 228)))
    return im


@lru_cache(None)
def _plateau():
    im = matiere('metal', W, H, (128, 140, 156), 31, taille=90); d = DR(im); ombrer(im, (0, 0, W, H), 'haut', .5, 80)
    _coller(im, matiere('papier', W, H, (92, 150, 160), 4, taille=30, contraste=.5), _masque(lambda m: m.polygon([(10, 92), (168, 84), (174, 250), (14, 260)], fill=255)))
    d.line([(10, 92), (168, 84)], fill=rgba((170, 214, 220))); d.line([(14, 260), (174, 250)], fill=rgba((40, 74, 92)))
    for y in range(110, 250, 18):
        d.line([(12, y), (172, y - 8)], fill=(30, 70, 90, 60))
    return im


def griffe(t, casse):
    """La griffe sur son plateau : vingt centimètres, tenue par une pince. casse = secondes depuis qu'elle a cassé (< 0 : entière)."""
    im = _plateau().copy(); d = DR(im)
    pts = [(24 + 128 * u, 196 - 44 * math.sin(u * 2.1) + 12 * u) for u in np.linspace(0, 1, 26)]
    def bout(i0, i1, dx, dy, rot):
        lay = new(W, H); g = ImageDraw.Draw(lay); q = pts[i0:i1]
        larg = [8.5 * (1 - i / 26) ** .7 + .4 for i in range(i0, i1)]
        g.polygon([(x, y - w) for (x, y), w in zip(q, larg)] + [(x, y + w) for (x, y), w in zip(q[::-1], larg[::-1])], fill=rgba((214, 200, 178)))
        g.polygon([(x, y + w * .25) for (x, y), w in zip(q, larg)] + [(x, y + w) for (x, y), w in zip(q[::-1], larg[::-1])], fill=rgba((158, 134, 128)))
        g.line([(x, y - w * .55) for (x, y), w in zip(q, larg)], fill=rgba((250, 244, 228)))
        if i0 == 0:
            g.ellipse([18, 187, 30, 207], fill=rgba((112, 74, 84))); g.ellipse([20, 190, 27, 204], fill=rgba((40, 24, 40)))
        lay = outline(lay)
        if rot:
            lay = lay.rotate(rot, center=pts[i0], resample=Image.NEAREST)
        s_ = new(W, H); s_.paste((8, 14, 26, 110), (int(dx) + 4, int(dy) + 9), lay.split()[3]); im.alpha_composite(s_); paste_(im, lay, dx, dy)
    if casse < 0:
        bout(0, 26, 0, 0, 0)
    else:
        k = ease_out(casse / .5); bout(0, 14, -4 * k, 2 * k, 0); bout(13, 26, 10 * k, 22 * k - 16 * math.sin(k * math.pi), -34 * k); r = rng(5)
        for i in range(18):
            a, v = r.uniform(0, math.tau), r.uniform(14, 52); d.rectangle([pts[13][0] + math.cos(a) * v * k, pts[13][1] + math.sin(a) * v * k, pts[13][0] + math.cos(a) * v * k + r.randint(0, 2), pts[13][1] + math.sin(a) * v * k + 1], fill=rgba((236, 224, 202)))
    y = 0 if casse < 0 else 2                                                       # la pince du docteur
    for s_ in (-1, 1):
        q = (0 if casse >= 0 else 3) * s_ * -1
        d.polygon([(112 + q, 150 + y + s_ * 8), (182, 62 + s_ * 7), (182, 68 + s_ * 7), (114 + q, 156 + y + s_ * 8)], fill=rgba((92, 102, 122))); d.line([(112 + q, 150 + y + s_ * 8), (182, 62 + s_ * 7)], fill=rgba((230, 236, 246)))
    eclairer(im, [(92, 160, 150, (255, 246, 226), 1.05)], (.30, .34, .48))
    return im


def paste_(img, src, dx, dy):
    lay = new(W, H); lay.paste(src, (int(round(dx)), int(round(dy)))); img.alpha_composite(lay)


# ============================================================ S3 : l'immeuble en coupe, l'oreiller, l'encéphalogramme, les remèdes
@lru_cache(None)
def _immeuble():
    im = dither_grad(W, H, [(0, (10, 14, 44)), (.6, (40, 46, 102)), (1, (92, 74, 120))], 14); d = DR(im); r = rng(4)
    b = bruit(W, H, 40, 5, 4, 2.6)
    for i in range(70):
        x, y = r.randrange(W), r.randrange(170); d.point((x, y), fill=rgba((206, 216, 255)))
    for i in range(12):                                                            # la ville au loin
        x = i * 16 - 4; h = r.randint(40, 96); d.rectangle([x, 250 - h, x + 15, 250], fill=rgba((26, 28, 62))); d.line([x, 250 - h, x + 15, 250 - h], fill=rgba((60, 66, 116)))
        for wy in range(254 - h, 246, 7):
            for wx in range(x + 3, x + 13, 4):
                if r.random() < .3:
                    d.rectangle([wx, wy, wx + 1, wy + 2], fill=rgba((255, 200, 120)))
    im.paste(sol('beton', 58, (58, 62, 88), 5), (0, 262)); d.rectangle([0, 256, W, 263], fill=rgba((86, 90, 112))); d.line([0, 256, W, 256], fill=rgba((140, 146, 170)))
    im.alpha_composite(matiere('brique', 50, 106, (112, 72, 78), 6, taille=5), (-8 + 8, 150)); d.rectangle([0, 144, 54, 151], fill=rgba((70, 60, 82))); d.line([0, 144, 54, 144], fill=rgba((150, 140, 166)))                 # le toit d'en face
    for y in (166, 196, 226):
        d.rectangle([12, y, 24, y + 16], fill=rgba((24, 24, 48))); d.rectangle([32, y, 44, y + 16], fill=rgba((24, 24, 48))); d.line([12, y, 24, y], fill=rgba((150, 120, 120)))
    d.rectangle([96, 58, 180, 258], fill=rgba((40, 32, 48)))                                                                                                                      # l'immeuble ouvert
    im.alpha_composite(matiere('brique', 8, 200, (150, 84, 76), 3, taille=5), (92, 58)); d.rectangle([90, 50, 180, 59], fill=rgba((92, 80, 98))); d.line([90, 50, 180, 50], fill=rgba((170, 160, 184)))
    for k, (y, c) in enumerate(((62, (84, 96, 142)), (128, (116, 92, 116)), (194, (92, 112, 108)))):
        im.alpha_composite(matiere('papier' if k != 1 else 'platre', 78, 60, c, k + 2, taille=10), (102, y)); im.alpha_composite(matiere('bois', 78, 6, (110, 78, 66), k, taille=6), (102, y + 58)); d.line([102, y + 58, 180, y + 58], fill=rgba((178, 136, 108))); ombrer(im, (102, y, 180, y + 58), 'haut', .4, 20)
    d.rectangle([108, 160, 176, 164], fill=rgba((90, 60, 58))); d.rectangle([110, 164, 113, 186], fill=rgba((90, 60, 58))); d.rectangle([171, 156, 175, 186], fill=rgba((90, 60, 58)))                                                      # le lit (étage du milieu)
    d.rounded_rectangle([112, 168, 174, 182], 3, fill=rgba((206, 210, 226))); d.rounded_rectangle([110, 172, 158, 184], 4, fill=rgba((74, 92, 150))); d.line([112, 172, 156, 172], fill=rgba((120, 140, 196))); d.rounded_rectangle([156, 161, 173, 170], 3, fill=rgba((240, 242, 250)))
    d.rectangle([116, 134, 134, 152], fill=rgba((40, 34, 52))); d.rectangle([118, 136, 132, 150], fill=rgba((200, 180, 150))); d.polygon([(118, 150), (124, 141), (128, 146), (132, 142), (132, 150)], fill=rgba((90, 120, 110)))
    d.rectangle([112, 88, 134, 120], fill=rgba((66, 46, 56))); d.rectangle([115, 91, 131, 103], fill=rgba((52, 36, 46))); d.rectangle([140, 104, 174, 120], fill=rgba((120, 60, 74))); d.rounded_rectangle([138, 96, 176, 108], 3, fill=rgba((146, 76, 88)))       # au-dessus
    d.rectangle([110, 226, 172, 252], fill=rgba((160, 164, 176))); d.rectangle([110, 224, 172, 228], fill=rgba((214, 216, 224))); d.rectangle([148, 206, 168, 224], fill=rgba((206, 210, 220))); d.rectangle([116, 216, 126, 224], fill=rgba((206, 70, 76)))                    # cuisine
    return im


@lru_cache(None)
def _dormeur(ouvert):
    v = face.visage(scale=8, w=40, h=34, ox=17, oy=18, yaw=.3, paupieres=1.15 if ouvert else 0.0, bouche=.5 if ouvert else 0, lumiere=(0, .6, .8), ambiance=.5, force=.7, carrure=.6, **LUI)
    return v.rotate(-78, expand=True, resample=Image.NEAREST)


def coupe(t, R, ouvert=False):
    """L'immeuble en coupe, la nuit. À l'intérieur du rayon R autour du toit d'en face, on voit en infrarouge."""
    im = _immeuble().copy(); d = DR(im)
    d.ellipse([160, 156, 171, 167], fill=rgba(P['skin'])); d.pieslice([160, 155, 172, 167], 250, 60, fill=rgba((84, 56, 40))); d.line([163, 161, 164, 161], fill=rgba((255, 255, 255) if ouvert else (90, 50, 50)))
    if ouvert:
        d.rectangle([162, 159, 164, 161], fill=rgba((255, 255, 255))); d.point((163, 160), fill=rgba(BLACK))
    L = [(140, 172, 58, LUNE, .85), (140, 236, 44, AMBER, .9), (28, 150, 80, LUNE, .4)]
    nuit = im.copy(); eclairer(nuit, L, (.44, .48, .66))
    if R > 2:
        ch = ir(im, .74); poser(ch, 34, 146, 'accroupi', .62, halo=.8, gueule_=1.0)
        cx, cy = 34, 110; yy, xx = np.mgrid[0:H, 0:W]; q = np.hypot(xx - cx, yy - cy)
        m = Image.fromarray(((q < R) * 255).astype(np.uint8)); nuit.paste(ch, (0, 0), m); d = DR(nuit)
        for i, (w, a, dr) in enumerate(((5, 70, 0), (2, 255, 0), (1, 170, -9), (1, 120, -19), (1, 70, -30), (1, 40, -42))):
            rr = R + dr
            if rr > 3:
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=rgba(IRL if i == 1 else IR, a), width=w)
    return nuit


@lru_cache(None)
def _oreiller():
    """Le fond du gros plan : l'oreiller, vu de dessus."""
    im = new(W, H); v = .62 + (bruit(W, H, 60, 5, 3) - .5) * .5
    yy, xx = np.mgrid[0:H, 0:W]
    for (x, y, a) in ((20, 60, .5), (160, 50, 2.5), (10, 240, -.6), (170, 250, 3.6), (90, 20, 1.5)):
        q = (xx - x) * math.sin(a) - (yy - y) * math.cos(a); v += np.where(np.hypot(xx - x, yy - y) < 90, .10 * np.sin(q * .22) * np.exp(-np.abs(q) / 40), 0)
    im = en_couleurs(np.clip(v, 0, .99).astype(np.float32), (142, 156, 206), 9, eclat=.6)
    return im


def lettres_z(img, t, brise, x=126, y=120):
    """Les « Z » du dormeur ; brise = secondes depuis que l'onde les a cassés."""
    d = DR(img)
    for i in range(4):
        u = ((t * .30) + i / 4) % 1.0; s = 1 + (u > .3) + (u > .65); xx, yy = x + 34 * u + math.sin(u * 7 + i) * 5, y - 74 * u
        z = text_img("Z", (214, 230, 255), shadow=(30, 34, 74), scale=s)
        if brise < 0:
            a = np.array(z); a[:, :, 3] = (a[:, :, 3] * math.sin(u * math.pi)).astype(np.uint8); z = Image.fromarray(a)
            if xx + z.width < W:
                paste(img, z, xx, yy)
        elif brise < .9:
            r = rng(i)
            for _ in range(14):
                a, v = r.uniform(0, math.tau), r.uniform(10, 70); px, py = xx + 6 + math.cos(a) * v * brise, yy + 8 + math.sin(a) * v * brise + 90 * brise ** 2; d.rectangle([px, py, px + 1, py + 1], fill=rgba((255, 214, 206), int(255 * (1 - brise / .9))))


def eeg(t, tt, cut):
    """L'encéphalogramme : de grandes vagues lentes, puis, à l'instant cut, plus aucun sommeil."""
    im = matiere('metal', W, H, (86, 98, 104), 14, taille=60); d = DR(im)
    d.rectangle([8, 48, 172, 274], fill=rgba((24, 28, 38))); d.rectangle([12, 52, 150, 270], fill=rgba((238, 228, 204)))
    v = 46.0; o = tt * v
    for i in range(-1, 16):
        x = 12 + (i * 12 - o) % 144
        if x < 150:
            d.line([x, 52, x, 270], fill=rgba((222, 190, 176)))
    for y in range(58, 270, 12):
        d.line([12, y, 150, y], fill=rgba((230, 204, 186)))
    for k in range(4):
        y0 = 84 + k * 52; pts = []
        for x in range(12, 142):
            T = tt - (141 - x) / v; s = T - cut
            if s < 0:
                y = 15 * math.sin(T * 5.2 + k * .8) + 5 * math.sin(T * 11 + k * 2)
            else:
                h = math.sin(x * 12.9 + int(T * 60) * 78.2 + k * 7) * 43758.5; y = ((h % 1) - .5) * (44 * math.exp(-s * 4) + 9)
            pts.append((x, y0 + y))
        d.line(pts, fill=rgba((52, 44, 100) if tt < cut else (176, 34, 54)))
        yp = pts[-1][1]; d.polygon([(141, yp), (168, y0 - 5), (168, y0 + 3)], fill=rgba((150, 160, 180))); d.line([(141, yp), (168, y0 - 5)], fill=rgba((236, 240, 248)))
    d.rectangle([152, 52, 172, 270], fill=rgba((70, 80, 96))); d.line([152, 52, 152, 270], fill=rgba((170, 182, 200)))
    for k in range(4):
        on = tt > cut; d.ellipse([157, 80 + k * 52, 167, 90 + k * 52], fill=rgba((255, 70, 70) if on and int(t * 8) % 2 else (90, 220, 190) if not on else (90, 30, 40)))
    eclairer(im, [(80, 150, 160, (255, 236, 206), 1.0), (162, 160, 90, (255, 80, 80), .5 if tt > cut else 0)], (.34, .36, .50))
    return im


@lru_cache(None)
def _remedes():
    """La table de nuit de l'hôpital : tout ce qui n'a pas marché."""
    im = new(W, H); im.paste(matiere('carrelage', W, 190, (112, 142, 146), 5, taille=16), (0, 0)); im.paste(sol('bois', 134, (150, 108, 84), 3, taille=22), (0, 186)); ombrer(im, (0, 0, W, 186), 'haut', .55, 80); d = DR(im)
    d.rectangle([0, 184, W, 188], fill=rgba((84, 58, 56)))
    o = new(W, H); g = DR(o)
    def flacon(x, y, w, h, c, bouch):
        g.rounded_rectangle([x, y - h, x + w, y], 3, fill=rgba(c)); g.rectangle([x + 2, y - h + 3, x + 4, y - 4], fill=rgba(mix(c, (255, 255, 255), .5))); g.rectangle([x + w - 4, y - h + 2, x + w - 1, y - 2], fill=rgba(mix(c, (20, 16, 40), .4)))
        g.rectangle([x + 2, y - h - 7, x + w - 2, y - h], fill=rgba(bouch)); g.rectangle([x + 2, y - h * .72, x + w - 2, y - h * .28], fill=rgba((244, 240, 230))); g.line([x + 5, y - h * .5, x + w - 6, y - h * .5], fill=rgba((120, 120, 140))); g.line([x + 5, y - h * .6, x + w - 9, y - h * .6], fill=rgba((206, 60, 70)))
    flacon(14, 214, 26, 44, (214, 128, 52), (240, 240, 244)); flacon(44, 206, 20, 34, (86, 140, 190), (60, 70, 100)); flacon(68, 216, 24, 38, (214, 128, 52), (240, 240, 244)); flacon(134, 210, 30, 52, (110, 160, 120), (50, 60, 70))
    g.rounded_rectangle([98, 194, 126, 222], 5, fill=rgba((236, 238, 244))); g.arc([120, 198, 134, 214], 270, 90, fill=rgba((206, 212, 226)), width=3); g.ellipse([99, 191, 125, 199], fill=rgba((150, 100, 60))); g.line([102, 204, 102, 216], fill=rgba((255, 255, 255)))                                         # tisane
    r = rng(8)
    g.polygon([(16, 236), (160, 228), (168, 300), (20, 308)], fill=rgba((238, 234, 222))); g.line([(16, 236), (160, 228)], fill=rgba((255, 255, 250)))                            # la feuille de suivi
    for i in range(7):
        y = 244 + i * 8; g.line([(26, y), (26 + r.randint(80, 122), y - 6)], fill=rgba((170, 172, 190)))
    for x, y, c in ((148, 232, (240, 130, 130)), (160, 240, (250, 250, 252)), (152, 246, (130, 180, 240)), (6, 226, (250, 250, 252)), (4, 240, (240, 130, 130))):                    # comprimés renversés
        g.rounded_rectangle([x, y, x + 8, y + 4], 2, fill=rgba(c)); g.line([x + 4, y, x + 4, y + 4], fill=rgba((160, 160, 180)))
    im.alpha_composite(outline(o))
    return im


def remedes(t, k):
    im = _remedes().copy(); fx.smoke(im, t, 112, 190, 9, (226, 236, 246))
    if k > 0:
        st = text_img("ÉCHEC", (206, 30, 42), scale=3); b = new(st.width + 18, st.height + 14); bd = ImageDraw.Draw(b); bd.rectangle([0, 0, b.width - 1, b.height - 1], outline=rgba((206, 30, 42)), width=4); b.alpha_composite(st, (10, 3))
        n = lerp(2.0, 1.0, ease_out(k)); b = b.resize((int(b.width * n), int(b.height * n)), Image.NEAREST).rotate(-8, expand=True, resample=Image.NEAREST)
        lay = new(W, H); lay.paste(b, (92 - b.width // 2, 268 - b.height // 2)); im.alpha_composite(lay)
    eclairer(im, [(96, 176, 150, (255, 240, 214), 1.0)], (.34, .40, .52))
    return im


def cernes(img, k=1.0, col=(110, 58, 96), loin=True):
    """Des poches sous les yeux : deux croissants plats, comme le reste du dessin."""
    lay = new(W, H); d = ImageDraw.Draw(lay)
    for ex, ey in (img.yeux if loin else img.yeux[:1]):
        d.arc([ex - 13, ey - 6, ex + 13, ey + 17], 25, 155, fill=rgba(col, int(190 * k)), width=2); d.arc([ex - 10, ey - 2, ex + 10, ey + 21], 40, 140, fill=rgba(col, int(130 * k)), width=2)
    img.alpha_composite(lay); return img


# ============================================================ S4 : le dernier métro, la laverie
@lru_cache(None)
def _metro():
    """Une rame vue de face ; les vitres sont transparentes."""
    im = new(W, H); im.paste(matiere('metal', W, 258, (150, 152, 140), 4, taille=60), (0, 0)); im.paste(sol('beton', 66, (84, 78, 92), 6), (0, 254)); d = DR(im)
    im.paste(matiere('metal', W, 40, (196, 198, 190), 6, taille=45), (0, 0)); d.rectangle([0, 38, W, 42], fill=rgba((70, 74, 84)))
    d.rectangle([8, 26, W - 8, 34], fill=rgba((250, 250, 236))); d.rectangle([8, 25, W - 8, 26], fill=rgba((90, 94, 104)))
    d.rectangle([14, 50, 166, 66], fill=rgba((236, 232, 220))); d.line([22, 60, 158, 60], fill=rgba((206, 60, 74)), width=2)                                   # le plan de la ligne
    for i in range(9):
        d.ellipse([20 + i * 17, 57, 26 + i * 17, 63], fill=rgba((255, 255, 255)), outline=rgba((40, 40, 60)))
    for x in (6, 66, 126):
        d.rounded_rectangle([x, 82, x + 52, 158], 5, fill=rgba((56, 60, 72))); d.rounded_rectangle([x + 1, 83, x + 51, 156], 5, outline=rgba((206, 208, 200)))
    a = np.array(im)
    for x in (6, 66, 126):
        a[88:152, x + 6:min(W, x + 47)] = 0
    im = Image.fromarray(a); d = DR(im)
    for i in range(5):                                                             # banquette
        x = 4 + i * 35
        d.rounded_rectangle([x, 172, x + 33, 214], 5, fill=rgba((52, 96, 128))); d.rectangle([x + 4, 176, x + 29, 208], fill=rgba((70, 124, 156))); d.line([x + 4, 175, x + 28, 175], fill=rgba((130, 184, 206)))
        for q in range(4):
            d.rectangle([x + 7 + q * 6, 182 + (q % 2) * 8, x + 9 + q * 6, 185 + (q % 2) * 8], fill=rgba((226, 150, 70)))
        d.rounded_rectangle([x, 212, x + 33, 226], 4, fill=rgba((62, 110, 142))); d.line([x + 3, 212, x + 30, 212], fill=rgba((140, 196, 216)))
    d.rectangle([0, 226, W, 254], fill=rgba((54, 58, 74))); d.line([0, 254, W, 254], fill=rgba((30, 32, 44)))
    for x in range(8, W, 12):
        d.rectangle([x, 234, x + 7, 246], fill=rgba((36, 38, 52)))
    salir(im, (84, 84, 80), .64, 9, 18, (0, 160, W, 254), .4)
    return im


@lru_cache(None)
def _assis(ferme=False, tourne=0):
    """La victime, assise de face : buste de face.py, jambes et chaussures à plat. Pieds en bas."""
    im = new(56, 106); d = ImageDraw.Draw(im); J, JD, JL = (74, 84, 124), (48, 54, 90), (112, 124, 168)
    for s in (-1, 1):
        x = 27 + s * 8
        d.polygon([(27, 58), (x + s * 7, 58), (x + s * 7, 74), (x - s * 5, 76)], fill=rgba(J)); d.rectangle([x - 5, 72, x + 5, 96], fill=rgba(J)); d.rectangle([x + 2, 74, x + 5, 96], fill=rgba(JD)); d.line([x - 4, 74, x - 4, 95], fill=rgba(JL))
        d.rounded_rectangle([x - 6 - (s < 0), 95, x + 6 + (s > 0), 103], 3, fill=rgba((226, 226, 232))); d.rectangle([x - 6, 101, x + 6, 103], fill=rgba((206, 70, 74)))
    v = face.visage(scale=11, w=56, h=62, ox=27, oy=19, yaw=[0.0, .6, -.6][tourne], pitch=-.05, paupieres=0 if ferme else .55, sourire=-.5, peine=.5, lumiere=(.1, .8, .6), ambiance=.42, force=.65, carrure=.72, **LUI)
    im.alpha_composite(v); d = ImageDraw.Draw(im)
    for s in (-1, 1):
        d.line([(27 + s * 17, 46), (27 + s * 13, 62), (27 + s * 5, 66)], fill=rgba((156, 108, 48)), width=5); d.rounded_rectangle([27 + s * 5 - 3, 63, 27 + s * 5 + 3, 69], 2, fill=rgba(P['skin']))
    return outline(im)


def metro(t, noir=False, lum=1.0, betes=(), tourne=0, ferme=False, yeux=0.0, dx=0):
    """La rame. noir = coupure : on passe en infrarouge, et betes apparaissent."""
    im = new(W, H, rgba((14, 14, 28))); d = DR(im)
    for i in range(5):                                                             # le tunnel qui file
        x = (i * 90 - t * 520) % 450 - 90; d.rectangle([x, 92, x + 26, 150], fill=rgba((44, 42, 66))); d.rectangle([x + 40, 100, x + 58, 104], fill=rgba((255, 208, 130)))
    d.line([0, 126, W, 126], fill=rgba((80, 70, 90)), width=2); d.line([0, 138, W, 138], fill=rgba((60, 54, 78)))
    im.alpha_composite(_metro()); b = round(math.sin(t * 9) * .7)
    for i in range(4):                                                             # poignées qui se balancent
        x = 24 + i * 44; a = math.sin(t * 2.6 + i * .3) * 7; d.line([x, 42, x + a, 70], fill=rgba((60, 62, 74)), width=2); d.ellipse([x + a - 6, 69, x + a + 6, 82], outline=rgba((240, 232, 210)), width=2)
    im2 = _assis(ferme, tourne); ground_shadow(im, 62, 264, 34); paste(im, im2, 62 - 27 + dx, 264 - 103 + b)
    d.rectangle([116, 42, 120, 292], fill=rgba((206, 190, 120))); d.line([117, 42, 117, 292], fill=rgba((255, 246, 200))); d.line([120, 42, 120, 292], fill=rgba((120, 104, 70)))
    if noir:
        im = ir(im, .52)
        for (x, y, pose, s, kw) in betes:
            poser(im, x, y + b, pose, s, **kw)
        return im
    eclairer(im, [(90, 34, 200, (236, 246, 220), 1.0 * lum), (90, 268, 90, (226, 240, 220), .5 * lum, .4), (62, 200, 80, (255, 240, 214), .55 * lum)], (.32, .36, .48)); poussieres(im, t, 3, 14)
    return im


@lru_cache(None)
def _vitre():
    im = dither_grad(W, H, [(0, (30, 44, 66)), (.5, (62, 84, 104)), (1, (36, 50, 74))], 12); v = bruit(W, H, 30, 12, 4)
    im.alpha_composite(en_couleurs(np.clip(.45 + (v - .5) * .6, 0, .99).astype(np.float32), (96, 122, 140), 8, eclat=.3)); d = DR(im); r = rng(2)
    for i in range(26):                                                            # gouttes de buée
        x, y = r.randrange(W), r.randrange(H - 60); L = r.randint(6, 40); d.line([x, y, x, y + L], fill=(28, 40, 62, 150)); d.ellipse([x - 1, y + L, x + 1, y + L + 3], fill=rgba((190, 214, 226)))
    d.rectangle([0, 0, W, 16], fill=rgba((70, 74, 86))); d.line([0, 16, W, 16], fill=rgba((196, 200, 206))); d.rectangle([0, 17, W, 21], fill=rgba((24, 26, 36)))
    return im


def vitre(t, k):
    """La vitre embuée de la rame ; k 0..5 = les griffures qui apparaissent toutes seules."""
    im = _vitre().copy(); d = DR(im); x = (t * 460) % 380 - 120; d.polygon([(x, 24), (x + 50, 24), (x + 26, H), (x - 24, H)], fill=(255, 214, 140, 60))
    for i in range(5):
        u = clamp(k - i * .55)
        if u > 0:
            x0, y0 = 108 + i * 13, 40 + abs(i - 2) * 9; pts = [(x0 + 26 * q + 4 * math.sin(q * 5 + i), y0 + 140 * q) for q in np.linspace(0, u, 14)]
            d.line([(a + 2, b) for a, b in pts], fill=rgba((20, 24, 40)), width=4); d.line(pts, fill=rgba((230, 244, 250)), width=2)
            X, Y = pts[-1]
            if u < 1:
                for j in range(4):
                    d.point((X + math.sin(t * 60 + j) * 5, Y + 3 + j * 2), fill=rgba((255, 255, 255)))
    return im


HUBLOTS = [(x, y) for y in (92, 172) for x in (32, 90, 148)]


@lru_cache(None)
def _laverie():
    im = new(W, H); im.paste(matiere('carrelage', W, 240, (112, 160, 160), 7, taille=11), (0, 0)); im.paste(sol('carrelage', 84, (150, 132, 142), 5), (0, 236)); d = DR(im); ombrer(im, (0, 0, W, 236), 'haut', .5, 50)
    for (x, y) in HUBLOTS:
        d.rectangle([x - 28, y - 40, x + 27, y + 38], fill=rgba((40, 44, 58))); im.alpha_composite(matiere('metal', 53, 76, (196, 204, 212), x + y, taille=80), (x - 27, y - 39)); d.line([x - 27, y - 39, x + 25, y - 39], fill=rgba((246, 250, 252)))
        d.rectangle([x - 24, y - 36, x + 22, y - 26], fill=rgba((62, 70, 92))); d.rectangle([x - 21, y - 34, x - 8, y - 29], fill=rgba((120, 226, 190))); d.ellipse([x + 11, y - 35, x + 19, y - 27], fill=rgba((226, 230, 236)))
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=rgba((116, 126, 144))); d.arc([x - 22, y - 22, x + 22, y + 22], 180, 300, fill=rgba((240, 246, 250)), width=2); d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=rgba((24, 34, 56)))
    d.rectangle([0, 212, W, 238], fill=rgba((82, 100, 112))); d.line([0, 212, W, 212], fill=rgba((170, 190, 198)))
    d.rounded_rectangle([34, 14, 146, 38], 4, fill=rgba((30, 26, 44))); ti = text_img("LAVERIE 24H", (255, 120, 190), shadow=(90, 20, 70)); im.alpha_composite(ti, ((W - ti.width) // 2, 19))
    return im


def laverie(t, yeux=0.0, lum=1.0, regard=(0, 0)):
    """Six machines qui tournent ; yeux 0..1 : les hublots deviennent des yeux."""
    im = _laverie().copy(); d = DR(im)
    for i, (x, y) in enumerate(HUBLOTS):
        k = ease(clamp(yeux * 2.2 - i * .20))
        if k < .5:
            r = rng(i)
            for j, c in enumerate(((206, 80, 90), (86, 130, 200), (236, 196, 96), (230, 232, 240))):
                a = t * 5.5 + j * 1.57 + i; q = 8 + 2 * math.sin(t * 3 + j); d.ellipse([x + math.cos(a) * q - 5, y + math.sin(a) * q - 4, x + math.cos(a) * q + 5, y + math.sin(a) * q + 4], fill=rgba(c))
            d.arc([x - 14, y - 14, x + 14, y + 14], 200, 260, fill=rgba((220, 236, 246)), width=2)
        if k > 0:
            h = 17 * min(1, k * 1.2); m = new(W, H); g = ImageDraw.Draw(m); g.ellipse([x - 17, y - 17, x + 17, y + 17], fill=rgba((150, 84, 92)))
            g.ellipse([x - 17, y - h, x + 17, y + h], fill=rgba((240, 236, 226))); rx, ry = x + regard[0] * 6, y + regard[1] * 6
            if k > .3:
                for a in range(0, 360, 40):
                    g.line([x + math.cos(a) * 16, y + math.sin(a) * h * .9, rx + math.cos(a) * 9, ry + math.sin(a) * 8], fill=rgba((206, 70, 76)))
                g.ellipse([rx - 8, ry - 8, rx + 8, ry + 8], fill=rgba((90, 150, 120))); g.ellipse([rx - 8, ry - 8, rx + 8, ry + 8], outline=rgba((40, 70, 70))); g.ellipse([rx - 3, ry - 5, rx + 3, ry + 5], fill=rgba(BLACK)); g.rectangle([rx - 4, ry - 5, rx - 2, ry - 3], fill=rgba((255, 255, 255)))
            _coller(im, m, _masque(lambda q: q.ellipse([x - 17, y - 17, x + 17, y + 17], fill=255)))
    reflet(im, 238, .36)
    eclairer(im, [(90, 26, 170, (255, 170, 220), .85 * lum), (90, 130, 150, (190, 240, 240), .60 * lum), (90, 270, 100, (255, 180, 220), .4 * lum, .4)], (.26, .30, .44))
    return im


@lru_cache(None)
def _au_sol():
    """Au ras du carrelage : une chaussure, un panier renversé. Personne d'autre."""
    im = new(W, H); im.paste(matiere('metal', W, 150, (176, 186, 196), 9, taille=60), (0, 0)); im.paste(sol('carrelage', 176, (156, 138, 150), 5, recul=.8), (0, 144)); d = DR(im)
    d.rectangle([0, 128, W, 146], fill=rgba((52, 58, 76))); d.line([0, 128, W, 128], fill=rgba((206, 214, 222))); ombrer(im, (0, 0, W, 128), 'haut', .6, 90)
    for x in (30, 150):
        d.ellipse([x - 46, -30, x + 46, 62], fill=rgba((110, 120, 140))); d.ellipse([x - 38, -22, x + 38, 54], fill=rgba((26, 36, 58))); d.arc([x - 46, -30, x + 46, 62], 20, 120, fill=rgba((226, 234, 240)), width=2)
    o = new(W, H); g = DR(o)
    g.polygon([(108, 176), (164, 160), (176, 206), (124, 224)], fill=rgba((214, 120, 74))); g.ellipse([98, 174, 134, 226], fill=rgba((120, 62, 50))); g.ellipse([102, 179, 130, 221], fill=rgba((66, 36, 40)))
    for i in range(4):
        g.line([(122 + i * 13, 174 - i * 4), (134 + i * 12, 218 - i * 4)], fill=rgba((160, 80, 56)))
    g.polygon([(66, 214), (96, 198), (124, 206), (112, 222), (80, 230)], fill=rgba((106, 142, 206))); g.polygon([(84, 226), (104, 214), (122, 224), (100, 236)], fill=rgba((236, 236, 242)))
    g.polygon([(20, 252), (30, 238), (44, 238), (54, 250), (74, 254), (78, 264), (20, 264)], fill=rgba((230, 230, 236))); g.rectangle([20, 263, 78, 268], fill=rgba((206, 70, 74))); g.polygon([(30, 239), (44, 238), (42, 246), (32, 246)], fill=rgba((60, 60, 84)))
    for q in ((46, 246, 54, 243), (51, 250, 59, 247), (57, 253, 64, 250)):
        g.line(q, fill=rgba((206, 70, 74)), width=2)
    im.alpha_composite(outline(o)); return im


# ============================================================ S5 et S6 : le paravent de plomb
@lru_cache(None)
def _paravent(haut=88):
    """Un paravent de radiologie : plaque de plomb, petit hublot de verre plombé, roulettes. Vu presque de profil."""
    im = new(34, haut + 8); d = ImageDraw.Draw(im)
    im.alpha_composite(matiere('metal', 24, haut - 4, PLOMB, 6, taille=40), (5, 2)); d.rectangle([5, 2, 8, haut - 3], fill=rgba((176, 186, 204))); d.rectangle([26, 2, 28, haut - 3], fill=rgba((58, 64, 82)))
    d.rectangle([10, 14, 24, 30], fill=rgba((40, 46, 62))); d.rectangle([12, 16, 22, 28], fill=rgba((150, 206, 190))); d.line([13, 26, 19, 17], fill=rgba((226, 250, 240)))
    d.rectangle([11, 40, 23, 51], fill=rgba((236, 190, 56))); d.rectangle([12, 41, 22, 50], outline=rgba((40, 36, 48))); d.point([(17, 44), (16, 46), (18, 46), (17, 48)], fill=rgba((40, 36, 48)))
    d.rectangle([2, haut - 3, 31, haut], fill=rgba((70, 76, 96)))
    for x in (6, 27):
        d.ellipse([x - 3, haut, x + 3, haut + 6], fill=rgba((34, 34, 46))); d.point((x, haut + 3), fill=rgba((206, 214, 226)))
    return outline(im)


@lru_cache(None)
def _acier():
    """La cellule vue de côté : panneaux, rivets, une rampe de néon."""
    im = new(W, H); im.paste(matiere('metal', W, 250, (112, 124, 142), 19, taille=45, n=9), (0, 0)); im.paste(sol('metal', 74, (98, 108, 124), 8, taille=40), (0, 246)); d = DR(im); ombrer(im, (0, 0, W, 246), 'haut', .55, 70)
    for y in (96, 176):
        d.line([0, y, W, y], fill=rgba((44, 50, 68)), width=2); d.line([0, y + 2, W, y + 2], fill=rgba((170, 182, 200)))
    r = rng(5)
    for gx, gy, n in ((30, 130, 5), (128, 116, 5), (92, 196, 5), (150, 206, 4)):
        for i in range(n):
            L = r.uniform(18, 30); x = gx + i * 4; d.line([x, gy, x + 7, gy + L], fill=rgba((42, 46, 62))); d.line([x + 1, gy, x + 8, gy + L], fill=rgba((196, 206, 220)))
    d.rectangle([20, 42, 160, 52], fill=rgba((46, 50, 66))); d.rectangle([24, 45, 156, 49], fill=rgba((236, 248, 255))); d.rectangle([0, 240, W, 247], fill=rgba((62, 70, 88))); d.line([0, 240, W, 240], fill=rgba((160, 172, 190)))
    salir(im, (80, 90, 104), .62, 4, 22, (0, 60, W, 246), .5)
    return im


def salle(t, x=20, phase=None, lum=1.0, px=None, infra=False, betes=(), fmt=1, chat=False, porte_=0.0, **kw):
    """Le docteur et son paravent, dans la cellule vue de côté. betes : seulement si infra."""
    im = _acier().copy(); d = DR(im); px = x + 34 if px is None else px
    if porte_ > 0:
        d.rectangle([0, 96, 14, 246], fill=rgba((255, 240, 206)))
    kw = {'front': 'point', **kw}
    spr, _ = doctor(phase=phase, **({} if infra else {'rim': (COLD, 'droite')}), **kw); ground_shadow(im, x + 18, 272, 22); paste(im, spr, x, 272 - 64)
    p = _paravent(); ground_shadow(im, px + 17, 274, 34); paste(im, p, px, 274 - p.height + 2)
    if infra:
        eclairer(im, [(90, 170, 190, (255, 255, 255), .4)], (.52, .52, .52)); im = ir(im, .66)
        for (bx, by, pose, s, q) in betes:
            poser(im, bx, by, pose, s, **q)
        return im
    reflet(im, 248, .34); eclairer(im, [(90, 50, 190, COLD, .95 * lum), (90, 268, 110, COLD, .5 * lum, .4), (x + 26, 226, 74, (226, 238, 255), .62 * lum)] + ([(4, 170, 110, AMBER, .9 * porte_)] if porte_ else []), (.28, .33, .48)); poussieres(im, t, 9, 18)
    return im


def onde_plomb(t, tt):
    """Gros plan : l'onde vient de droite, s'écrase sur la plaque de plomb, et rien ne passe."""
    im = matiere('metal', W, H, (96, 106, 126), 44, taille=62).copy(); d = DR(im)
    im.paste(ir(_acier(), .60).crop((0, 0, 104, H)), (76, 0))
    _coller(im, _acier(), _masque(lambda m: m.rectangle([0, 0, 58, H], fill=255)))
    for k in range(5):                                                              # les fronts d'onde
        u = (tt * .9 + k / 5) % 1.0; R = 20 + 190 * u; cx = 250
        for w, a in ((5, 60), (2, 230)):
            d.arc([cx - R, 150 - R * 1.25, cx + R, 150 + R * 1.25], 120, 240, fill=rgba(IRL if w == 2 else IR, a), width=w)
    im.paste(matiere('metal', 30, H, PLOMB, 6, taille=60), (50, 0)); d.rectangle([50, 0, 53, H], fill=rgba((186, 196, 214))); d.rectangle([77, 0, 80, H], fill=rgba((255, 170, 150))); d.line([50, 0, 50, H], fill=rgba(INK)); d.line([80, 0, 80, H], fill=rgba((255, 226, 200)))
    r = rng(int(t * 14))
    for _ in range(16):                                                             # éclats sur le plomb
        y = 150 + r.gauss(0, 54); L = r.uniform(3, 16); a = r.uniform(-.9, .9); d.line([81, y, 81 + math.cos(a) * L, y + math.sin(a) * L], fill=rgba(IRL))
    glow(im, 82, 150, 74, IR, .55 + .2 * math.sin(t * 18))
    b = new(50, 34); bd = ImageDraw.Draw(b); bd.rectangle([0, 0, 24, 30], fill=rgba((206, 214, 228))); bd.rectangle([0, 0, 24, 30], outline=rgba(INK)); b.alpha_composite(text_img("82", INK), (4, 0)); b.alpha_composite(text_img("PB", (176, 34, 54)), (4, 14)); paste(im, b, 53, 100)
    a = np.array(im); a[:, :50, :3] = (a[:, :50, :3] * .62).astype(np.uint8)
    im = Image.fromarray(a); d = DR(im); spr, _ = doctor(front='down', blink=auto_blink(t, 1.6)); paste(im, spr, 6, 262 - 64)
    return im


# ============================================================ S7 : la chambre du docteur, les moutons, les toits
@lru_cache(None)
def _nuit_doc():
    im = new(W, H); im.paste(matiere('papier', W, 236, (58, 92, 104), 9, taille=16), (0, 0)); im.paste(sol('bois', 90, (118, 82, 64), 6, taille=18), (0, 232)); ombrer(im, (0, 0, W, 236), 'haut', .6, 70); d = DR(im)
    im.alpha_composite(matiere('bois', W, 36, (104, 70, 58), 2, taille=12), (0, 198)); d.line([0, 197, W, 197], fill=rgba((170, 122, 94))); d.rectangle([0, 230, W, 234], fill=rgba((58, 40, 42)))
    d.rectangle([98, 62, 166, 150], fill=rgba((70, 48, 46))); d.rectangle([102, 66, 162, 146], fill=rgba((20, 30, 76)))                                                                               # fenêtre
    im.paste(dither_grad(60, 80, [(0, (16, 24, 70)), (1, (60, 84, 150))], 9), (102, 66)); r = rng(6)
    for _ in range(26):
        d.point((r.randint(103, 161), r.randint(67, 144)), fill=rgba((220, 230, 255)))
    d.ellipse([134, 76, 154, 96], fill=rgba((248, 242, 218))); d.ellipse([140, 82, 145, 87], fill=rgba((214, 206, 188))); d.ellipse([146, 88, 149, 91], fill=rgba((214, 206, 188)))
    d.rectangle([130, 66, 133, 146], fill=rgba((90, 62, 56))); d.rectangle([102, 104, 162, 107], fill=rgba((90, 62, 56))); d.rectangle([94, 148, 170, 153], fill=rgba((112, 78, 66))); d.line([94, 148, 170, 148], fill=rgba((176, 130, 104)))
    for x, y, w, h in ((14, 60, 34, 26), (54, 72, 30, 22), (18, 94, 26, 34)):                                                                                                              # diplômes
        d.rectangle([x, y, x + w, y + h], fill=rgba((176, 130, 70))); d.rectangle([x + 2, y + 2, x + w - 2, y + h - 2], fill=rgba((236, 228, 206)))
        for i in range(3):
            d.line([x + 6, y + 7 + i * 4, x + w - 6 - i * 3, y + 7 + i * 4], fill=rgba((120, 110, 120)))
        d.ellipse([x + w - 11, y + h - 10, x + w - 6, y + h - 5], fill=rgba(ROUGE))
    return im


@lru_cache(None)
def _lit_doc():
    o = new(W, H); g = DR(o)
    g.rounded_rectangle([4, 176, 14, 268], 3, fill=rgba((112, 72, 58))); g.line([6, 178, 6, 264], fill=rgba((176, 122, 94))); g.rounded_rectangle([128, 214, 138, 268], 3, fill=rgba((112, 72, 58))); g.line([130, 216, 130, 264], fill=rgba((176, 122, 94)))
    g.rectangle([12, 236, 130, 256], fill=rgba((214, 218, 232))); g.rectangle([12, 250, 130, 260], fill=rgba((110, 74, 62)))
    return outline(o)


def _couette(t):
    o = new(W, H); g = DR(o); b = round(math.sin(t * 1.9))
    g.polygon([(36, 226 + b), (52, 216 + b), (86, 214 + b), (120, 220), (130, 230), (130, 262), (30, 262), (30, 238)], fill=rgba((168, 62, 78))); g.polygon([(30, 254), (130, 254), (130, 262), (30, 262)], fill=rgba((112, 38, 60)))
    for x in range(36, 128, 16):
        for y in range(226, 256, 14):
            g.rectangle([x, y + b * (y < 236), x + 8, y + 7 + b * (y < 236)], fill=rgba((206, 104, 104) if (x // 16 + y // 14) % 2 else (142, 48, 70)))
    g.line([(36, 226 + b), (52, 216 + b), (86, 214 + b), (120, 220)], fill=rgba((240, 150, 142)))
    return outline(o)


@lru_cache(8)
def mouton(pas=0, regard=0):
    im = new(34, 28); d = ImageDraw.Draw(im); a = (0, 3)[pas % 2]
    for x, o in ((9, -a), (13, a), (20, -a), (24, a)):
        d.line([x, 18, x + o, 26], fill=rgba((52, 46, 62)), width=2)
    for x, y, r in ((8, 13, 6), (14, 10, 7), (20, 11, 7), (13, 16, 6), (20, 17, 5)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba((236, 240, 250)))
    for x, y in ((8, 17), (14, 20), (20, 19)):
        d.arc([x - 4, y - 5, x + 4, y + 2], 10, 170, fill=rgba((168, 178, 210)))
    d.arc([10, 4, 18, 12], 190, 300, fill=rgba((255, 255, 255)))
    d.ellipse([22, 7, 31, 17], fill=rgba((58, 50, 68))); d.line([22, 8, 20, 11], fill=rgba((58, 50, 68)), width=2); d.rectangle([26 + regard, 10, 27 + regard, 11], fill=rgba((255, 255, 255)))
    return outline(im)


def nuit_doc(t, heure="4:00", lampe=1.0, moutons=None, tasse=True, fige=False, blink=None, mouth='neutral'):
    """La chambre du docteur, à quatre heures. moutons = [(x, y, pas, regard)]."""
    im = _nuit_doc().copy(); im.alpha_composite(_lit_doc()); d = DR(im)
    g = new(W, H); q = DR(g); q.rounded_rectangle([14, 196, 34, 236], 6, fill=rgba((240, 242, 250))); q.line([17, 200, 17, 232], fill=rgba((255, 255, 255))); q.line([32, 200, 32, 232], fill=rgba((176, 184, 212))); im.alpha_composite(outline(g))
    spr, _ = doctor(front='coffee' if tasse else 'down', prop='coffee' if tasse else None, blink=auto_blink(t, 2.4) if blink is None else blink, mouth=mouth, rim=(AMBER, 'gauche') if lampe > .3 else (LUNE, 'droite')); paste(im, spr, 26, 176); im.alpha_composite(_couette(0 if fige else t))
    d.rectangle([146, 228, 176, 268], fill=rgba((70, 46, 46))); im.alpha_composite(matiere('bois', 28, 36, (122, 82, 64), 5, taille=12), (147, 230)); d.line([145, 228, 177, 228], fill=rgba((190, 140, 106)))
    d.rectangle([148, 215, 174, 228], fill=rgba((24, 22, 34))); d.line([148, 215, 174, 215], fill=rgba((110, 112, 132)))
    if lampe > .3:
        faisceau(im, 20, 150, math.pi / 2, 90, .7, AMBER, .28 * lampe, 8)
    d.polygon([(10, 150), (30, 150), (25, 136), (15, 136)], fill=rgba(mix((92, 70, 60), (255, 226, 150), lampe))); d.rectangle([4, 136, 6, 176], fill=rgba((120, 90, 60))); d.line([5, 136, 16, 136], fill=rgba((120, 90, 60)))
    L = [(20, 176, 100, AMBER, 1.0 * lampe), (130, 120, 130, LUNE, .75), (130, 272, 90, LUNE, .5, .4)]
    d.polygon([(100, 240), (156, 240), (176, 312), (76, 312)], fill=(150, 186, 255, 34))
    eclairer(im, L, (.28, .33, .52)); d = DR(im)
    if moutons is not None:                                                        # la barrière et les moutons, un peu transparents : un rêve qui refuse de venir
        lay = new(W, H); l = DR(lay)
        for y in (284, 294):
            l.rectangle([104, y, 136, y + 3], fill=rgba((206, 214, 240)))
        for x in (106, 118, 130):
            l.rectangle([x, 276, x + 4, 306], fill=rgba((206, 214, 240))); l.line([x + 4, 277, x + 4, 306], fill=rgba((130, 142, 190)))
        lay = outline(lay)
        for (x, y, pas, rg) in moutons:
            m = mouton(pas, rg); q = new(W, H); q.paste(m, (int(x), int(y))); lay.alpha_composite(q)
        a = np.array(lay); a[:, :, 3] = (a[:, :, 3] * .88).astype(np.uint8); im.alpha_composite(Image.fromarray(a)); glow(im, 120, 290, 60, LUNE, .22)
    if heure:
        ti = text_img(heure, (255, 74, 74)); im.alpha_composite(ti, (149 + (24 - ti.width) // 2, 214)); glow(im, 161, 222, 15, (255, 60, 60), .5)
    poussieres(im, t, 4, 12)
    return im


@lru_cache(None)
def _toits():
    im = dither_grad(W, H, [(0, (12, 16, 50)), (.6, (52, 62, 122)), (1, (130, 100, 140))], 14); d = DR(im); r = rng(31)
    for _ in range(80):
        d.point((r.randrange(W), r.randrange(150)), fill=rgba((214, 224, 255)))
    d.ellipse([118, 34, 150, 66], fill=rgba((250, 244, 222))); d.ellipse([126, 42, 133, 49], fill=rgba((216, 208, 192))); d.ellipse([137, 52, 143, 57], fill=rgba((216, 208, 192)))
    for lay, (y0, c, n) in enumerate((((150), (54, 60, 108), 8), (192, (42, 46, 88), 6), (244, (30, 32, 66), 4))):
        x = -10
        for i in range(n):
            w = W // n + 8; h = r.randint(-16, 14); y = y0 + h
            if lay == 2:
                im.alpha_composite(matiere('brique', w, H - y, (70, 58, 92), i, taille=7), (max(0, x), y)) if x < W else None
            else:
                d.rectangle([x, y, x + w, H], fill=rgba(c))
            d.rectangle([x - 1, y - 3, x + w, y], fill=rgba(mix(c, (255, 255, 255), .22)))
            for wy in range(y + 9, H - 6, 15):
                for wx in range(x + 7, x + w - 7, 11):
                    q = r.random(); d.rectangle([wx, wy, wx + 5, wy + 8], fill=rgba((255, 206, 122) if q < .16 else mix(c, (8, 8, 24), .5)))
            if r.random() < .7:
                d.rectangle([x + w // 2, y - 13, x + w // 2 + 6, y - 3], fill=rgba(mix(c, (255, 255, 255), .12)))
            x += w - 4
    return im


GUET = [(24, 146, 'accroupi', .16), (72, 158, 'debout', .17), (118, 142, 'accroupi', .16), (158, 150, 'debout', .16), (14, 196, 'debout', .28), (64, 186, 'accroupi', .30), (108, 200, 'marche1', .30), (152, 184, 'accroupi', .30), (36, 240, 'accroupi', .55), (96, 248, 'debout', .52), (146, 236, 'accroupi', .56)]


def toits(t, k):
    """La ville ; k 0..1 = le balayage infrarouge, de gauche à droite : ils sont sur tous les toits."""
    im = _toits().copy(); nuit = im.copy(); eclairer(nuit, [(134, 50, 130, LUNE, .7)], (.62, .66, .84)); brume(nuit, t, 150, 300, (130, 150, 210), .3)
    if k > 0:
        ch = ir(im, .62)
        for i, (x, y, p, s) in enumerate(GUET):
            poser(ch, x, y + 2, p, s, halo=.8, tete=(-1, 0, 1)[i % 3])
        X = int(W * k * 1.1); nuit.paste(ch.crop((0, 0, min(W, X), H)), (0, 0)); d = DR(nuit)
        if X < W:
            d.rectangle([X - 2, 0, X, H], fill=rgba(IRL)); d.rectangle([X - 8, 0, X - 3, H], fill=rgba(IR, 90))
    return nuit


# ============================================================ S1 LA CHAMBRE VIDE : le creux dans le lit, l'infrarouge, le docteur baisse sa caméra
class E1:
    dur, apres = 9.5, .4

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .1}; cam = None
        a, b, c, d = minutage(("regarde-la", -.15, 3.9), ("infrarouge", -.15, 4.9), ("ce soir", -.1, 6.1), ("rencontre", .1, 8.3), mini=1.0)
        if t < .42:                                                   # ACCROCHE : une image de trop
            once('z', 'static', t=0.0); once('z2', 'hit', t=.02)
            img = ir(chambre(t, 1, infra=True), .80); poser(img, 90, 274, 'accroupi', 1.5, gueule_=.6); img = shake(grain(img, t, 3), t, 2)
            return img, (1.25, 90, 200), layer, {'tension': .8, 'vignette': .5, 'choc': .5 * math.exp(-t * 6)}
        if t < a:                                                     # rien, à l'oeil nu
            once('sw', 'switch', t=.42)
            n = 1.0 if int(t * 9) % 13 else .35
            if n < 1:
                once(('nb', int(t)), 'buzz')
            img = chambre(t, 0, neon=n); poussieres(img, t, 3, 26, (255, 210, 214))
            titre(layer, t - .45, 32, IR, fin=a - .95)
            cam = (1 + .10 * ease(t / a), 90, 220)
        elif t < b:                                                   # la couverture s'enfonce toute seule
            tt = t - a; k = pal(ease((tt - .15) / .55), 5)
            img = crop2(chambre(t, k), 45, 160, 90, 160); once('creux', 'creak', t=a + .2); once('creux2', 'scurry', t=a + .55)
            cam = (1 + .14 * ease(tt / (b - a)), 90, 170); fxd['tension'] = .35
        elif t < c:                                                   # dans l'infrarouge, il est là
            tt = t - b; saut = tt > .72
            once('ir', 'crt', t=b); once('ir2', 'reveal', t=b + .02); once('ir3', 'static', t=b + .72); once('ir4', 'whisper', t=b + .8)
            img = ir(chambre(t, 1, infra=True), .80)
            poser(img, 90, 268 if not saut else 306, 'accroupi' if not saut else 'debout', 1.15 if not saut else 1.62, tete=0 if tt < .35 else (1 if not saut or tt < 1.0 else -1))
            img = grain(img, t, 3 if saut and tt < .9 else 1); viseur(layer, t)
            cam = (1 + .10 * tt, 90, 190); fxd.update(tension=.45, choc=math.exp(-tt * 6) * .7 + (math.exp(-(tt - .72) * 8) * .6 if saut else 0))
        elif t < d:                                                   # le docteur, éclairé par son petit écran
            tt = t - c; e = ir(chambre(t, 1, infra=True), .8); poser(e, 90, 268, 'accroupi', 1.15)
            img, cam = reaction(chambre(t, 1), tt, 'curieux', 'peur', t0=.65, light=VISEUR, shot='poitrine', yaw0=.45, yaw=.62, look0=(.02, -.34), look=(.14, -.02))
            camescope(img, e.crop((40, 190, 140, 266)), 26, 238 + round(math.sin(tt * 2.2))); once('zip', 'key', t=c + .2); once('br', 'breath', t=c + .4)
            fxd['tension'] = .25
        else:                                                         # il baisse la caméra : le lit est vide, et le creux disparaît
            tt = t - d; k = 1 - pal(ease((tt - .75) / .35), 4)
            if tt > 1.75:                                             # la porte s'ouvre toute seule
                q = tt - 1.75; img = chambre(t, 0); dr = DR(img); o = pal(ease(q / .9), 6) * 11
                dr.rectangle([152, 112, 180, 211], fill=rgba((5, 4, 10))); poly(dr, [(166 + o, 110), (180, 104), (180, 230), (166 + o, 212)], (44, 44, 66)); dr.line([(166 + o, 110), (166 + o, 212)], fill=rgba((120, 124, 168))); dr.ellipse([169 + o, 160, 173 + o, 164], fill=rgba((206, 176, 104)))
                once('porte', 'creak', t=d + 1.85); once('pas', 'step', 'wood', t=d + 2.1); once('pas2', 'step', 'wood', t=d + 2.5)
                return crop2(img, 120, 108, 60, 107), (1 + .10 * q, 110, 160), layer, {'vignette': .5, 'tension': .45}
            img = chambre(t, k); img = crop2(img, 56, 150, 90, 160)
            epaule(img, tt, 'gauche', nuance=.55)
            once('part', 'scurry', t=d + .8); once('part2', 'creak', t=d + 1.3); once('dr', 'drip', t=d + .3)
            caption(layer, "PLUS PERSONNE", d + .35, t, y=22, accent=IR); cam = (1 + .14 * ease(tt / 2.6), 124, 160); fxd['tension'] = .3
        return img, cam, layer, fxd


# ============================================================ S2 L'OBSERVATION : la viande qui disparaît, la radio, la griffe
def quatre(t, regard=False, extra=0.0):
    p = int(t * 2.2) % 2
    return [(46, 206, 'mur' if not regard else 'debout', .80, {}), (136, 212, 'accroupi', .86, {'tete': 0 if regard else 1 - 2 * p}),
            (92 if not regard else 88, 226, 'bond' if not regard else 'debout', .92, {'gueule_': .7 * (1 - p)}), (38 if not regard else 40, 268, 'marche%d' % (int(t * 6) % 4) if not regard else 'accroupi', 1.2, {})]


class E2:
    dur, apres = 11.0, .5

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .42, 'tension': .08}; cam = None
        a, b, c, d, e, f = minutage(("quatre", -.1, 2.4), ("invisibles", -.05, 3.6), ("trente kilos", -.1, 4.9), ("les griffes", -.1, 6.9), ("en combat", -.1, 8.1), ("alors", -.1, 9.4), mini=1.05)
        if t < a:                                                     # une cellule vide, un jambon qu'on mange
            n = min(3, int(max(0, t - .7) / .55)); x = lerp(-24, 26, min(1, t / 1.5))
            for i in range(3):
                once(('cr', i), 'paper', t=1.25 + i * .55); once(('cr2', i), 'clank', t=1.27 + i * .55)
            img = observation(t, n, x, (x / 26) % 1 if t < 1.5 else None, 4 * math.sin(t * 5) * (t > 1.2), prop='clip')
            caption(layer, "ACIER DOUBLÉ DE PLOMB", .3, t, y=22, accent=COLD); cam = (1 + .16 * ease(t / a), 88, 150)
        elif t < b:                                                   # ils sont quatre
            tt = t - a; once('q', 'reveal', t=a); once('q2', 'crt', t=a)
            img = grain(cellule_ir(t, quatre(t), viande=(3, 3 * math.sin(t * 5))), t, 1); viseur(layer, t, "CAM 2 - IR"); caption(layer, "CLASSE : EUCLIDE", a + .05, t, y=22, accent=AMBER)
            cam = (1 + .10 * tt, 90, 180); fxd.update(tension=.35, choc=math.exp(-tt * 7) * .6)
        elif t < c:                                                   # et pourtant, à l'oeil nu
            tt = t - b; n = 3 + (tt > .45) + (tt > .95)
            img = crop2(cellule(t, viande=(n, 4 * math.sin(t * 6))), 60, 92, 60, 107); once('off', 'switch', t=b); once('m1', 'paper', t=b + .45); once('m2', 'paper', t=b + .95); once('m3', 'drip', t=b + 1.2)
            caption(layer, "20 KG DE VIANDE PAR MOIS", b + .1, t, y=286, accent=ROUGE); cam = (1 + .10 * tt, 90, 150)
        elif t < d:                                                   # la radio : des os creux
            tt = t - c; creux = quand("les os creux", -.1, c + .9) - c; img = _radio().copy(); fl = .45 if tt < .08 or .14 < tt < .22 else 1.0
            once('neon', 'buzz', t=c); once('neon2', 'buzz', t=c + .16); eclairer(img, [(90, 165, 170, (214, 234, 255), 1.0 * fl)], (.34, .38, .50))
            if tt > creux:
                img = crop2(img, 96, 150, 60, 107); once('zoom', 'boop', t=c + creux); DR(img).ellipse([86, 29, 160, 103], outline=rgba(ROUGE), width=2)
            cam = (1 + .10 * tt, 90, 150); fxd['grade'] = 'froid'
        elif t < e:                                                   # la griffe casse
            tt = t - d; s = clamp(quand("fragiles", .10, d + .8) - d, .45, 1.2); img = griffe(t, tt - s); once('snap', 'clank', t=d + s); once('snap2', 'key', t=d + s + .02); once('snap3', 'paper', t=d + s + .25)
            if 0 < tt - s < .2:
                img = shake(img, t, 2)
            caption(layer, "20 CM", d + .1, t, y=22, accent=AMBER); cam = (1.05 + .14 * ease(tt / (e - d)), 96, 170); fxd['choc'] = .5 * math.exp(-(tt - s) * 8) if tt > s else 0
        elif t < f:                                                   # il en rit
            tt = t - e; img = closeup(observation(t, 5), tt, 'content', 'rire', pal((tt - .25) / .3), light='neon', shot='poitrine', yaw=.40, geste='doigt', gk=clamp(tt / .35), look=(.05, 0), glint=(tt - .5) / .4 if .5 < tt < .9 else None)
            once('hop', 'boop', t=e + .3); cam = (1 + .08 * tt, 90, 165)
        else:                                                         # derrière lui, tous les quatre le regardent
            tt = t - f; pire = quand("pire", -.1, f + 1.2) - f
            if tt < pire:
                img, cam = reaction(observation(t, 5, lum=.7), tt, 'content', 'inquiet', t0=.35, yaw0=.40, yaw=.62, light='neon', look=(.24, 0))
            else:
                q = tt - pire; once('pire', 'hit', t=f + pire); once('pire2', 'whisper', t=f + pire + .2)
                img = grain(cellule_ir(t, quatre(0, True)), t, 1); viseur(layer, t, "CAM 2 - IR"); cam = (1.05 + .30 * ease(q / 1.6), 88, 176); fxd['choc'] = math.exp(-q * 6) * .6
            fxd['tension'] = .45
        return img, cam, layer, fxd


# ============================================================ S3 L'ONDE : l'immeuble en coupe, le dormeur, le tracé, les remèdes
class E3:
    dur, apres = 9.8, .8

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .42, 'tension': .1}; cam = None
        a, b, c, d = minutage(("et ton cerveau", -.1, 3.2), ("jamais dormir", .30, 5.0), ("on a tout", .35, 7.0), ("rien ne marche", .95, 9.0), mini=1.2)
        part = .75; c = max(c, b + 1.75); d = max(d, c + 1.7)
        if t < a:                                                     # l'onde traverse la rue
            R = max(0, (t - part)) / max(.6, a - .45 - part) * 146; touche = t > a - .5
            if t > part:
                once('w0', 'reveal', t=part); [once(('w', i), 'boop', t=part + .3 * i) for i in range(5)]
            img = coupe(t, R, touche); once('hit', 'hit', t=a - .5)
            if t > part:
                caption(layer, "PORTÉE : 20 MÈTRES", part + .1, t, y=22, accent=IR)
            cam = (1.02 + .06 * ease(t / a), lerp(80, 100, ease(t / a)), 150); fxd.update(tension=.35 if t > part else .1, choc=.5 * math.exp(-(t - a + .5) * 6) if touche else 0)
        elif t < b:                                                   # il dort ; et puis plus jamais
            tt = t - a; s = clamp(quand("plus jamais", 0, a + 1.0) - a, .7, 1.7); q = tt - s
            img = closeup(None, tt, 'calme', 'terreur' if q > .25 else 'surpris', pal(q / .2) if q > 0 else 0, light=LIT, shot=(58, 82, 190), yaw=.12, roll=.10, blink=0.0 if q < 0 else False, look=(0, .02), derive=0, fond=_oreiller(), sweat=0, vent=.5 if 0 < q < .2 else 0, **LUI)
            lettres_z(img, t, q)
            if q > 0:
                R = q * 420; dl = DR(img)
                for i, aa in enumerate((230, 130, 70)):
                    dl.ellipse([-20 - R + i * 14, 160 - R + i * 14, -20 + R - i * 14, 160 + R - i * 14], outline=rgba(IRL, aa), width=3 - i) if R > i * 14 else None
                once('eyes', 'hit', t=a + s); once('eyes2', 'static', t=a + s + .02)
            else:
                once('zz', 'breath', t=a + .1)
            cam = (1.02 + .06 * tt + (.12 if q > 0 else 0), 88, 170); fxd.update(tension=.1 if q < 0 else .5, choc=math.exp(-q * 6) * .8 if q > 0 else 0, grade='froid')
        elif t < c:                                                   # le sommeil s'arrête sur le papier
            tt = t - b; cut = .40; img = eeg(t, tt + 1.4, 1.4 + cut); [once(('p', i), 'key', t=b + .1 + i * .13) for i in range(int((c - b) / .13))]; once('al', 'beep', 1, t=b + cut); once('al2', 'buzz', t=b + cut + .1)
            caption(layer, "SOMMEIL : 0 H", b + cut, t, y=22, accent=ROUGE, glitch=True); cam = (1.1 + .12 * tt, 104, 160); fxd['tension'] = .3 if tt > cut else .1
        elif t < d:                                                   # tout ce qu'on a essayé
            tt = t - c; s = max(.4, quand("rien ne marche", .05, c + 1.0) - c); k = clamp((tt - s + .1) / .1); img = remedes(t, k); once('st', 'slam', t=c + s); once('st2', 'hit', t=c + s + .01); once('fl', 'clank', t=c + .15); once('fl2', 'paper', t=c + .4)
            if s < tt < s + .3:
                img = shake(img, t, 3)
            cam = (1.02 + .10 * tt, 92, lerp(180, 214, ease(tt / (s + .1)))); fxd['choc'] = .8 * math.exp(-(tt - s) * 7) if tt > s else 0
        else:                                                         # son visage, des nuits plus tard
            tt = t - d; img = closeup(remedes(t, 1), tt, 'inquiet', light='froid', shot=(62, 92, 168), yaw=-.20, look=(-.05, -.04), blink=.55 if tt < .9 else (.12 if tt < 1.15 else .95), derive=.5, sweat=0, paleur=.5, **LUI); cernes(img, 1.0)
            once('ti', 'switch', t=d + .3); once('ti2', 'switch', t=d + 1.1); cam = (1.02 + .10 * ease(tt / 2), 90, 168); fxd.update(tension=.3, grade='froid')
        return img, cam, layer, fxd


# ============================================================ S4 LA TRAQUE : le dernier métro, la vitre, la laverie, le sol
class E4:
    dur, apres = 11.8, .9

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .15}; cam = None
        a, b, c, d, e = minutage(("parfois", -.1, 2.0), ("tu commences", -.1, 5.2), ("qui n'existent pas", .75, 8.0), ("et le jour", -.1, 8.9), ("il passe à table", -.15, 11.0), mini=.95)
        d = max(d, c); e = max(e, d + 1.2)
        if t < a:                                                     # deux coupures de courant ; il se rapproche
            n1, n2 = .55 < t < .90, 1.25 < t < a - .12
            [once(('rail', i), 'clank', t=.1 + i * .42) for i in range(int(a / .42))]; once('c1', 'switch', t=.55); once('c2', 'buzz', t=.9); once('c3', 'switch', t=1.25); once('c4', 'hit', t=1.27)
            img = metro(t, n1 or n2, betes=[(150, 262, 'debout', .95, {'tete': 1})] if n1 else [(100, 262, 'assis', 1.12, {'tete': -1, 'flip': False})])
            if n1 or n2:
                img = grain(img, t, 2)
            cam = (1.04 + .20 * ease(t / a), lerp(90, 78, t / a), 206); fxd['tension'] = .5 if n1 or n2 else .1
        elif t < b:                                                   # les griffures apparaissent dans la vitre
            tt = t - a; s = max(.2, quand("il gratte", .05, a + .7) - a); v = vitre(t, (tt - s) * 2.6); [once(('g', i), 'creak', t=a + s + i * .22) for i in range(5)]; [once(('gr', i), 'scurry', t=a + s + .1 + i * .4) for i in range(3)]
            q = clamp((tt - s - .75) / .3); img = closeup(None, tt, 'inquiet', 'peur', pal(q), light='froid', shot=(54, 62, 196), yaw=lerp(-.30, .62, pal(q)), look=(-.08, -.05) if tt < s + .5 else (.34, .02), derive=0, fond=v, paleur=.4, **LUI); cernes(img, loin=q < .4)
            cam = (1.02 + .12 * ease(tt / (b - a)), 92, 160); fxd.update(tension=.35, grade='froid')
        elif t < c:                                                   # les hublots ouvrent les yeux
            tt = t - b; s = max(.35, quand("des choses", -.05, b + 1.1) - b); y = clamp((tt - s) / 1.0); rg = (math.sin(t * 2.1) * .7 if y < 1 else -.75, .35 if y >= 1 else 0)
            img = laverie(t, y, 1.0 if int(t * 11) % 9 else .7, rg); epaule(img, tt, 'gauche', nuance=.55, light='contre', taille=.95, **LUI)
            [once(('oe', i), 'hop' if i % 2 else 'boop', t=b + s + .1 + i * .1) for i in range(6)]; once('ch', 'chime', t=b + s); caption(layer, "HALLUCINATIONS", b + .15, t, y=286, accent=(255, 120, 190))
            cam = (1 + .12 * ease(tt / (c - b)), 100, 150); fxd.update(tension=.2 + .4 * y, grade='reve' if y > .5 else 'cinema')
        elif t < d:                                                   # il n'en peut plus
            tt = t - c; img = closeup(laverie(t, 1), tt, 'terreur', light=LAVERIE, shot='gros', yaw=.10, look=(.10 * math.sin(tt * 14), 0), paleur=.6, **LUI); cernes(img); img = shake(img, t, 1)
            once('cri', 'reveal', t=c + .02); cam = (1.05 + .22 * tt, 90, 165); fxd.update(tension=.6, choc=math.exp(-tt * 6) * .5)
        elif t < e:                                                   # la chute, au ras du sol ; les néons lâchent un par un
            tt = t - d; s = max(.3, quand("t'écroules", 0, d + .9) - d); img = _au_sol().copy(); k = 1.0 if tt < s else (.35 if int(t * 12) % 3 else .9)
            reflet(img, 146, .34); eclairer(img, [(110, 200, 140, (255, 190, 226), .95 * k), (40, 60, 120, (190, 240, 240), .5 * k)], (.24, .28, .42)); once('chute', 'thud', t=d + .06); once('chute2', 'hop', t=d + .2); once('chute3', 'thud', t=d + s); [once(('nl', i), 'buzz', t=d + s + .1 + i * .2) for i in range(3)]
            if tt < .25 or s < tt < s + .2:
                img = shake(img, t, 2)
            cam = (1.02 + .10 * tt, 80, 210); fxd['tension'] = .25
        else:                                                         # dans l'infrarouge, deux silhouettes, puis une bouche ; et plus rien
            tt = t - e; noir = quand("à table", .75, e + 1.4) - e; once('n0', 'switch', t=e); once('n1', 'crt', t=e + .05)
            if tt < .62:
                img = ir(_au_sol(), .55); poser(img, 60, 206 + 14 * tt, 'marche%d' % (int(tt * 8) % 4), 1.25); poser(img, 138, 196, 'accroupi', .95); img = grain(img, t, 1); viseur(layer, t); cam = (1.05 + .1 * tt, 80, 180)
            elif tt < noir:
                q = tt - .62; once('gu', 'reveal', t=e + .62); once('gu2', 'whisper', t=e + .7); o = ease(q / max(.35, noir - .75)); img = grain(face966(ir(_au_sol(), .55), tt, o, -24 - 14 * o), t, 1); cam = (1.0 + .5 * ease(q / max(.4, noir - .62)), 90, lerp(150, 214, o)); fxd['choc'] = math.exp(-q * 6) * .7
            else:
                once('n2', 'slam', t=e + noir); once('n3', 'hit', t=e + noir + .02); [once(('mi', i), 'paper', t=e + noir + .45 + i * .32) for i in range(3)]
                return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
            fxd['tension'] = .6
        return img, cam, layer, fxd


# ============================================================ S5 LE PARAVENT : l'onde s'écrase, il entre, il compte
CIBLES = [(46, 212, 'mur', .86, {}), (134, 214, 'accroupi', .95, {}), (92, 222, 'debout', .80, {})]


def cible(layer, t, t0, n, txt=None):
    """Le cadre de mise au point qui se verrouille, et le compte."""
    k = 1 - ease_out((t - t0) / .22); r = 44 + 30 * k; d = DR(layer); c = rgba((255, 240, 220))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = 90 + sx * r, 160 + sy * r * 1.35; d.line([x, y, x - 12 * sx, y], fill=c, width=2); d.line([x, y, x, y - 12 * sy], fill=c, width=2)
    ti = text_img(txt or str(n), (255, 240, 220), shadow=(60, 10, 50), scale=3 if not txt else 2); layer.alpha_composite(ti, ((W - ti.width) // 2, 30))


class E5:
    dur, apres = 10.6, .9

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .42, 'tension': .1}; cam = None
        a, b, u1, c = minutage(("le docteur entre", -.15, 2.4), ("dans le viseur", -.1, 5.2), ("un. deux", -.05, 6.9), ("il en manque", -.05, 8.4), mini=1.26)
        u2, u3 = u1 + (c - u1) / 3, u1 + (c - u1) * 2 / 3             # « deux » et « trois » sont mal repérés dans la voix (reconnus en chiffres) : on répartit le compte
        if t < a:                                                     # le plomb tient bon
            img = onde_plomb(t, t); [once(('o', i), 'boop', t=.2 + i * .37) for i in range(int(a / .37))]; [once(('o2', i), 'clank', t=.38 + i * .55) for i in range(int(a / .55))]
            caption(layer, "PLOMB : 1 - ONDE : 0", .25, t, y=22, accent=COLD); cam = (1.02 + .12 * ease(t / a), 78, 180); fxd['tension'] = .25
        elif t < b:                                                   # il entre, caché derrière ; une roulette grince
            tt = t - a; mi = (b - a) * .60
            if tt < mi:
                x = -30 + 30 * tt; img = salle(t, x, (x / 26) % 1, porte_=1 - ease((tt - .9) / .5)); [once(('ro', i), 'creak', t=a + .15 + i * .6) for i in range(int(mi / .6))]; once('porte', 'thud', t=a + 1.0); cam = (1.14, 66, 220)
            else:                                                     # un oeil dépasse du paravent
                q = tt - mi; img, cam = reaction(salle(t, 10), q, 'inquiet', 'curieux', t0=.3, light='neon', yaw0=.1, yaw=.50, look=(.30, .02), zoom=.06); pl = matiere('metal', 74, H, PLOMB, 6, taille=70); pd = DR(pl); pd.rectangle([0, 0, 4, H], fill=rgba((206, 214, 230))); pd.line([0, 0, 0, H], fill=rgba(INK)); eclairer(pl, [(10, 140, 200, COLD, .7)], (.36, .40, .52)); img.alpha_composite(pl.crop((0, 0, 46 + int(8 * ease(q / .5)), H)), (W - 46 - int(8 * ease(q / .5)), 0)); once('oeil', 'boop', t=a + mi + .3)
        elif t < u1:                                                  # le viseur cherche
            tt = t - b; k = ease(tt / max(.4, u1 - b)); im = cellule_ir(t, CIBLES); img = grain(im, t, 1); viseur(layer, t); once('v', 'crt', t=b); once('v1', 'key', t=b + .1)
            cam = (1.45, lerp(130, 62, k), 170); fxd['tension'] = .3
        elif t < c:                                                   # un, deux, trois
            i = 0 if t < u2 else 1 if t < u3 else 2; t0 = (u1, u2, u3)[i]; x, y, p, s, kw = CIBLES[i]; once(('ci', i), 'beep', 1, t=t0); once(('ci2', i), 'hit' if i == 2 else 'boop', t=t0 + .02)
            im = cellule_ir(t, CIBLES); w = 90; cy = y - 54 * s; img = grain(crop2(im, clamp(x - 45, 0, 90), clamp(cy - 80, 0, 160), 90, 160), t, 1); viseur(layer, t); cible(layer, t, t0, i + 1); cam = (1.0 + .08 * (t - t0), 90, 160); fxd.update(tension=.3, choc=.35 * math.exp(-(t - t0) * 9))
        else:                                                         # le quatrième n'est nulle part ; il comprend
            tt = t - c; vide = 1.05
            if tt < vide:
                im = cellule_ir(t, CIBLES); k = ease(tt / vide); img = grain(crop2(im, 90 - 90 * k, 0, 90, 160), t, 2 if tt > .7 else 1); viseur(layer, t)
                cible(layer, t, c, 4, "4 ?") if int(t * 6) % 3 else None; [once(('vi', i), 'beep', 1, t=c + .1 + i * .3) for i in range(3)]; fxd['tension'] = .4
            else:
                q = tt - vide; e = ir(_acier(), .5); img, cam = reaction(salle(t, 40), q, 'pensif', 'peur', t0=.35, light=VISEUR, shot='poitrine', yaw0=.40, yaw=.62, look0=(0, -.34), look=(.05, -.05)); camescope(img, e.crop((40, 100, 140, 176)), 26, 238 + round(math.sin(tt * 2.2))); once('non', 'whisper', t=c + vide + .5); once('non2', 'hit', t=c + vide + .62); fxd['tension'] = .45
        return img, cam, layer, fxd


# ============================================================ S6 LES STATUES : figé, puis plus figé. Et le quatrième
class E6:
    dur, apres = 9.8, 1.7

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .25}; cam = None
        a, b, c, d = minutage(("puis ils repartent", -.1, 4.0), ("le quatrième", -.15, 6.0), ("du mauvais", -.12, 7.7), ("paravent", .75, 9.6), mini=1.1)
        if t < a:                                                     # il ne bouge plus ; le chronomètre, si
            s = max(1.2, quand("cinq minutes", -.1, 2.7)); sec = int(clamp((t - .3) / (a - .5)) * 300)
            st = clamp(quand("comme des", -.05, 1.6), 1.2, s - .8)
            if st < t < s:                                            # figé dans ses lunettes ; lui n'ose plus respirer
                tt = t - st; vu = new(56, 70, (60, 14, 60, 130)); g = bete('debout', .62); vu.alpha_composite(g, (28 - g.pied[0], max(0, 68 - g.pied[1])))
                img = closeup(salle(t, 22), tt, 'inquiet', 'peur', pal((tt - .5) / .3), light=VISEUR, shot='tres_gros', yaw=.30, look=(.12, 0), blink=False, reflect=vu, eclat=-.6, derive=0, sweat=.3 + tt * .2); once('souf', 'breath', t=st); cam = (1.02 + .08 * tt, 90, 165)
            elif t <= st:
                img = grain(salle(t, 22, infra=True, blink=False, betes=[(134, 274, 'debout', 1.08, {})]), t, 1); cam = (1.05 + .10 * ease(t / s), 100, 216)
            else:                                                     # nez à nez, à dix centimètres
                tt = t - s; img = grain(face966(cellule_ir(t), 0.0, .10, -26, 0, 1.0), t, 1); cam = (1.05 + .12 * tt, 90, 150); once('nez', 'boop', t=s)
            None if st < t < s else viseur(layer, t); ti = text_img(f"{sec // 60}:{sec % 60:02d}", (255, 240, 220), shadow=(60, 10, 50), scale=2); layer.alpha_composite(ti, ((W - ti.width) // 2, 22)); [once(('tic', i), 'switch', t=.3 + i * .25) for i in range(int((a - .3) / .25))]
        elif t < b:                                                   # d'un coup
            tt = t - a; s = clamp(quand("d'un coup", 0, a + .9) - a, .5, 1.3)
            if tt < s:
                img = grain(cellule_ir(t, [(x, y, p, sc, {'tete': (-1, 1)[int(t * 9) % 2] if tt > .25 else 0}) for (x, y, p, sc, _) in CIBLES]), t, 1); [once(('tete', i), 'clank', t=a + .25 + i * .11) for i in range(3)]; cam = (1.2, 90, 180)
            else:
                q = clamp((tt - s) / .42); im = cellule_ir(t, CIBLES[:2]); poser(im, 90, lerp(222, 372, q ** 1.6), 'bond', lerp(.9, 2.9, q ** 1.6), gueule_=1.0, halo=.3); img = shake(grain(im, t, 3), t, 3 if q < 1 else 1); once('bo', 'reveal', t=a + s); once('bo2', 'slam', t=a + s + .30); once('bo3', 'scurry', t=a + s); fxd.update(tension=.7, choc=math.exp(-abs(tt - s - .3) * 8) * .8)
                if tt > s + .5:
                    img = grain(new(W, H, rgba((30, 10, 44))), t, 16)
            viseur(layer, t)
        elif t < c:                                                   # ouf : le paravent a tenu
            tt = t - b; img = closeup(salle(t, 30), tt, 'peur', 'soulage', pal((tt - .30) / .3), light='neon', yaw=.40, geste='front', gk=clamp((tt - .35) / .4), look=(.10, .05)); once('ouf', 'whisper', t=b + .45); cam = (1 + .06 * tt, 88, 165); fxd['tension'] = .1
        elif t < d:                                                   # LA RÉVÉLATION : il est de son côté
            tt = t - c; nu = tt < .55
            if nu:                                                    # à l'oeil nu, il est seul
                img = salle(t, 62, px=108, blink=False); cam = (1.10, 90, 210); once('nu', 'drip', t=c + .1); fxd['tension'] = .3
            else:
                q = tt - .55; once('rv', 'reveal', t=c + .55); once('rv2', 'hit', t=c + .56); once('rv3', 'crt', t=c + .55)
                img = grain(salle(t, 62, px=108, infra=True, blink=False, betes=[(56, 278, 'penche', 1.55, {'gueule_': .3 + .5 * ease(q / 1.0)})]), t, 1); img = shake(img, t, 2) if q < .25 else img; viseur(layer, t); cam = (1.10 + .16 * ease(q / 1.2), 84, 200); fxd.update(tension=.7, choc=math.exp(-q * 6) * .9)
        else:                                                         # derrière sa tête ; puis l'onde, blanche
            tt = t - d; f = fx.flouter(cellule_ir(t), 4.0); g = gueule(pal((tt - .35) / .7, 6)); g = g.resize((126, 252), Image.NEAREST); lay = new(W, H); lay.paste(g, (52, 8 - round(8 * ease(tt / .8)))); f.alpha_composite(lay)
            ImageDraw.Draw(f).rectangle([54, 256, 176, H], fill=rgba(C966[1]))
            for x, y in ((48, 76), (76, 76)):
                glow(f, 52 + x, 8 - round(8 * ease(tt / .8)) + y, 9, (255, 240, 214), .7)
            lk = (.02, 0) if tt < .5 else (-.42, .10); im = closeup(None, tt, 'inquiet', 'terreur', pal((tt - .5) / .3), light='neon', shot=(50, 74, 226), yaw=.30, look=lk, blink=False, fond=f, derive=0)
            m = (np.asarray(im)[:, :, :3].astype(int) - np.asarray(f)[:, :, :3]).__abs__().sum(2) > 0; o = np.array(im); o[m] = np.asarray(ir(im, 1.35))[m]; o[m, 3] = 255; img = Image.fromarray(o); img = grain(img, t, 1); viseur(layer, t)
            once('sou', 'whisper', t=d + .1); once('sou2', 'breath', t=d + .1); cam = (1.02 + .14 * ease(tt / 1.6), 90, 150); fxd['tension'] = .6
            on = max(1.1, self.dur - d - .85); once('onde', 'reveal', t=d + on); once('onde2', 'static', t=d + on)
            if tt > on:
                q = tt - on; dl = DR(img); R = q * 460; [dl.ellipse([110 - R + i * 16, 130 - R + i * 16, 110 + R - i * 16, 130 + R - i * 16], outline=rgba(IRL, 255 - i * 60), width=4 - i) for i in range(3) if R > i * 16]; voile(img, (255, 236, 220), clamp((q - .25) / .4)); fxd['choc'] = .9 * math.exp(-q * 4)
        return img, cam, layer, fxd


# ============================================================ S7 QUATRE HEURES DU MATIN : les moutons, les toits, et le dernier mouton
def troupeau(t, t0=0.0, arret=None):
    """Les moutons qui sautent, un toutes les 0,62 s ; après `arret`, le suivant refuse. Rend (moutons, compte)."""
    per = .62; out = []; T = t - t0; n = 0
    for i in range(24):
        u = (T - i * per + .62) / 1.55
        if arret is not None and i * per > arret - t0 - .3:
            x = min(66, -34 + 128 * max(0, u)); out.append((x, 280, int(t * 9) if x < 66 else 0, 1 if int(t * 1.3) % 2 else -2)) if u > 0 else None
            break
        if u >= 1:
            n = i + 1; continue
        if u > 0:
            x = -34 + 214 * u; s = clamp((u - .46) / .34); y = 280 - 40 * math.sin(s * math.pi); out.append((x, y, int(t * 9) if s in (0, 1) else 0, 0)); n = i + (s > .5)
    return out, n


class E7:
    dur, apres = 12.0, 4.4

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .05}; cam = None
        a, b, c, d = minutage(("le docteur en est", -.1, 1.7), ("et dehors", -.15, 4.6), ("si toi", -.1, 7.3), ("abonne", -.1, 9.5), mini=1.2)
        nuit = quand("tout ton temps", .55, 11.4); voit = nuit + .75; coupe = voit + 1.15
        if t >= coupe:
            t0 = coupe + .4; once('fin', 'switch', t=coupe)
            if t < t0 + 1.2:
                typewriter(layer, "PROCHAIN", t0, t, y=128)
            else:
                l = text_img("PROCHAIN", (236, 232, 226), shadow=(40, 10, 16), scale=2); paste(layer, l, (W - l.width) // 2, 128); typewriter(layer, "PATIENT...", t0 + 1.2, t, y=150)
            if t > t0 + 1.5:
                for i, s in enumerate(("SCP-966 : ENMA AI", "SCP WIKI - CC BY-SA 3.0")):
                    q = text_img(s, (150, 144, 160)); paste(layer, q, (W - q.width) // 2, 278 + 12 * i)
            return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
        if t < a:                                                     # le réveil, puis lui
            if t < .75:
                img = crop2(nuit_doc(t, moutons=[]), 120, 170, 60, 107); cam = (1 + .1 * t, 120, 150); once('tic', 'switch', t=.1); once('tic2', 'switch', t=.6)
            else:
                img = nuit_doc(t, moutons=troupeau(t, .75)[0]); cam = (1.05, 80, 220)
        elif t < b:                                                   # douze mille moutons
            m, n = troupeau(t, .75); n += 6 - troupeau(quand("moutons", -.10, 3.8), .75)[1]; img = nuit_doc(t, moutons=m, mouth='yawn' if a + .9 < t < a + 1.7 else 'neutral'); [once(('me', i), 'hop', t=.75 + i * .62 + .35) for i in range(int((b - .8) / .62))]
            ti = text_img(f"{11994 + n}"[:2] + " " + f"{11994 + n}"[2:], (214, 228, 255), shadow=(24, 30, 70), scale=2); layer.alpha_composite(ti, ((W - ti.width) // 2, 24)); cam = (1.05 + .10 * ease((t - a) / (b - a)), 86, 226)
        elif t < c:                                                   # dehors : ils sont partout
            tt = t - b; s = max(.3, quand("il en reste", 0, b + .7) - b); k = clamp((tt - s) / 1.1); img = toits(t, k); once('sc', 'crt', t=b + s); once('sc2', 'reveal', t=b + s + .1); [once(('pt', i), 'boop', t=b + s + .15 + i * .13) for i in range(7)]
            if k >= 1:
                img = grain(img, t, 1); viseur(layer, t)
            cam = (1.02 + .14 * ease(tt / (c - b)), 90, 196); fxd['tension'] = .1 + .35 * k
        elif t < d:                                                   # il te regarde
            tt = t - c; img = closeup(nuit_doc(t, moutons=[]), tt, 'inquiet', 'pensif', pal((tt - .9) / .3), light='chaud', shot='gros', yaw=lerp(.55, .06, pal((tt - .25) / .3)), look=(.10, -.04) if tt < .25 else (0, .02), blink=.55 if tt < .3 else (.05 if tt < .42 else .85), glint=(tt - 1.0) / .5 if 1.0 < tt < 1.5 else None); cernes(img, .8, (120, 72, 96))
            once('tg', 'key', t=c + .3); cam = (1.02 + .14 * ease(tt / (d - c)), 90, 168); fxd['grade'] = 'chaud'
        elif t < voit:                                                # un mouton refuse de sauter ; la lampe s'éteint
            m, _ = troupeau(t, d - 1.3, d + .1); on = t < nuit; img = nuit_doc(t, heure="4:00" if t < nuit else "4:01", lampe=1.0 if on else 0.0, moutons=m, tasse=True, mouth='neutral' if on else 'open', blink=False if not on else None); once('mt', 'hop', t=d + .2); once('mt2', 'boop', t=d + 1.0); once('lum', 'switch', t=nuit); once('gr', 'creak', t=nuit + .3)
            cam = (1.05 + .10 * ease((t - d) / 2.5), 84, 226); fxd['tension'] = .1 if on else .45
        else:                                                         # au pied du lit
            tt = t - voit; m, _ = troupeau(t, d - 1.3, d + .1); im = ir(nuit_doc(t, heure="4:01", lampe=.31, moutons=m, blink=False, mouth='open'), 1.0)
            poser(im, 134, 304, 'penche', 1.72, flip=True, gueule_=.2 + .8 * ease(tt / 1.0)); img = shake(grain(im, t, 1), t, 2 if tt < .25 else 0); viseur(layer, t, "IR 850 NM"); once('f1', 'reveal', t=voit); once('f2', 'hit', t=voit + .01); once('f3', 'crt', t=voit); once('f4', 'scurry', t=voit + .5)
            cam = (1.05 + .22 * ease(tt / 1.15), 96, 200); fxd.update(tension=.7, choc=math.exp(-tt * 6) * .9)
        return img, cam, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("wipe", 0.5), ("cross", 0.5), ("black", 0.6), ("door", 0.7), ("cross", 0.4), ("flash", 0.4)]

SOUND = {
    "surface": ["wood", "tile", "stone", "tile", "tile", "tile", "wood"],
    "ambience": ["hum", "hum", "wind", "hum", "hum", "muffled", "wind"],
    "music": [(0, 0.3, "dark"), (0, ("ce soir", 0, 6.1), "curious"), (1, ("alors", -.1, 9.4), "dark"), (2, 0.0, "box"), (2, ("plus jamais", -.05, 4.4), "silence"), (2, ("on a tout", .3, 7.0), "dark"),
              (3, 0.0, "curious"), (3, ("il passe à table", -.15, 11.0), "dark"), (3, ("à table", .75, 12.0), "silence"), (4, 0.0, "curious"), (4, ("il en manque", -.05, 8.4), "dark"),
              (5, 0.0, "box"), (5, ("puis ils", -.1, 4.0), "dark"), (5, ("le quatrième", -.15, 6.0), "silence"), (5, ("du mauvais", .43, 8.2), "dark"),
              (6, 0.0, "box"), (6, ("et dehors", -.1, 4.6), "dark"), (6, ("si toi", -.1, 7.3), "curious"), (6, ("tout ton temps", .55, 11.4), "dark"), (6, ("tout ton temps", 2.45, 13.3), "cut")],
    "root": -5,
    # une berceuse qu'on n'arrive pas à finir : trois notes qui descendent vers le sommeil, et la quatrième (la bémol, mi bémol) qui réveille
    "theme": {"univers": "traque", "bpm": 104,
              "motif": [(0, 81), (1, 77), (2, 74), (3.5, 80), (4, 81), (5, 77), (6, 74), (7.5, 68), (8, 79), (9, 75), (10, 70), (11.5, 74), (12, 77), (13, 74), (14, 69), (15.5, 75),
                        (16, 81), (17, 77), (18, 74), (19.5, 80), (20, 82), (21, 77), (22, 74), (23.5, 70), (24, 79), (25, 75), (26, 70), (27.5, 67), (28, 73), (29, 69), (30, 76), (31, 80)]},
}

META = {
    "title": "Dr Pixel - Épisode 32 : Le voleur de sommeil (SCP-966)",
    "file": "DrPixel-EP032-SCP-966.mp4",
    "voice": "Charon",
    "tts_model": "gemini-3.1-flash-tts-preview",
    "rev": 3,
    "tiktok_title": "Dr Pixel et le voleur de sommeil, SCP-966",
    "caption": ("Ta chambre a l'air vide... sauf en infrarouge. Il ne t'attaque pas, il t'empêche de dormir, pour toujours 👁️🌙 "
                "Tu dors bien, toi, en ce moment ? "
                "#scp #scpfoundation #scp966 #pixelart #animation "
                "· SCP-966 par Enma Ai, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Cette chambre est vide, d'accord ? Regarde-la en infrarouge. Ce soir, le docteur Pixel rencontre le voleur de sommeil."},
    {"text": "Voici SCP-966. Quatre prédateurs, invisibles à l'œil nu. Trente kilos, les os creux, les griffes fragiles. En combat, ils sont nuls. Alors ils ont trouvé pire.",
     "say": "Voici S.C.P. neuf six six. Quatre prédateurs, invisibles à l'œil nu. Trente kilos, les os creux, les griffes fragiles. En combat, ils sont nuls. Alors ils ont trouvé pire."},
    {"text": "Une seule onde, à vingt mètres. Et ton cerveau ne peut plus jamais dormir. On a tout essayé. Rien ne marche."},
    {"text": "Ensuite, il te suit. Parfois, il gratte, exprès, pour t'épuiser. Tu commences à voir des choses qui n'existent pas. Et le jour où tu t'écroules, il passe à table."},
    {"text": "Seul le plomb arrête l'onde. Le docteur entre, caché derrière un paravent. Dans le viseur, il compte. Un. Deux. Trois. Il en manque un."},
    {"text": "Par moments, ils se figent, comme des statues. Cinq minutes. Puis ils repartent, d'un coup. Le quatrième était du mauvais côté du paravent."},
    {"text": "Quatre heures du matin. Le docteur en est à douze mille moutons. Et dehors, il en reste, partout dans le monde. Si toi non plus tu ne dors pas, abonne-toi. Tu as tout ton temps."},
]
