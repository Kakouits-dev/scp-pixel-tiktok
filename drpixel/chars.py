"""Characters: Dr Pixel (full body + portrait), patient Leo, nurse."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import P, OUT, new, outline, rgba, mix


def limb(d, x0, y0, a1, l1, a2, l2, w, col, col_d=None):
    """Two-segment limb; angles in degrees, 90 = straight down. Returns end point."""
    x1 = x0 + math.cos(math.radians(a1)) * l1
    y1 = y0 + math.sin(math.radians(a1)) * l1
    x2 = x1 + math.cos(math.radians(a1 + a2)) * l2
    y2 = y1 + math.sin(math.radians(a1 + a2)) * l2
    for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2)):
        d.line([ax, ay, bx, by], fill=rgba(col), width=w)
        r = (w - 1) / 2
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=rgba(col))
    if col_d:  # shade line along the underside
        d.line([x0 - 1, y0 + 1, x1 - 1, y1 + 1], fill=rgba(col_d), width=1)
    return (x1, y1), (x2, y2)


# ---------------------------------------------------------------- DOCTOR
ARM = {  # (shoulder angle, elbow bend) for the FRONT arm (facing right)
    'down': (95, -8), 'swing_f': (60, -30), 'swing_b': (120, 10),
    'steth': (40, -95), 'point': (-20, -5), 'cast': (35, -40), 'coffee': (70, -150),
    'wave': (-38, -42), 'thumb': (20, -110), 'clip': (75, -85), 'run_f': (30, -70), 'run_b': (140, -60),
    'stretch': (-55, -25),
}

# Tête et accessoires du sprite, dessinés pixel par pixel (une lettre = une couleur)
PIX = {
    'A': (48, 40, 48), 'B': (74, 62, 64), 'C': (108, 94, 90), 'D': (148, 134, 126), 'E': (192, 180, 168),        # cheveux
    'a': (98, 92, 100), 'b': (140, 134, 138), 'c': (186, 180, 180), 'd': (226, 222, 218),                        # tempes grises
    'K': (38, 38, 54), 'k': (60, 64, 80), 'x': (92, 100, 120),                                                    # bandeau, tubes
    'm': (138, 148, 176), 'M': (190, 200, 218), 'N': (228, 234, 244), 'W': (250, 252, 255),                       # argent
    'h': (92, 136, 180), 'g': (142, 196, 232), 'G': (190, 230, 255),                                              # miroir
    '0': (104, 54, 58), '1': (154, 90, 76), '2': (198, 132, 98), '3': (236, 184, 140), '4': (250, 212, 176), '5': (255, 234, 206),
    'r': (240, 164, 132), 'F': (30, 27, 46), 'w': (240, 244, 248), 'l': (196, 222, 236), 'P': (12, 10, 20), 'i': (52, 122, 128),
    'U': (56, 40, 44), 'u': (88, 66, 58), 'v': (124, 96, 82), 'V': (166, 138, 116),                               # moustache
    'L': (176, 98, 84), 'O': (74, 18, 36), 'T': (238, 234, 226), 'R': (226, 58, 70), 'S': (160, 32, 52),
    'p': (66, 36, 34), 'q': (104, 56, 40), 's': (142, 84, 54), 't': (186, 122, 78), 'y': (240, 200, 96),          # cuir, laiton
    'n': (70, 110, 220), 'z': (196, 196, 204),
}
TETE = ("............DEEE......",
        "......CDDDDDDEEEED....",
        "....CDDEEDDDCCDDDEE...",
        "...CDDDCCDDCCMNNM.E...",
        "..CDDCCDDCCBMNGGWN....",
        "..CDCCDDCBCBMNGgWNm...",
        "..BCCCCCBBBAMMgWhNm...",
        "..BBCCBBBKKKKMghhNm...",
        "..KKkxxkkKKKKKMNNm....",
        "..bccdcbB13444v444....",
        "..abccdb3uuuv4uuu3....",
        "..abcbb3FFFFFF4FFFF...",
        "..a32FFFFwwiPF5FwPF...",
        "..b312b3FwwiPF54wPF...",
        "...42233FFFFFF454FF...",
        "....223rr33344r554....",
        "....1233uuvvvv24uuu...",
        ".....12uuvVVvvuuvvu...",
        ".....112uU3LL4Uuu.....",
        "......1122344433......",
        ".......112233321......",
        ".........1111.........")
YEUX = {'ferme': {12: "..a32FFFF3333F5F3FF...", 13: "..b312b3F1111F54FFF..."},
        'grand': {12: "..a32FFFFwwPwF5FPwF...", 13: "..b312b3FwwPwF54PwF..."},
        'eclat': {12: "..a32FFFFWWGPF5FWPF...", 13: "..b312b3FWGwPF54GPF..."}}
BOUCHES = {'neutral': {},
           'smile': {15: "....223rrr3344r554....", 18: ".....112uO3333Ouu.....", 19: "......112SLLS433......"},
           'open': {9: "..bccdcbuuuv4uuu44....", 10: "..abccdb3334444433....", 18: ".....112uUOOO4Uuu.....", 19: "......1123OSO433......", 20: ".......112344321......"},
           'yawn': {9: "..bccdcbuuuv4uuu44....", 10: "..abccdb3334444433....", 18: ".....112uOOOOOUuu.....", 19: "......112OSSSO33......", 20: ".......112OOO321......"}}
SACOCHE = ("...pppp...",
           "..p....p..",
           ".qqqqqqqq.",
           "qstttttssq",
           "qsssyysssq",
           "qssswwsssq",
           "qsswRRwssq",
           "qqqswwsqqq",
           ".qqqqqqqq.")
PORTE_BLOC = ("...zMMz..",
              "ssszmmzss",
              "sWWWWWWNs",
              "sWnnnnWNs",
              "sWWWWWWNs",
              "sWzzzzzNs",
              "sWWWWWWNs",
              "sWzzzWWNs",
              "sNNNNNNNs",
              "qqqqqqqqq")
TASSE = ("WWWWN..", "RRRRSNN", "WWWWN.N", "WWWWNNN", ".NNNM..")


def pixels(rows, table=PIX):
    """Petite image à partir de lignes de texte (une lettre de PIX par pixel, « . » = vide)."""
    im = new(max(len(r) for r in rows), len(rows)); px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in table:
                px[x, y] = rgba(table[ch])
    return im


def _deux(x, y, a1, l1, a2, l2):
    x1, y1 = x + math.cos(math.radians(a1)) * l1, y + math.sin(math.radians(a1)) * l1
    return (x1, y1), (x1 + math.cos(math.radians(a1 + a2)) * l2, y1 + math.sin(math.radians(a1 + a2)) * l2)


def _genou(hx, hy, fx, fy, l):
    dx, dy = fx - hx, fy - hy; m = max(math.hypot(dx, dy), 1e-3)
    h = math.sqrt(max(l * l - min(m, 2 * l - .01) ** 2 / 4, 0))
    return hx + dx / 2 + dy / m * h, hy + dy / 2 - dx / m * h


def _pied(ph, run):
    """Position du pied dans le cycle (x, hauteur, inclinaison) : posé sur 26 px de marche, donc il ne glisse pas."""
    s, ph = 6.5 * (1.3 if run else 1), ph % 1
    if ph < .5:
        u = ph / .5
        return s * (1 - 2 * u), 0.0, (-14 * (1 - u / .18) if u < .18 else (26 * (u - .72) / .28 if u > .72 else 0))
    u = (ph - .5) / .5
    return (-s + 2 * s * u * u * (3 - 2 * u), (7 if run else 4.2) * math.sin(math.pi * min(1, u * 1.05)) ** .9,
            34 * (1 - u) ** 1.4 * (1 if u < .8 else .6) - 14 * max(0, (u - .6) / .4))


@lru_cache(maxsize=512)
def _corps(phase, run, front, back, bob, charge, souffle, tenue='blouse', couleurs=None):
    """Corps en volumes (jambes, veste, manches, mains), réduit à 36x66 pixels en cinq tons par matière.
    Rend l'image, le numéro de volume de chaque pixel, et les points d'attache.
    tenue 'blouse' (le docteur) ou 'uniforme' (veste courte et gilet) ; couleurs = (veste, pantalon, peau) pour l'uniforme."""
    from sculpt import fondre as _min, creuser as _max, tige as _tige, oeuf as _oeuf, boule as _boule, rampe
    from face import RAMPES, PEAU
    F, SS, W_, H_, cx = np.float32, 4, 36, 66, 17
    c = 0 if phase is None else math.cos(phase * 2 * math.pi)
    bas = bob + (0 if phase is None else abs(c) - .2)              # il se tasse quand le talon touche le sol
    n = (-1.6, 0, 0) if phase is None else _pied(phase, run)
    f = (2.4, 0, 0) if phase is None else _pied(phase + .5, run)
    up, hy = 2 + bas + .7 * souffle, 45 + min(bas, 1.5)
    fa = ARM[front] if isinstance(front, str) else front
    ba = (-125, 25) if back == 'stretch' else (ARM[back] if isinstance(back, str) else back)
    if phase is not None and front == 'down':
        amp = 9 if charge else (40 if run else 26)
        fa = (92 - amp * c, -12 - (4 if charge else (70 if run else 22)) * max(0, c if not run else 1))
    if back == 'down':
        ba = (99, -14) if phase is None else (94 + (40 if run else 26) * c, -12 - (70 if run else 22) * (1 if run else max(0, -c)))
    (ex, ey), (hx, hyy) = _deux(cx + 5, up + 24, fa[0], 9, fa[1], 8)
    if max(hx, ex) > 31.5:                                         # bras tendu vers nous : raccourci pour rester dans l'image
        k = 9.5 / (max(hx, ex) - cx - 5)
        (ex, ey), (hx, hyy) = _deux(cx + 5, up + 24, fa[0], 9 * k, fa[1], 8 * k)
    (bx, by_), (bhx, bhy) = _deux(cx - 6, up + 24, ba[0], 9, ba[1], 8)
    pan = 0 if phase is None else (2.2 if run else 1.3) * math.sin(phase * 2 * math.pi - .6)     # la blouse suit avec un retard
    ecart = 0 if phase is None else min(1.2, abs(n[0] - f[0]) / 13)
    px, py = np.meshgrid(np.arange(W_ * SS), np.arange(H_ * SS))
    X, Y = ((px + .5) / SS).astype(F).ravel(), ((py + .5) / SS).astype(F).ravel()

    def formes(x, y, z):
        A = []
        for (p, hipx, zz) in ((n, cx - 1.6, 2.2), (f, cx + 1.8, -2.2)):
            fx, fy = cx - .2 + p[0], 61.2 - p[1]
            kx, ky = _genou(hipx, hy, fx, fy, 8.6 if phase is not None else 8.2)
            A.append(_min(_tige(x, y, z, (hipx, hy, zz), (kx, ky, zz + .3), 2.9, 2.45), _tige(x, y, z, (kx, ky, zz + .3), (fx, fy, zz), 2.4, 2.15), .8))
            ca, sa = math.cos(math.radians(p[2])), math.sin(math.radians(p[2]))
            u, v = (x - fx) * ca + (y - fy) * sa, -(x - fx) * sa + (y - fy) * ca
            A.append(np.maximum(_min(_oeuf(u, v, z, (1.1, 1.2, zz), (3.6, 1.75, 2.1)), _oeuf(u, v, z, (-.6, .6, zz), (2.2, 2.0, 2.0)), .8), v - 2.35))
        A.append(_oeuf(x, y, z, (cx + .4, up + 33, -.4), (6.3, 13.5, 4.0)))
        t = np.clip((y - (up + 22)) / 25, 0, 1)
        ax = cx - .2 + pan * t ** 2.2
        if tenue == 'blouse':
            rx, rz = 6.7 + .5 * np.sin(t * math.pi) + (2.3 + .9 * ecart) * t ** 2, 4.6 + 1.3 * t
            ourlet = 49.6 + bas * .6 + .5 * np.sin((x - ax) * .55)
        else:
            rx, rz, ourlet = 6.9 + .3 * np.sin(t * math.pi) - .5 * t ** 2, 4.8 + .1 * t, 46.4 + bas * .6
        d = (np.sqrt(((x - ax) / rx) ** 2 + (z / rz) ** 2) - 1) * np.minimum(rx, rz) * .85
        d = np.maximum(d, y - ourlet)
        d = _min(_max(d, (up + 23.5) - y, 3.), _oeuf(x, y, z, (cx - .1, up + 25.2, -.2), (8.0, 4.6, 4.9)), 2.4)
        xo = cx + 2.9 + pan * t ** 2.2 * .8 + .25 * np.sin(y * .2)
        demi = np.interp(y, (up + 19, up + 22, up + 34.5, up + 37.5, up + 48), (3.4, 3.1, .55, .35, 1.9 + 2.2 * ecart))
        A.append(np.maximum(d, np.minimum(demi - np.abs(x - xo), z - .5)) if tenue == 'blouse' else d)
        A.append(_min(_tige(x, y, z, (cx - 6, up + 24.4, 2.2), (bx, by_, 3.6), 2.55, 2.3), _tige(x, y, z, (bx, by_, 3.6), (bhx, bhy, 4.0), 2.25, 2.15), .7))
        A.append(_oeuf(x, y, z, (bhx + .2, bhy + 1.4, 4.0), (1.55, 2.0, 1.4)))
        A.append(_min(_tige(x, y, z, (cx + 5, up + 24.4, 2.6), (ex, ey, 5.6), 2.5, 2.3), _tige(x, y, z, (ex, ey, 5.6), (hx, hyy, 6.6), 2.25, 2.1), .7))
        a = math.radians(fa[0] + fa[1]); ux, uy = math.cos(a), math.sin(a)
        A.append(_min(_boule(x, y, z, (hx + ux * 1.5, hyy + uy * 1.5, 6.7), 1.75),
                      _tige(x, y, z, (hx + ux * 1.2, hyy + uy * 1.2, 7.4), (hx + ux * 2.2 + uy * 1.3, hyy + uy * 2.2 - ux * 1.3, 7.6), .75, .6), .5))
        A.append(_tige(x, y, z, (cx + 1, up + 17, 0), (cx + .8, up + 23, -.2), 2.7, 2.9))
        if tenue != 'blouse':                                      # gilet pare-balles, ceinture
            g = np.maximum(d - .9, np.maximum(np.abs(x - cx - .6) - 5.4 - .8 * np.clip((y - up - 27) / 6, 0, 1), np.maximum(up + 22.6 - y, y - (up + 37.5))))
            A.append(g)
            A.append(np.maximum(d - .5, np.abs(y - (up + 41.5)) - 1.1))
        return A
    blanc = [(74, 82, 122), (128, 140, 172), (176, 188, 210), (214, 221, 235), (240, 243, 249), (250, 251, 254)]
    cuir = [(30, 18, 26), (62, 38, 38), (92, 58, 44), (130, 88, 64), (172, 124, 90)]
    vert = [(12, 50, 64), (20, 84, 94), (30, 124, 126), (46, 160, 154), (84, 192, 178)]
    loin = [(10, 38, 54), (14, 58, 74), (22, 88, 98), (30, 112, 116), (46, 140, 138)]
    peau = RAMPES[PEAU]
    ramp = [vert, cuir, loin, cuir, vert, blanc, blanc, peau, blanc, peau, peau]       # dans l'ordre de formes()
    if tenue != 'blouse':
        cv, cp, ck = couleurs
        ve, pa, bo = rampe(cv, 6, eclat=.22), rampe(cp, 5, eclat=.15), rampe((58, 52, 60), 5, eclat=.2)
        peau = rampe(ck, 7, sombre=(52, 24, 44)) if ck else peau
        ramp = [pa, bo, [tuple(int(v * .78) for v in c) for c in pa], bo, pa, ve, ve, peau, ve, peau, peau, rampe((56, 58, 70), 5, eclat=.2), rampe((40, 36, 46), 5, eclat=.15)]
    z = np.full(X.size, 12., F); act = np.arange(X.size); ok = np.zeros(X.size, bool)
    for _ in range(46):
        d = np.minimum.reduce(formes(X[act], Y[act], z[act]))
        fini = d < .03
        ok[act[fini]] = True
        z[act] -= np.where(fini, 0, d * .8)
        act = act[~fini & (z[act] > -9)]
        if not len(act):
            break
    I = np.nonzero(ok)[0]; x, y, zz = X[I], Y[I], z[I]
    part = np.stack(formes(x, y, zz)).argmin(0)
    N = np.zeros((3, len(I)), F)
    for s in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)):
        N += np.array(s, F)[:, None] * np.minimum.reduce(formes(x + s[0] * .12, y + s[1] * .12, zz + s[2] * .12))
    N /= np.maximum(np.linalg.norm(N, axis=0), 1e-6)
    creux = np.ones(len(I), F)
    for dst, g in ((1.0, .30), (2.4, .34)):
        creux -= np.maximum(dst - np.minimum.reduce(formes(x + N[0] * dst, y + N[1] * dst, zz + N[2] * dst)), 0) / dst * g
    creux = np.clip(creux, 0, 1)
    L = np.array((.42, -.62, .72), F); L /= np.linalg.norm(L)
    vu, tt = np.ones(len(I), F), np.full(len(I), .6, F)
    for _ in range(14):
        d = np.minimum.reduce(formes(x + N[0] * .4 + L[0] * tt, y + N[1] * .4 + L[1] * tt, zz + N[2] * .4 + L[2] * tt))
        vu = np.where(d < .05, 0, vu); tt += np.maximum(d, .35)
    v = .34 * creux + .70 * np.clip((N * L[:, None]).sum(0), 0, 1) * (.35 + .65 * vu) * (.5 + .5 * creux)
    if tenue == 'blouse':
        v = np.where((part == 5) & (x > cx + 2.9) & (y > up + 33), v * .80, v)   # le pan de droite est un peu en retrait

    def blocs(vals, vide):
        a = np.full(X.size, vide, F); a[I] = vals
        return a.reshape(H_, SS, W_, SS).transpose(0, 2, 1, 3).reshape(H_ * W_, -1)
    bp, bv, bz = blocs(part, -1).astype(int), blocs(v, 0), blocs(zz, -99)
    P, T, Z = np.full(H_ * W_, -1), np.zeros(H_ * W_, int), np.full(H_ * W_, -99.)
    for i in np.nonzero((bp >= 0).sum(1) * 2 >= SS * SS)[0]:       # un pixel = la matière majoritaire, au ton moyen
        g = bp[i][bp[i] >= 0]; m = np.bincount(g).argmax(); s = bp[i] == m
        P[i], T[i], Z[i] = m, min(len(ramp[m]) - 1, max(0, int(bv[i][s].mean() * len(ramp[m])))), bz[i][s].mean()
    P, T, Z = P.reshape(H_, W_), T.reshape(H_, W_), Z.reshape(H_, W_)
    trait = np.zeros((H_, W_), bool)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):              # un trait là où un volume passe devant un autre
        nb, nz = np.roll(P, (dy, dx), (0, 1)), np.roll(Z, (dy, dx), (0, 1))
        trait |= (P >= 0) & (nb >= 0) & (nb != P) & (nz - Z > 1.6)
    T = np.where(trait, np.maximum(T - 2, 0), T)
    out = np.zeros((H_, W_, 4), np.uint8)
    for m, r in enumerate(ramp):
        s = P == m
        out[s, :3] = np.array(r, np.uint8)[T[s]]; out[s, 3] = 255
    return out, P, dict(up=up, hx=hx, hy=hyy, cx=cx, pan=pan, c=c)


