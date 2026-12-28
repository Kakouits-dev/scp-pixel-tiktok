"""Dr Pixel - Épisode 33 : « Compte les ombres » (SCP-017). FORMAT v3 « horreur rétro ».
La Personne de l'ombre : 80 cm, un voile de fumée, et un seul réflexe : bondir sur ce qui projette une ombre sur elle.
Tiré de l'article : la taille, le voile, la cage suspendue, la pièce de béton, les projecteurs partout, la combinaison
réfléchissante, la consigne, le groupe électrogène, l'objet avalé sans laisser de trace. Mis en scène pour la visite du docteur :
le papillon, la panne et l'escabeau.
SCP-017 by Sam Swicegood (CityToast), SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import *
import face
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, crop2, shake, closeup, reaction, epaule,
                faisceau, poussieres, titre, minutage, quand)
from decor import matiere, sol, salir, fissures, ombrer, eclairer, reflet, brume, bruit, en_couleurs

FORMAT = "v3"
F = np.float32

NOIR = (10, 8, 14)
ARC = (226, 240, 255)          # lumière des lampes à arc
AMBRE = (255, 196, 110)
CIEL = (120, 210, 255)
ROUGE = (255, 66, 60)
ARGENT = (176, 188, 206)
SODIUM = (255, 176, 84)
VOILE = ((5, 4, 10), (15, 12, 26), (32, 26, 52), (62, 52, 92))     # les quatre tons de l'ombre


def pas(k, n=4):
    """Progression par paliers : plus rétro."""
    return round(clamp(k) * n) / n


def cran(t, ips=12):
    return math.floor(t * ips) / ips


# ============================================================ SCP-017 : un champ de fumée
YY, XX = [a.astype(F) for a in np.mgrid[0:H, 0:W]]


@lru_cache(None)
def _bruits():
    return bruit(256, 512, 13, 171, 3), bruit(256, 512, 6, 172, 2)


@lru_cache(None)
def _volutes():
    m = lambda b: np.concatenate([b, b[::-1]])                                     # en miroir : pas de raccord quand elles défilent
    return m(bruit(260, 500, 46, 31, 2, 1.3)), m(bruit(260, 500, 24, 32, 2, 1.2))


def plis(t, vite=26):
    """Des volutes de fumée presque noires, éclairées d'en haut, qui montent. Rend le numéro du ton (0 à 3) de chaque pixel."""
    q = cran(t, 10)
    a, b = _volutes()
    x = np.arange(W)
    n = a[(np.arange(H) + int(q * vite)) % 1000][:, x + int(20 + 14 * math.sin(q * .8))] + .55 * b[(np.arange(H) + int(q * vite * 1.8)) % 1000][:, x + int(40 - 16 * math.sin(q * .6))]
    v = (n - np.roll(n, 7, 0)) * 3.4 + (n - np.roll(n, 5, 1)) * 1.6 + (n - .78) * .9
    v[:7] = v[7]; v[:, :5] = v[:, 5:6]
    return np.clip(np.floor(v * 3.2 + .55 + BAYER[np.arange(H) % 4][:, x % 4] * .55), 0, 3).astype(int)


TONS_PLIS = np.array([VOILE[0], (13, 11, 23), (23, 19, 39), (38, 32, 62)], np.uint8)


def voile(f, t, amp=7.0, tons=VOILE, alpha=255):
    """Champ (pixels vers l'intérieur) -> fumée noire à bords vivants, en quatre tons francs. La fumée monte."""
    t = cran(t, 12)
    h, w = f.shape
    b1, b2 = _bruits()
    iy, ix = np.arange(h), np.arange(w)
    n1 = b1[(iy + int(t * 22)) % 512][:, (ix + int(6 * math.sin(t * .9))) % 256]
    n2 = b2[(iy + int(t * 40) + 90) % 512][:, (ix + 60) % 256]
    g = f + ((n1 - .5) * 1.5 + (n2 - .5) * .8) * amp
    out = np.zeros((h, w, 4), np.uint8)
    for s, c in zip((-amp * .16, amp * .10, amp * .42, amp * .85), tons[::-1]):
        m = g > s
        out[m, :3] = c; out[m, 3] = alpha
    out[(g > -amp * .34) & (g <= -amp * .16) & ((ix[None] + iy[:, None]) % 2 == 0)] = tons[3] + (int(alpha * .75),)   # filaments
    return Image.fromarray(out)


def _capsule(x0, y0, x1, y1, r0, r1, X, Y):
    dx, dy = x1 - x0, y1 - y0
    u = np.clip(((X - x0) * dx + (Y - y0) * dy) / max(1e-3, dx * dx + dy * dy), 0, 1)
    return r0 + (r1 - r0) * u - np.hypot(X - x0 - dx * u, Y - y0 - dy * u)


def corps(cx, pied, ht, tete=0.0, bras=(0.0, 0.0), penche=0.0, X=XX, Y=YY, assis=0.0):
    """Champ d'un petit corps d'enfant de ht pixels, pieds en (cx, pied). tete = tête penchée ; bras 0..1 = levés."""
    u = ht / 100.0
    k = 2.6 * u
    px = lambda x, y: cx + (x + penche * y) * u
    py = lambda y: pied - y * u
    L = [15.5 * u - np.hypot(X - px(tete * 7, 84), (Y - py(84 - abs(tete) * 2)) * .96),
         _capsule(px(0, 62), py(62), px(0, 36), py(36), 9.5 * u, 12.5 * u, X, Y)]
    for s, b in ((-1, bras[0]), (1, bras[1])):
        ex, ey = 9 + 13 * math.sin(.35 + b * 2.1), 60 - 27 * math.cos(.35 + b * 2.1)
        L.append(_capsule(px(s * 8, 60), py(60), px(s * ex, ey), py(ey), 4.6 * u, 3.4 * u, X, Y))
        L.append(_capsule(px(s * 5.5, 32), py(32), px(s * (6.5 + 7 * assis), 5), py(5), 6 * u, 4.6 * u, X, Y))
    m = np.maximum.reduce(L)
    return m + k * np.log(sum(np.exp(np.clip((l - m) / k, -30, 0)) for l in L)) - k * .35


def ombre017(img, t, cx, pied, ht, amp=None, **kw):
    f = corps(cx, pied, ht, **kw)
    paste(img, voile(f, t, amp or 1.5 + ht * .024), 0, 0)
    return f


def masse(cx, cy, r, ex=1.0):
    return r - np.hypot((XX - cx) / ex, YY - cy)


# ============================================================ la salle : une vraie pièce de 6 x 6 x 4 m, vue par une caméra
LAMPES = [('mur', (sx * 1.7, y, 6.0)) for sx in (-1, 1) for y in (.8, 3.2)] + \
         [('mur', (sx * 3.0, y, z)) for sx in (-1, 1) for y in (.8, 3.2) for z in (3.0, 4.7)] + \
         [('plafond', (sx * 1.3, 4.0, z)) for sx in (-1, 1) for z in (1.6, 3.2, 4.9)] + \
         [('sol', (sx * 1.3, 0.0, z)) for sx in (-1, 1) for z in (1.6, 3.2, 4.9)]
TOUT = ('mur', 'plafond', 'sol')
# caméras : (x, y, z, focale, fuite x, fuite y)
LAT = (-.9, 1.9, -.55, 112, 90, 158)
LARGE = (0.0, 1.9, -.55, 112, 90, 158)
SUJET = (0.0, 1.55, .15, 172, 90, 150)
PRES = (0.0, 2.0, 1.45, 210, 90, 176)
BASSE = (.35, .45, .75, 150, 76, 262)
HAUTE = (.0, 3.7, .2, 150, 90, 46)
MUR = (-1.1, 2.0, .6, 125, 150, 160)
PLAFOND = (0.0, .35, .45, 135, 90, 285)
PLANCHER = (0.0, 3.6, .2, 140, 90, 20)


def proj(c, x, y, z):
    d = max(.05, z - c[2])
    return c[4] + c[3] * (x - c[0]) / d, c[5] - c[3] * (y - c[1]) / d, c[3] / d


@lru_cache(None)
def _rayons(c):
    """Pour chaque pixel : surface touchée (0 fond, 1 murs, 2 plafond, 3 sol) et point (x, y, z) dans la pièce."""
    dx, dy = (XX - c[4]) / c[3], (c[5] - YY) / c[3]
    e = 1e-6
    tx = np.where(dx > 0, (3 - c[0]) / np.maximum(dx, e), (-3 - c[0]) / np.minimum(dx, -e))
    ty = np.where(dy > 0, (4 - c[1]) / np.maximum(dy, e), (0 - c[1]) / np.minimum(dy, -e))
    tz = np.full_like(tx, 6 - c[2])
    k = np.minimum(np.minimum(tx, ty), tz)
    s = np.where(k == tz, 0, np.where(k == tx, 1, np.where(dy > 0, 2, 3)))
    return s, c[0] + dx * k, c[1] + dy * k, c[2] + k


@lru_cache(None)
def _dalles():
    b = matiere('beton', 512, 512, (160, 168, 180), 17, taille=58, n=10, contraste=.55)
    salir(b, (112, 118, 128), .72, 5, 60, force=.35)
    fissures(b, 6, 4)
    return np.asarray(b)


@lru_cache(maxsize=40)
def salle(c, on=TOUT, morte=-1, seule=-1, fond=.50):
    """La chambre sans sa cage. on = groupes de lampes allumés ; morte = lampe grillée ; seule = numéro de la seule lampe allumée."""
    s, x, y, z = _rayons(c)
    T = _dalles()
    m = 58.0
    u = np.where(s == 1, z, x); v = np.where(s >= 2, z, y)
    a = T[(v * m + 40).astype(int) % 512, (u * m + 210).astype(int) % 512].copy()
    ton = np.choose(s, (.92, .80, .74, 1.0)) * np.clip(1.06 - (z - c[2]) * .035, .6, 1.1)
    # joints sombres dans les angles de la pièce
    bord = np.minimum.reduce([np.where(s == 1, 9, 3 - np.abs(x)), np.where(s >= 2, 9, np.minimum(y, 4 - y)), np.where(s == 0, 9, 6 - z)])
    ton = ton * (1 - .42 * np.clip(1 - bord / .34, 0, 1) ** 1.5)
    a[:, :, :3] = np.clip(a[:, :, :3] * ton[:, :, None], 0, 255)
    im = Image.fromarray(a)
    L, act = [], []
    d = DR(im)
    for i, (g, (lx, ly, lz)) in enumerate(LAMPES):
        if lz - c[2] < .6:
            continue
        X, Y, k = proj(c, lx, ly, lz)
        if not (-40 < X < W + 40 and -40 < Y < H + 40):
            continue
        al = (g in on and i != morte) if seule == -1 else i == seule
        r = .30 * k
        rx, ry = (r * .42, r) if (g == 'mur' and abs(lx) > 2.9) else ((r, r * .42) if g != 'mur' else (r, r))
        for q, col in ((1.42, (22, 24, 36)), (1.26, (86, 96, 112)), (1.08, (40, 44, 58))):       # le boîtier
            d.ellipse([X - rx * q, Y - ry * q, X + rx * q, Y + ry * q], fill=rgba(col))
        d.arc([X - rx * 1.26, Y - ry * 1.26, X + rx * 1.26, Y + ry * 1.26], 190, 290, fill=rgba((170, 182, 198)))
        d.ellipse([X - rx, Y - ry, X + rx, Y + ry], fill=rgba((250, 253, 255) if al else (52, 58, 74)))
        if not al:
            d.arc([X - rx * .7, Y - ry * .7, X + rx * .7, Y + ry * .7], 200, 300, fill=rgba((120, 134, 156)))
        if al:
            L.append((X, Y, max(30, 1.9 * k), ARC, .62)); act.append((X, Y, k, rx, ry))
    amb = fond if (seule == -1 and on) else .09
    amb = amb * (len(on) / 3 if seule == -1 else 1.3) + .05
    if seule == -2:                                                                   # une seule lampe, derrière nous
        L, amb = [(90, 330, 330, ARC, .95), (90, 150, 130, ARC, .30)], .10
    eclairer(im, L, (amb * .92, amb, amb * 1.12))
    cx, cy, _ = proj(c, 0, 2.05, 3)
    for X, Y, k, rx, ry in act:                                                       # les faisceaux convergent sur la cage
        dist = math.hypot(cx - X, cy - Y)
        if dist > 14:
            faisceau(im, X, Y, math.atan2(cy - Y, cx - X), dist * 1.05, .05, (236, 246, 255), .26 if len(act) > 3 else .5, max(2, rx * .8))
        d = DR(im)
        glow(im, X, Y, max(rx, ry) * 2.8, ARC, .7)
        d.ellipse([X - rx, Y - ry, X + rx, Y + ry], fill=(252, 254, 255, 255))
    return im


