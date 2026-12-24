"""Mini-sculpteur : des volumes simples (champs de distance) rendus DIRECTEMENT en pixel art, à la taille du jeu.

On décrit une forme par une fonction formes(x, y, z) qui rend [(distance, matière), ...] à partir des briques
ci-dessous ; le moteur calcule pour chaque pixel la matière visible, l'ombre et la lumière, puis choisit un ton dans une
palette courte (5 ou 6 couleurs par matière), avec une trame discrète et des traits là où une forme passe devant une autre.
Le visage du docteur (face.py) est fait avec, et un épisode peut s'en servir pour son SCP : voir sculpture().

Repère : x vers la droite, y vers le HAUT, z vers nous."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from lib import outline

F = np.float32
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - .47


# ============================================================ briques
def fondre(a, b, k):
    """Réunit deux formes avec un raccord doux d'épaisseur k (np.minimum = raccord net)."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def creuser(a, b, k):
    """Garde a seulement là où b < 0 ; creuser(a, -b, k) enlève b de a."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k * 0.25


def boule(x, y, z, c, r):
    return np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - r


def oeuf(x, y, z, c, r):
    a, b, d = (x - c[0]) / r[0], (y - c[1]) / r[1], (z - c[2]) / r[2]
    k0 = np.sqrt(a * a + b * b + d * d)
    k1 = np.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2 + (d / r[2]) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-5)


def tige(x, y, z, a, b, ra, rb=None):
    """Bâton à bouts ronds de a à b, de rayon ra puis rb."""
    rb = ra if rb is None else rb
    bx, by, bz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    px, py, pz = x - a[0], y - a[1], z - a[2]
    h = np.clip((px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz), 0, 1)
    return np.sqrt((px - bx * h) ** 2 + (py - by * h) ** 2 + (pz - bz * h) ** 2) - (ra + (rb - ra) * h)


def bloc(x, y, z, c, r, arrondi=.02):
    """Pavé centré en c, de demi-côtés r."""
    qx, qy, qz = np.abs(x - c[0]) - r[0] + arrondi, np.abs(y - c[1]) - r[1] + arrondi, np.abs(z - c[2]) - r[2] + arrondi
    return (np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
            + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - arrondi)


def facettes(x, y, z, c, plans):
    """Bloc taillé : intersection de plans [((nx, ny, nz), distance au centre c), ...]. Idéal pour la pierre."""
    d = None
    for n, h in plans:
        m = math.sqrt(sum(v * v for v in n))
        p = ((x - c[0]) * n[0] + (y - c[1]) * n[1] + (z - c[2]) * n[2]) / m - h
        d = p if d is None else np.maximum(d, p)
    return d


def tourner(x, y, z, c=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0):
    """Coordonnées dans le repère d'une pièce tournée autour de c (à passer ensuite aux briques)."""
    R = rotation(yaw, pitch, roll)
    a, b, d = x - c[0], y - c[1], z - c[2]
    return (R[0, 0] * a + R[1, 0] * b + R[2, 0] * d + c[0], R[0, 1] * a + R[1, 1] * b + R[2, 1] * d + c[1],
            R[0, 2] * a + R[1, 2] * b + R[2, 2] * d + c[2])


def rotation(yaw, pitch, roll):
    """yaw > 0 : tourne vers la droite de l'image ; pitch > 0 : lève la tête ; roll : penche."""
    cy, sy = math.cos(yaw), math.sin(yaw); cp, sp = math.cos(pitch), math.sin(pitch); cr, sr = math.cos(roll), math.sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rx = np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]])
    Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return (Rz @ Ry @ Rx).astype(F)


