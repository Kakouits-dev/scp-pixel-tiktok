"""Les mains dans les gros plans, dessinées à plat comme le visage (voir face.py) : une paume, quatre doigts, un pouce, une manche.
Un épisode ne l'appelle pas : il écrit fx.closeup(..., geste='lunettes', gk=0..1).

Les points d'un geste sont donnés autour d'une ancre (le verre, la bouche, le menton...), en demi-largeurs de tête, x vers la droite
et y vers le HAUT, pour un personnage tourné vers la droite. Un doigt = (points de la base au bout, rayons, ongle visible ?)."""
import math
import numpy as np

GLISSE = .15                                       # de combien les lunettes descendent sur son nez avant le geste
GESTES = {
    # il remonte ses lunettes du bout de l'index (elles glissent d'abord : gk 0..0.6 = la main arrive, 0.6..1 = elle pousse)
    'lunettes': dict(ancre='verre', proche=True, poignet=(.08, -1.98), coude=(-1.10, -3.90),
                     paume=[(-.17, -.78), (.10, -.86), (.42, -.90), (.66, -1.04), (.72, -1.30), (.62, -1.62), (.46, -1.88), (.36, -2.16), (-.20, -2.16), (-.32, -1.84), (-.38, -1.46), (-.32, -1.04)],
                     doigts=[([(.05, -1.00), (.03, -.50), (.0, -.06)], [.135, .118, .095], True), ([(.31, -.92), (.35, -1.08), (.31, -1.30)], [.120, .118, .105], False),
                             ([(.51, -1.00), (.53, -1.16), (.47, -1.36)], [.112, .110, .098], False), ([(.65, -1.14), (.65, -1.28), (.59, -1.46)], [.095, .092, .082], False)],
                     pouce=([(-.18, -1.62), (-.42, -1.34), (-.60, -1.02)], [.140, .120, .090], False)),
    # la main devant la bouche
    'bouche': dict(ancre='bouche', poignet=(1.16, -.80), coude=(1.66, -3.20),
                   paume=[(.46, .20), (.76, .24), (1.08, .08), (1.30, -.22), (1.42, -.58), (1.44, -.98), (1.00, -1.04), (.80, -.78), (.52, -.50)],
                   doigts=[([(.60, -.40), (.28, -.42), (-.08, -.46)], [.095, .092, .076], True), ([(.66, -.23), (.28, -.22), (-.24, -.27)], [.108, .102, .084], True),
                           ([(.68, -.05), (.30, -.02), (-.30, -.06)], [.110, .106, .088], True), ([(.66, .12), (.30, .17), (-.20, .13)], [.106, .100, .084], True)],
                   pouce=([(1.04, .02), (.90, .30), (.70, .50)], [.125, .115, .090], True)),
    # il réfléchit, le menton entre le pouce et l'index
    'menton': dict(ancre='menton', poignet=(.66, -1.00), coude=(1.30, -3.20),
                   paume=[(.02, .02), (.32, .06), (.62, -.04), (.84, -.26), (.94, -.58), (.92, -.98), (.86, -1.26), (.42, -1.22), (.30, -.96), (.04, -.66), (-.08, -.30)],
                   doigts=[([(.74, -.66), (.48, -.62), (.26, -.66)], [.090, .090, .078], False), ([(.80, -.46), (.48, -.40), (.18, -.45)], [.104, .102, .088], False),
                           ([(.78, -.25), (.44, -.17), (.10, -.21)], [.110, .108, .092], False), ([(.66, -.06), (.34, .05), (.00, .02)], [.108, .104, .086], False)],
                   pouce=([(.16, -.78), (-.06, -.42), (-.13, -.02)], [.120, .112, .088], True)),
    # attention ! l'index levé
    'doigt': dict(ancre='buste', poignet=(1.72, -2.46), coude=(1.92, -4.60),
                  paume=[(1.42, -1.56), (1.72, -1.50), (2.02, -1.56), (2.18, -1.80), (2.14, -2.16), (2.00, -2.44), (2.00, -2.70), (1.46, -2.70), (1.44, -2.42), (1.34, -2.12), (1.32, -1.78)],
                  doigts=[([(1.52, -1.74), (1.55, -1.20), (1.58, -.84)], [.128, .116, .096], False), ([(1.77, -1.60), (1.79, -1.78), (1.77, -1.98)], [.112, .112, .098], False),
                          ([(1.94, -1.64), (1.96, -1.80), (1.93, -2.00)], [.106, .104, .092], False), ([(2.08, -1.76), (2.09, -1.88), (2.06, -2.04)], [.090, .088, .078], False)],
                  pouce=([(1.42, -2.28), (1.58, -2.12), (1.86, -2.12)], [.125, .115, .090], True)),
    # lampe torche à hauteur d'épaule, braquée devant lui
    'torche': dict(ancre='buste', poignet=(1.34, -2.62), coude=(1.72, -4.60), objet='torche',
                   paume=[(.86, -1.98), (1.24, -1.92), (1.66, -1.98), (1.74, -2.30), (1.62, -2.60), (1.60, -2.86), (1.06, -2.86), (1.04, -2.60), (.88, -2.34)],
                   doigts=[([(1.58, -1.70), (1.60, -1.90), (1.55, -2.16)], [.095, .095, .082], False), ([(1.38, -1.64), (1.40, -1.88), (1.36, -2.18)], [.106, .106, .092], False),
                           ([(1.17, -1.62), (1.18, -1.88), (1.15, -2.20)], [.110, .110, .094], False), ([(.96, -1.66), (.96, -1.90), (.94, -2.18)], [.106, .104, .090], False)], pouce=None),
    # il lit une fiche tenue devant lui
    'fiche': dict(ancre='buste', poignet=(2.42, -4.05), coude=(2.70, -5.20), objet='fiche',
                  paume=[(2.02, -3.42), (2.34, -3.36), (2.70, -3.60), (2.86, -4.0), (2.74, -4.40), (2.20, -4.40), (2.02, -4.0)],
                  doigts=[([(2.46, -3.92), (2.12, -3.86), (1.86, -3.90)], [.115, .108, .090], False)],
                  pouce=([(2.50, -3.66), (2.10, -3.56), (1.72, -3.62)], [.140, .125, .098], True)),
    # il s'essuie le front du dos de la main
    'front': dict(ancre='front', proche=True, poignet=(-1.34, -.18), coude=(-1.95, -2.70),
                  paume=[(-.50, .34), (-.86, .36), (-1.22, .20), (-1.46, -.06), (-1.62, -.40), (-1.22, -.62), (-.94, -.42), (-.60, -.36)],
                  doigts=[([(-.60, -.24), (-.28, -.26), (.04, -.34)], [.090, .088, .074], False), ([(-.66, -.09), (-.26, -.08), (.16, -.17)], [.106, .102, .086], False),
                          ([(-.66, .09), (-.26, .11), (.22, .02)], [.110, .106, .088], False), ([(-.62, .25), (-.24, .29), (.16, .20)], [.104, .100, .084], False)],
                  pouce=([(-1.08, -.34), (-.86, -.56), (-.60, -.62)], [.115, .105, .084], False)),
}


