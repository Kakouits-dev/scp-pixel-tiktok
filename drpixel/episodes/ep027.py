"""Dr Pixel - Épisode 27 : « La fille de la Déesse » (SCP-166). FORMAT v3 « horreur rétro ».
Version actuelle de l'article (réécriture) : aucun contenu sexuel. Le personnage est dessiné en longue robe et châle,
la mort de la mère reste hors champ (éclair blanc, pétales).
Révision 2 (24/12/2026) : nouveau rendu (hd.py, decor.py), gros plans joués avec gestes, décors en matières éclairées.
Révision 3 (24/12/2026) : tous les visages redessinés à plat en pixel art (plus aucun visage en 3D) ; mise en scène et bande-son
strictement identiques à la révision 2 (voir META['reprise'] et ep027.plan.json).
SCP-166 by Ross Fisher-Davis, rewritten by DrClef and Cerastes, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import *
import face
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, snow_layers, crop2, shake, silhouette,
                closeup, reaction, epaule, faisceau, poussieres, titre, quand, minutage)
from decor import matiere, sol, salir, fissures, ombrer, eclairer, reflet, brume, bruit, en_couleurs

FORMAT = "v3"

BLACK = (10, 8, 14)
LEAF = (78, 142, 78)
LEAF_D = (40, 88, 60)
LEAF_L = (150, 200, 104)
MOSS = (66, 104, 62)
RUST = (150, 82, 44)
STEEL = (112, 128, 140)
BONE = (206, 178, 138)
BONE_D = (150, 118, 86)
HAIR = (150, 78, 44)
HAIR_D = (104, 50, 34)
LINEN = (232, 222, 196)
LINEN_D = (190, 176, 148)
SHAWL = (92, 128, 104)
SHAWL_D = (62, 94, 80)
FACE = (240, 200, 168)
FACE_D = (208, 156, 128)
AMBER = (255, 206, 120)
STAR = (190, 240, 255)
COLD = (214, 238, 255)
INK = (18, 16, 28)

# personnages des gros plans (dessinés à plat par face.py)
ELLE = dict(face.personne(coiffure='long', cheveux=(122, 64, 46), iris=(84, 150, 116), jeune=1.0, yeux=1.14, nez=.50, tenue='chale',
                          tissu=(88, 126, 102), chemise=(230, 220, 194), bois=True), carrure=.74)
PERE = face.personne(coiffure='court', cheveux=(70, 60, 58), tenue='costume', tissu=(44, 42, 56), chemise=(200, 198, 204), chapeau=True,
                     barbe=1.0, rides=.9, nez=.92)
DEESSE = dict(face.personne(coiffure='long', cheveux=(22, 26, 68), peau=(84, 94, 152), iris=(200, 244, 255), jeune=.7, yeux=1.12, nez=.55,
                            tenue='chale', tissu=(34, 38, 78), chemise=(48, 54, 104), bois=True), carrure=.80)


# ============================================================ plantes
@lru_cache(maxsize=None)
def _feuille(col, flip, taille):
    """Petite feuille en trois tons, éclairée d'en haut à gauche."""
    motif = {0: (".l.", "lmd", ".d."), 1: (".ll..", "llmm.", "lmmmd", ".mmd.", "..d.."), 2: ("..ll..", ".llmm.", "llmmmm", "lmmmmd", ".mmmd.", "..dd..")}[taille]
    tons = {'l': mix(col, (226, 246, 150), .42), 'm': col, 'd': mix(col, (14, 26, 44), .52)}
    im = new(len(motif[0]), len(motif))
    for y, r in enumerate(motif):
        for x, c in enumerate(r):
            if c != '.':
                im.putpixel((x, y), rgba(tons[c]))
    return im.transpose(FLIP) if flip else im


@lru_cache(maxsize=None)
def _fleur(col=(252, 244, 230), s=1):
    im = new(5, 5)
    for y, r in enumerate((".w.w.", "wwyww", ".yoy.", "wwyww", ".s.s.")):
        for x, c in enumerate(r):
            if c != '.':
                im.putpixel((x, y), rgba({'w': col, 's': mix(col, (120, 120, 170), .35), 'y': (255, 214, 96), 'o': (232, 150, 50)}[c]))
    return im.resize((5 * s, 5 * s), Image.NEAREST) if s > 1 else im


def poser(img, spr, x, y):
    img.paste(spr, (int(round(x - spr.width / 2)), int(round(y - spr.height / 2))), spr)


def vine(img, x, y, ln, seed, k=1.0, ang=90, t=0.0, col=LEAF, leaf=4, flower=False, taille=1):
    """Tige grimpante ou tombante de longueur ln (poussée à k) ; ang 90 = vers le bas, -90 = vers le haut."""
    if k <= 0:
        return
    d = ImageDraw.Draw(img)
    r = rng(seed)
    a = ang + r.uniform(-12, 12)
    n = int(ln * k / 2)
    tige = mix(col, (24, 26, 34), 0.55)
    pose = []
    for i in range(n):
        a += r.uniform(-15, 15) + (ang - a) * 0.12
        sw = math.sin(t * 1.4 + seed + i * 0.15) * 0.35 * (i / max(1, ln / 2))
        nx, ny = x + math.cos(math.radians(a)) * 2 + sw, y + math.sin(math.radians(a)) * 2
        d.line([x, y, nx, ny], fill=rgba(tige))
        x, y = nx, ny
        cote = r.random() < .5
        c = r.randrange(3)
        if i % leaf == 1:
            pose.append((x + (3 if cote else -3), y, c, cote, max(0, taille - (1 if i > n * .7 or r.random() < .3 else 0))))
    tons = (col, mix(col, LEAF_L, .30), mix(col, LEAF_D, .45)) if sum(col) > 150 else (col,) * 3
    for (px, py, c, cote, tl) in pose:
        poser(img, _feuille(tuple(tons[c]), cote, tl), px, py)
    if flower and k > 0.85:
        poser(img, _fleur(), x, y)


def fern(img, x, y, h, seed, k=1.0, t=0.0, col=LEAF, n=6):
    """Fougère : des frondes arquées avec leurs folioles."""
    if k <= 0:
        return
    d = ImageDraw.Draw(img)
    r = rng(seed)
    clair, fonce = mix(col, (220, 240, 140), .35), mix(col, (14, 26, 44), .45)
    for i in range(n):
        a = math.radians(-90 + (i - (n - 1) / 2) * 132 / n + r.uniform(-7, 7) + math.sin(t * 1.2 + seed + i) * 2.2)
        L = h * r.uniform(.75, 1.12) * k
        px, py, m = x, y, max(3, int(L / 2))
        for j in range(m):
            u = j / m
            a2 = a + (0.9 * u ** 1.6) * (1 if math.cos(a) >= 0 else -1)
            qx, qy = px + math.cos(a2) * 2, py + math.sin(a2) * 2
            d.line([px, py, qx, qy], fill=rgba(fonce))
            f = (1 - u) * (2.2 + h * .055) + .6
            nx_, ny_ = -math.sin(a2), math.cos(a2)
            d.line([qx, qy, qx - nx_ * f, qy - ny_ * f - .5], fill=rgba(clair if ny_ > 0 else col))
            d.line([qx, qy, qx + nx_ * f, qy + ny_ * f - .5], fill=rgba(col if ny_ > 0 else clair))
            px, py = qx, qy


def grass(d, x0, x1, y, seed, t=0.0, col=MOSS, h=7):
    r = rng(seed)
    for x in range(int(x0), int(x1)):
        hh = r.randint(1, h) * (1 if r.random() < .7 else .5)
        c = mix(mix(col, (12, 26, 40), .3), LEAF_L, r.random() * .45)
        d.line([x, y, x + math.sin(t * 1.5 + x * 0.2) * 1.3 * hh / h, y - hh], fill=rgba(c))


def feuillage(img, cx, cy, rx, ry, seed, col=LEAF_D):
    """Houppier d'arbre : des touffes éclairées d'en haut à gauche."""
    r = rng(seed)
    pts = []
    for _ in range(int(rx * ry * .75)):
        a, q = r.uniform(0, math.tau), math.sqrt(r.random())
        pts.append((cx + math.cos(a) * q * rx, cy + math.sin(a) * q * ry))
    pts.sort(key=lambda p: p[1] + r.uniform(-3, 3))
    for (x, y) in pts:
        l = clamp(.5 - (y - cy) / ry * .42 - (x - cx) / rx * .26 + r.uniform(-.16, .16))
        c = mix((16, 34, 40), col, min(1, l * 2)) if l < .5 else mix(col, (170, 206, 110), (l - .5) * 1.3)
        poser(img, _feuille(tuple(int(v / 12) * 12 for v in c), r.random() < .5, r.choice((0, 1, 1))), x, y)


def feuilles_proches(off, t, seed=4, col=(10, 20, 22)):
    """Grandes feuilles collées à l'objectif : calque effets['avant'], rendu flou."""
    im = new(W, H); d = ImageDraw.Draw(im)
    r = rng(seed)
    for i in range(8):
        x = (i * 74 - off) % 560 - 100
        for up in (0, 1):
            y = -8 if up else H + 8
            for j in range(4):
                a = math.radians((90 if up else -90) + (j - 1.5) * 27 + r.uniform(-7, 7) + 2 * math.sin(t * 1.1 + i + j))
                L = r.randint(30, 56)
                tx, ty = x + math.cos(a) * L, y + math.sin(a) * L
                px, py = -math.sin(a) * 7, math.cos(a) * 7
                mx, my = (x + tx) / 2, (y + ty) / 2
                d.polygon([(x, y), (mx + px, my + py), (tx, ty), (mx - px, my - py)], fill=rgba(mix(col, (30, 60, 44), r.random() * .5)))
    return im


def fireflies(img, t, seed, area, n=14, col=(224, 255, 150)):
    d = ImageDraw.Draw(img, 'RGBA')
    r = rng(seed)
    x0, y0, x1, y1 = area
    for i in range(n):
        x = r.uniform(x0, x1) + math.sin(t * r.uniform(0.4, 1) + i) * 9
        y = r.uniform(y0, y1) + math.cos(t * r.uniform(0.5, 1.1) + i * 2) * 7
        a = max(0, math.sin(t * r.uniform(1, 2) + i * 1.7))
        if a > 0.1:
            glow(img, x, y, 5, col, .30 * a)
            d.point((x, y), fill=rgba(mix(col, (255, 255, 240), .6), int(255 * a)))


# ============================================================ SCP-166 en pied
def antlers(d, cx, y, s=1.0, col=BONE, col_d=BONE_D, w=2):
    for sd in (-1, 1):
        P0 = (cx + sd * 3 * s, y)
        P1 = (cx + sd * 6 * s, y - 7 * s)
        P2 = (cx + sd * 10 * s, y - 13 * s)
        P3 = (cx + sd * 9 * s, y - 20 * s)
        for a, b in ((P0, P1), (P1, P2), (P2, P3), (P1, (cx + sd * 10 * s, y - 7 * s)),
                     (P2, (cx + sd * 14 * s, y - 16 * s)), (P0, (cx + sd * 2 * s, y - 6 * s))):
            d.line([a, b], fill=rgba(col if sd > 0 else col_d), width=max(1, int(w)))


def girl(t=0.0, pose='rosary', blink=None, look=0, flip=False, walk=None):
    """SCP-166 : longue robe de lin, châle, bois, sabots. Toile 44x86, sabots à y=83."""
    if blink is None:
        blink = auto_blink(t, 3.1, 0.4)
    img = new(44, 86)
    d = ImageDraw.Draw(img)
    cx = 22
    br = 1 if math.sin(t * 2.2) > 0.3 else 0
    s = math.sin(walk * 2 * math.pi) * 3 if walk is not None else 0
    for lx, o in ((cx - 4, s), (cx + 2, -s)):
        d.rectangle([lx + o, 70, lx + 3 + o, 79], fill=rgba((132, 92, 66))); d.line([lx + o, 70, lx + o, 79], fill=rgba((168, 122, 88)))
        d.rectangle([lx + o, 80, lx + 3 + o, 83], fill=rgba((52, 40, 44))); d.point((lx + 1 + o, 81), fill=rgba((110, 90, 84)))
    d.rounded_rectangle([cx - 8, 26 + br, cx + 8, 54 + br], radius=5, fill=rgba(HAIR_D))
    d.polygon([(cx - 6, 42 + br), (cx + 6, 42 + br), (cx + 10, 73), (cx - 10, 73)], fill=rgba(LINEN))
    d.polygon([(cx - 6, 42 + br), (cx - 3, 42 + br), (cx - 6, 73), (cx - 10, 73)], fill=rgba(LINEN_D))
    d.polygon([(cx + 4, 42 + br), (cx + 6, 42 + br), (cx + 10, 73), (cx + 7, 73)], fill=rgba((250, 244, 224)))
    for fxp in (cx - 2, cx + 1, cx + 5):
        d.line([fxp, 57, fxp + (fxp - cx) * 0.4, 72], fill=rgba(LINEN_D))
    d.line([cx - 10, 73, cx + 10, 73], fill=rgba((160, 144, 120))); d.line([cx - 9, 71, cx + 9, 71], fill=rgba((206, 192, 162)))
    d.polygon([(cx - 8, 41 + br), (cx + 8, 41 + br), (cx + 9, 52 + br), (cx, 57 + br), (cx - 9, 52 + br)], fill=rgba(SHAWL))
    d.polygon([(cx - 8, 41 + br), (cx - 3, 41 + br), (cx - 4, 55 + br), (cx - 9, 52 + br)], fill=rgba(SHAWL_D))
    d.line([cx + 7, 42 + br, cx + 8, 50 + br], fill=rgba((134, 168, 136)))
    for q in range(-8, 9, 3):
        d.point((cx + q, 53 + br + (3 if abs(q) < 5 else 1)), fill=rgba((134, 168, 136)))
    d.rectangle([cx - 1, 38 + br, cx + 1, 41 + br], fill=rgba(FACE_D))
    if pose == 'rosary':
        d.line([cx - 7, 48 + br, cx, 55 + br], fill=rgba(LINEN_D), width=3)
        d.line([cx + 7, 48 + br, cx + 1, 55 + br], fill=rgba(LINEN), width=3)
        d.rectangle([cx - 1, 54 + br, cx + 2, 56 + br], fill=rgba(FACE))
        for i in range(5):
            d.point((cx + (i % 2), 57 + br + i), fill=rgba((110, 60, 50)))
        d.line([cx, 62 + br, cx, 65 + br], fill=rgba(AMBER)); d.line([cx - 1, 63 + br, cx + 1, 63 + br], fill=rgba(AMBER))
    elif pose == 'letter':
        d.line([cx - 7, 48 + br, cx - 2, 54 + br], fill=rgba(LINEN_D), width=3)
        d.line([cx + 7, 48 + br, cx + 5, 54 + br], fill=rgba(LINEN), width=3)
        d.rectangle([cx - 4, 49 + br, cx + 6, 56 + br], fill=rgba((250, 244, 224)))
        d.line([cx - 2, 51 + br, cx + 4, 51 + br], fill=rgba((130, 120, 130))); d.line([cx - 2, 53 + br, cx + 3, 53 + br], fill=rgba((130, 120, 130)))
    elif pose == 'cough':
        d.line([cx - 7, 48 + br, cx - 4, 54 + br], fill=rgba(LINEN_D), width=3)
        d.line([cx + 7, 48 + br, cx + 8, 42 + br], fill=rgba(LINEN), width=3); d.line([cx + 8, 42 + br, cx + 4, 38 + br], fill=rgba(LINEN), width=3)
    else:
        d.line([cx - 7, 46 + br, cx - 8, 58 + br], fill=rgba(LINEN_D), width=3)
        d.line([cx + 7, 46 + br, cx + 8, 58 + br], fill=rgba(LINEN), width=3)
    antlers(d, cx, 25 + br)
    d.rounded_rectangle([cx - 6, 25 + br, cx + 6, 38 + br], radius=5, fill=rgba(FACE))
    d.rectangle([cx - 6, 30 + br, cx - 5, 36 + br], fill=rgba(FACE_D))
    d.rounded_rectangle([cx - 7, 22 + br, cx + 7, 28 + br], radius=3, fill=rgba(HAIR))
    d.rectangle([cx - 7, 26 + br, cx - 5, 42 + br], fill=rgba(HAIR)); d.rectangle([cx + 5, 26 + br, cx + 7, 42 + br], fill=rgba(HAIR))
    d.line([cx - 4, 23 + br, cx + 2, 23 + br], fill=rgba((206, 124, 74))); d.line([cx + 7, 28 + br, cx + 7, 38 + br], fill=rgba((190, 108, 64)))
    d.line([cx - 7, 30 + br, cx - 7, 42 + br], fill=rgba(HAIR_D)); d.point((cx, 24 + br), fill=rgba(HAIR_D))
    for ex in (cx - 3 + look, cx + 2 + look):
        if blink:
            d.line([ex, 33 + br, ex + 1, 33 + br], fill=rgba(HAIR_D))
        else:
            d.rectangle([ex, 31 + br, ex + 1, 33 + br], fill=rgba((40, 76, 66))); d.point((ex, 31 + br), fill=rgba((255, 255, 255)))
    d.point([(cx - 4 + look, 35 + br), (cx + 4 + look, 35 + br)], fill=rgba((236, 160, 140)))
    d.point([(cx + look, 36 + br)], fill=rgba((176, 90, 84)))
    out = outline(img)
    return out.transpose(FLIP) if flip else out