@lru_cache(maxsize=1024)
def _docteur(phase, run, front, back, blink, mouth, bob, prop, glint, stains, souffle):
    out, P, g = _corps(phase, run, front, back, bob, prop == 'bag', souffle)
    im = Image.fromarray(out.copy()); d = ImageDraw.Draw(im)
    cx, up, hx, hy = g['cx'], int(round(g['up'])), g['hx'], g['hy']
    bal = int(round(g['c'] * .8)) if phase is not None else 0      # balancement des objets qui pendent
    # badge, poche et stylo, stéthoscope
    d.line([cx - 4, up + 26, cx - 4, up + 28], fill=rgba(PIX['R'])); d.line([cx - 5, up + 27, cx - 3, up + 27], fill=rgba(PIX['R']))
    d.line([cx - 5, up + 36, cx - 1, up + 36], fill=rgba((150, 162, 190))); d.line([cx - 4, up + 34, cx - 4, up + 35], fill=rgba(PIX['n']))
    d.point((cx - 4, up + 33), fill=rgba(PIX['N']))
    if stains:
        for (sx, sy) in ((cx - 5, up + 38), (cx - 2, up + 42), (cx + 6, up + 35), (cx - 6, up + 30)):
            d.rectangle([sx, sy, sx + 2, sy + 1], fill=rgba((255, 150, 40))); d.point((sx + 1, sy + 2), fill=rgba((255, 150, 40)))
    d.line([(cx - 2, up + 21), (cx - 1, up + 25), (cx + 1, up + 29)], fill=rgba(PIX['k']))
    d.point([(cx - 2, up + 22), (cx - 1, up + 25)], fill=rgba(PIX['x']))
    if prop == 'steth':
        mx, my = (cx + 6 + hx) / 2, max(up + 27, hy + 5)
        d.line([(cx + 6, up + 21), (cx + 6, up + 24), (mx, my), (hx + 1, hy + 1)], fill=rgba(PIX['k']))
    else:
        d.line([(cx + 6, up + 21), (cx + 5, up + 25), (cx + 4 + bal * .5, up + 30)], fill=rgba(PIX['k']))
        d.point((cx + 5, up + 25), fill=rgba(PIX['x']))
        d.rectangle([cx + 3 + bal, up + 31, cx + 5 + bal, up + 33], fill=rgba(PIX['M']))
        d.point((cx + 3 + bal, up + 31), fill=rgba(PIX['W'])); d.point((cx + 5 + bal, up + 33), fill=rgba(PIX['m']))
    # tête
    rows = list(TETE)
    for i, r in BOUCHES.get(mouth, {}).items():
        rows[i] = r
    yeux = YEUX['ferme'] if blink else (YEUX['eclat'] if glint > 0 else (YEUX['grand'] if mouth == 'open' else {}))
    for i, r in yeux.items():
        rows[i] = r
    im.alpha_composite(pixels(rows), (6, max(0, up - 1)))
    # le bras avant repasse devant la tête et le stéthoscope
    a = np.array(im); m = (P == 8) | (P == 9)
    a[m] = out[m]
    im = Image.fromarray(a)
    X, Y = int(round(hx)), int(round(hy))
    if prop == 'bag':
        im.alpha_composite(pixels(SACOCHE), (max(0, X - 4 + bal), Y + 1))
    elif prop == 'clip':
        im.alpha_composite(pixels(PORTE_BLOC), (max(0, min(27, X - 2)), max(0, Y - 9)))
    elif prop == 'coffee':
        im.alpha_composite(pixels(TASSE), (max(0, min(29, X - 1)), max(0, Y - 5)))
    elif prop == 'pen':
        ImageDraw.Draw(im).line([X, Y, X + 4, Y - 3], fill=rgba(PIX['n'])); ImageDraw.Draw(im).point((X + 4, Y - 3), fill=rgba(PIX['N']))
    elif prop == 'steth':
        dd = ImageDraw.Draw(im)
        dd.rectangle([X, Y - 3, X + 2, Y], fill=rgba(PIX['M'])); dd.point((X, Y - 3), fill=rgba(PIX['W'])); dd.line([X + 2, Y - 2, X + 2, Y], fill=rgba(PIX['m']))
    elif prop is None and phase is None and isinstance(front, str):  # les doigts racontent le geste
        dd = ImageDraw.Draw(im); c1, c2 = rgba(PIX['4']), rgba(PIX['2'])
        if front == 'thumb':
            dd.line([X, Y - 2, X, Y - 4], fill=c1); dd.point((X - 1, Y - 2), fill=c2)
        elif front == 'point':
            dd.line([X + 2, Y - 1, X + 3, Y - 1], fill=c1); dd.point((X + 2, Y), fill=c2)
        elif front == 'wave':
            dd.point([(X - 2, Y - 3), (X, Y - 4), (X + 2, Y - 3), (X - 2, Y - 2), (X, Y - 3), (X + 2, Y - 2)], fill=c1)
    if prop in ('clip', 'coffee', 'bag'):                          # le pouce devant l'objet
        a = np.array(im); m = P == 9
        if prop == 'bag':
            a[m] = out[m]
        else:
            yy, xx = np.nonzero(m)
            for y_, x_ in zip(yy, xx):
                if x_ <= X:
                    a[y_, x_] = out[y_, x_]
        im = Image.fromarray(a)
    return outline(im), (hx, hy)