def cage(img, c, t, devant=None, grand=1.0, balance=0.0, clair=1.0):
    """La cage d'acrylique (1 m x 50 cm x 50 cm), pendue à quatre câbles ; devant(img, cx, pied, m) dessine ce qu'elle contient."""
    d = DR(img)
    e, hh = .25 * grand, .5 * grand
    g = lambda x, y, z: (lambda p: (p[0] + balance * (4 - y) * .5, p[1]))(proj(c, x, y, z))
    y0, y1 = 2 - hh, 2 + hh
    A = [[g(sx * e, y, 3 + sz * e) for sx in (-1, 1)] for sz in (1, -1) for y in (y0, y1)]     # arrière bas, arrière haut, avant bas, avant haut
    al = lambda q: int(q * clair)
    for sz in (1, -1):
        for sx in (-1, 1):
            d.line([g(sx * e, y1, 3 + sz * e), g(sx * e * 1.5, 4, 3 + sz * e * 1.5)], fill=rgba((40, 44, 58)))
    d.polygon([A[0][0], A[0][1], A[1][1], A[1][0]], fill=(196, 226, 246, al(34)))
    d.polygon([A[0][0], A[0][1], A[2][1], A[2][0]], fill=(206, 230, 248, al(120)))
    for a, b in ((A[0][0], A[1][0]), (A[0][1], A[1][1]), (A[1][0], A[1][1]), (A[0][0], A[0][1])):
        d.line([a, b], fill=(150, 182, 210, al(190)))
    if devant:
        X, Y, k = proj(c, 0, y0, 3)
        devant(img, X + balance * 1.25, Y, k * grand)
    d = DR(img)
    d.polygon([A[2][0], A[2][1], A[3][1], A[3][0]], fill=(214, 236, 250, al(20)))
    bw = A[2][1][0] - A[2][0][0]; bh = A[2][0][1] - A[3][0][1]
    for q, wv in ((.12, .10), (.30, .05)):                                             # deux reflets en biais sur la vitre avant
        x = A[3][0][0] + bw * q
        d.polygon([(x + bw * .30, A[3][0][1] + 1), (x + bw * (.30 + wv), A[3][0][1] + 1), (x + bw * wv, A[3][0][1] + bh * .62), (x, A[3][0][1] + bh * .62)], fill=(255, 255, 255, al(70)))
    lw = max(1, int(round(bw / 40)))
    for a, b in ((A[2][0], A[3][0]), (A[2][1], A[3][1]), (A[3][0], A[3][1]), (A[2][0], A[2][1]), (A[0][0], A[2][0]), (A[0][1], A[2][1]), (A[1][0], A[3][0]), (A[1][1], A[3][1])):
        d.line([a, b], fill=(60, 76, 100, al(255)), width=lw)
        d.line([(a[0] - lw * .5, a[1]), (b[0] - lw * .5, b[1])], fill=(232, 246, 255, al(210)))
    for p in (A[3][0], A[3][1], A[2][0], A[2][1]):
        q = max(1, lw)
        d.rectangle([p[0] - q, p[1] - q, p[0] + q, p[1] + q], fill=rgba((70, 80, 98)))
    return A


@lru_cache(None)
def _echelle():
    """Masque d'un escabeau, de face (44 x 110)."""
    m = Image.new('L', (44, 110), 0); d = ImageDraw.Draw(m)
    d.rectangle([11, 0, 33, 6], fill=255)
    for s in (-1, 1):
        d.line([22 + s * 9, 2, 22 + s * 18, 109], fill=255, width=4)
    for i in range(6):
        y = 20 + i * 16; q = 10 + i * 1.4
        d.line([22 - q, y, 22 + q, y], fill=255, width=4)
    return np.asarray(m) > 0


def ombre_au_sol(img, c, masque, x0, z0, z1, larg, k=1.0, force=.80, evase=.35, ondule=0.0):
    """L'ombre de quelqu'un qui se tient en (x0, z0), projetée au loin jusqu'à z1 (puis sur le mur du fond) ; k = avancée 0..1."""
    s, x, y, z = _rayons(c)
    h, w = masque.shape
    ze = np.where(s == 0, 6 + y * .80, z)
    v = (ze - z0) / max(.05, (z1 - z0) * k)
    l = larg * (1 + evase * np.clip(ze - z0, 0, 9))
    u = (x - x0 + ondule * np.sin(ze * 5)) / l + .5
    ok = ((s == 3) | (s == 0)) & (v >= 0) & (v < 1) & (u >= 0) & (u < 1)
    r = np.clip(((1 - v) * h).astype(int), 0, h - 1); q = np.clip((u * w).astype(int), 0, w - 1)
    m = ok & masque[r, q]
    a = np.array(img)
    a[m, :3] = (a[m, :3] * (1 - force) + np.array((8, 6, 22)) * force).astype(np.uint8)
    img.paste(Image.fromarray(a))


def ombre_homme(img, t, cx, k, haut=160, bas=304, force=.86):
    """L'ombre d'un homme qui rampe vers la cage. k 0..1 = avancée. La tête reste ronde et nette (elle ne rétrécit que d'un tiers) :
    c'est le cou, le torse et les jambes qui s'allongent ; les bords ondulent un peu."""
    e = lerp(1.0, .70, k)
    y0 = lerp(bas, haut, k)                                                        # sommet du crâne
    rt, ht = 13.0 * e, 15.5 * e                                                    # demi-largeur et demi-hauteur de la tête
    cou, ep = lerp(5, 11, k), 38.0 * e                                             # longueur du cou, demi-largeur des épaules
    v = YY - y0
    x = XX - cx - (1.1 + .010 * np.maximum(v, 0)) * np.sin(YY * .13 - cran(t, 10) * 4.2)
    m = np.hypot(x / rt, (v - ht) / ht) <= 1
    yc = 2 * ht - 2.5                                                              # le cou s'évase dans les épaules
    ye = yc + cou
    m |= (v >= yc) & (v < ye + 3) & (np.abs(x) < 5.4 * e + 1.2 * np.clip((v - yc) / cou, 0, 1))
    u = np.clip((v - ye) / (13 * e), 0, 1)
    larg = 6.5 * e + (ep - 6.5 * e) * np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)) + .13 * np.maximum(v - ye - 13 * e, 0)
    corps_ = (v >= ye) & (np.abs(x) < larg)
    h = lerp(62, 74, k)                                                            # longueur du torse
    w = v - ye
    fente = (w > 24 * e) & (w < h + 16) & (np.abs(np.abs(x) - larg * .65) < .5 + .035 * np.maximum(w - 24 * e, 0) * .8)      # jour entre les bras et le torse
    mains_ = (w > h + 16) & (np.abs(x) > larg * .62)
    jambes = (w > h) & (np.abs(x) < 1.2 + .10 * (w - h))
    m |= corps_ & ~fente & ~mains_ & ~jambes
    a = np.array(img)
    a[m, :3] = (a[m, :3] * (1 - force) + np.array((8, 6, 22)) * force).astype(np.uint8)
    img.paste(Image.fromarray(a))


# ============================================================ la combinaison réfléchissante (un vêtement : aucun visage, la visière est un miroir)
def combi(pose='dos', t=0.0, k=0.0):
    """Petite silhouette argentée de 64 px. 'dos' : de dos, bras levés ; 'plat' : à plat ventre ; 'pend' : vide, sur son cintre."""
    if pose == 'plat':
        im = new(66, 24); d = ImageDraw.Draw(im)                                          # à plat ventre, les bras sur la tête
        a, b, c, e = (72, 82, 104), (124, 138, 160), (178, 192, 212), (232, 242, 252)
        d.line([4, 19, 26, 17], fill=rgba(b), width=6); d.line([5, 16, 26, 13], fill=rgba(c), width=5); d.rectangle([1, 13, 5, 21], fill=rgba((40, 44, 60)))
        d.rounded_rectangle([22, 7, 46, 21], radius=5, fill=rgba(b)); d.rounded_rectangle([22, 6, 45, 15], radius=4, fill=rgba(c)); d.line([26, 8, 42, 8], fill=rgba(e))
        for x in (28, 35):
            d.line([x, 8, x, 20], fill=rgba(a))
        d.rounded_rectangle([42, 5, 59, 21], radius=6, fill=rgba(c)); d.line([46, 7, 54, 7], fill=rgba(e)); d.rectangle([56, 13, 59, 19], fill=rgba((120, 78, 28)))
        d.line([38, 10, 48, 3, 57, 6], fill=rgba(a), width=6); d.line([38, 10, 48, 3, 57, 6], fill=rgba(c), width=4); d.rectangle([55, 3, 60, 8], fill=rgba((52, 58, 76)))
        return outline(im)
    im = new(40, 68); d = ImageDraw.Draw(im)
    a, b, c, e = (72, 82, 104), (124, 138, 160), (178, 192, 212), (232, 242, 252)
    for x, q in ((13, b), (21, c)):
        d.rectangle([x, 42, x + 6, 62], fill=rgba(q)); d.line([x, 42, x, 62], fill=rgba(a)); d.line([x + 4, 44, x + 4, 58], fill=rgba(e))
        d.rectangle([x - 1, 62, x + 7, 65], fill=rgba((40, 44, 60)))
    d.rounded_rectangle([11, 20, 29, 45], radius=4, fill=rgba(b)); d.rectangle([20, 22, 27, 43], fill=rgba(c)); d.line([25, 23, 25, 40], fill=rgba(e))
    for y in (30, 37):
        d.line([12, y, 28, y - 1], fill=rgba(a))
    d.rectangle([11, 42, 29, 44], fill=rgba((52, 58, 76)))
    if pose == 'pend':
        for s in (-1, 1):
            d.line([20 + s * 8, 24, 20 + s * 13, 44], fill=rgba(b if s < 0 else c), width=5)
            d.rectangle([20 + s * 13 - 2, 44, 20 + s * 13 + 2, 48], fill=rgba((52, 58, 76)))
    else:
        h = 6 + 2 * math.sin(t * 5)
        for s in (-1, 1):
            d.line([20 + s * 8, 24, 20 + s * 15, 17, 20 + s * 11, h], fill=rgba(b if s < 0 else c), width=5)
            d.rectangle([20 + s * 11 - 2, h - 4, 20 + s * 11 + 2, h], fill=rgba((52, 58, 76)))
    d.rounded_rectangle([12, 5, 28, 22], radius=6, fill=rgba(c)); d.rectangle([12, 10, 15, 20], fill=rgba(b)); d.line([24, 7, 26, 14], fill=rgba(e))
    if pose == 'pend':
        d.rounded_rectangle([14, 9, 26, 17], radius=3, fill=rgba((120, 78, 28))); d.rectangle([15, 10, 25, 13], fill=rgba((240, 184, 84))); d.line([16, 11, 19, 11], fill=rgba((255, 246, 210)))
    return outline(im)


def escabeau(h=54):
    im = new(30, 66); d = ImageDraw.Draw(im)
    for s, col in ((-1, (150, 104, 44)), (1, (222, 164, 66))):
        d.line([15 + s * 5, 66 - h, 15 + s * 11, 63], fill=rgba(col), width=3)
    for i in range(5):
        y = 66 - h + 8 + i * 9; q = 6 + i * 1.2
        d.line([15 - q, y, 15 + q, y], fill=rgba((236, 198, 110)), width=2)
    d.rectangle([8, 66 - h - 3, 22, 66 - h], fill=rgba((200, 60, 54)))
    return outline(im)


@lru_cache(None)
def _capuche():
    """La cagoule argentée autour d'un visage, plein cadre (demi-taille puis x2)."""
    w, h = 90, 170
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    q = np.hypot((xx - 45) / 37.5, (yy - 85) / 47)
    an = np.arctan2(yy - 85, xx - 45)
    pli = np.where(np.sin(an * 9 + (q - 1) * 2.2) > .72, .20, 0) - np.where(np.sin(an * 9 + (q - 1) * 2.2) < -.80, .22, 0)
    v = .60 + pli - (xx - 45) / 170 - (yy - 85) / 420 - np.clip(q - 1.22, 0, 2) * .42 + np.where((q > 1.15) & (q < 1.24), .16, 0)
    a = np.asarray(en_couleurs(np.clip(v, .02, .99).astype(F), (150, 164, 188), 5, trame=0, eclat=.95, sombre=(26, 26, 46))).copy()
    joint = (q >= 1) & (q < 1.12)
    a[joint, :3] = (34, 36, 52); a[(q >= 1.035) & (q < 1.065), :3] = (104, 116, 140)
    a[(q >= 1.12) & (q < 1.15), :3] = (16, 14, 28)
    a[q < 1, 3] = 0
    return Image.fromarray(a).resize((w * 2, h * 2), Image.NEAREST)


def visiere(img, t, k=1.0, buee=.4, lampe=0.0):
    """Pose la cagoule devant un gros plan. k 0..1 = elle descend sur lui ; buee = son souffle sur la vitre ; lampe = reflet d'arc."""
    dy = -10 - (1 - k) * 330
    y0 = int(round(dy))
    lay = new(W, H)
    if k > .95:
        q = np.hypot((XX - 90) / 75, (YY - 160) / 94)
        dans = q < 1
        a = np.zeros((H, W, 4), np.uint8)
        so = .55 + .45 * math.sin(t * 5.2)
        b = np.clip((bruit(W, H, 26, 8, 3) - .40) * 2 + (YY - 205) / 60, 0, 1) * buee * so
        libre = dans & (np.abs(XX - 90) > 50)                      # jamais sur son visage : la moustache et la bouche restent franches
        a[libre & (b > .22)] = (206, 222, 236, 70); a[libre & (b > .5)] = (222, 234, 244, 115)
        r = dans & (np.abs(XX + YY * .55 - 128) < 7) & (q > .62); a[r] = (255, 255, 255, 44)
        r = dans & (np.abs(XX + YY * .55 - 146) < 2) & (q > .62); a[r] = (255, 255, 255, 70)
        lay = Image.fromarray(a)
        if lampe > 0:
            for x, y in ((48, 112), (128, 104), (58, 226)):
                DR(lay).ellipse([x - 4, y - 5, x + 4, y + 5], fill=(255, 255, 255, int(200 * lampe)))
        paste(img, lay, 0, 0)
    cap = _capuche()
    if y0 <= -cap.height:
        return img
    lay = new(W, H); lay.paste(cap, (0, y0))
    if k < .99:                                                                    # le bas de la cagoule, encore levée
        DR(lay).rectangle([0, y0 + cap.height - 8, W, y0 + cap.height], fill=rgba((34, 36, 52)))
    img.alpha_composite(lay)
    return img