@lru_cache(None)
def en_pied(qui, sc, haut, dos=False, robe=(18, 20, 40), bord=(240, 232, 208), etoiles=True):
    """Silhouette jusqu'aux pieds (robe ou manteau évasé), en contre-jour. Toile (haut x .9, haut), pieds en bas."""
    w = int(haut * .95)
    cy = int(2.75 * sc)
    p = {'deesse': DEESSE, 'elle': ELLE}[qui]
    v = face.visage(scale=sc, w=w, h=haut, ox=w / 2, oy=cy, yaw=math.pi - .001 if dos else 0.0, pitch=0 if dos else .06, lumiere=(0, .6, .8), ambiance=.05, force=.04, teinte=((.5, .55, .9), (.7, .8, 1.1)),
                    contre=(((-.75, .45, -.45), bord, 1.0), ((.75, .45, -.45), bord, 1.0)), paupieres=0.0 if qui == 'elle' else .8, **p)
    im = new(w, haut); d = ImageDraw.Draw(im)
    y0, c = cy + int(2.5 * sc), w / 2
    larg = lambda y: sc * (1.35 + 1.9 * ((y - y0) / (haut - y0)) ** 1.25)
    for y in range(y0, haut):
        q = larg(y) + math.sin(y * .22) * .8
        d.line([c - q, y, c + q, y], fill=rgba(robe)); d.point((c - q, y), fill=rgba(mix(robe, bord, .75))); d.point((c + q, y), fill=rgba(mix(robe, bord, .75)))
        for k in (-.55, -.18, .22, .6):
            d.point((c + q * k, y), fill=rgba(mix(robe, bord, .10)))
    r = rng(9927)
    if etoiles:
        for _ in range(70):
            y = r.randint(y0, haut - 2); x = c + r.uniform(-.9, .9) * larg(y)
            d.point((x, y), fill=rgba(r.choice([(100, 120, 180), (170, 200, 240), (80, 90, 150)])))
    im.alpha_composite(v)
    out = Image.fromarray(np.array(im)); out.yeux = v.yeux
    return out


def man(flip=False, bundle=False, col=(16, 14, 24), rim=(84, 92, 130)):
    """L'agent, vu de loin : une silhouette au chapeau et long manteau. 34x70, pieds à y=69."""
    img = new(34, 70)
    d = ImageDraw.Draw(img)
    c = rgba(col)
    d.ellipse([7, 6, 28, 11], fill=c)
    d.rounded_rectangle([12, 0, 23, 9], radius=2, fill=c)
    d.rounded_rectangle([12, 8, 23, 20], radius=4, fill=c)
    d.polygon([(9, 21), (26, 21), (29, 58), (6, 58)], fill=c)
    d.rectangle([11, 58, 15, 69], fill=c); d.rectangle([19, 58, 23, 69], fill=c)
    if bundle:
        d.ellipse([19, 28, 33, 38], fill=rgba((214, 200, 176))); d.arc([19, 28, 33, 38], 20, 160, fill=rgba((160, 146, 128)))
        d.ellipse([27, 27, 33, 33], fill=rgba(FACE))
        d.line([29, 27, 27, 23], fill=rgba(BONE)); d.line([31, 27, 33, 23], fill=rgba(BONE))
        d.line([12, 26, 22, 38], fill=c, width=4)
    out = outline(img, rgba(rim))
    return out.transpose(FLIP) if flip else out


# ============================================================ décors
def _coller(dst, tex, masque):
    """Pose une matière seulement là où le masque (image 'L') est blanc."""
    t = tex.copy(); t.putalpha(masque)
    dst.alpha_composite(t)


def _masque(f):
    m = Image.new("L", (W, H), 0); f(ImageDraw.Draw(m)); return m


@lru_cache(None)
def ciel(haut, milieu, bas, seed=1, nuages=.5, teinte=(120, 130, 170)):
    """Ciel en dégradé avec des bancs de nuages éclairés."""
    s = dither_grad(W, H, [(0, haut), (.55, milieu), (1, bas)], 14)
    b = bruit(W, H, 40, seed, 4, 2.6)
    k = np.clip((b - .52) * 2.6, 0, 1) * nuages
    lum = np.clip((b - np.roll(b, 3, 0)) * 9 + .5, 0, 1)
    a = np.array(s).astype(np.float32)
    c = np.array(teinte, np.float32) * (.55 + .75 * lum[:, :, None])
    q = np.floor(k * 9 + BAYER[np.arange(H) % 4][:, np.arange(W) % 4]) / 9
    a[:, :, :3] = a[:, :, :3] * (1 - q[:, :, None]) + c * q[:, :, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def lune(img, x, y, r, col=(244, 234, 212), halo=.5, soleil=False):
    glow(img, x, y, r * 2.6, col, halo)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx - x, yy - y)
    m = d <= r
    n = bruit(W, H, max(5, int(r * .62)), 33, 4)
    v = .86 - .30 * np.clip((n - .50) * 4.5, 0, 1) - .20 * np.clip((xx - x + yy - y) / (1.6 * r), 0, 1) - .16 * np.clip(d / r - .78, 0, 1) * 4 + (bruit(W, H, 3, 8, 1) - .5) * .06
    for cx, cy, cr in ((-.45, .30, .13), (.30, .52, .16), (.50, -.20, .10), (-.18, -.55, .11), (.05, .10, .07), (-.62, -.12, .07)):      # cratères : un bord clair, un fond sombre
        q = np.hypot(xx - x - cx * r, yy - y - cy * r) / max(1.0, cr * r)
        v = v + np.where(q < .8, -.10, np.where(q < 1.15, .09 * np.sign(-(xx - x - cx * r) - (yy - y - cy * r) + .01), 0)) * (r > 25)
    if soleil:
        v = np.full((H, W), .95)
    t = en_couleurs(np.clip(v, 0, .99).astype(np.float32), col, 9, eclat=.6, sombre=(90, 84, 120))
    t.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
    img.alpha_composite(t)


def stars(img, t, k=1.0, seed=5, ymax=170, n=80):
    d = ImageDraw.Draw(img, 'RGBA')
    r = rng(seed)
    for i in range(int(n * k)):
        x, y = r.randrange(W), r.randrange(ymax)
        b = .55 + .45 * math.sin(t * 2 + i * 1.7)
        d.point((x, y), fill=(226, 232, 255, int(230 * b)))
        if i % 9 == 0:
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                d.point(q, fill=(170, 190, 250, int(110 * b)))


@lru_cache(None)
def _tours():
    r = rng(1661)
    b = []
    for lay, (n, hmin, hmax) in enumerate(((13, 64, 126), (10, 40, 98))):
        x = -6
        for _ in range(n):
            w = r.randint(13, 21)
            b.append((lay, x, w, r.randint(hmin, hmax), r.randint(0, 9999)))
            x += w + r.randint(-1, 3)
    return b