def doctor(phase=None, run=False, front='down', back='down', blink=False, mouth='neutral',
           bob=0, prop=None, glint=0.0, stains=False, breath=0):
    """Facing right. 36x66 canvas, feet bottom at y=63. Returns outlined RGBA and the front hand position.
    Même personnage qu'en gros plan (face.py). Le cycle de marche avance de 26 px : phase = x / 26, sans glisser.
    breath = 1 : fin de l'expiration (fx.doctor s'en occupe tout seul quand il est à l'arrêt)."""
    def bras(a):
        return a if isinstance(a, str) else (round(a[0] / 2) * 2, round(a[1] / 2) * 2)
    img, main = _docteur(None if phase is None else round((phase % 1) * 16) % 16 / 16, bool(run), bras(front), bras(back), bool(blink),
                         mouth, int(bob), prop, 1.0 if glint > 0 else 0.0, bool(stains), int(breath))
    return img.copy(), main


# ---------------------------------------------------------------- AGENT DE LA FONDATION (figurant)
CASQUE = (".......HHHHHH.........",
          "....HHHJJJJHHHH.......",
          "...HHJJJJJHHHHHH......",
          "..HHJJJJHHHHHHHHH.....",
          "..HHJJHHHHHHHHHjj.....",
          "..HHHHHHHHHHHHjjj.....",
          "..HHHHHHHHHHjjjjj.....",
          "..jHHHHHHHjjjjjjj.....",
          "..QQQQQQQQQQQQQQQQ....",
          "..jjjj1QQQQQQQQQQQQQ..",
          "..jjj1222222222222....",
          "..jjj23uuuu333uuu4....",
          "..jj2333wwi3344wi4....",
          "..jQ2333wwP3445wP4....",
          "...Qr2333333344554....",
          "...Q.233rr33334455....",
          "....Q23333333332......",
          "....Q123331LLL34......",
          ".....Q1233344443......",
          ".....1Q12333333.......",
          "......1QQQ1112........",
          ".........1QQ..........")