def rampe(base, n=5, sombre=(26, 18, 44), clair=(255, 246, 226), eclat=.32):
    """Palette de n tons autour d'une couleur : ombres tirant vers le violet, lumières vers le chaud (eclat = brillance)."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        if t < .62:
            k = (t / .62) ** .9; out.append(tuple(int(sombre[c] * (1 - k) * .9 + base[c] * (k * .92 + .08 * (1 - k))) for c in range(3)))
        else:
            k = (t - .62) / .38 * eclat; out.append(tuple(int(base[c] * (1 - k) + clair[c] * k) for c in range(3)))
    return out


# ============================================================ moteur
_MEMO = {}


def _garde(cle, f, maxi=180):
    if cle not in _MEMO:
        if len(_MEMO) >= maxi:
            for k in list(_MEMO)[:maxi // 3]:
                del _MEMO[k]
        _MEMO[cle] = f()
    return _MEMO[cle]


@lru_cache(maxsize=24)
def _rayons(scale, w, h, ox, oy, recul, avant):
    px, py = np.meshgrid(np.arange(w), np.arange(h))
    X = ((px + .5 - ox) / scale).astype(F).ravel(); Y = ((oy - py - .5) / scale).astype(F).ravel()
    d = np.stack([X, Y, np.full_like(X, -recul)]); d /= np.linalg.norm(d, axis=0)
    return np.stack([np.zeros_like(X), np.zeros_like(X), np.full_like(X, recul)]) + d * ((recul - avant) / -d[2]), d


def sonder(cle, formes, scale, w, h, ox, oy, recul=9.0, avant=1.9, fond=2.7, prudence=.75, pas=80):
    """Envoie un rayon par pixel. Rend pour ceux qui touchent : I (indices), mat, N (orientation), P (position),
    creux (ombre des recoins), et pour tous : prof (profondeur), o et d (rayons). `cle` identifie la forme et sa pose."""
    def calcul():
        o, d = _rayons(scale, w, h, ox, oy, recul, avant)
        n = w * h
        t = np.zeros(n, F); touche = np.zeros(n, bool); act = np.arange(n)
        loin = (avant + fond) / np.abs(d[2]).min()
        dist = lambda p, ombre=False: np.minimum.reduce([q[0] for q in formes(p[0], p[1], p[2], ombre)])
        for _ in range(pas):
            dd = dist(o[:, act] + d[:, act] * t[act])
            fini = dd < .125 / scale + .0003
            touche[act[fini]] = True
            t[act] += np.where(fini, 0, dd * prudence)
            act = act[~fini & (t[act] < loin)]
            if not len(act):
                break
        I = np.nonzero(touche)[0]
        P = o[:, I] + d[:, I] * t[I]
        A = formes(P[0], P[1], P[2], False)
        k = np.stack([p[0] for p in A]).argmin(0)
        mat = np.take_along_axis(np.stack([np.broadcast_to(np.asarray(p[1]), k.shape) for p in A]), k[None], 0)[0].astype(np.uint8)
        N = np.zeros((3, len(I)), F); e = .3 / scale
        for s in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)):
            s = np.array(s, F)[:, None]
            N += s * dist(P + s * e)
        N /= np.maximum(np.linalg.norm(N, axis=0), 1e-6)
        creux = np.ones(len(I), F)
        for ds, g in ((.10, .36), (.24, .30), (.45, .24)):
            creux -= np.maximum(ds - dist(P + N * ds), 0) / ds * g
        prof = np.full(n, 99., F); prof[I] = t[I]
        return dict(cle=cle, I=I, mat=mat, N=N, P=P, creux=np.clip(creux, 0, 1), prof=prof, o=o, d=d, dist=dist, w=w, h=h, scale=scale,
                    ox=ox, oy=oy, recul=recul)
    return _garde(('pose', cle, scale, w, h, ox, oy), calcul)


def eclairer(g, L, portee=2.6):
    """1 = le pixel voit la lumière venant de L, 0 = il est dans une ombre portée."""
    def calcul():
        D = np.array(L, F); D = D / np.linalg.norm(D)
        N, P = g['N'], g['P']
        face = (N * D[:, None]).sum(0) > 0.0
        res = face.astype(F); act = np.nonzero(face)[0]
        t = np.full(len(res), .05, F); Q = P + N * .03
        for _ in range(28):
            dd = g['dist'](Q[:, act] + D[:, None] * t[act], True)
            bloque = dd < .004
            res[act] = np.where(bloque, 0, np.minimum(res[act], np.clip(dd * 14 / t[act], 0, 1)))
            t[act] += np.maximum(dd, .03)
            act = act[~bloque & (t[act] < portee)]
            if not len(act):
                break
        return res
    return _garde(('ombre', g['cle'], g['scale'], g['w'], g['h'], g['ox'], g['oy'], tuple(L)), calcul)


def projeter(g, p):
    """Point de l'espace -> pixel (x, y) de l'image."""
    k = g['recul'] / (g['recul'] - p[2]) * g['scale']
    return g['ox'] + p[0] * k, g['oy'] - p[1] * k


def peindre(mat, v, prof, palettes, w, h, teinte=None, sans_trame=(), trame=.045, trait=.13):
    """Valeur de lumière -> ton de la palette de chaque matière, avec trame et traits. Rend (rgb, ton/ton max)."""
    n = w * h
    yy, xx = np.divmod(np.arange(n), w)
    v = v + BAYER[yy % 4, xx % 4] * trame * ~np.isin(mat, sans_trame)
    ton, nb = np.zeros(n, int), np.ones(n, int)
    for m, r in palettes.items():
        s = mat == m
        ton[s] = np.clip((v[s] * len(r)).astype(int), 0, len(r) - 1); nb[s] = len(r)
    if trait:
        P2, M2 = prof.reshape(h, w), mat.reshape(h, w)
        tr = np.zeros((h, w), bool)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            tr |= (np.roll(M2, (dy, dx), (0, 1)) > 0) & (M2 > 0) & (P2 - np.roll(P2, (dy, dx), (0, 1)) > trait)
        tr = tr.ravel(); ton[tr] = np.clip(ton[tr] - 2, 0, 1)
    rgb = np.zeros((n, 3), F)
    for m, r in palettes.items():
        s = mat == m
        if s.any():
            rgb[s] = np.array(r, F)[ton[s]]
    k = (ton / np.maximum(nb - 1, 1))[:, None]
    if teinte is not None:
        rgb *= np.array(teinte[0], F) * (1 - k) + np.array(teinte[1], F) * k
    return rgb


def liserer(rgb, g, N, creux, contre, plein):
    """Contre-jours : contre = [(direction, couleur, force), ...] pose un liseré en deux tons sur les bords éclairés."""
    n = len(rgb)
    for (dr, coul, kk) in contre:
        D = np.array(dr, F); D /= np.linalg.norm(D)
        rs = np.ones(n, F); rs[g['I']] = eclairer(g, tuple(dr))
        rv = np.clip((N * D[:, None]).sum(0), 0, 1) * (1 - np.clip(N[2], 0, 1)) ** 1.5 * (.3 + .7 * creux) * rs * 1.12
        for seuil, k in ((.30, .50 * kk), (.46, .95 * kk)):
            s = (rv > seuil) & plein
            rgb[s] = rgb[s] * (1 - k) + np.array(coul, F) * k


def sculpture(cle, formes, palettes, scale=30, w=180, h=320, ox=90, oy=160, lumiere=(.35, .45, .9), ambiance=.30, force=.80,
              teinte=None, contre=(), contour=(18, 14, 28), recul=14.0, avant=4.0, fond=4.0, trait=.13, trame=.045, portee=4.0, prudence=.75, grain=None):
    """Rend une forme en pixel art (RGBA w x h). Exemple :

        def formes(x, y, z, ombre):                       # ombre=True : ce qui projette une ombre
            corps = oeuf(x, y, z, (0, 0, 0), (1, 1.4, .8))
            return [(corps, 1), (boule(x, y, z, (0, .6, .7), .3), 2)]
        img = sculpture(('oeuf', pose), formes, {1: rampe((120, 140, 90)), 2: rampe((230, 60, 60))}, scale=40)

    `cle` doit changer dès que la forme ou la pose change (le résultat est gardé en mémoire). scale = pixels par unité,
    (ox, oy) = pixel du point (0, 0, 0). grain = {matière: force} (0.05 à 0.15) mouchette la pierre, la rouille... Garder les poses par paliers (4 à 8 par seconde) : plus rétro, et plus rapide."""
    g = sonder(cle, formes, scale, w, h, ox, oy, recul, avant, fond, prudence)
    n = w * h
    mat = np.zeros(n, int); mat[g['I']] = g['mat']
    N = np.zeros((3, n), F); N[:, g['I']] = g['N']
    creux = np.ones(n, F); creux[g['I']] = g['creux']
    vu = np.zeros(n, F); vu[g['I']] = eclairer(g, tuple(lumiere), portee)
    L = np.array(lumiere, F); L /= np.linalg.norm(L)
    v = ambiance * (.35 + .65 * creux) * (.8 + .2 * N[1]) + force * np.clip((N * L[:, None]).sum(0), 0, 1) * vu * (.55 + .45 * creux)
    if grain:
        def mouchetis(c, k):
            a, b, d = (np.floor(q / c).astype(np.int64) for q in g['P'])
            return ((a * 73856093 ^ b * 19349663 ^ d * 83492791) * 2654435761 % 4294967296 / 4294967296.0 - .5) * k
        c = max(.05, 1.15 / scale)
        bruit = mouchetis(c, 1.0) + mouchetis(c * 3.1, .8) + mouchetis(c * 9.0, .5)
        for m, k in grain.items():
            s = g['mat'] == m
            v[g['I'][s]] += bruit[s] * k
    rgb = peindre(mat, v, g['prof'], palettes, w, h, teinte, trame=trame, trait=trait)
    plein = mat > 0
    liserer(rgb, g, N, creux, contre, plein)
    out = np.zeros((n, 4), np.uint8)
    out[:, :3] = np.clip(rgb, 0, 255); out[plein, 3] = 255
    img = Image.fromarray(out.reshape(h, w, 4))
    return outline(img, tuple(contour) + (255,)) if contour else img