def city(img, t, k, base=236, cx=90, small=1.0):
    """La ville ; k (0..1) = l'onde qui change les tours en pierres levées, en partant de cx."""
    d = DR(img)
    for lay, x, w, h, sd in _tours():
        r = rng(sd)
        q = clamp(k * 2.2 - abs(x + w / 2 - cx) / 100)
        h *= small
        face_, cote, toit = ((48, 56, 96), (34, 40, 74), (76, 88, 138)) if lay == 0 else ((30, 34, 66), (20, 23, 48), (58, 66, 112))
        hh = lerp(h, 14 + (sd % 16) * small, ease(q))
        if q < 0.98:
            top = base - hh; jag = q * 7
            p = (46, 56, 58)
            d.polygon([(x, base), (x, top + r.uniform(0, jag)), (x + w * 0.5, top + r.uniform(0, jag)), (x + w, top + r.uniform(0, jag * 2)), (x + w, base)], fill=rgba(mix(face_, p, q)))
            d.rectangle([x + w * .72, top + jag + 1, x + w, base], fill=rgba(mix(cote, (34, 42, 46), q)))
            if q < .1:
                d.line([x, top, x + w, top], fill=rgba(toit))
                if sd % 3 == 0:
                    d.line([x + w // 2, top - 9, x + w // 2, top], fill=rgba(toit))
                    if int(t * 2 + sd) % 3 == 0:
                        d.point((x + w // 2, top - 10), fill=rgba((255, 70, 70)))
            for wy in range(int(top) + 4, base - 3, 5):
                for wx in range(int(x) + 2, int(x + w) - 2, 4):
                    if r.random() < 0.60 * (1 - q * 1.5):
                        c = AMBER if r.random() < 0.7 else (150, 220, 255)
                        d.rectangle([wx, wy, wx + 1, wy + 1], fill=rgba(c if r.random() < .8 else mix(c, face_, .5)))
        else:
            xb, tp = x + 2, base - hh
            d.polygon([(xb, base), (xb + 2, tp + 2), (x + w * .55, tp - 3), (x + w - 3, base)], fill=rgba((104, 114, 112)))
            d.polygon([(x + w * .55, tp - 3), (x + w - 3, base), (x + w * .5, base)], fill=rgba((62, 72, 78)))
            d.line([xb + 2, base - 2, xb + 3, tp + 3], fill=rgba((158, 170, 160)))
            d.line([xb, base - 1, x + w - 3, base - 1], fill=rgba(MOSS))
        if 0.08 < q < 0.96:
            for i in range(7):
                px, py = x + r.random() * w, base - r.random() * h * (1 - q)
                fy = py + (t * 46 + i * 9) % 26
                if fy < base:
                    d.rectangle([px, fy, px + r.randint(0, 2), fy + 1], fill=rgba((150, 150, 150)))
            rr = 6 + 10 * math.sin(q * math.pi)
            for j in range(3):
                d.ellipse([x + j * w / 3 - rr * .6, base - rr * (.6 + .3 * j % 2), x + j * w / 3 + rr, base + 2], fill=(150, 150, 164, int(70 * math.sin(q * math.pi))))


# ---- le bunker de la Zone C
@lru_cache(None)
def bunker():
    fond = ciel((8, 14, 34), (30, 54, 78), (96, 116, 116), 3, .7, (110, 136, 156)).copy()
    lune(fond, 38, 66, 15, (236, 240, 232), .45)
    d = DR(fond)
    r = rng(5)
    for lay, (c, y, am) in enumerate((((40, 62, 78), 190, 11), ((28, 46, 60), 206, 8), ((18, 32, 44), 222, 6))):
        pts = [(x, y + int(am * math.sin(x * 0.045 + lay * 2.1))) for x in range(0, W + 4, 3)]
        d.polygon([(0, 262)] + pts + [(W, 262)], fill=rgba(c))
        for (x, yy) in pts[::2]:                                                 # cime de sapins
            hh = r.randint(5, 13) - lay
            d.polygon([(x - 3, yy + 2), (x, yy - hh), (x + 3, yy + 2)], fill=rgba(c))
    fond.alpha_composite(sol('terre', 72, (58, 66, 50), 12, recul=.8), (0, 248))
    b = new(W, H)
    dome = matiere('beton', W, H, (128, 138, 138), 8, taille=30)
    a = np.array(dome).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    nx, ny = (xx - 144) / 70.0, (yy - 248) / 98.0
    lum = np.clip(.98 - .52 * (nx * .75 + (ny + .5) * .55) - .28 * np.clip(np.hypot(nx, ny) - .7, 0, 1), .30, 1.35)
    a[:, :, :3] = np.clip(a[:, :, :3] * lum[:, :, None], 0, 255)
    dome = Image.fromarray(a.astype(np.uint8))
    fissures(dome, 5, 11, (80, 160, 178, 240), 40)
    salir(dome, (58, 92, 58), .60, 21, 20, (74, 150, W, 249))
    _coller(b, dome, _masque(lambda m: (m.pieslice([74, 150, 214, 346], 180, 360, fill=255), m.rectangle([0, 249, W, H], fill=0))))
    bd = DR(b)
    bd.rectangle([99, 193, 137, 248], fill=rgba((40, 46, 54))); bd.rectangle([102, 196, 134, 248], fill=rgba((70, 80, 88)))
    porte = matiere('metal', 26, 48, (92, 104, 112), 4, taille=13); salir(porte, RUST, .58, 3, 9)
    b.alpha_composite(porte, (105, 200)); bd.line([118, 200, 118, 248], fill=rgba((24, 28, 36)))
    bd.rectangle([108, 206, 115, 216], fill=rgba((20, 30, 40))); bd.rectangle([109, 207, 111, 209], fill=rgba((70, 96, 110)))
    b = outline(b)
    for i in range(12):
        vine(b, 84 + i * 8.5, 178 - int(24 * math.sin((i + 1) / 13 * 3.1)), 34 + (i * 23) % 44, 90 + i, 1, 94, 0, mix(LEAF, LEAF_D, (i % 4) / 3), 3, i % 4 == 0)
    bd = DR(b)
    bd.rectangle([87, 178, 149, 192], fill=rgba((232, 188, 52)), outline=rgba(OUT[:3])); bd.line([88, 191, 148, 191], fill=rgba((170, 126, 30)))
    b.alpha_composite(text_img("SITE-19 C", INK), (91, 180))
    for (x0, y0, x1, y1, w) in ((151, 160, 155, 116, 7), (155, 122, 150, 84, 5), (155, 120, 172, 94, 4), (153, 112, 134, 92, 4)):       # l'arbre qui crève le toit
        bd.line([x0, y0, x1, y1], fill=rgba((44, 34, 38)), width=w); bd.line([x0 - 2, y0, x1 - 1, y1], fill=rgba((92, 72, 62)))
    for (x, y, rx, ry, sd) in ((170, 92, 17, 11, 3), (132, 88, 16, 11, 4), (150, 76, 22, 14, 5), (160, 60, 15, 10, 6)):
        feuillage(b, x, y, rx, ry, sd, (56, 116, 70))
    return fond, b


# ---- le couloir : métal propre à gauche, jungle à droite
WW = 640


@lru_cache(None)
def tunnel():
    mur = matiere('metal', WW, 252, (120, 138, 148), 7, taille=40, n=9)
    d = DR(mur)
    ombrer(mur, (0, 60, WW, 252), 'haut', .55, 50)
    plafond = matiere('beton', WW, 62, (66, 78, 92), 9)
    mur.paste(plafond, (0, 0))
    for (y, h, c) in ((38, 9, (128, 144, 152)), (51, 5, (168, 92, 56)), (60, 4, (84, 100, 116))):       # tuyaux
        for q in range(h):
            k = math.sin((q + .7) / h * math.pi)
            d.line([0, y + q, WW, y + q], fill=rgba(mix((22, 26, 40), mix(c, (240, 246, 250), .35 if q == h // 3 else 0), .35 + .65 * k)))
        for x in range(18, WW, 74):
            d.rectangle([x, y - 1, x + 4, y + h], fill=rgba(mix(c, (20, 24, 36), .45))); d.line([x, y, x, y + h - 1], fill=rgba(mix(c, (255, 255, 255), .25)))
    d.rectangle([0, 186, WW, 197], fill=rgba((226, 184, 52)))
    for x in range(-14, WW, 14):
        d.polygon([(x, 197), (x + 7, 186), (x + 14, 186), (x + 7, 197)], fill=rgba((36, 36, 48)))
    d.line([0, 185, WW, 185], fill=rgba((244, 220, 130))); d.line([0, 198, WW, 198], fill=rgba((40, 48, 62)))
    d.rectangle([0, 246, WW, 251], fill=rgba((52, 62, 76))); d.line([0, 246, WW, 246], fill=rgba((116, 132, 144)))
    for x in range(110, 260, 150):                                                  # porte de service
        d.rectangle([x, 120, x + 38, 246], fill=rgba((44, 54, 68))); mur.alpha_composite(matiere('metal', 32, 120, (104, 118, 130), 3, taille=16), (x + 3, 126))
        d.rectangle([x + 10, 140, x + 28, 156], fill=rgba((24, 34, 48))); d.line([x + 12, 154, x + 20, 142], fill=rgba((86, 116, 134)))
        d.rectangle([x + 30, 186, x + 32, 194], fill=rgba((214, 220, 226)))
    salir(mur, RUST, lambda u: .86 - .46 * min(1, u * 1.5), 31, 17, (225, 34, WW, 250), .85)
    salir(mur, MOSS, lambda u: .92 - .50 * min(1, u * 1.35), 42, 24, (240, 34, WW, 250), .9)
    fissures(mur, 9, 5, (330, 70, WW, 246), 50)
    d = DR(mur)
    d.rectangle([232, 204, 276, 236], fill=rgba((244, 240, 230)), outline=rgba(OUT[:3])); d.rectangle([233, 205, 275, 211], fill=rgba(P['red']))
    d.line([233, 235, 275, 235], fill=rgba((190, 184, 172)))
    mur.alpha_composite(text_img("15 M", INK), (243, 217))
    return mur


def corridor(t, camx, dead_from=300, lit=1.0, actors=(), grow=1.0, ambiance=(.26, .31, .44), extra=()):
    camx = clamp(camx, 0, WW - W)
    im = new(W, H)
    im.paste(tunnel().crop((int(camx), 0, int(camx) + W, 252)), (0, 0))
    im.alpha_composite(sol('metal', 68, (104, 118, 130), 6, dx=int(camx), taille=40, recul=1.0), (0, 252))
    d = DR(im)
    if camx > 120:                                                                  # terre et mousse qui gagnent le sol
        r = rng(71)
        for i in range(46):
            wx = 300 + r.random() * 340; y = r.uniform(253, 316); p = 1 + (y - 252) / 26
            x = (wx - camx - 90) * p + 90
            if r.random() < (wx - 280) / 330 and -40 < x < W + 40:
                w = r.uniform(7, 20) * p * .6
                d.ellipse([x - w, y - 1.6 * p, x + w, y + 1.6 * p], fill=rgba(mix(MOSS, (60, 54, 40), r.random() * .8), 210))
    r_line = (254 - camx - 90)
    if -160 < r_line < 160:                                                         # la ligne rouge des 15 mètres
        d.polygon([(r_line + 88, 252), (r_line + 93, 252), (r_line * 3.4 + 98, H), (r_line * 3.4 + 82, H)], fill=rgba((206, 44, 56)))
    lampes = []
    for i in range(10):
        lx = 24 + i * 66 - camx
        if -70 < lx < W + 50:
            vive = 24 + i * 66 < dead_from
            f = (1.0 if vive else (.75 if int(t * 11 + i * 5) % 17 == 0 else 0)) * lit
            if not vive and f:
                once(('bz', i, int(t * 2)), 'buzz')
            d.rectangle([lx - 1, 72, lx + 31, 79], fill=rgba((44, 52, 64)))
            d.rectangle([lx, 74, lx + 30, 77], fill=rgba((238, 250, 255) if f else (70, 82, 92)))
            if f:
                lampes.append((lx + 15, 92, 118, COLD, .92 * f)); lampes.append((lx + 15, 262, 84, COLD, .55 * f, .34))
                faisceau(im, lx + 15, 78, math.pi / 2, 200, .26, COLD, .20 * f, 15)
    for i in range(30):
        vx = 296 + i * 12 - camx
        if -20 < vx < W + 20:
            vine(im, vx, 58 + (i * 7) % 14, 26 + (i * 41) % 96 * min(1, i / 8 + 0.3), 200 + i, grow, 90, t, mix(LEAF, LEAF_D, (i % 4) / 3), 3, i % 5 == 0, 1 + (i % 7 == 0))
    for i in range(14):
        vx = 324 + i * 25 - camx
        if -30 < vx < W + 30:
            fern(im, vx, 254, 13 + i * 1.9, 300 + i, grow, t, mix(LEAF, LEAF_D, (i % 3) / 2))
    for f in actors:
        f(im, camx)
    reflet(im, 253, .34)
    eclairer(im, lampes + list(extra), ambiance)
    poussieres(im, t, 6, 26)
    return im


def cam_box(img, x, y, t, k, led):
    """Caméra de surveillance dont l'objectif bourgeonne."""
    d = DR(img)
    d.rectangle([x + 6, y - 14, x + 9, y], fill=rgba((60, 70, 80))); d.line([x + 6, y - 14, x + 6, y], fill=rgba((110, 124, 136)))
    corps = matiere('metal', 24, 11, mix((196, 206, 212), RUST, .5 * k), 5, taille=30, n=7)
    d.rounded_rectangle([x - 5, y - 1, x + 21, y + 12], radius=2, fill=rgba(OUT[:3]))
    img.alpha_composite(corps, (int(x - 3), int(y)))
    if k > .2:
        salir(img, RUST, .74 - .22 * k, 8, 7, (int(x - 3), int(y), int(x + 21), int(y + 11)))
    d.line([x - 2, y, x + 19, y], fill=rgba((236, 242, 246)))
    d.rectangle([x - 9, y + 2, x - 4, y + 9], fill=rgba((30, 34, 46))); d.rectangle([x - 9, y + 4, x - 8, y + 7], fill=rgba((86, 126, 160)))
    d.rectangle([x + 15, y + 3, x + 16, y + 4], fill=rgba((255, 60, 60) if led else (60, 30, 34)))
    if led:
        glow(img, x + 15.5, y + 3.5, 9, (255, 60, 60), .6)
    if k > 0:
        for i, a in enumerate((150, 185, 215, 120, 240)):
            vine(img, x - 6, y + 6, 12 + i * 5, 500 + i, k, a, t, LEAF, 2, i in (0, 2))


# ---- la cellule en coupe : sas d'acier à gauche, pierre et forêt à droite
@lru_cache(None)
def cell_bg():
    bg = matiere('metal', W, H, (110, 126, 140), 3, taille=31, n=9)
    d = DR(bg)
    bg.paste(matiere('beton', 64, 42, (58, 68, 82), 4), (0, 0)); d.line([0, 42, 62, 42], fill=rgba((24, 30, 42)))
    d.rectangle([7, 69, 41, 93], fill=rgba(OUT[:3])); d.rectangle([8, 70, 40, 92], fill=rgba((230, 188, 50))); d.line([9, 71, 39, 71], fill=rgba((255, 230, 130)))
    bg.alpha_composite(text_img("BIO-C", INK), (10, 75))
    bg.paste(sol('metal', 72, (92, 104, 118), 5, w=66, fuite=62, taille=26), (0, 248))
    mur = matiere('pierre', 112, 248, (128, 126, 112), 166, n=9)
    salir(mur, (74, 104, 66), .58, 6, 26)
    bg.paste(mur, (70, 0))
    bg.paste(matiere('bois', 112, 28, (84, 62, 48), 2, taille=9), (70, 0)); ombrer(bg, (70, 28, W, 248), 'haut', .55, 40)
    d.pieslice([94, 50, 156, 112], 180, 360, fill=rgba((52, 52, 54))); d.rectangle([94, 80, 156, 124], fill=rgba((52, 52, 54)))
    d.arc([94, 50, 156, 112], 180, 360, fill=rgba((150, 148, 132))); d.line([92, 124, 158, 124], fill=rgba((160, 156, 138))); d.line([92, 125, 158, 125], fill=rgba((40, 40, 48)))
    ci = ciel((28, 40, 70), (66, 90, 122), (132, 158, 178), 8, .6, (176, 190, 210))
    vit = _masque(lambda m: (m.pieslice([99, 55, 151, 107], 180, 360, fill=255), m.rectangle([99, 80, 151, 119], fill=255)))
    _coller(bg, ci, vit)
    d.line([125, 55, 125, 119], fill=rgba((40, 40, 46)), width=2); d.line([99, 88, 151, 88], fill=rgba((40, 40, 46)), width=2)
    d.rectangle([138, 160, 179, 164], fill=rgba((108, 74, 46))); d.line([138, 160, 179, 160], fill=rgba((168, 122, 78))); d.line([138, 165, 179, 165], fill=rgba((34, 28, 32)))
    x = 141
    for i in range(8):
        w = 3 + i % 3; hh = 12 + (i * 5) % 7
        c = [(136, 54, 48), (60, 86, 106), (164, 130, 64), (92, 66, 98), (70, 104, 76)][i % 5]
        d.rectangle([x, 160 - hh, x + w, 159], fill=rgba(c)); d.line([x, 160 - hh, x, 159], fill=rgba(mix(c, (255, 240, 210), .4))); d.line([x + 1, 163 - hh, x + w, 163 - hh], fill=rgba(mix(c, AMBER, .6)))
        x += w + 1
    lit = matiere('bois', 48, 8, (124, 86, 54), 7, taille=8); bg.alpha_composite(lit, (133, 226)); d.rectangle([137, 233, 141, 248], fill=rgba((74, 52, 38)))
    d.rounded_rectangle([133, 216, 184, 227], radius=3, fill=rgba((150, 86, 70))); d.line([135, 217, 180, 217], fill=rgba((196, 128, 104)))
    for q in range(137, 180, 6):
        d.line([q, 218, q - 1, 226], fill=rgba((122, 66, 58)))
    bg.paste(sol('terre', 72, (86, 76, 54), 9, w=110, fuite=54), (70, 248))
    for i in range(26):
        r = rng(i + 400); x, y = r.uniform(72, W), r.uniform(250, 316)
        d.ellipse([x - 9, y - 2, x + 9, y + 2], fill=rgba(mix(MOSS, (40, 60, 44), r.random()), 190))
    ombrer(bg, (72, 60, 96, 248), 'gauche', .5, 22)
    return bg


def cell(t, light=1.0, rust=0.5, warm=False, plants=1.0, actors=(), nuit=0.0, lampe=None):
    """light : lampe du sas ; warm : jour doré par la fenêtre ; nuit 0..1 : obscurité."""
    im = cell_bg().copy()
    d = DR(im)
    for i in range(12):
        vine(im, 75 + i * 9.4, 24, 44 + (i * 37) % 92, 40 + i, plants, 90, t, mix(LEAF, LEAF_D, (i % 3) / 2), 3, i % 3 == 0)
    fern(im, 174, 252, 34, 3, plants, t); fern(im, 80, 252, 26, 4, plants, t, LEAF_D); fern(im, 150, 252, 17, 9, plants, t)
    grass(d, 71, W, 250, 12, t)
    on = (light if lampe is None else lampe) * (0 if int(t * 13) % 23 == 0 else 1)
    d.rectangle([16, 40, 48, 46], fill=rgba((40, 48, 60))); d.rectangle([18, 42, 46, 44], fill=rgba((236, 250, 255) if on > .3 else (70, 80, 90)))
    d.rectangle([61, 0, 73, H], fill=rgba((44, 54, 68))); d.line([61, 0, 61, H], fill=rgba((92, 108, 122))); d.line([73, 0, 73, H], fill=rgba((22, 26, 38)))
    d.rectangle([64, 60, 70, 246], fill=rgba((164, 206, 220))); d.rectangle([66, 60, 67, 246], fill=rgba((226, 246, 250))); d.line([70, 60, 70, 246], fill=rgba((96, 132, 150)))
    if rust > 0:
        salir(im, RUST, .74 - .30 * rust, 77, 8, (60, 24, 75, 252), .95)
    for i, by in enumerate((78, 118, 158, 198, 236)):
        c = mix((190, 200, 208), RUST, clamp(rust * 1.2))
        d.ellipse([60, by, 74, by + 8], fill=rgba(mix((60, 72, 86), (92, 50, 36), rust))); d.ellipse([64, by + 1, 70, by + 7], fill=rgba(c))
        d.point([(65, by + 2), (66, by + 2), (65, by + 3)], fill=rgba(mix(c, (255, 250, 235), .55))); d.line([65, by + 4, 69, by + 4], fill=rgba(INK))
    vine(im, 60, 250, 96, 21, plants * rust, -96, t, LEAF_D)
    for f in actors:
        f(im)
    jour = (255, 220, 150) if warm else (150, 196, 255)
    q = (1 - nuit)
    for dx, f in ((-13, .30), (9, .38)):
        faisceau(im, 125 + dx, 100, math.pi / 2 + .10, 176, .13, jour, f * (.45 + .55 * q), 11)
    eclairer(im, [(32, 60, 128, COLD, 1.15 * on), (32, 250, 60, COLD, .5 * on, .4), (125, 88, 96, jour, .95 * (.5 + .5 * q)), (122, 236, 74, jour, .95 * (.35 + .65 * q), .7)],
             tuple(lerp(a, b, nuit) for a, b in zip((.44, .44, .46) if warm else (.32, .38, .48), (.13, .17, .28))))
    poussieres(im, t, 8, 26, zone=(74, 60, W, 250))
    return im


# ---- le couvent
@lru_cache(None)
def convent_bg(night):
    if night:
        s = ciel((8, 12, 28), (26, 36, 62), (54, 66, 90), 5, .9, (70, 84, 118)).copy()
        herbe, mur, toit, bois = (34, 54, 50), (92, 98, 116), (52, 56, 78), (74, 46, 38)
    else:
        s = ciel((226, 146, 104), (250, 204, 140), (255, 236, 190), 6, .8, (255, 226, 180)).copy()
        lune(s, 38, 104, 17, (255, 246, 214), .8, soleil=True)
        herbe, mur, toit, bois = (128, 148, 76), (206, 182, 148), (146, 92, 72), (96, 58, 42)
    d = DR(s)
    loin = mix(herbe, (60, 80, 120) if night else (250, 206, 150), .55)
    d.polygon([(0, 226)] + [(x, 196 - int(12 * math.sin(x * 0.026 + 2))) for x in range(0, W + 6, 6)] + [(W, 230), (0, 230)], fill=rgba(loin))
    d.polygon([(0, 214)] + [(x, 206 - int(16 * math.sin(x * 0.018 + 0.4))) for x in range(0, W + 6, 6)] + [(W, H), (0, H)], fill=rgba(mix(herbe, loin, .35)))
    s.alpha_composite(sol('terre', 92, herbe, 14, recul=.7), (0, 228))
    pi = matiere('pierre', W, H, mur, 12, taille=9, n=8); to = matiere('brique', W, H, toit, 3, taille=5, n=7)
    nef = _masque(lambda m: m.rectangle([88, 150, 168, 213], fill=255)); clo = _masque(lambda m: m.rectangle([72, 100, 96, 215], fill=255))
    tn = _masque(lambda m: m.polygon([(82, 152), (98, 122), (160, 122), (176, 152)], fill=255)); tc = _masque(lambda m: m.polygon([(67, 103), (84, 62), (101, 103)], fill=255))
    b = new(W, H)
    _coller(b, pi, nef); _coller(b, to, tn); _coller(b, pi, clo); _coller(b, to, tc)
    ombrer(b, (88, 150, 168, 214), 'haut', .5, 16); ombrer(b, (97, 150, 112, 214), 'gauche', .5, 14); ombrer(b, (86, 60, 101, 215), 'droite', .45, 14)
    bd = DR(b)
    bd.rectangle([79, 107, 89, 121], fill=rgba(INK)); bd.ellipse([81, 110, 87, 117], fill=rgba((212, 168, 72))); bd.point((82, 112), fill=rgba((255, 236, 170)))
    for wx in (104, 122, 140, 156):
        c = (255, 206, 118) if night else (126, 160, 184)
        bd.pieslice([wx - 1, 159, wx + 11, 172], 180, 360, fill=rgba((40, 36, 44))); bd.rectangle([wx - 1, 165, wx + 11, 186], fill=rgba((40, 36, 44)))
        bd.pieslice([wx, 160, wx + 10, 172], 180, 360, fill=rgba(c)); bd.rectangle([wx, 166, wx + 10, 184], fill=rgba(c))
        bd.line([wx + 5, 160, wx + 5, 184], fill=rgba((40, 36, 44))); bd.line([wx, 173, wx + 10, 173], fill=rgba((40, 36, 44))); bd.line([wx - 2, 186, wx + 12, 186], fill=rgba(mix(mur, (255, 255, 255), .3)))
    bd.pieslice([74, 174, 94, 196], 180, 360, fill=rgba((44, 34, 36))); bd.rectangle([74, 185, 94, 214], fill=rgba((44, 34, 36)))
    bd.pieslice([76, 176, 92, 194], 180, 360, fill=rgba(bois)); bd.rectangle([76, 185, 92, 214], fill=rgba(bois))
    for q in (80, 84, 88):
        bd.line([q, 178, q, 214], fill=rgba(mix(bois, (0, 0, 0), .35)))
    b = outline(b)
    bd = DR(b); bd.line([84, 50, 84, 62], fill=rgba((210, 190, 120) if night else INK)); bd.line([80, 54, 88, 54], fill=rgba((210, 190, 120) if night else INK))
    s.alpha_composite(b)
    d = DR(s)
    che = mix(herbe, (200, 180, 150) if not night else (120, 124, 140), .42)
    d.polygon([(76, 215), (92, 215), (80, 250), (46, H), (-14, H), (0, 296), (52, 252)], fill=rgba(che))
    r = rng(4)
    for i in range(70):
        y = r.uniform(217, 318); k = (y - 215) / 105
        x = lerp(84, 10, k) + r.uniform(-1, 1) * lerp(7, 30, k)
        d.line([x, y, x + 1 + 3 * k, y], fill=rgba(mix(che, (20, 22, 34) if r.random() < .6 else (255, 244, 220), .3)))
    return s


def rain(img, t, n=80, col=(170, 192, 230)):
    d = ImageDraw.Draw(img, 'RGBA')
    r = rng(3)
    for i in range(n):
        v = r.uniform(.6, 1.3)
        x = (r.uniform(0, W + 40) - t * 70 * v) % (W + 40) - 10
        y = (r.uniform(0, H) + t * 330 * v) % H
        d.line([x, y, x - 2.4 * v, y + 9 * v], fill=col + (int(90 * v),))
    for i in range(16):                                                     # éclaboussures
        xx, yy = (i * 37 + int(t * 9) * 31) % W, 246 + (i * 23) % 70
        d.line([xx, yy, xx + 3, yy], fill=col + (130,)); d.point((xx + 1, yy - 2), fill=col + (120,))


# ---- la falaise de Cornouailles
@lru_cache(None)
def cliff_bg():
    s = ciel((10, 10, 34), (52, 42, 96), (130, 92, 138), 12, .8, (104, 88, 150)).copy()
    lune(s, 90, 122, 72, (240, 230, 208), .55)
    mer = np.clip(.30 + (bruit(W, 40, 3, 5, 2, 7.0) - .5) * .7, 0, .99)
    yy, xx = np.mgrid[0:40, 0:W]
    mer = np.clip(mer + np.clip(1 - np.abs(xx - 90) / (30 + yy * 1.6), 0, 1) * .42 * (bruit(W, 40, 2, 6, 1, 6.0) > .52), 0, .99)
    s.paste(en_couleurs(mer.astype(np.float32), (74, 78, 140), 8, eclat=.9), (0, 226))
    h_ = bruit(W, 70, 11, 21, 4, 1.8)
    gy, gx = np.gradient(h_ * 9)
    roc = en_couleurs(np.clip(.40 + (h_ - .5) * .4 - gy * .34 - gx * .16, 0, .99).astype(np.float32), (62, 64, 90), 8, eclat=.4)
    m = _masque(lambda q: q.polygon([(0, 252), (22, 256), (40, 254), (70, 259), (96, 255), (118, 260), (140, 257), (162, 262), (W, 257), (W, H), (0, H)], fill=255))
    r_ = new(W, H); r_.paste(roc, (0, 250)); _coller(s, r_, m)
    ombrer(s, (0, 262, W, H), 'bas', .85, 58)
    return s


def lampadaire(img, x, on, t, k=0.0):
    d = DR(img)
    d.rectangle([x, 168, x + 2, 254], fill=rgba((44, 50, 62))); d.line([x, 168, x, 254], fill=rgba((96, 108, 122)))
    d.line([x, 169, x + 12, 164], fill=rgba((44, 50, 62)), width=2); d.rectangle([x - 2, 250, x + 4, 256], fill=rgba((40, 46, 58)))
    d.rectangle([x + 8, 162, x + 18, 165], fill=rgba((52, 58, 72))); d.rectangle([x + 9, 165, x + 17, 167], fill=rgba((255, 238, 180) if on else (70, 72, 82)))
    if on:
        faisceau(img, x + 13, 167, math.pi / 2, 120, .30, AMBER, .42, 5)
    vine(img, x + 1, 254, 86 * k, 61, 1.0, -90, t, LEAF, 3, True)


@lru_cache(None)
def panier(k=0.0):
    """Un panier d'osier, une enfant endormie dans une couverture, deux petits bois. k : lumière de la porte derrière."""
    im = new(68, 62); d = ImageDraw.Draw(im)
    d.ellipse([12, 20, 58, 46], fill=rgba((206, 194, 172))); d.ellipse([12, 24, 40, 46], fill=rgba((176, 162, 144))); d.arc([14, 21, 56, 44], 200, 330, fill=rgba((244, 236, 216)))
    for q in (20, 26, 33):
        d.line([q, 26, q + 6, 40], fill=rgba((150, 136, 124)))
    for (a, b) in (((34, 20), (28, 10)), ((30, 13), (25, 14)), ((50, 19), (56, 9)), ((54, 12), (59, 13))):                # bois naissants
        d.line([a, b], fill=rgba(BONE), width=2)
    d.ellipse([28, 15, 56, 41], fill=rgba((238, 198, 166))); d.ellipse([28, 20, 40, 40], fill=rgba((216, 164, 136))); d.ellipse([33, 17, 54, 36], fill=rgba((246, 212, 182)))
    d.pieslice([27, 13, 57, 37], 190, 350, fill=rgba((164, 88, 54))); d.ellipse([31, 20, 54, 38], fill=rgba((246, 212, 182)))
    for x, y in ((36, 19), (41, 18), (47, 19), (51, 21)):
        d.line([x, y - 3, x - 2, y + 3], fill=rgba((196, 114, 70)))
    d.arc([34, 25, 41, 31], 20, 160, fill=rgba((96, 52, 50)), width=1); d.arc([45, 25, 52, 31], 20, 160, fill=rgba((96, 52, 50)), width=1)
    d.ellipse([32, 30, 37, 34], fill=rgba((240, 168, 150))); d.ellipse([49, 30, 54, 34], fill=rgba((240, 168, 150))); d.line([42, 31, 44, 31], fill=rgba((206, 150, 128))); d.arc([41, 32, 46, 36], 20, 160, fill=rgba((186, 96, 92)))
    d.polygon([(8, 36), (60, 36), (56, 58), (12, 58)], fill=rgba((142, 98, 58)))
    for y in range(37, 58, 4):
        for x in range(8, 60, 6):
            o = 3 if (y // 4) % 2 else 0
            if 9 + (y - 36) * .2 < x + o < 57 - (y - 36) * .2:
                d.line([x + o, y, x + o + 3, y], fill=rgba((196, 146, 92))); d.line([x + o, y + 2, x + o + 3, y + 2], fill=rgba((92, 60, 40)))
    d.rectangle([6, 34, 62, 38], fill=rgba((176, 126, 76))); d.line([6, 34, 62, 34], fill=rgba((230, 184, 124))); d.line([6, 38, 62, 38], fill=rgba((84, 54, 38)))
    d.polygon([(20, 36), (48, 36), (44, 46), (34, 43), (26, 47)], fill=rgba((206, 194, 172))); d.line([(26, 47), (34, 43), (44, 46)], fill=rgba((150, 136, 124)))
    return outline(im)


def lettre(t, k=1.0, nom=0, fleur=0.0):
    """Gros plan sur la lettre : papier froissé sur la mousse, écriture illisible, la signature, puis une fleur qui pousse."""
    img = _table_mousse().copy()
    d = DR(img)
    p = [(17, 92), (162, 84), (166, 238), (22, 247)]
    d.polygon([(x + 5, y + 6) for x, y in p], fill=(6, 8, 12, 150))
    pap = en_couleurs(np.clip(.74 + (bruit(W, H, 34, 9, 3) - .5) * .30 + (bruit(W, H, 3, 10, 1) - .5) * .05, 0, .99).astype(np.float32), (238, 226, 198), 9, eclat=.8)
    _coller(img, pap, _masque(lambda m: m.polygon(p, fill=255)))
    d.line([(17, 92), (162, 84)], fill=rgba((255, 250, 234))); d.line([(19, 168), (164, 160)], fill=(150, 136, 116, 120)); d.line([(19, 169), (164, 161)], fill=(255, 252, 238, 150))
    for i in range(6):
        y = 108 + i * 12; x = 32; r = rng(i + 3)
        while x < 146 - (i * 17) % 30 and (i * 0.09 + x / 1500) < k:
            w = r.randint(5, 14)
            pts = [(x + q * .5, y - (x + q * .5) * .055 + 4 + math.sin(q * .85 + i) * 1.5 - (3 if (q + i * 3 + w) % 11 == 0 else 0)) for q in range(w * 2)]
            d.line(pts, fill=rgba((58, 60, 112)))
            x += w + 4
    if nom:
        im = text_img("TON PÈRE"[:nom], (44, 44, 100), scale=2).rotate(3, expand=True, resample=Image.NEAREST)
        paste(img, im, 56, 188)
    if fleur > 0:
        for i, a in enumerate((-118, -92, -66, -40)):
            vine(img, 132 + i * 3, 250, 34 + i * 7, 610 + i, clamp(fleur * 1.4 - i * .12), a, t, LEAF, 3, True, 2)
    eclairer(img, [(92, 150, 150, AMBER, 1.05)], (.36, .38, .52))
    return img


@lru_cache(None)
def _table_mousse():
    im = matiere('terre', W, H, (62, 80, 52), 17)
    salir(im, MOSS, .46, 5, 26); salir(im, (96, 128, 70), .66, 6, 9)
    for i in range(16):
        r = rng(900 + i); x, y = r.choice((r.uniform(-4, 14), r.uniform(168, 184), r.uniform(0, W))), r.uniform(0, H)
        if not (14 < x < 166 and 84 < y < 250):
            fern(im, x, y, r.uniform(12, 22), 40 + i, 1, 0, mix(LEAF, LEAF_D, r.random()))
    return im


def dossier(t, tampon=0.0):
    """Le dossier de la Coalition, sous une lampe de bureau. tampon 0..1 : il tombe."""
    img = _bureau().copy()
    d = DR(img)
    if tampon > 0:
        st = text_img("ÉLIMINER", (206, 30, 42), scale=2)
        box = new(st.width + 14, st.height + 8); bd = ImageDraw.Draw(box)
        bd.rectangle([0, 0, box.width - 1, box.height - 1], outline=rgba((206, 30, 42)), width=2); bd.rectangle([3, 3, box.width - 4, box.height - 4], outline=rgba((206, 30, 42)))
        box.alpha_composite(st, (7, 2))
        a = np.array(box); us = bruit(box.width, box.height, 4, 3, 2) < .24; a[us, 3] = a[us, 3] // 4                      # encre usée
        box = Image.fromarray(a)
        n = lerp(2.2, 1.0, ease_out(tampon))
        box = box.resize((int(box.width * n), int(box.height * n)), Image.NEAREST).rotate(9, expand=True, resample=Image.NEAREST)
        paste(img, box, 92 - box.width / 2, 238 - box.height / 2)
    sw = math.sin(t * 1.1) * 8
    eclairer(img, [(88 + sw, 150, 172, (255, 222, 164), 1.22)], (.16, .15, .24))
    return img


@lru_cache(None)
def _bureau():
    img = matiere('bois', W, H, (112, 70, 50), 4, taille=26)
    d = DR(img)
    d.polygon([(20, 80), (168, 72), (172, 274), (26, 284)], fill=(8, 5, 10, 150))
    _coller(img, matiere('platre', W, H, (178, 138, 86), 3), _masque(lambda m: (m.polygon([(12, 66), (162, 60), (166, 264), (18, 272)], fill=255), m.polygon([(96, 63), (108, 52), (146, 50), (152, 61)], fill=255))))
    _coller(img, matiere('platre', W, H, (232, 224, 204), 8, contraste=.6), _masque(lambda m: m.polygon([(20, 74), (156, 69), (160, 258), (24, 263)], fill=255)))
    d.line([(20, 74), (156, 69)], fill=rgba((255, 252, 240)))
    img.alpha_composite(text_img("KTE-9927", (40, 36, 48), scale=2), (32, 80)); img.alpha_composite(text_img("DOSSIER SECRET", (160, 36, 46)), (32, 108))
    d.rectangle([31, 123, 87, 187], fill=rgba((248, 246, 240)), outline=rgba((120, 112, 110)))
    ph = closeup(None, 0.0, 'calme', light='froid', shot=(19, 28, 44), yaw=.3, blink=False, derive=0, **ELLE).crop((0, 0, 52, 60)).convert('L')
    a = np.asarray(ph).astype(np.float32) / 255
    img.alpha_composite(en_couleurs(np.clip(a * 1.25 + .05, 0, .99), (142, 128, 116), 7, eclat=.6), (33, 125))          # photo d'identité, en noir et blanc
    d.rectangle([46, 118, 72, 126], fill=(196, 200, 204, 230)); d.line([46, 118, 72, 118], fill=rgba((240, 244, 248)))              # trombone, adhésif
    for i in range(7):
        w = 54 - (i * 13) % 22
        d.rectangle([94, 128 + i * 9, 94 + w, 131 + i * 9], fill=rgba((26, 24, 34) if i in (1, 4) else (150, 142, 134)))
    img.alpha_composite(text_img("MENACE : NIVEAU 4", (40, 36, 48)), (34, 194))
    for i in range(5):
        d.rectangle([34 + i * 14, 210, 44 + i * 14, 218], fill=rgba(P['red'] if i < 4 else (200, 190, 172)), outline=rgba((90, 30, 40)))
    return img


@lru_cache(None)
def _homme():
    return fx.agrandir(man(True, rim=(150, 180, 210)), 2).resize((60, 124), Image.NEAREST)


@lru_cache(None)
def elle_de_dos(e):
    """Sa silhouette vue de dos, au premier plan ; e = force de la lumière de l'onde sur ses bords."""
    c = mix((120, 140, 210), STAR, e)
    return face.visage(scale=27, w=W, h=H, ox=90, oy=228, yaw=math.pi - .001, lumiere=(0, .6, .8), ambiance=.05, force=.05, teinte=((.5, .55, .9), (.7, .8, 1.1)),
                    contre=(((-.75, .45, -.45), c, .75 + .25 * e), ((.75, .45, -.45), c, .75 + .25 * e)), **ELLE)


# ============================================================ S1 AVERTISSEMENT, la ville devient pierre, la Zone C, il lève les yeux
class E1:
    dur, apres = 9.9, .5

    def ville(self, t, w):
        k = ease((t - w) / 2.2)
        img = ciel((8, 12, 34), (30, 44, 92), (92, 100, 150), 2, .6).copy()
        stars(img, t, k); lune(img, 146, 128, 10)
        city(img, t, k)
        rue = sol('beton', 84, (44, 52, 80), 3); pre = sol('terre', 84, (56, 92, 58), 5)
        q = k * 2.2 * 100
        m = Image.new("L", (W, 84), 0); ImageDraw.Draw(m).ellipse([90 - q, -q * .42, 90 + q, q * .42], fill=255)
        rue.paste(pre, (0, 0), m); img.paste(rue, (0, 236))
        reflet(img, 236, .62 * (1 - k) + .12, rugueux=.6)
        d = DR(img)
        if 0 < k < 1:                                                 # l'anneau de lumière
            for w, a in ((5, 60), (3, 120), (1, 255)):
                d.ellipse([90 - q, 238 - q * .42, 90 + q, 238 + q * .42], outline=STAR + (int(a * (1 - k * .5)),), width=w)
            for i in range(26):
                an = i / 26 * math.tau
                x, y = 90 + math.cos(an) * q, 238 + math.sin(an) * q * .42
                d.line([x, y, x, y - 5 - 6 * abs(math.sin(t * 20 + i * 2))], fill=STAR + (150,))
        if k > .3:
            grass(DR(img), 0, W, 318, 41, t, (40, 84, 60), 20)
        e = math.sin(clamp(k) * math.pi)
        glow(img, 90, 238, 40 + 60 * e, STAR, .8 * e)
        paste(img, elle_de_dos(round(e * 4) / 4), 0, 0)
        return img, k

    def zone_c(self, t, b):
        fond, dome = bunker()
        img = fond.copy()
        brume(img, t, 172, 258, (150, 184, 196), .55)
        img.alpha_composite(dome)
        morte = t > 1.25 and not (1.45 < t < 1.55)
        lampadaire(img, 20, True, t); lampadaire(img, 70, not morte, t, ease((t - 1.0) / 1.5))
        if t > 1.25:
            once('lampoff', 'buzz', t=b + 1.25); once('lampoff2', 'switch', t=b + 1.55); once('pousse', 'scurry', t=b + 1.3)
        x = lerp(-34, 40, min(1, t / 2.0))
        spr, _ = doctor(phase=(x / 26) % 1 if t < 2.0 else None, prop='bag')
        ground_shadow(img, x + 18, 260, 18, light_x=34)
        paste(img, spr, x, 260 - 64)
        grass(DR(img), 0, W, 300, 31, t, (30, 52, 44), 12)
        L = [(33, 176, 96, AMBER, 1.25), (33, 258, 56, AMBER, .9, .36), (118, 186, 40, (190, 220, 255), .35), (38, 66, 80, (220, 230, 240), .5)]
        if not morte:
            L += [(83, 176, 90, AMBER, 1.1), (83, 258, 52, AMBER, .8, .36)]
        eclairer(img, L, (.40, .48, .62))
        fireflies(img, t, 6, (10, 180, 172, 292), 16)
        return img

    def frame(self, t0):
        layer = new(W, H)
        if fx.warning_card(layer, ("THÈMES SENSIBLES", "MORT D'UN PARENT"), t0):
            return new(W, H, rgba(BLACK)), None, layer, {'bloom': 0}
        onde = clamp(quand("toute l'humanité", -.1, 3.4), 3.0, 4.1)    # l'onde part sur ces mots
        b, c = minutage(("ce soir", -.2, 5.9), ("lui rend visite", -.35, 8.0), mini=2.0)
        b = max(b, onde + 2.35); c = max(c, b + 2.0)
        if t0 < b:                                                    # ACCROCHE : une onde efface la ville
            t, w = t0 - 2.4, onde - 2.4
            img, k = self.ville(t, w)
            once('wave', 'reveal', t=onde)
            for i in range(7):
                once(('fall', i), 'thud' if i % 2 else 'static', t=onde + .2 + i * .29)
            titre(layer, t, 27, LEAF_L, fin=b - 2.4 - .5)
            ch = math.exp(-(t - w) * 5) if t > w else 0
            return img, (1 + .16 * ease(t / (b - 2.4)), 90, 236), layer, {'vignette': .4, 'tension': .3 * k, 'choc': ch}
        if t0 < c:
            img = self.zone_c(t0 - b, b)
            caption(layer, "SITE-19 - ZONE BIO C", b + .3, t0, y=22, accent=LEAF)
            return img, (1 + .08 * ease((t0 - b) / 2.2), 100, 220), layer, {'vignette': .4}
        tt = t0 - c                                                   # il lève les yeux vers l'arbre
        img, cam = reaction(self.zone_c(2.3, b), tt, 'calme', 'curieux', t0=.30, light={**face.LUMIERES['froid'], 'contre': (((-.85, .35, -.35), AMBER, .9),)},
                            look=(.10, .26), pitch=.05, bubble='?', bubble_t=.75)
        once('hm', 'boop', t=c + .75)
        fireflies(img, tt, 9, (4, 30, 176, 130), 7)
        return img, cam, layer, {'vignette': .4}


# ============================================================ S2 LE COULOIR : le métal, la ligne rouge, puis la jungle
class E2:
    dur, apres = 12.0, .4

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.42, 'tension': 0.0}
        cam = None

        def doc(x, rim=None, **kw):
            def f(img, camx):
                spr, _ = doctor(rim=rim, **kw)
                ground_shadow(img, x - camx + 18, 255, 18)
                paste(img, spr, x - camx, 255 - 64)
            return f
        a, b, c, d, e = minutage(("à moins de", -.15, 2.9), ("d'elle", -.1, 4.5), ("a fabriqué", -.05, 6.1), ("état sauvage", -.1, 8.2), ("les machines", -.15, 9.4), mini=1.15)
        if t < a:                                                     # travelling dans le métal propre
            x = lerp(-20, 128, t / a)
            img = corridor(t, x - 60, actors=[doc(x, phase=(x / 26) % 1, prop='bag')], extra=[(x - clamp(x - 60, 0, WW) + 18, 215, 50, COLD, .30)])
            av = new(W, H); dr = ImageDraw.Draw(av)
            for k in range(3):
                px = (k * 190 - x * 2.1) % 570 - 90
                dr.rectangle([px, 0, px + 26, H], fill=rgba((14, 18, 30))); dr.rectangle([px + 3, 0, px + 5, H], fill=rgba((52, 66, 88)))
            fxd['avant'] = (av, 2.6)
            caption(layer, "SCP-166 : À 30 MÈTRES", 0.4, t, y=22, accent=LEAF)
        elif t < b:                                                   # plan de coupe au ralenti : le pied passe la ligne
            tt = t - a                                                # il avance, hésite devant la ligne, puis la franchit
            pas = max(.75, b - a - .85); fr = pas + .22
            arret = .58 < tt < pas
            x = 204 + 34 * min(tt, .58) + 30 * max(0, tt - pas)
            img = crop2(corridor(t, 170, actors=[doc(x, phase=None if arret else (x / 26) % 1, prop='bag', bob=1 if .58 < tt < .72 else 0)], ambiance=(.46, .50, .60)), 44, 182, 60, 107)
            once('line', 'boop', t=a + fr); once('line2', 'hit', t=a + fr + .03)
            fxd['tension'] = 0.35 if tt > fr else 0
            fxd['choc'] = .5 * math.exp(-(tt - fr) * 8) if tt > fr else 0
            cam = (1 + .06 * ease(tt / (b - a)), 100, 190)
        elif t < c:                                                   # les néons meurent, les feuilles passent devant nous
            x = 300 + 42 * (t - b)
            img = corridor(t, x - 60, actors=[doc(x, phase=(x / 26) % 1, prop='bag')], ambiance=(.24, .32, .40), extra=[(78, 214, 66, (190, 240, 210), .55)])
            fxd['avant'] = (feuilles_proches(x * 2.2, t), 2.4)
            caption(layer, "ZONE DES 15 MÈTRES", b + .15, t, y=22, accent=P['red'], glitch=True)
            fxd['tension'] = 0.3
        elif t < d:                                                   # il remonte ses lunettes, inquiet, sous un néon qui lâche
            tt = t - c
            fl = (.35 if int(t * 13) % 7 in (0, 2) else 1.0) if tt < 1.5 else .8
            if fl < .5:
                once(('neon', int(t * 5)), 'buzz')
            img = corridor(t, 440, lit=fl, ambiance=(.42, .52, .56))
            img = closeup(img, tt, 'curieux', 'inquiet', round(clamp((tt - .9) / .3) * 4) / 4, light='neon', dim=fl, yaw=.62, geste='lunettes', gk=clamp((tt - .10) / .75), glint=(tt - .85) / .5 if .85 < tt < 1.35 else None,
                          look=(.02, .05) if tt < 1.4 else (-.30, .02))
            once('lun', 'switch', t=c + .85)
            cam = (1 + .10 * ease(tt / 2.2), 90, 165)
            fxd['tension'] = .25
        elif t < e:                                                   # la jungle se referme derrière lui
            tt = t - d
            img = corridor(t, 440, actors=[doc(506, front='down', prop='bag', blink=auto_blink(t, 2.2), mouth='open' if tt < .9 else 'neutral', bob=1 if tt < 0.15 else 0),
                                           lambda im, c_: [vine(im, 4 + i * 11, 256, 82, 700 + i, ease((tt - i * 0.08) / .9), -90, t, LEAF, 3, True, 2) for i in range(6)]],
                           ambiance=(.24, .34, .40), extra=[(84, 214, 78, (200, 244, 214), .85)])
            for i in range(5):
                once(('sprout', i), 'scurry' if i % 2 else 'hop', t=d + .05 + i * 0.16)
            fireflies(img, t, 9, (10, 90, 170, 240), 9)
            cam = (1.05 + 0.24 * ease(tt / 1.6), 85, 205)
            fxd['avant'] = (feuilles_proches(200 + tt * 14, t, 6), 2.4)
            fxd['tension'] = 0.3
        else:                                                         # la caméra s'éteint sur « meurent », fleurit sur « des plantes »
            tt = t - e
            mort = max(.5, quand("meurent", .12, e + .9) - e); pousse = max(mort + .3, quand("des plantes", -.1, e + 1.6) - e)
            k = ease((tt - pousse) / 1.5)
            img = corridor(t, 420, lit=.45, actors=[lambda im, c_: cam_box(im, 96, 104, t, max(k, .30 * ease((tt - mort) / .3)) if tt > mort else 0, tt < mort and int(t * 6) % 2)], ambiance=(.44, .50, .56), extra=[(92, 104, 66, COLD, .74 if tt < mort else .58)])
            img = crop2(img, 62, 62, 60, 107)
            once('cam', 'static', t=e + mort); once('cam2', 'switch', t=e + mort + .04); once('grow1', 'creak', t=e + pousse); once('grow2', 'scurry', t=e + pousse + .35); once('grow3', 'chime', t=e + pousse + 1.0)
            if mort < tt < mort + .12:
                img = shake(img, t, 1)
            cam = (1 + .20 * ease(tt / 4.0), 92, 140)
            fxd['tension'] = .15
        return img, cam, layer, fxd


# ============================================================ S3 LE SAS : la lampe meurt, le métal s'effrite, quelque chose se lève
class E3:
    dur, apres = 9.9, .7

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.5, 'tension': 0.2}
        cam = None
        nuit = max(1.2, quand("s'éteint", .08, 2.2))
        a, b, c, d = minutage(("le métal", -.1, 3.3), ("et dans le noir", -.1, 4.9), ("avec des bois", -1.0, 7.0), ("avec des bois", .1, 8.1), mini=1.0)
        a = max(a, nuit + .45); b = max(b, a + 1.1); c = max(c, b + 1.9); d = max(d, c + 1.0)
        if t < a:                                                     # la lampe lâche sur « s'éteint »
            on = t < nuit and not (nuit - .6 < t < nuit - .5 or nuit - .3 < t < nuit - .2)

            def doc(im):
                spr, _ = doctor(prop='bag', blink=auto_blink(t, 2), mouth='neutral' if on else 'open')
                ground_shadow(im, 28, 252, 18); paste(im, spr, 10, 252 - 64)
            img = cell(t, 1.0 if on else 0.0, 0.3 + 0.1 * t, nuit=.86 if on else 1.0, actors=[doc])
            for i, bt in enumerate((nuit - .6, nuit - .3)):
                once(('fl', i), 'buzz', t=bt)
            once('out', 'switch', t=nuit)
            caption(layer, "SAS DE SÉCURITÉ", 0.2, t, y=22, accent=STEEL)
            cam = (1 + 0.14 * t / a, 60, 205)
        elif t < b:                                                   # gros plan : la rouille mange les boulons
            tt = t - a
            img = cell(t, 0.0, 0.45 + 0.55 * ease(tt / 1.2), nuit=0, lampe=1.0)
            d = DR(img)
            fall = max(0, tt - 0.75)
            d.ellipse([60, 158, 74, 166], fill=rgba((60, 34, 28))); d.rectangle([65, 160, 69, 165], fill=rgba((14, 10, 14)))
            by = 159 + 210 * fall * fall
            d.ellipse([64 + fall * 6, by, 70 + fall * 6, by + 6], fill=rgba((186, 112, 60))); d.point((66 + fall * 6, by + 1), fill=rgba((250, 200, 140)))
            r = rng(int(t * 12))
            for _ in range(14):
                d.point((58 + r.randrange(20), 146 + r.randrange(90)), fill=rgba((216, 140, 76)))
            img = crop2(img, 38, 124, 60, 107)
            once('rust', 'creak', t=a + .1); once('bolt', 'clank', t=a + 1.05); once('bolt2', 'clank', t=a + 1.3)
            for i in range(4):
                once(('crumb', i), 'paper', t=a + .2 + i * 0.25)
            fxd['tension'] = 0.35
            cam = (1 + .10 * tt / 1.6, 90, 150)
        elif t < c:                                                   # par-dessus son épaule : dans le noir, ça se lève
            tt = t - b
            leve = clamp(quand("quelque chose", -.1, b + .8) - b, .35, max(.4, c - b - 1.45))
            k = ease((tt - leve) / 1.05)
            img = cell(t, 0.0, 1.0, nuit=.50, actors=[lambda im: (glow(im, 126, 178, 64, (150, 200, 240), .95), faisceau(im, 122, 60, math.pi / 2, 240, .16, (170, 214, 255), .42, 14))])
            img = crop2(img, 64, 112, 90, 160)
            g = en_pied('elle', 17, 176, False, (18, 19, 44), (150, 204, 236), False)
            lay = new(W, H); paste(lay, g, 124 - g.width // 2, lerp(262, 106, k)); lay.paste((0, 0, 0, 0), (0, 282, W, H))
            img.alpha_composite(lay)
            if k > .97 and not leve + 1.35 < tt < leve + 1.45:        # ses yeux s'ouvrent
                for ex, ey in g.yeux:
                    glow(img, 124 - g.width // 2 + ex, 106 + ey, 9, (150, 255, 210), .7); DR(img).rectangle([124 - g.width // 2 + ex - 1, 106 + ey, 124 - g.width // 2 + ex + 1, 106 + ey + 1], fill=rgba((220, 255, 236)))
            for i, (fx_, fh) in enumerate(((92, 34), (118, 26), (146, 38), (170, 30))):
                fern(img, fx_, 290, fh, 51 + i, 1, t, (44, 84, 74))
            poussieres(img, t, 3, 30, (200, 226, 255))
            epaule(img, tt, 'gauche', nuance=.62)
            for i, ht in enumerate((b + leve + .1, b + leve + .45, b + leve + .95)):
                once(('hoof', i), 'step', 'wood', t=ht); once(('hoofb', i), 'thud', t=ht)
            once('wh', 'whisper', t=b + .2); once('br', 'breath', t=b + .1)
            cam = (1 + 0.16 * ease(tt / (c - b)), 124, 170)
            fxd['tension'] = 0.5
        elif t < d:                                                   # son visage ; elle est dans ses lunettes
            tt = t - c
            vu = new(56, 50, rgba((34, 66, 84), 90)); g = silhouette(girl(0, 'stand', blink=False), (6, 8, 16)); paste(vu, g.crop((0, 0, 44, 50)), 6, 2)
            d = ImageDraw.Draw(vu); d.rectangle([25, 33, 26, 34], fill=rgba(STAR)); d.rectangle([30, 33, 31, 34], fill=rgba(STAR))
            a = np.array(vu); a[:, :, 3] = (a[:, :, 3] * (.72 if tt > .35 else .72 * tt / .35)).astype(np.uint8)
            img, cam = reaction(cell(t, 0, 1, nuit=.5), tt, 'inquiet', 'peur', t0=.14, yaw0=.45, light='froid', look=(.18, .04), reflect=Image.fromarray(a), dim=.85)
            fxd['tension'] = 0.5
        else:                                                         # contre-plongée : un visage noir, des bois, deux yeux
            tt = t - d
            once('rev', 'reveal', t=d)
            blink = 0.0 if 1.1 < tt < 1.22 else .9
            img = closeup(cell(t, 0, 1, nuit=.35), tt, 'calme', light={**face.LUMIERES['contre'], 'ambiance': .05, 'force': .05}, shot=(60, 90, 196), yaw=.0, pitch=.16, blink=blink, look=(0, -.04), derive=.6, sweat=0, **ELLE)
            if blink:
                for ex, ey in img.yeux:
                    glow(img, ex, ey, 17, (150, 255, 210), .8); d = DR(img); d.ellipse([ex - 6, ey - 4, ex + 6, ey + 4], fill=(176, 255, 220, 255)); d.ellipse([ex - 3, ey - 2, ex + 3, ey + 2], fill=(240, 255, 248, 255))
            if tt < 0.3:
                img = shake(img, t, 2)
            cam = (1.02 + 0.14 * ease(tt / 2.4), 90, 170)
            fxd.update(tension=.8, choc=math.exp(-tt * 6) * .9)
        return img, cam, layer, fxd


# ============================================================ S4 REGARDE MIEUX : une fille timide, un couvent, et le danger c'est nous
class E4:
    dur, apres = 12.4, 1.4

    def deux(self, t, pose, docx, rouge=0.0, fumee=0.0, **kw):
        nuit, warm, dkw = kw.pop('nuit', 0.0), kw.pop('warm', True), kw.pop('doc', {})

        def acteurs(im):
            g = girl(t, pose, **kw)
            ground_shadow(im, 125, 252, 22, light_x=125); paste(im, g, 103, 252 - 83)
            spr, _ = doctor(prop='bag', **dkw)
            ground_shadow(im, docx + 18, 252, 18); paste(im, spr, docx, 252 - 64)
            if fumee > 0:                                             # l'odeur du tabac traverse le joint rouillé
                d = DR(im)
                for i in range(26):
                    u = (i / 26) * fumee
                    x = lerp(docx + 18, 118, u) + 3 * math.sin(i + t * 2); y = 204 - 14 * math.sin(u * 5 + t * 1.5)
                    q = 2 + 4.5 * u
                    d.ellipse([x - q, y - q, x + q, y + q], fill=(226, 226, 214, 105))
        img = cell(t, 1.0, 1.0, warm=warm, nuit=nuit, actors=[acteurs])
        if rouge > 0:
            p = .5 + .5 * math.sin(t * 9)
            eclairer(img, [(125, 40, 260, (255, 60, 50), .9 * p * rouge), (30, 40, 200, (255, 60, 50), .7 * p * rouge)], (lerp(1, .62, rouge), lerp(1, .40, rouge), lerp(1, .46, rouge)))
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.35, 'tension': 0.0}
        cam = None
        a, b, c, d, e, f = minutage(("elle est timide", -.15, 1.8), ("elle a grandi", -.1, 3.8), ("ici, le danger", -.1, 5.8), ("un médecin", -.1, 7.6), ("déclencher", -.15, 9.7), ("asthme", .85, 12.1), mini=1.25)
        if t < a:                                                     # le jour se lève : ce n'est qu'une fille
            once('dawn', 'chime', t=0.1)
            img = self.deux(t, 'rosary', 10, nuit=1 - ease(t / .8), look=-1, doc=dict(mouth='open' if t < .8 else 'smile', blink=auto_blink(t, 2.2)))
            cam = (1 + 0.32 * ease(t / (a + .1)), 122, 210)
            fxd['grade'] = 'chaud'
        elif t < b:                                                   # le même visage, en pleine lumière
            tt = t - a
            baisse = tt < .75
            img = closeup(cell(t, 1, 1, warm=True), tt, 'inquiet', 'content', round(clamp((tt - 1.1) / .4) * 4) / 4, light='chaud', shot=(60, 90, 196), yaw=.16, look=(.02, -.42) if baisse else (-.05, .0),
                          blink=.55 if baisse else (0.0 if tt < .84 else True), **ELLE)
            poussieres(img, t, 4, 40, (255, 240, 190))
            fxd['grade'] = 'chaud'
            cam = (1.02 + 0.08 * tt / (b - a), 90, 180)
        elif t < c:                                                   # souvenir : le couvent, une enfant dans les fleurs
            tt = t - b
            img = convent_bg(False).copy()
            d = DR(img)
            grass(d, 0, W, 246, 77, t, (120, 146, 72), 9)
            r = rng(30)
            for i in range(54):
                fxp, fy = r.randrange(W), r.randrange(250, 318)
                s_ = 1 + (fy > 296)
                d.line([fxp, fy, fxp + math.sin(t * 1.5 + i), fy - 4 * s_], fill=rgba(LEAF)); poser(img, _fleur(r.choice([(252, 244, 230), (246, 160, 140), (252, 214, 110), (206, 170, 236)])), fxp, fy - 5 * s_)
            g = girl(t, 'stand', walk=(t * 2) % 1).resize((31, 60), Image.NEAREST)
            x = max(14, lerp(104, 44, tt / 2.2))
            hop = abs(math.sin(t * 6)) * 6
            ground_shadow(img, x + 15, 278, max(6, 14 - hop)); paste(img, g.transpose(FLIP), x, 278 - 58 - hop)
            once(('h', int(t * 6 / math.pi)), 'hop')
            nun = new(24, 56); nd = ImageDraw.Draw(nun)               # une soeur, mains jointes
            nd.polygon([(7, 22), (17, 22), (21, 54), (3, 54)], fill=rgba((46, 42, 58))); nd.polygon([(7, 22), (10, 22), (8, 54), (3, 54)], fill=rgba((70, 64, 84)))
            nd.polygon([(12, 0), (19, 6), (20, 27), (4, 27), (5, 6)], fill=rgba((36, 32, 46))); nd.line([5, 7, 4, 26], fill=rgba((92, 84, 108)))
            nd.ellipse([6, 4, 18, 18], fill=rgba((244, 238, 224))); nd.polygon([(7, 15), (17, 15), (18, 24), (6, 24)], fill=rgba((244, 238, 224))); nd.ellipse([8, 6, 16, 15], fill=rgba(FACE))
            nd.point([(10, 10), (13, 10)], fill=rgba((60, 40, 44))); nd.point([(9, 12), (14, 12)], fill=rgba((238, 164, 144))); nd.line([11, 13, 12, 13], fill=rgba((178, 96, 88)))
            nd.line([6, 30, 11, 36], fill=rgba((30, 27, 38)), width=3); nd.line([18, 30, 13, 36], fill=rgba((58, 52, 72)), width=3); nd.rectangle([10, 34, 13, 37], fill=rgba(FACE)); nd.line([12, 38, 12, 44], fill=rgba(AMBER))
            ground_shadow(img, 146, 285, 18); paste(img, outline(nun), 133, 230)
            fx.poussieres(img, -t, 14, 30, (255, 250, 226))
            faisceau(img, 38, 104, .75, 260, .22, (255, 232, 170), .22, 14)
            once('bell', 'chime', t=b + .1)
            caption(layer, "COUVENT - IRLANDE", b + .1, t, y=286, accent=AMBER)
            fxd.update(vignette=.65, grade='reve')
            cam = (1 + .10 * tt / (c - b), 84, 200)
        elif t < d:                                                   # « le danger, c'est nous » : il comprend
            tt = t - c
            img, cam = reaction(cell(t, 1, 1, warm=False), tt, 'calme', 'inquiet', t0=.30, yaw0=.62, yaw=.30, look=(-.04, -.36), light='neon', zoom=.14)
            once('cls0', 'hit', t=c + .55)
            fxd['tension'] = .25
        elif t < e:                                                   # l'odeur passe le joint
            tt = t - d
            al = e - d - .40                                          # l'alarme part juste avant la crise
            img = self.deux(t, 'cough' if tt > al else 'rosary', 8, rouge=clamp((tt - al) / .12), fumee=ease(tt / al), warm=False, look=-1, blink=True if tt > al else None, doc=dict(mouth='open' if tt > al else 'neutral'))
            once('alert', 'hit', t=d + al)
            cam = (1 + .14 * ease(tt / (e - d)), 104, 208)
        elif t < f:                                                   # la crise, en gros plan, main devant la bouche
            tt = t - e
            p = .5 + .5 * math.sin(t * 9)
            c = abs(math.sin(tt * 5.2)) ** 3
            img = closeup(self.deux(t, 'cough', 8, rouge=1, warm=False), tt, 'effort', light='rouge', shot=(60, 90, 196), y=round(4 * c), yaw=-.30, pitch=-.03 * round(c * 2), look=(-.05, -.30), geste='bouche', gk=clamp(tt / .3), blink=.30 + .25 * (1 - c), dim=.72 + .38 * p, sweat=.55, **ELLE)
            img = shake(img, t, 1 if c > .5 else 0)
            for i in range(int((f - e) / .36)):
                once(('al', i), 'beep', 1, t=e + .05 + i * 0.33); once(('co', i), 'whisper', t=e + .1 + i * 0.36)
            caption(layer, "ALERTE : AIR CONTAMINÉ", e + .1, t, y=286, accent=P['red'], glitch=True)
            fxd.update(tension=.55, grade='alerte')
        else:                                                         # il recule : c'était lui, le danger
            tt = t - f
            x = lerp(8, -10, ease(tt / 1.4))
            img = self.deux(t, 'rosary', x, warm=False, look=-1, doc=dict(phase=(-x / 26) % 1 if tt < 1.3 else None, front='down', mouth='neutral'))
            caption(layer, "CLASSE : EUCLIDE", f + .15, t, y=22, accent=AMBER)
            once('cls', 'hit', t=f + .15)
            cam = (1 + 0.12 * ease(tt / 3), 80, 200)
            fxd['tension'] = 0.15
        return img, cam, layer, fxd


# ============================================================ S5 LE DOSSIER : l'ordre, la Déesse, le rituel
class E5:
    dur, apres = 11.8, 1.3

    def bureau_flou(self):
        im = _bureau().copy(); eclairer(im, [(120, 90, 150, (255, 214, 150), 1.1)], (.16, .15, .24)); return im

    def anneau(self, t, w=72, h=66):
        """Le cercle du rituel, tel qu'il se reflète dans ses verres."""
        vu = new(w, h, (8, 14, 34, 120)); d = ImageDraw.Draw(vu); cx, cy = w / 2, h * .60
        for i in range(9):                                            # les pierres levées, en fond
            x = cx + math.cos(i / 9 * math.tau + .2) * w * .40
            y = cy + math.sin(i / 9 * math.tau + .2) * h * .17
            d.polygon([(x - 2, y), (x - 1, y - h * .20), (x + 2, y)], fill=(96, 116, 140, 230))
        for q in (.34, .27, .15):
            d.ellipse([cx - w * q, cy - w * q * .42, cx + w * q, cy + w * q * .42], outline=STAR + (240,))
        for i in range(10):
            a = i / 10 * math.tau + t * 1.4
            x, y = cx + math.cos(a) * w * .31, cy + math.sin(a) * w * .13
            d.rectangle([x, y - 3, x + 1, y], fill=(236, 252, 255, 255))
        return vu

    def rituel(self, t, k):
        img = ciel((6, 8, 26), (28, 34, 80), (84, 90, 140), 9, .6).copy()
        stars(img, t, 0.35 + 0.65 * k, ymax=180)
        city(img, t, k, base=190, small=0.62)
        img.paste(sol('terre', 130, (54, 76, 66), 8, recul=.9), (0, 190))
        d = DR(img)
        grass(d, 0, W, 196, 5, t, (44, 78, 66), 6)
        for j, q in enumerate((64, 52, 30)):
            for w, a in ((3, 70), (1, 235)):
                d.ellipse([90 - q, 258 - q * 0.42, 90 + q, 258 + q * 0.42], outline=STAR + (a,), width=w)
            for i in range(14 - j * 4):
                a = i / (14 - j * 4) * math.tau + t * (0.9, -.7, 1.4)[j]
                x, y = 90 + math.cos(a) * (q - 6), 258 + math.sin(a) * (q - 6) * 0.42
                d.rectangle([x - 1, y - 2, x + 1, y + 1], fill=rgba(STAR)); d.point((x, y - 3), fill=rgba((255, 255, 255)))
        glow(img, 90, 256, 78, STAR, 0.35 + 0.10 * math.sin(t * 5))
        faisceau(img, 90, 262, -math.pi / 2, 240, .05, STAR, .25 + .35 * k, 20)
        st = sorted([(math.sin(i / 9 * math.tau + 0.2), math.cos(i / 9 * math.tau + 0.2), i) for i in range(9)])
        fait = False
        for s_, c_, i in st + [(2, 0, -1)]:
            if s_ > 0 and not fait:
                g = en_pied('elle', 10.5, 96, True, (16, 20, 38), STAR, False); paste(img, g, 90 - g.width // 2, 262 - 96); fait = True
            if i >= 0:
                x, y = 90 + c_ * 76, 262 + s_ * 35
                hh = 36 + (i * 7) % 12 + 8 * s_
                d.ellipse([x - 11, y - 2, x + 11, y + 3], fill=(6, 10, 20, 130))
                d.polygon([(x - 8, y), (x - 6, y - hh), (x + 2, y - hh - 4), (x + 8, y)], fill=rgba((72, 82, 98)))
                d.polygon([(x + 2, y - hh - 4), (x + 8, y), (x + 2, y)], fill=rgba((44, 52, 70)))
                face_l = -1 if c_ > 0 else 1                           # le bord tourné vers l'anneau s'allume
                d.line([(x + face_l * 7, y - 2), (x + face_l * 5, y - hh + 3)], fill=rgba(mix((120, 140, 160), STAR, .5 + .5 * k)))
                for ry in (.35, .55, .75):
                    d.line([x - 2, y - hh * ry, x + 1, y - hh * ry - 3], fill=rgba(mix((96, 110, 124), STAR, k)))
        return img

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.5, 'tension': 0.15}
        cam = None
        a, b, c, d, e, f = minutage(("secret", .15, 1.8), ("car sa mère", -.1, 4.1), ("elle connaît", -.15, 6.5), ("capable", -.1, 8.7), ("effacer", -.2, 9.7), ("civilisation", .85, 11.7), mini=1.0)
        tampon = min(max(quand("éliminer", .12, 3.2), a + .6), b - .5)
        if t < a:                                                     # il ouvre le dossier
            once('file', 'paper', t=0.1); once('file2', 'paper', t=0.5)
            img = closeup(self.bureau_flou(), t, 'curieux', 'inquiet', round(clamp((t - .9) / .4) * 4) / 4, light='chaud', shot='poitrine', geste='fiche', look=(.02 + .10 * math.sin(t * 5), -.46), pitch=-.05)
            cam = (1 + 0.14 * ease(t / a), 88, 170)
            fxd['grade'] = 'chaud'
        elif t < b:                                                   # « ordonne de l'éliminer » : le tampon tombe
            tt, s = t - a, tampon - a
            k = clamp((tt - s + .10) / .10)
            once('stamp', 'slam', t=tampon); once('stampb', 'hit', t=tampon + .01)
            img = dossier(t, k)
            if s < tt < s + .33:
                img = shake(img, t, 3)
            cam = (1 + .28 * ease(tt / s) if tt < s else 1.34, 86, lerp(150, 200, ease(tt / s)))
            fxd.update(tension=.1 if tt < s else .6, choc=math.exp(-(tt - s) * 7) if tt > s else 0)
        elif t < c:                                                   # la Déesse : un visage de nuit, des étoiles dans les yeux
            tt = t - b
            once('god', 'reveal', t=b)
            fo = cliff_bg().copy(); stars(fo, t, 1, 8, 90, 40)
            img = closeup(None, tt, 'calme', light=dict(lumiere=(.1, .7, .55), ambiance=.20, force=.42, teinte=((.50, .56, .95), (.86, .94, 1.15)),
                          contre=(((-.75, .5, -.42), (250, 240, 216), 1.0), ((.80, .5, -.42), (250, 240, 216), 1.0))), shot=(58, 90, 214), yaw=0, pitch=.20, blink=0.0 if 1.45 < tt < 1.56 else .95, look=(0, -.05), derive=.5,
                          sweat=0, fond=fx.flouter(fo, 2.2), **DEESSE)
            yeux = img.yeux; px = np.array(img); r = rng(7)                               # des étoiles dans sa chevelure et son manteau
            for i in range(120):
                x, y = r.randrange(W), r.randrange(120, H)
                q = px[y, x]
                if q[3] == 255 and q[:3].sum() < 230 and not (52 < x < 128 and 150 < y < 290):
                    px[y, x, :3] = np.clip(q[:3] + np.array((150, 170, 210)) * (.5 + .5 * math.sin(t * 2.2 + i)), 0, 255)
            img = Image.fromarray(px)
            if not 1.45 < tt < 1.56:
                for ex, ey in yeux:
                    glow(img, ex, ey, 22, STAR, .55)
            fireflies(img, t, 77, (4, 60, 176, 312), 14, STAR)
            caption(layer, "SA MÈRE : LA DÉESSE", b + .3, t, y=286, accent=STAR)
            cam = (1.02 + 0.14 * ease(tt / (c - b)), 90, 190)
            fxd.update(tension=.45, choc=math.exp(-tt * 6) * .8, grade='froid')
        elif t < d:                                                   # le rituel : les pierres, l'anneau ; au loin, la ville vit encore
            tt = t - c
            img = self.rituel(t, 0.0)
            once('rit', 'whisper', t=c + .2)
            for i in range(4):
                once(('goutte', i), 'boop', t=c + .3 + i * .5)
            fxd.update(tension=.3, grade='froid')
            cam = (1 + 0.12 * ease(tt / (d - c)), 90, 240)
        elif t < e:                                                   # l'anneau tourne dans ses lunettes : il comprend
            tt = t - d
            img = closeup(self.bureau_flou(), tt, 'inquiet', 'surpris', round(clamp((tt - .3) / .3) * 4) / 4, light={**face.LUMIERES['chaud'], 'ambiance': .24, 'force': .5}, shot='yeux', yaw=.16, look=(0, -.02), reflect=self.anneau(t), eclat=-.62,
                          blink=False, derive=0)
            cam = (1.04 + .12 * ease(tt / (e - d)), 90, 168)
            fxd.update(tension=.4, grade='froid')
        elif t < f:                                                   # « effacer » : la ville s'éteint et tombe
            tt = t - e
            k = ease((tt - .15) / 1.6)
            img = self.rituel(t, k)
            once('ond', 'reveal', t=e + .15)
            for i in range(6):
                once(('blk', i), 'switch' if i % 2 else 'thud', t=e + .3 + i * 0.24)
            if .15 < tt < .5:
                img = shake(img, t, 2)
            fxd.update(tension=.4 + .35 * k, grade='froid', choc=.7 * math.exp(-(tt - .15) * 5) if tt > .15 else 0)
            cam = (1.22 + 0.12 * ease(tt / (f - e)), 90, 196)
        else:                                                         # lui, au-dessus du dossier : il a décidé
            tt = t - f
            img = closeup(self.bureau_flou(), tt, 'pensif', 'determine', round(clamp((tt - .7) / .3) * 4) / 4, light='chaud', yaw=.45, geste='menton', gk=clamp((tt - .02) / .4),
                          glint=(tt - .55) / .45 if .55 < tt < 1.0 else None, look=(.05, -.10))
            cam = (1 + 0.20 * ease(tt / 2.6), 90, 165)
            fxd.update(tension=.3, grade='chaud')
        return img, cam, layer, fxd


# ============================================================ S6 LE PÈRE : la pluie, un panier, son visage, la falaise
class E6:
    dur, apres = 10.4, 1.5

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.55, 'tension': 0.1, 'grade': 'froid'}
        cam = None
        a, b, c = minutage(("il a caché", -.1, 2.4), ("cet agent", -.1, 4.7), ("et c'est lui", -.1, 6.8), mini=1.7)
        if t < a:                                                     # il marche sous la pluie, un ballot dans les bras
            img = convent_bg(True).copy()
            x = lerp(-30, 46, t / a)
            y = 280 - x * 0.12
            ground_shadow(img, x + 17, y, 20)
            paste(img, man(bundle=True), x, y - 69 - (1 if int(t * 5) % 2 else 0))
            eclairer(img, [(wx + 5, 174, 44, AMBER, .75) for wx in (104, 122, 140, 156)] + [(140, 232, 60, AMBER, .5, .4), (84, 113, 26, AMBER, .6)], (.62, .66, .80))
            once(('st', int(t * 2.6)), 'step', 'stone')
            rain(img, t)
            cam = (1 + 0.16 * ease(t / a), 64, 232)
        elif t < b:                                                   # le panier, trois coups, la porte s'ouvre ; il n'est plus là
            tt = t - a
            img = convent_bg(True).copy()
            d = DR(img)
            k = ease((tt - 1.15) / 0.45)
            if k > 0:
                d.rectangle([78, 186, 78 + 12 * k, 213], fill=rgba((255, 230, 170)))
                d.polygon([(76, 214), (92, 214), (100 + 8 * k, 238), (60 - 8 * k, 238)], fill=(255, 220, 150, int(120 * k)))
            if tt < 1.05:
                m = man().resize((23, 47), Image.NEAREST); paste(img, m, lerp(97, 132, ease((tt - 0.7) / 0.5)), 172)
            eclairer(img, [(wx + 5, 174, 44, AMBER, .75) for wx in (104, 122, 140)] + [(84, 204, 64, AMBER, .55 * k), (80, 230, 50, AMBER, .5 * k, .4)], (.60, .64, .80))
            img = crop2(img, 54, 146, 60, 107)
            ground_shadow(img, 92, 216, 60, strength=120)
            paste(img, panier(k), 58, 158 + round(math.sin(t * 2.4) * .6))
            rain(img, t, 60)
            for i in range(3):
                once(('kn', i), 'thud', t=a + .3 + i * 0.2)
            once('dop', 'creak', t=a + 1.15); once('cry', 'chime', t=a + 1.5)
        elif t < c:                                                   # son visage, sous le chapeau
            tt = t - b
            f = convent_bg(True).copy(); rain(f, t)
            lev = round(ease((tt - .5) / .6) * 4) / 4
            img = closeup(f, tt, 'pensif', 'inquiet', lev * .75, light={**face.LUMIERES['nuit'], 'ambiance': .13, 'force': .42, 'contre': (((.90, .20, -.30), AMBER, .85), ((-.85, .45, -.4), (150, 180, 255), .8))}, shot=(58, 84, 176),
                          yaw=.50, pitch=-.16 + .16 * lev, look=(.10, -.25 + .25 * lev), sweat=.35 + tt * .16, **PERE)
            rain(img, t, 60)
            once('pere', 'hit', t=b + .5)
            cam = (1.02 + .10 * ease(tt / 2.2), 88, 170)
            fxd['tension'] = .2
        else:                                                         # Cornouailles : deux silhouettes, un éclair, des pétales
            tt = t - c
            fl = max(.7, quand("tué", .05, c + 1.15) - c)               # l'éclair tombe sur « tué »
            img = cliff_bg().copy()
            stars(img, t, 1, 8, 60, 34)
            if tt < fl:
                g = en_pied('deesse', 14, 150); ox, oy = 116 - g.width // 2, 262 - 150
                paste(img, g, ox, oy)
                for ex, ey in g.yeux:
                    glow(img, ox + ex, oy + ey, 9, STAR, .7); DR(img).point([(ox + ex, oy + ey), (ox + ex + 1, oy + ey)], fill=rgba((240, 255, 255)))
            else:
                d = DR(img); r = rng(12)
                for i in range(64):
                    u = (tt - fl) * r.uniform(0.16, 0.36)
                    x = 118 + r.uniform(-36, 36) + math.sin(t * 1.5 + i) * 7 - u * 34; y = lerp(128 + r.uniform(0, 110), 258, min(1, u))
                    petale = r.choice([(250, 240, 226), (246, 190, 190), STAR])
                    d.rectangle([x, y, x + (i % 3 > 0), y + (i % 4 > 1)], fill=rgba(petale))
            m = man()
            ground_shadow(img, 41, 262, 22); paste(img, m, 24, 262 - 69 + (1 if tt > fl + 0.8 else 0))
            grass(DR(img), 0, W, 270, 4, t, (22, 30, 46), 11)
            if fl <= tt < fl + 0.6:
                q = 1 - (tt - fl) / 0.6
                DR(img).rectangle([0, 0, W, H], fill=(240, 238, 232, int(255 * q)))
            once('shot', 'slam', t=c + fl); once('shot2', 'hit', t=c + fl + 0.05)
            fxd.update(tension=.6 if tt < fl + .6 else .25, choc=math.exp(-(tt - fl) * 5) if tt > fl else 0, grade='cinema')
            cam = (1 + 0.24 * ease((tt - 0.9) / 3.5), 58, 222)
        return img, cam, layer, fxd


# ============================================================ S7 LA LETTRE : il est là, tout près ; et derrière le docteur, quelqu'un
class E7:
    dur, apres = 15.2, 1.3

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': 0.45, 'tension': 0.0}
        cam = None
        a, b, c, d = minutage(("sans le droit", -.1, 2.7), ("alors", -.1, 5.2), ("tu lui pardonnerais", -.6, 7.1), ("abonne", -.1, 9.5), mini=1.6)
        coupe = d + 2.45
        if t >= coupe:
            typewriter(layer, "À SUIVRE...", coupe + 0.4, t, y=140)
            if t > coupe + 1.8:
                for i, s in enumerate(("SCP-166 : R. FISHER-DAVIS", "DRCLEF ET CERASTES", "SCP WIKI - CC BY-SA 3.0")):
                    c = text_img(s, (150, 144, 160))
                    paste(layer, c, (W - c.width) // 2, 274 + 12 * i)
            return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
        if t < a:                                                     # le sas, la nuit : lui d'un côté, elle de l'autre
            def acteurs(im):
                ground_shadow(im, 125, 252, 22); paste(im, girl(t, 'stand', look=1, blink=auto_blink(t, 2)), 108, 252 - 83)
                ground_shadow(im, 30, 252, 22); paste(im, man(rim=(110, 136, 170)), 14, 252 - 69)
            img = cell(t, .5, 1.0, nuit=.62, actors=[acteurs])
            once('ds', 'drip', t=0.6); once('ds2', 'drip', t=1.7)
            caption(layer, "CONTACT INTERDIT", 0.4, t, y=22, accent=P['red'])
            cam = (1 + 0.16 * ease(t / a), 86, 204)
            fxd['grade'] = 'froid'
        elif t < b:                                                   # par-dessus l'épaule du père : elle ne sait pas
            tt = t - a

            def acteurs(im):
                ground_shadow(im, 132, 252, 22); paste(im, girl(t, 'rosary', look=1, blink=auto_blink(t, 2)), 110, 252 - 83)
            img = crop2(cell(t, 0, 1.0, nuit=.20, actors=[acteurs]), 66, 112, 90, 160)
            for x in (22, 30, 150):                                   # reflets de la vitre
                faisceau(img, x, -10, math.pi / 2 - .22, 420, .008, (200, 230, 255), .16, 3)
            epaule(img, tt, 'gauche', nuance=.58, light='contre', **PERE)
            cam = (1 + .12 * ease(tt / (b - a)), 124, 176)
            fxd['grade'] = 'froid'
        elif t < c:                                                   # la lettre ; la signature s'écrit ; une fleur pousse
            tt = t - b
            n = min(8, int(max(0, tt - .15) * 11))
            img = lettre(t, 1, n, clamp((tt - .8) / 1.0))
            if n:
                once(('wr', n), 'paper')
            once('lp', 'paper', t=b + .05); once('lb', 'chime', t=b + .9)
            cam = (1 + 0.20 * ease(tt / (c - b)), 104, 196)
            fxd['grade'] = 'chaud'
        elif t < d:                                                   # elle lit, puis elle nous regarde
            tt = t - c
            leve = max(.6, quand("pardonnerais", -.05, c + 1.2) - c)       # elle lève les yeux vers nous sur « pardonnerais, toi ? »
            nous = tt > leve
            img = closeup(cell(t, .6, 1.0, nuit=.25, warm=True), tt, 'inquiet', light='chaud', shot=(60, 90, 196), yaw=.16 if not nous else .02, look=(.05, -.44) if not nous else (0, .02), blink=.5 if tt < leve - .07 else (0.0 if not nous else True),
                          **ELLE)
            for i, a in enumerate((-100, -78, -56)):
                vine(img, 146 + i * 9, H + 4, 44 + i * 9, 660 + i, ease((tt - .2 - i * .15) / 1.0), a, t, LEAF_L if i == 1 else LEAF, 3, True, 2)
            poussieres(img, t, 4, 36, (255, 240, 190))
            cam = (1.02 + 0.10 * ease(tt / (d - c)), 90, 182)
            fxd['grade'] = 'chaud'
        else:                                                         # couloir : il s'en va ; quelqu'un se tient derrière lui
            tt = t - d
            noir = 1.15 <= tt < 1.62
            la = tt < 1.4
            homme = _homme()
            seul = [] if la else [lambda im, c: [vine(im, 104 + i * 9, 256, 46 + (i * 17) % 34, 640 + i, ease((tt - 1.5) / .4), -90, t, LEAF_L, 2, True, 2) for i in range(7)]]
            dec = corridor(t, 300, dead_from=460, lit=0 if noir else 1, ambiance=(.05, .06, .10) if noir else (.40, .46, .56),
                           actors=[lambda im, c: paste(im, homme, 98, 254 - homme.height + 2)] if la else seul)
            u = tt - 1.62
            tete = 0 if tt < 1.15 else round(ease(clamp(u / .16)) * 4) / 4
            yx = lerp(-.62, .50, tete)
            lk = (-.10, .02) if tt < .62 else ((.42, .04) if tt < 1.62 else (.22, .02))
            img = closeup(dec, tt, 'calme', 'surpris', 0 if tt < 1.15 else 1, light='neon', dim=.10 if noir else 1.0, shot=(50, 66, 168), yaw=yx, look=lk, blink=False if tt > .5 else True, derive=0, flou=3.2, vent=.8 if 0 < u < .2 else 0)
            once('tn', 'whisper', t=d + .4); once('off', 'switch', t=d + 1.15); once('on', 'buzz', t=d + 1.6); once('fl', 'hop', t=d + 1.7)
            for i, bt in enumerate((d + 1.22, d + 1.36, d + 1.5)):
                once(('far', i), 'step', 'stone', t=bt)
            fxd.update(tension=.2 if tt < 1.1 else .55, choc=math.exp(-u * 7) * .6 if u > 0 else 0)
            cam = (1 + 0.10 * ease(tt / 2.4), 88, 172)
            if t > coupe - 0.10:
                once('cutoff', 'switch', t=coupe - 0.10)
                return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
        return img, cam, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("door", 0.8), ("wipe", 0.5), ("flash", 0.3), ("black", 0.6), ("cross", 0.6), ("black", 0.8)]

SOUND = {
    "surface": ["stone", "tile", "tile", "tile", "wood", "stone", "tile"],
    "ambience": ["wind", "hum", "muffled", "forest", "hum", "rain", "hum"],
    "music": [(0, 2.4, "dark"), (0, ("ce soir", 0, 6.0), "curious"), (2, ("s'éteint", .1, 2.3), "silence"), (3, 0.2, "box"), (3, ("ici, le danger", -.1, 5.8), "silence"),
              (4, 0.2, "dark"), (5, 0.0, "silence"), (5, ("tué", 1.3, 9.2), "dark"), (6, ("alors", 0, 5.2), "box"), (6, ("abonne", -.1, 9.5), "dark"), (6, ("abonne", 2.33, 11.9), "cut")],
    "root": -4,
}

META = {
    "title": "Dr Pixel - Épisode 27 : La fille de la Déesse (SCP-166)",
    "file": "DrPixel-EP027-SCP-166.mp4",
    "voice": "Charon",
    "rev": 3,
    "reprise": "dp-027-r2",           # même voix, mêmes bruitages, même musique : seule l'image est refaite
    "tiktok_title": "Dr Pixel et la fille de la Déesse, SCP-166",
    "caption": ("Elle peut ramener l'humanité à l'âge de pierre... et son père lui cache un terrible secret 🦌 "
                "Tu lui pardonnerais, toi ? "
                "#scp #scpfoundation #scp166 #pixelart #animation "
                "· SCP-166 par Ross Fisher-Davis, réécrit par DrClef et Cerastes, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Et si une jeune fille pouvait renvoyer toute l'humanité à l'âge de pierre ? Ce soir, le docteur Pixel lui rend visite."},
    {"text": "Voici SCP-166. À moins de quinze mètres d'elle, tout ce que l'homme a fabriqué retourne à l'état sauvage. Les machines meurent, et des plantes poussent dans les caméras.",
     "say": "Voici S.C.P. un six six. À moins de quinze mètres d'elle, tout ce que l'homme a fabriqué retourne à l'état sauvage. Les machines meurent, et des plantes poussent dans les caméras."},
    {"text": "Derrière la vitre, la lumière s'éteint. Le métal s'effrite. Et dans le noir, quelque chose se lève, avec des bois et des sabots."},
    {"text": "Mais regarde mieux. Elle est timide, et elle a grandi dans un couvent. Ici, le danger, c'est nous. Un médecin fumeur a suffi à lui déclencher une crise d'asthme."},
    {"text": "Pourtant, un dossier secret ordonne de l'éliminer. Car sa mère, c'était la Déesse, et elle connaît d'instinct un rituel capable d'effacer notre civilisation."},
    {"text": "Sauf qu'un agent a refusé. Il a caché l'enfant en Irlande. Cet agent, c'était son père. Et c'est lui qui avait tué sa mère."},
    {"text": "Il travaille sur le même site qu'elle, sans le droit de lui parler. Alors, il a laissé une lettre. Tu lui pardonnerais, toi ? Abonne-toi pour la prochaine consultation."},
]
