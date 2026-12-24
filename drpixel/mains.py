"""Les bras et les mains du docteur dans les gros plans : une main articulée sculptée comme le visage (voir sculpt.py) et
les gestes tout prêts. Un épisode ne l'appelle pas : il écrit fx.closeup(..., geste='lunettes', gk=0..1).

Unité : une demi-largeur de tête. Repère d'une main : poignet à l'origine, doigts vers +y, pouce vers +x, dos vers +z."""
import math
import numpy as np
from sculpt import F, fondre as _min, boule as _boule, oeuf as _oeuf, tige as _tige, bloc

# doigts : index, majeur, annulaire, auriculaire
_BASE = ((.250, .80), (.083, .84), (-.083, .81), (-.245, .72))
_RAY = (.106, .110, .104, .092)
_LONG = ((.35, .24, .19), (.39, .27, .20), (.36, .25, .19), (.27, .19, .16))

# une pose = 4 doigts (flexion des 3 phalanges, en radians), écart, et les deux directions du pouce
_plie, _droit = (1.42, 1.55, .85), (.05, .08, .06)
POSES = {
    'poing':  dict(doigts=(_plie,) * 4, ecart=0.0, pouce=((.10, .62, -.78), (-.62, .42, -.66))),
    'index':  dict(doigts=(_droit, _plie, _plie, _plie), ecart=0.0, pouce=((.12, .66, -.74), (-.60, .50, -.62))),
    'plate':  dict(doigts=((.10, .14, .10), (.06, .12, .08), (.10, .14, .10), (.16, .20, .12)), ecart=.07, pouce=((.72, .66, -.20), (.40, .90, -.16))),
    'souple': dict(doigts=((.30, .42, .30), (.36, .48, .32), (.44, .52, .34), (.54, .56, .36)), ecart=.03, pouce=((.60, .74, -.30), (.24, .93, -.28))),
    'prise':  dict(doigts=((1.02, 1.12, .72), (1.06, 1.14, .74), (1.10, 1.14, .74), (1.14, 1.10, .72)), ecart=.0, pouce=((.42, .62, -.66), (-.08, .58, -.80))),
    'pince':  dict(doigts=((.62, .74, .30), (.86, .95, .45), (1.05, 1.10, .60), (1.16, 1.15, .65)), ecart=.0, pouce=((.34, .74, -.58), (.02, .88, -.47))),
}


def _unit(v):
    v = np.array(v, F)
    return v / np.linalg.norm(v)


def repere(doigts, dos):
    """Matrice d'une main : direction des doigts et direction (approchée) du dos de la main."""
    y = _unit(doigts)
    z = np.array(dos, F); z = _unit(z - y * float(z @ y))
    x = np.cross(y, z)
    return np.stack([x, y, z], 1).astype(F)


