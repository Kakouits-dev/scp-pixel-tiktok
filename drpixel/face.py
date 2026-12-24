"""Le visage du docteur Pixel, pour tous les plans où on le voit de près.

Sa tête est une petite sculpture faite de formes simples (champs de distance), calculée DIRECTEMENT à la taille du
jeu (180x320) avec une palette courte par matière. Le résultat reste du vrai pixel art, mais la tête peut tourner,
le regard bouger, la bouche s'ouvrir, et la lumière de la scène l'éclaire vraiment : ombres portées, contre-jour,
reflets dans les lunettes.

On ne dessine jamais le docteur à la main dans un épisode. On passe par :
  fx.closeup(...)       plan complet : décor flou derrière, lumière, expression, respiration, regard (à préférer)
  chars.portrait(...)   buste simple, à poser soi-même sur une image
  face.visage(...)      l'outil de base, si un plan demande un réglage particulier
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from lib import outline
from sculpt import (F, fondre as _min, creuser as _max, boule as _boule, oeuf as _oeuf, tige as _tige, rotation, rampe,
                    sonder, eclairer, projeter, peindre, liserer)

# ============================================================ matières et palettes (du plus sombre au plus clair)
(PEAU, ROSE, CHEVEUX, GRIS, POIL, MONTURE, ARGENT, MIROIR, BANDEAU, LEVRE, BOUCHE, DENTS, BLOUSE, TUNIQUE, TUBE,
 BADGE, CROIX, ACIER, OEIL, IRIS, PUPILLE, CILS, CASQUE, GILET) = range(1, 25)

RAMPES = {
    PEAU: [(58, 28, 44), (104, 54, 58), (154, 90, 76), (198, 132, 98), (236, 184, 140), (250, 212, 176), (255, 234, 206)],
    ROSE: [(58, 28, 44), (108, 50, 58), (164, 82, 76), (208, 118, 96), (240, 164, 132), (252, 200, 168), (255, 230, 206)],
    CHEVEUX: [(28, 24, 36), (48, 40, 48), (74, 62, 64), (108, 94, 90), (148, 134, 126), (192, 180, 168)],
    GRIS: [(34, 32, 46), (62, 58, 70), (98, 92, 100), (140, 134, 138), (186, 180, 180), (226, 222, 218)],
    POIL: [(32, 22, 32), (56, 40, 44), (88, 66, 58), (124, 96, 82), (166, 138, 116)],
    MONTURE: [(14, 12, 24), (20, 18, 32), (30, 27, 46), (48, 45, 70), (104, 106, 140)],
    ARGENT: [(40, 44, 68), (84, 92, 122), (138, 148, 176), (190, 200, 218), (228, 234, 244), (250, 252, 255)],
    MIROIR: [(52, 78, 120), (92, 136, 180), (142, 196, 232), (190, 230, 255), (232, 248, 255), (250, 253, 255)],
    BANDEAU: [(22, 20, 34), (38, 38, 54), (60, 64, 80), (92, 100, 120)],
    LEVRE: [(82, 34, 48), (130, 64, 66), (176, 98, 84), (206, 132, 108)],
    BOUCHE: [(34, 10, 24), (74, 18, 36), (124, 34, 52), (160, 60, 74)],
    DENTS: [(120, 110, 130), (190, 182, 186), (238, 234, 226), (252, 250, 244)],
    BLOUSE: [(48, 50, 82), (88, 98, 134), (140, 152, 178), (186, 196, 214), (222, 228, 240), (246, 248, 252)],
    TUNIQUE: [(10, 40, 56), (18, 76, 88), (28, 120, 122), (46, 168, 160), (110, 210, 194)],
    TUBE: [(16, 16, 28), (34, 36, 52), (60, 64, 80), (98, 106, 128), (156, 168, 192)],
    BADGE: [(110, 116, 146), (170, 178, 200), (224, 228, 238), (250, 250, 252)],
    CROIX: [(92, 16, 36), (160, 32, 52), (206, 44, 60), (226, 58, 70), (238, 82, 88)],
    ACIER: [(40, 44, 68), (84, 92, 122), (138, 148, 176), (190, 200, 218), (228, 234, 244), (250, 252, 255)],
    OEIL: [(96, 92, 124), (152, 152, 178), (206, 210, 222), (240, 242, 244), (252, 253, 255)],
    IRIS: [(24, 44, 58), (34, 76, 88), (52, 122, 128), (96, 176, 172)],
    PUPILLE: [(12, 10, 20), (18, 16, 28)],
    CILS: [(30, 18, 30), (44, 26, 36)],
    CASQUE: rampe((62, 74, 104), 6), GILET: rampe((50, 52, 64), 5, eclat=.18),
}
SANS_TRAME = (MONTURE, TUBE, ACIER, ARGENT, BANDEAU, IRIS, OEIL, CILS, BADGE, CROIX)
SANS_OMBRE = (MONTURE, BANDEAU, ACIER)            # trop fins pour projeter une ombre lisible

# Qui voit-on ? Le docteur par défaut ; un agent de la Fondation partage la même tête de base (sans ses accessoires).
DOCTEUR = dict(lunettes=True, miroir=True, moustache=True, casque=False, nez=1.0)
AGENT = dict(lunettes=False, miroir=False, moustache=False, casque=True, nez=.82)


COU = np.array([0, -1.0, -0.15], F)               # la tête pivote ici
VERRE_C, VERRE_R, VERRE_A = (0.40, 0.04, 1.13), (0.325, 0.300), math.radians(11)
OEIL_C, OEIL_R, PAUP_R = (0.385, 0.03, 0.70), 0.262, 0.290
MIR_C = (.22, .97, 1.16)


def _verre(x, y, z, s):
    """Coordonnées dans le plan d'un verre : u vers l'extérieur, v vers le haut, w devant."""
    ca, sa = math.cos(VERRE_A), math.sin(VERRE_A)
    gx, gz = x * s - VERRE_C[0], z - VERRE_C[2]
    return gx * ca - gz * sa, y - VERRE_C[1], gx * sa + gz * ca


def _bord_verre(u, v):
    qx, qy = np.abs(u) - (VERRE_R[0] - .22), np.abs(v) - (VERRE_R[1] - .22)
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - .22


def _poils(x, y, z, ax, q, parts):
    """Sourcils et moustache."""
    sm, br, fr, pn = q['smile'], q['raise'], q['frown'], q['worry']
    b0 = (.16, .385 + br * .12 - fr * .11 + pn * .13, 1.02); b1 = (.43, .47 + br * .16 - pn * .02, .95)
    b2 = (.68, .39 + br * .10 + fr * .06 - pn * .10, .74)
    hh = .016 * np.sqrt(np.abs(np.sin(22 * (ax * .9 - y * .9)))) - .010
    parts.append((_min(_tige(ax, y, z, b0, b1, .062, .070), _tige(ax, y, z, b1, b2, .070, .020), .07) - hh, POIL))
    if not q['moustache']:
        return parts
    st = -.036 * np.sqrt(np.abs(np.sin(15 * (y * .75 + ax * .62) + .6))) + .020
    mu = _tige(ax, y, z, (.07, -.49, 1.16), (.36, -.57 + .04 * sm, 1.02), .140, .135)
    parts.append((_min(mu, _tige(ax, y, z, (.36, -.57 + .04 * sm, 1.02), (.68, -.72 + .14 * sm, .70), .130, .030), .08) + st, POIL))
    return parts


def _tete(x, y, z, q):
    """[(distance, matière)] dans le repère de la tête (le nez pointe vers +z). Unité : une demi-largeur de tête."""
    ax = np.abs(x)
    op, sm, br, fr = q['open'], q['smile'], q['raise'], q['frown']
    sp = max(sm, 0)
    jd = -0.20 * op
    crane = _oeuf(x, y, z, (0, .30, -.12), (.93, .95, 1.02))
    pe = _min(crane, _oeuf(x, y, z, (0, -.42 + jd * .5, .10), (.82, .80, .86)), .35)
    pe = _min(pe, _boule(x, y, z, (0, -1.0 + jd, .60), .26), .3)
    pe = _min(pe, _boule(ax, y, z, (.46, -.32 + .06 * sp, .60), .29 + .03 * sp), .25)
    pe = _min(pe, _tige(ax, y, z, (0, .33, .86), (.46, .35, .70), .13, .11), .18)
    pe = _max(pe, -_oeuf(ax, y, z, (.39, .03, 1.14), (.31, .27, .30)), .16)
    if br > .3:                                   # rides du front quand il lève les sourcils
        for yy in (.52, .62):
            pe = pe + .016 * br * np.exp(-((y - yy - .05 * np.cos(4 * x)) / .022) ** 2) * (ax < .42)
    if fr > .3:                                   # et la ride du lion quand il les fronce
        pe = pe + .020 * fr * np.exp(-((ax - .055) / .018) ** 2) * (y > .24) * (y < .52)
    pli = _tige(ax, y, z, (.27, -.26, 1.00), (.54, -.62 + .05 * sp, .78), .02)
    pe = pe + (.030 + .03 * sp) * np.exp(-(np.maximum(pli, 0) / .035) ** 2)
    pe = _min(pe, _tige(x, y, z, (0, .20, .92), (0, -.20, 1.22), .09, .155), .12)
    nz = q['nez']
    pe = _min(pe, _oeuf(x, y, z, (0, -.25, 1.26 - .06 * (1 - nz)), (.185 * nz, .175 * nz, .20 * nz)), .08)
    pe = _min(pe, _boule(ax, y, z, (.150 * nz, -.295, 1.10), .108 * nz), .06)
    or_ = _oeuf(ax, y, z, (.97, -.02, -.10), (.10, .32, .21))
    or_ = _max(or_, -_oeuf(ax, y, z, (1.06, .02, -.05), (.09, .20, .12)), .05)
    pe = _min(pe, or_, .06)
    parts = []
    if op > 0.02:
        larg = .21 + .06 * sp + .10 * max(-sm, 0)
        haut = .03 + .15 * op
        pe = _max(pe, -_oeuf(x, y, z, (0, -.80 + jd * .45, .94), (larg, haut, .26)), .05)
        parts.append((_oeuf(x, y, z, (0, -.80 + jd * .45, .72), (.30, .06 + .18 * op, .18)), BOUCHE))
        parts.append((_oeuf(x, y, z, (0, -.72, .80), (.17 + .08 * max(-sm, 0), .05, .10)), DENTS))
        if sm < -.4:                              # grimace : dents serrées
            parts.append((_oeuf(x, y, z, (0, -.86 + jd * .6, .79), (.24, .06, .10)), DENTS))
    parts.append((_oeuf(x, y - 1.7 * sm * ax * ax, z, (0, -.86 + jd - .03 * sp, .85), (.20 + .07 * abs(sm), .052, .09)), LEVRE))
    joue = np.minimum(_boule(x, y, z, (0, -.25, 1.28), .18), _boule(ax, y, z, (.50, -.30, .74), .20))
    parts.insert(0, (pe, np.where(joue < 0, ROSE, PEAU)))
    hb = _oeuf(x, y, z, (0, .32, -.16), (1.05, 1.07, 1.12))
    if q['casque']:                               # casque, visière, jugulaire
        cq = np.maximum(_oeuf(x, y, z, (0, .46, -.12), (1.17, 1.10, 1.22)), np.where(z > .25, .40, .40 - (.25 - z) * 1.1) - y)
        cq = _min(cq, _oeuf(x, y, z, (0, .47, .98), (.84, .065, .46)), .04)
        parts.append((cq, CASQUE))
        parts.append((np.maximum(cq - .035, np.abs(y - .58 - .05 * z) - .050), GILET))
        parts.append((np.minimum(_tige(ax, y, z, (1.0, .15, .10), (.80, -.70, .28), .035), _tige(ax, y, z, (.80, -.70, .28), (.0, -1.26, .56), .035)), GILET))
        return _poils(x, y, z, ax, q, parts)
    # cheveux peignés en arrière : les mèches suivent l'angle autour de l'axe avant-arrière
    phi = np.arctan2(x, y - .1)
    meche = (-.060 * np.sqrt(np.abs(np.sin(phi * 7.0 + .9 * np.sin(2.0 * z + 1) + .4)))
             - .022 * np.sqrt(np.abs(np.sin(phi * 16 + 1.4 * np.sin(2.7 * z)))) + .048)
    ch = _max(_min(hb, _oeuf(x + .06, y, z, (0, .98, .16), (.78, .50, .98)), .16) + meche,
              -_oeuf(x, y, z, (0, -.32, 1.02), (.93, 1.12, .92)), .05)
    bas = np.where(z > .12, -.06, -.06 - (.12 - z) * .85)
    ch = _max(ch, np.maximum(bas, -.85) - y, .05)
    base, houppe = ch, None
    for i, (p0, p1, p2, p3, r) in enumerate((((-.40, .90, .34), (-.22, 1.30, .80), (.10, 1.50, 1.02), (.46, 1.50, 1.14), .19),
                                             ((.10, .98, .30), (.30, 1.36, .66), (.56, 1.42, .82), (.84, 1.30, .92), .16),
                                             ((-.62, .74, .34), (-.58, 1.08, .78), (-.42, 1.24, 1.00), (-.12, 1.28, 1.16), .14))):
        c = _min(_tige(x, y, z, p0, p1, r * .6, r), _tige(x, y, z, p1, p2, r, r * .70), .06)
        c = _min(c, _tige(x, y, z, p2, p3, r * .70, .015), .06)
        c = c + .030 - .040 * np.sqrt(np.abs(np.sin(10 * (y * .9 - x * .55 + z * .2) + i)))
        houppe = c if houppe is None else np.minimum(houppe, c)
        ch = _min(ch, c, .10)
    parts.append((ch, np.where((base < houppe) & (y < .56), GRIS, CHEVEUX)))      # tempes grisonnantes
    parts = _poils(x, y, z, ax, q, parts)
    # miroir frontal : bandeau, coupelle, charnière
    yb = y - .63 - .11 * z
    parts.append((np.maximum(np.minimum(hb, crane - .13) - .035, np.abs(yb) - .060), BANDEAU))
    n = np.array([.16, .22, 1.0]); n = n / np.linalg.norm(n)
    dx, dy, dz = x - MIR_C[0], y - MIR_C[1], z - MIR_C[2]
    prof = dx * n[0] + dy * n[1] + dz * n[2]
    rr = np.sqrt(np.maximum(dx * dx + dy * dy + dz * dz - prof * prof, 0))
    disc = np.maximum(np.maximum(rr - .34, np.abs(prof) - .045) - .012, .85 - np.sqrt(rr * rr + (prof - .84) ** 2))
    parts.append((np.maximum(disc, .265 - rr), ARGENT))
    parts.append((np.maximum(disc, rr - .265), np.where(rr < .055, MONTURE, MIROIR)))
    parts.append((_boule(x, y, z, (.22, .76, 1.14), .07), ACIER))
    if not q['lunettes']:
        return parts
    u, v, w = _verre(ax, y, z, 1)
    rb = _bord_verre(u, v)
    lu = np.sqrt(rb * rb + w * w) - q['wire']
    lu = np.minimum(lu, _tige(ax, y, z, (0, .13, 1.21), (.09, .10, 1.18), q['wire'] * .9))
    lu = np.minimum(lu, _tige(ax, y, z, (.715, .12, 1.07), (1.02, .12, .02), q['wire'] * .85))
    parts.append((lu, MONTURE))
    return parts


def _buste(x, y, z, q):
    """Blouse, tunique, col, stéthoscope, badge."""
    y = y - .16
    x = x / q['carrure']
    ax = np.abs(x)
    t = _oeuf(x, y, z, (0, -3.35, -.35), (1.75, 1.60, .98))
    t = _min(t, _tige(ax, y, z, (.0, -2.30, -.40), (1.42, -2.42, -.40), .40, .46), .45)
    t = _min(t, _tige(ax, y, z, (1.62, -2.60, -.40), (1.95, -4.4, -.25), .46, .42), .22)
    for a_, b_ in (((.95, -2.75, .40), (.70, -3.35, .72)), ((1.25, -2.75, .25), (1.02, -3.55, .55)), ((1.42, -2.30, .10), (1.10, -2.62, .42))):
        t = t + .030 * np.exp(-(np.maximum(_tige(ax, y, z, a_, b_, .02), 0) / .055) ** 2)
    c = min(1.0, q['carrure'])
    if q['casque']:                               # agent : veste, gilet, col montant
        gi = np.maximum(np.maximum(t - .12, ax - 1.18 + .25 * np.clip(y + 2.5, 0, 1)), np.maximum(y + 2.02, -y - 4.4))
        co = np.maximum(np.abs(np.sqrt(x ** 2 + (z + .28) ** 2) - .66 - (y + 1.7) * -.30) - .06, np.abs(y + 1.72) - .22)
        return [(np.minimum(t, co) * c, TUNIQUE), (gi * c, GILET), (np.maximum(np.maximum(np.abs(x + .62) - .24, np.abs(y + 2.85) - .09), np.maximum(t - .15, -z)) * c, BADGE)]
    k = np.clip((-1.70 - y) / 2.3, 0, 1)
    cote = (ax - .52 * (1 - k)) * .95                  # distance au bord de l'ouverture en V
    devant = z + .10
    bl = np.maximum(t - .07, np.minimum(-cote, devant))
    larg = np.interp(y, (-3.95, -2.80, -2.54, -2.50, -2.40, -1.95, -1.70), (.03, .50, .60, .28, .42, .32, .22))
    revers = np.maximum(np.maximum(t - .135, -cote), np.maximum((cote - larg) * .5, -devant))
    rr = np.sqrt(x ** 2 + (z + .28) ** 2)
    col = np.maximum(np.abs(rr - .66 - (y + 1.7) * -.30) - .05, np.abs(y + 1.72) - .22)
    col = np.maximum(col, (z + .28) - .75 * ax - .06)
    parts = [(np.minimum(bl, np.minimum(revers, col)), BLOUSE)]
    encolure = np.maximum(ax - (y + 2.42) * .60, -z)
    parts.append((np.maximum(t, -np.maximum(encolure, t - .08)), TUNIQUE))
    parts.append((t + .055, PEAU))
    pts = [(.62, -1.60, -.62), (.77, -1.70, -.10), (.68, -2.05, .42), (.52, -2.60, .70), (.42, -3.05, .79)]
    st = _tige(x, y, z, (-.62, -1.60, -.62), (.62, -1.60, -.62), .062)
    for a, b in zip(pts, pts[1:]):
        st = np.minimum(st, _tige(ax, y, z, a, b, .062))
    for dx in (-.10, .12):                             # à gauche, la lyre et ses embouts
        st = np.minimum(st, _boule(x, y, z, (-.40 + dx * 1.25, -3.62, .84), .065))
    parts.append((st, TUBE))
    ly = np.minimum(_tige(x, y, z, (-.42, -3.02, .80), (-.52, -3.60, .84), .030), _tige(x, y, z, (-.42, -3.02, .80), (-.26, -3.60, .84), .030))
    rp = np.sqrt((x - .42) ** 2 + (y + 3.24) ** 2)
    pav = np.minimum(_oeuf(x, y, z, (.42, -3.24, .82), (.135, .135, .075)), np.sqrt((rp - .15) ** 2 + (z - .81) ** 2) - .036)
    parts.append((np.minimum(ly, pav), ACIER))
    bx, by = x * q['carrure'] + 1.10 * q['carrure'], y + 2.86
    plaque = np.maximum(np.maximum(np.maximum(np.abs(bx) - .20, np.abs(by) - .20), t - .10), -z)
    croix = np.minimum(np.maximum(np.abs(bx) - .05, np.abs(by) - .14), np.maximum(np.abs(bx) - .14, np.abs(by) - .05))
    parts.append((plaque, BADGE)); parts.append((np.maximum(np.maximum(croix, t - .115), -z), CROIX))
    return [(d * c, m) for d, m in parts]


# ============================================================ rendu
def _pose(scale, w, h, ox, oy, yaw, pitch, roll, tyaw, q):
    R, T = rotation(yaw, pitch, roll), rotation(tyaw, 0, 0)
    nuque = T.T @ (R @ (np.array([0, -.75, -.12], F) - COU) + COU)

    def formes(x, y, z, ombre):
        p = np.stack([x, y, z])
        a, b = R.T @ (p - COU[:, None]) + COU[:, None], T.T @ p
        A = _tete(a[0], a[1], a[2], q)
        A[0] = (_min(A[0][0], _tige(b[0], b[1], b[2], (0, -2.0, -.38), nuque, .54, .52), .12), A[0][1])
        A = A + _buste(b[0], b[1], b[2], q)
        return [e for e in A if np.ndim(e[1]) or e[1] not in SANS_OMBRE] if ombre else A
    cle = ('visage', yaw, pitch, roll, tyaw, tuple(sorted(q.items())))
    return sonder(cle, formes, scale, w, h, ox, oy), R


def _sphere(o, d, c, r):
    oc = o - c[:, None]
    b = (oc * d).sum(0)
    disc = b * b - (oc * oc).sum(0) + r * r
    return np.where(disc > 0, -b - np.sqrt(np.maximum(disc, 0)), 99.)


def visage(scale=62, w=180, h=320, ox=86, oy=168, yaw=.62, pitch=0.0, roll=0.0, tyaw=None,
           sourcils=0.0, colere=0.0, peine=0.0, bouche=0.0, sourire=0.0,
           paupieres=.80, plisse=0.0, regard=(0.0, 0.0), pupille=1.0,
           lumiere=(.35, .45, .9), ambiance=.30, force=.80, teinte=None, contre=(), eclat=-.22, voile=0.0,
           reflet=None, sueur=0.0, paleur=0.0, carrure=1.0, contour=(18, 14, 28), perso=None, couleurs=None):
    """Le docteur, de la tête au buste. Rend une image RGBA (w, h) transparente autour de lui.

    cadre      scale = pixels par demi-largeur de tête (30 : buste, 62 : gros plan, 120 : très gros plan) ;
               (ox, oy) = position du centre du visage.
    pose       yaw (0 = face à nous, .62 = trois quarts droite, négatif = vers la gauche), pitch, roll, tyaw (épaules).
    expression sourcils 0..1 (levés), colere 0..1 (froncés), peine 0..1 (en accent circonflexe : peur, inquiétude),
               bouche 0..1 (ouverte), sourire -1..1 (-1 = grimace),
               paupieres 0 (fermées) .. 1.2 (écarquillées), plisse 0..1, regard (x, y) en radians, pupille .5..1.3.
    lumière    lumiere = direction (x droite, y haut, z vers nous), ambiance, force, teinte = (ombres, lumières) en
               multiplicateurs RVB, contre = [(direction, couleur, force)] pour les liserés de contre-jour.
    lunettes   eclat = position du reflet (-.7 à .7 pour le faire glisser), voile 0..1 (verres opaques),
               reflet = image RGBA vue dans les verres (le SCP, une lampe...).
    sueur      0..1 : gouttes qui glissent (faire avancer la valeur avec le temps). paleur 0..1 : il blêmit.
    perso      DOCTEUR (par défaut) ou AGENT ; couleurs = {matière: palette} pour varier un agent (jamais le docteur)."""
    tyaw = yaw * .56 if tyaw is None else tyaw
    q = {'open': round(bouche * 8) / 8, 'smile': round(sourire * 4) / 4, 'raise': round(sourcils * 4) / 4,
         'frown': round(colere * 4) / 4, 'worry': round(peine * 4) / 4, 'wire': max(.034, 1.05 / scale), 'carrure': carrure}
    q.update(perso or DOCTEUR)
    g, R = _pose(scale, w, h, ox, oy, round(yaw, 3), round(pitch, 3), round(roll, 3), round(tyaw, 3), q)
    pal = {**RAMPES, **(couleurs or {})}
    n = w * h
    I = g['I']
    oh, dh = R.T @ (g['o'] - COU[:, None]) + COU[:, None], R.T @ g['d']
    L = np.array(lumiere, F); L /= np.linalg.norm(L)
    mat = np.zeros(n, int); mat[I] = g['mat']
    N = np.zeros((3, n), F); N[:, I] = g['N']
    creux = np.ones(n, F); creux[I] = g['creux']
    vu = np.ones(n, F); vu[I] = eclairer(g, tuple(lumiere))
    prof = g['prof'].copy(); plus = np.zeros(n, F)
    # ---- yeux : calcul direct, donc paupières et regard peuvent bouger à chaque image
    haut, bas = math.radians(-24 + 62 * paupieres), math.radians(-34 + 26 * plisse + 10 * (1 - min(paupieres, 1)))
    axe = rotation(regard[0], regard[1], 0) @ np.array([0, 0, 1], F)
    rp, ri = .27 * pupille, .56
    for s in (-1, 1):
        c = np.array([OEIL_C[0] * s, OEIL_C[1], OEIL_C[2]], F)
        tl, te = _sphere(oh, dh, c, PAUP_R), _sphere(oh, dh, c, OEIL_R)
        pl = oh + dh * tl - c[:, None]
        el = np.arctan2(pl[1], np.maximum(pl[2], 1e-3) + .10 * np.abs(pl[0]))
        xn = np.clip(np.abs(pl[0] - .012 * s) / (.86 * PAUP_R), 0, 1)
        arc = np.sqrt(1 - xn ** 2.4); mid = -.10 - .10 * (pl[0] * s < 0)
        bh, bb = mid + (haut - mid) * arc, mid + (bas - mid) * arc
        paup = (tl < 90) & ((el > bh) | (el < bb) | (xn >= .999)) & (tl < prof)
        nn = R @ (pl / PAUP_R)
        mat[paup] = PEAU; N[:, paup] = nn[:, paup]; prof[paup] = tl[paup]
        creux[paup] = np.where(el[paup] > 0, .55, .75)
        mat[paup & (el > bh) & (el < bh + .16)] = CILS
        vis = (te < 90) & ~((tl < 90) & ((el > bh) | (el < bb) | (xn >= .999))) & (te < prof)
        pe = (oh + dh * te - c[:, None]) / OEIL_R
        ang = np.arccos(np.clip((pe * axe[:, None]).sum(0), -1, 1))
        mat[vis] = np.where(ang[vis] < rp, PUPILLE, np.where(ang[vis] < ri, IRIS, OEIL))
        N[:, vis] = (R @ pe)[:, vis]; prof[vis] = te[vis]
        ev = np.arctan2(pe[1], np.maximum(pe[2], 1e-3))
        creux[vis] = np.where(ev[vis] > bh[vis] - .30, .45, 1.0)
        plus[vis] = np.where((ang[vis] >= rp) & (ang[vis] < ri), np.where(pe[1][vis] < axe[1], .18, -.05), .12)
        vu[vis] = np.where(ev[vis] > bh[vis] - .22, 0.0, np.maximum(vu[vis], .5)); vu[paup] = np.maximum(vu[paup], .35)
    # ---- valeur de lumière, puis choix de la couleur dans la rampe
    v = (ambiance * (.35 + .65 * creux) * (.8 + .2 * N[1])
         + force * np.clip((N * L[:, None]).sum(0), 0, 1) * vu * (.55 + .45 * creux) + plus)
    mi = np.nonzero(g['mat'] == MIROIR)[0]
    if len(mi):                                        # la coupelle reflète un ciel de bandes nettes
        ph = R.T @ (g['P'][:, mi] - COU[:, None]) + COU[:, None]
        lx, ly = ph[0] - MIR_C[0], ph[1] - MIR_C[1]
        s_ = lx * .8 - ly * .6 + (eclat + .22) * .5
        v[I[mi]] = (.40 - (lx * .6 - ly * .8) + np.where((s_ > -.10) & (s_ < -.02), .3, 0) + np.where((s_ > .02) & (s_ < .05), .2, 0)) \
            * min(1.0, .45 + .75 * (ambiance + force) / 1.1)
    plein = mat > 0
    M2 = mat.reshape(h, w)
    rgb = peindre(mat, v, prof, pal, w, h, None, SANS_TRAME)
    if paleur > 0:
        s = np.isin(mat, (PEAU, ROSE, LEVRE))
        rgb[s] = rgb[s] * (1 - .55 * paleur) + (rgb[s].mean(1, keepdims=True) * np.array((1.0, 1.02, 1.04), F)) * .55 * paleur
    if teinte is not None:
        k = np.clip(v, 0, 1)[:, None]
        k = np.round(k * 5) / 5
        rgb *= np.array(teinte[0], F) * (1 - k) + np.array(teinte[1], F) * k
    liserer(rgb, g, N, creux, contre, plein & (mat != PUPILLE))
    # ---- verres : teinte, reflet du décor, éclats
    eclairage = min(1.0, .35 + .8 * (ambiance + force) / 1.1)
    clair = np.array((232, 246, 255), F) * eclairage * (1 if teinte is None else np.array(teinte[1], F))
    ima = None if reflet is None else np.array(reflet.convert("RGBA")).astype(F)
    for s in ((-1, 1) if q['lunettes'] else ()):
        nx = np.array([math.sin(VERRE_A) * s, 0, math.cos(VERRE_A)], F); c = np.array([VERRE_C[0] * s, VERRE_C[1], VERRE_C[2]], F)
        tl = ((c[:, None] - oh) * nx[:, None]).sum(0) / (dh * nx[:, None]).sum(0)
        p = oh + dh * tl
        u, vv, _ = _verre(p[0], p[1], p[2], s)
        dedans = (_bord_verre(u, vv) < 0) & (tl < prof) & plein
        k = (np.where(np.isin(mat, (PUPILLE, CILS, IRIS)), .05, .16) * (1 - voile) + .88 * voile)[dedans, None]
        rgb[dedans] = rgb[dedans] * (1 - k) + clair * np.array((.82, .94, 1.0), F) * k
        if ima is not None:
            ih, iw = ima.shape[:2]
            zz = max(iw / (2 * VERRE_R[0]), ih / (2 * VERRE_R[1]))
            iu = np.clip((iw / 2 + u[dedans] * s * zz).astype(int), 0, iw - 1); iv = np.clip((ih / 2 - vv[dedans] * zz).astype(int), 0, ih - 1)
            px = ima[iv, iu]; ka = px[:, 3:4] / 255.0
            rgb[dedans] = rgb[dedans] * (1 - ka) + px[:, :3] * ka
        sx = u * s - vv * .8
        bande = dedans & (((sx > -.20 + eclat) & (sx < -.08 + eclat)) | ((sx > -.04 + eclat) & (sx < eclat)))
        rgb[bande] = rgb[bande] * .62 + clair * .38
    out = np.zeros((n, 4), np.uint8)
    out[:, :3] = np.clip(rgb, 0, 255); out[plein, 3] = 255
    out = out.reshape(h, w, 4)
    if paupieres > .25 and voile < .7:                 # étincelle dans chaque oeil
        z = max(1, int(round(scale / 24)))
        for s in (-1, 1):
            p = R @ (np.array([OEIL_C[0] * s, OEIL_C[1], OEIL_C[2]], F) + OEIL_R * axe - COU) + COU
            cx, cy = projeter(g, p)
            for (fx_, fy_, zz, col) in ((-.060, -.052, z, clair), (.050, .045, max(1, z // 2), clair * .8)):
                x0, y0 = int(round(cx + fx_ * scale)), int(round(cy + fy_ * scale))
                for yy_ in range(max(0, y0), min(h, y0 + zz)):
                    for xx_ in range(max(0, x0), min(w, x0 + zz)):
                        if M2[yy_, xx_] in (OEIL, IRIS, PUPILLE):
                            out[yy_, xx_, :3] = np.clip(col, 0, 255)
    img = Image.fromarray(out)
    if sueur > 0:
        _sueur(img, sueur, g, R, w, h, eclairage)
    return outline(img, tuple(contour) + (255,)) if contour else img


GOUTTE = ("..w..", ".wb..", ".bbb.", "wbbbd", "bbwbd", ".bbd.", "..d..")


def _sueur(img, s, g, R, w, h, k):
    """Gouttes qui perlent au front et glissent le long de la joue la plus proche de nous."""
    d = ImageDraw.Draw(img)
    cote = -1 if R[0, 2] >= 0 else 1
    chemins = (((.80, .46, .52), (.90, .05, .42), (.80, -.50, .42), (.56, -.92, .58)),
               ((.50, .60, .86), (.72, .26, .76), (.74, -.20, .70), (.66, -.66, .62)),
               ((.62, -.16, .78), (.60, -.45, .76), (.52, -.80, .64), (.40, -1.02, .62)))
    P = g['prof'].reshape(h, w)
    for i, ch in enumerate(chemins):
        u = (s * 1.0 + i * .37) % 1.0
        if s < i * .22:
            continue
        a = min(1.0, u * 6, (1 - u) * 6)
        t = u ** 1.5 * (len(ch) - 1); j = min(int(t), len(ch) - 2); f = t - j
        p = np.array([(ch[j][m] * (1 - f) + ch[j + 1][m] * f) for m in range(3)], F); p[0] *= cote
        cx, cy = projeter(g, R @ (p - COU) + COU)
        cx, cy = int(round(cx)), int(round(cy))
        if not (3 <= cx < w - 3 and 4 <= cy < h - 4) or P[cy, cx] > 90:
            continue
        for yy, row in enumerate(GOUTTE):
            for xx, ch_ in enumerate(row):
                if ch_ != '.':
                    col = {'w': (238, 250, 255), 'b': (150, 204, 238), 'd': (70, 104, 150)}[ch_]
                    x_, y_ = cx + xx - 2, cy + yy - 3
                    old = img.getpixel((x_, y_))
                    if old[3]:
                        d.point((x_, y_), fill=tuple(int(old[m] * (1 - .85 * a) + col[m] * (.35 + .65 * k) * .85 * a) for m in range(3)) + (255,))


# ============================================================ humeurs et lumières toutes prêtes
HUMEURS = {
    'calme':     dict(sourcils=.0, colere=.0, peine=.0, bouche=.0, sourire=.0, paupieres=.78, plisse=.0, pupille=1.0, paleur=.0, tremble=0, souffle=.30),
    'curieux':   dict(sourcils=.75, colere=.0, peine=.0, bouche=.0, sourire=.25, paupieres=.95, plisse=.0, pupille=1.05, paleur=.0, tremble=0, souffle=.32),
    'content':   dict(sourcils=.25, colere=.0, peine=.0, bouche=.0, sourire=1.0, paupieres=.72, plisse=.8, pupille=1.05, paleur=.0, tremble=0, souffle=.30),
    'rire':      dict(sourcils=.50, colere=.0, peine=.0, bouche=.75, sourire=1.0, paupieres=.55, plisse=1.0, pupille=1.05, paleur=.0, tremble=0, souffle=.60),
    'pensif':    dict(sourcils=.25, colere=.5, peine=.0, bouche=.0, sourire=-.25, paupieres=.66, plisse=.3, pupille=1.0, paleur=.0, tremble=0, souffle=.26),
    'inquiet':   dict(sourcils=.25, colere=.0, peine=.75, bouche=.12, sourire=-.25, paupieres=.98, plisse=.0, pupille=.85, paleur=.20, tremble=0, souffle=.50),
    'surpris':   dict(sourcils=1.0, colere=.0, peine=.0, bouche=.50, sourire=.0, paupieres=1.12, plisse=.0, pupille=.80, paleur=.10, tremble=0, souffle=.45),
    'peur':      dict(sourcils=.50, colere=.0, peine=1.0, bouche=.38, sourire=-.5, paupieres=1.15, plisse=.0, pupille=.66, paleur=.50, tremble=1, souffle=.95),
    'terreur':   dict(sourcils=.75, colere=.0, peine=1.0, bouche=1.0, sourire=.0, paupieres=1.22, plisse=.0, pupille=.52, paleur=.70, tremble=1, souffle=1.2),
    'effort':    dict(sourcils=.0, colere=1.0, peine=.0, bouche=.38, sourire=-1.0, paupieres=.55, plisse=.8, pupille=.80, paleur=.10, tremble=1, souffle=1.0),
    'determine': dict(sourcils=.0, colere=1.0, peine=.0, bouche=.0, sourire=-.25, paupieres=.62, plisse=.3, pupille=.90, paleur=.0, tremble=0, souffle=.34),
    'soulage':   dict(sourcils=.25, colere=.0, peine=.50, bouche=.25, sourire=.50, paupieres=.60, plisse=.3, pupille=1.0, paleur=.10, tremble=0, souffle=.55),
}
LUMIERES = {
    'jour':    dict(lumiere=(.35, .50, .90), ambiance=.36, force=.78, teinte=((.72, .72, .84), (1.0, 1.0, .98)), contre=(((-.85, .45, -.35), (236, 240, 255), .5),)),
    'neon':    dict(lumiere=(.28, .58, .80), ambiance=.30, force=.82, teinte=((.56, .64, .74), (.95, 1.0, .97)), contre=(((-.85, .40, -.35), (170, 220, 220), .6),)),
    'chaud':   dict(lumiere=(.40, .50, .85), ambiance=.32, force=.80, teinte=((.70, .56, .64), (1.0, .96, .88)), contre=(((-.85, .40, -.40), (255, 206, 140), .7),)),
    'froid':   dict(lumiere=(-.45, .55, .75), ambiance=.24, force=.80, teinte=((.44, .50, .76), (.90, .97, 1.04)), contre=(((.90, .25, -.35), (130, 180, 255), .7),)),
    'rouge':   dict(lumiere=(.85, .15, .55), ambiance=.22, force=.92, teinte=((.50, .26, .40), (1.10, .64, .54)), contre=(((-.90, .35, -.35), (90, 150, 255), .9),)),
    'ecran':   dict(lumiere=(.55, -.25, .85), ambiance=.18, force=.86, teinte=((.38, .42, .54), (.82, 1.0, .91)), contre=(((-.90, .40, -.35), (120, 140, 220), .6),)),
    'dessous': dict(lumiere=(.12, -.80, .60), ambiance=.14, force=.88, teinte=((.40, .38, .58), (1.0, .92, .74)), contre=(((-.90, .30, -.35), (110, 130, 220), .6),)),
    'nuit':    dict(lumiere=(-.60, .65, .45), ambiance=.16, force=.62, teinte=((.40, .44, .74), (.72, .82, 1.06)), contre=(((.90, .30, -.30), (150, 180, 255), .8),)),
    'contre':  dict(lumiere=(.10, .30, .95), ambiance=.16, force=.20, teinte=((.50, .52, .76), (.80, .86, 1.0)), contre=(((-.80, .45, -.42), (226, 240, 255), 1.0), ((.85, .35, -.42), (226, 240, 255), 1.0))),
}


def humeur(nom, vers=None, k=0.0):
    """Réglages d'une humeur ; humeur('calme', 'peur', k) passe de l'une à l'autre (k de 0 à 1)."""
    a = HUMEURS[nom]
    if vers is None or k <= 0:
        return dict(a)
    b = HUMEURS[vers]
    k = min(1.0, k)
    return {c: a[c] * (1 - k) + b[c] * k for c in a}


