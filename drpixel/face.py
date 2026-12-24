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
from lib import clamp, outline
import mains
from sculpt import (F, fondre as _min, creuser as _max, boule as _boule, oeuf as _oeuf, tige as _tige, rotation, rampe,
                    sonder, eclairer, projeter, peindre, liserer)

# ============================================================ matières et palettes (du plus sombre au plus clair)
(PEAU, ROSE, CHEVEUX, GRIS, POIL, MONTURE, ARGENT, MIROIR, BANDEAU, LEVRE, BOUCHE, DENTS, BLOUSE, TUNIQUE, TUBE,
 BADGE, CROIX, ACIER, OEIL, IRIS, PUPILLE, CILS, CASQUE, GILET, HOUPPE,
 MAIN, ONGLE, LAMPE, PLANCHE, PAPIER, TISSU, LIN, CORNE) = range(1, 34)

RAMPES = {
    PEAU: [(56, 28, 46), (92, 46, 58), (130, 72, 70), (166, 100, 84), (200, 136, 108), (232, 178, 144), (247, 206, 174), (255, 228, 202), (255, 242, 224)],
    ROSE: [(58, 28, 46), (98, 44, 58), (140, 66, 70), (178, 92, 84), (212, 124, 106), (240, 162, 138), (250, 194, 170), (255, 222, 200), (255, 240, 222)],
    CHEVEUX: [(24, 20, 32), (38, 32, 41), (56, 46, 52), (76, 64, 66), (98, 84, 82), (120, 105, 99), (144, 129, 121), (172, 157, 147), (206, 193, 180)],
    GRIS: [(32, 30, 44), (52, 49, 62), (76, 72, 83), (102, 97, 106), (130, 125, 131), (158, 153, 157), (186, 181, 183), (212, 208, 207), (238, 235, 232)],
    POIL: [(28, 19, 29), (44, 31, 37), (62, 44, 45), (84, 63, 56), (106, 81, 69), (130, 103, 87), (156, 128, 108), (188, 160, 138)],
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
RAMPES.update({HOUPPE: RAMPES[CHEVEUX], MAIN: RAMPES[PEAU], ONGLE: RAMPES[ROSE][:-1],
               LAMPE: [(255, 236, 180), (255, 250, 226), (255, 255, 250)], PLANCHE: rampe((150, 104, 66), 7, eclat=.25),
               TISSU: rampe((92, 128, 104), 8, eclat=.22), LIN: rampe((222, 210, 182), 8, eclat=.5), CORNE: rampe((190, 158, 116), 8, eclat=.45),
               PAPIER: [(120, 122, 146), (176, 178, 192), (220, 220, 222), (244, 243, 236), (253, 252, 247)]})
DU_BRAS = {'peau': MAIN, 'ongle': ONGLE, 'manche': BLOUSE, 'objet': ACIER, 'lampe': LAMPE, 'planche': PLANCHE, 'papier': PAPIER}
PILEUX = (CHEVEUX, HOUPPE, GRIS, POIL)
SANS_TRAME = (LAMPE, ONGLE, PAPIER, MONTURE, TUBE, ACIER, ARGENT, BANDEAU, IRIS, OEIL, CILS, BADGE, CROIX) + PILEUX
SANS_OMBRE = (MONTURE, BANDEAU, ACIER)            # trop fins pour projeter une ombre lisible

# Qui voit-on ? Le docteur par défaut ; un agent de la Fondation partage la même tête de base (sans ses accessoires).
DOCTEUR = dict(lunettes=True, miroir=True, moustache=True, casque=False, nez=1.0, coiffure='docteur', chapeau=False, bois=False,
               fin=0.0, yeux=1.0, cils=0.0, sourcil=1.0, levres=1.0, barbe=1.0, rides=1.0, tenue='blouse')
AGENT = {**DOCTEUR, **dict(lunettes=False, miroir=False, moustache=False, casque=True, nez=.82, barbe=.6, rides=.4)}


def personne(coiffure='court', cheveux=(96, 66, 48), peau=None, iris=None, tenue='pull', tissu=(92, 104, 128), chemise=(226, 224, 216), jeune=0.0,
             lunettes=False, barbe=0.0, rides=0.0, nez=.8, yeux=1.0, bois=False, chapeau=False, **autres):
    """Un autre personnage humain, au même niveau de rendu que le docteur. Rend les réglages à passer à fx.closeup :

        ELLE = face.personne(coiffure='long', cheveux=(150, 78, 44), jeune=1, yeux=1.12, tenue='chale', tissu=(92, 128, 104))
        img = fx.closeup(decor, t, 'inquiet', light='jour', **ELLE)

    coiffure 'court', 'long', 'chauve' ; tenue 'pull', 'chale', 'costume', 'blouse' ; jeune 0..1 (traits plus fins) ;
    peau, iris, cheveux, tissu, chemise = couleurs (r, v, b) ; bois=True : bois de renne ; chapeau=True : chapeau et visage dans l'ombre."""
    p = {**DOCTEUR, **dict(lunettes=lunettes, miroir=False, moustache=False, coiffure=coiffure, tenue=tenue, fin=jeune, barbe=barbe, rides=rides, nez=nez,
                           yeux=yeux, bois=bois, chapeau=chapeau, cils=.9 * jeune, sourcil=1 - .58 * jeune, levres=1 + .05 * jeune), **autres}
    ch = rampe(cheveux, 9, clair=tuple(min(255, int(v * k + 38)) for v, k in zip(cheveux, (1.55, 1.45, 1.35))), eclat=.95)
    c = {CHEVEUX: ch, GRIS: ch, HOUPPE: ch, POIL: rampe(tuple(int(v * .72) for v in cheveux), 8, eclat=.3), TISSU: rampe(tissu, 8, eclat=.22), LIN: rampe(chemise, 8, eclat=.5),
         BLOUSE: rampe(tissu if tenue in ('costume', 'pull') else chemise, 8, eclat=.25 if tenue in ('costume', 'pull') else .5), TUNIQUE: rampe(chemise, 8, eclat=.5)}
    if peau:
        p['pale'] = clamp((sum(peau) / 3 - 90) / 110, .2, 1.0)            # une peau foncée ne devient pas grise quand il a peur
        c[PEAU] = rampe(peau, 9, (44, 22, 40), (255, 240, 220), .62); c[ROSE] = rampe(tuple(int(v * k) for v, k in zip(peau, (1.0, .90, .86))), 9, (46, 20, 40), (255, 236, 220), .62)
        c[MAIN], c[ONGLE] = c[PEAU], c[ROSE][:-1]
    if jeune > .5:
        c[LEVRE] = [(104, 42, 58), (152, 70, 78), (196, 104, 102), (226, 144, 134), (242, 176, 162)]
    if iris:
        c[IRIS] = rampe(iris, 4, eclat=.35)
    if chapeau:
        c[CASQUE] = rampe(autres.get('feutre', (40, 38, 52)), 7, eclat=.18); c[GILET] = rampe((24, 22, 34), 5)
    p.pop('feutre', None)
    return dict(perso=p, couleurs=c)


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
    sm, br, fr, pn = q['smile'], q['raise'], q['frown'], q['worry'] + .30 * q['fin'] * (1 - q['frown'])
    b0 = (.16, .385 + br * .12 - fr * .11 + pn * .13, 1.02); b1 = (.43, .47 + br * .16 - pn * .02, .95)
    b2 = (.68, .39 + br * .10 + fr * .06 - pn * .10, .74)
    hh = .016 * np.sqrt(np.abs(np.sin(22 * (ax * .9 - y * .9)))) - .010
    e = q['sourcil']
    parts.append((_min(_tige(ax, y, z, b0, b1, .062 * e, .070 * e), _tige(ax, y, z, b1, b2, .070 * e, .020 * e), .07) - hh * e, POIL))
    if not q['moustache']:
        return parts
    st = -.036 * np.sqrt(np.abs(np.sin(15 * (y * .75 + ax * .62) + .6))) + .020
    mu = _tige(ax, y, z, (.07, -.49, 1.16), (.36, -.57 + .04 * sm, 1.02), .140, .135)
    parts.append((_min(mu, _tige(ax, y, z, (.36, -.57 + .04 * sm, 1.02), (.68, -.72 + .14 * sm, .70), .130, .030), .08) + st, POIL))
    return parts


def _lunettes(ax, y, z, q):
    y, z = y + q['glisse'], z - q['glisse'] * .45
    u, v, w = _verre(ax, y, z, 1)
    rb = _bord_verre(u, v)
    lu = np.sqrt(rb * rb + w * w) - q['wire']
    lu = np.minimum(lu, _tige(ax, y, z, (0, .13, 1.21), (.09, .10, 1.18), q['wire'] * .9))
    lu = np.minimum(lu, _tige(ax, y, z, (.715, .12, 1.07), (1.02, .12, .02), q['wire'] * .85))
    return [(lu, MONTURE)]


def _tete(x, y, z, q):
    """[(distance, matière)] dans le repère de la tête (le nez pointe vers +z). Unité : une demi-largeur de tête."""
    ax = np.abs(x)
    op, sm, br, fr = q['open'], q['smile'], q['raise'], q['frown']
    sp = max(sm, 0)
    jd = -0.20 * op
    crane = _oeuf(x, y, z, (0, .30, -.12), (.93, .95, 1.02))
    fi, ey = q['fin'], q['yeux']
    pe = _min(crane, _oeuf(x, y, z, (0, -.42 + jd * .5, .10 + .03 * fi), (.82 - .13 * fi, .80 - .07 * fi, .86 - .06 * fi)), .35)
    pe = _min(pe, _boule(x, y, z, (0, -1.0 + jd + .05 * fi, .60 + .03 * fi), .26 - .09 * fi), .3)
    pe = _min(pe, _boule(ax, y, z, (.46 - .04 * fi, -.32 + .06 * sp, .60), .29 + .03 * sp - .05 * fi), .25)
    pe = _min(pe, _tige(ax, y, z, (0, .33, .86), (.46, .35, .70), .13 - .05 * fi, .11 - .04 * fi), .18)
    pe = _max(pe, -_oeuf(ax, y, z, (.39, .03, 1.14), (.31 * ey, .27 * ey, .30)), .16)
    if br > .3:                                   # rides du front quand il lève les sourcils
        for yy in (.52, .62):
            pe = pe + .016 * br * np.exp(-((y - yy - .05 * np.cos(4 * x)) / .022) ** 2) * (ax < .42)
    if fr > .3:                                   # et la ride du lion quand il les fronce
        pe = pe + .020 * fr * np.exp(-((ax - .055) / .018) ** 2) * (y > .24) * (y < .52)
    pli = _tige(ax, y, z, (.27, -.26, 1.00), (.54, -.62 + .05 * sp, .78), .02)
    pe = pe + (.030 * (1 - .9 * fi) + .03 * sp * (1 - .8 * fi)) * np.exp(-(np.maximum(pli, 0) / .035) ** 2)
    pe = _min(pe, _tige(x, y, z, (0, .20, .92), (0, -.20, 1.22 - .10 * fi), .09 - .03 * fi, .155 - .07 * fi), .12)
    nz = q['nez']
    pe = _min(pe, _oeuf(x, y, z, (0, -.25, 1.26 - .06 * (1 - nz) - .10 * fi), (.185 * nz, .175 * nz, .20 * nz)), .08)
    pe = _min(pe, _boule(ax, y, z, (.150 * nz, -.295, 1.10 - .06 * fi), .108 * nz), .06)
    or_ = _oeuf(ax, y, z, (.97, -.02, -.10), (.10, .32, .21))
    or_ = _max(or_, -_oeuf(ax, y, z, (1.06, .02, -.05), (.09, .20, .12)), .05)
    pe = _min(pe, or_, .06)
    parts = []
    lv = q['levres']
    if not q['moustache']:                        # bouche nue : deux vraies lèvres
        op = 0.0 if op < .2 else op; jd = -0.20 * op
        lar = (.205 - .055 * fi) + .07 * abs(sm); cb = y - 1.5 * sm * ax * ax
        yh, yb = -.792 + .025 * op, -.866 + jd - .02 * sp
        if op > 0.02:
            my, hh = (yh + yb) / 2, max(.012, (yh - yb) / 2 - .012)
            pe = _max(pe, -_oeuf(x, cb, z, (0, my, .96), (lar * .92, hh + .02, .24)), .04)
            parts.append((_oeuf(x, cb, z, (0, my, .74), (lar * 1.1, hh + .03, .17)), BOUCHE))
            if op > .3 or sm < -.4:
                parts.append((_oeuf(x, cb, z, (0, yh - .030, .82), (lar * .74, .034, .10)), DENTS))
        if op > 0.02:
            lb = _oeuf(x, cb + .010 * np.cos(ax * 26), z, (0, yh, .895), (lar * .94, .031 * lv, .070))
            lb = np.minimum(lb, _oeuf(x, cb, z, (0, yb, .872), (lar * .90, .046 * lv, .085)))
            parts.append((lb, LEVRE))
        else:                                     # lèvres jointes : un seul volume, et le trait de la bouche
            lb = _oeuf(x, cb + .012 * np.cos(ax * 25) * (cb > -.82), z, (0, -.832, .885), (lar * .92, .064 * lv, .078))
            trait_ = np.abs(cb + .820 + .10 * ax * ax) < max(.009, .55 / q.get('echelle', 62))
            parts.append((lb, np.where(trait_, BOUCHE, LEVRE)))
    else:
        if op > 0.02:
            larg = .21 + .06 * sp + .10 * max(-sm, 0)
            haut = .03 + .15 * op
            pe = _max(pe, -_oeuf(x, y, z, (0, -.80 + jd * .45, .94), (larg, haut, .26)), .05)
            parts.append((_oeuf(x, y, z, (0, -.80 + jd * .45, .72), (.30, .06 + .18 * op, .18)), BOUCHE))
            parts.append((_oeuf(x, y, z, (0, -.72, .80), (.17 + .08 * max(-sm, 0), .05, .10)), DENTS))
            if sm < -.4:                          # grimace : dents serrées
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
    if q['bois']:                                 # bois de renne
        br_ = _tige(ax, y, z, (.34, 1.08, .06), (.60, 1.60, -.10), .105, .085)
        for a_, b_, r0, r1 in (((.60, 1.60, -.10), (1.00, 2.02, -.08), .085, .070), ((1.00, 2.02, -.08), (1.02, 2.58, .06), .070, .030), ((.42, 1.26, .02), (.50, 1.52, .42), .070, .028),
                               ((.60, 1.60, -.10), (.98, 1.66, .14), .066, .026), ((1.00, 2.02, -.08), (1.40, 2.28, .02), .062, .024), ((1.01, 2.28, -.02), (.76, 2.60, .10), .050, .022)):
            br_ = _min(br_, _tige(ax, y, z, a_, b_, r0, r1), .05)
        parts.append((br_ + .010 * np.sin(y * 26 + ax * 17) * np.sin(z * 19 + y * 7), CORNE))
    if q['chapeau']:
        bord = np.maximum(_oeuf(x, y - .10 * z, z, (0, .66, .02), (1.72, .11, 1.62)), .0 * x - 9)
        cal_ = np.maximum(_oeuf(x, y, z, (0, .98, -.05), (1.10, .98, 1.14)), .62 - y)
        cal_ = _max(cal_, -_oeuf(x, y, z, (0, 2.02, .05), (.34, .34, .95)), .12)          # pli du dessus
        parts.append((_min(bord, cal_, .06), CASQUE)); parts.append((np.maximum(cal_ - .030, np.abs(y - .84) - .10), GILET))
    if q['coiffure'] != 'docteur':
        if q['coiffure'] == 'long':               # longs cheveux lisses, raie au milieu, mèches devant les épaules
            ph = np.arctan2(x, z + .25)
            on = .06 * np.sin(y * 2.6 + .6) * np.clip(.4 - y, 0, 1)                   # ondulation des longueurs
            me = -.016 * np.sqrt(np.abs(np.sin(ph * 6.5 + .5 * np.sin(1.7 * y)))) + .012
            cal_ = _oeuf(x, y, z, (0, .36, -.12), (1.10, 1.06, 1.16))
            cote_ = _oeuf(ax + on, y, z, (.97, -1.02, .06), (.25, 1.60, .42))
            cote_ = _min(cote_, _oeuf(ax + on * 1.4, y, z, (.90, -1.30, .42), (.15, 1.35, .18)), .08)
            dos_ = _oeuf(x, y, z, (0, -.95, -.82), (1.06, 1.90, .52))
            ch = _min(_min(cal_, cote_, .30), dos_, .25)
            n_ = (np.sin(ax * 41 + 2 * np.sin(ax * 13)) * .5 + .5) * .05                # pointe des mèches de la frange
            haut_ = .86 - .72 * ax ** 1.25 - n_
            trou = np.maximum(np.maximum(ax - (.80 + .10 * np.clip(-y - .3, 0, 1)), y - haut_), .12 - z)
            ch = _max(ch + me, -trou, .045)
            parts.append((ch, CHEVEUX))
        elif q['coiffure'] == 'court':
            ph = np.arctan2(x, y - .1)
            me = -.045 * np.sqrt(np.abs(np.sin(ph * 9 + .9 * np.sin(3.0 * z + 1)))) + .030
            ch = _max(_oeuf(x, y, z, (0, .34, -.16), (1.03, 1.05, 1.10)) + me, -_oeuf(x, y, z, (0, -.34, 1.00), (.92, 1.06, .90)), .05)
            ch = _max(ch, np.where(z > .12, -.10, -.10 - (.12 - z) * .55) - y, .05)
            for a_, b_, r0 in (((-.50, .92, .62), (-.10, 1.16, 1.00), .13), ((-.10, 1.00, .66), (.36, 1.18, 1.00), .14), ((.30, .94, .60), (.70, 1.02, .84), .12)):
                ch = _min(ch, _tige(x, y, z, a_, b_, r0, .03) + .015 * np.sin(x * 30), .07)
            parts.append((ch, CHEVEUX))
        parts = _poils(x, y, z, ax, q, parts)
        return parts + _lunettes(ax, y, z, q) if q['lunettes'] else parts
    # cheveux peignés en arrière : les mèches suivent l'angle autour de l'axe avant-arrière
    phi = np.arctan2(x, y - .1)
    meche = (-.060 * np.sqrt(np.abs(np.sin(phi * 7.0 + .9 * np.sin(2.0 * z + 1) + .4)))
             - .022 * np.sqrt(np.abs(np.sin(phi * 16 + 1.4 * np.sin(2.7 * z)))) + .048)
    ch = _max(_min(hb, _oeuf(x + .06, y, z, (0, .98, .16), (.78, .50, .98)), .16) + meche,
              -_oeuf(x, y, z, (0, -.32, 1.02), (.93, 1.12, .92)), .05)
    bas = np.where(z > .12, -.06, -.06 - (.12 - z) * .85)
    ch = _max(ch, np.maximum(bas, -.85) - y, .05)
    base, houppe = ch, None
    v_ = q.get('vent', 0.0)                       # une mèche qui bouge (souffle, sursaut)
    for i, (p0, p1, p2, p3, r) in enumerate((((-.40, .90, .34), (-.22, 1.30, .80), (.10, 1.50, 1.02), (.46, 1.52 + .10 * v_, 1.14), .185),
                                             ((.10, .98, .30), (.30, 1.36, .66), (.56, 1.42, .82), (.86, 1.29 + .12 * v_, .92), .150),
                                             ((-.62, .74, .34), (-.58, 1.08, .78), (-.42, 1.24, 1.00), (-.10, 1.27 + .08 * v_, 1.18), .130),
                                             ((-.20, 1.00, .30), (.02, 1.42, .62), (.30, 1.58, .78), (.66, 1.62 + .16 * v_, .84), .105),
                                             ((-.50, .84, .10), (-.36, 1.28, .40), (-.10, 1.46, .60), (.24, 1.52 + .12 * v_, .74), .110))):
        c = _min(_tige(x, y, z, p0, p1, r * .6, r), _tige(x, y, z, p1, p2, r, r * .66), .06)
        c = _min(c, _tige(x, y, z, p2, p3, r * .66, .012), .05)
        c = c + .022 - .032 * np.sqrt(np.abs(np.sin(13 * (y * .9 - x * .55 + z * .2) + i * 1.7)))
        houppe = c if houppe is None else np.minimum(houppe, c)
        ch = _min(ch, c, .07)
    fin = max(.010, .62 / q.get('echelle', 62))   # cheveux rebelles d'un pixel d'épaisseur
    for a_, b_, c_ in (((.20, 1.36, .70), (.52, 1.62, .80), (.92, 1.56 + .2 * v_, .90)), ((-.30, .30, -1.18), (-.36, .02, -1.32), (-.30, -.22, -1.34))):
        h_ = np.minimum(_tige(x, y, z, a_, b_, fin), _tige(x, y, z, b_, c_, fin, fin * .6))
        houppe = np.minimum(houppe, h_); ch = np.minimum(ch, h_)
    parts.append((ch, np.where(houppe < base + .02, HOUPPE, np.where(y < .56 + .05 * np.sin(phi * 23), GRIS, CHEVEUX))))      # tempes grisonnantes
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
    return parts + _lunettes(ax, y, z, q)


def _buste(x, y, z, q):
    """Blouse, tunique, col, stéthoscope, badge."""
    y = y - .16
    x = x / q['carrure']
    ax = np.abs(x)
    t = _oeuf(x, y, z, (0, -3.35, -.35), (1.75, 1.60, .98))
    t = _min(t, _tige(ax, y, z, (.0, -2.30, -.40), (1.42, -2.42, -.40), .40, .46), .45)
    pend = _tige(ax, y, z, (1.62, -2.60, -.40), (1.95, -4.4, -.25), .46, .42)
    t = _min(t, np.where(x * q['bras'] > 0, 9., pend) if q['bras'] else pend, .22)
    for a_, b_ in (((.95, -2.75, .40), (.70, -3.35, .72)), ((1.25, -2.75, .25), (1.02, -3.55, .55)), ((1.42, -2.30, .10), (1.10, -2.62, .42))):
        t = t + .030 * np.exp(-(np.maximum(_tige(ax, y, z, a_, b_, .02), 0) / .055) ** 2)
    c = min(1.0, q['carrure'])
    if q['casque']:                               # agent : veste, gilet, col montant
        gi = np.maximum(np.maximum(t - .12, ax - 1.18 + .25 * np.clip(y + 2.5, 0, 1)), np.maximum(y + 2.02, -y - 4.4))
        co = np.maximum(np.abs(np.sqrt(x ** 2 + (z + .28) ** 2) - .66 - (y + 1.7) * -.30) - .06, np.abs(y + 1.72) - .22)
        return [(np.minimum(t, co) * c, TUNIQUE), (gi * c, GILET), (np.maximum(np.maximum(np.abs(x + .62) - .24, np.abs(y + 2.85) - .09), np.maximum(t - .15, -z)) * c, BADGE)]
    if q['tenue'] == 'chale':                     # robe de lin et grand châle drapé
        pli_ = .030 * np.sin(ax * 7.5 + y * 6.0) + .016 * np.sin(ax * 15 - y * 9)
        cha = np.maximum(np.maximum(t - .15 + pli_, -4.05 + .30 * np.cos(ax * 2) - y), (.20 + (-1.86 - y) * .50) - ax)
        cha = np.maximum(cha, y + 1.98)
        fr_ = np.maximum(np.maximum(t - .19 + pli_, np.abs(ax - (.27 + (-1.86 - y) * .50)) - .07), y + 2.02)
        return [(np.minimum(cha, fr_) * c, TISSU), (np.maximum(t - .03, y + 1.96 - .25 * ax) * c, LIN), (t + .04, PEAU)]
    if q['tenue'] == 'pull':
        co = np.sqrt((np.sqrt(x ** 2 + (z + .32) ** 2) - .66) ** 2 + (y + 1.96) ** 2) - .11
        return [(np.minimum(np.maximum(t - .06, y + 1.95), co) * c, BLOUSE), (t + .04, PEAU)]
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
    if q['tenue'] == 'costume':                   # veste, chemise, cravate
        cr = np.maximum(np.maximum(t - .10, ax - np.interp(y, (-4.0, -2.45, -2.25, -2.05), (.17, .10, .13, .09))), -z)
        return [(d * c, m) for d, m in parts + [(np.maximum(t - .02, y + 1.90), TUNIQUE), (cr, TISSU), (t + .05, PEAU)]]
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
def _pose(scale, w, h, ox, oy, yaw, pitch, roll, tyaw, q, geste=None):
    R, T = rotation(yaw, pitch, roll), rotation(tyaw, 0, 0)
    nuque = T.T @ (R @ (np.array([0, -.75, -.12], F) - COU) + COU)
    br = mains.placer(*geste, R, T, COU) if geste else None

    def formes(x, y, z, ombre):
        p = np.stack([x, y, z])
        a, b = R.T @ (p - COU[:, None]) + COU[:, None], T.T @ p
        A = _tete(a[0], a[1], a[2], q)
        A[0] = (_min(A[0][0], _tige(b[0], b[1], b[2], (0, -2.0, -.38), nuque, .54 - .15 * q['fin'], .52 - .15 * q['fin']), .12), A[0][1])
        A = A + _buste(b[0], b[1], b[2], q)
        if br:
            A = A + [(d, DU_BRAS[m]) for d, m in mains.bras(p, br)]
        return [e for e in A if np.ndim(e[1]) or e[1] not in SANS_OMBRE] if ombre else A
    cle = ('visage', yaw, pitch, roll, tyaw, geste, tuple(sorted(q.items())))
    return sonder(cle, formes, scale, w, h, ox, oy, avant=3.0 if br else 1.9), R


def _sphere(o, d, c, r):
    oc = o - c[:, None]
    b = (oc * d).sum(0)
    disc = b * b - (oc * oc).sum(0) + r * r
    return np.where(disc > 0, -b - np.sqrt(np.maximum(disc, 0)), 99.)


def _hasard(i, graine=0):
    """Nombre 0..1 toujours le même pour un entier donné (mèche, pore...)."""
    x = i.astype(np.int64) * 374761393 + graine * 668265263
    x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff
    return ((x ^ (x >> 16)) & 0xffffff) / float(0xffffff)


def _details(g, R, N, L, vu, v, q, plisse, luisant):
    """Ce que la sculpture ne dit pas : mèches une à une, reflet des cheveux, rides fines, barbe naissante, peau qui brille.
    Tout est accroché à la tête (et non à l'écran) : ça tourne avec elle."""
    I, m, sc = g['I'], g['mat'], g['scale']
    n = N[:, I]
    x, y, z = R.T @ (g['P'] - COU[:, None]) + COU[:, None]
    ax, sg = np.abs(x), np.sign(x)
    H = L + np.array([0, 0, 1], F); H /= np.linalg.norm(H)
    lum = np.clip((n * L[:, None]).sum(0), 0, 1) * vu[I]
    dv = np.zeros(len(I), F)
    # ---- poils : coordonnée en travers de la mèche (en pixels) et direction de la mèche
    c, T = np.zeros(len(I), F), np.zeros((3, len(I)), F)
    crane, houppe = (m == CHEVEUX) | (m == GRIS), m == HOUPPE
    tombe = crane & (q['coiffure'] == 'long'); crane = crane & ~tombe
    mou, sour = (m == POIL) & (y < 0), (m == POIL) & (y >= 0)
    phi = np.arctan2(x, y - .1)
    c[crane] = ((phi + .06 * np.sin(3.1 * z + 2 * phi)) * 1.05 * sc)[crane]; T[2, crane] = 1
    c[tombe] = (np.arctan2(x, z + .25) * 1.05 * sc + 1.5 * np.sin(y * 3))[tombe]; T[1, tombe] = -1
    c[houppe] = ((y * .9 - x * .55 + z * .2 + .03 * np.sin(x * 9)) * sc)[houppe]; T[:, houppe] = np.array([[.70], [.34], [.44]], F)
    c[mou] = ((y * .80 + ax * .60) * sc)[mou]; T[:, mou] = np.stack([sg * .66, np.full_like(sg, -.24), np.full_like(sg, -.50)])[:, mou]
    c[sour] = ((y * .95 - ax * .55) * sc)[sour]; T[:, sour] = np.stack([sg * .80, np.full_like(sg, .30), np.full_like(sg, -.35)])[:, sour]
    poil = crane | tombe | houppe | mou | sour
    if poil.any():
        n1, n2 = _hasard(np.floor(c / 2.5)), _hasard(np.floor(c / 1.2), 5)
        br = .60 * n1 + .40 * n2 - .5
        Tv = R @ T
        Tv = Tv - (Tv * n).sum(0) * n; Tv /= np.maximum(np.linalg.norm(Tv, axis=0), 1e-4)
        Tv = Tv + n * ((n1 - .5) * .22 + .10); Tv /= np.maximum(np.linalg.norm(Tv, axis=0), 1e-4)
        th = (Tv * H[:, None]).sum(0)
        brille = np.sqrt(np.clip(1 - th * th, 0, 1)) ** 46
        force = np.where(mou | sour, .20, .34)
        dv += np.where(poil, np.where(m == GRIS, -.04, -.16) * v[I] + br * np.where(mou | sour, .26, .30) * (.35 + .65 * lum) + force * brille * (.35 + n1) * lum, 0)
    # ---- peau
    peau = ((m == PEAU) | (m == ROSE)) & (y > -1.25) & (z > -.4)
    lw = max(.010, .55 / sc)
    ligne = lambda d, l=1.0: np.exp(-(d / (lw * l)) ** 2)
    rides = np.zeros(len(I), F)
    dx, dy = ax - .70, y - .02
    for a, l in ((.50, .22), (.04, .27), (-.42, .20)):                 # pattes d'oie
        rides += ligne(dy - a * dx + .10 * dx * dx) * ((dx > .015) & (dx < l)) * (.45 + .75 * plisse)
    for r0, k in ((1.0, .75), (1.17, .40)):                            # cernes
        rr = np.sqrt(((ax - .39) / .315) ** 2 + (y / .325) ** 2)
        rides += k * ligne((rr - r0) * .32, 1.25) * ((y < -.13) & (ax > .16) & (ax < .64))
    for yy, k in ((.46, .30), (.55, .42)):                             # front
        rides += (k + .8 * q['raise'] + .5 * q['worry']) * ligne(y - yy - .035 * np.cos(4.2 * x) - .05 * q['raise']) * (ax < .44) * (z > .5)
    grain = _hasard(np.floor(x * sc * .98) * 7919 + np.floor(y * sc * .98) * 104729 + np.floor(z * sc * .5), 3)
    joue = np.clip((-.46 - y + .22 * np.clip(ax - .5, 0, 1)) / .18, 0, 1) * np.clip((y + 1.24) / .10, 0, 1)
    barbe = np.where(peau, joue, 0) * q['barbe']
    rides *= .12 + .88 * q['rides']
    ndh = np.clip((n * H[:, None]).sum(0), 0, 1)
    dv += np.where(peau, -.17 * np.minimum(rides, 1.3) - .070 * barbe * (grain > .62) * (.25 + .75 * lum)
                   + (.13 + .30 * luisant) * ndh ** 30 * vu[I] + .030 * (grain > .93) - .030 * (grain < .06), 0)
    chair = (m == MAIN) | (m == ONGLE)
    dv += np.where(chair, -.13 * v[I] + .10 * ndh ** 24 * vu[I] - .030 * (grain < .08), 0)
    v[I] += dv
    return I[peau], barbe[peau]


def visage(scale=62, w=180, h=320, ox=86, oy=168, yaw=.62, pitch=0.0, roll=0.0, tyaw=None,
           sourcils=0.0, colere=0.0, peine=0.0, bouche=0.0, sourire=0.0,
           paupieres=.80, plisse=0.0, regard=(0.0, 0.0), pupille=1.0,
           lumiere=(.35, .45, .9), ambiance=.30, force=.80, teinte=None, contre=(), eclat=-.22, voile=0.0,
           reflet=None, sueur=0.0, paleur=0.0, carrure=1.0, contour=(18, 14, 28), perso=None, couleurs=None, vent=0.0,
           geste=None, gk=1.0, gcote=None):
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
    geste      None ou un geste de mains.GESTES (lunettes, bouche, menton, doigt, torche, fiche, front), gk 0..1 = progression,
               gcote = 1 (main à droite de l'image) ou -1.
    perso      DOCTEUR (par défaut), AGENT, ou un personnage fait avec personne(...) ; couleurs = {matière: palette} pour varier un agent (jamais le docteur)."""
    tyaw = yaw * .56 if tyaw is None else tyaw
    q = {'open': round(bouche * 8) / 8, 'smile': round(sourire * 4) / 4, 'raise': round(sourcils * 4) / 4,
         'frown': round(colere * 4) / 4, 'worry': round(peine * 4) / 4, 'wire': max(.034, 1.05 / scale), 'carrure': carrure,
         'echelle': scale, 'vent': round(vent * 4) / 4}
    q.update({**DOCTEUR, **(perso or {})})
    gk = round(gk * 8) / 8 if geste else 0.0
    gc = gcote or ((1 if yaw >= 0 else -1) * (-1 if geste and mains.GESTES[geste].get('proche') else 1))
    q['bras'] = gc if gk > 0 else 0
    q['glisse'] = mains.GLISSE * (1 - max(0.0, (gk - .6) / .4)) if geste == 'lunettes' else 0.0
    g, R = _pose(scale, w, h, ox, oy, round(yaw, 3), round(pitch, 3), round(roll, 3), round(tyaw, 3), q, (geste, gk, gc) if gk > 0 else None)
    paleur *= q.get('pale', 1.0)
    pal = {**RAMPES, **(couleurs or ({TUNIQUE: rampe((62, 80, 122), 6, eclat=.2)} if q['casque'] else {}))}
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
    rp, ri = .27 * pupille, .56 + .05 * q['fin']
    rl, ro, ci = PAUP_R * q['yeux'], OEIL_R * q['yeux'], q['cils']
    for s in (-1, 1):
        c = np.array([OEIL_C[0] * s, OEIL_C[1], OEIL_C[2]], F)
        tl, te = _sphere(oh, dh, c, rl), _sphere(oh, dh, c, ro)
        pl = oh + dh * tl - c[:, None]
        el = np.arctan2(pl[1], np.maximum(pl[2], 1e-3) + .10 * np.abs(pl[0]))
        xn = np.clip(np.abs(pl[0] - .012 * s) / (.86 * rl), 0, 1)
        arc = np.sqrt(1 - xn ** 2.4); mid = -.10 - .10 * (pl[0] * s < 0)
        bh, bb = mid + (haut - mid) * arc, mid + (bas - mid) * arc
        paup = (tl < 90) & ((el > bh) | (el < bb) | (xn >= .999)) & (tl < prof)
        nn = pl / rl
        if q['fin']:                               # paupières lisses, sans poche
            nn = nn + np.array([0, .25, 1.5], F)[:, None] * q['fin'] * (el < mid); nn = nn / np.linalg.norm(nn, axis=0)
        nn = R @ nn
        mat[paup] = PEAU; N[:, paup] = nn[:, paup]; prof[paup] = tl[paup]
        creux[paup] = np.where(el[paup] > 0, .55 + .25 * q['fin'], .75 + .22 * q['fin'])
        mat[paup & (el > bh) & (el < bh + .16 + ci * (.05 + .42 * np.clip(pl[0] * s / rl - .35, 0, 1)))] = CILS
        vis = (te < 90) & ~((tl < 90) & ((el > bh) | (el < bb) | (xn >= .999))) & (te < prof)
        pe = (oh + dh * te - c[:, None]) / ro
        ang = np.arccos(np.clip((pe * axe[:, None]).sum(0), -1, 1))
        mat[vis] = np.where(ang[vis] < rp, PUPILLE, np.where(ang[vis] < ri, IRIS, OEIL))
        N[:, vis] = (R @ pe)[:, vis]; prof[vis] = te[vis]
        ev = np.arctan2(pe[1], np.maximum(pe[2], 1e-3))
        creux[vis] = np.where(ev[vis] > bh[vis] - .30, .45, 1.0)
        plus[vis] = np.where((ang[vis] >= rp) & (ang[vis] < ri), np.where(pe[1][vis] < axe[1], .18, -.05), .12)
        vu[vis] = np.where(ev[vis] > bh[vis] - .22, 0.0, np.maximum(vu[vis], .5)); vu[paup] = np.maximum(vu[paup], .35 + .45 * q['fin'])
    # ---- valeur de lumière, puis choix de la couleur dans la rampe
    v = (ambiance * (.35 + .65 * creux) * (.8 + .2 * N[1])
         + force * np.clip((N * L[:, None]).sum(0), 0, 1) * vu * (.55 + .45 * creux) + plus)
    zone_peau, barbe = _details(g, R, N, L, vu, v, q, plisse, min(1.0, sueur * 1.5))
    mi = np.nonzero(g['mat'] == MIROIR)[0]
    if len(mi):                                        # la coupelle reflète un ciel de bandes nettes
        ph = R.T @ (g['P'][:, mi] - COU[:, None]) + COU[:, None]
        lx, ly = ph[0] - MIR_C[0], ph[1] - MIR_C[1]
        s_ = lx * .8 - ly * .6 + (eclat + .22) * .5
        v[I[mi]] = (.40 - (lx * .6 - ly * .8) + np.where((s_ > -.10) & (s_ < -.02), .3, 0) + np.where((s_ > .02) & (s_ < .05), .2, 0)) \
            * min(1.0, .45 + .75 * (ambiance + force) / 1.1)
    v[mat == LAMPE] = 1.0
    plein = mat > 0
    M2 = mat.reshape(h, w)
    rgb = peindre(mat, v, prof, pal, w, h, None, SANS_TRAME)
    rgb[zone_peau] *= 1 - barbe[:, None] * np.array((.075, .045, -.010), F)      # joues un peu bleutées par la barbe rasée
    if paleur > 0:
        s = np.isin(mat, (PEAU, ROSE, LEVRE, MAIN, ONGLE))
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
    opaque = np.where(plein, 255.0, 0.0)
    for s in ((-1, 1) if q['lunettes'] else ()):
        nx = np.array([math.sin(VERRE_A) * s, 0, math.cos(VERRE_A)], F); c = np.array([VERRE_C[0] * s, VERRE_C[1], VERRE_C[2]], F)
        tl = ((c[:, None] - oh) * nx[:, None]).sum(0) / (dh * nx[:, None]).sum(0)
        p = oh + dh * tl
        u, vv, _ = _verre(p[0], p[1] + q['glisse'], p[2], s)
        verre = (_bord_verre(u, vv) < 0) & (tl < prof)
        dedans, vide = verre & plein, verre & ~plein
        rgb[vide] = clair * np.array((.62, .78, .92), F); opaque[vide] = 46 + 190 * voile
        k = (np.where(np.isin(mat, (PUPILLE, CILS, IRIS)), .05, .16) * (1 - voile) + .88 * voile)[dedans, None]
        rgb[dedans] = rgb[dedans] * (1 - k) + clair * np.array((.82, .94, 1.0), F) * k
        if ima is not None:
            ih, iw = ima.shape[:2]
            zz = max(iw / (2 * VERRE_R[0]), ih / (2 * VERRE_R[1]))
            for ou in (dedans, vide):
                iu = np.clip((iw / 2 + u[ou] * s * zz).astype(int), 0, iw - 1); iv = np.clip((ih / 2 - vv[ou] * zz).astype(int), 0, ih - 1)
                px = ima[iv, iu]; ka = px[:, 3:4] / 255.0
                rgb[ou] = rgb[ou] * (1 - ka) + px[:, :3] * ka
                opaque[ou] = np.maximum(opaque[ou], px[:, 3])
        sx = u * s - vv * .8
        rais = ((sx > -.20 + eclat) & (sx < -.08 + eclat)) | ((sx > -.04 + eclat) & (sx < eclat))
        bande = dedans & rais
        rgb[bande] = rgb[bande] * .62 + clair * .38
        rgb[vide & rais] = clair; opaque[vide & rais] = np.maximum(opaque[vide & rais], 120)
    out = np.zeros((n, 4), np.uint8)
    out[:, :3] = np.clip(rgb, 0, 255); out[:, 3] = np.clip(opaque, 0, 255)
    out = out.reshape(h, w, 4)
    if paupieres > .25 and voile < .7:                 # étincelle dans chaque oeil
        z = max(1, int(round(scale / 24)))
        for s in (-1, 1):
            p = R @ (np.array([OEIL_C[0] * s, OEIL_C[1], OEIL_C[2]], F) + ro * axe - COU) + COU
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
    img = outline(img, tuple(contour) + (255,)) if contour else img
    img.yeux = [projeter(g, R @ (np.array([OEIL_C[0] * s, OEIL_C[1], OEIL_C[2]], F) + ro * axe - COU) + COU) for s in (-1, 1)]
    if geste == 'torche' and gk > 0:                   # fx.closeup y accroche le faisceau
        pl, dl = mains.lampe(mains.placer(geste, gk, gc, R, rotation(round(tyaw, 3), 0, 0), COU))
        a, b_ = projeter(g, pl), projeter(g, pl + dl)
        img.lampe = (a[0], a[1], math.atan2(b_[1] - a[1], b_[0] - a[0]))
    return img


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
