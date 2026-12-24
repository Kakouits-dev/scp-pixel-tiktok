"""De l'image du jeu (180x320) à l'image de la vidéo (1080x1920) : c'est ici que se fait le « rendu ».

Le pixel art reste net, et tout ce qui est lumière devient doux et vit en haute définition par-dessus :
  étalonnage     contraste, couleurs, ombres froides et lumières chaudes (effets['grade'])
  lumière        les zones brillantes éclairent ce qui les entoure et font un halo (effets['bloom'])
  caméra         zooms et glissements lisses, au centième de pixel, sans fourmillement
  profondeur     tout pixel d'opacité FLOU (250) est « hors du point » : flou doux derrière un sujet net (voir fx.flouter)
  premier plan   effets['avant'] = calque RGBA natif (feuilles, barreaux, main...) rendu flou devant la scène
  objectif       vignettage, aberration chromatique quand la tension monte, choc (effets['choc']), bandes noires
Un épisode n'appelle jamais ce fichier : il renvoie (image, caméra, calque, effets) et fx.compose() fait le reste.
"""
from functools import lru_cache
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from lib import W, H, SCALE

F = np.float32
OW, OH = W * SCALE, H * SCALE
FLOU = 250                                          # opacité qui marque un pixel hors du point

_yy, _xx = np.mgrid[0:OH, 0:OW].astype(F)
_r = np.sqrt(((_xx - OW / 2) / (OW / 2)) ** 2 * .92 + ((_yy - OH / 2) / (OH / 2)) ** 2) / 1.386
VIGNETTE = (np.clip((_r - .30) / .70, 0, 1) ** 1.7)[:, :, None].astype(F)
LIGNES = np.where((_yy % SCALE) >= SCALE - 1, .945, 1.0).astype(F)[:, :, None]      # souvenir discret d'écran cathodique
GRAIN = np.random.RandomState(7).uniform(-1.1, 1.1, (OH, OW, 1)).astype(F)           # fixe : évite les paliers dans les dégradés
SOCLE = 6.0 + GRAIN                                                                   # ni noir pur...
GAIN = .958                                                                           # ... ni blanc pur
del _yy, _xx, _r


@lru_cache(maxsize=12)
def _objectif(vig):
    """Vignettage, lignes et gain réunis en une seule carte."""
    return ((1 - vig * VIGNETTE) * LIGNES * (255.0 * GAIN)).astype(F)

# ============================================================ étalonnage
# ombres / lumières : couleur vers laquelle tirent les zones sombres et claires ; contraste, saturation, gamma (<1 = plus clair)
GRADES = {
    'cinema':  dict(ombres=(.93, .985, 1.11), lumieres=(1.03, 1.0, .96), contraste=.30, saturation=1.14, gamma=.90),
    'froid':   dict(ombres=(.82, .96, 1.24), lumieres=(.96, 1.01, 1.06), contraste=.32, saturation=1.10, gamma=.90),
    'chaud':   dict(ombres=(1.02, .95, 1.04), lumieres=(1.05, 1.0, .91), contraste=.28, saturation=1.10, gamma=.88),
    'horreur': dict(ombres=(.86, 1.02, 1.06), lumieres=(1.02, 1.04, .90), contraste=.44, saturation=1.02, gamma=.94),
    'alerte':  dict(ombres=(1.10, .86, 1.00), lumieres=(1.12, .96, .90), contraste=.40, saturation=1.26, gamma=.92),
    'reve':    dict(ombres=(1.00, .96, 1.14), lumieres=(1.06, 1.02, .96), contraste=.16, saturation=1.14, gamma=.82),
    'brut':    dict(ombres=(1, 1, 1), lumieres=(1, 1, 1), contraste=0.0, saturation=1.0, gamma=1.0),
}


def etalonner(a, grade='cinema'):
    """a : image (h, w, 3) entre 0 et 1."""
    g = GRADES[grade] if isinstance(grade, str) else {**GRADES['cinema'], **grade}
    a = np.clip(a, 0, 1) ** g['gamma']
    y = (a @ np.array((.30, .59, .11), F))[..., None]
    a = y + (a - y) * g['saturation']
    k = g['contraste']
    a = np.clip(a, 0, 1)
    a = a + k * (a - .42) * a * (1 - a) * 2.6                          # courbe en S, noirs et blancs gardés
    o, l = np.array(g['ombres'], F), np.array(g['lumieres'], F)
    t = np.clip(y * 1.25, 0, 1)
    return np.clip(a * (o * (1 - t) + l * t), 0, 1.15)