def ancre(D, nom):
    """Le point du dessin que la main vient toucher."""
    P, q = D.P, D.q
    ou = GESTES[nom]['ancre']
    if ou == 'verre' and D.verre:
        _, cx, cy, hw, hh = D.verre[-1]
        return cx - hw + .08, cy - .10
    if ou in ('verre', 'front'):
        return P.t([(-.44, .66 if ou == 'front' else 0)], [(.30, .68 if ou == 'front' else 0)], .9)[0][:2]
    if ou == 'bouche':
        return D.c_bouche
    if ou == 'menton':
        y = -1.33 + .17 * q['fin']
        return P.t([(-.02, y)], [(.44, y)], .4)[0][:2]
    return .06 * P.ub, 0.0


def dessiner(D, nom, k, c, M):
    """Pose la main (et ce qu'elle tient) sur le dessin D. k = 0..1, c = -1 si elle vient de l'autre côté ; M = matières."""
    g, T = GESTES[nom], D.T
    kk = min(1.0, k / .6) if nom == 'lunettes' else k
    r = (1 - kk) ** 1.5
    cote = (-1 if g.get('proche') else 1) * c
    ax, ay = ancre(D, nom)
    ax, ay = ax + .45 * cote * r, ay - 2.9 * r
    A = lambda pts: [(ax + p[0] * c, ay + p[1]) for p in pts]
    if g.get('objet') == 'torche':
        _torche(D, A, M)
    if g.get('objet') == 'fiche':
        _fiche(D, A, M)
    paume = T.forme(A(g['paume']))
    dg = [(T.ruban(A(p), ra), A(p), ra, on) for p, ra, on in g['doigts']]
    if g['pouce']:
        p, ra, on = g['pouce']
        dg.append((T.ruban(A(p), ra), A(p), ra, on))
    tout = paume.copy()
    for m, *_ in dg:
        tout |= m
    T.portee(tout, -.10 * np.sign(D.L[0]) if abs(D.L[0]) > .05 else 0, -.12, T.M > 0)
    T.poser(tout, M['main'])
    T.ombre(paume, .16)
    # manche, avec son revers au poignet
    W, E = A([g['poignet'], g['coude']])
    n = math.hypot(E[0] - W[0], E[1] - W[1]); dx, dy = (E[0] - W[0]) / n, (E[1] - W[1]) / n
    pt = lambda t, l: (W[0] + dx * t - dy * l, W[1] + dy * t + dx * l)
    ma = T.poser(T.forme([pt(.10, -.36) + (1,), pt(.10, .36) + (1,), pt(.60, .40), pt(n, .54) + (1,), pt(n, -.54) + (1,), pt(.60, -.40)]), M['manche'])
    T.ombre(ma, .20)
    for t in (.70, 1.15, 1.70):
        T.ton(T.ruban([pt(t, -.36), pt(t + .12, -.05), pt(t + .02, .20)], [.0, .036, .0]), 'O', ma)
    re = T.poser(T.forme([pt(.06, -.40) + (1,), pt(.02, 0), pt(.06, .40) + (1,), pt(.36, .41) + (1,), pt(.32, 0), pt(.36, -.41) + (1,)]), M['manche'], 'B', 'D')
    T.ombre(re, .12)
    # les doigts, l'un sur l'autre
    for i, (m, p, ra, on) in enumerate(dg):
        b = (_gonfle(m) & ~m) & tout & (T.M == M['main'])
        T.V[b] = np.minimum(T.V[b], T.nv['D'])
        T.M[m] = M['main']; T.V[m] = T.nv['B']
        T.ombre(m, .075)
        (x0, y0), (x1, y1) = p[-2][:2], p[-1][:2]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        if on:                                     # ongle
            z = T.ovale(x1 - ux * .01, y1 - uy * .01, ra[-1] * .80, ra[-1] * .56, math.atan2(uy, ux)) & m
            T.M[z] = M['ongle']; T.V[z] = T.nv['L']
        else:                                      # pli de la phalange
            z = T.ovale((p[0][0] + p[1][0]) / 2 + .02, (p[0][1] + p[1][1]) / 2 + .03, ra[0] * .42, ra[0] * .34) & m
            T.ton(z, 'L', T.V >= T.nv['B'])
    D.devant_verre |= tout | ma | re
    return tout


