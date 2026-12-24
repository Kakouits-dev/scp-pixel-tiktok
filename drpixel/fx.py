"""Format Dr Pixel « horreur rétro » (FORMAT = "v3") : outils communs aux épisodes et au rendu.

Dans un épisode v3, chaque scène a frame(self, t) qui renvoie (image, caméra, calque_textes, effets) :
  image          RGBA 180x320 (le décor et les personnages)
  caméra         None ou (zoom, cx, cy) en pixels natifs : zoom appliqué en haute définition
  calque_textes  RGBA 180x320 posé APRÈS le zoom (les textes ne sont jamais zoomés)
  effets         {'tension': 0..1 (aberration chromatique, vignette), 'vignette': 0..1}
Les bruitages se déclenchent depuis les scènes : fx.ev(), fx.once(), fx.doctor() (pas automatiques),
fx.caption() (bip par lettre). La musique et les ambiances se décrivent dans SOUND (voir soundtrack()).
"""
import math
import unicodedata
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import (W, H, SCALE, OUT, P, BAYER, new, outline, paste, lerp, clamp, ease, ease_out, mix, glow, text_img, rgba, DR, rng,
                 dither_grad)
from chars import doctor as _doctor
import face
import hd

# ============================================================ sound events (filled while frames are drawn)
EVENTS = []          # (scene, t, kind, param)
_state = {}
CUR = {'scene': 0, 't': 0.0, 'surface': 'tile'}


VOIX = []            # par scène : {"texte": lettres sans accents ni espaces, "t": instant de chacune dans la scène}


def reset():
    EVENTS.clear(); _state.clear()


def quand(mots, avance=0.0, defaut=None, fin=False, scene=None):
    """Instant (dans la scène) où la voix prononce `mots` : c'est ainsi qu'un plan ou un effet tombe pile sur la parole.
    avance = décalage en secondes (négatif = un peu avant) ; fin=True = à la fin de ces mots. Le texte cherché est celui qui est LU
    ("say" si présent). Exemple : if t > quand("éliminer"): ...  En test sans voix, l'instant est estimé."""
    i = CUR['scene'] if scene is None else scene
    if i < len(VOIX):
        v = VOIX[i]
        s = unicodedata.normalize("NFD", mots.lower())
        n = "".join(c for c in s if c.isascii() and c.isalnum())
        p = v["texte"].find(n)
        if p >= 0:
            return max(0.0, v["t"][p + len(n) if fin else p] + avance)
        print("quand() : texte introuvable dans la narration de la scène", i + 1, ":", mots)
    return max(0.0, (defaut if defaut is not None else 0.0) + avance)


def minutage(*jalons, mini=.8):
    """Débuts des plans d'une scène, calés sur la voix. Chaque jalon est un nombre, ou ("mots lus", avance, valeur par défaut).
    Garantit l'ordre et au moins `mini` secondes par plan :

        a, b, c = minutage(3.0, ("quinze mètres", -.3, 3.2), ("caméras", -1.0, 9.0))
        if t < a: ...   elif t < b: ...   (dans chaque plan, compter le temps depuis son début : tt = t - a)"""
    cle = (CUR['scene'], 'minutage', jalons)
    if cle not in _state:
        out, bas = [], 0.0
        for j in jalons:
            v = float(j) if isinstance(j, (int, float)) else quand(j[0], j[1] if len(j) > 1 else 0.0, j[2] if len(j) > 2 else None)
            bas = max(v, bas + mini); out.append(bas)
        _state[cle] = out
    return _state[cle]


def set_now(scene, t, surface='tile'):
    CUR['scene'], CUR['t'], CUR['surface'] = scene, t, surface


def ev(kind, p=None, t=None):
    """Play sound `kind` now (or at scene time t). Kinds: see sfx()."""
    EVENTS.append((CUR['scene'], round(CUR['t'] if t is None else t, 3), kind, p))


def once(key, kind, p=None, t=None):
    """Like ev(), but only the first time `key` is seen in this scene (frames are drawn many times)."""
    k = (CUR['scene'], 'once', key)
    if k not in _state:
        _state[k] = 1
        ev(kind, p, t)


def doctor(phase=None, surface=None, rim=None, **kw):
    """chars.doctor; while walking (phase), every foot contact makes a footstep sound matching the floor
    (SOUND['surface'] of the scene, or `surface`: snow, tile, wood, stone). À l'arrêt, il respire tout seul.
    rim = (couleur, côté[, force]) : liseré de lumière sur un bord ('gauche', 'droite' ou 'haut'), pour l'accrocher
    à l'éclairage de la scène (alarme rouge, néon, lampe...)."""
    if phase is not None:
        s = int(math.floor(phase * 2))
        k = (CUR['scene'], 'doc')
        if k in _state and _state[k] != s:
            ev('step', surface or CUR['surface'])
        _state[k] = s
    elif 'breath' not in kw and not kw.get('bob'):
        kw['breath'] = int(math.sin(CUR['t'] * 2 * math.pi * .38) > .25)
    spr, main = _doctor(phase=phase, **kw)
    return (rim_light(spr, *rim) if rim else spr), main


def rim_light(spr, col, cote='droite', force=.8):
    """Liseré de lumière d'un pixel sur le bord d'un personnage (n'importe quel sprite cerné de noir)."""
    dx, dy = {'droite': (1, 0), 'gauche': (-1, 0), 'haut': (0, -1)}[cote]
    a = np.array(spr).astype(np.float32)
    op = a[:, :, 3] > 0
    cerne = op & (a[:, :, :3].sum(2) < 110)
    dehors = ~op | (cerne & (~np.roll(op, (-dy, -dx), (0, 1)) | ~np.roll(op, (1, 0), (0, 1)) | ~np.roll(op, (-1, 0), (0, 1))))
    bord = op & ~cerne & np.roll(dehors, (-dy, -dx), (0, 1))
    a[bord, :3] = a[bord, :3] * (1 - force) + np.array(col[:3], np.float32) * force
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ============================================================ drawing helpers
def auto_blink(t, period=3.3, off=0.0):
    return ((t + off) % period) < 0.12


def silhouette(spr, col=(16, 12, 20), alpha=255):
    a = np.array(spr)
    m = a[:, :, 3] > 0
    o = np.zeros_like(a)
    o[m] = (col[0], col[1], col[2], alpha)
    return Image.fromarray(o)


