"""Dr Pixel - Épisode 34 : « Es-tu Eric ? » (SCP-066). FORMAT v3 « horreur rétro ».
Faits tirés de l'article : une masse tressée de laine et de rubans d'environ un kilo ; chaque brin donne une note, six notes déclenchent un
effet (chaton tricolore de 17 minutes, petit gâteau au chocolat et sa bougie, chanson qui déconseille les objets tranchants sans un parent) ;
incident 066-2 du 18 avril 2008 (les ciseaux, « Are you Eric? », la réponse négative) ; depuis : brins très rapides, boîte en carbure de
tungstène usée de l'intérieur, bras robotisé, symphonie à plus de 140 dB (trois sourds, huit blessés), cinq heures de noir et un souffle
derrière les épaules, le nom « Eric » répété d'une voix grave. La visite du docteur est de la fiction. Aucun air connu : tous les sons sont originaux.
SCP-066 by Unknown Author, rewritten by Akumeoy, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import *
import chars
import face
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, crop2, shake, silhouette, closeup, reaction, epaule,
                faisceau, poussieres, titre, quand, minutage)
from decor import matiere, sol, salir, fissures, ombrer, eclairer, reflet, brume, bruit, en_couleurs
from sculpt import rampe

FORMAT = "v3"
F = np.float32
NOIR = (10, 8, 14)
INK = (20, 16, 28)
ROUGE = (188, 30, 44)
CORAIL = (226, 98, 92)
CREME = (248, 232, 204)
CIEL = (112, 180, 214)
BLEU = (70, 150, 232)
LAITON = (206, 160, 84)
FROID = (196, 224, 255)
AMBRE = (255, 206, 130)
ALERTE = (255, 56, 56)
ORANGE = (232, 116, 40)
SIX = [(240, 78, 84), (250, 150, 62), (250, 214, 84), (110, 208, 120), (92, 170, 246), (188, 120, 240)]      # les six notes
YY, XX = np.mgrid[0:H, 0:W].astype(F)

ECRAN = {**face.LUMIERES['ecran'], 'ambiance': .34, 'force': .98, 'teinte': ((.62, .50, .60), (1.06, .98, .88))}
HOMME = face.personne(coiffure='court', cheveux=(58, 46, 44), tenue='pull', tissu=(226, 106, 36), chemise=(232, 226, 214), barbe=.7, rides=.5, nez=.95)


# ============================================================ bruitages propres à l'épisode (synthèse originale)
_base = getattr(fx, '_sfx_base', fx.sfx)
fx._sfx_base = _base
GAMME = (60, 62, 64, 65, 67, 69, 71)                                  # do ré mi fa sol la si


def _voix(f0, formants, d):
    """Voyelle grave : une onde riche passée dans deux ou trois résonances."""
    f = np.interp(np.linspace(0, 1, int(d * fx.SR)), np.linspace(0, 1, len(f0)), f0)
    ph = np.cumsum(f / fx.SR)
    x = 2 * (ph % 1) - 1 + .25 * fx._noise(d)[:len(ph)]
    return sum(fx.bp(x, c * .86, c * 1.16) * g for c, g in formants)


def _sfx(kind, p=None):
    SR, T, dec = fx.SR, fx._T, fx._dec
    if kind == 'note':                                                # un brin pincé : p = 0..6 dans la gamme, + 10 = désaccordé
        p = int(p or 0); f = fx.mtof(GAMME[p % 10] + 12) * (1.035 if p >= 10 else 1); d = 1.5
        x = sum(np.sin(2 * np.pi * f * k * T(d)) * dec(d, 2.4 + 2.2 * k) / k ** 1.3 for k in range(1, 7))
        return (x + fx.bp(fx._noise(d), 1500, 5000) * dec(d, 90)) * .17
    if kind == 'faux':                                                # notes piquées et dissonantes
        d = .20; f = fx.mtof((62, 63, 68, 69, 74, 75)[int(p or 0) % 6])
        return (fx._sq(f, d, .3) + fx._sq(f * 1.06, d, .5)) * dec(d, 13) * .13
    if kind == 'tutti':                                               # un orchestre qui tombe d'un bloc (grappe dissonante, pas une mélodie)
        d = 2.6; x = np.zeros(int(d * SR))
        for m in (38, 45, 50, 51, 57, 58, 62, 63, 68, 69, 75, 80):
            f = fx.mtof(m)
            for q in (.996, 1.005):
                x += 2 * ((T(d) * f * q) % 1) - 1
        x = fx.lp(x, 3800) * np.minimum(1, T(d) / .012) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 7 * T(d)))) * dec(d, 1.5)
        return np.tanh(x * .22 + fx.lp(fx._noise(d), 900) * dec(d, 5) * .8) * .85
    if kind == 'acouphene':
        d = float(p or 3.0)
        return np.sin(2 * np.pi * 5300 * T(d)) * np.minimum(1, T(d) / .1) * np.clip((d - T(d)) / 1.2, 0, 1) * .035
    if kind == 'eric':                                                # la voix d'homme, très grave : « é - r - ic »
        a = _voix((92, 86, 78), ((420, 1.0), (1900, .85), (2500, .40)), .34) * np.minimum(1, np.linspace(0, 6, int(.34 * SR)))
        r = _voix((76, 74), ((460, .8), (1250, .45)), .10) * (.45 + .55 * np.sign(np.sin(2 * np.pi * 27 * T(.10))))
        i = _voix((82, 70, 62), ((290, 1.0), (2150, 1.15), (2900, .55)), .30) * np.clip(np.linspace(5, 0, int(.30 * SR)), 0, 1)
        c = np.concatenate([np.zeros(int(.05 * SR)), fx.bp(fx._noise(.05), 1400, 4200) * dec(.05, 60) * .8])
        x = np.concatenate([a, r, i, c])
        x = x / (np.abs(x).max() + 1e-9)
        return fx._echo(x, ((.09, .30), (.19, .16), (.31, .08))) * (.42 if p is None else p) * .70
    if kind == 'couine':
        d = .34; f = 1050 + 900 * np.sin(np.pi * T(d) / d) + 60 * np.sin(2 * np.pi * 34 * T(d))
        return fx._sine(f, d) * np.sin(np.pi * T(d) / d) ** .6 * .16
    if kind == 'ciseaux':
        d = .22; x = fx.hp(fx._noise(d), 3200) * (np.exp(-((T(d) - .05) / .018) ** 2) + 1.3 * np.exp(-((T(d) - .15) / .010) ** 2))
        return x * .24 + fx._sine(3650, d) * dec(d, 26) * .06
    if kind == 'fouet':
        d = .20; u = T(d) / d
        return fx.bp(fx._noise(d), 900, 5200) * u ** 3 * .42
    if kind == 'miaou':
        d = .55; u = T(d) / d; f = 560 + 330 * np.sin(np.pi * u ** .7) - 90 * u
        x = fx._sq(f, d, .3)
        return fx.bp(x, 700, 2100) * np.sin(np.pi * u) ** .7 * .13
    return _base(kind, p)


fx.sfx = _sfx


# ============================================================ la laine
def _repere(r):
    a = np.array([r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.35, .35)]); a /= np.linalg.norm(a) + 1e-6
    b = np.cross(a, (.3, .5, .8)); b /= np.linalg.norm(b) + 1e-6
    return a, b, np.cross(a, b)


TEINTES = {'doux': (CORAIL, (CREME, CIEL, (250, 190, 96))), 'rouge': (ROUGE, ((112, 14, 40), (226, 70, 60), (84, 14, 52)))}


@lru_cache(maxsize=160)
def laine(R, rot=0, seed=3, pal='doux', ep=3.2, n=20, rubans_=True):
    """Une pelote : des tours de fil qui se croisent, éclairés d'en haut à gauche, tons francs, contour foncé. rot = vingt-quatrièmes de tour."""
    m = R + 2
    yy, xx = np.mgrid[-m:m + 1, -m:m + 1].astype(F)
    an = rot / 24 * math.tau; ca, sa = math.cos(an), math.sin(an)
    x, y = xx / R, -yy / R
    dans = x * x + y * y <= 1
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    P3 = np.stack([x * ca - y * sa, x * sa + y * ca, z], -1)
    base, rubans = TEINTES[pal]
    tons = [np.array(rampe(c, 7, eclat=.45), F) for c in (base, mix(base, NOIR, .22), mix(base, (255, 220, 190), .14)) + tuple(rubans)]
    v, coul = np.zeros(x.shape, F), np.zeros(x.shape, int)
    r = rng(seed)
    lum = np.clip(.30 + .62 * (x * -.45 + y * .62 + z * .64), .06, 1)
    for k in range(n):
        a, b, c = _repere(r)
        lat, lon = P3 @ a, np.arctan2(P3 @ b, P3 @ c)
        w = 2.0 if k == 0 else r.uniform(.16, .40)
        l0, sp = r.uniform(-3, 3), 9 if k < 5 else r.uniform(.9, 2.0)
        q = (np.abs(lat - (0 if k == 0 else r.uniform(-.35, .35))) < w) & (np.abs((lon - l0 + math.pi) % math.tau - math.pi) < sp)
        ruban = rubans_ and k > 4 and k % 5 == 0
        s = lat * R / ep
        fil = np.abs(np.sin(np.pi * s))
        torsade = ((lon * R / ep * .8 + s * 1.0) % 1) < .34
        val = lum * (.92 + .10 * np.sin(lon * 7)) if ruban else lum * (.50 + .56 * fil) * np.where(torsade, .84, 1)
        v = np.where(q, val, v); coul = np.where(q, (3 + k // 5 % 3) if ruban else k % 3, coul)
    q = np.clip((v * 7.6).astype(int), 0, 6)
    out = np.zeros(x.shape + (4,), np.uint8)
    out[:, :, :3] = np.stack(tons)[coul, q]; out[:, :, 3] = dans * 255
    return outline(Image.fromarray(out))


def brin(img, pts, w=3, col=ROUGE, bord=INK):
    """Un brin torsadé le long d'une ligne de points."""
    d = ImageDraw.Draw(img)
    pts = [(float(x), float(y)) for x, y in pts]
    if len(pts) < 2:
        return
    fonce, clair = mix(col, NOIR, .42), mix(col, (255, 214, 190), .38)
    if bord:
        d.line(pts, fill=rgba(bord), width=w + 2, joint='curve')
    d.line(pts, fill=rgba(col), width=w, joint='curve')
    if w >= 3:
        acc = 0.0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            if L < .01:
                continue
            ux, uy = (x1 - x0) / L, (y1 - y0) / L
            q = -acc
            while q < L:
                if q >= 0:
                    px, py, h = x0 + ux * q, y0 + uy * q, w / 2 - .4
                    d.line([px - uy * h - ux, py + ux * h - uy, px + uy * h + ux, py - ux * h + uy], fill=rgba(fonce))
                    d.point((px - uy * (h - 1) + ux * 1.6, py + ux * (h - 1) + uy * 1.6), fill=rgba(clair))
                q += w + .6
            acc = (acc + L) % (w + .6)


def serpent(x, y, ang, L, t, i=0, onde=.5, vit=5.0, pas_=4):
    """Points d'un tentacule qui ondule, partant de (x, y)."""
    pts, a = [(x, y)], ang
    for j in range(max(2, int(L / pas_))):
        u = j * pas_ / max(1, L)
        a = ang + onde * (math.sin(t * vit + i * 1.9 - j * .42) * (.35 + u) + .5 * math.sin(t * vit * .6 + i * 2.7 + j * .2) * u)
        x += math.cos(a) * pas_; y += math.sin(a) * pas_
        pts.append((x, y))
    return pts


def oeil(img, x, y, r, look=(0, 0), ouvert=1.0, iris=BLEU, pal=ROUGE, reflet_=None, pupille=1.0):
    """Un oeil rond posé dans la laine : à plat, trois tons, paupière de laine. look = -1..1."""
    d = ImageDraw.Draw(img); x, y = round(x), round(y)
    fonce = mix(pal, NOIR, .62)
    d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=rgba(INK))
    if ouvert <= .12:
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(mix(pal, NOIR, .30))); d.line([x - r, y + 1, x + r, y + 1], fill=rgba(INK), width=max(1, r // 5))
        return
    d.ellipse([x - r, y - r, x + r, y + r], fill=rgba((236, 240, 238)))
    if r > 5:
        d.arc([x - r, y - r, x + r, y + r], 180, 330, fill=rgba((176, 188, 204)), width=max(1, r // 6))
        for a in (.3, 1.0, 2.3, 2.9):                                  # petites veines
            if r > 14:
                d.line([x + math.cos(a) * r * .92, y + math.sin(a) * r * .92, x + math.cos(a + .15) * r * .72, y + math.sin(a + .15) * r * .72], fill=rgba((214, 120, 124)))
    ir = max(1.6, r * .60); ix, iy = x + look[0] * (r - ir) * .95, y + look[1] * (r - ir) * .95
    d.ellipse([ix - ir, iy - ir, ix + ir, iy + ir], fill=rgba(mix(iris, NOIR, .50)))
    if ir > 2.4:
        d.ellipse([ix - ir + 1, iy - ir + 1, ix + ir - 1, iy + ir - 1], fill=rgba(iris))
        d.pieslice([ix - ir + 1, iy - ir + 1, ix + ir - 1, iy + ir - 1], 25, 155, fill=rgba(mix(iris, (230, 250, 255), .45)))
    if ir > 12:
        for k in range(26):
            a = k / 26 * math.tau
            d.line([ix + math.cos(a) * ir * .55, iy + math.sin(a) * ir * .55, ix + math.cos(a) * ir * .9, iy + math.sin(a) * ir * .9], fill=rgba(mix(iris, (20, 40, 90) if k % 2 else (220, 244, 255), .42)))
    pr = max(1.0, ir * .52 * pupille)
    d.ellipse([ix - pr, iy - pr, ix + pr, iy + pr], fill=rgba((8, 6, 14)))
    if reflet_ is not None:
        img.alpha_composite(reflet_, (int(ix - reflet_.width / 2), int(iy - reflet_.height / 2)))
    q = max(1, round(ir * .24)); hx, hy = ix - ir * .42, iy - ir * .48
    d.rectangle([hx - q / 2, hy - q / 2, hx + q / 2, hy + q / 2], fill=rgba((255, 255, 255)))
    if ouvert < 1:                                                     # paupières
        h = r * 2 * (1 - ouvert)
        lay = new(img.width, img.height); l = ImageDraw.Draw(lay)
        l.ellipse([x - r, y - r, x + r, y + r], fill=rgba(mix(pal, NOIR, .25)))
        b0, b1 = y - r + h * .62, y + r - h * .38
        l.rectangle([x - r - 1, b0, x + r + 1, b1], fill=(0, 0, 0, 0))
        l.line([x - r * .9, b0, x + r * .9, b0], fill=rgba(fonce), width=max(1, r // 6))
        img.alpha_composite(lay)


YEUX = [(-.30, -.28, .30), (.40, -.10, .25), (-.02, .38, .22), (-.66, .20, .17), (.24, -.62, .17), (.66, .38, .15), (-.44, .66, .13)]


def chose(img, x, y, R, t, ouvert=1.0, cible=None, agite=1.0, n=8, L=1.6, devant=4, yeux=7, vit=6.0, larg=None, mouv=1.0):
    """SCP-066 après l'incident : l'amas rouge, ses brins, ses yeux bleus. (x, y) = centre ; ouvert = nombre ou fonction(i) ;
    cible = point que les yeux suivent (None = nous)."""
    q = math.floor(t * 12) / 12                                        # mouvement saccadé
    w = larg or max(3, round(R * .13))
    respire = 1 + .03 * math.sin(q * 3.2) * mouv
    def tent(i):
        a = i * 2.399 + .5
        l = R * L * (.7 + .3 * math.sin(i * 5.1)) * agite
        brin(img, serpent(x + math.cos(a) * R * .72, y + math.sin(a) * R * .72, a, l, q, i, .75, vit), w, mix(ROUGE, (110, 10, 40), (i % 3) * .3))
    if agite > .05:
        for i in range(devant, n):
            tent(i)
    for (dx, dy, k, sd) in ((-.62, .34, .56, 5), (.60, .40, .52, 8), (.30, -.50, .56, 11), (0, 0, 1.0, 3)):
        r_ = max(4, int(R * k * (respire if k == 1 else 1)))
        b = laine(r_, int(2 * math.sin(q * 1.3 + sd)) % 24, sd, 'rouge', max(2.6, R * .085))
        paste(img, b, x + dx * R - b.width / 2 + math.sin(q * 5 + sd) * R * .02 * mouv, y + dy * R - b.height / 2)
    if agite > .05:
        for i in range(devant):
            tent(i)
    for i, (dx, dy, k) in enumerate(YEUX[:yeux]):
        ex, ey = x + dx * R, y + dy * R
        o = ouvert(i) if callable(ouvert) else ouvert
        if o > .1 and ((t * .9 + i * .37) % 2.7) < .09:
            o = .1
        lk = (0, 0)
        if cible:
            g = math.hypot(cible[0] - ex, cible[1] - ey) + 1e-6
            f = min(1, g / (R * .5 + 4)); lk = ((cible[0] - ex) / g * f, (cible[1] - ey) / g * f)
        if o >= 0:
            oeil(img, ex, ey, max(2, round(R * k * .92)), lk, o)


def croche(img, x, y, col, a=1.0, s=1.0, halo=True):
    """Une note de musique."""
    if a <= 0:
        return
    if halo:
        glow(img, x, y, 13 * s, col, .5 * a)
    d = DR(img); A = int(255 * clamp(a)); c = rgba(col, A); b = rgba(mix(col, NOIR, .7), A)
    p = lambda *q: [x + v * s if i % 2 == 0 else y + v * s for i, v in enumerate(q)]
    d.ellipse(p(-5, -1, 2, 5), fill=b); d.rectangle(p(0, -14, 3, 3), fill=b); d.polygon(p(2, -14, 9, -8, 8, -4, 2, -8), fill=b)
    d.ellipse(p(-4, 0, 1, 4), fill=c); d.rectangle(p(1, -13, 2, 2), fill=c); d.polygon(p(2, -12, 7, -8, 7, -6, 2, -10), fill=c)


@lru_cache(maxsize=64)
def _ciseaux(ouv, s):
    n = int(120 * s); im = new(n, n); d = ImageDraw.Draw(im); c = n / 2
    for sd in (-1, 1):
        a = sd * ouv
        def R(px, py):
            px *= sd
            return (c + (px * math.cos(a) - py * math.sin(a)) * s, c + (px * math.sin(a) + py * math.cos(a)) * s)
        d.polygon([R(-5, 4), R(5, 4), R(3, -26), R(-2, -54)], fill=rgba((206, 218, 230) if sd > 0 else (150, 164, 182)))
        d.line([R(-3, 2), R(-2, -52)], fill=rgba((250, 252, 255)))
        d.line([R(4, 2), R(2, -26), R(-1, -52)], fill=rgba((104, 116, 138)))
        d.line([R(0, 2), R(-9, 20)], fill=rgba((150, 164, 182)), width=max(2, int(6 * s)))
        ex, ey = R(-13, 36); rx = 13 * s
        d.ellipse([ex - rx, ey - rx * 1.25, ex + rx, ey + rx * 1.25], outline=rgba((58, 62, 82)), width=max(2, int(5 * s)))
        d.arc([ex - rx, ey - rx * 1.25, ex + rx, ey + rx * 1.25], 190, 300, fill=rgba((120, 126, 150)), width=max(1, int(2 * s)))
    d.ellipse([c - 3 * s, c - 1 * s, c + 3 * s, c + 5 * s], fill=rgba((90, 96, 116))); d.point((c - 1, c), fill=rgba((255, 255, 255)))
    return outline(im)


def ciseaux(img, x, y, rot=0, ouv=.3, s=1.0):
    im = _ciseaux(round(ouv, 2), s).rotate(rot, resample=Image.NEAREST)
    paste(img, im, x - im.width / 2, y - im.height / 2)


# Le sujet de test en pied : même corps en volumes que le docteur (chars._corps), combinaison orange, tête dessinée pixel par pixel
TETE_SUJET = ("........C....C........",
              ".....C..BC..BC..C.....",
              "...C.BC.BBC.BBC.BC....",
              "...BCBBCBBBCBBBCBB.C..",
              ".C.BBBBBBCBBBCBBBBCB..",
              "..BCBBCBBBBBBBBBBBBB..",
              "..ABBBBBBABBBBABBBBA..",
              ".CBBABBABBBABBBABBB...",
              "..ABABBABA3ABA3AB4A...",
              "..AABAAA1322A34A34....",
              "..AAAA12333333u444....",
              "..A32A23uuu3344uu4....",
              "..A4212eWWi334eWi5....",
              "..A3122eWWP3444WP5....",
              "...32122eee334545e4...",
              "....1123q3333344554...",
              "....112233333q34454...",
              "....0b123b33bb2233....",
              ".....bb12bb0LLL0b.....",
              ".....0bb2bbbbbbbb.....",
              "......0bbbbbbbbb......",
              "........000000........")
SUJET_FERME = {12: "..A4212ee333e4ee35....", 13: "..A3122e0003444005...."}
SUJET_CRI = {11: "..A32Auuu333u44uu4....", 17: "....0b123bb3bb2233....", 18: ".....bb12b0OOOO0b.....", 19: ".....0bb2b0OTTO0b.....", 20: "......0bbbb000bb......"}


@lru_cache(maxsize=512)
def _sujet(phase, front, back, bob, blink, cri, rentre, rim):
    out, P, g = chars._corps(phase, False, front, back, bob, True, 0, 'uniforme', (ORANGE, mix(ORANGE, (120, 40, 40), .22), (222, 176, 148)))
    out = out.copy(); o = rampe(ORANGE, 6, eclat=.22)
    gris = [sum(c) for c in rampe((56, 58, 70), 5, eclat=.2)]
    for y, x in zip(*np.nonzero(P == 11)):                              # le gilet du modèle « uniforme » redevient de la toile orange
        k = int(np.argmin([abs(int(out[y, x, :3].sum()) - v) for v in gris])); out[y, x, :3] = o[min(5, k + 1)]
    im = Image.fromarray(out.copy()); d = ImageDraw.Draw(im); cx, up = g['cx'], int(round(g['up']))
    N0, N1, HL = rgba(o[0]), rgba(o[1]), rgba(o[5])
    d.line([cx + 3, up + 25, cx + 3, up + 46], fill=N1)                 # fermeture éclair, plis, poches
    for y in range(up + 26, up + 41, 3):
        d.point((cx + 4, y), fill=rgba((214, 206, 196)))
    d.rectangle([cx - 5, up + 28, cx, up + 31], fill=rgba((240, 234, 220))); d.point([(cx - 4, up + 29), (cx - 4, up + 30), (cx - 2, up + 29), (cx - 2, up + 30), (cx - 1, up + 30)], fill=rgba((60, 52, 62))); d.line([cx - 5, up + 32, cx, up + 32], fill=N1)
    d.line([cx - 5, up + 35, cx - 1, up + 36], fill=N1); d.line([cx - 4, up + 37, cx - 2, up + 38], fill=N1); d.line([cx + 5, up + 34, cx + 7, up + 33], fill=N1); d.line([cx + 5, up + 38, cx + 6, up + 37], fill=N1)
    d.line([cx - 6, up + 41, cx + 6, up + 41], fill=rgba((70, 44, 46))); d.line([cx - 6, up + 40, cx + 5, up + 40], fill=N0); d.rectangle([cx + 2, up + 40, cx + 4, up + 41], fill=rgba((226, 206, 150)))
    d.line([cx - 5, up + 43, cx - 2, up + 44], fill=N0); d.line([cx + 5, up + 43, cx + 6, up + 44], fill=N0)
    # tête rentrée dans les épaules, penchée en avant
    peau = rampe((214, 168, 142), 7, sombre=(52, 24, 44)); col = {str(q): c for q, c in enumerate(peau[1:])}
    col.update({'A': (24, 21, 31), 'B': (44, 40, 54), 'C': (86, 84, 108), 'u': (30, 26, 36), 'e': mix(peau[2], (92, 60, 92), .45), 'W': (238, 242, 246), 'i': (70, 150, 176), 'P': (12, 10, 20), 'b': mix(peau[2], (74, 74, 92), .42),
                'L': (150, 92, 84), 'O': (58, 16, 32), 'T': (232, 226, 216), 'q': (226, 146, 122)})
    rows = list(TETE_SUJET)
    for k, v in {**(SUJET_CRI if cri else {}), **(SUJET_FERME if blink else {})}.items():
        rows[k] = v
    d.polygon([(cx - 5, up + 21), (cx + 7, up + 21), (cx + 6, up + 25), (cx + 3, up + 27), (cx - 4, up + 25)], fill=rgba(o[3])); d.polygon([(cx + 1, up + 21), (cx + 6, up + 21), (cx + 3, up + 25)], fill=rgba((230, 224, 212)))      # col ouvert, maillot
    d.line([(cx + 1, up + 22), (cx + 3, up + 26), (cx + 6, up + 22)], fill=N0); d.line([(cx - 5, up + 22), (cx, up + 23)], fill=HL)
    im.alpha_composite(chars.pixels(rows, col), (7, max(0, up - 1 + rentre)))
    a = np.array(im); m = (P == 8) | (P == 9); a[m] = out[m]; im = Image.fromarray(a); d = ImageDraw.Draw(im)
    X, Y = int(round(g['hx'])), int(round(g['hy']))
    d.point([(X - 2, Y - 1), (X - 1, Y - 2)], fill=N0)                   # poignet de la manche
    return fx.rim_light(outline(im), rim, 'droite', .62), (X, Y)


def detenu(t=0.0, bras=0.0, marche=None, cri=False, peur=0.0, rim=FROID):
    """Le sujet de test en pied (36x66, pieds à y = 63, comme le docteur). bras 0..1 : il tend les ciseaux ; peur 0..1 : il se tasse, le bras se replie."""
    q = lambda v, n: round(v / n) * n
    nerf = math.sin(t * 9) * (2 if bras > .3 else 0) * (1 + peur)
    front = (q(lerp(lerp(84, 4, bras), -46, peur), 2) + q(nerf, 2), q(lerp(lerp(-34, -10, bras), -62, peur), 2))
    back = (q(lerp(106, 40, max(bras * .5, peur)), 2), q(lerp(-30, -88, max(bras * .6, peur)), 2))      # l'autre main se crispe contre lui
    bob = 1 if (math.sin(t * 2.7) > .45 or peur > .4) else 0
    im, main = _sujet(None if marche is None else round((marche % 1) * 16) % 16 / 16, front, back, bob, auto_blink(t, 1.9) and not cri, cri, 1 + int(peur > .4 or bras > .5), tuple(rim))
    out = im.copy(); out.main = main
    return out


# ============================================================ S1 / S7 : la salle des coffres du Site 21
HW = 620


@lru_cache(None)
def _coffres():
    im = matiere('metal', HW, 262, (74, 82, 96), 3, taille=60)
    r = rng(66)
    tex = matiere('metal', 24, 17, (150, 142, 128), 5, taille=60, n=9)
    for j in range(9):
        for i in range(HW // 27 + 1):
            x, y = i * 27 + 2, 62 + j * 20
            c = tex.copy(); a = np.array(c).astype(F); a[:, :, :3] *= r.uniform(.72, 1.12) * np.array((1, .97, .90) if r.random() < .85 else (1.1, .86, .55)); c = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
            d = ImageDraw.Draw(c)
            d.line([0, 0, 23, 0], fill=rgba((226, 220, 204))); d.line([0, 0, 0, 16], fill=rgba((200, 194, 180))); d.line([0, 16, 23, 16], fill=rgba((48, 46, 58))); d.line([23, 0, 23, 16], fill=rgba((58, 54, 64)))
            d.rectangle([4, 4, 12, 8], fill=rgba((226, 196, 120))); d.line([5, 6, 11, 6], fill=rgba((96, 70, 44)))
            d.ellipse([16, 6, 20, 10], fill=rgba((44, 40, 52))); d.point((17, 7), fill=rgba((230, 210, 160)))
            im.paste(c, (x, y))
    d = ImageDraw.Draw(im)
    im.paste(matiere('bois', HW, 58, (70, 46, 44), 8, taille=19), (0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 54, HW, 60], fill=rgba(LAITON)); d.line([0, 54, HW, 54], fill=rgba((255, 230, 160))); d.line([0, 60, HW, 60], fill=rgba((90, 60, 40)))
    for x in range(30, HW, 132):                                       # colonnes de marbre
        c = matiere('platre', 24, 208, (186, 176, 168), x, n=9); fissures(c, 3, x, None, 60, (120, 110, 120), .1)
        ombrer(c, (0, 0, 24, 208), 'droite', .6, 14); ombrer(c, (0, 0, 24, 208), 'gauche', .3, 6)
        im.paste(c, (x, 54)); d.rectangle([x - 3, 52, x + 26, 62], fill=rgba((214, 204, 190))); d.line([x - 3, 62, x + 26, 62], fill=rgba((84, 74, 82))); d.rectangle([x - 3, 250, x + 26, 262], fill=rgba((206, 196, 184))); d.line([x - 3, 250, x + 26, 250], fill=rgba((250, 244, 230)))
    ombrer(im, (0, 60, HW, 262), 'haut', .45, 40); ombrer(im, (0, 200, HW, 262), 'bas', .4, 30)
    return im


@lru_cache(maxsize=40)
def _porte_ronde(rot):
    """La grande porte blindée (R = 74) ; rot = position du volant."""
    n = 160; yy, xx = np.mgrid[0:n, 0:n].astype(F); r = np.hypot(xx - 80, yy - 80); an = np.arctan2(yy - 80, xx - 80)
    v = .55 + .25 * np.cos(an + 2.3) + (bruit(n, n, 3, 5, 2, 6.0) - .5) * .18
    v = np.where((r > 66) & (r < 78), .42 + .40 * np.cos(an + 2.3), v); v = np.where((np.abs(r - 66) < 1.2) | (np.abs(r - 44) < 1.0), .10, v); v = np.where(np.abs(r - 64.4) < .8, .92, v)
    v = np.where(r < 44, .48 + .30 * np.cos(an - .8) * (r / 44), v)
    im = en_couleurs(np.clip(v, 0, .99), (146, 152, 162), 9); a = np.array(im); a[r > 78, 3] = 0; im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for i in range(16):
        q = i / 16 * math.tau; x, y = 80 + math.cos(q) * 55, 80 + math.sin(q) * 55
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=rgba((54, 54, 68))); d.ellipse([x - 3, y - 3, x + 2, y + 2], fill=rgba(LAITON)); d.point((x - 1, y - 1), fill=rgba((255, 244, 200)))
    for i in range(5):
        q = i / 5 * math.tau + rot / 40 * math.tau; x, y = 80 + math.cos(q) * 34, 80 + math.sin(q) * 34
        d.line([80, 80, x, y], fill=rgba(INK), width=7); d.line([80, 80, x, y], fill=rgba(LAITON), width=4); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=rgba(INK)); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=rgba((180, 50, 50)))
    d.ellipse([70, 70, 90, 90], fill=rgba(INK)); d.ellipse([72, 72, 88, 88], fill=rgba((224, 184, 104))); d.ellipse([75, 74, 81, 80], fill=rgba((255, 240, 190)))
    return outline(im)


PORTE_X = 480


def coffres(t, camx, acteurs=(), feux=lambda i: 1.0, volant=0.0, amb=(.26, .25, .36), sols=(), suivi=None):
    im = new(W, H); im.paste(_coffres().crop((int(camx), 0, int(camx) + W, 262)), (0, 0))
    im.alpha_composite(sol('carrelage', 62, (120, 104, 100), 7, taille=26, dx=int(camx), recul=.8), (0, 258))
    px = PORTE_X - camx
    if -90 < px < W + 90:
        d = DR(im); d.ellipse([px - 86, 74, px + 86, 246], fill=rgba((38, 36, 48))); d.arc([px - 86, 74, px + 86, 246], 180, 360, fill=rgba(LAITON), width=3)
        p = _porte_ronde(int(volant * 40) % 40); im.paste(p, (int(px - 80), 80), p)
        d = DR(im); d.rectangle([px - 24, 58, px + 23, 72], fill=rgba((230, 188, 60)), outline=rgba(INK)); im.alpha_composite(text_img("SITE-21", INK), (int(px - 20), 59))
    L = []; d = DR(im)
    for i in range(5):
        lx = 42 + i * 132 - camx
        if -80 < lx < W + 80:
            f = feux(i)
            d.polygon([(lx - 9, 96), (lx + 9, 96), (lx + 5, 112), (lx - 5, 112)], fill=rgba((255, 236, 184) if f > .3 else (72, 64, 70))); d.rectangle([lx - 10, 93, lx + 10, 96], fill=rgba(LAITON)); d.rectangle([lx - 3, 112, lx + 3, 118], fill=rgba(mix(LAITON, NOIR, .3)))
            if f > 0:
                L += [(lx, 100, 118, AMBRE, 1.15 * f), (lx, 268, 86, AMBRE, .62 * f, .42)]
    for s in sols:
        s(im, camx)
    for a in acteurs:
        a(im, camx)
    reflet(im, 260, .42)
    if suivi is not None:
        L.append((suivi - camx + 18, 236, 74, AMBRE, .85))
    eclairer(im, L, amb)
    for i in range(5):
        lx = 42 + i * 132 - camx
        if -40 < lx < W + 40 and feux(i) > .3:
            glow(im, lx, 104, 30, AMBRE, .55 * feux(i))
    poussieres(im, t, 4, 24)
    return im


def pixel_marche(x, sens=1, y=276, rim=(AMBRE, 'haut'), **kw):
    def f(im, camx):
        s, _ = doctor(rim=rim, **kw)
        if sens < 0:
            s = s.transpose(FLIP)
        ground_shadow(im, x - camx + 18, y, 20); paste(im, s, x - camx, y - 64)
    return f


def fente(t, k, ouvert, cible=None, x=90, y=186, R=56, chaud=0.0):
    """À travers la fente d'une porte blindée : la chose, dans le noir."""
    im = new(W, H, rgba((14, 8, 18)))
    glow(im, 90, 190, 110, (120, 16, 40), .6)
    chose(im, x, y, R, t, ouvert, cible, agite=.9, L=1.3)
    eclairer(im, [(60, 140, 120, FROID, 1.1), (130, 210, 90, (255, 90, 90), .8)], (.26, .16, .26))
    p = _blindage().copy(); a = np.array(p)
    h = int(66 * k)
    a[184 - h:184 + h, 12:168, 3] = 0
    p = Image.fromarray(a); d = ImageDraw.Draw(p)
    if h > 2:
        d.line([12, 184 - h, 168, 184 - h], fill=rgba((30, 30, 42)), width=5); d.line([12, 184 + h, 168, 184 + h], fill=rgba((190, 206, 220)), width=2); d.line([11, 184 - h, 11, 184 + h], fill=rgba((44, 46, 60)), width=4); d.line([169, 184 - h, 169, 184 + h], fill=rgba((150, 164, 180)), width=2)
    im.alpha_composite(p)
    return im


@lru_cache(None)
def _blindage():
    p = matiere('metal', W, H, (86, 96, 112), 9, taille=58, n=9); salir(p, (130, 66, 44), .64, 4, 14); fissures(p, 3, 8)
    d = ImageDraw.Draw(p)
    d.rectangle([4, 108, 176, 260], outline=rgba((34, 36, 50)), width=3); d.line([4, 107, 176, 107], fill=rgba((170, 184, 200)))
    for x in (10, 170):
        for y in (114, 184, 254):
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=rgba((30, 30, 42))); d.ellipse([x - 3, y - 3, x + 2, y + 2], fill=rgba((180, 190, 204)))
    eclairer(p, [(90, 60, 190, FROID, .9)], (.34, .36, .46))
    return p


def macro(t, look=(0, 0), ouvert=1.0, refl=None, pup=1.0, rouge=0.0):
    """Un seul oeil, énorme, dans la laine."""
    im = new(W, H, rgba((40, 6, 20)))
    b = laine(190, 0, 21, 'rouge', 13.0, 24, False); im.paste(b, (90 - b.width // 2, 170 - b.height // 2), b)
    q = math.floor(t * 12) / 12
    for i in range(4):
        brin(im, serpent((-6, 186, 20, 160)[i], (90, 240, 330, 20)[i], (.4, 3.6, -1.2, 1.9)[i], 90, q, i, .4, 4), 9, mix(ROUGE, (110, 10, 40), i % 2 * .4))
    oeil(im, 90, 168, 60, look, ouvert, reflet_=refl, pupille=pup)
    eclairer(im, [(70, 120, 170, FROID, 1.2), (150, 260, 120, (255, 90, 80), .5 + rouge)], (.34, .22, .32))
    return im


@lru_cache(None)
def _refl_homme():
    """L'homme et ses ciseaux, tels qu'ils se reflètent dans la pupille."""
    im = new(60, 60); d = ImageDraw.Draw(im); o, l = rgba((236, 120, 48)), rgba((255, 196, 130))
    d.polygon([(12, 59), (14, 38), (22, 32), (34, 32), (42, 38), (44, 59)], fill=o); d.ellipse([20, 12, 36, 31], fill=rgba((226, 170, 134))); d.pieslice([19, 10, 37, 28], 180, 360, fill=rgba((66, 48, 50)))
    d.line([(38, 38), (49, 34), (47, 22)], fill=l, width=6); d.point([(25, 22), (31, 22)], fill=rgba(INK))
    for a in (-1.95, -1.25):
        d.line([47, 20, 47 + math.cos(a) * 18, 20 + math.sin(a) * 18], fill=rgba((244, 250, 255)), width=2)
    d.ellipse([41, 20, 47, 27], outline=rgba((120, 130, 160)), width=1); d.ellipse([47, 20, 53, 27], outline=rgba((120, 130, 160)), width=1)
    return im


class E1:
    dur, apres = 8.6, .5

    def frame(self, t):
        layer = new(W, H)
        a, b, c = minutage(("un homme", -.15, 3.4), ("ce soir", -.15, 5.6), ("entre dans", -.30, 7.3), mini=1.5)
        non = clamp(quand("dit non", .10, a + .7), a + .4, b - .6)
        if t < a:                                                      # ACCROCHE : la fente s'ouvre, les yeux aussi
            k = ease_out((t - .02) / .30)
            im = fente(t, k, lambda i: ease((t - .25 - i * .14) / .16), None if t > 1.35 else (150, 120))
            once('fe', 'clank', t=.0); once('fe2', 'slam', t=.12); once('er', 'eric', t=.35)
            for i in range(7):
                once(('oe', i), 'boop' if i % 2 else 'hop', t=.25 + i * .14)
            once('sou', 'whisper', t=1.3); once('er2', 'eric', .22, t=max(2.0, a - .9))
            titre(layer, t, 34, (255, 110, 110), fin=a - .5)
            caption(layer, "ES-TU ERIC ?", .75, t, y=286, accent=ALERTE, glitch=True)
            return im, (1.02 + .12 * ease(t / a) + (.26 if t > max(1.9, a - 1.1) else 0), 90, 186), layer, {'vignette': .5, 'tension': .35, 'choc': .7 * math.exp(-t * 6), 'grade': 'horreur'}
        if t < b:                                                      # dans son oeil : l'homme aux ciseaux ; « non »
            tt = t - a; apr = t - non
            im = macro(t, (0, 0), min(1, .2 + tt / .16) if apr < 1.0 or apr > 1.10 else .1, _refl_homme() if apr < 0 else None, 1.62 if apr < 0 else lerp(1.45, .62, ease(apr / .12)), rouge=.9 if apr > 0 else 0)
            if 0 < apr < .35:
                im = shake(im, t, 2)
            once('m1', 'whisper', t=a); once('m2', 'ciseaux', t=a + .25); once('m3', 'hit', t=non); once('m4', 'faux', 2, t=non); once('m5', 'faux', 3, t=non + .16); once('m6', 'faux', 5, t=non + .30)
            z = 1.0 + .10 * ease(tt / (b - a)) + (.14 if apr > 0 else 0)
            return im, (z, 90, 168), layer, {'vignette': .5, 'tension': .3 if apr < 0 else .75, 'choc': .8 * math.exp(-apr * 6) if apr > 0 else 0, 'grade': 'horreur'}
        if t < c:                                                      # la salle des coffres, il marche vers la porte ronde
            tt = t - b; x = lerp(326, 326 + 26 * 2.1 * (c - b) * .62, tt / (c - b))
            im = coffres(t, x - 62 + 14 * ease(tt / 2), [pixel_marche(x, phase=(x / 26) % 1, prop='bag')], volant=max(0, tt - .7) * .35, suivi=x)
            av = new(W, H); q = ImageDraw.Draw(av); px = 214 - tt * 330; q.rectangle([px, 0, px + 30, H], fill=rgba((26, 20, 28))); q.rectangle([px + 4, 0, px + 7, H], fill=rgba((92, 78, 70)))
            caption(layer, "SITE-21 : LES COFFRES", b + .15, t, y=22, accent=LAITON)
            for i in range(4):
                once(('vo', i), 'clank' if i % 2 else 'switch', t=b + .7 + i * .22)
            return im, (1 + .10 * ease(tt / 2.4), 100, 200), layer, {'vignette': .4, 'avant': (av, 2.6)}
        tt = t - c                                                     # la voix, derrière la porte
        im, cam = reaction(coffres(t, 390, volant=.4), tt, 'calme', 'inquiet', t0=.35, light='chaud', look=(.18, .02), bubble='?', bubble_t=.95)
        once('v1', 'eric', .30, t=c + .35); once('v2', 'thud', t=c + .5); once('v3', 'boop', t=c + .95)
        return im, cam, layer, {'vignette': .4, 'tension': .15}


# ============================================================ S2 : la salle de projection et l'ancien film
@lru_cache(None)
def _labo():
    """Le laboratoire du film, avant 2008 : papier peint, boiseries, table de bois, lampe."""
    im = matiere('papier', W, 200, (196, 166, 124), 5, taille=18); f = new(W, H); f.paste(im, (0, 0))
    f.paste(matiere('planches', W, 74, (128, 84, 58), 3, taille=15), (0, 168)); d = ImageDraw.Draw(f)
    d.rectangle([0, 164, W, 169], fill=rgba((172, 122, 78))); d.line([0, 164, W, 164], fill=rgba((230, 186, 130)))
    d.rectangle([14, 66, 66, 132], fill=rgba((96, 62, 46))); d.rectangle([18, 70, 62, 128], fill=rgba((116, 156, 176)))                 # fenêtre
    for i in range(7):
        d.line([18, 74 + i * 8, 62, 72 + i * 8], fill=rgba((214, 206, 180)), width=3)
    d.rectangle([118, 76, 168, 122], fill=rgba((72, 90, 78)), outline=rgba((150, 104, 66)), width=3)                                      # tableau noir : une portée
    for i in range(5):
        d.line([123, 86 + i * 6, 163, 86 + i * 6], fill=rgba((186, 200, 186)))
    for i in range(6):
        d.ellipse([125 + i * 6, 108 - i * 4, 129 + i * 6, 111 - i * 4], fill=rgba((236, 240, 226)))
    f.paste(matiere('bois', W, 84, (150, 98, 60), 9, taille=17, n=9), (0, 238)); d = ImageDraw.Draw(f)
    d.rectangle([0, 236, W, 241], fill=rgba((206, 150, 96))); d.line([0, 236, W, 236], fill=rgba((255, 216, 156))); d.line([0, 242, W, 242], fill=rgba((82, 50, 40)))
    ombrer(f, (0, 0, W, 236), 'haut', .5, 60)
    return f


def labo(t, tire=0.0, notes=0, rot=0, x=90, saut=0.0, eclat_=0.0):
    im = _labo().copy()
    ground_shadow(im, x, 243, 74, light_x=110, strength=130)
    b = laine(37, int(rot) % 24, 3, 'doux', 3.4); y = 240 - 37 - saut
    paste(im, b, x - b.width / 2, y - b.height / 2)
    if tire > 0:                                                       # une pince tire un brin : il vibre
        fx_, fy = lerp(x + 24, 166, tire), lerp(y - 18, 122, tire)
        vib = math.sin(t * 60) * 2.4 * math.exp(-((t * 2) % 1) * 3)
        pts = [(lerp(x + 24, fx_, u) + math.sin(u * math.pi) * vib, lerp(y - 18, fy, u) + math.sin(u * math.pi) * (7 * (1 - tire) + vib)) for u in np.linspace(0, 1, 14)]
        brin(im, pts, 3, CIEL)
        d = DR(im)
        d.line([fx_, fy, W + 8, fy - 26], fill=rgba(INK), width=11); d.line([fx_, fy, W + 8, fy - 26], fill=rgba((92, 190, 184)), width=8); d.line([fx_, fy - 3, W + 8, fy - 29], fill=rgba((168, 232, 220)))
        d.ellipse([fx_ - 8, fy - 8, fx_ + 8, fy + 8], fill=rgba(INK)); d.ellipse([fx_ - 7, fy - 7, fx_ + 6, fy + 6], fill=rgba((112, 206, 198))); d.ellipse([fx_ - 11, fy - 2, fx_ + 1, fy + 5], fill=rgba((92, 190, 184)), outline=rgba(INK))
    eclairer(im, [(96, 170, 150, (255, 226, 170), 1.15), (40, 96, 80, (210, 236, 255), .5)], (.46, .40, .42))
    faisceau(im, 40, 92, .9, 190, .22, (255, 240, 200), .22, 18)
    if eclat_:
        glow(im, x, y, 80, (255, 240, 190), eclat_)
    poussieres(im, t, 8, 34)
    return im


def pellicule(im, t):
    """Usure de vieux film : rayures, poussières, saut d'image."""
    d = DR(im); n = int(t * 12); r = rng(n)
    for _ in range(2):
        x = r.randrange(W); d.line([x, 0, x, H], fill=(255, 246, 220, 46))
    for _ in range(5):
        x, y = r.randrange(W), r.randrange(H); d.ellipse([x, y, x + r.randint(1, 3), y + 2], fill=(30, 18, 14, 150))
    if n % 9 == 0:
        d.rectangle([0, 0, W, H], fill=(255, 240, 200, 22))
    return im


@lru_cache(None)
def _cine():
    im = matiere('platre', W, H, (58, 40, 62), 6); d = ImageDraw.Draw(im)
    im.paste(matiere('bois', W, 40, (80, 52, 50), 3, taille=10), (0, 214)); d = ImageDraw.Draw(im); d.line([0, 214, W, 214], fill=rgba((150, 104, 84)))
    d.rectangle([12, 62, 168, 190], fill=rgba((20, 14, 22)))
    for sd in (0, 1):                                                   # rideaux
        for i in range(6):
            x = i * 6 if not sd else W - 6 - i * 6
            for q in range(6):
                k = math.sin((q + .5) / 6 * math.pi); h = 206 - i * 2
                d.line([x + q, 34, x + q, h], fill=rgba(mix((56, 8, 24), (186, 40, 52), k * .8)))
    d.rectangle([0, 26, W, 40], fill=rgba((126, 24, 40)))
    for x in range(0, W, 15):
        d.pieslice([x, 30, x + 15, 52], 0, 180, fill=rgba((150, 30, 46))); d.arc([x, 30, x + 15, 52], 0, 180, fill=rgba((230, 180, 90)), width=2)
    return im


def cine(t, film):
    """La salle de projection : le film à l'écran, le faisceau, les dossiers des fauteuils."""
    im = _cine().copy()
    f = film.crop((14, 96, 166, 214 + 6)).resize((136, 112), Image.BILINEAR)
    im.paste(f, (22, 70)); fx.crt(im, (22, 70, 157, 181), t * .2)
    d = DR(im); d.rectangle([20, 68, 159, 183], outline=rgba((230, 214, 180)))
    p = .92 + .08 * math.sin(t * 40)
    eclairer(im, [(90, 126, 120, (255, 236, 200), 1.25 * p), (90, 236, 90, (255, 226, 180), .5 * p, .5)], (.24, .18, .28))
    faisceau(im, 196, 330, -2.05, 300, .20, (255, 240, 206), .34 * p, 5); poussieres(im, t, 9, 40)
    d = DR(im)
    for j, (y, s) in enumerate(((244, 34), (276, 46))):                    # fauteuils
        for i in range(-1, 6):
            x = i * s + j * 14 - 6
            d.rounded_rectangle([x, y, x + s - 4, y + 70], radius=7, fill=rgba((26, 10, 20))); d.rounded_rectangle([x + 1, y + 1, x + s - 6, y + 70], radius=7, fill=rgba(((92, 20, 36), (62, 14, 30))[j])); d.arc([x + 1, y + 1, x + s - 6, y + 18], 200, 340, fill=rgba((214, 120, 96)))
    return im


def harpe(t, n, dep):
    """Six brins tendus comme les cordes d'une harpe : chacun donne sa note et sa couleur. dep(i) = instant où le brin i sonne."""
    im = _fond_harpe().copy()
    d = DR(im); s = 0
    for i in range(6):
        u = t - dep(i); jeu = u >= 0
        x0, x1 = 22 + i * 27, 30 + i * 24
        am = 7 * math.exp(-u * 2.6) * math.sin(u * 52) if jeu else 0
        pts = [(lerp(x0, x1, v) + am * math.sin(v * math.pi), lerp(30, 262, v)) for v in np.linspace(0, 1, 26)]
        brin(im, pts, 4, SIX[i] if jeu else mix(SIX[i], (90, 70, 84), .72))
        if jeu:
            s += 1
            glow(im, (x0 + x1) / 2, 150, 30, SIX[i], .55 * math.exp(-u * 1.6))
            croche(im, (x0 + x1) / 2 + 5 * math.sin(t * 2 + i), 214 - i * 17 - 10 * ease_out(u / .4), SIX[i], min(1, u / .1), 1.5)
    b = laine(66, 0, 3, 'doux', 4.6); paste(im, b, 90 - b.width / 2, 320 - 44 - b.height / 2 + 10)
    eclairer(im, [(90, 200, 190, (255, 232, 190), 1.05 + .05 * s)], (.46, .40, .50))
    poussieres(im, t, 10, 30)
    return im


@lru_cache(None)
def _fond_harpe():
    im = matiere('bois', W, H, (92, 58, 62), 14, taille=30); ombrer(im, (0, 0, W, H), 'haut', .6, 110); d = ImageDraw.Draw(im)
    d.rectangle([0, 18, W, 32], fill=rgba((176, 122, 76))); d.line([0, 18, W, 18], fill=rgba((250, 208, 146))); d.line([0, 33, W, 33], fill=rgba((50, 30, 34)))
    for i in range(6):
        d.ellipse([16 + i * 27, 20, 27 + i * 27, 31], fill=rgba((60, 38, 40))); d.ellipse([18 + i * 27, 21, 25 + i * 27, 28], fill=rgba(LAITON))
    return im


class E2:
    dur, apres = 9.4, .4

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d = minutage(("un kilo", -.15, 3.1), ("tire un brin", -.15, 5.1), ("au bout de six", -.45, 7.3), ("un cadeau", -.75, 9.3), mini=1.2)
        for i in range(int(t * 3) + 1):
            if i / 3 < a:
                once(('pr', i), 'switch' if i % 2 else 'key', t=i / 3)
        if t < a:                                                      # au cinéma : le film démarre
            deb = max(0, t - .35)
            film = pellicule(labo(t, rot=0), t) if t > .35 else new(W, H, rgba((250, 236, 206)))
            im = cine(t, film); epaule(im, t, 'gauche', .92, nuance=.45, light='contre')
            caption(layer, "ARCHIVES SCP-066", .3, t, y=22, accent=CORAIL)
            once('st', 'static', t=.1); once('st2', 'chime', t=.45)
            return im, (1 + .16 * ease(t / a), 90, 140), layer, {'vignette': .45}
        if t < b:                                                      # la pelote, elle roule et pèse son kilo
            tt = t - a; k = ease_out(tt / 1.1); x = lerp(26, 90, k)
            im = pellicule(labo(t, x=x, rot=lerp(0, 16, k), saut=abs(math.sin(tt * 7)) * 5 * (1 - k)), t)
            caption(layer, "POIDS : 1 KG DE LAINE", a + .5, t, y=286, accent=CORAIL)
            once('ro', 'scurry', t=a); once('ro2', 'thud', t=a + .9); once('ro3', 'boing', t=a + .35)
            return im, (1.04 + .22 * ease(tt / (b - a)) + (.42 if tt > max(1.4, (b - a) * .62) else 0), 90, 208), layer, {'vignette': .4, 'grade': 'chaud'}
        if t < c:                                                      # une main gantée tire un brin : une note
            tt = t - b; j = clamp(quand("une note", -.1, b + 1.1) - b, .5, max(.55, c - b - .5))
            k = ease(tt / j) * .75 + .25 * ease((tt - j) / .5)
            im = labo(t, tire=max(.02, k), rot=16 + int(2 * ease(tt)), eclat_=.35 * math.exp(-max(0, tt - j) * 3) if tt > j else 0)
            im = crop2(im, 74, 104, 90, 160)
            if tt > j:
                u = tt - j
                for i in range(3):
                    croche(im, 104 + 24 * math.sin(i * 2 + u * 2), 176 - 62 * ease_out(u / 1.2) - i * 26, SIX[(4, 2, 0)[i]], clamp((u - i * .16) * 6), 1.7)
            once('ti', 'creak', t=b + .1); once('no', 'note', 0, t=b + j); once('no2', 'note', 2, t=b + j + .18); once('no3', 'note', 4, t=b + j + .34)
            return im, (1 + .08 * ease(tt / 2), 100, 150), layer, {'vignette': .35, 'grade': 'chaud'}
        if t < d:                                                      # six notes, six brins
            pas_ = min(.26, (d - c - .3) / 6)
            dep = lambda i: c + .10 + i * pas_
            im = harpe(t, 6, dep)
            for i in range(6):
                once(('h', i), 'note', i, t=dep(i))
            return im, (1 + .10 * ease((t - c) / (d - c)), 90, 170), layer, {'vignette': .35, 'grade': 'chaud'}
        tt = t - d                                                     # son visage : la lumière du cadeau
        vu = labo(d, rot=16, eclat_=.8).crop((40, 150, 140, 250)).resize((60, 60), Image.BILINEAR); q = np.array(vu); q[:, :, 3] = 150
        chat = tt > max(1.35, (self.dur - d) * .5)                     # dans ses verres : la pelote, puis deux oreilles pointues
        if chat:
            z = new(100, 100, (250, 200, 176, 255)); chaton(z, 50, 104, t, .95, clin=False); z = z.resize((60, 60), Image.BILINEAR); q = np.array(z); q[:, :, 3] = 190
            once('ch', 'miaou', t=t); once('ch2', 'boing', t=t)
        im = closeup(cine(t, labo(t, rot=16, eclat_=.9)), tt, 'curieux', 'content', round(clamp((tt - .45) / .3) * 4) / 4, light=ECRAN, yaw=.45, look=(.10, -.06), reflect=Image.fromarray(q), glint=(tt - .3) / .5 if .3 < tt < .8 else None)
        once('ca', 'chime', t=d + .35); once('ca2', 'note', 6, t=d + .5)
        return im, ((1.02 + .12 * ease(tt / 2)) if not chat else 1.50, 94 if not chat else 116, 160 if not chat else 150), layer, {'vignette': .4}


# ============================================================ S3 : les cadeaux, dans un monde tricoté
def tricot(grille, seuil=None):
    """Image 'tricotée' : chaque case de la grille (rangs x mailles x 3) devient une maille en V de 6x6."""
    g = np.asarray(grille, F); nr, nc = g.shape[:2]
    cx = XX % 6; y = YY - np.abs(cx - 2.5) * 1.05 + 4
    rang = np.clip((y // 6).astype(int), 0, nr - 1); maille = np.clip((XX // 6).astype(int), 0, nc - 1); f_ = (y / 6) % 1
    k = .60 + .46 * np.sin(np.pi * np.clip(f_, 0, 1)) - np.where(cx == 5, .30, 0) - np.where((cx == 2) | (cx == 3), .07, 0) + np.where((cx == 1) & (f_ < .5), .07, 0)
    a = g[rang, maille] * k[:, :, None]
    out = np.full((H, W, 4), 255, np.uint8); out[:, :, :3] = np.clip(a, 0, 255)
    if seuil is not None:
        out[rang >= seuil, :3] = (36, 20, 34)
    return Image.fromarray(out)


@lru_cache(maxsize=80)
def monde(quoi, rangs=99):
    g = np.zeros((56, 31, 3), F); r = rng(12)
    haut, bas = {'chat': ((250, 190, 170), (255, 226, 190)), 'gateau': ((120, 84, 150), (236, 150, 160)), 'chanson': ((60, 116, 150), (150, 206, 196))}[quoi]
    for y in range(56):
        g[y] = mix(haut, bas, min(1, y / 38))
        for x in range(31):
            if y > 41 + 2.4 * math.sin(x * .33):
                g[y, x] = {'chat': (150, 190, 120), 'gateau': (206, 96, 116), 'chanson': (72, 134, 120)}[quoi]
            if y > 47 + 2 * math.sin(x * .25 + 2):
                g[y, x] = {'chat': (104, 156, 104), 'gateau': (150, 60, 96), 'chanson': (44, 98, 104)}[quoi]
    def motif(rows, x0, y0, c):
        for j, l in enumerate(rows):
            for i, q in enumerate(l):
                if q == '#' and 0 <= y0 + j < 56 and 0 <= x0 + i < 31:
                    g[y0 + j, x0 + i] = c
    coeur, etoile = (".#.#.", "#####", "#####", ".###.", "..#.."), ("..#..", "..#..", "#####", ".###.", ".#.#.")
    if quoi == 'chat':
        motif(("..###..", ".#####.", "#######", "#######", "#######", ".#####.", "..###.."), 22, 9, (255, 236, 130))
        motif(coeur, 3, 10, (240, 110, 120)); motif(coeur, 13, 17, (246, 140, 140))
        motif((".####.....", "########..", "##########"), 2, 20, (255, 250, 240))
    elif quoi == 'gateau':
        for i in range(9):
            motif(etoile if i % 2 else ("#",), r.randrange(28), 8 + r.randrange(26), (255, 226, 130))
    else:
        for i in range(5):
            for x in range(31):
                g[13 + i * 3, x] = (214, 236, 226)
        for x, y in ((3, 20), (9, 17), (15, 14), (21, 17), (27, 11)):
            motif((".##", ".#.", ".#.", "##.", "##."), x, y, (30, 50, 78))
    return tricot(g, rangs if rangs < 56 else None)


def chaton(img, x, y, t, s=1.0, patte=0.0, tete=0, clin=False, joie=False):
    """Chaton tricolore, assis, de face, dessiné à plat. (x, y) = sol sous lui."""
    im = new(96, 104); d = ImageDraw.Draw(im); B, G, O, N = (252, 246, 236), (214, 200, 204), (238, 148, 62), (62, 48, 58)
    q = math.sin(t * 5)
    d.line([(68, 92), (84, 86), (87 + q * 3, 66), (80 + q * 5, 52)], fill=rgba(O), width=9, joint='curve'); d.line([(87 + q * 3, 66), (80 + q * 5, 52)], fill=rgba(N), width=9)
    d.ellipse([26, 50, 72, 100], fill=rgba(B)); d.pieslice([26, 50, 72, 100], 270, 40, fill=rgba(O)); d.ellipse([28, 60, 42, 84], fill=rgba(N)); d.ellipse([36, 62, 62, 100], fill=rgba(B))
    d.rounded_rectangle([34, 84, 46, 100], radius=5, fill=rgba(B)); d.line([38, 96, 38, 99], fill=rgba(G)); d.line([42, 96, 42, 99], fill=rgba(G))
    p = patte
    if p > .05:
        d.line([(58, 80), (68 + 6 * p, 74 - 26 * p)], fill=rgba(O), width=11); d.ellipse([62 + 6 * p, 66 - 28 * p, 76 + 6 * p, 80 - 28 * p], fill=rgba(B)); d.ellipse([67 + 6 * p, 71 - 28 * p, 71 + 6 * p, 75 - 28 * p], fill=rgba((244, 150, 150)))
    else:
        d.rounded_rectangle([51, 84, 63, 100], radius=5, fill=rgba(O)); d.line([55, 96, 55, 99], fill=rgba(mix(O, N, .4))); d.line([59, 96, 59, 99], fill=rgba(mix(O, N, .4)))
    h = tete
    for pts, c in (([(22, 26), (20, 2), (42, 14)], N), ([(74, 26), (78, 2), (54, 14)], O)):
        d.polygon([(a + h, b) for a, b in pts], fill=rgba(c))
    for pts in ([(26, 20), (24, 8), (36, 15)], [(70, 20), (73, 8), (60, 15)]):
        d.polygon([(a + h, b) for a, b in pts], fill=rgba((244, 160, 160)))
    d.ellipse([17 + h, 10, 79 + h, 60], fill=rgba(B)); d.pieslice([17 + h, 10, 79 + h, 60], 180, 262, fill=rgba(N)); d.pieslice([17 + h, 10, 79 + h, 60], 288, 360, fill=rgba(O)); d.ellipse([30 + h, 30, 66 + h, 59], fill=rgba(B))
    for ex in (35 + h, 61 + h):
        if clin or joie:
            d.arc([ex - 6, 32, ex + 6, 44], 190, 350, fill=rgba(INK), width=2)
        else:
            d.ellipse([ex - 7, 28, ex + 7, 44], fill=rgba(INK)); d.ellipse([ex - 6, 29, ex + 6, 43], fill=rgba((112, 190, 120))); d.ellipse([ex - 4, 30, ex + 4, 42], fill=rgba(INK)); d.rectangle([ex - 4, 31, ex - 2, 34], fill=rgba((255, 255, 255))); d.point((ex + 2, 39), fill=rgba((200, 230, 220)))
    d.polygon([(45 + h, 45), (51 + h, 45), (48 + h, 48)], fill=rgba((236, 120, 126))); d.arc([41 + h, 46, 48 + h, 53], 10, 160, fill=rgba(INK)); d.arc([48 + h, 46, 55 + h, 53], 20, 170, fill=rgba(INK))
    for sd in (-1, 1):
        for j in (0, 1):
            d.line([48 + h + sd * 18, 48 + j * 4, 48 + h + sd * 32, 46 + j * 7], fill=rgba((150, 136, 146)))
    im = outline(im)
    if s != 1:
        im = im.resize((int(im.width * s), int(im.height * s)), Image.NEAREST)
    paste(img, im, x - im.width / 2, y - im.height + 3 * s)


def gateau(img, x, y, t, flamme=1.0):
    im = new(110, 130); d = ImageDraw.Draw(im); M, ML, MD = (104, 58, 46), (160, 98, 70), (66, 34, 36)
    for i in range(10):                                                 # caissette plissée
        a0, a1 = 24 + i * 6.2, 24 + (i + 1) * 6.2; b0, b1 = 31 + i * 4.8, 31 + (i + 1) * 4.8
        d.polygon([(a0, 82), (a1, 82), (b1, 124), (b0, 124)], fill=rgba((244, 226, 190) if i % 2 else (206, 96, 116)))
    d.polygon([(78, 82), (86, 82), (79, 124), (72, 124)], fill=(40, 10, 40, 255)); d.polygon([(78, 82), (86, 82), (79, 124), (72, 124)], fill=rgba((150, 60, 88)))
    for (y0, w, h) in ((66, 36, 22), (52, 28, 20), (40, 18, 18)):         # glaçage en spirale
        d.ellipse([55 - w, y0, 55 + w, y0 + h], fill=rgba(MD)); d.ellipse([55 - w, y0, 55 + w, y0 + h - 4], fill=rgba(M)); d.arc([55 - w + 3, y0 + 2, 55 + w - 8, y0 + h - 6], 190, 290, fill=rgba(ML), width=3); d.point((55 - w * .5, y0 + 5), fill=rgba((236, 190, 150)))
    for i, (sx, sy) in enumerate(((36, 72), (48, 80), (64, 76), (76, 72), (42, 60), (68, 60), (56, 66), (50, 48), (62, 46))):
        d.line([sx, sy, sx + 3, sy + (1 if i % 2 else -1)], fill=rgba(SIX[i % 6]), width=2)
    d.rectangle([52, 14, 58, 44], fill=rgba(CREME))
    for i in range(4):
        d.line([52, 20 + i * 7, 58, 16 + i * 7], fill=rgba((236, 96, 110)), width=2)
    d.line([55, 10, 55, 14], fill=rgba(INK)); im = outline(im)
    paste(img, im, x - 55, y - 124)
    if flamme > 0:
        q = math.sin(t * 17) * 1.2; fx0, fy0 = x + q * .6, y - 118
        glow(img, x, fy0, 46 * flamme, (255, 200, 110), .8); d = DR(img); h = 11 * flamme + q
        d.polygon([(fx0 - 4, fy0 + 3), (x + q, fy0 - h), (fx0 + 4, fy0 + 3), (fx0, fy0 + 5)], fill=rgba((255, 150, 50))); d.polygon([(fx0 - 2, fy0 + 3), (x + q * .6, fy0 - h * .55), (fx0 + 2, fy0 + 3)], fill=rgba((255, 244, 180)))


def guitare(img, x, y, t, frappe=0.0, rot=0):
    im = new(200, 250); d = ImageDraw.Draw(im); B, BD, BL = (214, 142, 76), (150, 86, 52), (250, 198, 124)
    d.ellipse([46, 128, 154, 236], fill=rgba(BD)); d.ellipse([58, 72, 142, 150], fill=rgba(BD)); d.ellipse([50, 130, 150, 231], fill=rgba(B)); d.ellipse([62, 75, 138, 150], fill=rgba(B)); d.rectangle([70, 118, 130, 146], fill=rgba(B))
    d.arc([54, 134, 146, 227], 150, 250, fill=rgba(BL), width=4); d.arc([66, 79, 134, 146], 170, 260, fill=rgba(BL), width=4)
    d.ellipse([80, 122, 120, 162], fill=rgba((120, 66, 46))); d.ellipse([84, 126, 116, 158], fill=rgba((46, 22, 30)))
    d.rectangle([90, 0, 110, 132], fill=rgba((92, 54, 46)))
    for i in range(8):
        d.line([90, 14 + i * 15, 110, 14 + i * 15], fill=rgba((206, 190, 160)))
    d.rectangle([78, 190, 122, 198], fill=rgba((74, 40, 40))); im = outline(im); d = ImageDraw.Draw(im)
    for i in range(6):
        am = math.sin(t * 60 + i) * 2.4 * math.exp(-((t * 2.2 - i * .12) % 1) * 3)
        d.line([92.5 + i * 3, 0, 92.5 + i * 3 + am, 100, 88 + i * 4.8, 192], fill=rgba(SIX[i]))
    im = im.rotate(rot, resample=Image.NEAREST)
    paste(img, im, x - 100, y - 125)


class E3:
    dur, apres = 9.4, .7

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d = minutage(("un gateau", -.15, 2.9), ("et une chanson", -.15, 5.3), ("qui interdit", -.15, 6.5), ("sans un adulte", -.25, 8.6), mini=1.2)
        if t < a:                                                      # le chaton : le décor se tricote, il attrape le fil
            rg = int(8 + 60 * ease_out(t / .55))
            im = monde('chat', rg if rg < 56 else 99).copy()
            qx, qy = 142 + 16 * math.sin(t * 3.4), 150 + 12 * math.cos(t * 4.6)
            brin(im, [(196, 40), (176, 84), (160 + 8 * math.sin(t * 3), 120), (qx, qy)], 4, CORAIL)
            ap = ease_out((t - .25) / .3); coup = max(0, math.sin((t - .8) * 5.2)) if t > .8 else 0
            if ap > 0:
                d_ = DR(im); d_.ellipse([42, 256, 140, 268], fill=(40, 70, 50, 130))
                chaton(im, 88, 264 + 60 * (1 - ap), t, 1.55, round(coup * 4) / 4, round(2 * math.sin(t * 2.6)), auto_blink(t, 1.9), joie=t > a - .55)
            once('po', 'chime', t=.15); once('mi', 'miaou', t=.75); once('mi2', 'miaou', t=1.9)
            for i in range(6):
                once(('ma', i), 'paper' if i % 2 else 'hop', t=.05 + i * .09)
                once(('cp', i), 'boing', t=1.0 + i * 1.2)
            caption(layer, "CHATON : 17 MINUTES", .6, t, y=22, accent=CORAIL)
            return im, (1 + .10 * ease(t / a) + (.55 if t > max(1.4, a * .62) else 0), 90, 176), layer, {'vignette': .25, 'grade': 'reve'}
        if t < b:                                                      # le gâteau ; la bougie s'allume sur « bougie »
            tt = t - a; f = clamp(quand("sa bougie", .05, a + 1.5) - a, .45, max(.5, b - a - .45))
            im = monde('gateau').copy(); ch = ease_out(tt / .28); y = lerp(150, 262, ch) - abs(math.sin(clamp((tt - .28) / .3) * math.pi)) * 12
            DR(im).ellipse([44, 254, 136, 268], fill=(60, 16, 50, 130))
            on = ease_out((tt - f) / .2) if tt > f else 0
            lay = new(W, H); gateau(lay, 90, y, t, on); im.alpha_composite(lay)
            eclairer(im, [(90, 140, 170, AMBRE, 1.3 * on)], tuple(lerp(.70, .44, on) for _ in range(3)))
            for i in range(9):                                        # confettis de laine
                u = (tt * .5 + i / 9) % 1; DR(im).rectangle([12 + i * 19 + 6 * math.sin(t * 3 + i), 60 + 220 * u, 14 + i * 19 + 6 * math.sin(t * 3 + i), 63 + 220 * u], fill=rgba(SIX[i % 6]))
            once('ga', 'boing', t=a); once('ga2', 'thud', t=a + .28); once('bo', 'switch', t=a + f); once('bo2', 'chime', t=a + f + .05)
            for i in range(4):
                once(('gn', i), 'note', (0, 2, 4, 6)[i], t=a + f + .15 + i * .14)
            return im, (1.02 + .22 * ease(tt / (b - a)), 90, 180), layer, {'vignette': .3, 'grade': 'chaud'}
        if t < c:                                                      # la chanson
            tt = t - b
            im = monde('chanson').copy(); guitare(im, 92, 196 + 80 * (1 - ease_out(tt / .3)), t, rot=round(6 * math.sin(tt * 3.4)))
            for i in range(6):
                x, y, al = fx.bell_float(tt, i, 6, 30 + i * 25, 210, 130, 12, .5); croche(im, x, y, SIX[i], al / 255, 1.4)
            for i in range(7):
                once(('gu', i), 'note', (0, 4, 2, 5, 3, 6, 1)[i], t=b + .1 + i * .24)
            return im, (1 + .10 * ease(tt / (c - b)), 92, 180), layer, {'vignette': .3, 'grade': 'reve'}
        if t < d:                                                      # les paroles : l'ombre des ciseaux passe sur le tricot
            tt = t - c; k = ease_out(tt / .35)
            im = monde('chanson').copy()
            ciseaux(im, 92, lerp(-60, 178, k), 28 + 4 * math.sin(t * 5), .20 + .16 * abs(math.sin(tt * 5)), 1.55)
            if tt > .55:                                               # panneau d'interdiction, brodé
                q = ease_out((tt - .55) / .18); d_ = DR(im); R = lerp(130, 72, q)
                for w, c_ in ((15, INK), (11, (226, 46, 60))):
                    d_.ellipse([92 - R - w / 2, 176 - R - w / 2, 92 + R + w / 2, 176 + R + w / 2], outline=rgba(c_), width=w); z = R * .70; d_.line([92 - z, 176 - z, 92 + z, 176 + z], fill=rgba(c_), width=w)
            once('sc', 'ciseaux', t=c + .1); once('sc2', 'ciseaux', t=c + .45); once('st', 'hit', t=c + .56); once('st2', 'boop', t=c + .6); once('sc3', 'ciseaux', t=c + 1.2)
            caption(layer, "OBJETS COUPANTS : NON !", c + .5, t, y=286, accent=ALERTE)
            return im, (1 + .08 * ease(tt / (d - c)) + (.32 if tt > max(1.5, (d - c) * .62) else 0), 92, 176), layer, {'vignette': .35, 'tension': .2, 'choc': .4 * math.exp(-(tt - .55) * 8) if tt > .55 else 0}
        tt = t - d                                                     # le docteur a compris la suite avant nous
        im, cam = reaction(cine(t, monde('chanson')), tt, 'rire', 'inquiet', t0=.45, light=ECRAN, yaw0=.62, yaw=.15, look=(-.05, .02), geste='bouche')
        once('ga3', 'boop', t=d + .7); once('ga4', 'static', t=d + 1.1)
        return im, cam, layer, {'vignette': .4, 'tension': .15}


# ============================================================ S4 : 18 avril 2008, les ciseaux
@lru_cache(None)
def _essai():
    f = new(W, H); f.paste(matiere('carrelage', W, 244, (178, 194, 190), 4, taille=16, n=9), (0, 0)); d = ImageDraw.Draw(f)
    f.paste(matiere('beton', W, 40, (92, 104, 108), 3), (0, 0)); d = ImageDraw.Draw(f); d.line([0, 40, W, 40], fill=rgba((40, 48, 56)))
    d.rectangle([92, 74, 172, 124], fill=rgba((52, 60, 70))); d.rectangle([96, 78, 168, 120], fill=rgba((24, 36, 46)))                   # vitre sans tain
    for i in range(3):
        d.polygon([(106 + i * 20, 78), (112 + i * 20, 78), (98 + i * 20, 120), (92 + max(4, i * 20), 120)], fill=rgba((40, 58, 70)))
    d.ellipse([20, 78, 44, 102], fill=rgba((50, 56, 66))); d.ellipse([22, 80, 42, 100], fill=rgba((240, 238, 226))); d.line([32, 90, 32, 83], fill=rgba(INK)); d.line([32, 90, 38, 92], fill=rgba(INK))
    salir(f, (120, 130, 96), .66, 6, 18, (0, 40, W, 244), .5); ombrer(f, (0, 40, W, 244), 'haut', .5, 40)
    f.paste(sol('carrelage', 78, (134, 146, 146), 6, taille=22), (0, 242)); d = ImageDraw.Draw(f); d.rectangle([0, 238, W, 243], fill=rgba((74, 88, 94)))
    return f


TY = 230                                                               # hauteur du plateau


def essai(t, x_bal=112, rot=0, bras=0.0, homme=30, marche=None, rouge=0.0, neon=1.0, etat='doux', saut=0, ouv=.3, yeux=0.0, cri=False, peur=0.0, chute=None):
    im = _essai().copy(); d = DR(im)
    d.rectangle([44, 48, 134, 54], fill=rgba((60, 70, 78))); d.rectangle([46, 50, 132, 53], fill=rgba((244, 255, 250) if neon > .3 and rouge < .5 else (90, 100, 104)))
    # table en acier
    d.rectangle([76, TY, 176, TY + 5], fill=rgba((70, 82, 92))); d.line([76, TY - 1, 176, TY - 1], fill=rgba((226, 238, 242))); d.line([80, TY + 18, 170, TY + 18], fill=rgba((60, 72, 82)), width=2)
    for x in (80, 166):
        d.rectangle([x, TY + 6, x + 4, 276], fill=rgba((92, 106, 116))); d.line([x, TY + 6, x, 276], fill=rgba((168, 184, 194)))
    ground_shadow(im, 124, 278, 96, strength=110)
    h = detenu(t, bras, marche, cri, peur, FROID if rouge < .5 else (255, 120, 104))
    ground_shadow(im, homme + 17, 276, 24, light_x=60, strength=130)
    if bras > .25 and chute is None:                                    # les ciseaux, derrière les doigts
        ciseaux(im, homme + h.main[0] + 9, 213 + h.main[1] - 1, -84, ouv, .26)
    paste(im, h, homme, 276 - 63)
    if chute is not None:                                              # il les a lâchés : ils tournent, rebondissent
        y = min(272, 214 + 150 * chute * chute * 2.2); ciseaux(im, homme + 44 + 26 * min(chute, .6), y, 300 * min(chute, .45) - 84, .5, .26)
    if etat == 'doux':
        b = laine(21, int(rot) % 24, 3, 'doux', 3.0); ground_shadow(im, x_bal, TY, 34, strength=120); paste(im, b, x_bal - b.width / 2, TY - 21 - saut - b.height / 2 + 1)
    else:
        chose(im, x_bal, TY - 22 - saut, 21, t, yeux, None, agite=etat, L=2.2, n=10, vit=11)
    if rouge < .5:
        faisceau(im, 89, 54, math.pi / 2, 230, .30, FROID, .20 * neon, 40)
    p = .55 + .45 * math.sin(t * 12)
    eclairer(im, [(89, 60, 170, FROID, 1.1 * neon * (1 - rouge)), (110, TY, 100, FROID, .5 * neon * (1 - rouge), .6), (homme + 20, 236, 58, (255, 236, 214), .55 * neon * (1 - rouge))]
             + ([(150, 60, 220, ALERTE, 1.3 * p), (x_bal, TY - 24, 90, (255, 90, 90), .9), (homme + 22, 238, 62, (255, 170, 150), 1.0)] if rouge else []), tuple(lerp(a, b, rouge) for a, b in zip((.42, .46, .52), (.30, .16, .24))))
    return im


class E4:
    dur, apres = 10.0, 2.1

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d, e = minutage(("des ciseaux", -.35, 2.6), ("elle recule", -.12, 3.6), ("deuxieme essai", -.12, 5.4), ("et la elle parle", -.12, 6.5), ("l'homme", -.12, 8.6), mini=.95)
        non = max(e + .5, quand("repond non", .28, 9.3)); mue = max(non + .45, quand("repond non", .35, 9.6, fin=True))
        if t < a:                                                      # la salle, l'homme en orange
            L_ = max(1.0, a - .25); u = t / L_                           # il entre, s'arrête, puis se force à avancer
            x = lerp(-30, 14, u / .52) if u < .52 else (14 if u < .74 else lerp(14, 32, min(1, (u - .74) / .24)))
            pas = u < .52 or .74 < u < .98
            im = essai(t, x_bal=118, marche=(x / 26) % 1 if pas else None, homme=x, rot=int(math.sin(t * 1.5) * 1.5), cri=.56 < u < .70)
            caption(layer, "18 AVRIL 2008", .25, t, y=22, accent=CORAIL)
            for i, v in enumerate((.10, .30, .50, .78, .94)):
                once(('p', i), 'step', 'tile', t=v * L_)
            once('ne', 'buzz', t=.4)
            return im, (1.08 + .34 * ease(t / a), lerp(90, 76, ease(t / a)), 212), layer, {'vignette': .35, 'grade': 'froid'}
        if t < b:                                                      # les ciseaux, en gros, s'ouvrent devant la pelote
            tt = t - a; im = _essai().copy(); im = fx.flouter(im, 3.5); q = laine(74, 0, 3, 'doux', 5.2); paste(im, q, 96 - 60, 230 - 75)
            ciseaux(im, 98, lerp(20, 104, ease_out(tt / .3)), 180 + 8 * math.sin(tt * 3), round(.10 + .34 * abs(math.sin(tt * 4.2)), 2), 1.7)
            eclairer(im, [(60, 60, 200, FROID, 1.0)], (.5, .52, .6))
            for i in range(4):
                once(('c', i), 'ciseaux', t=a + .12 + i * .74)
            return im, (1 + .16 * ease(tt / 1.2), 96, 150), layer, {'vignette': .4, 'tension': .2, 'grade': 'froid'}
        if t < c:                                                      # elle couine, elle roule un mètre plus loin
            tt = t - b; k = ease_out((tt - .42) / .5); x = lerp(108, 146, k); tr = math.sin(t * 60) * 1.2 if tt < .42 or tt > 1.0 else 0
            im = essai(t, x_bal=x + tr, rot=lerp(0, 9, k), bras=lerp(1.0, .55, k), homme=lerp(36, 26, k), cri=.42 < tt < 1.2, peur=.45 * k, ouv=.08 if tt < .3 else .35, saut=4 * abs(math.sin(clamp((tt - .42) / .5) * math.pi * 2)))
            if tt > .42:
                for i in range(3):
                    croche(im, x - 14 + i * 9, 176 - 18 * ease_out((tt - .42) / .8) - i * 7, (255, 240, 200), clamp(1.6 - tt), .7)
            once('co', 'couine', t=b + .40); once('co2', 'couine', t=b + .72); once('sn', 'ciseaux', t=b + .18); once('rl', 'scurry', t=b + .45); once('co3', 'couine', t=b + 1.3)
            caption(layer, "RECUL : 1 MÈTRE", b + .5, t, y=286, accent=CORAIL)
            z = ease(tt / 1.0)
            return im, (1.42 - .20 * z, lerp(84, 96, z), 214), layer, {'vignette': .35, 'grade': 'froid'}
        if t < d:                                                      # deuxième essai : l'ombre des lames sur la laine
            tt = t - c; k = ease(tt / max(.6, (d - c) * .7))
            im = new(W, H, rgba((120, 136, 140))); im.paste(fx.flouter(_essai(), 5), (0, 0)); tr = round(math.sin(t * 50) * 1.1)
            q = laine(88, 9, 3, 'doux', 6.0); paste(im, q, 90 - q.width / 2 + tr, 214 - q.height / 2)
            om = silhouette(_ciseaux(round(.42 - .34 * k, 2), 1.9), (30, 10, 40), 130).rotate(200, resample=Image.NEAREST); m = np.array(om); lay = new(W, H); paste(lay, om, 104 - om.width / 2, max(0, lerp(-30, 60, k))) if om.height <= H else None
            z = np.array(lay); z[np.hypot(XX - 90 - tr, YY - 214) > 88] = 0; im.alpha_composite(Image.fromarray(z))
            ciseaux(im, 126, lerp(-50, 74, k), 200, .42 - .34 * k, 1.35)
            eclairer(im, [(130, 40, 220, FROID, 1.0)], (.40, .42, .52))
            once('d1', 'ciseaux', t=c + .15); once('d2', 'ciseaux', t=c + .7); once('d3', 'couine', t=c + .45); once('d4', 'whisper', t=c + .1)
            return im, (1 + .18 * k, 96, 170), layer, {'vignette': .45, 'tension': .35, 'grade': 'froid'}
        if t < e:                                                      # elle parle
            tt = t - d; dit = clamp(quand("es tu eric", -.05, d + 1.0) - d, .35, max(.4, e - d - .7))
            im = essai(t, x_bal=104, rot=9, bras=.85, homme=32, peur=.25 if tt > dit else 0, cri=tt > dit, neon=.5 if int(t * 11) % 5 == 0 else 1.0, saut=2 * abs(math.sin(t * 16)) if tt > dit else 0)
            im = crop2(im, 35, 134, 90, 160)
            if tt > dit:                                               # les mots sortent en ondes de fil
                for i in range(3):
                    u = (tt - dit - i * .22) / 1.1
                    if 0 < u < 1:
                        q = 40 + 70 * u; DR(im).ellipse([138 - q, 150 - q, 138 + q, 150 + q], outline=(236, 90, 96, int(190 * (1 - u))), width=3)
            once('si', 'switch', t=d + .05); once('e1', 'eric', .5, t=d + dit); once('e2', 'hit', t=d + dit); once('e3', 'buzz', t=d + .2)
            caption(layer, "ES-TU ERIC ?", d + dit, t, y=286, accent=ALERTE, glitch=True)
            return im, (1 + .20 * ease(tt / (e - d)) * .6, 96, 164), layer, {'vignette': .5, 'tension': .35, 'choc': .5 * math.exp(-(tt - dit) * 6) if tt > dit else 0, 'grade': 'froid'}
        if t < mue:                                                    # l'homme : non
            tt = t - e; n = t - non
            img = closeup(essai(t, bras=0, homme=-60), tt, 'inquiet', 'determine', 0 if n < -.15 else 1, light='froid', yaw=.40, look=(.10, -.18), roll=0, bouche=.45 if 0 < n < .28 else .0, blink=False if n > -.25 else True, **HOMME)
            caption(layer, "NON.", non, t, y=286, accent=ORANGE)
            once('n1', 'drip', t=e + .2); once('n2', 'boop', t=non)
            return img, (1.04 + .10 * ease(tt / 1.4), 90, 165), layer, {'vignette': .45, 'tension': .3, 'grade': 'froid'}
        tt = t - mue                                                   # la métamorphose
        for i in range(12):
            once(('fx', i), 'faux', i, t=mue + .12 + i * .16)
        once('m1', 'reveal', t=mue); once('m2', 'slam', t=mue + .02); once('m3', 'fouet', t=mue + .5); once('m4', 'fouet', t=mue + .95); once('m5', 'fouet', t=mue + 1.4); once('m6', 'clank', t=mue + .55); once('m7', 'clank', t=mue + .8)
        if tt < 1.15:
            k = ease_out(tt / .7)
            im = essai(t, x_bal=120, bras=.4, homme=lerp(34, 14, ease_out(tt / .45)), peur=min(1, tt / .12), cri=True, chute=tt, rouge=1, etat=max(.1, k), yeux=lambda i: ease((tt - .3 - i * .07) / .12), saut=8 * math.sin(clamp(tt / .3) * math.pi))
            im = shake(im, t, 2 if tt < .6 else 1)
            return im, (1.12 + .16 * k, 90, 206), layer, {'vignette': .5, 'tension': .8, 'choc': math.exp(-tt * 5), 'grade': 'alerte'}
        u = tt - 1.15                                                  # contre-plongée : elle nous regarde
        im = _essai().copy(); im = fx.flouter(im, 4); chose(im, 90, 186, 62, t, 1.0, None, agite=1.25, L=1.9, n=11, vit=9)
        p = .55 + .45 * math.sin(t * 12); eclairer(im, [(90, 180, 170, (255, 110, 100), 1.25), (30, 30, 200, ALERTE, .8 * p)], (.24, .14, .22))
        return shake(im, t, 1), (1.0 + .18 * ease_out(u / 1.2), 90, 180), layer, {'vignette': .5, 'tension': .8, 'choc': .7 * math.exp(-u * 6), 'grade': 'alerte'}


# ============================================================ S5 / S6 : la chambre du bras robotisé
@lru_cache(None)
def _chambre():
    f = new(W, H); f.paste(matiere('beton', W, 252, (92, 106, 118), 21, taille=52, n=9), (0, 0)); salir(f, (54, 70, 74), .56, 3, 30, (0, 0, W, 252)); fissures(f, 5, 7, (30, 80, W, 240), 50)
    d = ImageDraw.Draw(f)
    for y in (206, 214):
        for x in range(-14, W, 16):
            if y == 206:
                d.polygon([(x, 218), (x + 8, 206), (x + 16, 206), (x + 8, 218)], fill=rgba((226, 182, 52)))
    d.line([0, 205, W, 205], fill=rgba((36, 40, 52))); d.line([0, 219, W, 219], fill=rgba((36, 40, 52)))
    for (x0, y0, x1, y1, a, l) in ((104, 150, 160, 90, 0, 0), (120, 196, 172, 150, 0, 0), (66, 190, 90, 120, 0, 0), (140, 120, 176, 128, 0, 0)):           # griffures dans le béton
        for q in range(3):
            d.line([x0 + q * 4, y0 + q, x1 + q * 4, y1 + q], fill=rgba((44, 48, 60))); d.line([x0 + q * 4 + 1, y0 + q, x1 + q * 4 + 1, y1 + q], fill=rgba((150, 162, 172)))
    d.rectangle([0, 112, 38, 252], fill=rgba((40, 44, 56))); p = matiere('metal', 32, 134, (116, 126, 140), 3, taille=16); f.paste(p, (0, 118)); d = ImageDraw.Draw(f); d.rectangle([8, 134, 24, 154], fill=rgba((150, 206, 216))); d.line([10, 152, 20, 138], fill=rgba((230, 250, 250)))
    d.rectangle([56, 84, 128, 108], fill=rgba((28, 30, 42))); d.rectangle([58, 86, 126, 106], fill=rgba((46, 50, 64))); d.line([58, 86, 126, 86], fill=rgba((120, 130, 146)))        # tableau des six notes
    ombrer(f, (0, 0, W, 252), 'haut', .6, 70)
    f.paste(sol('beton', 70, (104, 114, 122), 5, taille=40), (0, 250)); d = ImageDraw.Draw(f); d.line([0, 250, W, 250], fill=rgba((40, 44, 56)))
    return f


def boite(img, x, y, s=1.0, couvercle=0.0, fond=False, use=1.0):
    """La boîte en carbure de tungstène, 46x34 ; couvercle 0 = fermé, 1 = ôté. (x, y) = milieu du bas."""
    d = DR(img); w, h = 23 * s, 34 * s
    if fond:
        d.rectangle([x - w, y - h, x + w, y], fill=rgba((16, 14, 24))); return
    d.rectangle([x - w - 1, y - h * .62, x + w + 1, y + 1], fill=rgba(INK)); t_ = _tole(int(2 * w), int(h * .62)); img.paste(t_, (int(x - w), int(y - h * .62)))
    d.line([x - w, y - h * .62, x + w, y - h * .62], fill=rgba((190, 200, 216)))
    if couvercle < 1:
        yy = y - h - 44 * couvercle; d.rectangle([x - w - 2, yy, x + w + 2, yy + h * .30], fill=rgba(INK)); img.paste(_tole(int(2 * w), int(h * .24)), (int(x - w), int(yy + 1))); d.line([x - w, yy + 1, x + w, yy + 1], fill=rgba((206, 214, 230)))
        if couvercle <= 0:
            d.rectangle([x - w - 1, y - h * .74, x + w + 1, y - h * .60], fill=rgba((24, 22, 34)))


@lru_cache(maxsize=16)
def _tole(w, h):
    p = matiere('metal', w, h, (84, 88, 106), 12, taille=60, n=8); d = ImageDraw.Draw(p)
    for i in range(w // 5):
        r = rng(i + w); x, y = r.randrange(w), r.randrange(max(1, h)); d.line([x, y, x + r.randint(-9, 9), y + r.randint(4, 12)], fill=rgba((158, 166, 184)))
    return p


def bras_robot(img, cx, cy, casse=0.0, t=0.0):
    """Bras jaune accroché au plafond, pince en (cx, cy) ; casse 0..1 : il lâche."""
    ax, ay = 146, 44; cx, cy = lerp(cx, 168, casse), lerp(cy, 196 + 3 * math.sin(t * 3), casse)
    L1, L2 = 74, 78; D = clamp(math.hypot(cx - ax, cy - ay), 12, L1 + L2 - 1); th = math.atan2(cy - ay, cx - ax); k = math.acos(clamp((L1 ** 2 + D * D - L2 ** 2) / (2 * L1 * D), -1, 1)) * (-1)
    ex, ey = ax + math.cos(th + k) * L1, ay + math.sin(th + k) * L1
    d = DR(img); d.rectangle([ax - 16, 0, ax + 16, 40], fill=rgba((60, 66, 80)), outline=rgba(INK)); d.line([ax - 14, 0, ax - 14, 39], fill=rgba((130, 140, 156)))
    J = (234, 178, 46)
    for (x0, y0, x1, y1, w) in ((ax, ay, ex, ey, 13), (ex, ey, cx, cy, 9)):
        d.line([x0, y0, x1, y1], fill=rgba(INK), width=w + 2); d.line([x0, y0, x1, y1], fill=rgba(J), width=w); nx, ny = -(y1 - y0), x1 - x0; n = math.hypot(nx, ny) + 1e-6; q = w * .28
        d.line([x0 + nx / n * q, y0 + ny / n * q, x1 + nx / n * q, y1 + ny / n * q], fill=rgba((255, 226, 130)), width=2); d.line([x0 - nx / n * q, y0 - ny / n * q, x1 - nx / n * q, y1 - ny / n * q], fill=rgba((168, 112, 32)), width=2)
    for x, y, r in ((ax, ay, 10), (ex, ey, 9), (cx, cy, 6)):
        d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=rgba(INK)); d.ellipse([x - r, y - r, x + r, y + r], fill=rgba((96, 104, 120))); d.ellipse([x - r * .5, y - r * .5, x + r * .4, y + r * .4], fill=rgba((186, 196, 208)))
    for sd in (-1, 1):
        d.line([cx, cy, cx + sd * 10, cy + 8, cx + sd * 7, cy + 18], fill=rgba(INK), width=5); d.line([cx, cy, cx + sd * 10, cy + 8, cx + sd * 7, cy + 18], fill=rgba((150, 160, 174)), width=3)
    return ex, ey


def etincelles(img, x, y, t, n=14, seed=1, col=(255, 220, 130), r0=34):
    d = DR(img)
    for i in range(n):
        r = rng(seed * 97 + i + int(t * 5) * 13); u = (t * 5) % 1; a = r.uniform(0, math.tau); q = r.uniform(.3, 1) * r0 * u
        px, py = x + math.cos(a) * q, y + math.sin(a) * q + 16 * u * u
        d.line([px, py, px - math.cos(a) * 4, py - math.sin(a) * 4], fill=rgba(col, int(255 * (1 - u))))
    glow(img, x, y, 22, col, .5)


def chambre(t, n=0, cible=None, casse=1.0, pince=(112, 146), doc=None, agite=1.0, lum=1.0, rouge=0.0, ouvert=1.0, couv=1.0, bete=True, amb=None, haut=0.0, av=None):
    """n = nombre de notes allumées au tableau ; doc = fonction de dessin."""
    im = _chambre().copy(); d = DR(im)
    L = [(150, 40, 130, FROID, .75 * lum), (16, 150, 60, FROID, .5 * lum), (112, 190, 100, (255, 120, 110), .75)]
    for i in range(6):
        x = 65 + i * 10.6; on = i < n
        d.ellipse([x - 4, 92, x + 4, 100], fill=rgba(INK)); d.ellipse([x - 3, 93, x + 3, 99], fill=rgba(SIX[i] if on else mix(SIX[i], NOIR, .80)))
        if on:
            d.point((x - 1, 94), fill=rgba((255, 255, 255))); L.append((x, 96, 44, SIX[i], .55))
    ground_shadow(im, 112, 270, 54, strength=130)
    d.polygon([(90, 226), (134, 226), (140, 270), (84, 270)], fill=rgba(INK)); im.paste(matiere_socle(), (91, 227), _masque_socle()); d.rectangle([84, 222, 140, 228], fill=rgba((120, 130, 146)), outline=rgba(INK)); d.line([85, 223, 139, 223], fill=rgba((206, 216, 228)))
    bras_robot(im, *pince, casse, t)
    if bete:
        boite(im, 112, 222, 1.0, 1.0, fond=True)
        chose(im, 112, 196 - 16 * haut, 19, t, ouvert, cible, agite=agite, L=2.3, n=9, devant=3, vit=10, larg=3)
    boite(im, 112, 222, 1.0, couv)
    if doc:
        doc(im)
    reflet(im, 252, .24)
    p = .55 + .45 * math.sin(t * 9)
    if rouge:
        L += [(20, 40, 220, ALERTE, 1.0 * p * rouge)]
    eclairer(im, L, amb or (.38 * lum + .04, .42 * lum + .04, .52 * lum + .06))
    for i in range(n):
        glow(im, 65 + i * 10.6, 96, 11, SIX[i], .7)
    brume(im, t, 232, 306, (150, 160, 190), .22 * max(.3, lum)); poussieres(im, t, 5, 24)
    return im


@lru_cache(None)
def matiere_socle():
    return matiere('beton', 48, 43, (110, 118, 130), 7, taille=20)


@lru_cache(None)
def _masque_socle():
    m = Image.new("L", (48, 43), 0); ImageDraw.Draw(m).polygon([(0, 0), (42, 0), (47, 42), (-5, 42)], fill=255); return m


def dedans(t, k=1.0):
    """Dans la boîte : les brins usent le métal, copeaux et étincelles."""
    im = _interieur().copy(); q = math.floor(t * 15) / 15
    for i, (x0, y0, a) in enumerate(((-8, 250, -.5), (188, 270, 3.7), (-8, 130, .3), (188, 110, 2.8), (90, 330, -1.6))):
        pts = serpent(x0, y0, a, 130 + 20 * math.sin(q * 9 + i), q, i, .55, 17, 6); brin(im, pts, 8, mix(ROUGE, (110, 10, 40), i % 3 * .3))
        x, y = pts[-1]
        if int(t * 15 + i) % 3 != 0:
            etincelles(im, clamp(x, 10, 170), clamp(y, 20, 300), t + i * .21, 12, i, r0=30)
    b = laine(44, int(2 * math.sin(q * 6)) % 24, 3, 'rouge', 4.6); paste(im, b, 90 - b.width / 2, 296 - b.height / 2)
    for i, (x, y, r) in enumerate(((74, 284, 13), (106, 292, 11), (92, 268, 8))):
        oeil(im, x, y, r, (math.sin(q * 7 + i), -.7), 1.0)
    eclairer(im, [(90, 180, 180, (255, 190, 130), .9), (90, 300, 120, (255, 90, 90), .7)], (.34, .28, .40))
    return im


@lru_cache(None)
def _interieur():
    im = matiere('metal', W, H, (92, 98, 120), 31, taille=90, n=9); d = ImageDraw.Draw(im); r = rng(8)
    for i in range(90):                                                 # sillons
        x, y = r.uniform(0, W), r.uniform(0, H); a = r.gauss(-.9, .5); l = r.uniform(12, 52); g = 1 + (i % 5 == 0)
        d.line([x, y, x + math.cos(a) * l, y + math.sin(a) * l], fill=rgba((34, 32, 48)), width=g); d.line([x + 1, y + g, x + 1 + math.cos(a) * l, y + g + math.sin(a) * l], fill=rgba((186, 194, 214)))
    ombrer(im, (0, 0, W, H), 'gauche', .7, 40); ombrer(im, (0, 0, W, H), 'droite', .7, 40); ombrer(im, (0, 0, W, H), 'haut', .7, 60)
    return im


def doc_sprite(x, y=270, rim=((255, 120, 110), 'droite'), **kw):
    def f(im):
        s, _ = doctor(rim=rim, **kw); ground_shadow(im, x + 18, y, 20, light_x=112); paste(im, s, x, y - 64)
    return f


class E5:
    dur, apres = 11.0, .5

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d, e = minutage(("ses brins", -.12, 2.2), ("et rongent", -.12, 3.9), ("des qu'un humain", -.12, 6.7), ("elle joue", -.12, 8.3), ("six secondes", -.55, 9.9), mini=1.1)
        if t < a:                                                      # les yeux suivent une lumière
            lx, ly = 90 + 70 * math.sin(t * 2.1 - .6), 120 + 34 * math.cos(t * 2.7)
            im = new(W, H, rgba((26, 20, 34))); im.paste(_interieur(), (0, 0)); chose(im, 90, 184, 60, t, lambda i: ease((t - .08 - i * .10) / .14), (lx, ly), agite=.8, L=1.2)
            eclairer(im, [(lx, ly, 96, (255, 244, 214), 1.35), (90, 200, 130, (255, 110, 110), .55)], (.20, .15, .26)); glow(im, lx, ly, 26, (255, 246, 214), .9)
            for i in range(7):
                once(('y', i), 'boop' if i % 2 else 'hop', t=.10 + i * .10)
            once('yr', 'eric', .30, t=.95)
            return im, (1.02 + .14 * ease(t / a), 90, 184), layer, {'vignette': .5, 'tension': .3}
        if t < b:                                                      # un fouet sectionne le bras robotisé
            tt = t - a; hit = min(.72, (b - a) * .45); k = ease_out((tt - hit) / .35)
            def fouets(im):
                for i, (dt, ang) in enumerate(((0, -1.05), (.26, -2.3), (hit - .08, -.95), (hit + .5, -2.0), (hit + .85, -.6))):
                    u = (tt - dt) / .22
                    if 0 < u < 1.6:
                        l = 130 * math.sin(clamp(u / 1.6) * math.pi); a_ = ang + (u - .8) * .9
                        brin(im, serpent(112, 190, a_, l, t * 2, i, .30, 9, 5), 3, ROUGE)
            im = chambre(t, 0, (150, 60), casse=k, pince=(112, 144 + 3 * math.sin(t * 6)), agite=1.3, doc=fouets)
            if hit < tt < hit + .9:
                etincelles(im, 150, 110, t, 20, 4, r0=46)
            if hit < tt < hit + .3:
                im = shake(im, t, 2)
            for i, dt in enumerate((0.02, .26, hit - .1, hit + .5, hit + .85)):
                once(('fo', i), 'fouet', t=a + dt)
            once('cl', 'clank', t=a + hit); once('cl2', 'slam', t=a + hit + .02); once('cl3', 'buzz', t=a + hit + .2); once('cl4', 'clank', t=a + hit + .4)
            return im, (1.0 + .12 * ease(tt / (b - a)), 116, 168), layer, {'vignette': .4, 'tension': .35, 'choc': .8 * math.exp(-(tt - hit) * 6) if tt > hit else 0}
        if t < c:                                                      # dans la boîte
            tt = t - b; m = (c - b) * .52; im = dedans(t)
            if tt > m:
                im = crop2(im, 60, 120, 90, 160)
            for i in range(int((c - b) / .3)):
                once(('ro', i), ('creak', 'clank', 'fouet')[i % 3], t=b + .05 + i * .3)
            caption(layer, "CARBURE DE TUNGSTÈNE", b + .3, t, y=22, accent=(150, 164, 190))
            return shake(im, t, 1), (1 + .16 * ease((tt if tt < m else tt - m) / m), 90, 190), layer, {'vignette': .5, 'tension': .3}
        if t < d:                                                      # le docteur entre
            tt = t - c; x = lerp(-22, 34, min(1, tt / max(.7, d - c - .3)))
            im = chambre(t, 0, (x + 24, 214), doc=doc_sprite(x, phase=(x / 26) % 1 if tt < d - c - .3 else None, prop='bag'), agite=.9)
            once('po', 'creak', t=c); once('po2', 'whisper', t=c + .7)
            return im, (1.05 + .12 * ease(tt / 1.6), 84, 196), layer, {'vignette': .4, 'tension': .3}
        if t < e:                                                      # elle joue toute seule : le tableau s'allume
            tt = t - d; n = 1 + int(tt > .45) + int(tt > .95)
            im = chambre(t, n, (52, 214), doc=doc_sprite(34, prop='bag', mouth='open' if tt > .5 else 'neutral', blink=auto_blink(t, 2)), agite=1.0, haut=ease(tt / .8))
            for i, q in enumerate((.02, .45, .95)):
                once(('j', i), 'note', i + (10 if i == 2 else 0), t=d + q); once(('jj', i), 'switch', t=d + q)
            u = tt * 1.2
            for i in range(n):
                croche(im, 120 - i * 14 + 4 * math.sin(t * 3 + i), 168 - 30 * ((u + i * .3) % 1), SIX[i], 1 - ((u + i * .3) % 1), .9)
            return im, (1.24 + .12 * ease(tt / 1.6), 88, 176), layer, {'vignette': .4, 'tension': .35}
        tt = t - e                                                     # six secondes : les notes s'allument sur son visage
        n = 3 + int(tt > .35) + int(tt > .95) ; col = SIX[n - 1]
        L = {**face.LUMIERES['rouge'], 'contre': (((-.90, .35, -.35), col, 1.0), ((.90, .1, -.35), col, .8))}
        im, cam = reaction(chambre(t, n, None, haut=1), tt, 'inquiet', 'peur', t0=.30, light=L, look=(.16, -.04), shot='tres_gros', zoom=.14)
        for i, q in enumerate((.35, .95)):
            once(('k', i), 'note', 13 + i, t=e + q); once(('kk', i), 'switch', t=e + q); once(('kh', i), 'thud', t=e + q)
        caption(layer, "NOTES : %d SUR 6" % n, e + .1, t, y=286, accent=col)
        return im, cam, layer, {'vignette': .5, 'tension': .45}


# ============================================================ S6 : la sixième note, puis le noir
@lru_cache(None)
def _cadran():
    im = matiere('metal', W, H, (70, 78, 92), 17, taille=44, n=9); d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 74, 168, 236], radius=8, fill=rgba(INK)); d.rounded_rectangle([16, 78, 164, 232], radius=6, fill=rgba((246, 226, 176))); d.rounded_rectangle([16, 196, 164, 232], radius=6, fill=rgba((46, 42, 54)))
    for i in range(15):
        v = i / 14; a = math.radians(lerp(-150, -30, v)); c = (206, 40, 48) if v > .70 else (56, 48, 56); r0, r1 = (84, 96) if i % 2 == 0 else (88, 95)
        d.line([90 + math.cos(a) * r0, 200 + math.sin(a) * r0, 90 + math.cos(a) * r1, 200 + math.sin(a) * r1], fill=rgba(c), width=2)
    d.arc([90 - 80, 200 - 80, 90 + 80, 200 + 80], 210, 294, fill=rgba((56, 48, 56)), width=2); d.arc([90 - 80, 200 - 80, 90 + 80, 200 + 80], 294, 330, fill=rgba((206, 40, 48)), width=5)
    for s, x, y in (("0", 28, 146), ("70", 82, 122), ("140", 122, 150)):
        im.alpha_composite(text_img(s, (206, 40, 48) if s == "140" else (56, 48, 56)), (x, y))
    im.alpha_composite(text_img("DÉCIBELS", (56, 48, 56)), (67, 166))
    for x in (24, 156):
        d.ellipse([x - 4, 208, x + 4, 216], fill=rgba((150, 156, 170))); d.line([x - 3, 212, x + 3, 212], fill=rgba(INK))
    d.ellipse([60, 252, 120, 312], fill=rgba(INK)); d.ellipse([64, 256, 116, 308], fill=rgba((84, 90, 106))); d.line([90, 260, 90, 280], fill=rgba((240, 230, 210)), width=3)
    return im


def cadran(t, v, fele):
    im = _cadran().copy(); d = DR(im); a = math.radians(lerp(-150, -30, clamp(v)) + (math.sin(t * 90) * 2.2 if v > .9 else 0))
    d.line([92, 202, 92 + math.cos(a) * 82, 202 + math.sin(a) * 82], fill=(60, 30, 30, 90), width=3); d.line([90, 200, 90 + math.cos(a) * 82, 200 + math.sin(a) * 82], fill=rgba((196, 24, 36)), width=3); d.ellipse([80, 190, 100, 210], fill=rgba(INK)); d.ellipse([83, 193, 95, 205], fill=rgba((150, 156, 170)))
    on = v > .9; d.ellipse([84, 212, 96, 224], fill=rgba(ALERTE if on and int(t * 12) % 2 == 0 else (90, 24, 34)))
    if fele > 0:
        r = rng(3)
        for i in range(9):
            q = i / 9 * math.tau + r.uniform(-.2, .2); x, y = 118, 132
            for _ in range(int(9 * fele)):
                nx, ny = x + math.cos(q) * 9 + r.uniform(-3, 3), y + math.sin(q) * 9 + r.uniform(-3, 3)
                if not (16 < nx < 164 and 78 < ny < 232):
                    break
                d.line([x, y, nx, ny], fill=rgba((250, 252, 255))); d.line([x + 1, y + 1, nx + 1, ny + 1], fill=rgba((120, 100, 90))); x, y = nx, ny
    eclairer(im, [(90, 140, 170, AMBRE, 1.1)] + ([(90, 218, 120, ALERTE, .9)] if on else []), (.30, .28, .38))
    return im


def ondes(im, x, y, tt, n=6, col=(255, 236, 220)):
    """Ondes de choc d'une musique bien trop forte."""
    d = DR(im)
    for i in range(n):
        u = (tt - i * .11) / .75
        if 0 < u < 1:
            q = 14 + 210 * u
            d.ellipse([x - q, y - q * .8, x + q, y + q * .8], outline=rgba(col, int(230 * (1 - u))), width=max(1, int(7 * (1 - u))))


def yeux_noir(w=64, h=48, t=0.0):
    im = new(w, h, (10, 4, 14, 150))
    for i, (x, y, r) in enumerate(((18, 18, 6), (38, 14, 7), (28, 32, 5), (50, 30, 5), (9, 34, 4))):
        oeil(im, x, y, r, (0, .1), 1.0)
    return im


class E6:
    dur, apres = 12.0, 1.7

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d = minutage(("a cent quarante", -.15, 2.6), ("trois sourds", -.12, 4.6), ("cinq heures", -.10, 7.3), ("et une respiration", -.15, 9.4), mini=1.2)
        boum = clamp(quand("symphonie", -.02, 1.6), .7, a - .5)
        fin = max(d + 2.6, quand("l'epaule", .30, 11.4, fin=True))
        if t < a:                                                      # sixième note : elle se dresse, tout explose
            tt = t - boum; n = 5 if t < .12 else 6; rec = ease_out(tt / .55) if tt > 0 else 0; x = lerp(34, -6, rec)
            im = chambre(t, n, None, haut=1.0 + .6 * ease(t / boum), agite=1.0 + .5 * ease(t / boum), rouge=1 if tt > 0 else 0,
                         doc=doc_sprite(x, prop='bag', mouth='open', front='stretch' if tt > 0 else 'down', bob=1 if 0 < tt < .2 else 0))
            if tt > 0:
                ondes(im, 112, 180, tt, 9); im = shake(im, t, 3)
            once('n6', 'note', 15, t=.12); once('n6b', 'switch', t=.12); once('n6c', 'whisper', t=.15)
            once('tu', 'tutti', t=boum); once('tu2', 'slam', t=boum); once('tu3', 'hit', t=boum + .02); once('tu4', 'clank', t=boum + .3)
            z = 1.18 + .16 * ease(t / boum) if tt < 0 else 1.0
            return im, (z, 108 if tt < 0 else 90, 176), layer, {'vignette': .4, 'tension': .4 if tt < 0 else 1.0, 'choc': math.exp(-tt * 2.2) if tt > 0 else 0, 'grade': 'alerte' if tt > 0 else 'cinema'}
        if t < b:                                                      # l'aiguille
            tt = t - a; v = ease_out(tt / .4) * 1.0; fe = ease_out((tt - .62) / .25)
            im = shake(cadran(t, v, fe), t, 2 if tt > .3 else 1)
            once('ai', 'static', t=a); once('ai2', 'clank', t=a + .38); once('ai3', 'slam', t=a + .62); once('ai4', 'tutti', t=a + .05)
            for i in range(4):
                once(('ab', i), 'beep', 1, t=a + .3 + i * .25)
            return im, (1.04 + .24 * ease(tt / (b - a)), 104, 156), layer, {'vignette': .45, 'tension': .7, 'choc': .6 * math.exp(-(tt - .62) * 6) if tt > .62 else .3, 'grade': 'alerte'}
        if t < c:                                                      # le silence d'après : il n'entend plus rien
            tt = t - b; m = min(1.55, (c - b) * .55)
            fo = chambre(t, 0, None, rouge=.6, lum=.6)
            if tt < m:
                im = closeup(fo, tt, 'effort', 'terreur', round(clamp((tt - .55) / .25) * 4) / 4, light='rouge', yaw=.40, roll=.10, blink=.05 if tt < .5 else False, look=(.05, .04), dim=.95); im = shake(im, t, 2 if tt < .5 else 1)
                cam = (1.10 - .06 * ease(tt), 90, 164)
            else:                                                      # trois casques posés, un écran plat
                im = trois(t, tt - m); cam = (1 + .12 * ease((tt - m) / 1.6), 90, 180)
            once('ac', 'acouphene', c - b + .3, t=b + .05); once('hb', 'thud', t=b + .5); once('hb2', 'thud', t=b + .72); once('hb3', 'thud', t=b + m + .1); once('hb4', 'boop', t=b + m + .45); once('hb5', 'boop', t=b + m + .8); once('hb6', 'boop', t=b + m + 1.15)
            return im, cam, layer, {'vignette': .5, 'tension': .5 if tt < m else .2, 'grade': 'froid' if tt > m else 'alerte'}
        if t < d:                                                      # noir total ; sa torche
            tt = t - c; al = min(.75, (d - c) * .38)
            caption(layer, "NOIR TOTAL : 5 HEURES", c + .25, t, y=286, accent=(120, 140, 220))
            if tt < al:
                k = tt / al; im = chambre(t, 0, None, lum=1 - k, bete=True, ouvert=1 if k < .5 else 0, doc=doc_sprite(0, prop='bag', rim=None), amb=tuple(v * (1 - ease(k)) + .03 for v in (.30, .34, .44)))
                eclairer(im, [], tuple(max(.10, 1 - ease(k) * .95) for _ in range(3)))
                once('of', 'switch', t=c + .02); once('of2', 'thud', t=c + .06); once('of3', 'buzz', t=c + .3)
                return im, (1.05, 80, 190), layer, {'vignette': .6, 'tension': .2}
            u = tt - al
            im = closeup(None, u, 'inquiet', light='nuit', dim=.88 + .1 * math.sin(t * 13) * (u < .4), shot='poitrine', yaw=.62 if u < 1.1 else -.30, geste='torche' if u < 1.1 else None, gk=clamp(u / .3), look=(.15, .02))
            once('to', 'switch', t=c + al + .12)
            return im, (1 + .10 * ease(u / 1.8), 90, 170), layer, {'vignette': .6, 'tension': .3, 'grade': 'froid'}
        tt = t - d                                                     # quelqu'un respire, juste derrière
        tourne = clamp(quand("juste derriere", -.05, d + 1.3) - d, .8, fin - d - 1.1); u = t - fin
        if u < 0:
            k = round(ease(clamp((tt - tourne - .25) / .5)) * 4) / 4
            im = closeup(None, tt, 'inquiet', 'peur', round(clamp((tt - .5) / .3) * 4) / 4, light='nuit', dim=.90, shot=(62, 96, 172), yaw=lerp(.62, .10, k), look=(-.10, .02) if tt < tourne else (-.42, .03), blink=False if tt > .5 else True)
            for s in (0, 1):                                           # le souffle, visible, qui vient de derrière son épaule
                q = ((tt + .1) % 1.25) / 1.25
                for i in range(12):
                    r = rng(i + s * 31); w = q * (1.0 + .5 * r.random()); x = -8 + 74 * w + s * 6; y = 214 - 26 * w + r.uniform(-12, 12) * (.4 + w); g = 3 + 13 * w
                    DR(im).ellipse([x - g, y - g * .7, x + g, y + g * .7], fill=(196, 210, 240, int(44 * max(0, 1 - q) * math.sin(clamp(q * 5) * math.pi / 2))))
            for i in range(4):
                once(('sf', i), 'whisper', t=d + .05 + i * 1.25)
            once('br', 'breath', t=d); once('hc', 'thud', t=d + tourne); once('hc2', 'thud', t=d + tourne + .22)
            return im, (1.03 + .16 * ease(tt / (fin - d)), 92, 168), layer, {'vignette': .6, 'tension': .45, 'grade': 'froid'}
        im = closeup(None, u, 'peur', 'terreur', round(clamp(u / .15) * 4) / 4, light='nuit', dim=.75, shot='yeux', yaw=.10, look=(0, 0), blink=False, reflect=yeux_noir(72, 54), derive=0)      # dans ses verres : cinq yeux
        once('fi', 'reveal', t=fin); once('fi2', 'eric', .62, t=fin + .12)
        return shake(im, t, 1 if u < .4 else 0), (1.04 + .14 * ease(u / 1.4), 90, 168), layer, {'vignette': .55, 'tension': .8, 'choc': .8 * math.exp(-u * 6), 'grade': 'horreur'}


@lru_cache(None)
def _table_casques():
    im = matiere('beton', W, H, (78, 90, 110), 41, taille=60); ombrer(im, (0, 0, W, H), 'haut', .7, 120); im.paste(matiere('metal', W, 90, (104, 116, 134), 5, taille=70, n=9), (0, 232)); d = ImageDraw.Draw(im); d.line([0, 232, W, 232], fill=rgba((214, 226, 240))); d.line([0, 233, W, 233], fill=rgba((40, 44, 58)))
    d.rounded_rectangle([22, 60, 158, 146], radius=6, fill=rgba(INK)); d.rounded_rectangle([26, 64, 154, 142], radius=4, fill=rgba((12, 34, 36)))
    for x in range(30, 154, 12):
        d.line([x, 64, x, 142], fill=rgba((18, 52, 52)))
    for y in range(70, 142, 12):
        d.line([26, y, 154, y], fill=rgba((18, 52, 52)))
    return im


def trois(t, tt):
    """Trois casques d'écoute abandonnés, trois tracés qui deviennent plats."""
    im = _table_casques().copy(); d = DR(im)
    for i in range(3):
        mort = tt > .30 + i * .35; y = 82 + i * 22; c = SIX[i]
        pts = [(28 + j * 2, y + (0 if mort else (math.sin(j * .9 + t * 30) + math.sin(j * 2.3 + t * 17)) * 4.5)) for j in range(63)]
        d.line(pts, fill=rgba(mix(c, NOIR, .35) if mort else c), width=2)
        if not mort:
            glow(im, 150, y, 10, c, .6)
        x = 34 + i * 56; d.ellipse([x - 24, 250, x + 24, 262], fill=(10, 8, 20, 130))
        d.arc([x - 17, 196, x + 17, 252], 180, 360, fill=rgba(INK), width=8); d.arc([x - 16, 197, x + 16, 251], 180, 360, fill=rgba((96, 104, 124)), width=5); d.arc([x - 15, 198, x + 15, 250], 200, 290, fill=rgba((196, 206, 222)), width=2)
        for sd in (-1, 1):
            q = x + sd * 16; d.rounded_rectangle([q - 7, 222, q + 7, 252], radius=5, fill=rgba(INK)); d.rounded_rectangle([q - 6, 223, q + 6, 251], radius=4, fill=rgba((206, 60, 62) if sd > 0 else (150, 38, 52))); d.line([q - 3, 227, q - 3, 246], fill=rgba((250, 150, 136)))
        im.alpha_composite(text_img(str(i + 1), (214, 226, 240)), (x - 2, 268))
        if mort:
            d.line([x - 12, 290, x + 12, 290], fill=rgba(mix(c, NOIR, .4)), width=2)
        else:
            d.line([x - 12, 290, x - 6, 284, x, 296, x + 6, 286, x + 12, 290], fill=rgba(c), width=2)
    eclairer(im, [(90, 100, 130, (150, 240, 220), .9), (90, 230, 120, FROID, .7)], (.34, .38, .50))
    return im


# ============================================================ S7 : un seul prénom, et un fil
def fil_au_sol(x0, x1, y=283, tendu=0.0, t=0.0):
    """Le brin rouge accroché au sac du docteur ; x en coordonnées monde ; tendu 0..1."""
    def f(im, camx):
        pts = []
        for u in np.linspace(0, 1, 40):
            x = lerp(x0, x1, u); y_ = y + (4 * math.sin(x * .09) + 2 * math.sin(x * .21 + 1)) * (1 - tendu) - 6 * tendu * u
            if u > .93:
                y_ = lerp(y_, 254, (u - .93) / .07)
            if -20 < x - camx < W + 20:
                pts.append((x - camx, y_))
        brin(im, pts, 3, ROUGE)
    return f


class E7:
    dur, apres = 11.4, 3.7

    def frame(self, t):
        layer = new(W, H)
        a, b, c, d = minutage(("le docteur ressort", -.15, 3.4), ("au fait", -.15, 5.6), ("abonne", -.15, 8.3), ("surtout si", -.10, 9.2), mini=1.0)
        coupe = max(d + 1.7, quand("t'appelles eric", .55, 10.9, fin=True))
        if t >= coupe:
            t0 = coupe + .35
            if t < t0 + 1.2:
                typewriter(layer, "PROCHAIN", t0, t, y=128)
            else:
                l = text_img("PROCHAIN", (236, 232, 226), shadow=(40, 10, 16), scale=2); paste(layer, l, (W - l.width) // 2, 128); typewriter(layer, "PATIENT...", t0 + 1.2, t, y=150)
            if t > coupe + .8:
                for i, s in enumerate(("SCP-066 : AUTEUR INCONNU", "RÉÉCRIT PAR AKUMEOY", "SCP WIKI - CC BY-SA 3.0")):
                    q = text_img(s, (150, 144, 160)); paste(layer, q, (W - q.width) // 2, 270 + 12 * i)
            return new(W, H, rgba(NOIR)), None, layer, {'vignette': .4}
        if t < a:                                                      # le couvercle se referme sur les yeux ; elle appelle
            fer = clamp(quand("d'une voix grave", -.05, 2.3), .9, a - .5)
            im = chambre(t, 0, (112, 120), casse=1, agite=.7 * (1 - ease((t - fer + .3) / .3)), couv=1 - ease((t - fer + .12) / .30), bete=t < fer + .16, doc=doc_sprite(50, prop='bag', rim=((255, 120, 110), 'droite'), front='point' if t > fer - .4 else 'down', blink=auto_blink(t, 2.2)))
            im = crop2(im, 47, 118, 90, 160)
            for i, q in enumerate((.35, 1.25, fer + .75)):
                once(('er', i), 'eric', (.5, .5, .34)[i], t=q); u = (t - q) / .9
                if 0 < u < 1:
                    r = 20 + 80 * u; DR(im).ellipse([130 - r, 150 - r, 130 + r, 150 + r], outline=(236, 84, 92, int(200 * (1 - u))), width=3)
            once('co', 'slam', t=fer + .16); once('co2', 'clank', t=fer + .2); once('co3', 'switch', t=fer + .45)
            if fer + .16 < t < fer + .4:
                im = shake(im, t, 2)
            caption(layer, "ERIC. ERIC. ERIC.", .5, t, y=286, accent=ALERTE, glitch=True)
            return im, (1 + .08 * ease(t / a), 84, 160), layer, {'vignette': .5, 'tension': .3, 'choc': .5 * math.exp(-(t - fer - .16) * 8) if t > fer + .16 else 0}
        X = 250
        if t < b:                                                      # il s'éloigne de la porte ; un fil rouge traîne derrière lui
            tt = t - a; x = lerp(X + 80, X, tt / (b - a)); cx = x - 62 + 10
            im = coffres(t, cx, [pixel_marche(x, -1, phase=(-x / 26) % 1, prop='bag')], sols=[fil_au_sol(640, x + 30, t=t)], suivi=x)
            once('dr', 'drip', t=a + .4); once('fz', 'whisper', t=a + 1.0)
            return im, (1.04 + .10 * ease(tt / 2), 90, 214), layer, {'vignette': .45, 'tension': .1}
        if t < c:                                                      # il nous regarde : chut
            tt = t - b
            m = clamp(quand("son prenom", -.1, b + 1.6) - b, .9, c - b - .4)
            im = closeup(coffres(t, X - 40), tt, 'calme', 'inquiet', round(clamp((tt - m) / .3) * 4) / 4, light='chaud', shot='poitrine' if tt < m else 'gros', yaw=-.62 if tt < .45 else -.10, look=(-.12, 0) if tt < .30 else (0, .0), geste='doigt' if tt < m else 'lunettes', gk=clamp((tt - .35) / .35) if tt < m else clamp((tt - m) / .35), glint=(tt - m - .2) / .5 if m + .2 < tt < m + .7 else None)
            once('ch', 'boop', t=b + .5); once('ch2', 'switch', t=b + m + .3); once('ch3', 'chime', t=b + m + .35)
            return im, (1 + .10 * ease(tt / 2.4), 92, 165), layer, {'vignette': .45}
        if t < d:                                                      # au sol, le fil se tend
            tt = t - c; k = ease((tt - .25) / .30)
            im = coffres(t, X - 40, [pixel_marche(X, -1, prop='bag')], sols=[fil_au_sol(640, X + 30, tendu=k, t=t)], suivi=X)
            im = crop2(im, 58, 206, 60, 107)
            if .5 < tt < .7:
                im = shake(im, t, 1)
            once('te', 'creak', t=c + .2); once('te2', 'fouet', t=c + .4); once('te3', 'note', 11, t=c + .52)
            return im, (1 + .18 * ease(tt / 1.2), 110, 190), layer, {'vignette': .5, 'tension': .35}
        tt = t - d; reste = coupe - d                                  # les lampes meurent une à une, jusqu'à lui
        q = [reste * v for v in (.24, .46, .70)]; n = sum(tt > v for v in q)
        feux = lambda i: 0.0 if i >= 5 - n - 1 and n > 0 else 1.0
        tourne = tt > q[0] + .12
        bx, by, br = 117, 186, 33                                      # elle est là, dans le noir, au bout du fil
        s, _ = doctor(prop='bag', rim=(AMBRE, 'haut') if n < 2 else ((130, 180, 255), 'droite'), mouth='open' if tourne else 'neutral', blink=False)

        def lui(im, camx):
            if n >= 2:
                chose(im, bx, by, br, t, -1, None, agite=1.1, L=1.5, n=10, vit=7)
            z = s if tourne else s.transpose(FLIP); ground_shadow(im, X - camx + 18, 276, 20); paste(im, z, X - camx, 276 - 64)
        im = coffres(t, X - 40, [lui], feux=feux, sols=[fil_au_sol(640, X + (6 if tourne else 30), tendu=1, t=t)], amb=(.26, .25, .36) if n < 2 else ((.15, .14, .24) if n < 3 else (.13, .12, .21)), suivi=X if n < 2 else None)
        if n >= 2:
            for i, (dx, dy, k) in enumerate(YEUX):
                o = ease((tt - q[1] - .10 - i * .05) / .10); ex, ey, r_ = bx + dx * br, by + dy * br, max(2, round(br * k * .92))
                if o > .1:
                    glow(im, ex, ey, r_ * 2.6, (120, 190, 255), .5 * o); oeil(im, ex, ey, r_, (-.8, .45), o, pal=(70, 12, 28))
        once('fin', 'eric', .75, t=d + q[1] + .1); once('fin2', 'breath', t=d + .1); once('fin3', 'hit', t=d + q[2])
        return im, (1.06 + .26 * ease(tt / reste), 92, 206), layer, {'vignette': .5, 'tension': .2 + .2 * n, 'choc': .6 * math.exp(-(tt - q[2]) * 6) if tt > q[2] else 0}


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("door", 0.7), ("cross", 0.4), ("wipe", 0.5), ("black", 0.5), ("flash", 0.3), ("black", 0.6)]

SOUND = {
    "surface": ["tile", "wood", "wood", "tile", "stone", "stone", "tile"],
    "ambience": ["hum", "hum", "none", "hum", "hum", "hum", "hum"],
    "music": [(0, 0.0, "dark"), (0, ("ce soir", -.1, 5.6), "curious"), (2, 0.0, "box"), (2, ("qui interdit", -.1, 6.5), "curious"), (3, ("deuxieme essai", -.1, 5.4), "dark"),
              (3, ("et la elle parle", -.05, 6.5), "silence"), (3, ("repond non", .38, 9.6, True), "dark"), (5, ("trois sourds", -.1, 4.6), "silence"), (5, ("cinq heures", .7, 8.0), "dark"),
              (6, 0.0, "box"), (6, ("abonne", -.1, 8.3), "dark"), (6, ("t'appelles eric", .55, 10.9, True), "cut")],
    "root": -2,
    # une gamme d'enfant : six notes qui montent bien sagement, et une septième, toujours fausse, qui répond à la place du cadeau
    "theme": {"univers": "berceuse", "bpm": 84,
              "motif": [(0, 69), (.5, 70), (1, 72), (1.5, 74), (2, 76), (2.5, 77), (3.5, 80), (5, 77), (6, 74), (8, 67), (8.5, 69), (9, 70), (9.5, 72), (10, 74), (10.5, 79), (11.5, 80), (13, 76), (14.5, 73),
                        (16, 69), (16.5, 70), (17, 72), (17.5, 74), (18, 76), (18.5, 81), (20, 79), (20.5, 75), (22, 70), (24, 74), (24.5, 75), (25, 77), (25.5, 79), (26, 82), (28, 81), (29.5, 76), (31, 68)]},
}

META = {
    "title": "Dr Pixel - Épisode 34 : Es-tu Eric ? (SCP-066)",
    "file": "DrPixel-EP034-SCP-066.mp4",
    "voice": "Charon",
    "tiktok_title": "Es-tu Eric ? Dr Pixel et SCP-066",
    "caption": ("Une pelote de laine qui offrait des chatons et des gâteaux... jusqu'au jour où quelqu'un a sorti des ciseaux 🧶👁️ "
                "Et toi, tu réponds quoi si elle te demande si tu es Eric ? "
                "#scp #scpfoundation #scp066 #pixelart #animation "
                "· SCP-066 par un auteur inconnu, réécrit par Akumeoy, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Es-tu Eric ? Réfléchis bien. Un homme a dit non, et tout a changé. Ce soir, le docteur Pixel entre dans la pièce."},
    {"text": "Voici SCP-066. Un kilo de laine. Tire un brin, il joue une note. Au bout de six, un cadeau.",
     "say": "Voici S.C.P. zéro six six. Un kilo de laine. Tire un brin, il joue une note. Au bout de six, un cadeau."},
    {"text": "Un chaton, dix-sept minutes. Un gâteau et sa bougie. Et une chanson, qui interdit les objets coupants sans un adulte."},
    {"text": "Forcément, on lui apporte des ciseaux. Elle recule en couinant. Deuxième essai. Et là, elle parle. Es-tu Eric ? L'homme répond non."},
    {"text": "Depuis, elle a des yeux. Ses brins fouettent l'air et rongent sa boîte en tungstène. Dès qu'un humain approche, elle joue seule. Six secondes."},
    {"text": "Une fois, une symphonie, à 140 décibels. Trois sourds à vie. Une autre, cinq heures de noir total. Et une respiration, juste derrière l'épaule.",
     "say": "Une fois, une symphonie, à cent quarante décibels. Trois sourds à vie. Une autre, cinq heures de noir total. Et une respiration, juste derrière l'épaule."},
    {"text": "Sinon, elle répète un prénom, d'une voix grave. Le docteur ressort. Au fait, quel est son prénom ? Abonne-toi, surtout si tu t'appelles Eric."},
]