def main(p, M, W, cote, pose):
    """[(distance, 'peau' ou 'ongle')] pour les points p (3, n) ; cote = 1 ou -1 (main gauche ou droite, pouce de l'autre côté)."""
    q = M.T @ (p - W[:, None])
    x, y, z = q[0] * cote, q[1], q[2]
    paume = bloc(x, y, z, (0, .42, .01), (.325, .40, .135), .125)
    paume = _min(paume, _tige(x, y, z, (0, 0, 0), (0, .14, 0), .19, .215), .16)
    paume = _min(paume, _oeuf(x, y, z, (.19, .24, -.10), (.19, .30, .15)), .10)
    doigts, ongles = None, None
    for i in range(4):
        (bx, by), r, (l1, l2, l3) = _BASE[i], _RAY[i], _LONG[i]
        a1, a2, a3 = pose['doigts'][i]
        e = pose['ecart'] * (1.5 - i)
        p0 = np.array([bx, by, .0], F)
        d1 = _unit((math.sin(e), math.cos(a1) * math.cos(e), -math.sin(a1)))
        p1 = p0 + l1 * d1
        d2 = _unit((math.sin(e) * .8, math.cos(a1 + a2), -math.sin(a1 + a2)))
        p2 = p1 + l2 * d2
        d3 = _unit((math.sin(e) * .6, math.cos(a1 + a2 + a3), -math.sin(a1 + a2 + a3)))
        p3 = p2 + l3 * d3
        f = np.minimum(_tige(x, y, z, p0 - d1 * .12, p1, r * 1.04, r), np.minimum(_tige(x, y, z, p1, p2, r, r * .95), _tige(x, y, z, p2, p3, r * .95, r * .82)))
        f = _min(f, _boule(x, y, z, p1, r * 1.04), .02)
        doigts = f if doigts is None else np.minimum(doigts, f)
        dos = _unit(np.cross(d3, (1, 0, 0)) * -1)
        if dos[2] < 0 and a1 + a2 + a3 < 1.2:
            dos = -dos
        dos = np.array([0, math.sin(a1 + a2 + a3), math.cos(a1 + a2 + a3)], F)
        o = _oeuf(x, y, z, p3 - d3 * .02 + dos * r * .60, (r * .62, r * .62, r * .62))
        ongles = o if ongles is None else np.minimum(ongles, o)
    t1, t2 = (_unit(v) for v in pose['pouce'])
    b0 = np.array([.20, .16, -.06], F); b1 = b0 + .36 * t1; b2 = b1 + .27 * t2
    pouce = np.minimum(_tige(x, y, z, b0, b1, .135, .116), _tige(x, y, z, b1, b2, .116, .096))
    chair = np.minimum(_min(paume, doigts, .045), _min(paume, pouce, .07))
    # plis des phalanges sur le dos des doigts
    return [(chair, 'peau'), (ongles, 'ongle')]


# ============================================================ gestes
# W : poignet à l'arrivée ; doigts, dos : orientation de la main ; E : coude (repère du buste).
# tete=True : la main touche le visage, donc elle le suit quand il tourne. Tout est décrit pour la main de droite (à l'image).
GESTES = {
    # il remonte ses lunettes du bout de l'index (elles glissent d'abord : gk 0..0.6 = la main arrive, 0.6..1 = elle pousse)
    'lunettes': dict(pose='index', tete=True, W=(.80, -1.60, 1.16), doigts=(-.18, .97, .04), dos=(.30, .06, .95), E=(1.80, -3.95, .45), proche=True),
    # la main devant la bouche
    'bouche':   dict(pose='plate', tete=True, W=(1.10, -1.52, 1.02), doigts=(-.88, .46, .16), dos=(.40, .10, .91), E=(1.85, -3.55, .80)),
    # il réfléchit, le menton entre le pouce et l'index
    'menton':   dict(pose='pince', tete=True, W=(.62, -2.30, 1.02), doigts=(-.34, .92, .18), dos=(.52, .05, .85), E=(1.65, -3.95, .85)),
    # attention ! l'index levé
    'doigt':    dict(pose='index', tete=False, W=(1.30, -2.36, 1.20), doigts=(.06, .99, .06), dos=(.55, .0, -.83), E=(1.75, -3.95, .45)),
    # lampe torche à hauteur d'épaule, braquée devant lui
    'torche':   dict(pose='prise', tete=False, W=(.34, -2.30, 1.42), doigts=(-.10, .96, .16), dos=(-.44, -.14, .88), E=(1.50, -3.95, .70), objet='torche'),
    # il lit une fiche tenue devant lui
    'fiche':    dict(pose='prise', tete=False, W=(1.52, -3.62, 1.10), doigts=(-.62, .70, .36), dos=(.62, -.05, .78), E=(2.05, -4.7, .35), objet='fiche'),
    # il s'essuie le front du dos de la main
    'front':    dict(pose='souple', tete=True, W=(1.46, .02, .74), doigts=(-.90, .40, .16), dos=(.30, .24, .92), E=(2.20, -2.55, .55), proche=True),
}
GLISSE = .15                                       # de combien les lunettes descendent sur son nez avant le geste