def bulle(signe='!', k=1.0):
    """Bulle de réaction (« ! », « ? », « ... ») ; k de 0 à 1 = apparition élastique."""
    b = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.polygon([(9, 26), (4, 37), (18, 30)], fill=(250, 250, 252, 255))
    d.ellipse([3, 2, 35, 30], fill=(250, 250, 252, 255))
    d.chord([3, 2, 35, 30], 20, 130, fill=(214, 220, 236, 255)); d.ellipse([4, 2, 33, 27], fill=(250, 250, 252, 255))
    c = (226, 58, 70, 255) if signe == '!' else (62, 104, 214, 255)
    if signe == '!':
        d.polygon([(16, 6), (22, 6), (21, 18), (17, 18)], fill=c); d.rectangle([17, 21, 21, 24], fill=c)
    elif signe == '?':
        for r in ([13, 6, 24, 8], [22, 7, 25, 13], [12, 7, 15, 11], [18, 13, 24, 15], [17, 14, 20, 18], [17, 21, 20, 24]):
            d.rectangle(r, fill=c)
    else:
        for x in (10, 17, 24):
            d.rectangle([x, 14, x + 3, 17], fill=c)
    b = outline(b)
    if k < 1:
        s = max(.15, 1 - (1 - k) ** 2 * math.cos(k * 7))
        n = max(4, int(40 * s)); q = b.resize((n, n), Image.NEAREST)
        b = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); b.paste(q, ((40 - n) // 2 if n < 40 else 0, max(0, 38 - n)))
    return b
