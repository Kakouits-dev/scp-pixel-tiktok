"""Dr Pixel - Épisode 28 : « La Chair qui déteste » (SCP-610, The Flesh that Hates). FORMAT v3 « horreur rétro ».
Faits tirés de l'article et des journaux SCP-610-L1 (Herbie, la table, le puits), L3 (le trou, le séisme, la tête géante) et L4.
Horreur corporelle suggérée : chair gris-brun, écorce et bois mort, jamais de sang ni de forme arrondie dressée ; carton d'avertissement au début. L'article donne un âge d'enfant à
l'infecté du puits : ici c'est une adulte, et l'ouverture du visage reste hors champ (les pans se referment sur l'objectif).
SCP-610 by NekoChris, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from lib import *
import face
import fx
from chars import agent
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, snow_layers, crop2, shake, silhouette,
                closeup, reaction, epaule, faisceau, poussieres, titre, quand, minutage, rim_light)
from decor import matiere, sol, salir, fissures, ombrer, eclairer, reflet, brume, bruit, en_couleurs, relief

FORMAT = "v3"

BLACK = (10, 8, 14)
INK = (18, 16, 28)
CHAIR = (146, 126, 98)
CHAIR_D = (88, 72, 66)
CHAIR_L = (226, 206, 160)
AMBER = (255, 200, 112)
GLACE = (150, 196, 236)
COLD = (206, 230, 255)
RED = (226, 58, 70)
VERT = (150, 240, 190)
ORANGE = (232, 146, 44)

FERMIER = face.personne(coiffure='court', cheveux=(104, 78, 52), tenue='pull', tissu=(112, 74, 56), chemise=(206, 192, 164), barbe=1.0, rides=.8, nez=1.0, iris=(96, 124, 150))
FERMIERE = face.personne(coiffure='long', cheveux=(150, 112, 70), tenue='chale', tissu=(140, 66, 62), chemise=(226, 214, 190), rides=.6, nez=.7)
VOISIN = face.personne(coiffure='chauve', cheveux=(120, 116, 112), tenue='pull', tissu=(74, 92, 84), chemise=(206, 200, 180), rides=1.0, barbe=.5, nez=1.05)
POLICIER = face.personne(coiffure='court', cheveux=(60, 50, 46), tenue='costume', tissu=(52, 66, 92), chemise=(190, 200, 214), chapeau=True, nez=.9)
POLICIER2 = face.personne(coiffure='court', cheveux=(126, 92, 58), tenue='costume', tissu=(52, 66, 92), chemise=(190, 200, 214), chapeau=True, barbe=.8, nez=.8)
ENVOYE = face.personne(coiffure='court', cheveux=(44, 40, 48), tenue='costume', tissu=(48, 48, 58), chemise=(226, 226, 226), lunettes=True, nez=.85)
INTACTE = dict(face.personne(coiffure='long', cheveux=(58, 44, 46), iris=(150, 170, 176), jeune=.6, yeux=1.0, nez=.62, tenue='chale', tissu=(104, 84, 78), chemise=(196, 180, 156)), carrure=.80)


# ============================================================ outils de décor
def _masque(f, w=W, h=H):
    m = Image.new("L", (w, h), 0); f(ImageDraw.Draw(m)); return m


def _coller(dst, tex, masque, x=0, y=0):
    t = tex.copy(); t.putalpha(masque)
    dst.alpha_composite(t, (x, y))


@lru_cache(None)
def ciel(haut, milieu, bas, seed=1, nuages=.5, teinte=(120, 130, 170), w=W):
    """Ciel en dégradé avec des bancs de nuages."""
    s = dither_grad(w, H, [(0, haut), (.55, milieu), (1, bas)], 14)
    b = bruit(w, H, 40, seed, 4, 2.6)
    k = np.clip((b - .50) * 2.6, 0, 1) * nuages
    lum = np.clip((b - np.roll(b, 3, 0)) * 9 + .5, 0, 1)
    a = np.array(s).astype(np.float32)
    c = np.array(teinte, np.float32) * (.55 + .75 * lum[:, :, None])
    q = np.floor(k * 9 + BAYER[np.arange(H) % 4][:, np.arange(w) % 4]) / 9
    a[:, :, :3] = a[:, :, :3] * (1 - q[:, :, None]) + c * q[:, :, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


@lru_cache(None)
def chair(w, h, seed=0, base=CHAIR, maille=11):
    """Tissu cicatriciel : bourrelets, plis et veines, éclairés en lumière rasante."""
    b = bruit(w, h, maille, seed, 3, 1.4)
    pli = 1 - np.abs(2 * bruit(w, h, maille * 1.7, seed + 5, 3) - 1)
    v = .52 + relief(b * 9, .30) + np.where(pli > .93, -.28, 0) - np.where(bruit(w, h, 9, seed + 11, 2) > .70, .20, 0) + np.where((pli > .92) & (pli <= .955), .08, 0) + (bruit(w, h, 40, seed + 2, 2) - .5) * .22
    return en_couleurs(np.clip(v, 0, .999).astype(np.float32), base, 7, eclat=.5, sombre=(26, 20, 28), clair=(222, 210, 176))


def masse(masque, seed=0, base=CHAIR, bord=True):
    """Remplit un masque ('L') de chair, avec du volume : le corps d'un infecté, une excroissance, une racine."""
    m = np.asarray(masque) > 0
    h, w = m.shape
    z = gaussian_filter(m.astype(np.float32), 3.2) * 11 + bruit(w, h, 7, seed, 2) * 3.4
    pli = 1 - np.abs(2 * bruit(w, h, 15, seed + 5, 3) - 1)
    v = .52 + relief(z, .30) + np.where(pli > .92, -.28, 0) - np.where(bruit(w, h, 6, seed + 11, 2) > .70, .20, 0)      # veines et croûtes sombres
    im = en_couleurs(np.clip(v, 0, .999).astype(np.float32), base, 6, trame=.4, eclat=.5, sombre=(26, 20, 28), clair=(222, 210, 176))
    im.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
    return outline(im) if bord else im


def boudin(d, pts, w0, w1, fill=255):
    """Un membre : une suite de disques le long d'une courbe, de l'épaisseur w0 à w1."""
    c = np.array(face.courbe(pts, ferme=False, n=10), np.float32)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    n = max(2, int(s[-1] / max(1.0, min(w0, w1, 2.0))))
    c = np.stack([np.interp(np.linspace(0, s[-1], n), s, c[:, k]) for k in (0, 1)], 1)
    for i, (x, y) in enumerate(c):
        q = lerp(w0, w1, i / max(1, len(c) - 1))
        d.ellipse([x - q, y - q, x + q, y + q], fill=fill)


def membre(d, pts, w0, w1=1.0, griffe=6, fill=255):
    """Un membre anguleux : des os qui s'affinent, des articulations cassées, et trois griffes pointues au bout (griffe=0 : une pointe)."""
    n = len(pts) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        a, b = lerp(w0, w1, i / n), lerp(w0, w1, (i + 1) / n)
        L = max(1e-3, math.hypot(x1 - x0, y1 - y0)); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        d.polygon([(x0 + nx * a, y0 + ny * a), (x1 + nx * b, y1 + ny * b), (x1 - nx * b, y1 - ny * b), (x0 - nx * a, y0 - ny * a)], fill=fill)
        if i:                                                          # un coude noueux
            q = a * 1.25; d.polygon([(x0 - q, y0), (x0, y0 - q), (x0 + q, y0), (x0, y0 + q)], fill=fill)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    an = math.atan2(y1 - y0, x1 - x0)
    for f in ((-.55, 0, .55) if griffe else (0,)):
        g = griffe or w1 * 4; c, e = math.cos(an + f), math.sin(an + f); q = max(.8, w1 * .7)
        d.polygon([(x1 - e * q, y1 + c * q), (x1 + c * g, y1 + e * g), (x1 + e * q, y1 - c * q)], fill=fill)


def branche(d, x, y, ang, L, w, r, fill=255, n=4):
    """Une excroissance en bois mort : segments cassés qui s'affinent, avec des rameaux pointus."""
    for i in range(n):
        a = w * (1 - i / n) + .4; b = w * (1 - (i + 1) / n) + .3
        ang += r.uniform(.25, .60) * r.choice((-1, 1)); l = L / n * r.uniform(.8, 1.2)
        x1, y1 = x + math.cos(ang) * l, y + math.sin(ang) * l; nx, ny = -math.sin(ang), math.cos(ang)
        d.polygon([(x + nx * a, y + ny * a), (x1 + nx * b, y1 + ny * b), (x1 - nx * b, y1 - ny * b), (x - nx * a, y - ny * a)], fill=fill)
        if i:
            f = ang + r.choice((-1, 1)) * r.uniform(.7, 1.1); q = L * .30
            d.polygon([(x + nx * a, y + ny * a), (x + math.cos(f) * q, y + math.sin(f) * q), (x - nx * a, y - ny * a)], fill=fill)
        x, y = x1, y1


@lru_cache(None)
def racines(w, h, seed, n=7, sens='bas'):
    """Ce que la chair devient sur les murs et le sol : un lacis de ronces sèches (calque transparent)."""
    r = rng(seed)

    def f(d):
        for i in range(n * 2):
            x = r.uniform(0, w); y = 0 if sens == 'haut' else h
            branche(d, x, y, (math.pi / 2 if sens == 'haut' else -math.pi / 2) + r.uniform(-.7, .7), h * r.uniform(.4, .85), r.uniform(2.0, 4.0), r, n=6)
        for _ in range(n):                                             # une croûte dentelée le long du bord
            x, q = r.uniform(0, w), r.uniform(9, 20); y, e = (0, 1) if sens == 'haut' else (h, -1)
            d.polygon([(x - q, y), (x - q * .5, y + e * q * .5), (x - q * .2, y + e * q * .2), (x + q * .2, y + e * q * .7), (x + q * .5, y + e * q * .25), (x + q, y)], fill=255)
    return masse(_masque(f, w, h), seed)