def placer(nom, k, cote, R, T, cou, ouvre=None):
    """Position du bras pour le geste `nom` à la progression k (0 = hors champ, 1 = en place)."""
    g = GESTES[nom]
    m = np.array([cote, 1, 1], F)
    W, E = np.array(g['W'], F) * m, np.array(g['E'], F) * m
    M = repere(np.array(g['doigts'], F) * m, np.array(g['dos'], F) * m)
    kk = min(1.0, k / .6) if nom == 'lunettes' else k
    if nom == 'lunettes':                          # il pousse les derniers millimètres
        W = W - np.array([0, GLISSE * (1 - max(0.0, (k - .6) / .4)), 0], F)
    W = W + np.array([.45 * cote, -2.9, -.15], F) * (1 - kk) ** 1.5
    if g['tete']:
        W, M = R @ (W - cou) + cou, R @ M
    else:
        W, M = T @ W, T @ M
    return dict(W=W, M=M.astype(F), E=T @ E, S=T @ np.array([1.52 * cote, -2.42, -.40], F), pose=POSES[g['pose']], objet=g.get('objet'), cote=cote, T=T, k=kk)


def bras(p, b):
    """[(distance, matière)] : main, manche de blouse et objet tenu."""
    x, y, z = p
    W, E, S = b['W'], b['E'], b['S']
    out = main(p, b['M'], W, b['cote'], b['pose'])
    ax = E - W; n = float(np.linalg.norm(ax)); ax = ax / n
    le = (p - W[:, None]); h = (le * ax[:, None]).sum(0)                              # distance le long de l'avant-bras
    pli = .022 * np.sin(h * 11 + 1.2 * np.sin(h * 5)) * np.clip((h - .55) / .5, 0, 1)
    out[0] = (_min(out[0][0], _tige(x, y, z, W, W + ax * .40, .19, .18), .10), 'peau')
    m = _tige(x, y, z, W + ax * .10, E, .335, .47) + pli
    m = np.maximum(m, .20 - h)                                                        # poignet de la manche coupé net
    m = np.minimum(m, np.maximum(_tige(x, y, z, W + ax * .20, W + ax * .42, .365), np.abs(h - .33) - .13))
    m = _min(m, _tige(x, y, z, E, S, .47, .46), .16)
    out.append((m, 'manche'))
    if b['objet'] == 'torche':
        q = b['M'].T @ le
        u, v, w = q[0] * b['cote'], q[1] - .66, q[2] + .27
        r = np.sqrt(v * v + w * w)
        corps = np.maximum(r - .150 - .012 * np.sign(np.sin(u * 40)) * (u < .25), np.maximum(-.70 - u, u - .55))
        tete = np.maximum(r - np.interp(u, (.45, .72, .98), (.150, .265, .285)), np.maximum(.45 - u, u - .98))
        out.append((np.minimum(corps, tete), 'objet'))
        out.append((np.maximum(r - .245, np.abs(u - .985) - .02), 'lampe'))
    elif b['objet'] == 'fiche':
        c = b['T'] @ np.array([.30 * b['cote'], -3.02, 1.52], F)
        Rf = b['T'] @ repere((0, .86, .50), (0, -.50, .86))
        q = Rf.T @ (p - c[:, None])
        out.append((bloc(q[0], q[1], q[2], (0, 0, 0), (.98, .74, .035), .03), 'planche'))
        out.append((bloc(q[0], q[1], q[2], (0, .02, -.06), (.88, .70, .03), .01), 'papier'))
        out.append((bloc(q[0], q[1], q[2], (0, .74, .0), (.30, .09, .09), .04), 'objet'))
    return out


def lampe(b):
    """Centre de la lampe torche et direction du faisceau (repère de l'image)."""
    c = b['cote']
    return b['W'] + b['M'] @ np.array([1.0 * c, .66, -.27], F), b['M'] @ np.array([c, 0, 0], F)