def _gonfle(m):
    o = m.copy()
    o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    return o


def _torche(D, A, M):
    T = D.T
    c = T.poser(T.masque(np.array(A([(.46, -1.76), (1.86, -1.76), (1.86, -2.06), (.46, -2.06)]))), M['objet'])
    T.ton(T.masque(np.array(A([(.46, -1.96), (1.86, -1.96), (1.86, -2.06), (.46, -2.06)]))), 'D', c)
    for x in (.56, .66, .76):
        D.trait(A([(x, -1.76), (x, -2.06)]), 'D', c)
    t = T.poser(T.masque(np.array(A([(1.84, -1.74), (2.12, -1.62), (2.40, -1.60), (2.40, -2.22), (2.12, -2.20), (1.84, -2.08)]))), M['objet'])
    T.ton(T.masque(np.array(A([(1.84, -1.98), (2.12, -2.04), (2.40, -2.06), (2.40, -2.22), (2.12, -2.20), (1.84, -2.08)]))), 'D', t)
    x, y = A([(2.40, -1.91)])[0]
    v = T.poser(T.ovale(x, y, .07, .28), M['lampe'], 'H')
    D.lampe = (x, y)
    D.devant_verre |= c | t | v


def _fiche(D, A, M):
    """Un porte-documents vu de dos, sa pince et la feuille qui dépasse."""
    T = D.T
    f = T.poser(T.masque(np.array(A([(.16, -2.94), (2.18, -2.64), (2.30, -3.4), (.10, -3.6)]))), M['papier'], 'L')
    p = T.poser(T.masque(np.array(A([(.08, -3.06), (2.28, -2.74), (2.62, -4.90), (-.34, -4.90)]))), M['planche'])
    T.ton(T.masque(np.array(A([(.08, -3.06), (2.28, -2.74), (2.29, -2.80), (.07, -3.12)]))), 'L', p)
    T.ombre(p, .20)
    k = T.poser(T.masque(np.array(A([(.94, -2.76), (1.62, -2.66), (1.68, -3.02), (.99, -3.12)]))), M['objet'], 'L')
    T.ton(T.masque(np.array(A([(.98, -3.02), (1.67, -2.92), (1.68, -3.02), (.99, -3.12)]))), 'O', k)
    T.poser(T.masque(np.array(A([(1.14, -2.62), (1.44, -2.57), (1.46, -2.72), (1.16, -2.76)]))), M['objet'], 'B')
    D.devant_verre |= p