def ground_shadow(img, cx, gy, w, light_x=None, strength=90):
    """Soft contact shadow, pushed away from the light source (light_x)."""
    off = 0 if light_x is None else clamp((cx - light_x) * 0.12, -8, 8)
    d = DR(img)
    d.ellipse([cx - w / 2 + off - 2, gy - 3, cx + w / 2 + off + abs(off) * 0.8 + 2, gy + 3], fill=(10, 8, 20, strength * 2 // 5))
    d.ellipse([cx - w / 2 + off * .5 + 1, gy - 2, cx + w / 2 + off * .5 - 1, gy + 1], fill=(10, 8, 20, strength * 3 // 4))


def heart(d, x, y, a=255, col=(255, 110, 140)):
    d.point([(x, y), (x + 2, y), (x - 1, y + 1), (x + 1, y + 1), (x + 3, y + 1),
             (x, y + 2), (x + 1, y + 2), (x + 2, y + 2), (x + 1, y + 3)], fill=rgba(col, a))


def bell_float(t, i, n, x0, y0, rise=50, sway=5, speed=0.55):
    """Hearts, notes, bubbles: rise with a bell-shaped sway and fade in/out. Returns x, y, alpha."""
    u = (t * speed + i / n) % 1
    x = x0 + math.sin(u * math.pi * 2 + i) * sway * math.sin(u * math.pi)
    return x, y0 - rise * u, int(255 * math.sin(u * math.pi) ** 0.7)


def poussieres(img, t, seed=5, n=22, col=(255, 246, 220), zone=(0, 0, W, H), force=1.0):
    """Poussières qui flottent et s'allument en passant dans la lumière : visibles seulement là où le décor est clair."""
    a = np.asarray(img)
    r = rng(seed); d = DR(img)
    x0, y0, x1, y1 = zone
    for i in range(n):
        x = x0 + (r.uniform(0, x1 - x0) + t * r.uniform(-3, 4) + 5 * math.sin(t * r.uniform(.2, .7) + i)) % (x1 - x0)
        y = y0 + (r.uniform(0, y1 - y0) - t * r.uniform(1, 5) + 3 * math.cos(t * .6 + i * 2)) % (y1 - y0)
        yi, xi = min(int(y), a.shape[0] - 1), min(int(x), a.shape[1] - 1)
        lum = a[max(0, yi - 2):yi + 3, max(0, xi - 2):xi + 3, :3].mean() / 255.0
        k = clamp((lum - .16) * 2.2) * (.55 + .45 * math.sin(t * 1.7 + i * 2.3)) * force
        if k > .08:
            d.point((x, y), fill=rgba(col, int(210 * k)))
            if i % 4 == 0:
                d.point([(x + 1, y), (x, y + 1)], fill=rgba(col, int(90 * k)))


def snow_layers(img, t, seed, area=(0, 0, W, H), dens=1.0):
    """Snow (or dust, ash...) in three parallax layers: far slow dim, middle, near big fast swaying."""
    d = DR(img)
    x0, y0, x1, y1 = area
    r = rng(seed)
    for (n, sp, size, col, sw) in ((int(40 * dens), 7, 1, (170, 180, 215), 1.5),
                                   (int(34 * dens), 15, 1, (232, 238, 255), 3),
                                   (int(12 * dens), 28, 2, (250, 252, 255), 6)):
        for i in range(n):
            fx_, fy, k = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0.75, 1.25)
            y = y0 + (fy - y0 + t * sp * k) % (y1 - y0)
            x = x0 + (fx_ - x0 + math.sin(t * 1.1 * k + i) * sw) % (x1 - x0)
            if size == 1:
                d.point((x, y), fill=rgba(col))
            else:
                d.rectangle([x, y, x + 1, y + 1], fill=rgba(col))


def smoke(img, t, x0, y0, n=16, col=(205, 210, 230)):
    """Turbulent smoke / steam: particles drifting on sines, growing and fading."""
    d = DR(img)
    for i in range(n):
        u = (t * 0.22 + i / n) % 1
        x = x0 + math.sin(u * 5 + i * 0.7 + t * 0.6) * (2 + 7 * u) + u * 6
        y = y0 - u * 70
        r = 1.5 + 4.5 * u
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(col, int(150 * (1 - u) ** 1.3)))


def _voisins(a):
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge').astype(np.int32)
    h, w = a.shape[:2]
    return lambda dy, dx: p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]


def _pareil(a, b, tol=18):
    """Deux couleurs assez proches pour appartenir au même aplat ?"""
    d = a - b
    y = .30 * d[..., 0] + .59 * d[..., 1] + .11 * d[..., 2]
    return np.abs(y) + .5 * np.abs(d[..., 0] - y) + .5 * np.abs(d[..., 2] - y) + 2 * np.abs(d[..., 3]) <= tol


def detramer(img, tol=30):
    """Efface la trame (petits damiers des dégradés) sans toucher aux contours : à faire avant un gros zoom, où elle deviendrait
    un carrelage. Chaque pixel prend la moyenne de ses voisins de teinte proche."""
    a = np.asarray(img).astype(np.int32)
    h, w = a.shape[:2]
    p = np.pad(a, ((2, 2), (2, 2), (0, 0)), mode='edge')
    seuil = np.clip(7 + a[:, :, :3].max(2) * .14, 10, tol)                   # dans le noir, un petit écart compte déjà
    som, nb = np.zeros(a.shape, np.float32), np.zeros((h, w, 1), np.float32)
    for dy in range(-2, 2):
        for dx in range(-2, 2):
            v = p[2 + dy:2 + dy + h, 2 + dx:2 + dx + w]
            ok = (np.abs(v - a)[:, :, :3].max(2) <= seuil)[:, :, None]
            som += v * ok; nb += ok
    return Image.fromarray(np.clip(som / nb + .5, 0, 255).astype(np.uint8))


def agrandir(img, k):
    """Agrandit un dessin 2, 3, 4 ou 6 fois en REDESSINANT ses contours (Scale2x / Scale3x) : les courbes et les diagonales
    retrouvent la finesse du reste de l'image, sans flou ni gros carrés."""
    a = np.asarray(img)
    if k in (4, 6):
        a = np.asarray(agrandir(img, 2)); k //= 2
    o = np.repeat(np.repeat(a, k, 0), k, 1)
    if k not in (2, 3):
        return Image.fromarray(o)
    g = _voisins(a)
    A, B, C, D, E, F_, G, H_, I = [g(y, x) for y in (-1, 0, 1) for x in (-1, 0, 1)]
    db, bf, dh, hf = _pareil(D, B), _pareil(B, F_), _pareil(D, H_), _pareil(H_, F_)
    c1, c2, c3, c4 = db & ~dh & ~bf, bf & ~db & ~hf, dh & ~db & ~hf, hf & ~dh & ~bf
    rouge = (a[..., 0] > 190) & (a[..., 1] < 90) & (a[..., 2] < 100)      # la croix rouge du badge reste une croix
    fixe = np.zeros_like(rouge)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            fixe |= np.roll(rouge, (dy, dx), (0, 1))
    c1, c2, c3, c4 = (c & ~fixe for c in (c1, c2, c3, c4))
    if k == 2:
        regles = ((c1, D, 0, 0), (c2, F_, 0, 1), (c3, D, 1, 0), (c4, F_, 1, 1))
    else:
        ea, ec, eg, ei = _pareil(E, A), _pareil(E, C), _pareil(E, G), _pareil(E, I)
        regles = ((c1, D, 0, 0), ((c1 & ~ec) | (c2 & ~ea), B, 0, 1), (c2, F_, 0, 2), ((c1 & ~eg) | (c3 & ~ea), D, 1, 0),
                  ((c2 & ~ei) | (c4 & ~ec), F_, 1, 2), (c3, D, 2, 0), ((c3 & ~ei) | (c4 & ~eg), H_, 2, 1), (c4, F_, 2, 2))
    for m, src, oy, ox in regles:
        o[oy::k, ox::k][m] = src[m]
    return Image.fromarray(o)


def crop2(img, x, y, w, h):
    """Plan de coupe : recadre puis agrandit jusqu'à 180x320 en redessinant les contours. Choisir w = 90 (x2), 60 (x3),
    45 (x4) ou 30 (x6) et h = w * 16 / 9 ; les autres tailles sont agrandies plus simplement."""
    c = img.crop((int(x), int(y), int(x) + w, int(y) + h))
    k = W // w
    if w * k == W and k in (2, 3, 4, 6):
        c = agrandir(detramer(c), k)
        if c.height >= H:
            return c.crop((0, 0, W, H))
    return c.resize((W, H), Image.NEAREST)


def shake(img, t, amp=2):
    dx = int(round(math.sin(t * 71) * amp)); dy = int(round(math.cos(t * 53) * amp))
    a = np.asarray(img)
    return Image.fromarray(a[np.clip(np.arange(a.shape[0]) - dy, 0, a.shape[0] - 1)][:, np.clip(np.arange(a.shape[1]) - dx, 0, a.shape[1] - 1)])


def crt(img, box, t, seed=0):
    """CRT screen: scanlines, rolling bright band, light flicker."""
    x0, y0, x1, y1 = box
    d = DR(img)
    for y in range(y0, y1, 2):
        d.line([x0, y, x1, y], fill=(0, 0, 0, 70))
    band = y0 + (t * 26 + seed * 9) % max(1, (y1 - y0))
    d.rectangle([x0, band, x1, min(y1, band + 2)], fill=(200, 255, 220, 40))
    if (int(t * 15) + seed) % 11 == 0:
        d.rectangle([x0, y0, x1, y1], fill=(220, 255, 230, 30))


def magnetic(img, t):
    """VHS / surveillance distortion: a rolling band of rows pushed sideways, a line that jumps now and then."""
    a = np.array(img)
    band = int((t * 60) % H)
    for yy in range(band, min(H, band + 10)):
        a[yy] = np.roll(a[yy], int(3 * math.sin(yy * 0.7 + t * 20)), axis=0)
    if int(t * 10) % 13 == 0:
        yy = int(t * 97) % (H - 4)
        a[yy:yy + 3] = np.roll(a[yy:yy + 3], 6, axis=1)
    return Image.fromarray(a)


def _caption_box(layer, s, t_in, t, y, col, box, accent):
    k = t - t_in
    n = min(len(s), int(k * 24) + 1)
    full = text_img(s, col)
    timg = text_img(s[:n], col, shadow=(8, 6, 14))
    bw = full.width + 10
    bx = (W - bw) // 2
    pop = ease_out(k / 0.18)
    h = int(round(14 * pop))
    if h < 2:
        return
    d = DR(layer)
    yy = y + (14 - h) // 2
    d.rectangle([bx + 1, yy + 1, bx + bw + 1, yy + h + 1], fill=(0, 0, 0, 90))
    d.rectangle([bx - 1, yy - 1, bx + bw, yy + h], fill=rgba(OUT[:3]))
    d.rectangle([bx, yy, bx + bw - 1, yy + h - 1], fill=rgba(box))
    pulse = 0.5 + 0.5 * math.sin(t * 5)
    d.rectangle([bx, yy + h - 2, bx + bw - 1, yy + h - 1], fill=rgba(mix(accent, (255, 255, 255), 0.35 * pulse)))
    if pop > 0.95:
        paste(layer, timg, bx + 3, y - 1)
        if n < len(s) and int(k * 8) % 2 == 0:
            d.rectangle([bx + 4 + timg.width - 2, y + 3, bx + 4 + timg.width + 1, y + 9], fill=rgba(accent))


def caption(layer, s, t_in, t, y=22, col=(244, 242, 236), box=(22, 18, 36), accent=(46, 168, 160), glitch=False):
    """Terminal caption (draw it on the TEXT LAYER): typed letter by letter with a beep, drop shadow,
    pulsing accent bar. glitch=True (red alerts): red/cyan ghosts and a sliced line. Max 28 characters."""
    if t < t_in:
        return
    n = min(len(s), int((t - t_in) * 24) + 1)
    k = (CUR['scene'], 'cap', s, t_in)
    if _state.get(k, 0) < n:
        if n % 2 == 1 or n == len(s):
            ev('beep', 1 if glitch else 0, t)
        _state[k] = n
    if glitch and (int(t * 9) % 7 == 0 or t - t_in < 0.25):
        for off, c in ((-2, (255, 40, 60)), (2, (40, 230, 255))):
            tmp = new(W, H)
            _caption_box(tmp, s, t_in, t, y, c, box, c)
            a = np.array(tmp); a[:, :, 3] = (a[:, :, 3] * 0.45).astype(np.uint8)
            paste(layer, Image.fromarray(a), off, 0)
    _caption_box(layer, s, t_in, t, y, col, box, accent)
    if glitch and int(t * 9) % 7 == 0:
        a = np.array(layer)
        yy = y + 4 + int(t * 50) % 6
        a[yy:yy + 2] = np.roll(a[yy:yy + 2], 3, axis=1)
        layer.paste(Image.fromarray(a))


def warning_card(layer, lines, t, t_end=2.4):
    """Content warning shown at the very start of an episode (draw it on the TEXT LAYER of scene 1).
    lines: 1 to 3 short lines (28 characters max), e.g. ("SCÈNES CHOQUANTES",).
    Returns True while the card covers the screen (the scene can skip its own drawing)."""
    if t >= t_end:
        return False
    d = DR(layer)
    d.rectangle([0, 0, W, H], fill=(10, 8, 14, 255))
    k = ease_out(t / 0.3)
    once('warn', 'reveal', t=0.0)
    for yb, sens in ((84, 1), (190, -1)):                                 # bandes de chantier qui défilent
        for x in range(-24, W + 24, 16):
            xx = x + (t * 14 * sens) % 16
            d.polygon([(xx, yb + 8), (xx + 8, yb), (xx + 16, yb), (xx + 8, yb + 8)], fill=(232, 178, 44, int(255 * k)))
        d.rectangle([0, yb - 2, W, yb - 1], fill=(232, 178, 44, int(130 * k))); d.rectangle([0, yb + 9, W, yb + 10], fill=(232, 178, 44, int(130 * k)))
    ti = text_img("AVERTISSEMENT", (226, 58, 70), shadow=(40, 10, 16), scale=2)
    paste(layer, ti, (W - ti.width) // 2, int(lerp(96, 110, k)))
    d.rectangle([20, 140, W - 20, 141], fill=(226, 58, 70, int(255 * k)))
    for i, s in enumerate(lines):
        c = text_img(s, (236, 232, 226), shadow=(22, 18, 36))
        paste(layer, c, (W - c.width) // 2, 152 + 14 * i)
    if t > t_end - 0.4:
        d.rectangle([0, 0, W, H], fill=(10, 8, 14, int(255 * (t - (t_end - 0.4)) / 0.4)))
    return True


@lru_cache(maxsize=4)
def _logo():
    """Les lettres du titre, une par une : dégradé clair, tranche bleue, contour noir ; et la croix rouge à la place de l'espace."""
    out = []
    for i, ch in enumerate("DR PIXEL"):
        if ch == ' ':
            m = np.zeros((21, 14), bool); m[8:13, 0:13] = True; m[4:17, 4:9] = True
            haut, bas, tranche = (255, 104, 104), (206, 34, 54), (110, 16, 40)
        else:
            m = np.asarray(text_img(ch, (255, 255, 255), scale=3))[9:30, :15, 3] > 0
            haut, bas, tranche = (255, 255, 252), (150, 196, 226), (34, 70, 110)
        h, w = m.shape
        a = np.zeros((h + 8, w + 6, 4), np.uint8)
        for k in range(4, 0, -1):                                       # épaisseur
            a[1 + k:1 + k + h, 1 + (k + 1) // 2:1 + (k + 1) // 2 + w][m] = tranche + (255,)
        y = np.arange(h)[:, None] / (h - 1)
        g = np.array(haut) * (1 - y[:, :, None]) + np.array(bas) * y[:, :, None]
        g = np.broadcast_to(g, (h, w, 3)).copy()
        bord = m & ~np.roll(m, 1, 0); bord[0] |= m[0]
        g[bord] = (255, 255, 255)
        z = a[1:1 + h, 1:1 + w]; z[m, :3] = g[m]; z[m, 3] = 255
        out.append(((0, 18, 41, 62, 80, 98, 116, 134)[i], outline(Image.fromarray(a), (12, 10, 22, 255), diag=True)))
    return out


def titre(layer, t, episode, accent=(110, 220, 210), y=38, fin=3.0):
    """Le logo animé de la série, à mettre au début de chaque épisode (après le carton d'avertissement) : fx.titre(calque, t, 28).
    Les lettres tombent une à une, la croix rouge bat, un éclat passe, puis tout remonte à `fin`."""
    if t < 0 or t > fin + .5:
        return
    x0 = (W - 149) // 2
    sortie = ease(clamp((t - fin) / .45)) * 110
    for i, (dx, im) in enumerate(_logo()):
        u = clamp((t - i * .045) / .34)
        if u <= 0:
            continue
        if u >= .62:
            once(('titre', i), 'clank' if i == 2 else 'key', t=i * .045 + .21)
        b = 1 - abs(math.cos(u * math.pi * 1.5)) * (1 - u) ** 1.2          # chute avec rebond
        yy = lerp(-46, y, b) - sortie
        if i == 2 and t > .7:                                             # la croix bat comme un coeur
            p = max(0, math.sin((t - .7) * 7)) ** 6
            n = 1 + .14 * p
            im = im.resize((int(im.width * n), int(im.height * n)), Image.NEAREST)
            dx -= (n - 1) * 7; yy -= (n - 1) * 10
        paste(layer, im, x0 + dx - 1, yy)
    if .95 < t < 1.45 and not sortie:                                     # éclat
        a = np.array(layer)
        yy, xx = np.mgrid[y:y + 24, x0:x0 + 154]
        k = np.abs(xx - x0 - lerp(-30, 180, (t - .95) / .5) + (yy - y) * .6) < 5
        z = a[y:y + 24, x0:x0 + 154]
        q = k & (z[:, :, 3] > 0) & (z[:, :, :3].sum(2) > 330)
        z[q, :3] = 255
        layer.paste(Image.fromarray(a))
    if t > .55:
        s = f"ÉPISODE {episode}" if not isinstance(episode, str) else episode
        ti = text_img(s, accent, shadow=(12, 10, 22))
        w = int((ti.width + 18) * ease_out((t - .55) / .25))
        yb = y + 34 - sortie
        d = DR(layer)
        d.rectangle([W / 2 - w / 2, yb, W / 2 + w / 2, yb + 13], fill=(12, 10, 22, 205))
        d.rectangle([W / 2 - w / 2, yb + 13, W / 2 + w / 2, yb + 13], fill=rgba(accent))
        if t > .75:
            paste(layer, ti, (W - ti.width) // 2, yb - 1)


def typewriter(layer, s, t_in, t, y=140, cps=7, col=(236, 232, 226), scale=2):
    """Typed title on black (« À SUIVRE... »): a mechanical key sound per letter, blinking cursor."""
    if t < t_in:
        return
    n = min(len(s), int((t - t_in) * cps) + 1)
    k = (CUR['scene'], 'type', s)
    if n > _state.get(k, 0):
        ev('key', None, t)
        _state[k] = n
    full = text_img(s, col, scale=scale)
    ts = text_img(s[:n], col, shadow=(40, 10, 16), scale=scale)
    x0 = (W - full.width) // 2
    paste(layer, ts, x0, y)
    if n < len(s) or int(t * 3) % 2 == 0:
        DR(layer).rectangle([x0 + ts.width + 2, y + 6, x0 + ts.width + 8, y + 20], fill=rgba(col))


# ============================================================ gros plans sur le visage du docteur
CADRES = {'poitrine': (42, 84, 146), 'gros': (62, 86, 168), 'tres_gros': (86, 80, 178), 'yeux': (108, 84, 172)}


@lru_cache(maxsize=16)
def _disque(r):
    n = int(math.ceil(r))
    y, x = np.mgrid[-n:n + 1, -n:n + 1]
    k = np.clip(r + .5 - np.hypot(x, y), 0, 1) * (.8 + .2 * np.hypot(x, y) / max(r, 1))      # bord un peu plus clair, comme un vrai objectif
    return (k / k.sum()).astype(np.float32)


def flouter(img, r=6.0, eclat=3.0, garde=None):
    """Met une image hors du point (profondeur de champ) : les lampes et les petites lumières deviennent des ronds de bokeh.
    Le flou reste lisse à l'écran, contrairement au pixel art net. garde = masque (h, w) booléen des pixels à laisser nets."""
    from scipy.signal import fftconvolve
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
    n = int(math.ceil(r)) + 1
    p = np.pad(a, ((n, n), (n, n), (0, 0)), mode='edge') ** eclat
    k = _disque(r)
    b = np.stack([fftconvolve(p[:, :, c], k, mode='same') for c in range(3)], 2)[n:-n, n:-n]
    b = np.clip(b, 0, 1) ** (1 / eclat)
    out = np.zeros(a.shape[:2] + (4,), np.uint8)
    out[:, :, :3] = np.clip(b * 255, 0, 255); out[:, :, 3] = hd.FLOU
    if garde is not None:
        out[garde] = np.asarray(img.convert("RGBA"))[garde]; out[garde, 3] = 255
    return Image.fromarray(out)


def backdrop(img, flou=6.0, dark=0.72, zoom=1.5, cx=W / 2, cy=150):
    """Le décor de la scène derrière un visage : agrandi, assombri et hors du point (vrai flou d'objectif)."""
    w, h = W / zoom, H / zoom
    x0, y0 = clamp(cx - w / 2, 0, W - w), clamp(cy - h / 2, 0, H - h)
    b = np.asarray(img.convert("RGB").resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))).astype(np.float32) * dark
    return flouter(Image.fromarray(b.astype(np.uint8)), flou)


def faisceau(img, x, y, angle, long=150, ouverture=.30, col=(255, 240, 200), force=.55, depart=4.0):
    """Faisceau de lumière à bords doux (torche, projecteur, lampe) partant de (x, y) ; angle en radians, 0 = vers la droite,
    pi/2 = vers le bas ; ouverture = demi-angle ; depart = demi-largeur à la source."""
    yy, xx = np.mgrid[0:img.height, 0:img.width]
    dx, dy = xx - x, yy - y
    u, v = dx * math.cos(angle) + dy * math.sin(angle), -dx * math.sin(angle) + dy * math.cos(angle)
    larg = depart + np.maximum(u, 0) * math.tan(ouverture)
    k = np.clip(1.12 - np.abs(v) / larg, 0, 1) ** 1.3 * np.clip(u / 3 + .4, 0, 1) * np.clip(1 - u / long, 0, 1) ** 1.25 * force
    n = 14
    q = np.clip(np.floor(k * n + BAYER[yy % 4, xx % 4]) / n, 0, 1)
    lay = np.zeros((img.height, img.width, 4), np.uint8)
    lay[:, :, :3] = np.array(col[:3], np.uint8); lay[:, :, 3] = q * 255
    img.alpha_composite(Image.fromarray(lay))


def _paupiere(t, graine, periode):
    """Clignement en quatre images : mi-clos, fermé, fermé, mi-clos."""
    n = int(t / periode)
    at = (n + .25 + .5 * rng(graine * 31 + n).random()) * periode
    u = (t - at) * 30
    return 1.0 if not 0 <= u < 5 else (.45 if u < 1 or u >= 4 else 0.0)


def closeup(decor, t, mood='calme', to=None, k=0.0, light='neon', shot='gros', yaw=.62, pitch=0.0, roll=0.0,
            look=None, blink=True, dim=1.0, sweat=None, reflect=None, glint=None, bubble=None, bubble_t=0.0,
            x=0, y=0, seed=1, derive=1.0, fond=None, flou=6.0, dolly=0.0, **reglages):
    """Plan complet sur le visage du docteur (180x320), à utiliser pour TOUS les passages où on le voit de près.
    Il respire, cligne, bouge les yeux, tremble quand il a peur, et reçoit la lumière de la scène.

    decor    image de la scène en cours (elle devient le fond flou), ou None pour un fond sombre
    t        temps du plan (repartir de 0 au début du plan)
    mood     face.HUMEURS : calme, curieux, content, rire, pensif, inquiet, surpris, peur, terreur, effort, determine, soulage
    to, k    humeur d'arrivée et progression 0..1 (le visage se transforme)
    light    face.LUMIERES : jour, neon, chaud, froid, rouge, ecran, dessous, nuit, contre ; ou un dict de réglages
    shot     'poitrine', 'gros', 'tres_gros', 'yeux' ; ou (échelle, x du visage, y du visage)
    yaw      .62 = trois quarts droite, 0 = face à nous, -.62 = trois quarts gauche ; pitch > 0 lève la tête ; roll la penche
    look     (x, y) direction du regard en radians, ou None pour des petits mouvements naturels
    dim      intensité de la lumière (la faire varier = néon qui faiblit, 0.15 = presque noir)
    reflect  image RGBA reflétée dans ses lunettes (le SCP en face de lui)
    glint    0..1 : un éclat traverse ses verres (yeux cachés au passage) ; bubble '!' ou '?' apparaît à bubble_t
    blink    True (naturel), False (il fixe) ou 0..1 (paupières pilotées par la scène) ; derive 0 = tête immobile
    geste    un geste de la main, gk 0..1 = progression (faire monter gk en 0.3 à 0.5 s) : 'lunettes' (il les remonte), 'bouche'
             (main devant la bouche), 'menton' (il réfléchit), 'doigt' (index levé), 'torche' (lampe allumée), 'fiche' (il lit),
             'front' (il s'essuie). 'doigt', 'torche' et 'fiche' : prendre shot='poitrine'
    flou     flou du décor derrière lui ; dolly > 0 : le décor s'approche pendant que le visage ne bouge pas (malaise)"""
    h = face.humeur(mood, to, k)
    tremble, souffle = h.pop('tremble'), h.pop('souffle')
    L = dict(face.LUMIERES[light] if isinstance(light, str) else light)
    L['ambiance'] = L['ambiance'] * dim; L['force'] = L['force'] * dim
    L['contre'] = tuple((a, c, f * min(1.0, dim + .15)) for a, c, f in L['contre'])
    sc, ox, oy = CADRES[shot] if isinstance(shot, str) else shot
    if yaw < 0 and isinstance(shot, str):
        ox = W - ox
    # vie du visage : légère dérive de la tête, saccades du regard, clignements, souffle, frissons
    if derive:
        yaw += round(math.sin(t * .8 + seed) * 1.3 * derive) * .035
        pitch += round(math.sin(t * .57 + seed * 2.1) * 1.2 * derive) * .028
    if look is None:
        n = int(t / .85 + seed * .3); r = rng(seed * 77 + n)
        look = (r.choice((-.16, 0, 0, .12)) * (1.4 if tremble else 1), r.choice((-.06, 0, 0, .06)))
    lid = h['paupieres'] * (_paupiere(t, seed, 3.4 if tremble < .5 else 4.6) if blink is True else 1.0)
    if not isinstance(blink, bool):
        lid = h['paupieres'] * float(blink)
    if tremble > .5:
        look = (look[0] + math.sin(t * 47) * .018, look[1] + math.cos(t * 39) * .014)
    h['paupieres'] = lid
    dx = round(math.sin(t * 83) * .75) if tremble > .5 else 0
    dy = round(math.sin(t * 2 * math.pi * souffle) * (1.0 if souffle < .7 else 1.6))
    if sweat is None:
        sweat = .24 + t * .22 if tremble > .5 else 0.0
    if reglages.get('geste') == 'torche' and reglages.get('gk', 1) > .4:                 # la lampe rebondit sur lui
        L['contre'] = L['contre'] + (((.80 if yaw >= 0 else -.80, -.42, .10), (255, 224, 160), .75 * dim),)
        ox -= 20 if yaw >= 0 else -20
    if glint is not None:
        L['eclat'] = lerp(-.75, .75, glint); L['voile'] = .85 * math.sin(clamp(glint) * math.pi) ** 2
    h.update(L); h.update(reglages)
    v = face.visage(scale=sc, h=H + 6, ox=ox, oy=oy, yaw=yaw, pitch=pitch, roll=roll, regard=look, sueur=sweat, reflet=reflect, **h)
    if fond is not None:
        img = fond.copy()
    elif decor is not None:
        img = backdrop(decor, flou, dark=.72 * clamp(dim, .2, 1.0), zoom=1.5 + .55 * dolly, cx=W / 2 - yaw * 14, cy=150)
    else:
        o, c = L['teinte'] or ((.5, .5, .6), (1, 1, 1))
        yy, xx = np.mgrid[0:H, 0:W]
        lx, ly = L['lumiere'][0], L['lumiere'][1]
        k = np.clip(1 - np.hypot((xx - W * (.5 + .35 * lx)) / 150, (yy - H * (.42 - .25 * ly)) / 210), 0, 1)[:, :, None] ** 1.3
        a = np.zeros((H, W, 4), np.uint8)
        a[:, :, :3] = np.clip(np.array(o) * 26 * (1 - k) + np.array(c) * 92 * dim * k, 0, 255); a[:, :, 3] = hd.FLOU
        img = Image.fromarray(a)
    paste(img, v, x + dx, y + dy)
    yeux = [(ex + x + dx, ey + y + dy) for ex, ey in v.yeux]
    lam = getattr(v, 'lampe', None)
    if lam:                                                            # la torche éclaire vraiment
        tr = math.sin(t * 9) * .012
        faisceau(img, lam[0] + x + dx, lam[1] + y + dy, lam[2] + tr, 220, .34, (255, 240, 196), .85 * dim, 11)
        glow(img, lam[0] + x + dx, lam[1] + y + dy, 34, (255, 246, 214), 1.0)
    if bubble and t >= bubble_t:
        b = face.bulle(bubble, clamp((t - bubble_t) / .22))
        bx = clamp(ox + (1.32 if yaw >= 0 else -1.32) * sc - 20, 4, W - 44)
        by = max(40, oy - 2.05 * sc) + round(math.sin((t - bubble_t) * 5))
        paste(img, b.transpose(Image.FLIP_LEFT_RIGHT) if yaw < 0 and bubble != '?' else b, bx, by)
    img.yeux = yeux                                                    # où sont ses yeux dans l'image (pour y poser une lueur)
    return img


def reaction(decor, t, de='calme', vers='peur', t0=.55, yaw0=None, yaw=.62, look=(.20, -.02), geste=None, zoom=.10, shot='gros', **kw):
    """Une réaction jouée en trois temps, comme un acteur : les yeux partent, la tête suit, puis l'expression tombe (avec un
    petit sursaut). Rend (image, caméra) : `img, cam = reaction(self.decor(t), tt, 'calme', 'terreur', light='rouge')`.
    t0 = instant où il remarque quelque chose ; geste = main qui arrive juste après ; autres réglages : ceux de closeup()."""
    yaw0 = yaw * .35 if yaw0 is None else yaw0
    u = t - t0
    tete = round(ease(clamp((u - .10) / .28)) * 4) / 4
    k = round(clamp((u - .26) / .22) * 4) / 4
    fort = vers in ('surpris', 'peur', 'terreur')
    saut = math.exp(-max(0.0, u - .26) * 9) * math.sin(clamp((u - .26) / .10) * math.pi / 2) if u > .26 else 0.0
    if 'blink' not in kw:
        kw['blink'] = .15 if 0 <= u < .07 else (False if 0 <= u < 1.4 and fort else True)      # il cligne en partant, puis fixe
    if geste:
        kw.update(geste=geste, gk=clamp((u - .45) / .40))
    img = closeup(decor, t, de, vers, k, shot=shot, yaw=lerp(yaw0, yaw, tete), look=look if u >= 0 else kw.pop('look0', None),
                  y=-round(5 * saut) if fort else 0, vent=saut if fort else 0.0, derive=1.0 if u > .6 or u < 0 else 0.0, **{q: v for q, v in kw.items() if q != 'look0'})
    z = 1 + zoom * ease(clamp(t / 3.0)) + (.07 * saut if fort else 0)
    return img, (z, W / 2 if shot != 'yeux' else 88, 160)


def epaule(img, t, cote='gauche', taille=1.0, light='contre', nuance=.55, yaw=None, **kw):
    """Plan par-dessus l'épaule : le docteur de dos au premier plan, face à ce que montre `img` (le SCP, une porte, un écran).
    Dessine sur img. cote = côté de l'image où il se tient ; nuance = assombrissement (0 = éclairé normalement)."""
    s = 1 if cote == 'gauche' else -1
    y0 = math.sin(t * 2 * math.pi * .3) * .8
    yw = (math.pi - .42) if yaw is None else yaw
    v = face.visage(scale=47 * taille, h=H + 6, ox=(30 if s > 0 else W - 30), oy=212, yaw=yw * s, pitch=.04, **{**face.LUMIERES[light], **kw})
    a = np.array(v).astype(np.float32)
    a[:, :, :3] *= 1 - nuance * .75
    paste(img, Image.fromarray(a.astype(np.uint8)), 0, round(y0))
    return img


# ============================================================ image finale (1080x1920) : tout est dans hd.py
OW, OH = hd.OW, hd.OH


def compose(out):
    """Sortie d'une scène (image, caméra, calque, effets) -> image de la vidéo (voir hd.py)."""
    return hd.compose(out)


TCOL = {'door': (255, 228, 170), 'black': (10, 8, 14), 'flash': (240, 238, 232)}


def transition(fr, nxt, typ, u):
    """Blend the end of a scene into the next one. typ: cross, wipe (nxt = first frame of next scene),
    or door / black / flash (fade to that colour; the next scene fades in from it)."""
    if typ in TCOL:
        return fr * (1 - u) + np.array(TCOL[typ], np.float32) * u
    if typ == 'wipe':
        e = int(u * OW); fr = fr.copy(); fr[:, :e] = nxt[:, :e]; fr[:, max(0, e - 6):e] = 236
        return fr
    return fr * (1 - u) + nxt * u


# ============================================================ sound
SR = 48000
_rs = np.random.RandomState(1048)


def _T(d):
    return np.arange(int(d * SR)) / SR


def _noise(d):
    return _rs.uniform(-1, 1, int(d * SR))


def _filt(x, kind, f):
    from scipy import signal
    return signal.sosfilt(signal.butter(2, f, kind, fs=SR, output='sos'), x)


def bp(x, lo, hi):
    return _filt(x, 'bandpass', [lo, hi])


def lp(x, f):
    return _filt(x, 'lowpass', f)


def hp(x, f):
    return _filt(x, 'highpass', f)


def _dec(d, k):
    return np.exp(-_T(d) * k)


def _sq(f, d, duty=0.5):
    ph = np.cumsum(np.full(int(d * SR), f) / SR) if np.isscalar(f) else np.cumsum(f / SR)
    return np.where((ph % 1) < duty, 1.0, -1.0)


def _tri(f, d):
    ph = np.cumsum(np.full(int(d * SR), f) / SR)
    return 2 * np.abs(2 * (ph % 1) - 1) - 1


def _sine(f, d):
    ph = np.cumsum(np.full(int(d * SR), f) / SR) if np.isscalar(f) else np.cumsum(f / SR)
    return np.sin(2 * np.pi * ph)


def _ps(*xs):
    n = max(len(x) for x in xs)
    out = np.zeros(n)
    for x in xs:
        out[:len(x)] += x
    return out


def _echo(x, delays=((0.07, 0.35), (0.14, 0.18), (0.21, 0.08))):
    out = np.concatenate([x, np.zeros(int(max(dt for dt, _ in delays) * SR) + 10)])
    for dt, g in delays:
        k = int(dt * SR)
        out[k:k + len(x)] += x * g
    return out


def _add(buf, t, x, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf):
        return
    x = x[:len(buf) - i]
    buf[i:i + len(x)] += x * g


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


SFX_KINDS = ("step(snow|tile|wood|stone), beep, buzz (néon), creak (porte qui s'ouvre), thud (porte qui se ferme), "
             "scurry (trottinement), slam (porte qui claque), chime (clochette), whisper (souffle), boing, hop, boop "
             "(stéthoscope), paper, hit (coup grave), drip (goutte), clank (métal), reveal (accord dissonant + grave), "
             "static (neige d'écran), crt (sifflement d'écran), switch (interrupteur), key (touche de clavier), "
             "breath (respiration jusqu'à la fin de la scène)")


def sfx(kind, p=None):
    T, noise, dec, sq, tri, sine = _T, _noise, _dec, _sq, _tri, _sine
    if kind == 'step':
        if p == 'snow':
            x = bp(noise(0.11), 1200, 6000) * dec(0.11, 30)
            x += (_rs.rand(len(x)) > 0.985) * _rs.uniform(-1, 1, len(x)) * dec(0.11, 20) * 0.8
            return x * 0.32
        if p == 'tile':
            return _echo(_ps(hp(noise(0.015), 2500) * dec(0.015, 200), sine(1700, 0.04) * dec(0.04, 120) * 0.5)) * 0.3
        if p == 'stone':
            return lp(noise(0.08), 400) * dec(0.08, 40) * 0.5
        return (sine(105, 0.09) * dec(0.09, 45) + lp(noise(0.09), 600) * dec(0.09, 60)) * 0.35
    if kind == 'beep':
        return sq(990 if p else 1320, 0.022, 0.5) * dec(0.022, 60) * 0.05
    if kind == 'buzz':
        x = sq(120, 0.14, 0.3) * 0.5 + hp(noise(0.14), 3000) * (_rs.rand(int(0.14 * SR)) > 0.9)
        return x * dec(0.14, 12) * 0.05
    if kind == 'creak':
        d = 0.8; f = 260 + 220 * T(d) / d + 25 * np.sin(T(d) * 60)
        return sq(f, d, 0.15) * np.sin(np.pi * T(d) / d) * 0.06
    if kind == 'thud':
        return (sine(62, 0.4) * dec(0.4, 9) + lp(noise(0.4), 300) * dec(0.4, 20)) * 0.6
    if kind == 'scurry':
        out = np.zeros(int(0.4 * SR))
        for k in range(9):
            _add(out, k * 0.04, hp(noise(0.012), 1500) * dec(0.012, 300), 0.4)
        return out * 0.5
    if kind == 'slam':
        x = lp(noise(0.5), 1500) * dec(0.5, 14) + sine(55, 0.5) * dec(0.5, 6)
        return _echo(x, ((0.09, 0.5), (0.2, 0.3), (0.33, 0.15))) * 0.9
    if kind == 'chime':
        d = 2.2
        return sum(sine(f, d) * dec(d, k) * g for f, k, g in ((1568, 2.2, 0.5), (2349, 3.0, 0.3), (3136, 4.0, 0.2), (4186, 6, 0.1))) * 0.35
    if kind == 'whisper':
        d = 1.2
        return bp(noise(d), 600, 2400) * (T(d) / d) ** 2 * 0.12
    if kind in ('boing', 'hop'):
        d = 0.07; f = 220 + 400 * T(d) / d
        return sq(f, d, 0.25) * dec(d, 25) * (0.06 if kind == 'boing' else 0.04)
    if kind == 'boop':
        return sine(660, 0.12) * dec(0.12, 25) * 0.15
    if kind == 'paper':
        d = 0.25
        return bp(noise(d), 2000, 7000) * (0.5 + 0.5 * np.sin(T(d) * 90)) * dec(d, 8) * 0.12
    if kind == 'hit':
        d = 1.6
        return (sine(44, d) * dec(d, 2.5) + lp(noise(d), 200) * dec(d, 6)) * 0.9
    if kind == 'drip':
        d = 0.08; f = 1500 - 700 * T(d) / d
        return _echo(sine(f, d) * dec(d, 50), ((0.11, 0.4), (0.24, 0.2), (0.4, 0.1))) * 0.18
    if kind == 'clank':
        d = 0.5
        return sum(sine(f, d) * dec(d, k) for f, k in ((520, 9), (1340, 12), (2210, 16))) * 0.12
    if kind == 'reveal':
        d = 2.4
        x = (sq(mtof(57), d, 0.25) + sq(mtof(58), d, 0.25) + sq(mtof(45), d, 0.5)) * dec(d, 1.4) * 0.07
        return x + sine(38, d) * dec(d, 1.6) * 0.9 + lp(noise(d), 500) * dec(d, 4) * 0.3
    if kind == 'static':
        return hp(noise(0.35), 800) * dec(0.35, 6) * 0.12
    if kind == 'crt':
        d = 4.0
        return sine(7800, d) * 0.004 + bp(noise(d), 3000, 6000) * 0.01
    if kind == 'switch':
        return _ps(hp(noise(0.02), 2000) * dec(0.02, 150), sine(140, 0.06) * dec(0.06, 50)) * 0.5
    if kind == 'key':
        return _ps(hp(noise(0.012), 3000) * dec(0.012, 250), sine(210, 0.05) * dec(0.05, 70) * 0.6, sine(4200, 0.01) * 0.2) * 0.35
    return np.zeros(1)


def _note(buf, t, m, d, kind='sq', g=0.1, duty=0.25, rel=12, vib=0.0):
    f = mtof(m)
    if vib:
        f = f * (1 + vib * np.sin(_T(d) * 2 * np.pi * 5.5))
    if kind == 'sq':
        x = _sq(f, d, duty)
    elif kind == 'tri' and np.isscalar(f):
        x = _tri(f, d)
    else:
        x = _sine(f, d)
    a = np.minimum(1, _T(d) / 0.008) * np.exp(-_T(d) * rel / max(d, 0.05) * 0.25)
    rl = min(len(a), int(0.02 * SR))
    a[len(a) - rl:] *= np.linspace(1, 0, rl)
    _add(buf, t, x * a, g)


def _music(buf, style, a, b, root):
    """Chiptune sections. root = semitone shift from D minor (vary it per episode)."""
    if style == 'curious':             # melancholic, curious: D minor 92 bpm, triangle arps + thin square lead
        bt = 60 / 92
        chords = [(50, 53, 57), (46, 50, 53), (41, 45, 48), (45, 49, 52)]
        mel = [74, 77, 81, 79, 77, 76, 74, None, 72, 74, 76, 77, 76, None, 69, None]
        k = 0
        while a + k * bt / 2 < b - 0.05:
            t = a + k * bt / 2
            ch = chords[(k // 16) % 4]
            _note(buf, t, ch[k % 3] - 12 + root, bt / 2 * 0.95, 'tri', 0.10, rel=6)
            if k % 2 == 0 and k >= 8:
                m = mel[(k // 2) % 16]
                if m:
                    _note(buf, t, m + root, bt * 0.9, 'sq', 0.025, duty=0.125, rel=5, vib=0.004)
            k += 1
    elif style == 'box':               # cute music box (major), quiet
        t, i = a, 0
        box = [84, 88, 91, 88, 86, 89, 93, 89, 84, 88, 91, 96]
        while t < b - 0.05:
            _note(buf, t, box[i % len(box)] + root, 0.35, 'tri', 0.035, rel=18)
            t += 0.3; i += 1
    elif style == 'dark':              # minor, slow 70 bpm, heavy sine bass, detuned held chord, minor-second sting
        bt = 60 / 70
        bass = [38, 38, 34, 33]
        k = 0
        while a + k * bt < b - 0.05:
            t = a + k * bt
            m = bass[(k // 4) % 4] + root
            _note(buf, t, m, bt * 0.95, 'sine', 0.30, rel=4)
            _note(buf, t, m + 12, bt * 0.5, 'sq', 0.03, duty=0.5, rel=10)
            if k % 8 == 0:
                for mm in (50, 53, 57):
                    _note(buf, t, mm + root, min(bt * 7.5, b - t), 'sq', 0.010, duty=0.5, rel=0.5, vib=0.003)
            if k % 8 == 6:
                _note(buf, t, 81 + root, bt * 1.5, 'sq', 0.018, duty=0.125, rel=3, vib=0.01)
                _note(buf, t + bt * 0.75, 82 + root, bt * 1.2, 'sq', 0.014, duty=0.125, rel=3, vib=0.01)
            k += 1
    # 'silence' and 'cut': nothing


def _ambience(buf, kind, a, b):
    d = b - a
    if d <= 0.05:
        return
    T = _T(d)
    f = np.minimum(1, np.minimum(T / 0.6, (d - T) / 0.5))
    if kind == 'wind':
        w = lp(_noise(d), 500) * (0.5 + 0.35 * np.sin(T * 0.7) + 0.15 * np.sin(T * 2.3))
        w += bp(_noise(d), 900, 1800) * 0.15 * (0.5 + 0.5 * np.sin(T * 0.37))
        _add(buf, a, w * f, 0.35)
    elif kind in ('hum', 'muffled'):
        h = _sine(50, d) * 0.6 + _sine(100, d) * 0.3 + _sq(150, d, 0.5) * 0.02 + lp(_noise(d), 250) * 0.5
        _add(buf, a, h * f, 0.08)
    elif kind == 'rain':
        _add(buf, a, hp(_noise(d), 1500) * 0.25 * f, 0.3)
    elif kind == 'forest':
        _add(buf, a, lp(_noise(d), 900) * (0.4 + 0.2 * np.sin(T * 0.5)) * f, 0.25)
    # 'none': silence


def soundtrack(sound, starts, durs, events, total):
    """Builds (bed, dry) at 48 kHz from the episode's SOUND description and the recorded events.

    SOUND = {
      "surface":  [per scene: "snow" | "tile" | "wood" | "stone"],          (footsteps)
      "ambience": [per scene: "wind" | "hum" | "muffled" | "rain" | "forest" | "none"],
      "music":    [(scene, t, "curious" | "box" | "dark" | "silence" | "cut"), ...]  each runs until the next;
                  "cut" silences music, ambience and sound effects (voice, keys and drips stay),
      "root":     semitone shift of the music (vary from one episode to the next, e.g. -3..+4),
    }
    'muffled' scenes are low-passed (only breath and drips stay clear)."""
    N = int(total * SR) + SR
    bed, dry = np.zeros(N), np.zeros(N)
    root = int(sound.get("root", 0))
    secs = sorted((starts[s] + t, st) for s, t, st in sound.get("music", []))
    cut_at = None
    for i, (a, st) in enumerate(secs):
        b = secs[i + 1][0] if i + 1 < len(secs) else total
        if st == 'cut' and cut_at is None:
            cut_at = a
        _music(bed, st, a, b, root)
    amb = sound.get("ambience", [])
    for i, k in enumerate(amb[:len(starts)]):
        _ambience(bed, k, starts[i], starts[i] + durs[i])
    for (s, t, kind, p) in events:
        at = starts[s] + t
        if kind == 'breath':
            d = max(0.1, starts[s] + durs[s] - at)
            env = np.maximum(0, np.sin(_T(d) * 2 * np.pi * 0.42)) ** 2
            _add(dry, at, bp(_noise(d), 300, 1100) * env * 0.10)
        elif kind in ('drip', 'key'):
            _add(dry, at, sfx(kind, p))
        else:
            _add(bed, at, sfx(kind, p))
    q = SR // 4
    for i, k in enumerate(amb[:len(starts)]):
        if k != 'muffled':
            continue
        m0, m1 = int(starts[i] * SR), int((starts[i] + durs[i]) * SR)
        a0, a1 = max(0, m0 - q), min(N, m1 + q)
        seg = bed[a0:a1].copy()
        mf = lp(lp(seg, 500), 500) * 1.6
        ramp = np.ones(len(seg))
        ramp[:m0 - a0] = np.linspace(0, 1, m0 - a0)
        ramp[len(seg) - (a1 - m1):] = np.linspace(1, 0, a1 - m1)
        bed[a0:a1] = seg * (1 - ramp) + mf * ramp
    if cut_at is not None:
        bed[int(cut_at * SR):] = 0
    return bed[:int(total * SR)], dry[:int(total * SR)]


def mix_with_voice(voice, bed, dry):
    """Voice on top; music, ambience and effects ducked under it (about -55 %)."""
    n = len(voice)
    bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]
    dry = np.pad(dry, (0, max(0, n - len(dry))))[:n]
    env = lp(np.abs(voice), 6)
    env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1)
    out = voice + bed * (1 - 0.55 * env) * 0.55 + dry * 0.8
    return out / max(1e-6, np.abs(out).max()) * 0.95