# ============================================================ caméra : échantillonnage lisse
def _axe(n_out, n_in, debut, pas):
    """Pour chaque pixel de sortie : les deux pixels d'origine qu'il couvre et leur mélange (bords nets, sans escalier)."""
    c = debut + (np.arange(n_out, dtype=np.float64) + .5) * pas
    g, d = c - pas / 2, c + pas / 2
    i, j = np.floor(g + 1e-6).astype(int), np.floor(d - 1e-6).astype(int)
    k = np.where(j > i, (d - j) / pas, 0.0)
    return np.clip(i, 0, n_in - 1), np.clip(j, 0, n_in - 1), k.astype(F)


def net(a, z, x0, y0):
    """Agrandit a (h, w[, c]) vers OH x OW en gardant des pixels francs, vue de zoom z dont le coin est (x0, y0)."""
    h, w = a.shape[:2]
    c = a.ndim == 3
    i, j, k = _axe(OW, w, x0, w / (z * OW))
    b = a[:, i] + (a[:, j] - a[:, i]) * (k[None, :, None] if c else k[None, :])
    i, j, k = _axe(OH, h, y0, h / (z * OH))
    r = np.take(b, i, 0)
    m = np.nonzero(k)[0]
    kk = k[m][:, None, None] if c else k[m][:, None]
    r[m] += (b[j[m]] - r[m]) * kk
    return r


def _axe_doux(n_out, n_in, debut, pas):
    c = debut + (np.arange(n_out, dtype=np.float64) + .5) * pas - .5
    i = np.floor(c).astype(int)
    k = (c - i).astype(F)
    k = k * k * (3 - 2 * k)
    return np.clip(i, 0, n_in - 1), np.clip(i + 1, 0, n_in - 1), k