YEUX_AGENT = {True: {12: "..jj23333333344334....", 13: "..jQ23331113341134...."}}
CRI = {16: "....Q23331OOO132......", 17: "....Q1231OTTO134......", 18: ".....Q121OSSO143......", 19: ".....1Q1213331........"}
TORCHE = ("KKkkkxQ", "KKkkkxY", "KKkkkxY", "KKKKKkQ")


@lru_cache(maxsize=1024)
def _agent(phase, run, front, back, blink, mouth, bob, prop, couleur, pantalon, peau, souffle):
    from sculpt import rampe
    out, P, g = _corps(phase, run, front, back, bob, prop is not None, souffle, 'uniforme', (couleur, pantalon, peau))
    im = Image.fromarray(out.copy()); d = ImageDraw.Draw(im)
    cx, up, X, Y = g['cx'], int(round(g['up'])), int(round(g['hx'])), int(round(g['hy']))
    d.rectangle([cx - 3, up + 26, cx + 1, up + 27], fill=rgba(PIX['N'])); d.point((cx + 1, up + 27), fill=rgba(PIX['m']))      # écusson
    d.line([cx - 3, up + 32, cx - 1, up + 32], fill=rgba((38, 38, 48))); d.line([cx + 2, up + 32, cx + 4, up + 32], fill=rgba((38, 38, 48)))
    d.point((cx + 1, up + 41), fill=rgba(PIX['y']))
    r = rampe(couleur, 6, eclat=.25)
    tab = {**PIX, 'H': r[3], 'J': r[5], 'j': r[2], 'Q': (34, 32, 42)}
    if peau:
        q = rampe(peau, 7, sombre=(52, 24, 44))
        tab.update({'0': q[1], '1': q[2], '2': q[3], '3': q[4], '4': q[5], '5': q[6], 'r': mix(q[4], (226, 120, 96), .3), 'L': mix(q[3], (150, 60, 60), .5), 'i': (104, 66, 38)})
    rows = list(CASQUE)
    for i, v in {**(YEUX_AGENT[True] if blink else {}), **(CRI if mouth == 'open' else {})}.items():
        rows[i] = v
    im.alpha_composite(pixels(rows, tab), (6, max(0, up - 1)))
    a = np.array(im); m = (P == 8) | (P == 9)
    a[m] = out[m]
    full = new(46, 66); full.alpha_composite(Image.fromarray(a), (0, 0))
    if prop == 'torche':
        full.alpha_composite(pixels(TORCHE, {**PIX, 'Q': (34, 32, 42), 'Y': (255, 240, 190)}), (min(38, X), Y - 2))
        ImageDraw.Draw(full).rectangle([X + 1, Y - 2, X + 2, Y + 1], fill=rgba(tab['3']))
    return outline(full), (min(38, X) + 7, Y)


