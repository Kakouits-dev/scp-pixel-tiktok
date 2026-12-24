"""Décors : matières en relief, sols en perspective, reflets, lumière de la pièce, brume. Tout reste en pixel art 180x320.

La recette d'un beau décor, dans l'ordre :
  1. un mur       fond = matiere('beton', W, 250, (120, 128, 134), seed=3)            (à garder en mémoire : __init__ de la scène)
  2. un sol       fond.alpha_composite(sol('carrelage', 70, (104, 112, 118)), (0, 250))
  3. la vie       salir(fond, (120, 66, 40), ...) ; fissures(fond, ...) ; objets dessinés par-dessus
  4. à chaque image : personnages, puis reflet(img, 250), eclairer(img, lampes, ambiance), brume(img, t, ...)
eclairer() fait tout le caractère d'une scène : ambiance sombre et froide + une ou deux lampes = horreur immédiate.
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from lib import W, H, BAYER
from sculpt import rampe

F = np.float32


# ============================================================ outils
@lru_cache(maxsize=96)
def bruit(w, h, maille=16, seed=0, octaves=3, etire=1.0):
    """Bruit doux 0..1 (h, w). etire > 1 : allongé en largeur (veines, métal brossé) ; < 1 : en hauteur (coulures, bois debout)."""
    r = np.random.RandomState(seed)
    out, amp, tot = np.zeros((h, w), F), 1.0, 0.0
    for o in range(octaves):
        mx, my = max(1.0, maille * etire / 2 ** o), max(1.0, maille / 2 ** o)
        g = r.rand(int(h / my) + 3, int(w / mx) + 3).astype(F)
        y, x = np.arange(h) / my, np.arange(w) / mx
        i, j = y.astype(int), x.astype(int)
        ky, kx = (y - i).astype(F)[:, None], (x - j).astype(F)[None]
        ky, kx = ky * ky * (3 - 2 * ky), kx * kx * (3 - 2 * kx)
        a = g[i][:, j] * (1 - kx) + g[i][:, j + 1] * kx
        b = g[i + 1][:, j] * (1 - kx) + g[i + 1][:, j + 1] * kx
        out += (a * (1 - ky) + b * ky) * amp
        tot += amp; amp *= .5
    out /= tot
    return np.clip((out - .5) * 1.5 + .5, 0, 1)


def _trame(h, w):
    return BAYER[np.arange(h) % 4][:, np.arange(w) % 4].astype(F)


def en_couleurs(v, base, n=8, trame=.75, eclat=.35, sombre=(20, 16, 38), clair=(255, 246, 226)):
    """Carte de valeurs 0..1 -> image RGBA dans une palette courte autour de `base` ((r, v, b), ou image (h, w, 3))."""
    h, w = v.shape
    q = np.clip(np.floor(v * n + (_trame(h, w) - .5) * trame), 0, n - 1).astype(int)
    out = np.full((h, w, 4), 255, np.uint8)
    if np.ndim(base) == 1:
        out[:, :, :3] = np.array(rampe(tuple(base), n, sombre, clair, eclat), np.uint8)[q]
    else:
        k = ((q + .5) / n)[:, :, None]
        b = np.asarray(base, F)
        out[:, :, :3] = np.clip(np.where(k < .6, np.array(sombre, F) * (1 - k / .6) + b * (k / .6), b + (np.array(clair, F) - b) * ((k - .6) / .4) * eclat), 0, 255)
    return Image.fromarray(out)


def relief(z, force=1.0, lum=(-.55, -.75)):
    """Lumière rasante sur une carte de hauteurs : rend une valeur centrée sur 0 (à ajouter à une valeur de base)."""
    gy, gx = np.gradient(z)
    return np.clip((gx * lum[0] + gy * lum[1]) * -force, -.5, .5)


# ============================================================ matières
def _briques(w, h, bw, bh, seed, decal=.5, joint=1, irreg=0.0):
    """Pour un appareil de blocs : numéro du bloc, distance au joint (pixels) et position dans le bloc."""
    r = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    ligne = yy // bh
    n = h // bh + 2
    dec = (np.arange(n) % 2) * bw * decal + (r.rand(n) * bw * irreg)
    u = xx + dec[ligne]
    col = np.floor(u / bw).astype(int)
    if irreg:                                     # largeurs de pierres variables
        lim = r.rand(n, w // bw + 4) * bw * .55 * irreg
        c0 = col.copy(); dansu = u - c0 * bw
        col = np.where(dansu < lim[ligne, np.clip(c0, 0, lim.shape[1] - 1)], c0 - 1, c0)
        g = np.where(col == c0, u - (c0 * bw + lim[ligne, np.clip(c0, 0, lim.shape[1] - 1)]), u - ((c0 - 1) * bw + lim[ligne, np.clip(c0 - 1, 0, lim.shape[1] - 1)]))
        d = np.where(col == c0, (c0 + 1) * bw + lim[ligne, np.clip(c0 + 1, 0, lim.shape[1] - 1)] - u, c0 * bw + lim[ligne, np.clip(c0, 0, lim.shape[1] - 1)] - u)
    else:
        g = u - col * bw; d = bw - g
    haut = yy - ligne * bh; bas = bh - haut
    bord = np.minimum(np.minimum(g, d - 1), np.minimum(haut, bas - 1))
    ident = (ligne * 7919 + col * 104729) % 9973
    return ident, bord - joint + 1, haut / bh


def matiere(genre, w, h, base, seed=0, contraste=1.0, n=8, taille=None, eclat=.35):
    """Un pan de matière (RGBA w x h). genre : 'beton', 'metal', 'brique', 'pierre', 'bois', 'planches', 'carrelage', 'terre',
    'platre', 'papier'. base = couleur moyenne ; taille = taille du motif."""
    r = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    gros, fin = bruit(w, h, 46, seed + 1, 3), bruit(w, h, 3, seed + 2, 1)
    v = np.full((h, w), .56, F) + (gros - .5) * .22
    if genre == 'beton':
        p = taille or 46
        jx, jy = (xx + 11) % p, (yy + 7) % int(p * 1.35)
        joint = (jx < 1) | (jy < 1)
        trou = (np.hypot(jx - 6, jy - 6) < 1.6) | (np.hypot(jx - p + 5, jy - 6) < 1.6)
        v += (fin - .5) * .13 + np.where(joint, -.24, 0) + np.where((jx == 1) | (jy == 1), .10, 0) + np.where(trou, -.26, 0)
        v += -.16 * np.clip(bruit(w, h, 26, seed + 5, 3, .35) - .60, 0, 1) * 2.4                       # coulures
    elif genre == 'metal':
        p = taille or 34
        jx = (xx + 5) % p
        v += (bruit(w, h, 3, seed + 3, 2, 9.0) - .5) * .16
        v += np.where(jx < 1, -.30, 0) + np.where(jx == 1, .20, 0) + np.where(jx == p - 1, -.12, 0) + (.5 - jx / p) * .12
        riv = (np.abs(jx - 4) <= 1) & (np.abs((yy + 9) % 22 - 4) <= 1)
        v += np.where(riv, .16, 0) + np.where((np.abs(jx - 5) <= 1) & (np.abs((yy + 9) % 22 - 6) < 1), -.16, 0)
    elif genre in ('brique', 'pierre', 'carrelage'):
        bw, bh, irr = {'brique': (13, 6, 0.0), 'pierre': (24, 14, 1.0), 'carrelage': (12, 12, 0.0)}[genre]
        if taille:
            bw, bh = int(taille * bw / bh), int(taille)
        ident, bord, hh = _briques(w, h, bw, bh, seed, 0.0 if genre == 'carrelage' else .5, 1, irr)
        ton = (r.rand(9973)[ident] - .5).astype(F)
        z = np.clip(bord, 0, 3 if genre == 'pierre' else 1.4)
        if genre == 'pierre':
            z = gaussian_filter(z + (bruit(w, h, 7, seed + 4, 2) - .5) * 2.4, .6)
        v += ton * (.26 if genre == 'pierre' else .20) + relief(z, .20 if genre == 'pierre' else .13) + (fin - .5) * (.12 if genre != 'carrelage' else .03)
        if genre == 'carrelage':
            v += np.where((bord > 1) & (hh < .34) & (((xx + yy) % bw) < 2), .16, 0)                   # reflet vitrifié
        v = np.where(bord <= 0, .20 + (fin - .5) * .08, v)
    elif genre in ('bois', 'planches'):
        p = taille or 14
        a, b = (xx, yy) if genre == 'planches' else (yy, xx)               # planches : verticales ; bois : horizontales
        pl = (a // p).astype(int); jp = a % p
        ton = (r.rand(400)[pl % 400] - .5).astype(F)
        ve = bruit(w, h, 5, seed + 3, 2, .10 if genre == 'planches' else 10.0)
        v += ton * .22 + (ve - .5) * .30 + np.where(jp < 1, -.34, 0) + np.where(jp == 1, .10, 0)
        for _ in range(max(1, w * h // 5200)):                             # nœuds
            kx, ky = r.randint(0, w), r.randint(0, h)
            q = np.hypot((xx - kx) / (1.6 if genre == 'planches' else 3.0), (yy - ky) / (3.0 if genre == 'planches' else 1.6))
            v += np.where(q < 1.6, -.22, np.where(q < 2.6, .06, 0))
    elif genre == 'terre':
        v += (fin - .5) * .30 + (bruit(w, h, 9, seed + 3, 2, 1.8) - .5) * .34
        g = r.rand(h, w) > .988
        v = np.where(g, .86, np.where(np.roll(g, 1, 0), .24, v))
    elif genre == 'platre':
        v += (fin - .5) * .07 + (bruit(w, h, 14, seed + 3, 2) - .5) * .12
    elif genre == 'papier':
        p = taille or 14
        v += np.where((xx // p).astype(int) % 2 == 0, .07, -.05) + (fin - .5) * .05
        mx, my = (xx % p) - p / 2, ((yy + (xx // p) % 2 * p) % (2 * p)) - p
        v += np.where(np.abs(mx) + np.abs(my) < 3, .15, 0) + np.where(np.abs(np.abs(mx) + np.abs(my) - 5) < .8, -.10, 0)
        v += -.20 * np.clip(bruit(w, h, 34, seed + 5, 3) - .62, 0, 1) * 2.6
    v = .56 + (v - .56) * contraste
    return en_couleurs(np.clip(v, 0, .999), base, n, eclat=eclat)


@lru_cache(maxsize=24)
def _dalle(genre, base, seed, contraste, n, taille, eclat):
    return np.asarray(matiere(genre, 512, 512, base, seed, contraste, n, taille, eclat))


def sol(genre, h, base, seed=0, w=W, fuite=None, recul=1.0, contraste=1.0, n=8, taille=None, eclat=.35, dx=0.0):
    """Sol vu en perspective (RGBA w x h), à coller sous le mur. fuite = x du point de fuite ; recul = finesse du motif au loin ;
    dx = décalage de la caméra en pixels (travelling : le sol défile plus vite près de nous, comme en vrai)."""
    t = _dalle(genre, tuple(base), seed, contraste, n, taille, eclat)
    fx = w / 2 if fuite is None else fuite
    y = np.arange(h, dtype=F) + 1.0
    d = 46.0 / (y + 15.0)                                                  # distance de chaque ligne
    xx = np.arange(w, dtype=F)
    u = np.floor((xx[None] - fx) * d[:, None] * 1.15 * recul + 256 + dx * d[0] * 1.15 * recul).astype(int) % 1024
    u = np.where(u >= 512, 1023 - u, u)                                    # motif en miroir : pas de raccord visible
    v = (d * 205 * recul).astype(int) % 512
    o = t[v[:, None], u].copy()
    k = np.clip(.62 + .42 * (y / h) ** .7, 0, 1.05)[:, None, None]             # plus sombre au pied du mur
    a = o[:, :, :3] * k
    a = np.floor(a / 6 + (_trame(h, w)[:, :, None] - .5)) * 6
    o[:, :, :3] = np.clip(a, 0, 255)
    return Image.fromarray(o)


# ============================================================ usure
def salir(img, col, seuil=.60, seed=0, maille=22, zone=None, force=.8, etire=1.0, bord=True):
    """Taches (rouille, mousse, humidité, suie...) : là où un bruit dépasse `seuil`, avec un bord plus sombre.
    seuil peut être une fonction de x (fractions 0..1 de la zone) : lambda u: .8 - .35 * u = de plus en plus sale vers la droite."""
    x0, y0, x1, y1 = zone or (0, 0, img.width, img.height)
    w, h = x1 - x0, y1 - y0
    b = bruit(w, h, maille, seed, 4, etire)
    s = b + (_trame(h, w) - .5) * .05
    if callable(seuil):
        seuil = np.array([seuil(u) for u in np.linspace(0, 1, w)], F)[None]
    k = np.clip((s - seuil) / .06, 0, 1) * force
    a = np.array(img)
    z = a[y0:y1, x0:x1, :3].astype(F)
    lum = z.mean(2, keepdims=True) / 128.0
    c = np.array(col, F) * np.clip(lum, .45, 1.5) * (.82 + .36 * bruit(w, h, 4, seed + 9, 2)[:, :, None])
    z = z * (1 - k[:, :, None]) + c * k[:, :, None]
    if bord:
        z *= np.where((s > seuil - .025) & (s <= seuil + .01), .80, 1.0)[:, :, None]
    a[y0:y1, x0:x1, :3] = np.clip(z, 0, 255)
    img.paste(Image.fromarray(a))
    return img


def fissures(img, n=3, seed=0, zone=None, long=46, col=(20, 18, 30), clair=.16):
    """Lézardes ramifiées, avec un trait de lumière sur leur bord."""
    x0, y0, x1, y1 = zone or (0, 0, img.width, img.height)
    r = np.random.RandomState(seed)
    a = np.array(img)

    def trace(x, y, ang, lg):
        for i in range(int(lg)):
            ang += r.uniform(-.55, .55)
            x += math.cos(ang); y += math.sin(ang)
            xi, yi = int(x), int(y)
            if not (x0 <= xi < x1 - 1 and y0 <= yi < y1 - 1):
                return
            a[yi, xi, :3] = (a[yi, xi, :3] * .25 + np.array(col) * .75).astype(np.uint8)
            q = a[yi, xi + 1, :3].astype(F); a[yi, xi + 1, :3] = np.clip(q + (255 - q) * clair, 0, 255)
            if r.rand() < .06 and lg - i > 8:
                trace(x, y, ang + r.choice([-1, 1]) * r.uniform(.6, 1.2), (lg - i) * .55)
    for _ in range(n):
        trace(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0, math.tau), long * r.uniform(.6, 1.2))
    img.paste(Image.fromarray(a))
    return img


def ombrer(img, zone, cote='haut', force=.55, long=26):
    """Ombre douce le long d'un bord (sous un plafond, au pied d'un mur, dans un angle) : donne du volume à la pièce."""
    x0, y0, x1, y1 = zone
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(F)
    d = {'haut': yy - y0, 'bas': y1 - 1 - yy, 'gauche': xx - x0, 'droite': x1 - 1 - xx}[cote]
    k = np.clip(1 - d / long, 0, 1) ** 1.6 * force
    a = np.array(img)
    q = np.floor(k * 12 + _trame(y1 - y0, x1 - x0)) / 12
    a[y0:y1, x0:x1, :3] = (a[y0:y1, x0:x1, :3] * (1 - np.clip(q, 0, 1))[:, :, None]).astype(np.uint8)
    img.paste(Image.fromarray(a))
    return img


# ============================================================ lumière et atmosphère (à chaque image)
def eclairer(img, lampes=(), ambiance=(.34, .38, .52), paliers=16):
    """La pièce plongée dans le noir, puis rallumée par ses lampes. Agit sur img directement (personnages compris).

    ambiance = lumière de fond (r, v, b) : (.18, .22, .36) nuit d'horreur, (.55, .58, .62) pièce claire.
    lampes   = [(x, y, rayon, (r, v, b), force), ...] ; force 0.5 à 1.6 (la faire varier = néon qui faiblit) ;
               6e valeur facultative : aplatissement vertical (0.4 = flaque de lumière au sol)."""
    a = np.array(img)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    L = np.zeros((h, w, 3), F) + np.array(ambiance, F)
    for la in lampes:
        x, y, r, c, f = la[:5]
        ap = la[5] if len(la) > 5 else 1.0
        if f <= 0:
            continue
        d = np.hypot(xx - x, (yy - y) / ap) / r
        k = np.clip(1 - d, 0, 1) ** 2 * .55 + np.clip(1 - d * d * .82, 0, 1) ** 3 * .75
        L += (k * f)[:, :, None] * (np.array(c, F) / 255.0)
    L = np.floor(L * paliers + _trame(h, w)[:, :, None]) / paliers
    q = a[:, :, :3] / 255.0
    q = q * L
    q = np.where(q > .82, .82 + (q - .82) * .35, q)                             # épaule douce : rien ne brûle
    a[:, :, :3] = np.clip(q * 255, 0, 255)
    img.paste(Image.fromarray(a))
    return img


def reflet(img, y0, force=.38, flou=1.2, t=None, rugueux=.6, y1=None):
    """Sol poli ou mouillé : ce qui est au-dessus de y0 s'y reflète (les lumières surtout). t = petites ondes (sol inondé)."""
    a = np.array(img)
    h, w = a.shape[:2]
    y1 = min(h, y1 or h)
    n = min(y1 - y0, y0)
    if n <= 0:
        return img
    haut = a[y0 - n:y0][::-1, :, :3].astype(F) / 255.0
    haut = gaussian_filter(haut, (flou * 1.8, flou * .6, 0))
    if t is not None:
        dx = (np.sin(np.arange(n) * .55 + t * 3.0) * np.linspace(.4, 2.6, n)).round().astype(int)
        haut = np.stack([np.roll(haut[i], dx[i], 0) for i in range(n)])
    k = force * np.clip(1 - np.arange(n) / (n * 1.05), 0, 1)[:, None, None] ** .8
    if rugueux:
        k = k * (1 - rugueux * .7 + rugueux * 1.4 * bruit(w, n, 7, 77, 2, 3.0)[:, :, None])
    s = a[y0:y0 + n, :, :3] / 255.0
    s = s + haut * k * (1.15 - s)
    a[y0:y0 + n, :, :3] = np.clip(s * 255, 0, 255)
    img.paste(Image.fromarray(a))
    return img


def brume(img, t, y0=150, y1=H, col=(170, 190, 210), force=.35, vitesse=6.0, maille=44, seed=4):
    """Nappes de brume qui dérivent entre y0 et y1 (plus denses au milieu)."""
    w, h = img.width, y1 - y0
    g1, g2 = bruit(w * 2, h, maille, seed, 3, 2.6), bruit(w * 2, h, maille * .6, seed + 1, 3, 2.2)
    o1, o2 = int(t * vitesse) % w, int(w - t * vitesse * .6) % w
    b = g1[:, o1:o1 + w] * .6 + g2[:, o2:o2 + w] * .4
    y = np.arange(h) / max(1, h - 1)
    k = np.clip((b - .38) * 2.0, 0, 1) * np.sin(np.clip(y, 0, 1) * math.pi)[:, None] ** .7 * force
    lay = np.zeros((h, w, 4), np.uint8)
    lay[:, :, :3] = np.array(col, np.uint8)
    lay[:, :, 3] = np.clip(np.floor(k * 14 + _trame(h, w)) / 14, 0, 1) * 255
    img.alpha_composite(Image.fromarray(lay), (0, y0))
    return img