GANT = ((24, 24, 40), (98, 112, 138), (164, 180, 204), (232, 242, 252))        # contour et trois tons


def _doigt(d, pts, r):
    """Un doigt ganté : bout rond, contour foncé, ombre dessous, lumière dessus, un pli à la jointure."""
    def trait(q, c, dx=0, dy=0):
        P_ = [(x + dx, y + dy) for x, y in pts]
        d.line(P_, fill=rgba(c), width=max(1, int(round(q * 2))), joint='curve')
        for x, y in P_:
            d.ellipse([x - q, y - q, x + q, y + q], fill=rgba(c))
    trait(r + 1, GANT[0]); trait(r, GANT[1]); trait(r - 1, GANT[2], -.6, -.4)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):                                        # un seul filet de lumière, continu, d'un bout à l'autre
        d.line([x0 - r * .4, y0, x1 - r * .4, y1], fill=rgba(GANT[3]))


def _paume(d, cx, cy, bx, by):
    """Le dos de la main (cx, cy), le poignet et la manche qui descend vers (bx, by)."""
    a = math.atan2(by - cy, bx - cx); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    q = lambda l, w: (cx + ux * l + nx * w, cy + uy * l + ny * w)
    d.polygon([q(15, -12), q(15, 12), q(90, 21), q(90, -21)], fill=rgba(GANT[0])); d.polygon([q(16, -11), q(16, 11), q(90, 20), q(90, -20)], fill=rgba(GANT[1]))
    d.polygon([q(16, 0), q(16, 9), q(90, 16), q(90, 0)], fill=rgba(GANT[2]))
    for l in (32, 42, 54):
        d.line([q(l, -14), q(l + 2, 14)], fill=rgba(GANT[1] if l == 42 else (70, 80, 104)))
    d.ellipse([cx - 16, cy - 13, cx + 16, cy + 15], fill=rgba(GANT[0])); d.ellipse([cx - 15, cy - 12, cx + 15, cy + 14], fill=rgba(GANT[1])); d.ellipse([cx - 14, cy - 12, cx + 10, cy + 9], fill=rgba(GANT[2]))
    d.polygon([q(13, -14), q(13, 14), q(22, 15), q(22, -15)], fill=rgba(GANT[0])); d.polygon([q(15, -13), q(15, 13), q(20, 14), q(20, -14)], fill=rgba((60, 68, 92))); d.line([q(16, -10), q(16, 10)], fill=rgba((128, 142, 168)))


def gants(img, y, tour):
    """Ses deux mains : la droite tient l'ampoule (centre en y) par en dessous et la tourne ; la gauche s'appuie sur le boîtier."""
    im = new(90, 160); d = ImageDraw.Draw(im)
    g = math.sin(tour); b = y / 2                                                       # demi-taille : l'ampoule est en (45, b), rayon 10
    for x0, x1, x2, y2, r in ((3, -1, -2, 104, 3.6), (10, 8, 8, 99, 3.9), (17, 18, 18, 100, 3.9), (23, 27, 28, 106, 3.6)):       # main gauche, doigts étalés
        _doigt(d, [(x0, 134), (x1, 119), (x2, y2)], r)
    _paume(d, 11, 139, 2, 186)
    s_ = 3.2 * g                                                                        # main droite : les bouts des doigts glissent autour du verre
    _paume(d, 53 + g, b + 38, 70, 180)
    for x0, x1, x2, dy, r in ((67, 69, 65, 12, 3.6), (60, 61, 58, 7, 4.0), (51, 51, 49.5, 5, 4.0), (43, 41.5, 41, 8, 3.8)):
        _doigt(d, [(x0 + g, b + 31), (x1 + s_ * .6, b + 18 + dy * .4), (x2 + s_, b + dy)], r)
    _doigt(d, [(42 + g, b + 38), (33 + s_ * .5, b + 27), (32 - s_ * .6, b + 11)], 4.3)     # le pouce, de l'autre côté
    img.alpha_composite(im.resize((180, 320), Image.NEAREST))


# ============================================================ un projecteur à arc, de tout près
@lru_cache(None)
def _macro():
    fond = matiere('beton', W, H, (104, 112, 124), 23, taille=62)
    fissures(fond, 4, 3); ombrer(fond, (0, 0, W, H), 'haut', .5, 120)
    d = DR(fond)
    d.ellipse([12, 86, 180, 254], fill=(8, 8, 18, 130))
    y, x = YY - 160, XX - 90
    r = np.hypot(x, y); an = np.arctan2(y, x)
    v = .50 - (x + y) / 260 + np.where((np.sin(an * 24) > .2) & (r > 72), -.20, 0) + (bruit(W, H, 5, 3, 2) - .5) * .12
    m = r < 84
    bo = en_couleurs(np.clip(v, .03, .98).astype(F), (96, 104, 124), 8, eclat=.6); bo.putalpha(Image.fromarray((m * 255).astype(np.uint8))); fond.alpha_composite(bo)
    for q, col in ((72, (20, 20, 32)), (69, (150, 160, 178)), (67, (70, 78, 96)), (62, (24, 24, 38))):
        d.ellipse([90 - q, 160 - q, 90 + q, 160 + q], fill=rgba(col))
    for i in range(8):
        a = i / 8 * math.tau + .2
        X, Y = 90 + math.cos(a) * 77, 160 + math.sin(a) * 77
        d.ellipse([X - 4, Y - 4, X + 4, Y + 4], fill=rgba((36, 38, 54))); d.ellipse([X - 3, Y - 3, X + 2, Y + 2], fill=rgba((168, 178, 196))); d.line([X - 2, Y - 1, X + 1, Y], fill=rgba((52, 56, 74)))
    d.rectangle([84, 0, 96, 82], fill=rgba((30, 32, 46))); d.line([86, 0, 86, 80], fill=rgba((92, 102, 122)))        # câble
    d.rectangle([116, 262, 162, 280], fill=rgba((228, 184, 52)), outline=rgba(OUT[:3])); fond.alpha_composite(text_img("ARC 07", (30, 24, 34)), (121, 264))
    return fond


def macro(t, feu=1.0, casse=0.0, sans_ampoule=0.0, tour=0.0):
    """Le projecteur n° 7. feu 0..1 ; casse 0..1 : la vitre se fend et noircit ; sans_ampoule : l'ampoule descend."""
    img = _macro().copy()
    y, x = YY - 160, XX - 90
    r = np.hypot(x, y); m = r < 62
    an = np.arctan2(y, x)
    lens = .5 + .5 * np.sin(r * .85)                                                    # anneaux de la lentille
    v = np.where(m, .18 + .16 * lens + .55 * feu * (1.15 - r / 95) + .10 * feu * lens - .10 * (x + y) / 62 * (1 - feu), 0)
    if casse > 0:
        v = v - m * casse * .16 * (bruit(W, H, 15, 5, 3) > .45)
    li = en_couleurs(np.clip(v, .02, .99).astype(F), (146, 178, 214) if feu > .3 else (74, 86, 110), 9, eclat=1.0, sombre=(12, 12, 26), clair=(255, 255, 255))
    li.putalpha(Image.fromarray((m * 255).astype(np.uint8))); img.alpha_composite(li)
    d = DR(img)
    if feu < .5:                                                                        # l'ampoule et son culot, visibles une fois éteinte
        by = 160 + 70 * sans_ampoule + 2 * math.sin(tour)
        lay = new(W, H); dd = ImageDraw.Draw(lay)
        dd.rectangle([80, by - 40, 100, by - 20], fill=rgba((150, 130, 84)))
        for i in range(4):
            dd.line([80, by - 38 + i * 5, 100, by - 36 + i * 5], fill=rgba((84, 66, 44)), width=2)
        dd.ellipse([70, by - 24, 110, by + 26], fill=rgba((92, 104, 122))); dd.ellipse([73, by - 21, 104, by + 18], fill=rgba((46, 48, 62)))
        dd.arc([75, by - 19, 105, by + 18], 180, 250, fill=rgba((214, 228, 240)), width=2)
        dd.line([(84, by - 20), (87, by - 2), (92, by - 8), (95, by + 2), (98, by - 20)], fill=rgba((190, 120, 80)))
        img.alpha_composite(outline(lay))
    if casse > .3:
        for (a0, l) in ((.3, 58), (1.7, 44), (2.9, 60), (4.2, 50), (5.3, 40)):
            px, py, a = 102, 146, a0
            rr = rng(int(a0 * 10))
            for i in range(int(l * casse / 6)):
                a += rr.uniform(-.5, .5); nx, ny = px + 6 * math.cos(a), py + 6 * math.sin(a)
                if math.hypot(nx - 90, ny - 160) < 61:
                    d.line([px, py, nx, ny], fill=rgba((210, 224, 238))); d.line([px + 1, py + 1, nx + 1, ny + 1], fill=rgba((16, 16, 28)))
                px, py = nx, ny
    if feu > .3:
        for i in range(12):
            a = i / 12 * math.tau + t * .05
            faisceau(img, 90 + 58 * math.cos(a), 160 + 58 * math.sin(a), a, 90, .10, ARC, .22 * feu, 5)
        glow(img, 90, 160, 120, ARC, .55 * feu); glow(img, 90, 160, 40, (255, 255, 255), 1.0 * feu)
        eclairer(img, [(90, 160, 190, ARC, .62 * feu)], (.55, .60, .72))
    return img


def papillon(img, x, y, t, s=2, ang=0.0, ombre=False, alpha=255):
    """Un papillon de nuit, ailes brunes à deux taches claires (dessiné petit, puis agrandi s fois)."""
    o = abs(math.sin(cran(t, 15) * 17))
    im = new(34, 26); d = ImageDraw.Draw(im)
    b, c, e, n = (96, 72, 62), (156, 122, 92), (232, 204, 156), (34, 24, 30)
    for sg in (-1, 1):
        w = lerp(5, 14, o)
        P = lambda X, Y: (17 + sg * X, Y)
        d.polygon([P(1, 10), P(w, 3), P(w + 1, 11), P(3, 15)], fill=rgba(c if sg > 0 else b))
        d.polygon([P(1, 13), P(w * .8, 14), P(w * .6, 21), P(2, 18)], fill=rgba(b if sg > 0 else mix(b, n, .3)))
        d.line([P(1, 10), P(w, 4)], fill=rgba(e if sg > 0 else c)); d.ellipse([P(w * .6, 8)[0] - 1, 8, P(w * .6, 8)[0] + 1, 10], fill=rgba(e)); d.point(P(w * .6, 9), fill=rgba(n))
        d.line([P(1, 6), P(4, 1)], fill=rgba(c))
    d.rounded_rectangle([15, 6, 19, 19], radius=2, fill=rgba(mix(b, n, .4))); d.line([16, 9, 18, 9], fill=rgba(c)); d.line([16, 13, 18, 13], fill=rgba(c))
    im = outline(im)
    if ombre:
        im = fx.silhouette(im, (14, 10, 30), alpha)
    im = im.rotate(ang, resample=Image.NEAREST)
    if s >= 4:
        im = fx.agrandir(im, 6)
    im = im.resize((34 * s, 26 * s), Image.NEAREST)
    lay = new(W, H); lay.paste(im, (int(x - 17 * s), int(y - 13 * s))); img.alpha_composite(lay)


# ============================================================ la régie : neuf écrans, un plan des lampes
@lru_cache(None)
def _vues():
    """Ce que montrent les écrans : la même cage, sous plusieurs angles (44 x 56)."""
    out = []
    for i, c in enumerate((SUJET, LARGE, BASSE, HAUTE, PRES, (.9, 1.6, .2, 160, 60, 150))):
        im = salle(c).copy(); cage(im, c, 0, lambda q, x, y, k: ombre017(q, i * .7, x, y, .8 * k), grand=1.25 if c == LARGE else 1.0)
        a = np.asarray(im.crop((22, 60, 158, 233)).resize((44, 56), Image.LANCZOS)).astype(F)
        g = a[:, :, :3].mean(2) / 255
        out.append(en_couleurs(np.clip(g ** 1.5 * 1.25, 0, .99), (96, 176, 180), 9, trame=.3, eclat=.9, sombre=(6, 14, 24)))
    return out