def agent(couleur=(62, 80, 122), pantalon=(44, 52, 80), peau=None, phase=None, run=False, front=(10, -14), back='down', blink=False,
          mouth='neutral', bob=0, prop='torche', breath=0):
    """Agent de la Fondation tourné vers la droite, animé comme le docteur (mêmes pieds à y = 63, toile de 46x66).
    couleur / pantalon = uniforme, peau = teinte (None = claire), front = pose ARM ou (épaule, coude), prop = 'torche' ou None,
    mouth = 'neutral' ou 'open'. Rend (image, bout de la torche). En gros plan : face.visage(perso=face.AGENT, ...)."""
    def bras(a):
        return a if isinstance(a, str) else (round(a[0] / 2) * 2, round(a[1] / 2) * 2)
    img, main = _agent(None if phase is None else round((phase % 1) * 16) % 16 / 16, bool(run), bras(front), bras(back), bool(blink), mouth,
                       int(bob), prop, tuple(couleur), tuple(pantalon), None if peau is None else tuple(peau), int(breath))
    return img.copy(), main


# ---------------------------------------------------------------- PORTRAIT
def portrait(brow='neutral', blink=False, mouth='neutral', glint=-1.0, bubble=None, light='jour', yaw=.62, look=(0.0, 0.0), **reglages):
    """Buste du docteur (100 px de large, tourné vers la droite), à poser à x = (W - 100) // 2 - 4, y = H - 142 :
    il descend jusqu'en bas de l'écran. Pour un vrai passage sur son visage, préférer fx.closeup(), bien plus fort.
    brow raise|frown|neutral, mouth neutral|smile|open|yawn, glint 0..1 (éclat des verres), bubble '!'|'?'."""
    import face
    h = dict(sourcils=.75 if brow == 'raise' else 0.0, colere=1.0 if brow == 'frown' else 0.0,
             bouche={'open': .62, 'yawn': 1.0}.get(mouth, 0.0), sourire=1.0 if mouth == 'smile' else 0.0,
             plisse=.6 if mouth == 'smile' else 0.0, paupieres=0.0 if blink else (1.0 if brow == 'raise' else .8))
    if glint >= 0:
        h['eclat'] = -.75 + 1.5 * glint
    h.update(face.LUMIERES[light] if isinstance(light, str) else light)
    h.update(reglages)
    img = face.visage(scale=27.0, w=100, h=150, ox=44, oy=48, yaw=yaw, carrure=.70, regard=look, contour=OUT[:3], **h)
    if bubble:
        out = new(130, 150)
        out.alpha_composite(img, (0, 0))
        out.alpha_composite(face.bulle(bubble), (88, 0))
        return out
    return img