@lru_cache(None)
def _infecte(seed, pas, pose, tenue):
    """Un infecté : corps de paysan voûté, vêtements déchirés, bras en trop, et une tête large et basse, enfoncée dans les épaules, de travers,
    hérissée de branches mortes, avec un trou de bouche. Toile 100x116, pieds à y=112."""
    r = rng(seed)
    cx, j = 50, (pas % 4)
    lean = (0, 2, 1, -1)[j] + (4 if pose == 'marche' else 0)
    h, w = 116, 100
    pied = (0, 5, 0, -5)[j] if pose == 'marche' else 0

    def jambes(m):                                         # pantalon et bottes
        for s_, p_ in ((-1, -pied), (1, pied)):
            x = cx + s_ * 8 + p_
            m.polygon([(cx + s_ * 1, 78), (cx + s_ * 14, 78), (x + 5, 95), (x + 5, 106), (x - 5, 106), (x - 5, 95)], fill=255)
            m.polygon([(x - 6, 103), (x + 6, 103), (x + 7 + (3 if s_ > 0 else 0), 112), (x - 7 - (3 if s_ < 0 else 0), 112)], fill=255)
    im = masse(_masque(jambes, w, h), seed + 1, mix(tenue, (30, 26, 38), .62), bord=False); im = outline(im)
    bosse = (3, -3, 4)[(seed // 3) % 3]
    ourlet = [(cx + 19 - i * 38 / 9, (99, 86, 96, 84, 93, 85, 98, 87, 95, 88)[(i + seed) % 10]) for i in range(10)]             # bas du manteau en lambeaux
    manteau = [(cx - 19 + lean, 47), (cx - 13 + lean, 39 - bosse), (cx + lean, 41), (cx + 13 + lean, 39 + bosse), (cx + 19 + lean, 47), (cx + 15, 64)] + ourlet + [(cx - 15, 64)]
    tissu_m = _masque(lambda m: m.polygon(manteau, fill=255), w, h)
    b = bruit(w, h, 8, seed + 3, 2, .4)
    ha = en_couleurs(np.clip(.54 + relief(gaussian_filter(np.asarray(tissu_m) / 255.0, 4).astype(np.float32) * 12 + b * 4, .3), 0, .99).astype(np.float32), tenue, 6, trame=.4, eclat=.3)
    _coller(im, ha, tissu_m)
    d = ImageDraw.Draw(im)
    for i in range(3):                                     # accrocs, boutons
        x, y = cx + r.randint(-11, 9), r.randint(54, 78); d.polygon([(x, y), (x + 5, y + 2), (x + 2, y + 9)], fill=rgba(INK))
    d.line([cx + lean * .5, 44, cx, 88], fill=rgba(mix(tenue, INK, .6)))
    for y in (52, 62, 72):
        d.point((cx + 2, y), fill=rgba((214, 200, 160)))
    g, d_ = (cx - 15 + lean, 48), (cx + 15 + lean, 47)
    if pose == 'tendu':
        bras = [(g, [(cx - 27, 52), (cx - 42, 47 + j % 2)]), (d_, [(cx + 27, 42), (cx + 42, 47 - j % 2)])]
    elif pose == 'marche':
        bras = [(g, [(cx + 2, 64 + j), (cx + 24, 57 - j)]), (d_, [(cx + 27, 60), (cx + 38, 49 + 2 * j)])]
    elif pose == 'assis':
        bras = [(g, [(cx - 27, 60), (cx - 18 + j, 70)]), (d_, [(cx + 27, 60), (cx + 15 - j, 70)])]
    elif pose == 'sert':
        bras = [(g, [(cx - 21, 58), (cx - 7 + j % 2, 65 + j % 2)]), (d_, [(cx + 21, 58), (cx + 7 - j % 2, 66 - j % 2)])]
    else:
        bras = [(g, [(cx - 24 - j, 63), (cx - 19, 82 + j)]), (d_, [(cx + 25, 61), (cx + 20 + j, 79)])]
    if seed % 3 == 1:
        bras.append(((cx + 10 + lean, 56), [(cx + 28, 50 - j), (cx + 33, 34 + 2 * j)]))
    if seed % 3 == 2:
        bras += [((cx - 11 + lean, 60), [(cx - 28, 69), (cx - 36, 58 + 2 * j)]), ((cx + 12 + lean, 62), [(cx + 24, 76), (cx + 35, 72 - j)])]
    im.alpha_composite(masse(_masque(lambda m: [membre(m, [a] + pts, 3.3, 1.2, 8) for a, pts in bras], w, h), seed))
    for a, pts in bras[:2]:                                # manches déchirées
        ex, ey = pts[0]; mx, my = lerp(a[0], ex, .75), lerp(a[1], ey, .75); L = max(1, math.hypot(mx - a[0], my - a[1])); nx, ny = -(my - a[1]) / L * 5, (mx - a[0]) / L * 5
        ux, uy = (mx - a[0]) / L * 5, (my - a[1]) / L * 5
        d.polygon([(a[0] + nx, a[1] + ny), (mx + nx + ux, my + ny + uy), (mx + nx * .3 - ux * .4, my + ny * .3 - uy * .4), (mx + ux, my + uy), (mx - nx, my - ny), (a[0] - nx, a[1] - ny)], fill=rgba(mix(tenue, (20, 16, 26), .22)))
    # la tête
    t = (seed // 3) % 3
    hx, hy, tilt = cx + lean + (0, 1, 0, -2)[j] + (4, -3, -5)[t], 35 + j % 2, (.30, -.22, -.42)[t]
    P_ = lambda pts: [(hx + x * math.cos(tilt) - y * math.sin(tilt), hy + x * math.sin(tilt) + y * math.cos(tilt)) for x, y in pts]
    crane = [((-15, 3), (-16, -4), (-9, -8), (-3, -6), (4, -9), (12, -6), (15, 0), (12, 6), (3, 9), (-8, 8)),
             ((-13, 5), (-17, -1), (-12, -8), (-2, -7), (6, -8), (16, -5), (14, 2), (17, 7), (5, 10), (-6, 9)),
             ((-16, 6), (-13, -3), (-8, -9), (1, -7), (9, -8), (13, -2), (16, 4), (8, 8), (-1, 10), (-9, 7))][t]

    def tete(m):
        m.polygon(P_(crane), fill=255)
        for i, (x, y, a) in enumerate((((-14, -3, -3.1), (-11, -7, -2.6), (11, -7, -.95), (14, -3, -.5), (15, 3, -.1)), ((-15, 0, -2.9), (-11, -7, -2.3), (11, -7, -.55), (15, -2, -.1)), ((-15, 1, -2.6), (-11, -8, -2.0), (10, -7, -.7), (15, 2, -.1)))[t]):
            branche(m, *P_([(x, y)])[0], a + tilt, (24, 17, 28, 20, 15)[(i + seed) % 5], 1.5, rng(seed * 10 + i), n=5)
        if t == 1:                                         # des filaments pointus qui pendent de la bouche
            for i in range(4):
                x, y = P_([(-7 + i * 5, 7)])[0]; m.polygon([(x - 1.6, y), (x + 1.6, y), (x + (j - 1) * 1.5 + (i % 2) * 3 - 1, y + 9 + (i * 5) % 7)], fill=255)
    im.alpha_composite(masse(_masque(tete, w, h), seed + 4, mix(CHAIR, (168, 160, 132), .25)))
    if t == 0:                                             # casquette de travers
        d.polygon(P_([(-13, -4), (-10, -12), (3, -13), (9, -7), (9, -4)]), fill=rgba((62, 64, 78)), outline=rgba(INK)); d.polygon(P_([(6, -6), (17, -5), (16, -2), (6, -3)]), fill=rgba((38, 40, 52)), outline=rgba(INK)); d.line(P_([(-9, -11), (2, -12)]), fill=rgba((112, 116, 130)))
    elif t == 1:                                           # foulard à pois, noué sous le menton
        d.polygon(P_([(-16, 4), (-15, -7), (-5, -13), (8, -12), (16, -4), (15, 4), (10, -4), (0, -7), (-9, -4)]), fill=rgba((156, 50, 48)), outline=rgba(INK))
        d.point(P_([(-12, -4), (-6, -9), (1, -10), (8, -8), (12, -3)]), fill=rgba((240, 214, 160))); d.polygon(P_([(13, 3), (22, 6), (17, 12), (12, 7)]), fill=rgba((126, 38, 42)), outline=rgba(INK))
    else:                                                  # quelques mèches grasses
        for i, x in enumerate((-14, -11, 12)):
            d.line(P_([(x * .7, -7), (x, 0), (x + (i % 3 - 1) * 2, 11 + i % 3 * 3)]), fill=rgba((44, 34, 36)))
    d.polygon(P_([(-7, 2), (-2, 0), (3, 3), (8, 1), (6, 6), (0, 7), (-5, 5)]), fill=rgba((16, 10, 14)))                       # la bouche, de travers
    d.line(P_([(-1, 1), (0, 6)]), fill=rgba(CHAIR_D)); d.polygon(P_([(5, -4), (9, -5), (9, -2), (6, -1)]), fill=rgba((16, 10, 14))); d.point(P_([(-7, -2)]), fill=rgba((16, 10, 14)))
    return outline(im)


TENUES = ((68, 80, 98), (118, 62, 52), (88, 94, 64), (138, 108, 62), (88, 74, 94))


def infecte(seed, t=0.0, pose='debout', flip=False, vif=5):
    s = _infecte(seed, int(t * vif + seed) % 4, pose, TENUES[seed % 5])
    return s.transpose(FLIP) if flip else s


def poser(img, spr, x, y, k=1.0, ombre=True, sombre=0.0, rim=None):
    """Pose un infecté, pieds en (x, y), à l'échelle k ; sombre 0..1 = enfoncé dans la nuit."""
    if rim:
        spr = rim_light(spr, *rim)
    if sombre:
        a = np.array(spr).astype(np.float32); a[:, :, :3] = a[:, :, :3] * (1 - sombre) + np.array((16, 14, 28)) * sombre; spr = Image.fromarray(a.astype(np.uint8))
    if k != 1.0:
        spr = spr.resize((int(spr.width * k), int(spr.height * k)), Image.NEAREST)
    if ombre:
        ground_shadow(img, x, y, 30 * k)
    lay = new(img.width, img.height); lay.paste(spr, (int(x - spr.width / 2), int(y - spr.height * 112 / 116))); img.alpha_composite(lay)


def herbie(t=0.0, mat=8, regard=0, clin=False, roule=0.0, led=True, sale=0.0):
    """Herbie, le petit robot à caméra. Toile 44x46, chenilles posées à y=44."""
    im = new(44, 46); d = ImageDraw.Draw(im)
    s = math.sin(t * 5) * 1.6
    d.line([10, 24, 8 + s * .5, 14], fill=rgba((90, 96, 110))); d.line([8 + s * .5, 14, 7 + s, 5], fill=rgba((90, 96, 110)))
    d.rectangle([6 + s, 3, 8 + s, 5], fill=rgba(RED if led else (90, 34, 44)))
    y = 23 - mat
    d.rectangle([22, y, 25, 24], fill=rgba((108, 118, 134))); d.line([22, y, 22, 24], fill=rgba((176, 188, 204)))
    d.rounded_rectangle([14, y - 11, 35, y + 2], radius=3, fill=rgba((204, 212, 222))); d.rectangle([15, y - 2, 34, y + 1], fill=rgba((150, 160, 178))); d.line([16, y - 10, 33, y - 10], fill=rgba((246, 250, 254)))
    d.rectangle([12, y - 9, 14, y - 1], fill=rgba((92, 100, 116)))
    lx = 28 + regard
    d.ellipse([lx - 6, y - 11, lx + 6, y + 1], fill=rgba((38, 40, 56))); d.ellipse([lx - 4, y - 9, lx + 4, y - 1], fill=rgba((44, 92, 150)))
    if clin:
        d.rectangle([lx - 4, y - 9, lx + 4, y - 3], fill=rgba((150, 160, 178))); d.line([lx - 4, y - 3, lx + 4, y - 3], fill=rgba((60, 66, 84)))
    else:
        d.ellipse([lx - 2, y - 7, lx + 2, y - 3], fill=rgba((18, 26, 48))); d.rectangle([lx - 3, y - 8, lx - 2, y - 7], fill=rgba((236, 250, 255))); d.point((lx + 2, y - 3), fill=rgba((130, 196, 240)))
    d.rounded_rectangle([6, 23, 38, 35], radius=3, fill=rgba(ORANGE)); d.line([8, 24, 36, 24], fill=rgba((255, 206, 118))); d.rectangle([7, 31, 37, 34], fill=rgba((176, 92, 36)))
    d.rectangle([10, 26, 16, 29], fill=rgba((250, 244, 230))); d.line([13, 26, 13, 29], fill=rgba(RED)); d.line([11, 27, 15, 27], fill=rgba(RED))
    for x in (22, 26, 30):
        d.line([x, 27, x, 30], fill=rgba((120, 62, 34)))
    d.rounded_rectangle([3, 33, 41, 44], radius=5, fill=rgba((44, 46, 60))); d.line([7, 34, 37, 34], fill=rgba((96, 102, 120)))
    for i, x in enumerate((9, 22, 35)):
        d.ellipse([x - 4, 35, x + 4, 43], fill=rgba((104, 112, 130))); d.ellipse([x - 2, 37, x + 2, 41], fill=rgba((62, 68, 84)))
        a = roule * .35 + i
        d.point((x + 2.6 * math.cos(a), 39 + 2.6 * math.sin(a)), fill=rgba((226, 232, 242)))
    for i in range(10):
        x = 5 + (i * 4 - roule) % 35
        d.point((x, 44), fill=rgba((120, 126, 144)))
    if sale:
        salir(im, CHAIR, .70 - .25 * sale, 5, 9, bord=False)
    return outline(im)


@lru_cache(None)
def _geant(o):
    """La tête géante de la fosse, à plat, en gros pixels : des orbites vides, une bouche sans dents. o = ouverture 0..1. Toile 66x94."""
    T0, T1, T2, T3, N = (212, 190, 158), (164, 142, 116), (114, 94, 84), (68, 52, 58), (22, 14, 22)
    im = new(66, 94); d = ImageDraw.Draw(im)
    P_ = lambda pts: [tuple(p) for p in face.courbe(pts)]
    tete = [(14, 8), (24, 3), (31, 6), (44, 2), (57, 11), (63, 24), (59, 34), (64, 48), (58, 62), (60, 73), (48, 88), (36, 92), (22, 89), (10, 77), (9, 63), (2, 52), (7, 38), (2, 24)]
    d.polygon(tete, fill=rgba(T1))
    m = _masque(lambda q: q.polygon(tete, fill=255), 66, 94)
    om = new(66, 94); od = ImageDraw.Draw(om)
    od.polygon(P_([(46, 2), (64, 20), (64, 60), (56, 80), (40, 94), (46, 76), (54, 58), (55, 34), (50, 16)]), fill=rgba(T2))                     # côté dans l'ombre
    od.polygon(P_([(4, 60), (13, 72), (22, 88), (30, 94), (12, 92), (0, 70)]), fill=rgba(T2))
    od.polygon(P_([(16, 10), (30, 6), (38, 9), (33, 15), (20, 18), (12, 26), (10, 20)]), fill=rgba(T0)); od.ellipse([10, 52, 18, 60], fill=rgba(T0)); od.ellipse([44, 50, 51, 56], fill=rgba(mix(T1, T0, .5)))
    for pts in ([(10, 28), (20, 22), (31, 25), (42, 21), (54, 27)], [(14, 21), (25, 17), (36, 19), (48, 15)], [(30, 26), (28, 32), (31, 38)], [(6, 44), (10, 52), (9, 62)], [(58, 42), (54, 52), (56, 62)], [(20, 80), (30, 86), (42, 82)]):
        od.line(P_(pts)[:-10] if False else [tuple(p) for p in face.courbe(pts, ferme=False)], fill=rgba(T3))
    for (x, y, q) in ((8, 36, 3), (57, 34, 3), (25, 12, 2), (47, 78, 3), (15, 70, 3), (52, 66, 2)):                                                 # nodules
        od.ellipse([x - q, y - q, x + q, y + q], fill=rgba(T2)); od.ellipse([x - q, y - q, x + q - 2, y + q - 2], fill=rgba(T0))
    for x0, x1 in ((10, 28), (37, 55)):                                                                                                            # orbites vides
        od.ellipse([x0 - 2, 29, x1 + 2, 50], fill=rgba(T2)); od.ellipse([x0, 31, x1, 50], fill=rgba(T3)); od.ellipse([x0 + 1, 34, x1 - 1, 49], fill=rgba(N))
        od.arc([x0 - 1, 31, x1 + 1, 52], 30, 150, fill=rgba(T0)); od.line([x0 - 1, 31, x1 - 2, 28], fill=rgba(T3), width=2)
    od.polygon([(30, 42), (35, 42), (38, 57), (27, 57)], fill=rgba(T2)); od.line([30, 42, 28, 56], fill=rgba(T0)); od.rectangle([28, 56, 30, 58], fill=rgba(N)); od.rectangle([35, 56, 37, 58], fill=rgba(N))
    rx, ry, my = 11 + 3 * o, 2 + 12 * o, 73 + 1 * o
    od.ellipse([33 - rx - 2, my - ry - 2, 33 + rx + 2, my + ry + 2], fill=rgba(T3)); od.ellipse([33 - rx, my - ry, 33 + rx, my + ry], fill=rgba(N))
    od.arc([33 - rx - 2, my - ry - 1, 33 + rx + 2, my + ry + 3], 30, 150, fill=rgba(T0))
    if o > .3:
        for x, w_ in ((25, 1), (30, 2), (38, 1), (42, 1)):                                                                                         # filaments tendus
            e = ry * math.sqrt(max(0, 1 - ((x - 33) / rx) ** 2))
            od.line([x, my - e, x + 1, my + e], fill=rgba(T2), width=w_)
    a = np.array(om); a[np.asarray(m) == 0] = 0
    im.alpha_composite(Image.fromarray(a))
    for x0, y0, x1, y1, x2, y2 in ((14, 8, 20, 16, 17, 24), (57, 11, 50, 17, 54, 26), (9, 63, 16, 66, 14, 74), (60, 73, 52, 72, 50, 80)):      # le crâne se fend
        ImageDraw.Draw(im).line([x0, y0, x1, y1, x2, y2], fill=rgba(N))
    out = new(126, 134)                                                 # du bois mort lui sort du crâne et des tempes
    bm = _masque(lambda q: [branche(q, 30 + x, 34 + y, a, L, 3.2, rng(300 + i), n=5) for i, (x, y, a, L) in enumerate(((10, 12, -2.3, 40), (24, 6, -1.8, 34), (45, 5, -1.2, 40), (58, 14, -.7, 38), (3, 30, -2.9, 26), (62, 34, -.2, 26), (6, 66, 2.7, 22), (61, 70, .4, 22)))], 126, 134)
    bo = new(126, 134, rgba(T3)); bo.putalpha(bm); out.alpha_composite(bo); lu = Image.fromarray(np.roll(np.asarray(bm), (1, 1), (0, 1))); a = np.array(out); a[(np.asarray(bm) > 0) & (np.asarray(lu) == 0), :3] = T2
    out = Image.fromarray(a); out.alpha_composite(outline(im, (18, 12, 24, 255), diag=True), (30, 34))
    return outline(out, (18, 12, 24, 255), diag=True)


def geant(img, x, y, larg, o=.5, clair=1.0):
    """Pose la tête géante, centre (x, y), large de `larg` pixels ; clair 0..1 = sortie de l'ombre."""
    g = _geant(round(o * 4) / 4)
    k = larg / 66
    g = g.resize((max(4, int(126 * k)), max(6, int(134 * k))), Image.NEAREST)
    if clair < 1:
        a = np.array(g).astype(np.float32); a[:, :, :3] = a[:, :, :3] * clair + np.array((14, 8, 18)) * (1 - clair); g = Image.fromarray(a.astype(np.uint8))
    lay = new(img.width, img.height); lay.paste(g, (int(x - 63 * k), int(y - 81 * k))); img.alpha_composite(lay)


def neige_ecran(t, w=W, h=H, k=1.0):
    r = np.random.RandomState(int(t * 24))
    v = (r.rand(h // 2 + 1, w // 2 + 1).repeat(2, 0).repeat(2, 1)[:h, :w] * 150 * k + 14)
    v[int(t * 170) % h:][:14] *= 1.5
    a = np.zeros((h, w, 4), np.uint8); a[:, :, 3] = 255
    for i, q in enumerate((.86, 1.0, .98)):
        a[:, :, i] = np.clip(v * q, 0, 235)
    return Image.fromarray(a)


def camera(img, layer, t, heure, teinte=(.94, 1.03, .92), rec=True):
    """Ce que voit Herbie : image de caméra (teinte, lignes, bande qui roule) et habillage REC."""
    a = np.array(img).astype(np.float32)
    y = a[:, :, :3].mean(2, keepdims=True)
    a[:, :, :3] = np.clip((a[:, :, :3] * .78 + y * .22) * np.array(teinte) + 5, 0, 255)
    im = fx.magnetic(Image.fromarray(a.astype(np.uint8)), t)
    fx.crt(im, (0, 0, W, H), t)
    d = DR(layer)
    for (x, y_, sx, sy) in ((12, 40, 1, 1), (W - 12, 40, -1, 1), (12, H - 40, 1, -1), (W - 12, H - 40, -1, -1)):
        d.line([x, y_, x + 12 * sx, y_], fill=(232, 244, 236, 220)); d.line([x, y_, x, y_ + 12 * sy], fill=(232, 244, 236, 220))
    if rec and int(t * 2) % 2 == 0:
        d.ellipse([18, 47, 23, 52], fill=rgba(RED))
    s = heure + int(t * 1.0)
    paste(layer, text_img("REC", (236, 244, 238), shadow=(16, 20, 24)), 26, 43)
    paste(layer, text_img(f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}", (236, 244, 238), shadow=(16, 20, 24)), 114, 43)
    return im


@lru_cache(None)
def izba(seed, w=80, h=96, col=(104, 80, 66), chairs=1, lum=False):
    """Maison de rondins, au toit enneigé ou rongé par la chair. Sol à y = h."""
    im = new(w, h); toit = int(h * .42)
    mur = matiere('bois', w - 12, h - toit, col, seed, taille=7)
    im.paste(mur, (6, toit)); ombrer(im, (6, toit, w - 6, h), 'haut', .6, 16)
    d = ImageDraw.Draw(im)
    tt = matiere('planches', w, toit + 6, mix(col, (56, 50, 78), .6), seed + 1, taille=6)
    _coller(im, tt, _masque(lambda m: m.polygon([(0, toit + 4), (w // 2, 2), (w - 1, toit + 4)], fill=255), w, toit + 6))
    d.line([(0, toit + 3), (w // 2, 1), (w - 1, toit + 3)], fill=rgba((206, 212, 232)), width=3)
    d.rectangle([w // 2 + 10, 4, w // 2 + 17, 20], fill=rgba((92, 62, 60))); d.line([w // 2 + 9, 4, w // 2 + 18, 4], fill=rgba((206, 212, 232)), width=2)
    x = w // 2 - 10
    d.rectangle([x - 2, toit + 14, x + 21, toit + 34], fill=rgba((66, 48, 44))); d.rectangle([x, toit + 16, x + 19, toit + 32], fill=rgba((255, 196, 104) if lum else (18, 20, 34)))
    d.line([x + 9, toit + 16, x + 9, toit + 32], fill=rgba((66, 48, 44))); d.line([x, toit + 24, x + 19, toit + 24], fill=rgba((66, 48, 44)))
    if chairs:
        q = racines(w, h, seed + 40, 3).copy()                         # la chair monte le long d'un mur, sans avaler la maison
        a = np.array(q).astype(np.float32); a[:, :, :3] = a[:, :, :3] * .62 + np.array((40, 22, 40)) * .38
        a[:int(h * .52), :, 3] = 0; im.alpha_composite(Image.fromarray(a.astype(np.uint8)))
    return outline(im)


def collines(img, y, amp, col, seed, neige=.5, w=W):
    """Une ligne de montagnes enneigées, éclairée d'un côté."""
    b = bruit(w, 8, 46, seed, 4)[3]
    c = y - (b - .5) * amp * 2
    yy, xx = np.mgrid[0:H, 0:w]
    m = yy >= c[None]
    n = bruit(w, H, 16, seed + 3, 3)
    pr = np.clip(yy - c[None], 0, None); g_ = np.gradient(gaussian_filter(c, 2))
    pente = g_[np.clip(xx + (pr * .55 * np.sign(np.sin(xx * .09 + seed))).astype(int), 0, w - 1)] * .20 + (np.abs((pr * .5 + n * 30) % 9 - 4.5) - 2.2) * .035
    v = np.clip(.42 + pente + (n - .5) * .55 + np.clip(1 - (yy - c[None]) / (amp * 1.1), 0, 1) * neige, 0, .99)
    t = en_couleurs(v.astype(np.float32), col, 7, eclat=.75, clair=(244, 248, 255))
    t.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
    img.alpha_composite(t)


# ============================================================ les lieux
# ---- la cuisine du fermier (accroche)
@lru_cache(None)
def cuisine():
    im = new(W, H)
    im.paste(matiere('papier', W, 236, (142, 116, 82), 4, taille=16), (0, 0)); im.paste(matiere('planches', W, 62, (112, 78, 54), 6, taille=11), (0, 182))
    d = DR(im)
    d.rectangle([0, 178, W, 183], fill=rgba((84, 56, 42))); d.line([0, 178, W, 178], fill=rgba((166, 122, 84)))
    salir(im, (74, 58, 50), .60, 8, 30); fissures(im, 3, 4, (0, 80, W, 178), 34); ombrer(im, (0, 0, W, 236), 'haut', .7, 60)
    d.rectangle([134, 104, 172, 156], fill=rgba((92, 62, 44))); d.rectangle([137, 107, 169, 153], fill=rgba((26, 40, 72)))                            # fenêtre sur la neige
    d.rectangle([137, 138, 169, 153], fill=rgba((112, 134, 176))); d.line([153, 107, 153, 153], fill=rgba((92, 62, 44)), width=2); d.line([137, 128, 169, 128], fill=rgba((92, 62, 44)), width=2)
    im.paste(sol('planches', 84, (96, 68, 50), 3), (0, 236))
    return im


@lru_cache(None)
def _buste(sc, qui, humeur='inquiet'):
    h = face.humeur(humeur); h.pop('tremble'); h.pop('souffle')
    return face.visage(scale=sc, w=110, h=130, ox=55, oy=44, yaw=0, regard=(.1, -.2), **{**h, **face.LUMIERES['dessous']}, **{'fermier': FERMIER}[qui])


def table_lampe(im, y=236, lum=1.0, t=0.0):
    d = DR(im)
    im.alpha_composite(matiere('bois', 150, 12, (142, 96, 60), 5, taille=6), (15, y)); d.line([15, y, 164, y], fill=rgba((216, 160, 104))); d.rectangle([15, y + 11, 164, y + 13], fill=rgba((56, 36, 32)))
    im.alpha_composite(matiere('planches', 12, 70, (104, 70, 48), 2, taille=6), (22, y + 13)); im.alpha_composite(matiere('planches', 12, 70, (104, 70, 48), 3, taille=6), (146, y + 13))
    d.rectangle([128, y - 8, 142, y], fill=rgba((92, 66, 48))); d.line([130, y - 8, 140, y - 8], fill=rgba((196, 146, 84)))                            # lampe à pétrole
    d.ellipse([128, y - 26, 142, y - 6], fill=(255, 224, 150, 120)); d.rectangle([132, y - 32, 138, y - 25], fill=rgba((92, 66, 48)))
    f = 7 + 1.5 * math.sin(t * 13) * lum
    d.polygon([(132, y - 9), (135, y - 10 - f), (138, y - 9)], fill=rgba((255, 236, 170) if lum > .4 else (255, 150, 70)))
    glow(im, 135, y - 13, 34, AMBER, .8 * lum)


# ---- le lac gelé
@lru_cache(None)
def baikal():
    s = ciel((14, 18, 46), (66, 66, 118), (206, 136, 132), 7, .8, (150, 112, 150)).copy()
    collines(s, 176, 40, (104, 110, 158), 5, .55); collines(s, 200, 20, (62, 72, 116), 9, .5)
    g = np.clip(.52 + (bruit(W, 100, 9, 3, 3, 5.0) - .5) * .5, 0, .99)
    v = 1 - np.abs(2 * bruit(W, 100, 26, 8, 3, 2.4) - 1)
    g = np.where(v > .955, .92, np.where(v > .93, .30, g))                                                                                           # fractures de la glace
    s.paste(en_couleurs(np.clip(g, 0, .99).astype(np.float32), (92, 124, 168), 8, eclat=.8), (0, 220))
    rive = _masque(lambda m: m.polygon([(0, 256), (30, 250), (70, 256), (110, 252), (150, 258), (W, 250), (W, H), (0, H)], fill=255))
    _coller(s, matiere('terre', W, H, (178, 190, 218), 5, contraste=.6, eclat=.6), rive)
    ombrer(s, (0, 256, W, H), 'bas', .6, 50)
    b = new(W, H); d = ImageDraw.Draw(b)                                                                                                               # mirador
    for x0, x1 in ((126, 132), (162, 156)):
        d.line([x0, 256, x1, 150], fill=rgba((72, 60, 60)), width=3)
    for y in (170, 196, 222):
        d.line([128, y, 160, y + 14], fill=rgba((58, 48, 52)), width=2); d.line([160, y, 128, y + 14], fill=rgba((84, 70, 66)), width=2)
    b.paste(matiere('planches', 46, 26, (104, 82, 66), 4, taille=6), (121, 126)); d.rectangle([126, 116, 162, 128], fill=rgba((20, 22, 36)))
    d.polygon([(116, 116), (144, 98), (172, 116)], fill=rgba((66, 60, 76))); d.line([(116, 115), (144, 97), (172, 115)], fill=rgba((224, 232, 250)), width=3)
    return s, outline(b)


# ---- la tente du poste de contrôle
@lru_cache(None)
def tente(nuit=False):
    x = np.arange(W)[None]; b = bruit(W, 252, 60, 3, 2, .3)
    v = .50 + .15 * np.sin((x + b * 70) * .17) + (bruit(W, 252, 3, 4, 1) - .5) * .08
    im = new(W, H)
    im.paste(en_couleurs(np.clip(v, 0, .99).astype(np.float32), (104, 112, 86), 8, eclat=.35), (0, 0))
    d = DR(im)
    v2 = np.clip(.42 + .12 * np.sin((x * .6 + np.arange(252)[:, None]) * .22), 0, .99)
    to = en_couleurs(np.broadcast_to(v2, (252, W)).astype(np.float32), (84, 92, 74), 8)
    _coller(im, to.crop((0, 0, W, 110)), _masque(lambda m: m.polygon([(0, 0), (W, 0), (W, 104), (90, 34), (0, 104)], fill=255), W, 110))
    for (a, b_) in (((90, 34), (-2, 105)), ((90, 34), (182, 105))):
        d.line([a, b_], fill=rgba((58, 48, 44)), width=5); d.line([(a[0], a[1] - 2), (b_[0], b_[1] - 2)], fill=rgba((146, 116, 84)))
    d.rectangle([87, 0, 93, 36], fill=rgba((92, 72, 56)))
    ex = _masque(lambda m: m.polygon([(6, 252), (12, 132), (34, 112), (54, 134), (60, 252)], fill=255))                                                # l'ouverture sur la nuit
    d.polygon([(2, 252), (9, 129), (34, 107), (57, 130), (64, 252)], fill=rgba((60, 62, 52)))
    de = ciel((10, 14, 36), (34, 44, 84), (96, 98, 140), 4, .6).copy(); collines(de, 214, 14, (70, 82, 124), 3, .6)
    ImageDraw.Draw(de).rectangle([0, 232, W, H], fill=rgba((150, 164, 200)))
    _coller(im, de, ex)
    im.paste(sol('planches', 68, (104, 84, 64), 5, taille=12), (0, 252)); salir(im, (178, 190, 214), .66, 9, 16, (0, 254, 90, H), .7)
    if not nuit:
        d.rectangle([82, 112, 170, 178], fill=rgba((66, 46, 38))); im.paste(matiere('platre', 82, 60, (176, 128, 84), 6, contraste=1.4), (85, 115))      # le tableau de liège
        for i, (px, py) in enumerate(((90, 119), (106, 118), (122, 120), (94, 138), (112, 139), (100, 157), (118, 157))):
            d.rectangle([px, py, px + 12, py + 15], fill=rgba((226, 216, 190))); d.rectangle([px + 2, py + 2, px + 10, py + 10], fill=rgba((90, 74, 66))); d.ellipse([px + 4, py + 3, px + 8, py + 8], fill=rgba((190, 158, 130)))
        d.rectangle([140, 122, 162, 148], fill=rgba((214, 208, 180))); d.polygon([(146, 126), (156, 130), (150, 145), (148, 140)], fill=rgba((90, 146, 190)))
        im.alpha_composite(matiere('bois', 96, 8, (132, 96, 64), 7, taille=8), (78, 212)); d.line([78, 212, 173, 212], fill=rgba((206, 160, 112)))
        for q in (84, 162):
            d.line([q, 220, q - 6, 254], fill=rgba((74, 52, 42)), width=3); d.line([q - 6, 220, q, 254], fill=rgba((110, 78, 56)), width=2)
        im.alpha_composite(outline(matiere('metal', 28, 18, (88, 100, 86), 4, taille=30)), (142, 194)); d.rectangle([146, 198, 154, 205], fill=rgba((34, 60, 50))); d.ellipse([159, 199, 165, 205], fill=rgba((196, 200, 180)))   # radio
        d.line([166, 194, 172, 160], fill=rgba((150, 160, 170)))
        d.polygon([(100, 211), (136, 211), (130, 206), (104, 206)], fill=rgba((226, 216, 190)))
    for (cx, cy, w_, h_, sd) in ((148, 236, 34, 22, 3), (142, 218, 26, 19, 4)) if nuit else ((152, 238, 30, 22, 3),):
        c = matiere('planches', w_, h_, (116, 100, 66), sd, taille=8); q = ImageDraw.Draw(c); q.rectangle([0, 0, w_ - 1, h_ - 1], outline=rgba((74, 60, 44))); q.line([0, 0, w_, h_], fill=rgba((92, 76, 52)))
        im.alpha_composite(outline(c), (cx, cy))
    ombrer(im, (0, 0, W, 252), 'haut', .5, 70)
    return im


def ampoule(im, t, lum=1.0, x=96, y=62):
    """L'ampoule nue qui se balance ; rend sa position pour eclairer()."""
    a = math.sin(t * 1.5) * .16
    bx, by = x + math.sin(a) * 34, y - 30 + math.cos(a) * 34
    d = DR(im)
    d.line([x, 18, bx, by], fill=rgba((30, 28, 34))); d.polygon([(bx - 9, by + 5), (bx - 3, by - 2), (bx + 3, by - 2), (bx + 9, by + 5)], fill=rgba((66, 84, 74)))
    d.ellipse([bx - 3, by + 4, bx + 3, by + 10], fill=rgba((255, 240, 190) if lum > .3 else (92, 80, 70)))
    if lum > .1:
        glow(im, bx, by + 8, 26, AMBER, .8 * lum); faisceau(im, bx, by + 8, math.pi / 2 - a, 210, .62, AMBER, .22 * lum, 7)
    return bx, by + 12


# ---- le périmètre, à l'aube
@lru_cache(None)
def perimetre():
    s = ciel((112, 134, 160), (190, 190, 190), (246, 206, 164), 11, .7, (222, 204, 196)).copy()
    collines(s, 186, 30, (150, 156, 176), 14, .4); collines(s, 206, 14, (122, 126, 144), 15, .3)
    loin = new(W, H)
    for (x, sd, k) in ((92, 3, .42), (128, 5, .52), (60, 7, .36), (156, 9, .44)):
        h_ = izba(sd, chairs=1); h_ = h_.resize((int(h_.width * k), int(h_.height * k)), Image.NEAREST); loin.alpha_composite(h_, (int(x - h_.width / 2), 226 - h_.height))
    a = np.array(loin).astype(np.float32); a[:, :, :3] = a[:, :, :3] * .66 + np.array((150, 148, 162)) * .34; s.alpha_composite(Image.fromarray(a.astype(np.uint8)))
    s.paste(sol('terre', 98, (150, 132, 108), 6, recul=.8), (0, 222))
    salir(s, (222, 226, 236), .54, 7, 18, (0, 226, W, H), .95, 2.2)
    d = DR(s); d.polygon([(118, 223), (124, 223), (120, H), (40, H)], fill=(112, 88, 72, 130))                                                       # le chemin
    return s


def barbeles(im, y=196, portail=0.0):
    d = DR(im)
    for x in (4, 48, 134, 176):
        d.rectangle([x - 2, y - 14, x + 2, 262], fill=rgba((78, 60, 52))); d.line([x - 2, y - 14, x - 2, 262], fill=rgba((150, 118, 92)))
    for (x0, x1) in ((0, 48), (134, W)):
        for k in range(4):
            yy = y - 8 + k * 15
            d.line([x0, yy, (x0 + x1) / 2, yy + 3], fill=rgba((92, 92, 104))); d.line([(x0 + x1) / 2, yy + 3, x1, yy], fill=rgba((92, 92, 104)))
            for x in range(x0 + 5, x1, 9):
                d.line([x - 2, yy - 1, x + 2, yy + 4], fill=rgba((170, 172, 184)))
    d.rectangle([138, 206, 176, 232], fill=rgba((40, 34, 36))); d.rectangle([139, 207, 175, 231], fill=rgba((236, 190, 54)))
    im.alpha_composite(text_img("610", INK), (149, 208)); d.polygon([(157, 220), (164, 230), (150, 230)], fill=rgba(INK)); d.line([157, 223, 157, 227], fill=rgba((236, 190, 54)))


# ---- la rue du village
@lru_cache(None)
def rue():
    s = ciel((30, 28, 48), (84, 70, 92), (168, 122, 108), 21, .9, (132, 100, 112)).copy()
    collines(s, 190, 22, (92, 80, 108), 24, .2)
    d = DR(s)
    s.paste(sol('terre', 116, (120, 90, 76), 4, recul=.8), (0, 204)); _coller(s, chair(W, H, 6, mix(CHAIR, (110, 80, 76), .35)), _masque(lambda m: (m.polygon([(0, 214), (60, 206), (30, 250), (0, 300)], fill=255), m.polygon([(W, 212), (122, 206), (150, 246), (W, 290)], fill=255))))
    for (x, y, sd, k) in ((84, 212, 21, .36), (108, 212, 22, .40), (48, 224, 23, .85), (140, 226, 24, .95), (2, 262, 25, 1.7), (182, 268, 26, 1.8)):
        h_ = izba(sd); h_ = h_.resize((int(h_.width * k), int(h_.height * k)), Image.NEAREST)
        lay = new(W, H); lay.paste(h_, (int(x - h_.width / 2), y - h_.height)); s.alpha_composite(lay)
    s.alpha_composite(racines(W, 60, 71, 9), (0, H - 60))
    return s


# ---- la salle à manger des infectés
@lru_cache(None)
def salle():
    im = new(W, H)
    im.paste(matiere('bois', W, 236, (106, 84, 68), 9, taille=13), (0, 0)); salir(im, (58, 46, 48), .56, 3, 26); ombrer(im, (0, 0, W, 236), 'haut', .75, 80)
    d = DR(im)
    d.rectangle([12, 96, 46, 140], fill=rgba((62, 44, 40))); d.rectangle([15, 99, 43, 137], fill=rgba((64, 70, 96))); d.line([29, 99, 29, 137], fill=rgba((62, 44, 40)), width=2); d.line([15, 118, 43, 118], fill=rgba((62, 44, 40)), width=2)
    d.rectangle([140, 90, 164, 118], fill=rgba((120, 88, 52))); d.rectangle([143, 93, 161, 115], fill=rgba((186, 160, 120))); d.ellipse([148, 97, 156, 106], fill=rgba((96, 70, 62)))         # portrait de famille
    im.paste(sol('planches', 84, (84, 62, 52), 8), (0, 236))
    for (h_, sd, n_, se, y_) in ((112, 82, 4, 'haut', 0), (70, 84, 4, 'bas', 170), (40, 88, 6, 'bas', H - 40)):
        q = np.array(racines(W, h_, sd, n_, se)).astype(np.float32); q[:, :, :3] = q[:, :, :3] * .58 + np.array((52, 24, 34)) * .30; im.alpha_composite(Image.fromarray(q.astype(np.uint8)), (0, y_))
    return im


def assiette(im, x, y, r, plein=0.0, seed=1):
    d = DR(im)
    d.ellipse([x - r, y - r * .30 + 2, x + r, y + r * .30 + 2], fill=(10, 6, 14, 150))
    d.ellipse([x - r, y - r * .30, x + r, y + r * .30], fill=rgba((150, 156, 176))); d.ellipse([x - r, y - r * .32, x + r, y + r * .26], fill=rgba((232, 232, 226)))
    d.ellipse([x - r * .70, y - r * .20, x + r * .70, y + r * .16], fill=rgba((196, 200, 208))); d.arc([x - r * .86, y - r * .27, x + r * .86, y + r * .21], 0, 360, fill=rgba((86, 118, 176)))
    if plein > 0:
        ton = mix(CHAIR, (206, 178, 128), .5); rr = rng(seed)
        for i in range(max(1, int(9 * plein))):                       # des écailles sèches et anguleuses
            a_ = i * 2.4; q = r * .50 * math.sqrt((i + .5) / 9); L = r * rr.uniform(.13, .22); an = rr.uniform(-.7, .7)
            xx, yy = x + math.cos(a_) * q, y - r * .03 + math.sin(a_) * q * .28
            pts = [(xx - L, yy + L * an * .3), (xx - L * .3, yy - L * .42), (xx + L * .35, yy - L * .22), (xx + L * 1.1, yy - L * an * .4), (xx + L * .2, yy + L * .35)]
            im.alpha_composite(masse(_masque(lambda m: m.polygon(pts, fill=255), im.width, im.height), seed + i, ton))


# ---- la place du puits
@lru_cache(None)
def place():
    s = ciel((10, 12, 34), (40, 38, 78), (112, 80, 112), 31, .9, (96, 80, 128)).copy()
    glow(s, 128, 92, 60, (255, 226, 190), .6); d = DR(s)
    d.ellipse([110, 74, 146, 110], fill=rgba((250, 230, 200)))
    for (x, y, q) in ((122, 86, 4), (134, 98, 5), (130, 82, 2), (119, 98, 3)):
        d.ellipse([x - q, y - q, x + q, y + q], fill=rgba((214, 184, 160)))
    collines(s, 186, 20, (66, 62, 100), 33, .2)
    for (x, y, sd, k) in ((24, 222, 34, .95), (88, 214, 35, .55), (160, 224, 36, 1.0)):
        h_ = izba(sd, col=(70, 60, 78)); h_ = h_.resize((int(h_.width * k), int(h_.height * k)), Image.NEAREST)
        lay = new(W, H); lay.paste(h_, (int(x - h_.width / 2), y - h_.height)); s.alpha_composite(lay)
    s.paste(sol('terre', 106, (96, 78, 86), 9, recul=.8), (0, 214))
    v = 1 - np.abs(2 * bruit(W, 106, 24, 41, 3, 2.4) - 1)
    _coller(s, chair(W, 106, 9, mix(CHAIR, (110, 80, 96), .35)), Image.fromarray(((v > .80) * 255).astype(np.uint8)), 0, 214)
    return s


@lru_cache(None)
def puits():
    im = new(64, 70); d = ImageDraw.Draw(im)
    d.line([10, 44, 12, 8], fill=rgba((84, 62, 56)), width=3); d.line([54, 44, 52, 8], fill=rgba((84, 62, 56)), width=3)
    _coller(im, matiere('planches', 64, 20, (92, 74, 76), 3, taille=6), _masque(lambda m: m.polygon([(2, 14), (32, 0), (62, 14), (58, 18), (6, 18)], fill=255), 64, 20))
    d.rectangle([14, 20, 50, 22], fill=rgba((122, 92, 72))); d.line([32, 22, 32, 38], fill=rgba((190, 170, 130)))
    _coller(im, matiere('pierre', 64, 30, (122, 120, 136), 7, taille=8), _masque(lambda m: (m.rectangle([5, 6, 59, 22], fill=255), m.ellipse([5, 14, 59, 29], fill=255)), 64, 30), 0, 40)
    d.ellipse([5, 38, 59, 53], fill=rgba((158, 156, 170))); d.ellipse([10, 40, 54, 51], fill=rgba((12, 10, 20)))
    return outline(im)


# ---- la fosse
@lru_cache(None)
def fosse_bg():
    s = ciel((26, 16, 32), (78, 44, 56), (168, 92, 72), 51, 1.0, (120, 66, 70)).copy()
    collines(s, 176, 22, (74, 48, 66), 53, .1)
    d = DR(s)
    for (x, y, sd, k) in ((10, 214, 54, 1.0), (168, 212, 55, 1.05)):
        h_ = izba(sd, col=(84, 60, 58)); h_ = h_.resize((int(h_.width * k), int(h_.height * k)), Image.NEAREST)
        lay = new(W, H); lay.paste(h_, (int(x - h_.width / 2), y - h_.height)); s.alpha_composite(lay)
    s.paste(sol('terre', 116, (118, 84, 72), 8, recul=.7), (0, 204)); fissures(s, 9, 12, (0, 210, W, H), 60, (30, 16, 24), .2)
    for (a, b, w_) in (((44, 214), (62, 132), 6), ((66, 214), (84, 150), 5), ((118, 214), (104, 142), 6), ((140, 214), (150, 160), 5), ((50, 168), (112, 146), 4), ((90, 196), (140, 176), 4)):       # charpente effondrée
        d.line([a, b], fill=rgba((40, 28, 34)), width=w_ + 2); d.line([a, b], fill=rgba((108, 78, 64)), width=w_); d.line([(a[0] - 1, a[1]), (b[0] - 1, b[1])], fill=rgba((156, 114, 88)))
    return s


TROU = (92, 262, 66, 24)


def _dechire(a, b, dy=0, seed=4, n=26):
    """Le contour déchiqueté du trou."""
    r = rng(seed); x, y = TROU[:2]
    return [(x + math.cos(i / n * math.tau) * a * r.uniform(.90, 1.08), y + dy + math.sin(i / n * math.tau) * b * r.uniform(.80, 1.16)) for i in range(n)]


@lru_cache(None)
def _fosse():
    im = fosse_bg().copy(); d = DR(im); x, y, a, b = TROU
    d.polygon(_dechire(a + 7, b + 6), fill=rgba((58, 46, 48)))
    m = _masque(lambda q: (q.polygon(_dechire(a, b), fill=255)))
    _coller(im, matiere('pierre', W, H, (96, 84, 82), 9, taille=11), m)
    d.polygon(_dechire(a - 5, b - 2, 11), fill=rgba((12, 8, 14)))
    pts = _dechire(a, b); d.line(pts[13:] + pts[:1], fill=rgba((164, 140, 118)))
    for x0, y0, x1, y1 in ((36, 246, 60, 262), (60, 238, 72, 256), (122, 240, 108, 258), (150, 250, 130, 266)):                # planches brisées au-dessus du vide
        d.line([x0, y0, x1, y1], fill=rgba((38, 28, 32)), width=6); d.line([x0, y0, x1, y1], fill=rgba((112, 84, 66)), width=4); d.polygon([(x1 - 3, y1 - 2), (x1 + (4 if x1 > x0 else -4), y1 + 6), (x1 + 2, y1 - 1)], fill=rgba((112, 84, 66)))
    return im


def fosse(t, fond=0.0):
    im = _fosse().copy()
    if fond:
        glow(im, TROU[0], TROU[1] + 6, 60, (255, 150, 100), fond)
    return im


def bord_fosse(im):
    """Le bord avant du trou, à reposer devant ce qui en sort."""
    x, y, a, b = TROU
    m = _masque(lambda q: (q.rectangle([0, y, W, H], fill=255), q.polygon(_dechire(a, b), fill=0)))
    _coller(im, fosse(0), m)


@lru_cache(None)
def _polaire():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - 90, (yy - 168) * .86
    th = np.arctan2(dy, dx); r = np.hypot(dx, dy)
    pas = math.tau / 7; r = r * np.cos((th + .3) % pas - pas / 2) / math.cos(pas / 2) * (1 + .05 * np.sin(th * 2 + 1)) + .1            # section anguleuse, taillée à coups de pioche
    return th, r


def puits_noir(t, avance=0.0, lueur=1.0):
    """Vue plongeante dans la fosse : des parois de terre puis de chair, qui s'enfoncent dans le noir."""
    th, r = _polaire()
    prof = 1100.0 / (r + 3)
    te, ch = np.asarray(matiere_tuyau(0)), np.asarray(matiere_tuyau(1))
    u = (np.abs(th) / math.pi * 500 + 5 + np.sin(prof * .05) * 4).astype(int) % 512
    v = (900 - 150 * np.log(r + 6) + avance * 60).astype(int) % 512
    k = np.clip((prof - 13) / 12, 0, 1)[:, :, None]
    a = te[v, u, :3] * (1 - k) + ch[v, u, :3] * k
    lum = np.clip((r - 14) / 95, 0, 1) ** .75 * .95 + .02
    a = a * lum[:, :, None] * np.array((1.0, .94, .90)) * lueur
    anneau = (np.sin(prof * .55 + avance * 2) > .95)[:, :, None]
    a = np.where(anneau, a * .72, a)
    o = np.full((H, W, 4), 255, np.uint8); o[:, :, :3] = np.clip(np.floor(a / 8) * 8, 0, 255)
    im = Image.fromarray(o); im.alpha_composite(_ronces_fosse()); return im


@lru_cache(None)
def _ronces_fosse():
    """Des racines sèches qui dépassent des parois."""
    m = _masque(lambda q: [branche(q, 90 + math.cos(a) * 190, 168 + math.sin(a) * 210, a + math.pi, L, 5, rng(500 + i), n=7) for i, (a, L) in enumerate(((.5, 100), (1.2, 90), (2.0, 120), (2.7, 84), (3.6, 110), (4.4, 100), (5.2, 120), (5.9, 80)))])
    a = np.array(masse(m, 15)).astype(np.float32); a[:, :, :3] *= .55; return Image.fromarray(a.astype(np.uint8))


@lru_cache(None)
def matiere_tuyau(i):
    im = matiere('terre', 512, 512, (120, 110, 106) if i == 0 else (92, 84, 88), 8 + i); fissures(im, 40, 3 + i, None, 90); return salir(im, (70, 58, 58), .60, 5, 34, None, .7)


def spores(img, t, n=36, seed=3, y0=0, col=(255, 218, 170)):
    d = DR(img); r = rng(seed)
    for i in range(n):
        x = (r.uniform(0, W) + math.sin(t * .8 + i) * 9) % W; y = y0 + (r.uniform(0, H - y0) - t * r.uniform(8, 26)) % (H - y0)
        d.point((x, y), fill=rgba(col, int(120 + 100 * math.sin(t * 2 + i))))
        if i % 5 == 0:
            d.rectangle([x, y, x + 1, y + 1], fill=rgba(col, 170))


def buee(img, t, x, y, s=1):
    """Son souffle dans l'air froid."""
    d = DR(img)
    for i in range(9):
        u = (t * .55 + i / 26) % 1
        if u < .42:
            q = 3 + 34 * u
            d.ellipse([x + s * (10 + u * 80) - q, y - u * 26 - q * .6 + i % 3 * 3, x + s * (10 + u * 80) + q, y - u * 26 + q * .6 + i % 3 * 3], fill=(226, 236, 250, int(46 * (1 - u / .42))))


# ============================================================ S1 AVERTISSEMENT, la démangeaison, l'ombre qui change, le Baïkal
class E1:
    dur, apres = 9.9, .4

    def ombre(self, t, k):
        """Un homme à table ; derrière lui, sur le mur, son ombre n'est déjà plus la sienne."""
        im = cuisine().copy(); d = DR(im)
        a0 = -math.pi / 2 + k * 5 / 12 * math.tau                                                   # l'horloge : cinq heures passent
        d.ellipse([20, 104, 46, 130], fill=rgba((70, 46, 38))); d.ellipse([22, 106, 44, 128], fill=rgba((236, 224, 196)))
        for i in range(12):
            d.point((33 + 9 * math.cos(i * math.tau / 12), 117 + 9 * math.sin(i * math.tau / 12)), fill=rgba(INK))
        d.line([33, 117, 33 + 6 * math.cos(a0), 117 + 6 * math.sin(a0)], fill=rgba(INK), width=2); d.line([33, 117, 33 + 9 * math.cos(-math.pi / 2 + k * 5 * math.tau), 117 + 9 * math.sin(-math.pi / 2 + k * 5 * math.tau)], fill=rgba((180, 40, 40)))
        snow_layers(im, t, 5, (138, 108, 168, 138), .3)
        j = (0, 1, 2, 1)[int(t * 7) % 4]
        o = Image.new("L", (W, H), 0); od = ImageDraw.Draw(o)
        cx = 84
        hx, hy = cx + 14 * k, 148 + 8 * k + j * k                                                    # la tête s'affaisse, s'élargit, puis se hérisse
        od.polygon([(hx - 15 - 13 * k, hy + 6), (hx - 13 - 10 * k, hy - 12 + 2 * k), (hx - 4, hy - 19 + 5 * k), (hx + 9, hy - 17 + 2 * k), (hx + 15 + 9 * k, hy - 8), (hx + 14 + 15 * k, hy + 8), (hx + 8, hy + 24), (hx - 10, hy + 24)], fill=255)
        for i, (bx, by, an) in enumerate(((-22, -6, -2.7), (-13, -12, -2.1), (0, -14, -1.5), (13, -13, -1.0), (23, -5, -.5))):
            q = ease(clamp(k * 1.8 - .25 - i * .12))
            if q > .08:
                branche(od, hx + bx, hy + by, an, (44, 58, 40, 62, 46)[i] * q, 4.5 * q + .5, rng(70 + i), n=5)
        od.polygon([tuple(p) for p in face.courbe([(cx - 30, 188), (cx, 168), (cx + 30, 188), (cx + 44, 240), (cx - 44, 240)])], fill=255)
        for i, (x0, y0, p1, p2) in enumerate((((cx - 24), 186, (cx - 50, 160), (cx - 66, 126)), ((cx + 24), 184, (cx + 50, 150), (cx + 44, 104)), ((cx - 14), 176, (cx - 36, 138), (cx - 30, 92)), ((cx + 28), 200, (cx + 62, 188), (cx + 82, 160)), ((cx - 30), 204, (cx - 60, 200), (cx - 78, 176)))):
            q = ease(clamp(k * 2.0 - i * .22))
            if q > .05:
                e = (lerp(x0, p2[0], q) + j, lerp(y0, p2[1], q) + (i + j) % 3)
                membre(od, [(x0, y0), (lerp(x0, p1[0], q), lerp(y0, p1[1], q)), e], 7, 2, 0)
                for f in (-.7, 0, .7):
                    an = math.atan2(e[1] - p1[1], e[0] - p1[0]) + f
                    od.line([e, (e[0] + 11 * q * math.cos(an), e[1] + 11 * q * math.sin(an))], fill=255, width=2)
        a = np.array(im); m = gaussian_filter(np.asarray(o).astype(np.float32) / 255, .8)[:, :, None]
        mur = (np.arange(H) < 238)[:, None, None]
        a[:, :, :3] = np.where(mur, a[:, :, :3] * (1 - m * .80), a[:, :, :3]).astype(np.uint8)
        im = Image.fromarray(a)
        im.alpha_composite(_buste(17, 'fermier', 'inquiet' if k < .3 else 'effort' if k < .72 else 'terreur').crop((0, 0, 110, 96)), (84 - 55, 142))
        fl = .92 + .08 * math.sin(t * 13) - (.45 if int(t * 12) % 11 == 0 else 0)
        table_lampe(im, 236, fl, t)
        eclairer(im, [(135, 222, 175, AMBER, 1.25 * fl), (90, 262, 90, AMBER, .5 * fl, .4), (153, 130, 30, GLACE, .4)], (.15, .13, .22))
        poussieres(im, t, 5, 22)
        return im

    def lac(self, t, b):
        s, mir = baikal()
        im = s.copy()
        reflet(im, 222, .30, y1=254)
        brume(im, t, 176, 252, (190, 180, 214), .45)
        d = DR(im)
        for i, x in enumerate((26, 34, 47)):                                                         # au loin, un village aux fenêtres pâles
            d.polygon([(x - 5, 222), (x - 5, 216), (x, 211), (x + 5, 216), (x + 5, 222)], fill=rgba((30, 32, 58)))
            if i != 1 or int(t * 6) % 9:
                d.point((x, 218), fill=rgba((255, 176, 120)))
        a = math.pi - .10 + .34 * math.sin(t * .9)
        faisceau(im, 130, 122, a, 210, .10, (255, 244, 210), .75, 4)
        im.alpha_composite(mir)
        ag = agent(front='down', prop=None, blink=False)[0].crop((0, 0, 46, 30)); im.alpha_composite(ag.resize((23, 15), Image.NEAREST).transpose(FLIP), (134, 113))
        glow(im, 128, 122, 22, (255, 244, 210), .9)
        x = lerp(-30, 52, min(1, t / 2.6))
        spr, _ = doctor(phase=(x / 26) % 1 if t < 2.6 else None, prop='bag', rim=((255, 226, 190), 'droite'))
        for q in range(-30, int(x), 13):
            d.rectangle([q + 16, 281 + (q // 13) % 2 * 2, q + 19, 281 + (q // 13) % 2 * 2], fill=(92, 104, 150, 220))
        ground_shadow(im, x + 18, 282, 18, light_x=150); paste(im, spr, x, 282 - 64)
        eclairer(im, [(130, 122, 70, AMBER, .8), (x + 18, 250, 70, (255, 240, 214), .55), (90, 200, 170, (255, 176, 160), .35)], (.66, .66, .78))
        snow_layers(im, t, 11, dens=1.1)
        return im

    def frame(self, t0):
        layer = new(W, H)
        if fx.warning_card(layer, ("SCÈNES CHOQUANTES", "HORREUR CORPORELLE"), t0):
            return new(W, H, rgba(BLACK)), None, layer, {'bloom': 0}
        a, b, c = minutage(("heures plus tard", -.1, 3.9), ("ce soir", -.15, 6.7), ("en sibérie", -.35, 8.6), mini=1.0)
        a = max(a, 3.75); b = max(b, a + 2.2); c = max(c, b + 1.9)
        titre(layer, t0 - 2.4, 28, CHAIR_L, fin=b - 2.4 - .5)
        if t0 < a:                                                    # ACCROCHE : il se gratte le cou
            t = t0 - 2.4
            fo = cuisine().copy(); table_lampe(fo, 236, 1, t); eclairer(fo, [(135, 210, 170, AMBER, 1.2)], (.16, .14, .24))
            for i in range(6):
                once(('grat', i), 'paper', t=2.5 + i * .2)
            img = closeup(fo, t, 'inquiet', 'effort', round(clamp((t - .4) / .4) * 4) / 4 * .5, light='dessous', shot=(54, 88, 196), yaw=.40, look=(.10, -.30), geste='menton', gk=.86 + .14 * (int(t * 10) % 2), sweat=.6, derive=.5, **FERMIER)
            return img, (1 + .12 * t / 1.4, 92, 190), layer, {'vignette': .5, 'tension': .2, 'grade': 'chaud'}
        if t0 < b:                                                    # cinq heures ; l'ombre
            tt = t0 - a
            k = clamp((tt - .25) / (b - a - .7))
            for i in range(9):
                once(('tic', i), 'key', t=a + .1 + i * (b - a) / 10)
            for i in range(4):
                once(('os', i), 'creak' if i % 2 == 0 else 'scurry', t=a + .5 + i * .5)
            once('mue', 'reveal', t=a + (b - a) * .62)
            return self.ombre(t0, k), (1 + .16 * ease(tt / (b - a)), 88, 176), layer, {'vignette': .5, 'tension': .2 + .5 * k, 'grade': 'chaud'}
        if t0 < c:                                                    # le lac gelé, le mirador
            img = self.lac(t0 - b, b)
            caption(layer, "SUD DE LA SIBÉRIE", b + .3, t0, y=22, accent=GLACE)
            return img, (1 + .08 * ease((t0 - b) / 2.2), 84, 220), layer, {'vignette': .4}
        tt = t0 - c                                                   # il a froid, puis il voit quelque chose, là-bas
        img, cam = reaction(self.lac(2.6 + tt, b), tt, 'calme', 'inquiet', t0=.35, light={**face.LUMIERES['froid'], 'contre': (((.90, .25, -.35), (255, 226, 180), .9),)}, look=(.22, .0))
        buee(img, tt, 116, 214); snow_layers(img, tt, 14, dens=.5)
        once('souf', 'whisper', t=c + .1)
        return img, cam, layer, {'vignette': .4, 'grade': 'froid'}


# ============================================================ S2 LA TENTE : l'échantillon, la carte, les photos barrées
@lru_cache(None)
def photo(i):
    """Photo d'identité 48x58 en sépia."""
    p = (FERMIER, FERMIERE, VOISIN, POLICIER, POLICIER2, ENVOYE)[i]
    v = closeup(None, 0.0, ('calme', 'content', 'calme', 'determine', 'calme', 'determine')[i], light='jour', shot=(17, 24, 32), yaw=(.3, -.2, .1, .3, -.3, .2)[i], blink=False, derive=0, look=(0, 0), **p).crop((0, 0, 48, 58))
    a = np.asarray(v.convert('L')).astype(np.float32) / 255
    s = en_couleurs(np.clip(a * 1.15 + .06, 0, .99), (170, 136, 100), 7, trame=.3, eclat=.8, sombre=(40, 28, 36))
    f = new(56, 72, rgba((238, 230, 208))); f.paste(s, (4, 4)); d = ImageDraw.Draw(f); d.rectangle([3, 3, 52, 62], outline=rgba((150, 130, 108))); d.line([0, 71, 55, 71], fill=rgba((176, 160, 134)))
    return outline(f)


@lru_cache(None)
def liege():
    im = matiere('platre', W, H, (164, 116, 76), 6, contraste=1.5)
    salir(im, (120, 80, 56), .62, 4, 12, force=.5); d = DR(im)
    d.rectangle([0, 0, W, 5], fill=rgba((74, 50, 40))); d.rectangle([0, 0, 4, H], fill=rgba((74, 50, 40))); d.rectangle([W - 5, 0, W, H], fill=rgba((58, 40, 34)))
    im.paste(matiere('platre', 40, 26, (222, 212, 184), 3, contraste=.6), (132, 118))
    for i in range(4):
        d.line([136, 123 + i * 5, 166 - i * 7 % 13, 123 + i * 5], fill=rgba((120, 108, 100)))
    return im


CADRES = ((8, 34, -4), (62, 28, 2), (117, 36, 5), (14, 134, 3), (72, 128, -3), (22, 232, -2))


def tableau(t, croix, x=0):
    """Le tableau des disparus ; croix = instants où chaque rangée est barrée (fermiers, policiers, agent)."""
    im = liege().copy(); d = DR(im)
    for i, (px, py, rot) in enumerate(CADRES):
        ph = photo(i).rotate(rot, expand=True, resample=Image.NEAREST)
        d.rectangle([px + 5, py + 6, px + ph.width + 1, py + ph.height + 2], fill=(20, 10, 14, 110)); im.alpha_composite(ph, (px, py))
        c = (px + ph.width // 2, py + 3)
        d.ellipse([c[0] - 3, c[1] - 3, c[0] + 3, c[1] + 3], fill=rgba((178, 34, 48))); d.point((c[0] - 1, c[1] - 1), fill=rgba((255, 190, 190)))
        ti = croix[0 if i < 3 else 1 if i < 5 else 2] + (i % 3) * .16 * (i < 5)
        k = clamp((t - ti) / .16)
        if k > 0:
            q = k * 22
            for w_, col in ((5, (96, 10, 26)), (3, (222, 40, 52))):
                d.line([c[0] - 21, c[1] + 12, c[0] - 21 + 42 * min(1, k * 2), c[1] + 12 + 48 * min(1, k * 2)], fill=rgba(col), width=w_)
                if k > .5:
                    d.line([c[0] + 21, c[1] + 12, c[0] + 21 - 42 * (k * 2 - 1), c[1] + 12 + 48 * (k * 2 - 1)], fill=rgba(col), width=w_)
    fil = [(36, 38), (90, 32), (146, 40), (44, 138), (101, 132), (51, 236)]                          # le fil rouge
    d.line(fil, fill=rgba((190, 40, 50))); d.line([(x_, y_ + 1) for x_, y_ in fil], fill=rgba((96, 20, 34)))
    if True:                                                         # et un cadre vide, pour le suivant
        d.rectangle([104, 240, 160, 312], fill=(20, 10, 14, 110)); d.rectangle([100, 234, 156, 306], fill=rgba((238, 230, 208)), outline=rgba(INK)); d.rectangle([104, 238, 152, 296], fill=rgba((62, 54, 62)))
        q = text_img("?", (232, 214, 180), scale=4); im.alpha_composite(q, (118, 240)); d.line([(51, 236), (128, 238)], fill=rgba((190, 40, 50)))
        d.ellipse([125, 235, 131, 241], fill=rgba((178, 34, 48)))
    return im


@lru_cache(None)
def carte_bg():
    im = matiere('bois', W, H, (96, 66, 48), 5, taille=24)
    d = DR(im); d.polygon([(10, 44), (174, 36), (178, 292), (14, 300)], fill=(10, 6, 12, 130))
    _coller(im, en_couleurs(np.clip(.72 + (bruit(W, H, 34, 9, 3) - .5) * .30 + (bruit(W, H, 3, 10, 1) - .5) * .05, 0, .99).astype(np.float32), (222, 208, 168), 9, eclat=.7), _masque(lambda m: m.polygon([(6, 38), (170, 30), (174, 286), (10, 294)], fill=255)))
    n = bruit(W, H, 40, 19, 4)
    a = np.array(im); lig = (np.abs((n * 11) % 1 - .5) < .05); yy, xx = np.mgrid[0:H, 0:W]; dans = (xx > 14) & (xx < 166) & (yy > 44) & (yy < 280)
    a[lig & dans, :3] = (a[lig & dans, :3] * .72 + np.array((130, 96, 60)) * .28).astype(np.uint8); im = Image.fromarray(a); d = DR(im)
    lac = [tuple(p) for p in face.courbe([(136, 50), (146, 58), (142, 76), (146, 92), (134, 106), (136, 122), (120, 140), (118, 158), (100, 174), (96, 192), (78, 204), (66, 220), (44, 232), (30, 238), (26, 230), (42, 218), (48, 206), (66, 192), (74, 174), (90, 160), (92, 144), (106, 130), (104, 112), (116, 98), (116, 82), (128, 68)])]
    d.polygon(lac, fill=rgba((92, 146, 186))); d.line(lac + lac[:1], fill=rgba((44, 82, 124)), width=2)
    for k in range(6):
        d.line([(60 + k * 11, 214 - k * 22), (72 + k * 11, 208 - k * 22)], fill=rgba((146, 192, 220)))
    d.line([(20, 120), (46, 140), (60, 172), (70, 200)], fill=rgba((92, 146, 186))); d.line([(16, 60), (30, 66), (72, 80), (112, 96)], fill=rgba((92, 146, 186)))
    d.line([(6, 164), (173, 158)], fill=(140, 112, 84, 150)); d.line([(90, 34), (94, 290)], fill=(140, 112, 84, 150))
    d.polygon([(100, 146), (106, 136), (110, 134), (106, 146), (101, 152)], fill=rgba((196, 178, 130))); d.line([(101, 152), (106, 146), (110, 134)], fill=rgba((44, 82, 124)))
    im.alpha_composite(text_img("LAC", (30, 60, 100)), (130, 128))
    for x, y in ((24, 262), (36, 256), (48, 266), (150, 262), (140, 268), (156, 74)):
        d.line([(x - 5, y + 4), (x, y - 4), (x + 5, y + 4)], fill=rgba((124, 92, 66))); d.line([(x, y - 4), (x + 2, y + 4)], fill=rgba((164, 130, 92)))
    return im


class E2:
    dur, apres = 12.0, .3

    def salle(self, t, x, phase=None, **kw):
        im = tente().copy()
        lampe = ampoule(im, t)
        ag, bout = agent(front='down', prop=None, blink=auto_blink(t, 3)); ground_shadow(im, 146, 256, 18); paste(im, ag.transpose(FLIP), 118, 254 - 64)
        spr, _ = doctor(phase=phase, prop='bag', blink=auto_blink(t, 2.4), **kw)
        ground_shadow(im, x + 18, 262, 18, light_x=96); paste(im, spr, x, 262 - 64)
        d = DR(im)
        if int(t * 3) % 2:
            d.point((150, 201), fill=rgba((120, 255, 170)))
        eclairer(im, [(lampe[0], lampe[1], 160, AMBER, 1.3), (96, 262, 90, AMBER, .55, .4), (34, 180, 60, GLACE, .55), (150, 200, 22, VERT, .5), (x + 18, 232, 70, (255, 236, 204), .6)], (.38, .38, .46))
        snow_layers(im, t, 8, (10, 130, 56, 250), .35); poussieres(im, t, 6, 30)
        return im

    def bocal(self, t, k, coup):
        """L'échantillon vivant : une masse de chair qui se jette contre le verre."""
        im = tente().copy(); im = fx.flouter(eclairer(im, [(90, 90, 170, AMBER, 1.0)], (.16, .18, .26)), 4)
        d = DR(im)
        im.alpha_composite(matiere('bois', W, 70, (124, 88, 58), 7, taille=20), (0, 250)); d.line([0, 250, W, 250], fill=rgba((206, 160, 112)))
        d.ellipse([34, 246, 146, 268], fill=(12, 8, 14, 170))
        d.rounded_rectangle([42, 110, 138, 258], radius=12, fill=(120, 160, 160, 70))
        d.rounded_rectangle([45, 132, 135, 256], radius=10, fill=(96, 176, 166, 105)); d.line([46, 132, 134, 132], fill=(214, 250, 240, 200))
        for i in range(12):
            y = 250 - (t * 22 + i * 31) % 116; d.ellipse([52 + (i * 29) % 76, y, 54 + (i * 29) % 76, y + 2], outline=(214, 250, 240, 170))
        cx, cy, r_ = 90 + 3 * math.sin(t * 1.7), lerp(196, 184, k) + 3 * math.sin(t * 2.3), lerp(15, 23, k)
        clair = mix(CHAIR, (196, 178, 132), .4)

        def bras(m, avant):
            for i in range(9):
                if (i % 2 == 0) != avant:
                    continue
                an = i / 9 * math.tau + .25 * math.sin(t * 2 + i); L = lerp(r_ * 2.0 + 5 * math.sin(t * 5 + i * 2), 56, k)
                w1, w2 = an + .5 * math.sin(t * 3 + i) * (1 - k), an + .9 * math.sin(t * 3 + i) * (1 - k)
                ex, ey = clamp(cx + math.cos(w2) * L, 52, 128), clamp(cy + math.sin(w2) * L, 144, 226)
                membre(m, [(cx, cy), (cx + math.cos(w1) * L * .55, cy + math.sin(w1) * L * .55 - 5), (ex, ey)], lerp(4, 6, k), 1.2, 5)
        im.alpha_composite(masse(_masque(lambda m: bras(m, False)), 5, mix(clair, (90, 120, 120), .35)))
        im.alpha_composite(masse(_masque(lambda m: (bras(m, True), m.polygon([(cx + math.cos(i * math.tau / 14) * r_ * (1.15 if i % 2 else .82), cy + math.sin(i * math.tau / 14) * r_ * (1.15 if i % 2 else .82)) for i in range(14)], fill=255))), 6, clair))
        for i in range(3):                                            # au centre, des yeux dépareillés
            ex, ey, q = cx + (-6, 5, 1)[i], cy + (-3, -5, 6)[i], (3, 2, 2)[i]
            d.polygon([(ex - q - 2, ey), (ex, ey - q), (ex + q + 2, ey), (ex, ey + q)], fill=rgba((226, 168, 62)), outline=rgba(INK)); d.line([ex, ey - q + 1, ex, ey + q - 1], fill=rgba(INK))
        d.rounded_rectangle([42, 110, 138, 258], radius=12, outline=(206, 236, 236, 255), width=2); d.rectangle([50, 122, 54, 240], fill=(255, 255, 255, 120)); d.rectangle([57, 126, 58, 220], fill=(255, 255, 255, 80)); d.line([132, 130, 132, 246], fill=(255, 255, 255, 60))
        im.alpha_composite(outline(matiere('metal', 104, 18, (150, 160, 172), 3, taille=26)), (38, 94)); d.rectangle([38, 106, 142, 109], fill=rgba((232, 180, 50)))
        for x in range(40, 142, 10):
            d.polygon([(x, 109), (x + 4, 106), (x + 8, 106), (x + 4, 109)], fill=rgba(INK))
        d.rectangle([66, 228, 114, 246], fill=rgba((244, 240, 226)), outline=rgba(INK)); im.alpha_composite(text_img("610", (180, 30, 40)), (82, 229)); d.line([70, 243, 110, 243], fill=rgba((150, 140, 140)))
        if coup > 0:                                                  # le verre se fend
            for an in (.3, 1.4, 2.3, 3.6, 4.9, 5.6):
                L = 26 * coup
                d.line([(100, 172), (100 + math.cos(an) * L * .5 + 3, 172 + math.sin(an) * L * .5), (100 + math.cos(an + .15) * L, 172 + math.sin(an + .15) * L)], fill=(244, 252, 255, 230))
        eclairer(im, [(90, 60, 230, AMBER, 1.05), (40, 190, 80, GLACE, .4)], (.36, .36, .46))
        return im

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': .42, 'tension': .05}
        a, b, c, c2, c3, d = minutage(("la chair", -.2, 2.1), ("près du lac", -.1, 3.7), ("des fermiers", -.1, 5.2), ("puis les policiers", -.1, 6.8), ("puis l'agent", -.1, 9.3), ("chercher les policiers", .55, 11.4), mini=1.1)
        if t < a:                                                     # il entre dans la tente
            x = lerp(-10, 44, t / a)
            img = self.salle(t, x, (x / 26) % 1)
            caption(layer, "POSTE DE CONTRÔLE", .2, t, y=22, accent=VERT)
            once('tente', 'paper', t=.05); once('radio', 'static', t=.7)
            return img, (1 + .14 * ease(t / a), 92, 200), layer, fxd
        if t < b:                                                     # le bocal : elle frappe sur « déteste »
            tt = t - a; f = clamp(quand("déteste", .05, a + .8) - a, .4, max(.45, b - a - .5))
            k = ease((tt - f + .14) / .14)
            img = self.bocal(t, k, ease_out((tt - f) / .2) if tt > f else 0)
            once('coup', 'slam', t=a + f); once('coupb', 'clank', t=a + f + .02); once('gl', 'whisper', t=a + .02)
            for i in range(3):
                once(('gr', i), 'scurry', t=a + .1 + i * .3)
            if f < tt < f + .3:
                img = shake(img, t, 3)
            caption(layer, "SCP-610 : CLASSE KETER", a + .1, t, y=286, accent=RED, glitch=True)
            return img, (1.02 + .10 * ease(tt / (b - a)), 92, 180), layer, {'vignette': .45, 'tension': .2 if tt < f else .6, 'choc': math.exp(-(tt - f) * 7) if tt > f else 0}
        if t < c:                                                     # la carte : trois cercles bleus, et la chair dedans
            tt = t - b
            img = carte_bg().copy(); d_ = DR(img)
            for i, (x, y, q) in enumerate(((62, 116, 17), (44, 186, 14), (128, 206, 15))):
                k = clamp((tt - .08 - i * .30) / .28)
                if k > 0:
                    once(('ce', i), 'paper', t=b + .08 + i * .30)
                    if k >= 1:
                        g = q * .72 * ease((tt - .38 - i * .3) / 1.0)
                        r = rng(i)
                        for j in range(9):
                            an = j / 9 * math.tau; L = g * r.uniform(.6, 1.15)
                            d_.ellipse([x + math.cos(an) * L * .6 - g * .4, y + math.sin(an) * L * .6 - g * .4, x + math.cos(an) * L * .6 + g * .4, y + math.sin(an) * L * .6 + g * .4], fill=(188, 62, 60, 150))
                    d_.arc([x - q, y - q, x + q, y + q], -90, -90 + 360 * k, fill=rgba((34, 74, 190)), width=3)
                    if k >= 1:
                        img.alpha_composite(text_img("ABC"[i], (24, 40, 110), scale=2), (x - 5, y - 13))
            sw = math.sin(t * 1.5) * 12
            eclairer(img, [(90 + sw, 140, 170, (255, 222, 160), 1.22)], (.18, .17, .26))
            return img, (1.05 + .18 * ease(tt / (c - b)), 84, 160), layer, {'vignette': .5, 'grade': 'chaud'}
        if t < d:                                                     # les photos : chacun est barré à son tour
            cr = (max(c + .5, quand("ont disparu", .05, c + .8)), c2 + .75, c3 + .45)
            for i, x in enumerate(cr):
                for j in range((3, 2, 1)[i]):
                    once(('cr', i, j), 'paper', t=x + j * .16); once(('crh', i, j), 'thud' if i < 2 else 'hit', t=x + j * .16 + .1)
            img = tableau(t, cr)
            sw = math.sin(t * 1.5) * 10
            y = 66 if t < c2 else (166 if t < c3 else 266)
            eclairer(img, [(90 + sw, y, 130, (255, 218, 160), 1.3)], (.16, .15, .24))
            poussieres(img, t, 9, 20)
            u = (t - c) if t < c2 else (t - c2) if t < c3 else (t - c3)
            z = (1.10, 1.30, 1.42)[0 if t < c2 else 1 if t < c3 else 2]
            hit = max([math.exp(-(t - x) * 9) for x in cr if t > x] + [0]) * .4
            return img, (z + .09 * ease(u / 2.2), 90 if t < c2 else (lerp(58, 100, ease((t - c2 - 1.0) / .8)) if t < c3 else lerp(62, 122, ease((t - c3 - 1.0) / .45))), y), layer, {'vignette': .5, 'tension': .15, 'grade': 'chaud', 'choc': hit}
        tt = t - d                                                    # le cadre vide : c'est son tour
        img, cam = reaction(self.salle(2.0 + tt, 200), tt, 'pensif', 'inquiet', t0=.25, light='chaud', look=(-.10, .10), geste=None, bubble='!', bubble_t=.6, sweat=.4 + .2 * tt)
        once('glo', 'boop', t=d + .6)
        return img, cam, layer, {'vignette': .4, 'tension': .15, 'grade': 'chaud'}


# ============================================================ S3 LE PÉRIMÈTRE : trois mètres, et un petit robot très courageux
@lru_cache(None)
def _fond_herbie():
    """Le périmètre, hors du point, derrière le portrait d'Herbie ; le sol redevient net sous ses chenilles."""
    im = perimetre().copy(); barbeles(im)
    im = fx.backdrop(im, 5.0, 1.0, zoom=1.7, cx=112, cy=196)
    so = sol('terre', 100, (150, 132, 108), 6, recul=.7); salir(so, (222, 226, 236), .56, 7, 18, None, .95, 2.2)
    m = np.clip((np.arange(100) - 6) / 34, 0, 1)[:, None] + (BAYER[np.arange(100) % 4][:, np.arange(W) % 4] - .5) * .5
    so.putalpha(Image.fromarray(((m > .5) * 255).astype(np.uint8))); im.alpha_composite(so, (0, 220))
    return im


class E3:
    dur, apres = 9.0, 1.9

    def scene(self, t, hx, docx=14, regard=0, clin=False, mat=8, roule=0.0, silhouettes=0.0, gros=False, pose='down', hy=262, hk=1.0, **kw):
        im = perimetre().copy()
        if gros:                                                      # tout près, derrière les barbelés
            brume(im, t, 150, 262, (206, 204, 214), .8)
            for i, (x, y, k) in enumerate(((58, 252, .74), (98, 256, .84), (142, 252, .76))):
                poser(im, silhouette(infecte((4, 9, 6)[i], t * .7 + i, 'marche' if i == 1 else 'debout', i == 2), (44, 40, 56)), x, y, k, True)
            d_ = DR(im)
            for x, y, sd, k in ((58, 252, 4, .74), (98, 256, 9, .84), (142, 252, 6, .76)):                                # une lueur pâle dans l'ombre de chaque tête
                ex, ey = x + (4, -3, -5)[sd // 3 % 3] * k * (-1 if sd == 6 else 1), y - 78 * k
                for q in (-4, 3):
                    d_.rectangle([ex + q, ey + (q > 0), ex + q + 1, ey + (q > 0)], fill=rgba((255, 232, 170)))
        if silhouettes > 0:                                           # dans la brume, ils sont debout
            for i, (x, y, k) in enumerate(((84, 232, .30), (102, 236, .36), (122, 234, .32), (142, 237, .38), (66, 235, .34))):
                s = silhouette(infecte((4, 9, 3, 5, 10)[i], t * .6 + i), (58, 52, 70), int(235 * silhouettes)); poser(im, s, x, y, k, False)
        brume(im, t, 176, 262, (232, 222, 214), .75)
        barbeles(im)
        if docx is not None:
            spr, _ = doctor(front=pose, blink=auto_blink(t, 2.3), **kw); ground_shadow(im, docx + 18, 276, 18); paste(im, spr, docx, 276 - 64)
        h_ = herbie(t, mat, regard, clin, roule)
        if hk != 1.0:
            h_ = h_.resize((max(6, int(44 * hk)), max(6, int(46 * hk))), Image.NEAREST)
        ground_shadow(im, hx, hy + 14 * hk, 34 * hk); paste(im, h_, hx - 22 * hk, hy + 14 * hk - 44 * hk)
        eclairer(im, [(126, 170, 190, (255, 224, 190), .45), (60, 250, 120, (255, 230, 204), .25)], (.74, .76, .84))
        snow_layers(im, t, 15, dens=.35)
        return im

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d = minutage(("jamais", -.1, 1.7), ("alors on", -.1, 3.6), ("un petit robot", -.1, 5.2), ("très courageux", .55, 7.4), mini=1.2)
        if t < a:                                                     # l'index levé
            img = closeup(self.scene(t, 260), t, 'calme', 'determine', round(clamp((t - .3) / .3) * 4) / 4, light='jour', shot='poitrine', geste='doigt', gk=clamp((t - .1) / .4), look=(0, 0), yaw=.35)
            buee(img, t, 106, 170); once('reg', 'boop', t=.4)
            return img, (1 + .10 * ease(t / a), 90, 160), layer, {'vignette': .32}
        if t < b:                                                     # vu du sol : la règle des trois mètres
            tt = t - a
            im = self.scene(t, 260, None, gros=True)
            d_ = DR(im)
            k = ease_out(tt / .5)
            yy = 280; d_.line([90 - 76 * k, yy, 90 + 76 * k, yy], fill=rgba((255, 224, 96)), width=2)
            for q in range(4):
                x = 14 + q * 50.6
                if abs(x - 90) <= 76 * k + 1:
                    d_.line([x, yy - 7, x, yy + 7], fill=rgba((255, 224, 96)), width=2)
                    once(('m', q), 'switch', t=a + .08 + .12 * q)
                    if q:
                        im.alpha_composite(text_img(f"{q} M", (255, 236, 150), shadow=(40, 30, 40)), (int(x) - 32, yy - 20))
            caption(layer, "DISTANCE MINIMUM : 3 M", a + .1, t, y=22, accent=RED, glitch=True)
            return im, (1.04 + .26 * ease(tt / (b - a)), 96, 236), layer, {'vignette': .45, 'tension': .3, 'grade': 'froid'}
        if t < c:                                                     # il présente Herbie
            tt = t - b
            m = lerp(0, 9, ease((tt - .3) / .5))
            img = self.scene(t, 78, 14, regard=-2 if tt > .8 else 0, mat=m, pose='thumb' if tt > .7 else 'point', mouth='smile')
            once('mat', 'crt', t=b + .3); once('mat2', 'boop', t=b + .8); once('mat3', 'boing', t=b + .35)
            return img, (1.10 + .30 * ease(tt / 1.3), 56, 244), layer, {'vignette': .3, 'grade': 'chaud'}
        if t < d:                                                     # portrait d'Herbie : il cligne, son antenne frétille
            tt = t - c
            cl = .75 < tt < .87 or .98 < tt < 1.08
            img = _fond_herbie().copy(); ground_shadow(img, 90, 256, 118, strength=130)
            paste(img, fx.agrandir(herbie(t, 8 + (1 if int(t * 4) % 2 else 0), -2 if tt < .5 else 1, cl), 3), 24, 120)
            snow_layers(img, t, 17, dens=.4)
            for i in range(4):
                x, y, al = fx.bell_float(tt, i, 4, 108 + i * 10, 96, rise=46, sway=7, speed=.6)
                fx.heart(DR(img), x, y, al)
            once('clin', 'chime', t=c + .3)
            for i in range(4):
                once(('bip', i), 'beep', t=c + .2 + i * .22)
            once('clic', 'key', t=c + .75); once('clic2', 'key', t=c + .98)
            caption(layer, "HERBIE - 12 H DE BATTERIE", c + .15, t, y=286, accent=ORANGE)
            return img, (1 + .08 * tt, 96, 160), layer, {'vignette': .3, 'grade': 'chaud'}
        tt = t - d                                                    # il s'en va, tout petit, vers le village
        q = ease(clamp(tt / 3.0)); hk = lerp(1.0, .42, q)
        img = self.scene(t, lerp(86, 118, q), None, mat=8, roule=tt * 18, silhouettes=ease((tt - .4) / .9), hy=lerp(270, 226, q), hk=hk)
        av = new(W, H); dr = ImageDraw.Draw(av)                        # barbelés au premier plan
        for y in (40, 250):
            y += math.sin(t * 1.2) * 2
            dr.line([(-10, y), (90, y + 14), (190, y - 4)], fill=rgba((30, 28, 38)), width=4)
            for x in range(4, W, 34):
                dr.line([x - 7, y - 3, x + 7, y + 20], fill=rgba((34, 32, 42)), width=4); dr.line([x + 7, y - 3, x - 7, y + 20], fill=rgba((34, 32, 42)), width=4)
        for i in range(9):
            once(('ch', i), 'key', t=d + .1 + i * .26)
        once('peurs', 'whisper', t=d + .8)
        return img, (1 + .30 * q, 112, 214), layer, {'vignette': .45, 'avant': (av, 2.4), 'tension': .2 * q}


# ============================================================ S4 LE VILLAGE, vu par Herbie : la table est mise
class E4:
    dur, apres = 9.8, .6

    def rue(self, t):
        im = rue().copy()
        for i, (x, y, k) in enumerate(((82, 224, .36), (108, 226, .42), (44, 246, .78), (146, 254, .92))):
            poser(im, infecte((4, 9, 2, 13)[i], t + i * .3, 'marche' if i == 1 else 'debout', i % 2 == 1), x + (tt_ := t * 5 * (i == 1)), y, k, sombre=.12, rim=((255, 214, 180), 'gauche' if x > 90 else 'droite'))
        brume(im, t, 170, 262, (206, 166, 150), .5)
        eclairer(im, [(94, 190, 90, (255, 196, 160), .5), (90, 280, 150, (255, 244, 220), .9, .6)], (.58, .54, .66))
        spores(im, t, 22, 5)
        return im

    def diner(self, t, n, plein=0.0, voisins=0.0, regarde=False):
        im = salle().copy(); d = DR(im)
        part = ease(clamp(voisins * 3))                               # il laisse sa place, les voisins arrivent
        if part < 1:
            poser(im, infecte(4, t, 'assis'), 90 + 130 * part, 262, 1.25, False, rim=((255, 206, 140), 'droite'))
        glow(im, 90, 182, 104, (12, 6, 12), .8 * ease(clamp(voisins * 1.4)))
        for i, (x, s, k) in enumerate(((36, 10, 1.10), (144, 13, 1.10), (90, 6, 1.14))):
            q = ease(clamp(voisins * 1.6 - (0, .15, .30)[i]))
            if q > 0:
                xx = lerp(-50 if x < 100 else 230, x, q)
                poser(im, infecte(s, t + i * .3, 'sert' if q > .96 else 'marche', x == 36 or (x > 100 and q <= .96)), xx, 262, k, False, rim=((255, 214, 146), ('droite', 'gauche', 'droite')[i], .9))
        if not .0 < (t * .9) % 3 < .12:                               # sous la table, deux yeux que tout le monde ignore
            for ex in (82, 95):
                ey = 276 - (ex == 95); glow(im, ex, ey, 9, (255, 190, 90), .7); d.rectangle([ex - 1, ey, ex + 1, ey + 1], fill=rgba((255, 232, 150)))
        im.alpha_composite(matiere('bois', 172, 14, (128, 90, 62), 5, taille=7), (4, 218)); d.line([4, 218, 176, 218], fill=rgba((206, 154, 104))); d.rectangle([4, 231, 176, 234], fill=rgba((48, 32, 32)))
        im.alpha_composite(matiere('planches', 14, 72, (96, 68, 52), 2, taille=7), (12, 234)); im.alpha_composite(matiere('planches', 14, 72, (96, 68, 52), 3, taille=7), (154, 234))
        for i, x in enumerate((42, 90, 138)):
            if i < n:
                assiette(im, x, 220, 19, plein, i + 2)
        lx = 90 + 6 * math.sin(t * 1.3)
        d.line([90, 0, lx, 84], fill=rgba((40, 30, 34))); d.polygon([(lx - 11, 92), (lx - 5, 82), (lx + 5, 82), (lx + 11, 92)], fill=rgba((110, 74, 48))); d.ellipse([lx - 4, 89, lx + 4, 97], fill=rgba((255, 236, 176)))
        glow(im, lx, 93, 36, AMBER, .8); faisceau(im, lx, 94, math.pi / 2, 160, .7, AMBER, .20, 8)
        eclairer(im, [(lx, 112, 140, AMBER, 1.25), (90, 222, 90, AMBER, .6, .5), (90, 284, 110, AMBER, .26, .45), (88, 276, 16, (255, 220, 160), .9)], (.22, .18, .28))
        spores(im, t, 16, 9)
        return im

    def gros_plat(self, t, k):
        """Au ras de la table : quelque chose s'enroule dans l'assiette, puis se détache."""
        im = salle().copy(); im = fx.flouter(eclairer(im, [(90, 90, 150, AMBER, 1.1)], (.16, .13, .22)), 4.5); d = DR(im)
        im.alpha_composite(matiere('bois', W, 110, (128, 90, 62), 5, taille=26), (0, 210)); d.line([0, 210, W, 210], fill=rgba((214, 164, 112)))
        assiette(im, 90, 238, 72, clamp(k * 1.5 - .15), 3)
        haut = clamp((k - .72) / .28)

        for i in range(6):
            x = 40 + i * 20; bas = lerp(150, 230, ease(k * 1.6)) - haut * 74 - i % 3 * 6; a = math.sin(t * 4 + i) * 7
            pts = [(x, -8), (x + a, bas * .5), (90 + (x - 90) * .62 - a, bas * .85), (90 + (x - 90) * .72 + a, bas)]
            def ronce(m):                                              # une ronce sèche, pleine d'épines, qui finit en pointe
                membre(m, pts, 4.2 - i % 2, 1.0, 0)
                for q in range(9):
                    u = q / 9 * 3; e = min(2, int(u)); fr = u - e; x_, y_ = lerp(pts[e][0], pts[e + 1][0], fr), lerp(pts[e][1], pts[e + 1][1], fr); s_ = 1 if q % 2 else -1
                    m.polygon([(x_, y_ - 2.5), (x_ + s_ * 9, y_ - 5), (x_, y_ + 2.5)], fill=255)
            im.alpha_composite(masse(_masque(ronce), 6 + i, mix(CHAIR, CHAIR_D, .45 * (i % 2))))
        if haut > 0:
            for i in range(5):
                y = 190 + (haut * 40 + i * 7) % 36
                d.polygon([(70 + i * 10, y), (74 + i * 10, y + 1), (71 + i * 10, y + 5)], fill=rgba(CHAIR))
        eclairer(im, [(90, 120, 190, AMBER, 1.15)], (.26, .22, .32))
        return im

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d = minutage(("un infecté", -.15, 1.6), ("trois assiettes", -.1, 3.2), ("il les remplit", -.1, 4.3), ("et les voisins", -.1, 7.1), mini=1.0)
        c2 = c + min(1.45, (d - c) * .52)
        if t < a:                                                     # la rue, au ras du sol
            once('cs', 'crt', t=0); once('st', 'static', t=.05)
            for i in range(5):
                once(('r', i), 'key', t=.15 + i * .3)
            img = camera(self.rue(t), layer, t, 7260)
            caption(layer, "CAMÉRA D'HERBIE", .15, t, y=286, accent=ORANGE)
            return img, (1 + .30 * ease(t / a), 94, 214), layer, {'vignette': .5, 'tension': .15}
        if t < c:                                                     # il met la table
            n = 0 if t < b else 1 + int((t - b) / .32)
            for i in range(3):
                once(('as', i), 'clank', t=b + i * .32)
            once('ent', 'creak', t=a + .1); once('resp', 'breath', t=a + .1)
            img = camera(self.diner(t, n), layer, t, 7340)
            z = 1 + .12 * ease((t - a) / (b - a)) if t < b else 1.34 + .05 * ease((t - b) / 1.0)
            return img, (z, 90, 186 if t < b else 206), layer, {'vignette': .5, 'tension': .25}
        if t < c2:                                                    # l'assiette
            tt = t - c
            for i in range(4):
                once(('sl', i), 'scurry' if i % 2 else 'drip', t=c + .1 + i * .28)
            once('plop', 'thud', t=c + 1.05)
            return camera(self.gros_plat(t, tt / (c2 - c)), layer, t, 7352), (1.02 + .10 * tt, 90, 220), layer, {'vignette': .5, 'tension': .4}
        if t < d:                                                     # lui, devant l'écran, la main sur la bouche ; l'assiette dans ses verres
            tt = t - c2
            vu = new(60, 50, (60, 34, 22, 150)); q = self.diner(t, 3, 1.0).crop((20, 96, 160, 236)).resize((60, 60), Image.NEAREST); vu.paste(q.crop((0, 8, 60, 58)), (0, 0))
            v = np.array(vu); v[:, :, 3] = 205; vu = Image.fromarray(v)
            te = tente(True).copy(); eclairer(te, [(140, 170, 100, VERT, .8), (90, 60, 90, AMBER, .5)], (.20, .24, .30))
            img = closeup(te, tt, 'inquiet', 'peur', round(clamp((tt - .1) / .3) * 4) / 4, light='ecran', shot=(68, 88, 172), yaw=.34, look=(.05, -.06), geste='bouche', gk=clamp((tt - .25) / .35), reflect=vu, blink=False)
            once('be', 'hit', t=c2 + .1); once('be2', 'whisper', t=c2 + .3)
            return img, (1 + .10 * tt, 90, 160), layer, {'vignette': .45, 'tension': .35, 'grade': 'horreur'}
        tt = t - d                                                    # les voisins ; l'un d'eux nous regarde
        k = clamp(tt / 1.7)
        for i in range(8):
            once(('v', i), 'step', 'wood', t=d + .05 + i * .19)
        for i in range(4):
            once(('m', i), 'scurry', t=d + 1.2 + i * .33)
        img = camera(self.diner(t, 3, 1.0 - .5 * clamp((tt - 1.5) / 1.2), k), layer, t, 7461, (1.02, 1.0, .86))
        return img, (1.02 + .22 * ease(tt / 3.2), 90, 196), layer, {'vignette': .55, 'tension': .3 + .3 * k, 'grade': 'horreur'}


# ============================================================ S5 LE PUITS : la chaîne, celui qui a les bras baissés, un visage trop intact
class E5:
    dur, apres = 11.2, 1.1

    def cercle(self, t, seul=0.0, herbx=36, pris=0.0):
        im = place().copy()
        brume(im, t, 150, 250, (126, 112, 170), .95)
        cx, cy = 84, 240
        for (x, y, k, sd) in ((38, 226, .50, 3), (76, 222, .48, 9), (113, 222, .48, 12), (150, 226, .50, 21), (8, 240, .60, 5), (176, 240, .60, 18)):
            poser(im, infecte(sd, t * .35, 'tendu', x > 90), x, y, k, rim=((255, 226, 206), 'haut', .8))
        ground_shadow(im, cx, cy + 20, 74); paste(im, fx.agrandir(puits(), 2).resize((84, 92), Image.NEAREST), cx - 42, cy + 24 - 92)
        x1, y1 = 138, 290
        j = round(math.sin(t * 9) * 2) if seul > .5 else 0
        h_ = herbie(t, 9, 2, roule=t * 12)
        if pris <= 0:
            ground_shadow(im, herbx, 296, 30); paste(im, h_, herbx - 22, 296 - 44)
        poser(im, infecte(0, t if seul else 0, 'marche' if pris else 'debout', True), x1 + j - 18 * pris, y1 + 6, 1.12, rim=((255, 220, 200), 'droite'))
        if pris > 0:                                                  # soulevé, serré entre ses griffes
            bx, by = x1 - 18 - 38, lerp(262, 222, ease(pris)); h_ = h_.rotate(-16 * pris, expand=True, resample=Image.NEAREST)
            paste(im, h_, bx - h_.width / 2, by - h_.height / 2)

            def f(m):
                for q in range(3):
                    m.polygon([(bx + 22, by - 12 + q * 8), (bx + 4, by - 9 + q * 9), (bx + 22, by - 8 + q * 8)], fill=255)
            im.alpha_composite(masse(_masque(f), 4))
        eclairer(im, [(128, 92, 120, (255, 226, 200), .7), (84, 206, 120, (226, 200, 255), .75, .6), (herbx + 14, 286, 60, (255, 240, 200), .7 * (pris <= 0)), (90, 180, 70, (255, 240, 210), .5 * pris)], (.42, .40, .58))
        spores(im, t, 26, 13, 60)
        return im

    def pans(self, img, t, k):
        """Des pans de chair se referment sur l'objectif : rien d'autre n'est montré."""
        k = ease(k)
        for haut in (1, 0):
            r = rng(5 + haut); bord_ = []
            for i in range(13):                                       # deux rangées de lames irrégulières, qui s'emboîtent de travers
                x = -12 + i * 17; creux = i % 2 == haut
                bord_.append((x + r.uniform(-4, 4), (r.uniform(-34, -14) if creux else r.uniform(14, 40)) + (x - 90) * .16))
            y0 = lerp(-60, 172, k) if haut else lerp(380, 172, k)
            pts = [(x, y0 + (y if haut else -y * .9 + (x - 90) * .32)) for x, y in bord_]
            fin = [(200, -400), (-20, -400)] if haut else [(200, 720), (-20, 720)]
            img.alpha_composite(masse(_masque(lambda q: q.polygon(pts + fin, fill=255)), 20 + haut, mix(CHAIR, (84, 72, 70), .45)))
            d = DR(img)
            for x, y in pts[1::2]:
                d.line([(x, y), (x + 5, y - 40 if haut else y + 40), (x - 4, y - 90 if haut else y + 90)], fill=rgba((44, 34, 38)), width=2)
        eclairer(img, [(90, 165, 250, (230, 220, 200), .75 * (1 - k * .8))], (lerp(1, .30, k), lerp(1, .28, k), lerp(1, .34, k)))
        return img

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d, e = minutage(("une chaîne", -.45, 1.7), ("tous sauf un", -.1, 3.6), ("celui-là", -.1, 4.8), ("son visage", -.1, 6.5), ("et il s'ouvre", .1, 10.0), mini=1.0)
        if t < a:                                                     # plan large : le puits sous la lune
            once('vent', 'whisper', t=.1); once('dr', 'drip', t=.9); once('dr2', 'drip', t=1.7)
            for i in range(4):
                once(('ro', i), 'key', t=.3 + i * .4)
            return self.cercle(t, herbx=lerp(14, 40, t / a)), (1 + .10 * ease(t / a), 92, 214), layer, {'vignette': .5, 'tension': .1}
        if t < b:                                                     # leurs mains se touchent
            tt = t - a
            img = place().copy(); brume(img, t, 120, 300, (126, 112, 170), 1.0)
            dx = lerp(16, -16, tt / (b - a))
            for i, sd in enumerate((15, 9, 3, 6)):                    # leurs bras se touchent, leurs doigts se touchent
                poser(img, infecte(sd, t * .5 + i, 'tendu', i == 2), 46 + (i - 1) * 86 + dx * 1.5, 280, .92, rim=((255, 226, 206), 'haut', .8))
            eclairer(img, [(128, 92, 150, (255, 226, 200), .8), (90 + dx, 236, 110, (255, 230, 210), .7)], (.52, .48, .66)); spores(img, t, 26, 14)
            once('ch', 'creak', t=a + .1); once('ch2', 'whisper', t=a + .3)
            return img, (1.08 + .14 * tt, 90, 226), layer, {'vignette': .5, 'tension': .25}
        if t < c:                                                     # sauf un : il tourne la tête
            tt = t - b; tour = tt > .55
            img = crop2(self.cercle(t, 1.0 if tour else 0.0, 44), 84, 158, 90, 160)
            once('un', 'hit', t=b + .55); once('un2', 'boing', t=b + .3)
            return img, (1 + .14 * ease(tt / (c - b)), 106, 110), layer, {'vignette': .5, 'tension': .2 if not tour else .5, 'choc': .5 * math.exp(-(tt - .55) * 8) if tour else 0}
        if t < d:                                                     # il attrape Herbie
            tt = t - c; g = clamp(quand("attrape", .05, c + .8) - c, .3, max(.35, d - c - .55))
            k = clamp((tt - g) / .22)
            img = self.cercle(t, 1.0, 58, k)
            once('sn', 'slam', t=c + g); once('sn2', 'clank', t=c + g + .05); once('sn3', 'static', t=c + g + .1)
            for i in range(5):
                once(('al', i), 'beep', 1, t=c + g + .15 + i * .14)
            if g < tt < g + .35:
                img = shake(img, t, 3)
            caption(layer, "HERBIE : ALERTE", c + g + .1, t, y=22, accent=RED, glitch=True)
            return img, (1.18 + .10 * k, 86, 232), layer, {'vignette': .5, 'tension': .3 + .4 * k, 'choc': math.exp(-(tt - g) * 7) if tt > g else 0}
        ouv = e
        if t < ouv + .95:                                             # dans l'objectif : un visage parfait, qui ne cligne pas
            tt = t - d
            u = clamp((t - ouv) / .30 + .3 * (t > ouv))
            gonfle = 1 + .10 * u
            f = place().copy(); eclairer(f, [(128, 92, 120, (255, 226, 200), .8)], (.40, .38, .56))
            q = ease(clamp(tt / max(1.0, ouv - d)))
            trop = quand('beaucoup trop', -.05, d + 1.8)
            saut = t > trop
            img = closeup(f, tt, 'calme', light={**face.LUMIERES['nuit'], 'ambiance': .24, 'force': .66, 'lumiere': (.1, .35, .9), 'teinte': ((.50, .50, .74), (.98, .96, .98))}, shot=((94 if saut else 56 + 10 * round(q * 6) / 6) * gonfle, 90, 172 if saut else 176), yaw=.0,
                          roll=round((.20 * math.sin(tt * 1.7)) * 8) / 8 * .5, look=(0, 0), blink=False, derive=0, sourire=.75 * saut, sweat=0, **INTACTE)
            if not saut:                                              # son corps, lui, n'a plus rien d'humain
                def corps(m):                                         # une écorce dentelée, et du bois mort qui monte
                    r = rng(3); m.polygon([(-10, 330)] + [(-10 + i * 10, 282 + 22 * math.sin(i / 20 * math.pi) + (-13 if i % 2 else 6) + r.uniform(-4, 4)) for i in range(21)] + [(200, 330)], fill=255)
                    for i, (x, a) in enumerate(((10, -1.45), (30, -1.5), (170, -1.7), (152, -1.6))):
                        branche(m, x, 292, a, (100, 50, 96, 46)[i], 5, rng(40 + i), n=6)
                img.alpha_composite(masse(_masque(corps), 8))

            def doigts(m):                                            # ses doigts sur les bords de l'objectif
                for i in range(4):
                    y = 150 + i * 24
                    membre(m, [(-12, y + 14), (8, y - 5), (20 + i % 2 * 5, y + 5)], 6, 2.6, 0); membre(m, [(192, y + 18), (171, y - 1), (159 - i % 2 * 5, y + 9)], 6, 2.6, 0)
            img.alpha_composite(masse(_masque(doigts), 9))
            once('trop', 'hit', t=trop)
            if t > ouv:                                               # une couture apparaît, puis tout se referme sur nous
                dd = DR(img)
                for an in (.4, 1.3, 2.2, 3.1, 4.0, 5.0, 5.9):
                    L = 96 * u
                    dd.line([(90, 190), (90 + math.cos(an) * L * .5 + 4, 190 + math.sin(an) * L * .5), (90 + math.cos(an + .12) * L, 190 + math.sin(an + .12) * L)], fill=rgba((58, 26, 40)), width=2)
                img = self.pans(img, t, (t - ouv - .22) / .62)
            for i in range(3):
                once(('sil', i), 'breath' if i == 0 else 'drip', t=d + .2 + i * .9)
            once('ouv', 'creak', t=ouv); once('ouv2', 'reveal', t=ouv + .22); once('ouv3', 'scurry', t=ouv + .3); once('ouv4', 'slam', t=ouv + .8)
            img = camera(img, layer, t, 7982, (1.02, 1.0, .90))
            if t > ouv + .25:
                img = shake(img, t, 3)
            return img, (1 + .12 * q, 90, 170), layer, {'vignette': .55, 'tension': .2 + .6 * u, 'grade': 'horreur', 'choc': .6 * math.exp(-(t - ouv - .22) * 5) if t > ouv + .22 else 0}
        g = ouv + .95
        if t < g + .55:                                               # plus de signal
            once('ns', 'static', t=g); once('ns2', 'static', t=g + .25)
            caption(layer, "SIGNAL PERDU", g - .45, t, y=140, accent=RED, glitch=True)
            return neige_ecran(t), None, layer, {'vignette': .5, 'tension': .5}
        tt = t - g - .55                                              # lui, devant l'écran mort
        te = tente(True).copy(); eclairer(te, [(140, 170, 100, COLD, .8)], (.16, .18, .28))
        img = closeup(te, tt, 'peur', 'terreur', round(clamp(tt / .3) * 4) / 4, light='ecran', dim=.75 + .25 * (int(t * 17) % 3 > 0), yaw=.2, look=(0, -.02), blink=False, reflect=neige_ecran(t, 56, 48, 1.0))
        once('cri', 'hit', t=g + .6)
        return img, (1.04 + .16 * ease(tt / 1.4), 90, 165), layer, {'vignette': .5, 'tension': .5, 'grade': 'froid'}


# ============================================================ S6 LA FOSSE : la terre tremble, et du fond remonte un visage
class E6:
    dur, apres = 10.8, 1.1

    def bord(self, t, x, tremble=0.0, tete=0.0, o=.5, taille=112, course=None, flip=False, **kw):
        im = fosse(t, .25 * tete)
        d = DR(im)
        if tete > 0:
            geant(im, 92 + math.sin(t * 9) * 2, lerp(330, 196, tete), taille, o)
            for i in (3, 4, 5, 7, 0):                                 # la chair s'agrippe au bord
                a = i / 8 * math.tau
                ex, ey = 92 + math.cos(a) * 78, 262 + math.sin(a) * 30
                if math.sin(a) < .2:
                    im.alpha_composite(masse(_masque(lambda m: membre(m, [(92 + math.cos(a) * 34, 296), (92 + math.cos(a) * 60, 240 + math.sin(a) * 26), (lerp(92, ex, tete), ey + 2)], 6, 2.6, 13)), 30 + i))
            bord_fosse(im)
        if course is not None:
            spr, _ = doctor(phase=course, run=True, mouth='open', front='run_f', back='run_b')
        else:
            spr, _ = doctor(blink=auto_blink(t, 2.6), rim=((255, 170, 120), 'droite'), **kw)
        if flip:
            spr = spr.transpose(FLIP)
        yd = 300 if course is not None else 268
        ground_shadow(im, x + 18, yd, 18); paste(im, spr, x, yd - 64)
        r = rng(int(t * 14))
        if tremble:
            for i in range(int(16 * tremble)):
                xx, yy = r.uniform(0, W), r.uniform(120, 300); q = r.choice((1, 1, 2)); d.rectangle([xx, yy, xx + q, yy + q], fill=rgba((206, 160, 124)))
        eclairer(im, [(92, 262, 110, (255, 160, 110), .55 + .5 * tete, .8), (x + 22, 240, 70, (255, 236, 200), .75), (90, 150, 180, (255, 150, 120), .35)], (.42, .36, .46))
        brume(im, t, 200, 300, (220, 170, 150), .35 + .3 * tremble, 12)
        spores(im, t, 34, 21)
        return im

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d, e = minutage(("le docteur se", -.1, 2.2), ("la terre", -.1, 3.7), ("et du fond", -.1, 4.8), ("sans yeux", -.1, 8.0), ("sans dents", .75, 9.7), mini=1.05)
        if t < a:                                                     # la maison effondrée, le trou
            x = lerp(-34, 8, t / a)
            once('pl', 'creak', t=.3); once('pi', 'drip', t=1.1); once('pi2', 'drip', t=1.8)
            caption(layer, "SITE A - LE TROU", .2, t, y=22, accent=CHAIR)
            return self.bord(t, x, phase=(x / 26) % 1, prop='bag'), (1 + .14 * ease(t / a), 80, 224), layer, {'vignette': .5, 'tension': .1}
        if t < b:                                                     # il se penche, lampe allumée
            tt = t - a
            img = closeup(self.bord(t, 260), tt, 'curieux', light={**face.LUMIERES['dessous'], 'ambiance': .24, 'contre': (((-.88, .30, -.35), (255, 130, 100), .8),)}, shot='poitrine', yaw=.62, pitch=-.12 * clamp(tt / .5), geste='torche', gk=clamp(tt / .35), look=(.10, -.30))
            once('lamp', 'switch', t=a + .3); once('sou', 'whisper', t=a + .6)
            spores(img, t, 20, 22)
            return img, (1 + .12 * tt, 92, 170), layer, {'vignette': .45, 'tension': .2}
        if t < c:                                                     # vue dans la fosse ; tout tremble
            tt = t - b
            img = puits_noir(t, tt * .3, 1.05)
            d_ = DR(img); r = rng(5)
            for i in range(22):                                       # des pierres tombent vers le fond
                u = (tt * 1.1 + i / 22) % 1; an = r.uniform(0, math.tau); R = lerp(170, 8, u ** .6); q = 3 * (1 - u) + .5
                d_.rectangle([90 + math.cos(an) * R - q, 168 + math.sin(an) * R - q, 90 + math.cos(an) * R + q, 168 + math.sin(an) * R + q], fill=rgba(mix((176, 128, 100), (30, 18, 26), u)))
            for i in range(6):
                once(('tr', i), 'thud', t=b + .02 + i * .17)
            once('trh', 'hit', t=b)
            return shake(img, t, 3), (1.08 + .16 * tt, 90, 168), layer, {'vignette': .6, 'tension': .5, 'choc': .5 * math.exp(-tt * 6)}
        if t < d:                                                     # LE VISAGE monte du fond
            tt = t - c; dur = d - c
            v = clamp(tt / (dur - .1))
            k = v ** 2.1
            img = puits_noir(t, .3 + tt * .5, 1.0)
            geant(img, 90 + math.sin(t * 7) * 3 * (1 - v), 168, lerp(16, 172, k), .25 + .75 * clamp((v - .5) / .4), clamp(.10 + v * 1.15))
            spores(img, t * 3, 40, 31)
            once('mon', 'reveal', t=c + .1); once('mon2', 'whisper', t=c + dur * .45); once('mon3', 'reveal', t=c + dur * .72)
            for i in range(int(dur / .24)):
                once(('gr', i), 'thud' if i % 2 else 'scurry', t=c + .2 + i * .24)
            if v > .4:
                img = shake(img, t, 2)
            return img, (1.02 + .10 * v, 90, 168), layer, {'vignette': .6, 'tension': .3 + .6 * v, 'grade': 'horreur'}
        if t < e:                                                     # dans ses lunettes
            tt = t - d
            vu = new(72, 66, (30, 10, 16, 235)); geant(vu, 36, 34 + 2 * math.sin(t * 9), lerp(30, 56, clamp(tt / 1.2)), 1.0)
            img = closeup(self.bord(t, 260, 1), tt, 'peur', 'terreur', round(clamp(tt / .25) * 4) / 4, light={**face.LUMIERES['dessous'], 'ambiance': .26, 'force': .62}, shot='yeux', yaw=.14, look=(0, -.10), reflect=vu, eclat=-.62, blink=False, derive=0)
            once('coe', 'hit', t=d + .05)
            for i in range(4):
                once(('bat', i), 'thud', t=d + .3 + i * .36)
            return shake(img, t, 1), (1.02 + .14 * ease(tt / (e - d)), 90, 168), layer, {'vignette': .5, 'tension': .65, 'grade': 'alerte'}
        tt = t - e                                                    # elle sort. il court.
        k = ease_out(tt / .7)
        x = lerp(40, -44, clamp((tt - .1) / 1.9))
        img = self.bord(t, x, 1.0, lerp(.35, 1.0, k), 1.0 if int(t * 5) % 2 else .75, course=(-x / 32) % 1, flip=True, taille=round(lerp(112, 158, ease((tt - 1.15) / 1.1))))
        once('sort', 'slam', t=e); once('sort2', 'reveal', t=e + .05); once('sort3', 'hit', t=e + .5)
        for i in range(6):
            once(('eb', i), 'thud', t=e + .15 + i * .27)
        return shake(img, t, 3 if tt < .8 else 2), (1.16 - .10 * ease(tt / 1.6), 84, 226), layer, {'vignette': .5, 'tension': .7, 'choc': math.exp(-tt * 5), 'grade': 'horreur'}


# ============================================================ S7 CINQ HEURES PLUS TARD : Herbie se rallume, et il cherche quelqu'un
@lru_cache(None)
def panorama():
    """Ce que voit Herbie depuis la margelle du puits : 420 px de large, jusqu'à la tente éclairée."""
    w = 420
    s = ciel((12, 14, 36), (44, 44, 82), (112, 92, 118), 61, .8, (98, 86, 130), w).copy()
    collines(s, 176, 26, (72, 72, 112), 63, .3, w)
    d = DR(s)
    for i in range(3):
        s.paste(sol('terre', 116, (96, 82, 92), 9 + i, recul=.8), (i * 140, 204))
    for (x, y, sd, k) in ((40, 216, 34, .9), (150, 210, 35, .7), (214, 214, 36, .8)):
        h_ = izba(sd, col=(70, 60, 78)); h_ = h_.resize((int(h_.width * k), int(h_.height * k)), Image.NEAREST); s.alpha_composite(h_, (int(x - h_.width / 2), y - h_.height))
    for x in range(262, 420, 16):                                     # la clôture, puis le poste de contrôle
        d.line([x, 192, x, 214], fill=rgba((40, 36, 48)))
    d.line([262, 197, 420, 197], fill=rgba((60, 56, 70))); d.line([262, 205, 420, 205], fill=rgba((60, 56, 70)))
    d.polygon([(320, 214), (326, 180), (352, 160), (378, 180), (384, 214)], fill=rgba((92, 100, 78))); d.polygon([(352, 160), (378, 180), (384, 214), (366, 214)], fill=rgba((64, 70, 62))); d.line([(326, 180), (352, 160), (378, 180)], fill=rgba((196, 202, 216)))
    d.polygon([(338, 214), (342, 184), (352, 176), (362, 184), (366, 214)], fill=rgba((255, 206, 124))); glow(s, 352, 198, 40, AMBER, .7)
    return s


def bureau_nuit(t, allume=0.0, lampe=1.0, contenu=None, led=0.0):
    """La tente, la nuit : un mur d'écrans morts. Un seul se rallume."""
    im = tente(True).copy(); d = DR(im)
    im.alpha_composite(matiere('bois', 104, 9, (112, 84, 60), 7, taille=9), (76, 210)); d.line([76, 210, 179, 210], fill=rgba((190, 148, 106)))
    d.rectangle([82, 219, 87, 256], fill=rgba((74, 52, 42)))
    for i, (x, y, w, h) in enumerate(((82, 166, 44, 40), (130, 172, 42, 36), (88, 128, 38, 34), (130, 130, 44, 38))):
        d.rectangle([x - 1, y - 1, x + w + 1, y + h + 1], fill=rgba(OUT[:3])); im.alpha_composite(matiere('metal', w, h, (112, 118, 116), 3 + i, taille=50), (x, y))
        bx = (x + 4, y + 4, x + w - 9, y + h - 6)
        d.rectangle(bx, fill=rgba((22, 30, 32))); d.line([bx[0] + 2, bx[3] - 3, bx[0] + 12, bx[1] + 2], fill=(120, 150, 150, 70)); d.ellipse([x + w - 7, y + 6, x + w - 4, y + 9], fill=rgba((60, 64, 66)))
        if i == 0 and allume > 0:
            c = (contenu or neige_ecran(t, 60, 60)).resize((bx[2] - bx[0] + 1, bx[3] - bx[1] + 1), Image.NEAREST)
            im.paste(c, bx[:2]); fx.crt(im, bx, t); d.ellipse([x + w - 7, y + 6, x + w - 4, y + 9], fill=rgba((110, 255, 150)))
    d.line([(104, 206), (98, 226), (112, 256)], fill=rgba((24, 22, 30)), width=2); d.line([(150, 208), (160, 230), (140, 258)], fill=rgba((24, 22, 30)), width=2)
    lum = lampe * (0 if int(t * 12) % 19 == 0 else 1)
    p = ampoule(im, t * .7, lum, x=66, y=60)
    if led:
        d.ellipse([29, 208, 32, 211], fill=rgba((255, 50, 50))); glow(im, 30, 209, 14, (255, 50, 50), .9 * led)
    im.lampes = [(p[0], p[1], 150, AMBER, 1.05 * lum), (70, 262, 80, AMBER, .4 * lum, .4), (102, 186, 74, VERT, .95 * allume), (34, 180, 50, GLACE, .4)]
    return im


class E7:
    dur, apres = 14.6, 2.3

    def large(self, t, allume, lampe=1.0, x=36, **kw):
        im = bureau_nuit(t, allume, lampe); L = im.lampes
        spr, _ = doctor(blink=auto_blink(t, 2.4), rim=(VERT, 'droite', .7 * allume) if allume else None, **kw)
        ground_shadow(im, x + 18, 264, 18, light_x=66); paste(im, spr, x, 264 - 64)
        eclairer(im, L + [(x + 18, 236, 66, (214, 236, 230), .55)], (.30, .33, .44))
        snow_layers(im, t, 8, (12, 134, 54, 250), .3); poussieres(im, t, 6, 24)
        return im

    def vue(self, t, u):
        """L'image d'Herbie : elle saute d'une cible à l'autre, à travers un film gluant, puis trouve la tente."""
        im = panorama().copy()
        for i, (x, y, k, s) in enumerate(((64, 236, .8, 9), (118, 226, .6, 5), (206, 232, .75, 13), (268, 226, .55, 18))):
            poser(im, infecte(s, t + i, 'debout', i % 2 == 0), x, y, k, sombre=.35)
        eclairer(im, [(352, 196, 60, AMBER, .7), (130, 180, 200, (200, 190, 255), .4), (300, 180, 160, (200, 190, 255), .3)], (.60, .58, .74))
        cibles = ((0.0, 20, 112, 90), (.55, 88, 142, 60), (1.05, 160, 112, 90), (1.55, 238, 144, 60), (2.05, 262, 104, 90), (2.65, 322, 136, 60), (3.25, 330, 150, 45))
        n = max(i for i, q in enumerate(cibles) if u >= q[0])
        _, x, y, w = cibles[n]
        if n:
            q = ease_out((u - cibles[n][0]) / .13); x = lerp(cibles[n - 1][1], x, q); y = lerp(cibles[n - 1][2], y, q)
        im = crop2(im, x, y, w, w * 16 // 9)
        if n >= 4 and w < 90 and abs(x - cibles[n][1]) < 12:          # une petite silhouette en blouse blanche
            z = 180 / w; spr = doctor(prop='coffee', front='coffee')[0]
            if n == 6:
                spr = fx.agrandir(spr, 2)
            ground_shadow(im, (352 - x) * z, (214 - y) * z, spr.width * .6); paste(im, spr, (352 - x) * z - spr.width / 2, (214 - y) * z - spr.height * .97)
        d = DR(im)
        for i in range(6):                                            # le film gluant
            yy = (i * 61 + t * 16) % 380 - 30; xx = (18, 160, 60, 120, 170, 4)[i]
            d.ellipse([xx - 26, yy - 16, xx + 26, yy + 22], fill=(214, 164, 126, 46)); d.ellipse([xx - 15, yy - 7, xx + 17, yy + 13], fill=(238, 200, 160, 40))
        return im, n

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d = minutage(("se rallume", -.05, 2.8), ("elle bouge", -.15, 4.4), ("et le docteur", -.1, 7.2), ("abonne", .25, 10.3), mini=1.5)
        coupe = d + 3.75
        if t >= coupe:
            typewriter(layer, "À SUIVRE...", coupe + .4, t, y=140)
            if t > coupe + 1.5:
                for i, s in enumerate(("SCP-610 : NEKOCHRIS", "SCP WIKI - CC BY-SA 3.0")):
                    c_ = text_img(s, (150, 144, 160)); paste(layer, c_, (W - c_.width) // 2, 278 + 12 * i)
            return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
        if t < b:                                                     # la nuit ; un écran se rallume tout seul
            on = t > a; gros = a * .66 < t < a + .55
            k = 1.0 if on and not (a + .10 < t < a + .18) else 0.0
            if gros:                                                  # l'écran mort, puis la neige
                im = bureau_nuit(t, k, 1.0); eclairer(im, im.lampes, (.34, .38, .48)); img = crop2(im, 76, 136, 60, 107)
            else:
                img = self.large(t, k, prop=None if on else 'coffee', front='down' if on else 'coffee', mouth='open' if on else 'neutral', bob=1 if a + .55 < t < a + .7 else 0)
            caption(layer, "5 HEURES PLUS TARD", .2, t, y=22, accent=AMBER)
            if on:
                caption(layer, "SIGNAL RETROUVÉ", a + .35, t, y=286, accent=VERT, glitch=True)
            once('on', 'switch', t=a); once('on2', 'crt', t=a + .05); once('on3', 'static', t=a + .1); once('dg', 'drip', t=.8); once('dg2', 'drip', t=1.9)
            z = 1 + .10 * ease(t / a) if not on else 1.24 + .10 * ease((t - a) / 1.5)
            if gros:
                return img, (1 + .10 * (t - a * .66), 80, 150), layer, {'vignette': .5, 'tension': .15 if not on else .4, 'grade': 'froid', 'choc': .6 * math.exp(-(t - a) * 7) if on else 0}
            return img, (z, 90 if not on else 84, 210 if not on else 204), layer, {'vignette': .5, 'tension': .1 if not on else .35, 'grade': 'froid', 'choc': .4 * math.exp(-(t - a) * 7) if on else 0}
        if t < c:                                                     # elle cherche... et elle trouve
            u = (t - b) * 4.25 / max(1.2, c - b)
            im, n = self.vue(t, u)
            once(('saut', n), 'switch'); once(('saut2', n), 'static' if n % 2 else 'key')
            if n == 6:
                once('vu', 'hit')
            img = camera(im, layer, t, 26000, (.86, 1.08, .94))
            if n >= 5:
                dd = DR(layer); q, e, cx, cy = (44, 78, 90, 190) if n == 6 else (24, 42, 90, 202)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        dd.line([cx + sx * q, cy + sy * e, cx + sx * (q - 10), cy + sy * e], fill=rgba(RED), width=2); dd.line([cx + sx * q, cy + sy * e, cx + sx * q, cy + sy * (e - 10)], fill=rgba(RED), width=2)
            return img, None, layer, {'vignette': .55, 'tension': .3 + .08 * n, 'grade': 'horreur'}
        if t < d:                                                     # il se gratte. il s'arrête. il regarde sa main.
            tt = t - c; fin = quand("se gratter", 0.0, c + 1.5, fin=True) - c
            g0 = clamp(quand("commence", -.45, c + .6) - c, .15, .9)
            gr = tt > g0 + .3 and tt < fin + .05
            gk = clamp((tt - g0) / .35) if not gr else .80 + .20 * (int(t * 11) % 2)
            stop = tt > fin + .05
            for i in range(9):
                once(('gt', i), 'paper', t=c + g0 + .35 + i * .16)
            fo = bureau_nuit(t, 1.0, 1.0); eclairer(fo, fo.lampes, (.16, .18, .28))
            img = closeup(fo, tt, 'pensif', 'peur' if stop else 'inquiet', 1.0 if stop else round(clamp((tt - g0) / .4) * 4) / 4 * .6, light='ecran', yaw=.40, geste='menton', gk=gk, look=(.12, .0) if not stop else (.10, -.42), blink=False if stop else True)
            return img, (1 + .16 * ease(tt / (d - c)), 90, 176), layer, {'vignette': .5, 'tension': .2 + .3 * stop, 'grade': 'froid'}
        tt = t - d
        if tt < 1.9:                                                  # par-dessus son épaule : sur l'écran, c'est lui, de dos
            def ecran(prof):
                im = bureau_nuit(t, 1.0, 1.0); L = im.lampes; eclairer(im, L, (.12, .14, .24)); im = fx.flouter(im, 3.5)
                dd = DR(im); dd.rounded_rectangle([66, 84, 178, 250], radius=6, fill=rgba(OUT[:3])); im.alpha_composite(matiere('metal', 108, 160, (112, 118, 116), 3, taille=120), (68, 87))
                if prof:
                    q = ecran(prof - 1).resize((92, 134), Image.LANCZOS); p = np.array(q).astype(np.float32); y = p[:, :, :3].mean(2, keepdims=True)
                    p[:, :, :3] = np.clip((p[:, :, :3] * .5 + y * .5) * np.array((.80, 1.20, .98)) * 1.25 + 12, 0, 240); p[:, :, 3] = 255; im.paste(Image.fromarray(p.astype(np.uint8)), (76, 96))
                    fx.crt(im, (76, 96, 167, 229), t)
                    if int(t * 2) % 2 == 0:
                        dd.ellipse([82, 102, 87, 107], fill=rgba(RED))
                else:
                    dd.rectangle([76, 96, 167, 229], fill=rgba((90, 150, 120)))
                glow(im, 122, 162, 110, VERT, .22)
                epaule(im, tt, 'gauche', nuance=.30, light='ecran')
                return im
            img = ecran(2)
            once('dos', 'reveal', t=d + .15); once('dos2', 'whisper', t=d + .9)
            for i in range(3):
                once(('ch', i), 'key', t=d + 1.0 + i * .22)
            return img, (1.02 + .30 * ease(tt / 1.9), 122, 164), layer, {'vignette': .5, 'tension': .35, 'grade': 'froid'}
        u = tt - 1.9                                                  # la lampe meurt ; il se retourne ; derrière lui, une petite lumière rouge
        noir = u > .28
        if noir:
            once('noir', 'switch', t=d + 2.18)
        fo = bureau_nuit(t, .0, 0.0 if noir else 1.0); L = fo.lampes; eclairer(fo, L, (.10, .11, .20)); fo = fx.backdrop(fo, 3.0, .8)
        h_ = herbie(t, 12, 0, led=int(t * 5) % 2 == 0, sale=1.0); h_ = fx.agrandir(h_, 2)
        a_ = np.array(h_).astype(np.float32); a_[:, :, :3] *= .50; h_ = Image.fromarray(a_.astype(np.uint8))
        app = ease((u - .45) / .4)
        if noir:
            fo.alpha_composite(h_, (int(lerp(-90, -18, app)), 170))
            if app > .5:
                ox = int(lerp(-90, -18, app))
                glow(fo, ox + 56, 170 + 12, 26, (255, 60, 50), .9); DR(fo).ellipse([ox + 52, 178, ox + 60, 186], fill=rgba((255, 90, 70)))
        yaw = lerp(.42, -.52, round(ease(clamp((u - .75) / .3)) * 4) / 4)
        img = closeup(None, u, 'inquiet', 'terreur', round(clamp((u - .95) / .2) * 4) / 4, light={**face.LUMIERES['nuit'], 'ambiance': .13, 'force': .40, 'contre': (((-.88, .15, -.35), (255, 70, 60), .95 * app + .05),)} if noir else 'ecran',
                      shot=(56, lerp(104, 124, app), 176), yaw=yaw, look=(.1, 0) if u < .6 else (-.34, 0), blink=False, derive=0, fond=fo)
        once('rl', 'crt', t=d + 2.4); once('rou', 'clank', t=d + 2.42); once('rou2', 'scurry', t=d + 2.55); once('peur', 'hit', t=d + 2.9)
        if t > coupe - .08:
            once('fin', 'slam', t=coupe - .08)
            return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
        return img, (1 + .12 * ease(u / 1.8), 84, 172), layer, {'vignette': .5, 'tension': .3 + .4 * app, 'grade': 'horreur'}


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("cross", 0.6), ("door", 0.7), ("wipe", 0.5), ("black", 0.6), ("flash", 0.3), ("black", 0.9)]

SOUND = {
    "surface": ["snow", "wood", "snow", "wood", "stone", "stone", "wood"],
    "ambience": ["wind", "hum", "wind", "hum", "wind", "muffled", "hum"],
    "music": [(0, 2.4, "dark"), (0, ("ce soir", 0, 6.7), "curious"), (2, ("un petit robot", -.2, 5.2), "box"), (3, 0.0, "silence"), (3, ("il les remplit", 0, 4.3), "dark"),
              (4, ("son visage", -.1, 6.5), "silence"), (5, 0.2, "curious"), (5, ("la terre", -.1, 3.7), "silence"), (5, ("et du fond", 0, 4.8), "dark"), (6, 0.0, "silence"),
              (6, ("elle bouge", 0, 4.4), "dark"), (6, ("abonne", 3.98, 14.0), "cut")],
    "root": -3,
}

META = {
    "title": "Dr Pixel - Épisode 28 : La Chair qui déteste (SCP-610)",
    "file": "DrPixel-EP028-SCP-610.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et la Chair qui déteste, SCP-610",
    "caption": ("Ça commence par une démangeaison... et cinq heures plus tard, ce n'est plus toi 🤖 "
                "Tu irais chercher Herbie, toi ? "
                "#scp #scpfoundation #scp610 #pixelart #animation "
                "· SCP-610 par NekoChris, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ça commence par une démangeaison. Cinq heures plus tard, ton corps ne t'appartient plus. Ce soir, le docteur Pixel part en Sibérie."},
    {"text": "Voici SCP-610, la Chair qui déteste. Près du lac Baïkal, des fermiers ont disparu. Puis les policiers partis les chercher. Puis l'agent parti chercher les policiers.",
     "say": "Voici S.C.P. six un zéro, la Chair qui déteste. Près du lac Baïkal, des fermiers ont disparu. Puis les policiers partis les chercher. Puis l'agent parti chercher les policiers."},
    {"text": "Règle numéro un, jamais à moins de trois mètres. Alors on envoie Herbie, un petit robot très courageux."},
    {"text": "Dans le village, un infecté met la table. Trois assiettes. Il les remplit avec sa propre chair, et les voisins viennent se servir."},
    {"text": "Autour du puits, ils forment une chaîne. Tous sauf un. Celui-là attrape Herbie. Son visage est intact. Beaucoup trop intact. Et il s'ouvre."},
    {"text": "Sous le village, un trou. Le docteur se penche. La terre tremble, et du fond remonte un visage vingt fois trop grand. Sans yeux. Sans dents. Et très pressé."},
    {"text": "Cinq heures plus tard, la caméra d'Herbie se rallume seule. Elle bouge. Elle cherche quelqu'un. Et le docteur, lui, commence à se gratter. Abonne-toi, avant que ça te démange."},
]