@lru_cache(None)
def _regie():
    im = matiere('metal', W, 250, (62, 74, 92), 14, taille=45, n=9)
    f = new(W, H); f.paste(im, (0, 0)); f.paste(sol('carrelage', 80, (66, 76, 92), 5, taille=16), (0, 240))
    ombrer(f, (0, 0, W, 240), 'haut', .75, 70)
    d = DR(f)
    for x in (10, 16, 22):                                                               # chemins de câbles
        d.line([x, 0, x, 60], fill=rgba((24, 28, 40)), width=3); d.line([x - 1, 0, x - 1, 60], fill=rgba((90, 100, 120)))
    d.rectangle([6, 40, 174, 47], fill=rgba((34, 40, 56))); d.line([6, 40, 174, 40], fill=rgba((112, 126, 148)))
    for j in range(2):
        for i in range(3):
            x, y = 12 + i * 54, 54 + j * 68
            d.rounded_rectangle([x - 3, y - 3, x + 50, y + 62], radius=3, fill=rgba((22, 24, 36))); d.line([x - 1, y - 3, x + 48, y - 3], fill=rgba((104, 114, 134)))
            d.rectangle([x + 40, y + 58, x + 43, y + 60], fill=rgba((90, 230, 140)))
    d.polygon([(0, 214), (W, 214), (W, 238), (0, 238)], fill=rgba((84, 94, 114))); d.line([0, 214, W, 214], fill=rgba((168, 180, 198))); d.rectangle([0, 238, W, 268], fill=rgba((38, 44, 60)))
    r = rng(8)
    for i in range(44):
        x, y = 4 + (i % 22) * 8, 219 + (i // 22) * 8
        c = r.choice([(206, 70, 62), (232, 188, 80), (96, 210, 150), (150, 164, 184), (150, 164, 184)])
        d.rectangle([x, y, x + 4, y + 3], fill=rgba(mix(c, NOIR, .25))); d.line([x, y, x + 4, y], fill=rgba(c))
    for x in range(8, W, 34):
        d.rectangle([x, 244, x + 24, 262], fill=rgba((30, 34, 48))); d.line([x, 244, x + 24, 244], fill=rgba((74, 84, 104)))
        for q in range(4):
            d.line([x + 4, 248 + q * 3, x + 20, 248 + q * 3], fill=rgba((18, 20, 30)))
    return f


def regie(t, alarme=0.0, doc=None, morte=False):
    im = _regie().copy()
    vues = _vues()
    for j in range(2):
        for i in range(3):
            n = j * 3 + i
            x, y = 12 + i * 54, 54 + j * 68
            v = vues[n].copy()
            if morte and n == 4:
                v = en_couleurs(np.clip(bruit(44, 56, 2, int(t * 14) % 9, 1), 0, .99), (110, 120, 134), 6)
            fx.crt(v, (0, 0, 43, 55), t, n)
            im.paste(v, (x + 2, y + 1))
    cl = [(39 + i * 54, 84 + j * 68, 56, (120, 226, 226), .50) for i in range(3) for j in range(2)]
    if doc:
        doc(im)
    p = .5 + .5 * math.sin(t * 8)
    if alarme:
        cl += [(90, 20, 260, ROUGE, .95 * p * alarme)]
    eclairer(im, cl + [(90, 230, 130, (120, 210, 220), .55, .5)], (.30 + .10 * alarme, .34 - .08 * alarme, .46 - .1 * alarme))
    for i in range(3):
        for j in range(2):
            glow(im, 36 + i * 54, 82 + j * 68, 34, (150, 240, 240), .22)
    reflet(im, 268, .30)
    poussieres(im, t, 5, 20, (190, 240, 240))
    return im


def ecran(t, mode='toise', k=0.0):
    """Plein écran de surveillance : la toise (80 cm) ou le balayage qui ne trouve rien."""
    im = salle(PRES).copy()
    c = PRES
    X, Y, m = proj(c, 0, 1.5, 3)
    f = None

    def dedans(q, x, y, mm):
        nonlocal f
        f = ombre017(q, t, x, y, .8 * mm, tete=.5 * math.sin(cran(t, 3) * 1.3), bras=(.08, .05))
    cage(im, c, t, dedans)
    g = np.asarray(im).astype(F)[:, :, :3].mean(2) / 255
    im = en_couleurs(np.clip(g * .92 + .02, 0, .99), (92, 170, 176), 10, trame=.4, eclat=.95, sombre=(5, 12, 22))
    d = DR(im)
    if mode == 'toise':
        x = 146
        top = Y - .8 * m
        d.line([x, Y, x, Y - 1.0 * m], fill=rgba((255, 214, 110)), width=2)
        for i in range(11):
            y = Y - i * .1 * m
            d.line([x - (8 if i % 5 == 0 else 4), y, x, y], fill=rgba((255, 214, 110)))
        yy = lerp(Y, top, ease(k))
        for q in range(30, x, 6):
            d.line([q, yy, q + 3, yy], fill=rgba((255, 90, 80)))
        n = int(round(80 * ease(k)))
        paste(im, text_img(f"{n} CM", (255, 90, 80), shadow=(8, 10, 20), scale=2), 98, yy - 26)
    else:                                                                                  # une ligne descend : le corps devient une coquille vide
        yb = lerp(Y - 1.0 * m, Y + 4, k)
        dans = (f > -1) & (YY < yb)
        a = np.array(im)
        a[dans, :3] = (8, 26, 40)
        gr = dans & (((XX.astype(int) % 8) == 0) | ((YY.astype(int) % 8) == 0)); a[gr, :3] = (24, 78, 92)
        a[(np.abs(f + .5) < 1.2) & (YY < yb), :3] = (255, 214, 110)
        im = Image.fromarray(a); d = DR(im)
        d.rectangle([20, yb - 1, 160, yb], fill=rgba((255, 236, 180))); glow(im, 90, yb, 60, (255, 214, 110), .5)
        if k >= 1 and int(t * 5) % 2 == 0:
            s = text_img("VIDE ?", (255, 90, 80), shadow=(8, 10, 20), scale=2); paste(im, s, 90 - s.width // 2, Y - .5 * m)
    d = DR(im)
    for x, y, sx, sy in ((10, 56, 1, 1), (170, 56, -1, 1), (10, 268, 1, -1), (170, 268, -1, -1)):
        d.line([x, y, x + 12 * sx, y], fill=rgba((150, 240, 230))); d.line([x, y, x, y + 12 * sy], fill=rgba((150, 240, 230)))
    fx.crt(im, (0, 0, W, H), t)
    return fx.magnetic(im, t)


# ============================================================ dehors : le soir, les ombres immenses
def ombre_rase(img, spr, x, y, pente, ecrase, col=(26, 14, 40), alpha=150, zone=None):
    """L'ombre d'un personnage sur le sol. (x, y) = ses pieds ; pente = décalage latéral par pixel de hauteur ;
    ecrase = longueur vers le bas (positif : vers nous ; négatif : vers le fond)."""
    a = np.asarray(spr)
    m = a[:, :, 3] > 0 if a.ndim == 3 else a
    lignes = np.nonzero(m.any(1))[0]
    pied = lignes[-1]; cx = m.shape[1] / 2
    h = (YY - y) / ecrase
    u = np.round(XX - x - pente * h + cx).astype(int); v = np.round(pied - h).astype(int)
    ok = (h >= 0) & (v >= 0) & (v < m.shape[0]) & (u >= 0) & (u < m.shape[1])
    if zone is not None:
        ok &= zone
    q = ok & m[np.clip(v, 0, m.shape[0] - 1), np.clip(u, 0, m.shape[1] - 1)]
    lay = np.zeros((H, W, 4), np.uint8); lay[q] = tuple(col) + (int(alpha),)
    img.alpha_composite(Image.fromarray(lay))


@lru_cache(None)
def _desert():
    s = dither_grad(W, H, [(0, (58, 44, 104)), (.30, (168, 74, 112)), (.50, (246, 142, 92)), (.62, (255, 208, 128)), (1, (255, 226, 160))], 14)
    b = bruit(W, H, 34, 5, 4, 3.4)
    a = np.array(s).astype(F)
    k = (np.clip((b - .55) * 3.2, 0, 1) * np.clip(1.1 - YY / 190, 0, 1))[:, :, None]
    a[:, :, :3] = a[:, :, :3] * (1 - k * .75) + np.array((255, 150, 128), F) * k * .75
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    glow(im, 24, 188, 120, (255, 236, 170), .9)
    d = DR(im); d.ellipse([6, 170, 42, 206], fill=rgba((255, 248, 214)))
    for pts, c in (([(0, 204), (30, 198), (44, 186), (74, 185), (80, 196), (120, 200), (180, 196)], (190, 92, 96)),
                   ([(0, 212), (50, 210), (96, 206), (110, 194), (132, 193), (140, 206), (180, 208)], (132, 60, 84))):
        d.polygon(pts + [(W, 232), (0, 232)], fill=rgba(c)); d.line(pts, fill=rgba(mix(c, (255, 206, 140), .55)))
    im.alpha_composite(sol('terre', 102, (206, 122, 84), 8, recul=.8, contraste=.55), (0, 218))
    # le bâtiment, à droite : un bloc de béton et sa porte
    bl = new(W, H); be = matiere('beton', 74, 124, (168, 126, 116), 6, taille=30); fissures(be, 3, 2); ombrer(be, (0, 0, 74, 124), 'droite', .5, 50)
    bl.paste(be, (118, 128)); bd = DR(bl)
    bd.rectangle([114, 122, W, 130], fill=rgba((112, 72, 82))); bd.line([114, 122, W, 122], fill=rgba((255, 206, 150)))
    bd.rectangle([130, 184, 164, 251], fill=rgba((52, 38, 54))); po = matiere('metal', 28, 63, (132, 104, 110), 3, taille=14); bl.alpha_composite(po, (133, 188))
    bd.rectangle([140, 196, 154, 206], fill=rgba((30, 26, 40))); bd.line([142, 204, 149, 198], fill=rgba((206, 140, 120)))
    bd.rectangle([133, 160, 163, 177], fill=rgba((236, 190, 60)), outline=rgba(OUT[:3])); bl.alpha_composite(text_img("017", (34, 24, 36)), (140, 163))
    im.alpha_composite(outline(bl)); d = DR(im)
    r = rng(5)
    for i in range(46):                                                                    # cailloux et leurs ombres longues
        x, y = r.uniform(-6, W), r.uniform(256, 318); q = 1 + (y - 256) / 40
        d.line([x, y, x + 9 * q, y], fill=(70, 30, 58, 150)); d.rectangle([x - q, y - q, x, y], fill=rgba((236, 160, 110)))
    return im


def desert(t, x, marche=True, long=2.6):
    im = _desert().copy()
    spr, _ = doctor(phase=(x / 26) % 1 if marche else None, prop='bag', rim=((255, 226, 150), 'gauche'))
    ombre_rase(im, spr, x + 18, 281, long * .85, .34, (40, 14, 46), 215)
    mur = (XX > 118) & (YY < 252)                                                          # l'ombre grimpe sur la façade
    if x + 18 + long * 60 > 120:
        a = np.asarray(spr)[:, :, 3] > 0
        ech = 1.75 - x / 160
        u = ((XX - 149) / ech + 18).round().astype(int); v = (63 - (251 - YY) / ech).round().astype(int)
        m = mur & (u >= 0) & (u < a.shape[1]) & (v >= 0) & (v < 64); m &= a[np.clip(v, 0, 65), np.clip(u, 0, a.shape[1] - 1)]
        k = clamp((x + 18 + long * 60 - 120) / 60)
        lay = np.zeros((H, W, 4), np.uint8); lay[m] = (34, 12, 42, int(205 * k)); im.alpha_composite(Image.fromarray(lay))
    paste(im, spr, x, 282 - 64)
    faisceau(im, 24, 188, .30, 230, .16, (255, 236, 180), .26, 16)
    poussieres(im, t, 6, 34, (255, 240, 200))
    return im


# ---- la rue, la nuit : un lampadaire tous les 118 pixels
RW = 760


@lru_cache(None)
def _rue():
    im = new(RW, H); im.paste(dither_grad(RW, H, [(0, (8, 8, 26)), (.5, (26, 26, 58)), (1, (40, 40, 76))], 10), (0, 0))
    r = rng(17); d = DR(im)
    for i in range(80):
        d.point((r.randrange(RW), r.randrange(90)), fill=rgba((170, 180, 224), 200))
    x = -10
    teintes = [(120, 74, 70), (92, 92, 116), (138, 104, 82), (84, 104, 108)]
    i = 0
    while x < RW:
        w = r.randint(84, 122); h = r.randint(118, 176); c = teintes[i % 4]
        m = matiere('brique' if i % 2 == 0 else 'platre', w, h, c, 40 + i, n=9)
        ombrer(m, (0, 0, w, h), 'haut', .55, 60); im.paste(m, (x, 232 - h)); d = DR(im)
        d.rectangle([x - 3, 232 - h - 6, x + w + 2, 232 - h], fill=rgba(mix(c, NOIR, .6))); d.line([x - 3, 232 - h - 6, x + w + 2, 232 - h - 6], fill=rgba(mix(c, (200, 200, 230), .3)))
        for j in range(2):
            for q in range(2 + (w > 100)):
                wx, wy = x + 12 + q * 32, 232 - h + 16 + j * 48
                if wy < 176:
                    al = (i * 7 + j * 3 + q) % 9 == 0
                    d.rectangle([wx - 2, wy - 2, wx + 18, wy + 28], fill=rgba(mix(c, (210, 206, 214), .35))); d.rectangle([wx, wy, wx + 16, wy + 26], fill=rgba((250, 200, 120) if al else (22, 24, 44)))
                    d.line([wx + 8, wy, wx + 8, wy + 26], fill=rgba(mix(c, NOIR, .4))); d.line([wx, wy + 12, wx + 16, wy + 12], fill=rgba(mix(c, NOIR, .4)))
                    if not al:
                        d.line([wx + 2, wy + 9, wx + 6, wy + 2], fill=rgba((74, 84, 120)))
        d.rectangle([x + 14, 186, x + 34, 232], fill=rgba((44, 30, 40))); d.rectangle([x + 16, 188, x + 32, 231], fill=rgba(mix(c, (30, 60, 80), .6))); d.point((x + 29, 211), fill=rgba((230, 190, 100)))
        x += w; i += 1
    d.rectangle([0, 229, RW, 236], fill=rgba((92, 94, 116))); d.line([0, 229, RW, 229], fill=rgba((150, 152, 176)))
    return im


def rue(t, camx, acteurs=(), feux=lambda i: 1.0, ombres=()):
    """acteurs = [(sprite, x monde, y pieds)] ; feux(i) = force du lampadaire i ; ombres = fonctions appelées sur le sol."""
    im = new(W, H); im.paste(_rue().crop((int(camx), 0, int(camx) + W, H)), (0, 0))
    im.paste(sol('carrelage', 86, (92, 94, 118), 9, taille=20, dx=int(camx), recul=.9), (0, 234))
    L = []; d = DR(im)
    for i in range(7):
        lx = 60 + i * 118 - camx
        if -90 < lx < W + 90:
            f = feux(i)
            d.rectangle([lx, 104, lx + 3, 238], fill=rgba((30, 32, 48))); d.line([lx, 104, lx, 238], fill=rgba((104, 108, 134))); d.rectangle([lx - 3, 230, lx + 6, 239], fill=rgba((26, 28, 42)))
            d.polygon([(lx - 6, 104), (lx + 9, 104), (lx + 6, 88), (lx - 3, 88)], fill=rgba((255, 236, 180) if f > .3 else (52, 54, 70))); d.polygon([(lx - 7, 88), (lx + 10, 88), (lx + 1, 81)], fill=rgba((30, 32, 48)))
            if f > 0:
                L += [(lx + 2, 110, 112, SODIUM, 1.05 * f), (lx + 2, 268, 112, SODIUM, 1.35 * f, .6)]
                faisceau(im, lx + 2, 104, math.pi / 2, 180, .34, SODIUM, .20 * f, 6)
    for spr, x, y in acteurs:
        paste(im, spr, x - camx, y - 64)
    reflet(im, 238, .26)
    for o in ombres:                                                  # après le reflet, pour qu'elles restent bien noires
        o(im)
    for spr, x, y in acteurs:
        paste(im, spr, x - camx, y - 64)
    eclairer(im, L, (.24, .26, .42))
    for i in range(7):
        lx = 60 + i * 118 - camx
        if -40 < lx < W + 40 and feux(i) > .3:
            glow(im, lx + 2, 96, 34, SODIUM, .7 * feux(i))
    brume(im, t, 196, 300, (150, 140, 170), .20)
    poussieres(im, t, 4, 20, (255, 226, 180))
    return im


# ============================================================ le vestiaire et la consigne
@lru_cache(None)
def _vestiaire():
    f = new(W, H); f.paste(matiere('carrelage', W, 252, (96, 118, 124), 5, taille=13), (0, 0)); f.paste(sol('beton', 70, (84, 92, 104), 4), (0, 250))
    salir(f, (80, 74, 66), .64, 4, 24, (0, 120, W, 250)); ombrer(f, (0, 0, W, 250), 'haut', .7, 90)
    d = DR(f)
    for i, x in enumerate((-22, 118)):                                                     # casiers fermés
        f.alpha_composite(matiere('metal', 58, 176, (74, 96, 122), 8 + i, taille=29), (max(0, x), 76)) if x >= 0 else f.alpha_composite(matiere('metal', 36, 176, (74, 96, 122), 8, taille=29), (0, 76))
        for q in range(5):
            d.line([max(4, x + 34), 92 + q * 5, max(4, x + 34) + 16, 92 + q * 5], fill=rgba((28, 36, 52)))
    d.rectangle([40, 68, 116, 254], fill=rgba((22, 26, 38))); d.rectangle([45, 73, 111, 250], fill=rgba((38, 46, 62)))
    ombrer(f, (45, 73, 112, 251), 'haut', .8, 60); ombrer(f, (45, 73, 112, 251), 'gauche', .6, 20)
    d = DR(f); d.line([45, 88, 111, 88], fill=rgba((168, 180, 198)), width=2); d.line([40, 68, 40, 254], fill=rgba((112, 132, 160)))
    d.rectangle([46, 50, 110, 64], fill=rgba((232, 186, 52)), outline=rgba(OUT[:3])); f.alpha_composite(text_img("TENUE 017", (30, 24, 34)), (52, 52))
    return f


def vestiaire(t):
    im = _vestiaire().copy()
    s = fx.agrandir(combi('pend'), 2); b = round(math.sin(t * 1.6) * 1.5)
    d = DR(im); d.line([78, 89, 78 + b, 100], fill=rgba((200, 210, 224)), width=2)
    paste(im, s, 78 - s.width // 2 + b, 92)
    a = t * 5
    p = .5 + .5 * math.sin(a)
    eclairer(im, [(78, 110, 110, (226, 240, 255), .42), (90 + 90 * math.cos(a), 60, 190, ROUGE, .60 * p + .10), (78, 262, 80, (226, 240, 255), .5, .4)], (.24, .26, .36))
    r = (t * .55) % 1                                                                     # un éclat glisse sur l'argent
    if r < .6:
        m = np.abs(XX + YY * .5 - lerp(80, 230, r / .6)) < 4
        q = np.zeros((H, W), bool); al = np.asarray(s)[:, :, 3] > 0; x0 = 78 - s.width // 2 + b; q[92:92 + al.shape[0], x0:x0 + al.shape[1]] = al
        z = np.array(im); g_ = m & q & (z[:, :, :3].mean(2) > 95); z[g_, :3] = np.clip(z[g_, :3].astype(int) + 90, 0, 255); im = Image.fromarray(z.astype(np.uint8))
    faisceau(im, 78, 66, math.pi / 2, 190, .16, (226, 240, 255), .22, 16)
    poussieres(im, t, 7, 20)
    return im


def consigne(t, k):
    """Le panneau de sécurité, animé : un bonhomme passe devant la lampe, son ombre part ; puis la barre rouge tombe."""
    im = matiere('beton', W, H, (92, 98, 112), 31, taille=60).copy(); fissures(im, 4, 8)
    d = DR(im)
    d.rounded_rectangle([18, 74, 166, 252], radius=6, fill=(8, 8, 16, 150))
    d.rounded_rectangle([14, 68, 162, 246], radius=6, fill=rgba((30, 26, 34))); d.rounded_rectangle([17, 71, 159, 243], radius=5, fill=rgba((236, 192, 58)))
    d.rectangle([24, 104, 152, 214], fill=rgba((250, 240, 214))); d.rectangle([24, 78, 152, 98], fill=rgba((30, 26, 34)))
    im.alpha_composite(text_img("PAS DEVANT LA LAMPE", (255, 220, 110)), (32, 82))
    d = DR(im); n = (30, 26, 34)
    d.line([24, 204, 152, 204], fill=rgba(n), width=2)
    d.polygon([(30, 160), (42, 152), (42, 184), (30, 176)], fill=rgba(n)); d.polygon([(43, 154), (100, 128), (100, 204), (43, 182)], fill=rgba((255, 226, 130)))
    x = lerp(46, 78, ease(k * 1.4))
    if k > .3:                                                                            # la zone d'ombre et ce qui attend au bout
        d.polygon([(x + 5, 160), (128, 138), (128, 203), (x + 5, 203)], fill=(60, 50, 74, int(200 * clamp((k - .3) * 4))))
    d.ellipse([x - 5, 150, x + 5, 160], fill=rgba(n)); d.rounded_rectangle([x - 5, 162, x + 5, 184], radius=3, fill=rgba(n))
    s = math.sin(t * 9) * 4 * (k < .7)
    d.line([x - 2, 182, x - 3 - s, 203], fill=rgba(n), width=4); d.line([x + 2, 182, x + 3 + s, 203], fill=rgba(n), width=4)
    d.rectangle([122, 146, 146, 203], outline=rgba(n), width=2)
    paste(im, voile(corps(134, 201, 42), t, 2.0), 0, 0)
    d = DR(im)
    if k > .75:
        q = ease_out((k - .75) / .12)
        d.line([30, 110, lerp(30, 146, q), lerp(110, 210, q)], fill=rgba((214, 36, 48)), width=8); d.line([30, 107, lerp(30, 146, q), lerp(107, 207, q)], fill=rgba((255, 110, 104)))
        d.ellipse([27, 99, 149, 219], outline=(214, 36, 48, int(255 * q)), width=7)
    im.alpha_composite(text_img("CONSIGNE UNIQUE", n), (45, 224))
    for x, y in ((22, 76), (154, 76), (22, 238), (154, 238)):
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=rgba((120, 100, 60))); d.point((x - 1, y - 1), fill=rgba((255, 240, 190)))
    eclairer(im, [(90 + 6 * math.sin(t * 2), 130, 190, (255, 232, 196), 1.0)], (.30, .28, .36))
    return im


# ============================================================ S1 TON OMBRE
def noircir(img, t, r, cx=90, cy=150):
    """La fumée couvre tout sauf un trou de rayon r (r < 0 : plus rien)."""
    paste(img, voile(-masse(cx, cy, r), t, 26), 0, 0)
    return img


def dedans(t, k=1.0):
    """À l'intérieur de la fumée : des plis lents, presque noirs."""
    a = np.full((H, W, 4), 255, np.uint8)
    a[:, :, :3] = TONS_PLIS[np.minimum(plis(t, 60), int(round(3 * clamp(k))))]
    return Image.fromarray(a)


def bond(img, t, cx, cy, r):
    """La fumée jaillit de (cx, cy) vers nous."""
    paste(img, voile(masse(cx, cy, r), t, 10 + r * .16), 0, 0)
    return img


def vue_cage(c, t, on=TOUT, seule=-1, morte=-1, grand=1.0, sombre=0.0, avant=None, balance=0.0, **kw):
    im = salle(c, on, morte, seule).copy()
    if avant:
        avant(im)
    cage(im, c, t, lambda q, x, y, m: ombre017(q, t, x, y, .8 * m, **kw), grand, balance)
    return im


class E1:
    dur, apres = 8.4, .5

    def frame(self, t):
        layer = new(W, H)
        d0, b, c = minutage(("tu disparais", -.05, 3.7), ("ce soir", -.15, 4.9), ("lui rend visite", -.45, 7.2), mini=1.1)
        touche = max(1.2, quand("elle touche", .1, 2.6))
        if t < d0 + .1:                                               # ton ombre avance vers la cage ; la chose penche la tête
            k = ease(t / touche)
            im = vue_cage(SUJET, t, tete=1.1 * pas((t - touche + .5) / .3), bras=(.2 * k, .2 * k), balance=math.sin(t * 1.3) * .8,
                          avant=lambda q: ombre_homme(q, t, 91, .10 + .90 * k, 153))
            once('p1', 'reveal', t=.05); once('pt', 'hit', t=touche); once('w', 'whisper', t=max(.1, d0 - 1.1))
            for i in range(3):
                once(('pas', i), 'step', 'stone', t=.5 + i * .55)
            u = (t - d0 + .30) / .40
            if u > 0:                                                  # elle bondit sur l'objectif
                bond(im, t, 90, 120, 8 + 270 * clamp(u) ** 2)
                once('bd', 'slam', t=d0 - .28)
            titre(layer, t, 33, CIEL, y=30, fin=max(2.2, d0 - .9))
            return im, (1 + .20 * ease(t / d0), 90, 150), layer, {'vignette': .35, 'tension': .15 + .5 * clamp(u), 'grade': 'froid', 'choc': clamp(u) * .7}
        if t < b:
            im = dedans(t)
            once('noir', 'breath', t=d0 + .1)
            return im, None, layer, {'vignette': .4}
        if t < c:                                                     # le soir : son ombre arrive avant lui
            tt = t - b
            x = lerp(-26, 36, min(1, tt / max(1.6, c - b)))
            im = desert(t, x)
            if tt < .35:
                noircir(im, t, 10 + 260 * ease(tt / .35))
            once('v', 'whisper', t=b)
            return im, (1 + .10 * ease(tt / 2.4), 100, 236), layer, {'vignette': .35, 'grade': 'chaud'}
        tt = t - c                                                    # il jette un œil à son ombre
        im, cam = reaction(desert(t, 36, False), tt, 'calme', 'inquiet', t0=.35, yaw0=.62, yaw=.62, look=(.14, -.34),
                           light=dict(lumiere=(-.8, .15, .5), ambiance=.26, force=.86, teinte=((.62, .40, .56), (1.08, .90, .72)), contre=(((-.90, .15, -.30), (255, 232, 160), 1.0),)), bubble='?', bubble_t=.95)
        once('bul', 'boop', t=c + .95)
        poussieres(im, t, 9, 20, (255, 236, 190))
        return im, cam, layer, {'vignette': .4, 'grade': 'chaud'}


# ============================================================ S2 PAS DE VISAGE
def tete017(t, k):
    """Sa tête, plein cadre : rien qu'un voile qui respire. k = elle se tourne vers nous."""
    im = fx.flouter(salle(PRES), 5).copy()
    im.putalpha(255)
    f = np.maximum(98 - np.hypot((XX - 90 - 5 * math.sin(t)) * 1.06, YY - 168), _capsule(90, 250, 90, 380, 70, 100, XX, YY))
    paste(im, voile(f, t, 16), 0, 0)
    n = plis(t)                                                        # des volutes lentes, là où il devrait y avoir un visage
    a = np.array(im)
    m = f > 9
    a[m, :3] = TONS_PLIS[n[m]]
    return Image.fromarray(a)


class E2:
    dur, apres = 11.2, .4

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d = minutage(("quatre vingts", -.2, 2.4), ("pas de visage", -.1, 5.6), ("dessous", -.1, 8.0), ("jamais rien", -.35, 9.9), mini=1.4)
        sil = max(a + 1.5, quand("une silhouette", -.05, 4.2))
        if t < a:                                                     # la régie
            x = lerp(-24, 58, min(1, t / a))

            def doc(im):
                s, _ = doctor(phase=(x / 26) % 1, prop='bag', rim=((130, 230, 230), 'haut'))
                ground_shadow(im, x + 18, 286, 20); paste(im, s, x, 288 - 64)
            im = regie(t, doc=doc)
            for i in range(3):
                once(('e', i), 'beep', 0, t=.3 + i * .6)
            once('crt', 'crt', t=.1)
            caption(layer, "SALLE DE CONTRÔLE", .3, t, y=22, accent=CIEL)
            av = new(W, H); dr = ImageDraw.Draw(av); px = 150 - x * .9
            dr.rectangle([px, 0, px + 34, H], fill=rgba((10, 12, 22))); dr.rectangle([px + 3, 0, px + 5, H], fill=rgba((56, 96, 110)))
            return im, (1 + .10 * ease(t / a), 90, 190), layer, {'vignette': .45, 'avant': (av, 2.6), 'grade': 'froid'}
        if sil < t < b and b - sil > .7:                              # par-dessus son épaule, devant les écrans
            tt = t - sil
            im = crop2(regie(t), 45, 104, 60, 107)
            epaule(im, tt, 'gauche', nuance=.5, taille=.82)
            once('ep', 'crt', t=sil); once('eq', 'boop', t=sil + .1)
            return im, (1 + .14 * ease(tt / 2), 118, 130), layer, {'vignette': .45, 'tension': .2}
        if t < b:                                                     # la toise, sur l'écran
            tt = t - a
            im = ecran(t, 'toise', clamp((tt - .1) / .9))
            for i in range(8):
                once(('to', i), 'beep', 0, t=a + .12 + i * .11)
            once('tof', 'boop', t=a + 1.05); once('st', 'static', t=a)
            if tt > 1.3:
                caption(layer, "SCP-017", a + 1.3, t, y=22, accent=ROUGE)
            return im, (1 + .16 * ease(tt / (b - a)), 90, 190), layer, {'vignette': .4, 'tension': .2}
        if t < c:                                                     # pas de visage
            tt = t - b
            im = tete017(t, pas((tt - .7) / .5))
            once('vis', 'hit', t=b + .02); once('vw', 'whisper', t=b + .5); once('br', 'breath', t=b + .2)
            return im, (1 + .22 * ease(tt / (c - b)), 90, 166), layer, {'vignette': .5, 'tension': .45, 'grade': 'froid'}
        if t < d:                                                     # le balayage : rien dedans
            tt = t - c
            k = clamp(tt / (d - c - .5))
            im = ecran(t, 'scan', k)
            for i in range(6):
                once(('sc', i), 'beep', i % 2, t=c + .1 + i * .22)
            once('scf', 'static', t=c + (d - c) - .5)
            return im, (1.04 + .10 * ease(tt / (d - c)), 90, 180), layer, {'vignette': .4, 'tension': .3}
        tt = t - d                                                    # il la voit, dans ses lunettes
        vu = new(56, 50, (140, 220, 224, 110)); f = corps(28, 48, 44, X=XX[:50, :56], Y=YY[:50, :56], tete=.6); paste(vu, voile(f, t, 2.2), 0, 0)
        im, cam = reaction(regie(t), tt, 'curieux', 'inquiet', t0=.20, light='ecran', look=(.12, .02), reflect=vu, zoom=.14)
        once('lk', 'boop', t=d + .45)
        return im, cam, layer, {'vignette': .4, 'tension': .2}


# ============================================================ S3 LA PIÈCE SANS OMBRE
class E3:
    dur, apres = 10.0, .5

    def frame(self, t):
        layer = new(W, H)
        a, m, p, s, e = minutage(("aux murs", -.75, 3.0), ("aux murs", -.05, 3.7), ("au plafond", -.05, 4.6), ("au sol", -.05, 5.6), ("jamais une ombre", -.1, 7.2), mini=.6)
        f = max(e + 1.5, quand("ne doit", -.1, 8.7))
        # rev 2 : la voix nomme les murs, le plafond et le sol avant que les lampes claquent : trois plans de coupe sur ces mots
        for q, z, c, vers in ((3.82, 4.62, MUR, (70, 160)), (4.62, 5.50, PLAFOND, (90, 120)), (5.50, a, PLANCHER, (90, 200))):
            if q <= t < z:
                u = (t - q) / max(.3, z - q)
                im = vue_cage(c, t, balance=math.sin(t * 1.5) * 1.5)
                poussieres(im, t, 90, 22)
                return im, (1.02 + .16 * ease(u), *vers), layer, {'vignette': .4, 'choc': .45 * math.exp(-(t - q) * 9), 'grade': 'froid'}
        if t < a:                                                     # la cage, vue d'en bas, pendue à ses câbles
            h = max(1.3, quand("au milieu", -.05, 1.8))
            c = (.30, .45, .75, 150, 78, 262)
            if t > h:                                                 # puis de tout en haut
                im = vue_cage(HAUTE, t, tete=.8, balance=math.sin(t * 1.5) * 2)
                once('cd', 'creak', t=h)
                caption(layer, "CAGE : 100 X 50 X 50 CM", .35, t, y=22, accent=CIEL)
                return im, (1.10 + .16 * ease((t - h) / 2), 90, 150), layer, {'vignette': .4, 'grade': 'froid'}
            im = vue_cage(c, t, tete=.6 * math.sin(cran(t, 4)), balance=math.sin(t * 1.5) * 2.2)
            once('ca', 'creak', t=.2); once('cb', 'clank', t=.1)
            caption(layer, "CAGE : 100 X 50 X 50 CM", .35, t, y=22, accent=CIEL)
            return im, (1.16 - .12 * ease(t / a), 84, 140), layer, {'vignette': .35, 'grade': 'froid'}
        if t < e:                                                     # les lampes s'allument par groupes, sur les mots
            tt = t - a
            on = tuple(g for g, q in (('mur', m), ('plafond', p), ('sol', s)) if t > q)
            im = vue_cage(LARGE, t, on, grand=1.45, balance=math.sin(t * 1.5) * .8)
            ch = 0
            for i, (q, g) in enumerate(((m, 'mur'), (p, 'plafond'), (s, 'sol'))):
                once(('on', i), 'switch', t=q); once(('onb', i), 'hit' if i == 2 else 'thud', t=q + .02); once(('onc', i), 'buzz', t=q + .08); once(('ond', i), 'clank', t=q + .05)
                if t > q:
                    ch = max(ch, math.exp(-(t - q) * 7))
            for x in (30, 150):
                poussieres(im, t, x, 16)
            if on == TOUT:
                caption(layer, "CLASSE : KETER", s + .35, t, y=286, accent=ROUGE); once('kt', 'hit', t=s + .4)
            return im, (1.22 - .20 * ease(tt / (e - a)), 90, 170), layer, {'vignette': .4 - .2 * len(on) / 3, 'choc': ch * .5, 'grade': 'froid'}
        if t < f:                                                     # il plisse les yeux : trop de lumière
            tt = t - e
            im = closeup(vue_cage(LARGE, t, grand=1.45), tt, 'surpris', 'pensif', pas((tt - .3) / .4), light='jour', shot='gros', yaw=-.55, look=(-.10, .02),
                         geste='lunettes', gk=clamp((tt - .3) / .5), glint=clamp((tt - .8) / .6) if tt > .8 else None)
            once('lu', 'switch', t=e + .85); once('lg', 'chime', t=e + .95)
            return im, (1 + .12 * ease(tt / 2), 90, 165), layer, {'vignette': .3}
        tt = t - f                                                    # une main de fumée se pose sur la vitre
        k = pas((tt - .2) / .3)
        im = salle(PRES).copy(); im = fx.flouter(im, 3); im.putalpha(255)
        fl = corps(74, 336, 250, tete=.5 + .3 * k, bras=(.0, .0))
        paste(im, voile(fl, t, 9), 0, 0)
        if k > 0:
            mn = [22 * k - np.hypot(XX - 134, (YY - 176) * .95)] + [_capsule(134, 176, 134 + 38 * math.cos(q) * k, 176 - 38 * math.sin(q) * k, 7, 5, XX, YY) for q in (.25, .85, 1.35, 1.85, 2.6)]
            mn.append(_capsule(100, 206, 132, 184, 15, 10, XX, YY)); paste(im, voile(np.maximum.reduce(mn), t, 5), 0, 0)
            once('mn', 'thud', t=f + .45); once('mn2', 'whisper', t=f + .1)
        d = DR(im)
        for x, w in ((26, 9), (42, 3), (150, 5)):                     # reflets de la vitre
            d.polygon([(x + 60, 0), (x + 60 + w, 0), (x - 40 + w, H), (x - 40, H)], fill=(255, 255, 255, 46))
        return im, (1 + .10 * ease(tt / 2.2), 118, 170), layer, {'vignette': .45, 'tension': .35, 'grade': 'froid'}


# ============================================================ S4 LE PAPILLON
class E4:
    dur, apres = 11.4, .9

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d, e = minutage(("son ombre", -.1, 2.5), ("elle bondit", -.08, 4.7), ("elle l'enveloppe", -.1, 5.6), ("puis elle", -.1, 6.9), ("du papillon", -.1, 8.7), mini=.8)
        if t < a:                                                     # la lampe et le papillon
            im = macro(t, 1.0)
            k = t / a
            x = lerp(-20, 96, ease(k)) + 13 * math.sin(t * 5.1); y = 168 - 26 * math.sin(t * 2.6) + 9 * math.sin(t * 9)
            papillon(im, x, y, t, 2, 12 * math.sin(t * 4))
            for i in range(9):
                once(('ai', i), 'scurry' if i % 3 == 0 else 'paper', t=.1 + i * .27)
            return im, (1 + .12 * k, 90, 160), layer, {'vignette': .35, 'grade': 'froid'}
        if t < b:                                                     # l'ombre géante passe sur la cage
            tt = t - a
            k = tt / (b - a)
            im = vue_cage(PRES, t, tete=lerp(-1.1, .4, pas((k - .35) / .5, 6)), bras=(.0, .0))
            papillon(im, lerp(206, 96, ease(k * 1.15)), 164 + 7 * math.sin(t * 6), t, 5, 8 * math.sin(t * 4), True, 165)
            once('om', 'whisper', t=a + .1); once('om2', 'drip', t=a + (b - a) * .62)
            return im, (1 + .16 * ease(k), 90, 180), layer, {'vignette': .5, 'tension': .3 + .3 * k, 'grade': 'froid'}
        if t < c:                                                     # elle bondit
            tt = t - b
            u = clamp((tt - .06) / .42)
            im = vue_cage(PRES, t, tete=0, bras=(1.0 * pas(tt / .12, 3), 1.0 * pas(tt / .12, 3)), penche=0)
            if u > 0:
                bond(im, t, 90, 200 - 50 * u, 10 + 260 * u ** 1.6)
            once('bo', 'slam', t=b); once('bo2', 'reveal', t=b + .04)
            return shake(im, t, 2), (1.16 + .25 * u, 90, 180), layer, {'vignette': .5, 'tension': .9, 'choc': 1 - .5 * u}
        if t < d:                                                     # elle l'enveloppe : la lampe disparaît derrière la fumée
            tt = t - c
            u = ease(tt / .75)
            im = macro(t, 1.0)
            papillon(im, 92 + 3 * math.sin(t * 31), 156 + 3 * math.cos(t * 27), t, 2, 20 * math.sin(t * 20))
            noircir(im, t, lerp(150, -30, u), 92, 156)
            if u >= .97:
                im = dedans(t)
            once('en', 'whisper', t=c); once('en2', 'thud', t=c + .62); once('en3', 'scurry', t=c + .1)
            return im, (1.10 + .15 * u, 92, 158), layer, {'vignette': .5, 'tension': .6}
        if t < e:                                                     # elle reprend sa taille
            tt = t - d
            u = ease(tt / .8)
            im = vue_cage(PRES, t, tete=.3 * math.sin(cran(t, 3)), bras=(1 - u, 1 - u))
            if u < 1:
                bond(im, t, 90, 200, lerp(230, 0, u))
            once('re', 'whisper', t=d); once('re2', 'boop', t=d + .8)
            return im, (1.16 - .12 * u, 90, 186), layer, {'vignette': .4, 'tension': .3 * (1 - u), 'grade': 'froid'}
        g = e + max(1.0, (quand("ne reste rien", .35, 9.9) - e))
        if t < g:                                                     # la lampe, seule
            im = macro(t, 1.0)
            once('ri', 'buzz', t=e + .3); once('rj', 'drip', t=e + .8)
            return im, (1.25 - .2 * ease((t - e) / 1.2), 90, 160), layer, {'vignette': .35, 'grade': 'froid'}
        tt = t - g
        im, cam = reaction(regie(t), tt, 'curieux', 'terreur', t0=.12, light='ecran', look=(.14, .02), zoom=.16, geste='bouche')
        once('tr', 'hit', t=g + .4)
        return im, cam, layer, {'vignette': .45, 'tension': .4}


# ============================================================ S5 LA LAMPE GRILLÉE
class E5:
    dur, apres = 11.6, .8

    def frame(self, t):
        layer = new(W, H)
        g = max(1.0, quand("grille", .1, 1.7))
        a, b, c, d = minutage(("pour la changer", -.15, 3.0), ("combinaison", -.1, 4.0), ("ne passe jamais", -.35, 6.7), ("devine qui", -.15, 9.3), mini=1.1)
        g = min(g, a - .55)
        if t < g - .55:                                               # la régie, tout va bien
            def doc(im):
                s, _ = doctor(front='coffee', prop='coffee', blink=auto_blink(t, 1.3), rim=((130, 230, 230), 'haut'))
                ground_shadow(im, 88, 286, 20); paste(im, s, 70, 288 - 64)
            once('cf', 'boop', t=.15)
            return regie(t, doc=doc), (1.35 + .12 * t, 88, 226), layer, {'vignette': .4, 'grade': 'froid'}
        if t < a:                                                     # l'arc n° 7 lâche sur « griller »
            u = t - g
            if u < 0:
                feu = 1.0 if int(t * 17) % 3 else .35
                if feu < .5:
                    once(('bz', int(t * 8)), 'buzz')
            else:
                feu = max(0.0, 1.4 - u * 14) if u < .1 else 0.0
            im = macro(t, feu, clamp(u / .15) if u > 0 else 0)
            if 0 < u < .10:
                DR(im).rectangle([0, 0, W, H], fill=(255, 255, 255, 190))
            if u > 0:
                r = rng(3); d_ = DR(im)
                for i in range(18):
                    x, y = 100 + r.uniform(-60, 60) * u * 3, 146 + r.uniform(-50, 20) * u * 3 + 160 * u * u
                    d_.point((x, y), fill=rgba((255, 200, 120))); d_.point((x, y - 1), fill=rgba((255, 240, 200)))
                fx.smoke(im, t, 96, 130, 12, (110, 116, 136))
            once('gr', 'slam', t=g); once('gs', 'static', t=g + .05); once('gc', 'clank', t=g + .25); once('gd', 'drip', t=g + .6)
            return im, (1 + .10 * ease(t / a), 90, 160), layer, {'vignette': .4, 'tension': .5 if u > 0 else .1, 'choc': math.exp(-u * 7) if u > 0 else 0}
        if t < b:                                                     # alerte en régie : son visage passe au rouge
            tt = t - a
            im, cam = reaction(regie(t, 1.0, morte=True), tt, 'inquiet', 'surpris', t0=.05, light='rouge', yaw=-.62, look=(-.16, .02), dim=.7 + .3 * abs(math.sin(t * 6)))
            for i in range(6):
                once(('al', i), 'beep', 1, t=a + .05 + i * .3)
            caption(layer, "LAMPE 07 GRILLÉE", a + .05, t, y=286, accent=ROUGE, glitch=True)
            return im, cam, layer, {'vignette': .4, 'tension': .4, 'grade': 'alerte'}
        if t < c:                                                     # par-dessus son épaule : la combinaison attend
            tt = t - b
            im = vestiaire(t)
            if tt < 1.3:                                              # il s'arrête devant le casier
                x = lerp(-22, 4, min(1, tt / .8))
                s, _ = doctor(phase=(x / 26) % 1 if tt < .8 else None, prop='bag', mouth='open' if tt > .8 else 'neutral', rim=(ROUGE, 'gauche'))
                ground_shadow(im, x + 18, 278, 20); paste(im, s, x, 280 - 64)
                once('ve0', 'thud', t=b + .02)
                return im, (1.06 + .08 * tt, 78, 190), layer, {'vignette': .45, 'tension': .1}
            im = crop2(im, 34, 66, 90, 160)
            epaule(im, tt, 'gauche', nuance=.5, taille=.92)
            once('ve', 'creak', t=b + .05); once('vf', 'chime', t=b + .5); once('vg', 'clank', t=b + .25)
            for i in range(5):
                once(('al2', i), 'beep', 1, t=b + .1 + i * .55)
            return im, (1 + .14 * ease(tt / (c - b)), 112, 150), layer, {'vignette': .45, 'tension': .15}
        if t < d:                                                     # la consigne
            tt = t - c
            im = consigne(t, clamp(tt / 1.9))
            once('co', 'boop', t=c + .1); once('co2', 'slam', t=c + 1.45); once('co3', 'thud', t=c + 1.5)
            for i in range(4):
                once(('cp', i), 'hop', t=c + .1 + i * .22)
            u = tt - 1.45
            return (shake(im, t, 1) if 0 < u < .15 else im), (1.02 + .14 * ease(tt / (d - c)), 88, 158), layer, {'vignette': .4, 'choc': .5 * math.exp(-u * 8) if u > 0 else 0}
        tt = t - d                                                    # devine qui : la cagoule lui tombe dessus
        k = ease((tt - 1.0) / .35)
        im = closeup(vestiaire(t), tt, 'inquiet', 'determine' if tt > 2.2 else 'surpris', pas((tt - .9) / .3) if tt < 2.2 else pas((tt - 2.2) / .3), light='neon', shot=(46, 88, 168), yaw=.30 if tt < 1.0 else .16,
                     look=(0, .30) if .5 < tt < 1.2 else (0, 0), blink=True)
        if tt > 1.0:
            visiere(im, tt, k, .5 * clamp((tt - 1.6) / 1), .7)
        once('cg', 'thud', t=d + 1.3); once('cz', 'paper', t=d + 1.05); once('cy', 'clank', t=d + 1.45); once('cb', 'breath', t=d + 1.5)
        return im, (1 + .10 * ease(tt / 3), 90, 164), layer, {'vignette': .4, 'choc': .35 * math.exp(-(tt - 1.35) * 8) if tt > 1.35 else 0}


# ============================================================ S6 SON OMBRE
def atelier(t, on=TOUT, seule=-1, pose='dos', homme=True, echelle=True, cone=0.0, qui=1.0, **kw):
    """La salle, de biais : l'escabeau contre le mur de gauche, la cage à droite. cone 0..1 = l'ombre qui file de l'un à l'autre."""
    im = salle(LAT, on, 6, seule).copy()
    lum = 1.0 if seule < 0 and on else .42
    if seule == 4:
        glow(im, 24, 193, 60, ARC, .9); faisceau(im, 24, 175, -.10, 175, .30, ARC, .85, 30)
    d = DR(im)
    if cone > 0:                                                      # l'ombre de l'escabeau dans la lumière : une rayure par barreau
        x1 = lerp(58, 132, cone)
        for i in range(6):
            y0, y1 = 172 + i * 9.5, lerp(172 + i * 9.5, 134 + i * 13, cone)
            d.polygon([(52, y0), (x1, y1), (x1, y1 + 8), (52, y0 + 4)], fill=(4, 3, 14, 170))
    if echelle and (on or seule >= 0):
        ground_shadow(im, 46, 226, 30, light_x=20)

    def objets(q):
        if echelle:
            paste(q, escabeau(), 30, 228 - 64)
        if homme:
            if pose == 'dos':
                paste(q, combi('dos', t), 25, 184 - 64)
            else:
                paste(q, combi('plat', t), 40, 240 - 22)
    lay = new(W, H); objets(lay)
    if lum < 1:
        a = np.array(lay).astype(F); a[:, :, :3] *= lum; lay = Image.fromarray(a.astype(np.uint8))
        if seule >= 0:
            lay = fx.rim_light(lay, ARC, 'gauche', .9)
    im.alpha_composite(lay)
    cage(im, LAT, t, lambda q, x, y, m: ombre017(q, t, x, y, .8 * m, **kw), 1.35, 0, 1.0 if lum == 1 else .55)
    return im


class E6:
    dur, apres = 12.4, 1.6

    def frame(self, t):
        layer = new(W, H)
        n = max(2.0, quand("tout s'éteint", .05, 2.9))
        a, r, b, c, d, e = minutage(("soudain", -.3, 2.3), ("une seule lampe", -.05, 4.0), ("son ombre", -.3, 6.8), ("vers la cage", .55, 8.2), ("il plonge", -.1, 9.2), ("l'escabeau", -.1, 10.4), mini=.9)
        n = max(n, a + .35); r = max(r, n + 1.0)
        if t < a:                                                     # ses gants, l'ampoule morte
            k = t / a
            im = macro(t, 0, 1, .5 * ease(k * 1.1), t * 6)
            gants(im, 160 + 70 * .5 * ease(k * 1.1) + 2 * math.sin(t * 6), t * 6)
            for i in range(5):
                once(('dv', i), 'creak' if i % 2 else 'clank', t=.15 + i * .42)
            once('br', 'breath', t=0.05)
            q = np.hypot((XX - 90) / 92, (YY - 160) / 158) > 1        # le bord de la visière
            z = np.array(im); z[q, :3] = (z[q, :3] * .12).astype(np.uint8); im = Image.fromarray(z)
            caption(layer, "INTERVENTION EN COURS", .3, t, y=22, accent=CIEL)
            return im, (1 + .10 * k, 92, 176), layer, {'vignette': .45, 'grade': 'froid'}
        if t < r:                                                     # tout s'éteint, groupe après groupe
            u = t - n
            on = TOUT if u < 0 else ('mur', 'plafond') if u < .14 else ('mur',) if u < .28 else ()
            im = atelier(t, on)
            for i in range(3):
                once(('of', i), 'switch', t=n + i * .14); once(('og', i), 'thud', t=n + .02 + i * .14)
            once('oh', 'hit', t=n + .30)
            if u > .15:
                caption(layer, "PANNE DE COURANT", n + .15, t, y=286, accent=ROUGE, glitch=True)
            return im, (1.04 + .06 * ease((t - a) / 2), 84, 170), layer, {'vignette': .4, 'tension': .4 if u > 0 else 0}
        if t < b:                                                     # une lampe, derrière lui
            tt = t - r
            f = 0 if .10 < tt < .26 or .36 < tt < .44 else 1
            if tt < .7:
                caption(layer, "PANNE DE COURANT", n + .15, t, y=286, accent=ROUGE, glitch=True)
            q = max(1.1, quand("juste derrière", -.15, r + 1.5) - r)
            if tt < q:
                im = atelier(t, (), 4 if f else 99, tete=0)
                once('ra', 'buzz', t=r); once('rb', 'buzz', t=r + .26); once('rc', 'switch', t=r + .44); once('rd', 'clank', t=r + .46)
                return im, (1.10 + .10 * ease(tt / q), 60, 180), layer, {'vignette': .5, 'tension': .3, 'choc': .5 * math.exp(-tt * 7)}
            u = tt - q                                                # il comprend : la lumière vient de derrière
            im = closeup(salle(LARGE, (), -1, -2), u, 'inquiet', 'peur', pas((u - .25) / .3), light=dict(lumiere=(-.6, .3, -.2), ambiance=.24, force=.40, teinte=((.44, .50, .72), (.9, .97, 1.1)), contre=(((-.9, .3, -.3), (255, 255, 255), 1.0), ((.9, .3, -.3), (220, 236, 255), .8))),
                         shot=(46, 90, 168), yaw=.10, look=(-.38, 0) if u < .8 else (0, -.10), blink=False)
            visiere(im, u, 1, .8, 0)
            once('coeur', 'thud', t=r + q + .2); once('coeur2', 'thud', t=r + q + .42); once('coeur3', 'thud', t=r + q + 1.0)
            once('bri', 'breath', t=r + q)
            return im, (1.02 + .14 * ease(u / 1.8), 90, 164), layer, {'vignette': .5, 'tension': .45, 'grade': 'froid'}
        if t < d:                                                     # son ombre file vers la cage : nous sommes à sa place
            tt = t - b
            k = ease(tt / max(.8, c - b))

            def sol_(q):
                ombre_homme(q, t, 88, .04 + .96 * k, 151, force=.93)
                ombre_au_sol(q, SUJET, _echelle(), .82, .30, 6.6, .46, .14 + .86 * k, .90, .08)
            haut = pas((t - c) / .25)
            im = vue_cage(SUJET, t, (), -2, avant=sol_, tete=(-.9 + .9 * haut), bras=(.7 * haut, .7 * haut))
            for i in range(8):
                once(('fi', i), 'hop', t=b + .1 + i * (c - b) / 9)
            once('to', 'hit', t=c); once('to2', 'reveal', t=c + .03)
            if c < t < c + .25:
                im = shake(im, t, 1)
            return im, (1 + .10 * k + .22 * ease((t - c) / 1.0), 90, lerp(178, 140, clamp((t - c) / .8))), layer, {'vignette': .5, 'tension': .4 + .4 * (t > c), 'choc': .6 * math.exp(-(t - c) * 6) if t > c else 0, 'grade': 'froid'}
        if t < e:                                                     # il plonge ; l'escabeau reste debout
            tt = t - d
            if tt < .16:
                im = closeup(salle(LARGE, (), -1, -2), tt, 'terreur', light='froid', shot=(56, 90, 172), yaw=.05, blink=False); visiere(im, 1, 1, .5, 0)
                once('cri', 'whisper', t=d)
                return shake(im, t, 2), (1.1, 90, 164), layer, {'vignette': .5, 'tension': .8}
            im = atelier(t, (), 4, 'plat', cone=1.0, qui=.9, tete=0, bras=(.9, .9))
            once('pl', 'slam', t=d + .18); once('pm', 'scurry', t=d + .3)
            u = tt - .18
            return (shake(im, t, 2) if 0 < u < .2 else im), (1.22 + .06 * ease(tt / 1.2), 74, 190), layer, {'vignette': .5, 'tension': .6, 'choc': .5 * math.exp(-max(0, u) * 7)}
        tt = t - e                                                    # l'escabeau, non
        v = max(.7, quand("non", -.05, e + .9) - e)
        u = clamp((tt - v) / .30)
        im = atelier(t, (), 4, 'plat', cone=1.0, qui=.9, echelle=u < .8, tete=0, bras=(1, 1))
        if 0 < u:
            f = _capsule(118, 176, lerp(118, 46, u), lerp(176, 196, u), 16, 14 + 34 * u, XX, YY)
            paste(im, voile(f, t, 12), 0, 0)
            if tt > v + .30:
                bond(im, t, 46, 192, 30 + 330 * clamp((tt - v - .30) / .22) ** 1.5)
        once('es', 'creak', t=e + .1); once('et', 'slam', t=e + v); once('eu', 'hit', t=e + v + .1)
        if tt > v + .50:
            return dedans(t, clamp(1.4 - (tt - v - .5) / .8)), None, layer, {'vignette': .4}
        return im, (1.28 + .12 * ease(tt / v), 72, 190), layer, {'vignette': .5, 'tension': .8, 'choc': u * .8}


# ============================================================ S7 COMPTE LES OMBRES
class E7:
    dur, apres = 14.6, 3.6

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d, e = minutage(("elle bien sage", -.1, 1.4), ("ce soir", -.15, 4.0), ("compte les ombres", -.1, 6.0), ("ne bouge plus", -.45, 8.8), ("abonne", -.15, 10.0), mini=1.1)
        coupe = max(e + 2.6, quand("de la lumière", .25, 12.0, fin=True))
        if t >= coupe:
            t0 = coupe + .4
            if t < t0 + 1.2:
                typewriter(layer, "PROCHAIN", t0, t, y=128)
            else:
                l = text_img("PROCHAIN", (236, 232, 226), shadow=(40, 10, 16), scale=2)
                paste(layer, l, (W - l.width) // 2, 128)
                typewriter(layer, "PATIENT...", t0 + 1.2, t, y=150)
            if t > coupe + .9:
                for i, s in enumerate(("SCP-017 : SAM SWICEGOOD", "(CITYTOAST)", "SCP WIKI - CC BY-SA 3.0")):
                    q = text_img(s, (150, 144, 160)); paste(layer, q, (W - q.width) // 2, 270 + 12 * i)
            return new(W, H, rgba(NOIR)), None, layer, {'vignette': .4}
        if t < a:                                                     # la lumière est revenue ; il reste quatre marques au sol
            im = atelier(t, TOUT, pose='plat', echelle=False, tete=.3)
            d_ = DR(im)
            for x, y in ((36, 226), (56, 226), (40, 220), (53, 220)):
                d_.rectangle([x, y, x + 2, y], fill=rgba((60, 62, 80)))
            if t < .45:
                noircir(im, t, 10 + 300 * ease(t / .45), 46, 192)
            once('li', 'switch', t=.02); once('lj', 'buzz', t=.1); once('lk', 'boop', t=.7)
            return im, (1.26 - .10 * ease(t / a), 70, 190), layer, {'vignette': .35, 'grade': 'froid'}
        if t < b:                                                     # bien sage
            tt = t - a
            im = vue_cage(PRES, t, tete=1.0 * math.sin(cran(t, 6) * 2.2), assis=.0, bras=(0, .55 + .25 * math.sin(cran(t, 8) * 7) if tt > 1.2 else 0), balance=math.sin(t * 1.8) * 1.5)
            for i in range(4):
                once(('sg', i), 'boop' if i % 2 else 'hop', t=a + .3 + i * .42)
            return im, (1 + .10 * ease(tt / (b - a)), 90, 190), layer, {'vignette': .35, 'grade': 'froid'}
        pose_x = 294
        petite = clamp((t - c - .9) / .9)

        def sombre(im, x, camx, k, marche):
            s, _ = doctor(phase=(x / 26) % 1 if marche else None, prop='bag')
            lx = 60 + round((x + 18 - 60) / 118) * 118                 # le lampadaire le plus proche
            ombre_rase(im, s, x + 18 - camx, 262, clamp((x + 18 - lx) / 46, -1.3, 1.3), .92, (6, 4, 16), 235)
            if k > 0:                                                 # la petite ombre, à côté de la sienne : personne ne la projette
                gx = x + 18 - camx + 31
                f = corps(40, 78, 50, tete=lerp(.8, -.8, pas((k - .5) / .3)), bras=(.55 * pas((k - .8) / .2), 0), X=XX[:80, :80], Y=YY[:80, :80])
                ombre_rase(im, f > 0, gx, 262, clamp((x + 18 - lx) / 46, -1.3, 1.3), .92 * ease(k * 1.6) + .01, (6, 4, 16), 235)
        if t < c:                                                     # la rue, la nuit ; son ombre tourne à chaque lampadaire
            tt = t - b
            x = lerp(pose_x - 74, pose_x, min(1, tt / (c - b)))
            camx = x - 74
            s, _ = doctor(phase=(x / 26) % 1, prop='bag', rim=(SODIUM, 'haut'))
            im = rue(t, camx, [(s, x, 262)], ombres=[lambda q: sombre(q, x, camx, 0, True)])
            once('ru', 'whisper', t=b + .1); once('rv', 'drip', t=b + 1.0)
            return im, (1 + .08 * ease(tt / 2), 92, 216), layer, {'vignette': .45}
        if t < d:                                                     # une ombre. deux ombres.
            tt = t - c
            camx = pose_x - 74
            s, _ = doctor(prop='bag', rim=(SODIUM, 'haut'), blink=auto_blink(t, 2.1))
            im = rue(t, camx, [(s, pose_x, 262)], ombres=[lambda q: sombre(q, pose_x, camx, petite, False)])
            once('c1', 'boop', t=c + .35); once('c2', 'boop', t=c + .8); once('c3', 'hit', t=c + 1.35); once('c4', 'whisper', t=c + .9)
            z = ease((tt - .2) / 1.2)
            return im, (1.08 + .85 * z, lerp(92, 112, z), lerp(216, 284, z)), layer, {'vignette': .45, 'tension': .5 * petite}
        if t < e:                                                     # ne bouge plus
            tt = t - d
            im = rue(t, pose_x - 74)
            im, cam = reaction(im, tt, 'calme', 'peur', t0=.10, light=dict(lumiere=(.1, .9, .45), ambiance=.20, force=.80, teinte=((.40, .36, .62), (1.05, .84, .62)), contre=(((-.85, .4, -.35), SODIUM, .8),)), yaw0=.62, yaw=.5, look=(.16, -.42), shot='gros')
            once('co1', 'thud', t=d + .5); once('co2', 'thud', t=d + .72)
            return im, cam, layer, {'vignette': .45, 'tension': .35}
        tt = t - e                                                    # les lampadaires s'éteignent un à un ; la petite ombre lui tient la main
        noirs = (e + .5, e + 1.05, coupe - .55)
        camx = pose_x - 74
        n = sum(t > q for q in noirs)

        def feux(i):
            if i == 2:
                return 0.0 if t > noirs[2] else (.45 if int(t * 13) % 5 == 0 and t > noirs[1] else 1.0)
            return 0.0 if (i > 2 and n >= 1) or (i < 2 and n >= 2) else 1.0
        s, _ = doctor(prop='bag', rim=(SODIUM, 'haut') if n < 3 else None, blink=auto_blink(t, 1.7), mouth='open' if tt > .6 else 'neutral')
        im = rue(t, camx, [(s, pose_x, 262)], feux, [lambda q: sombre(q, pose_x, camx, 1.0, False)] if n < 3 else ())
        for i, q in enumerate(noirs):
            once(('nx', i), 'switch', t=q); once(('ny', i), 'thud', t=q + .02)
        once('nz', 'buzz', t=noirs[1] + .3); once('nw', 'whisper', t=noirs[2] - .8); once('br', 'breath', t=e + .2)
        if n >= 3:
            eclairer(im, [], (.30, .30, .36))
        return im, (1.22 + .25 * ease(tt / (coupe - e)), 104, 252), layer, {'vignette': .5, 'tension': .2 + .2 * n}


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("black", 0.7), ("wipe", 0.5), ("cross", 0.5), ("flash", 0.3), ("door", 0.7), ("black", 0.5)]

SOUND = {
    "surface": ["stone", "tile", "tile", "tile", "tile", "tile", "stone"],
    "ambience": ["wind", "hum", "hum", "hum", "hum", "muffled", "wind"],
    "music": [(0, 0.0, "dark"), (0, ("ce soir", -.1, 4.9), "curious"), (1, ("pas de visage", -.1, 5.6), "dark"), (2, 0.0, "curious"), (3, ("son ombre", -.1, 2.5), "silence"), (3, ("elle bondit", 0, 4.7), "dark"),
              (4, 0.2, "curious"), (5, 0.0, "dark"), (5, ("tout s'éteint", .05, 2.9), "silence"), (5, ("une seule lampe", .4, 4.4), "dark"), (5, ("l'escabeau", -.1, 10.4), "silence"),
              (6, 0.1, "box"), (6, ("compte les ombres", -.1, 6.0), "dark"), (6, ("de la lumière", 1.0, 12.8), "cut")],
    "root": 1,
    # une mélodie et son ombre : chaque phrase appelle, puis la même revient plus bas, en retard, et finit un demi-ton à côté
    "theme": {"univers": "abysses", "bpm": 66,
              "motif": [(0, 81), (1, 77), (1.5, 76), (2.5, 74), (4, 69), (5, 65), (5.5, 64), (6.5, 63), (8, 79), (9, 75), (9.5, 74), (10.5, 70), (12, 74), (13.5, 69), (15, 68),
                        (16, 81), (17, 77), (17.5, 76), (18.5, 74), (20, 70), (21, 65), (22.5, 62), (24, 79), (25, 82), (26.5, 75), (28, 73), (29.5, 76), (31, 80)]},
}

META = {
    "title": "Dr Pixel - Épisode 33 : Compte les ombres (SCP-017)",
    "file": "DrPixel-EP033-SCP-017.mp4",
    "rev": 2, "reprise": "dp-033",                       # image de la scène 3 refaite, même bande-son
    "voice": "Charon",
    "tiktok_title": "Ne laisse jamais ton ombre toucher SCP-017",
    "caption": ("Si ton ombre la touche, tu disparais. Le docteur Pixel devait juste changer une ampoule... 💡 "
                "Et toi, tu as compté tes ombres ce soir ? "
                "#scp #scpfoundation #scp017 #pixelart #animation "
                "· SCP-017 par Sam Swicegood (CityToast), scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Regarde ton ombre. Si elle touche cette chose, tu disparais. Ce soir, le docteur Pixel lui rend visite."},
    {"text": "Voici SCP-017. 80 centimètres, une silhouette d'enfant. Pas de visage, un voile de fumée. Dessous, on n'a jamais rien trouvé.",
     "say": "Voici S.C.P. zéro un sept. Quatre-vingts centimètres, une silhouette d'enfant. Pas de visage, un voile de fumée. Dessous, on n'a jamais rien trouvé."},
    {"text": "Sa cage pend au milieu d'une pièce vide. Aux murs, au plafond, au sol, des projecteurs. Jamais une ombre ne doit la toucher."},
    {"text": "Un papillon passe devant une lampe. Son ombre glisse sur la cage. Elle bondit. Elle l'enveloppe. Puis elle reprend sa taille. Du papillon, il ne reste rien."},
    {"text": "Et là, une lampe grille. Pour la changer, combinaison réfléchissante, une seule consigne. Ne passe jamais devant un projecteur. Devine qui s'y colle."},
    {"text": "Le docteur dévisse l'ampoule. Soudain, tout s'éteint. Une seule lampe se rallume. Juste derrière lui. Son ombre file vers la cage. Il plonge. L'escabeau, non."},
    {"text": "Plus d'escabeau. Elle, bien sage, a repris sa place. Ce soir, sous un lampadaire, compte les ombres. S'il y en a une de trop, ne bouge plus. Abonne-toi, tant qu'il reste de la lumière."},
]