# ---------------------------------------------------------------- PATIENT (Leo)
def patient(pose='stand', phase=None, arm='hold', face='pain', blink=False, cast=0.0, bob=0):
    """Facing LEFT natively drawn facing right then mirrored by caller as needed.
    pose: stand | sit. cast: 0..1 portion of forearm covered by cast."""
    img = new(34, 60)
    d = ImageDraw.Draw(img)
    cx = 16
    by = 6 + bob
    if pose == 'stand':
        if phase is not None:
            s = math.sin(phase * 2 * math.pi)
            la, lb = 90 - s * 22, 90 + s * 22
        else:
            la = lb = 90
        for (hipx, ang, col) in ((cx - 2, lb, P['jean_d']), (cx + 2, la, P['jean'])):
            _, (fx, fy) = limb(d, hipx, by + 34, ang, 8, 0, 8, 5, col)
            d.rectangle([fx - 2, fy - 1, fx + 4, fy + 2], fill=rgba(P['snk']))
            d.line([fx - 2, fy + 2, fx + 4, fy + 2], fill=rgba((200, 60, 60)))
    else:  # sitting, legs forward/down
        for (hipx, col, dy) in ((cx - 1, P['jean_d'], 0), (cx + 2, P['jean'], 1)):
            d.line([hipx, by + 34, hipx + 8, by + 34 + dy], fill=rgba(col), width=5)
            d.line([hipx + 8, by + 34 + dy, hipx + 8, by + 46], fill=rgba(col), width=5)
            d.rectangle([hipx + 6, by + 46, hipx + 12, by + 49], fill=rgba(P['snk']))
    # back arm
    limb(d, cx - 4, by + 21, 100, 7, -10, 7, 4, P['hood_d'])
    # hoodie body
    d.rounded_rectangle([cx - 7, by + 18, cx + 7, by + 36], radius=3, fill=rgba(P['hood']))
    d.rectangle([cx - 7, by + 18, cx - 4, by + 36], fill=rgba(P['hood_d']))
    d.rectangle([cx - 2, by + 28, cx + 5, by + 32], fill=rgba(P['hood_d']))  # pocket
    d.line([cx + 1, by + 19, cx + 1, by + 25], fill=rgba((255, 230, 200)))  # string
    d.line([cx + 3, by + 19, cx + 3, by + 24], fill=rgba((255, 230, 200)))
    # head
    hx0, hy0 = cx - 6, by + 4
    d.rectangle([cx - 1, by + 15, cx + 3, by + 18], fill=rgba(P['skin_d']))
    d.rounded_rectangle([hx0, hy0, hx0 + 12, hy0 + 13], radius=4, fill=rgba(P['skin_l']))
    d.rectangle([hx0 + 12, hy0 + 6, hx0 + 13, hy0 + 8], fill=rgba(P['skin_l']))
    d.rectangle([hx0 + 2, hy0 + 6, hx0 + 3, hy0 + 8], fill=rgba(P['skin']))
    # hair + backwards cap
    d.rectangle([hx0 - 1, hy0 + 2, hx0 + 3, hy0 + 8], fill=rgba(P['hair2']))
    d.rounded_rectangle([hx0 - 1, hy0 - 3, hx0 + 12, hy0 + 3], radius=3, fill=rgba(P['cap']))
    d.rectangle([hx0 - 4, hy0 + 1, hx0, hy0 + 3], fill=rgba(P['cap_d']))  # visor backwards
    d.line([hx0 + 2, hy0 - 2, hx0 + 9, hy0 - 2], fill=rgba((110, 130, 220)))
    # eyes
    ey = hy0 + 6
    if blink or face == 'pain':
        d.line([hx0 + 7, ey + 1, hx0 + 8, ey + 1], fill=rgba(OUT[:3]))
        d.line([hx0 + 10, ey + 1, hx0 + 11, ey + 1], fill=rgba(OUT[:3]))
        if face == 'pain':
            img.putpixel((hx0 + 7, ey), rgba(OUT[:3]))
            img.putpixel((hx0 + 11, ey), rgba(OUT[:3]))
    else:
        d.rectangle([hx0 + 8, ey, hx0 + 8, ey + 1], fill=rgba(OUT[:3]))
        d.rectangle([hx0 + 11, ey, hx0 + 11, ey + 1], fill=rgba(OUT[:3]))
    # mouth
    my = hy0 + 10
    if face == 'pain':
        d.line([hx0 + 8, my + 1, hx0 + 11, my], fill=rgba(P['red_d']))
    elif face == 'happy':
        d.rectangle([hx0 + 8, my, hx0 + 11, my + 1], fill=rgba(P['red_d']))
        img.putpixel((hx0 + 7, my - 1), rgba(P['red_d']))
    else:
        d.line([hx0 + 9, my, hx0 + 11, my], fill=rgba(P['skin_d']))
    # blush
    img.putpixel((hx0 + 6, hy0 + 8), rgba((240, 150, 140)))
    # front arm (injured right arm, toward viewer side)
    arms = {'hold': (60, -80), 'out': (20, -10), 'wave': (-45, -25), 'sling': (75, -110), 'down': (95, -5)}
    a = arms[arm]
    (ex, ey2), (hx, hy) = limb(d, cx + 4, by + 21, a[0], 7, a[1], 7, 4, P['hood'])
    # forearm: cast overlay
    if cast > 0:
        k = min(1.0, cast)
        fx = ex + (hx - ex) * k
        fy = ey2 + (hy - ey2) * k
        d.line([ex, ey2, fx, fy], fill=rgba(P['cast']), width=5)
    d.ellipse([hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5], fill=rgba(P['skin_l']))
    if arm == 'sling':
        d.line([(cx + 5, by + 18), (hx + 1, hy + 1)], fill=rgba((90, 160, 230)), width=2)
    return outline(img), (hx, hy), (ex, ey2)