def doux(a, z, x0, y0, n=3):
    """Agrandit une image déjà floue (halo, arrière-plan) en dégradé continu ; calculée tous les n pixels."""
    h, w = a.shape[:2]
    c = a.ndim == 3
    i, j, k = _axe_doux(OW // n, w, x0, w * n / (z * OW))
    b = a[:, i] + (a[:, j] - a[:, i]) * (k[None, :, None] if c else k[None, :])
    i, j, k = _axe_doux(OH // n, h, y0, h * n / (z * OH))
    r = b[i] + (b[j] - b[i]) * (k[:, None, None] if c else k[:, None])
    return np.repeat(np.repeat(r, n, 0), n, 1)


# ============================================================ lumière
def _double(p):
    """Agrandit 2 fois une image douce (interpolation linéaire)."""
    q = np.concatenate([p, p[-1:]], 0); q = np.stack([q[:-1], (q[:-1] + q[1:]) * .5], 1).reshape(-1, *p.shape[1:])
    r = np.concatenate([q, q[:, -1:]], 1)
    return np.stack([r[:, :-1], (r[:, :-1] + r[:, 1:]) * .5], 2).reshape(q.shape[0], -1, q.shape[2])


def lumiere(a, force=1.0):
    """Trouve ce qui brille plus que son entourage. Rend (lumière qui déborde sur le décor, halo à ajouter)."""
    m = a.max(2)
    tour = gaussian_filter(m, 8, mode='nearest')                       # une grande surface claire (blouse, visage) ne brille pas
    s = np.clip((m - .60) / .34, 0, 1) * np.clip((m - tour * 1.25 - .05) / .36, 0, 1)
    src = a * s[:, :, None]
    g1 = gaussian_filter(src, (1.5, 1.5, 0), mode='nearest')
    g2 = gaussian_filter(src, (5.5, 5.5, 0), mode='nearest')
    p = g2[::4, ::4]                                                   # grand halo : calculé en petit, il est très doux
    p = gaussian_filter(p, (4.0, 4.0, 0), mode='nearest')
    g3 = _double(_double(p))[:a.shape[0], :a.shape[1]]
    return g3 * (2.6 * force), np.clip(g1 * .26 + g2 * .72 + g3 * .95, 0, .85) * force


# ============================================================ image finale
def compose(out):
    """Sortie d'une scène -> image finale 1920x1080x3 en flottants (0..255)."""
    if not isinstance(out, tuple):
        out = (out, None, None, {})
    img, cam, layer, fxd = (tuple(out) + (None, None, {}))[:4]
    fxd = fxd or {}
    src = np.asarray(img if img.mode == "RGBA" else img.convert("RGBA"))
    a = src[:, :, :3].astype(F) / 255.0
    ten = float(fxd.get('tension', 0.0))
    a = etalonner(a, fxd.get('grade', 'cinema'))
    bloom = float(fxd.get('bloom', 1.0))
    halo = None
    if bloom > 0:
        deb, halo = lumiere(a, bloom)
        a = a + a * deb * np.clip(1.08 - a, 0, 1)                      # éclaire l'entourage sans brûler ce qui est déjà clair
    # caméra
    z, cx, cy = cam if cam else (1.0, W / 2, H / 2)
    z = max(1.0, z)
    x0, y0 = min(max(cx - W / z / 2, 0), W - W / z), min(max(cy - H / z / 2, 0), H - H / z)
    choc = float(fxd.get('choc', 0.0))
    ab = .0032 * max(0.0, ten - .05) + .010 * choc
    mx, my = x0 + W / z / 2, y0 + H / z / 2

    def vue(p, zz):
        """Même centre d'image, zoom un peu différent (aberration, choc)."""
        zz = max(1.0, zz)
        return net(p, zz, min(max(mx - W / zz / 2, 0), W - W / zz), min(max(my - H / zz / 2, 0), H - H / zz))
    if choc > .02:                                                    # flou de zoom : moyenne de vues de plus en plus proches
        big = sum(vue(a, z * (1 + .045 * choc * i)) for i in range(5)) / 5
    elif ab > .0004:
        big = np.empty((OH, OW, 3), F)
        for c, s in ((0, 1.0), (1, 0.0), (2, -1.0)):
            big[:, :, c] = vue(a[:, :, c], z * (1 + ab * (1 + s)))
    else:
        big = net(a, z, x0, y0) if (z > 1.0001 or x0 or y0) else np.repeat(np.repeat(a, SCALE, 0), SCALE, 1)
    # hors du point : opacité FLOU
    al = src[:, :, 3]
    if al.min() < 255:
        loin = (al < 255).astype(F)
        q = float(fxd.get('flou', 1.6))
        p = gaussian_filter(loin, q, mode='nearest')[:, :, None]
        b = gaussian_filter(a * loin[:, :, None], (q, q, 0), mode='nearest') / np.maximum(p, 1e-3)
        k = net(loin, z, x0, y0)[:, :, None]
        big = big * (1 - k) + doux(b, z, x0, y0) * k
    av = fxd.get('avant')
    if av is not None:                                                # premier plan très proche, flou et lisse
        cal, q = av if isinstance(av, tuple) else (av, 2.4)
        f = np.asarray(cal).astype(F) / 255.0
        f = np.concatenate([f[:, :, :3] * f[:, :, 3:], f[:, :, 3:]], 2)
        f = gaussian_filter(f, (q, q, 0), mode='nearest')
        zz = 1 + (z - 1) * 1.6                                         # il bouge plus que le fond quand la caméra avance
        f = doux(f, zz, min(max(mx - W / zz / 2, 0), W - W / zz), min(max(my - H / zz / 2, 0), H - H / zz))
        big = big * (1 - f[:, :, 3:]) + f[:, :, :3]
    if halo is not None:
        h_ = doux(halo, z, x0, y0)
        r = np.subtract(1.0, big); np.multiply(r, h_, out=r); np.add(big, r, out=big)      # mélange « écran » : jamais de blanc brûlé
    # objectif
    np.multiply(big, _objectif(round(min(1.0, fxd.get('vignette', .35) * 1.05 + .15 * ten), 2)), out=big)
    np.add(big, SOCLE, out=big)
    if layer is not None:
        lay = np.asarray(layer)
        ys = np.nonzero(lay[:, :, 3].any(1))[0]
        if len(ys):
            u, v = ys[0], ys[-1] + 1
            L = np.repeat(np.repeat(lay[u:v], SCALE, 0), SCALE, 1).astype(F)
            k = L[:, :, 3:4] / 255.0
            zone = big[u * SCALE:v * SCALE]
            zone *= 1 - k
            zone += (L[:, :, :3] * LIGNES[u * SCALE:v * SCALE] * GAIN + SOCLE[u * SCALE:v * SCALE]) * k
    return big