def nurse(phase=None, facing=1):
    img = new(30, 58)
    d = ImageDraw.Draw(img)
    cx, by = 14, 4
    if phase is not None:
        s = math.sin(phase * 2 * math.pi)
        la, lb = 90 - s * 20, 90 + s * 20
    else:
        la = lb = 90
    for hipx, ang, col in ((cx - 2, lb, P['pink_d']), (cx + 2, la, P['pink'])):
        _, (fx, fy) = limb(d, hipx, by + 34, ang, 8, 0, 9, 4, col)
        d.rectangle([fx - 2, fy, fx + 3, fy + 2], fill=rgba((250, 250, 250)))
    limb(d, cx - 4, by + 20, 100, 7, -10, 8, 4, P['pink_d'])
    d.rounded_rectangle([cx - 6, by + 17, cx + 6, by + 36], radius=2, fill=rgba(P['pink']))
    d.rectangle([cx - 6, by + 17, cx - 3, by + 36], fill=rgba(P['pink_d']))
    d.rectangle([cx - 1, by + 14, cx + 2, by + 17], fill=rgba(P['skin_d']))
    d.rounded_rectangle([cx - 6, by + 3, cx + 6, by + 15], radius=4, fill=rgba((214, 160, 120)))
    d.rounded_rectangle([cx - 7, by + 1, cx + 5, by + 7], radius=3, fill=rgba(P['hair3']))
    d.ellipse([cx - 10, by + 3, cx - 5, by + 9], fill=rgba(P['hair3']))  # bun
    d.rectangle([cx + 3, by + 8, cx + 3, by + 9], fill=rgba(OUT[:3]))
    d.rectangle([cx - 1, by + 8, cx - 1, by + 9], fill=rgba(OUT[:3]))
    limb(d, cx + 4, by + 20, 80, 7, -30, 7, 4, P['pink'])
    img = outline(img)
    return img if facing > 0 else img.transpose(Image.FLIP_LEFT_RIGHT)
