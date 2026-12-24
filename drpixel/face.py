"""Les visages de la série, dessinés à plat en pixel art (2D), pour tous les plans où on voit quelqu'un de près.

Chaque personnage est une marionnette de papier découpé : des contours tracés à la main (vus de face et de trois quarts), remplis
de 3 ou 4 tons francs, sans dégradé ni trame, sur une grille de gros pixels. Tourner la tête fait glisser les morceaux ; l'humeur
déplace sourcils, paupières et bouche ; la lumière de la scène choisit les tons et pose des liserés.

On ne dessine jamais le docteur à la main dans un épisode. On passe par :
  fx.closeup(...)       plan complet : décor flou derrière, lumière, expression, respiration, regard (à préférer)
  chars.portrait(...)   buste simple, à poser soi-même sur une image
  face.visage(...)      l'outil de base, si un plan demande un réglage particulier
Unité des dessins : une demi-largeur de tête ; x vers la droite, y vers le HAUT, (0, 0) = entre les yeux.
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, label
from lib import clamp, outline
import mains
from sculpt import F, rampe

# ============================================================ matières et palettes (du plus sombre au plus clair)
(PEAU, ROSE, CHEVEUX, GRIS, POIL, MONTURE, ARGENT, MIROIR, BANDEAU, LEVRE, BOUCHE, DENTS, BLOUSE, TUNIQUE, TUBE,
 BADGE, CROIX, ACIER, OEIL, IRIS, PUPILLE, CILS, CASQUE, GILET, HOUPPE,
 MAIN, ONGLE, LAMPE, PLANCHE, PAPIER, TISSU, LIN, CORNE) = range(1, 34)

# chaque palette va du trait à l'éclat : 0-1 trait, 2 creux, 3 ombre, 4 couleur de base, 5 clair, 6 éclat
RAMPES = {
    PEAU: [(58, 28, 44), (104, 54, 58), (154, 90, 76), (198, 132, 98), (236, 184, 140), (250, 212, 176), (255, 234, 206)],
    ROSE: [(58, 28, 44), (108, 50, 58), (164, 82, 76), (206, 114, 94), (240, 160, 128), (252, 194, 162), (255, 226, 204)],
    CHEVEUX: [(28, 24, 36), (48, 40, 48), (74, 62, 64), (100, 86, 82), (134, 120, 113), (170, 157, 148), (208, 198, 186)],
    GRIS: [(34, 32, 46), (66, 62, 74), (104, 98, 106), (146, 140, 146), (190, 184, 186), (222, 218, 216), (246, 244, 240)],
    POIL: [(32, 22, 32), (56, 40, 44), (74, 54, 52), (96, 72, 64), (126, 98, 84), (160, 132, 112), (196, 170, 146)],
    MONTURE: [(14, 12, 24), (18, 16, 30), (22, 20, 36), (26, 24, 42), (34, 31, 50), (74, 72, 104), (124, 126, 162)],
    ARGENT: [(40, 44, 68), (84, 92, 122), (120, 130, 160), (166, 176, 200), (214, 221, 234), (240, 244, 250), (255, 255, 255)],
    MIROIR: [(40, 62, 104), (56, 88, 142), (74, 118, 176), (104, 160, 212), (150, 204, 240), (200, 234, 255), (252, 254, 255)],
    BANDEAU: [(18, 16, 28), (24, 22, 36), (32, 32, 46), (42, 42, 58), (56, 58, 76), (78, 84, 104), (112, 120, 142)],
    LEVRE: [(82, 34, 48), (106, 46, 56), (138, 68, 68), (168, 92, 80), (196, 118, 98), (222, 150, 124), (242, 184, 156)],
    BOUCHE: [(28, 8, 22), (44, 12, 28), (60, 16, 32), (84, 22, 40), (124, 34, 52), (170, 62, 72), (206, 98, 100)],
    DENTS: [(120, 110, 130), (150, 140, 156), (184, 176, 184), (214, 208, 208), (240, 236, 228), (250, 248, 240), (255, 255, 250)],
    BLOUSE: [(58, 62, 96), (88, 98, 134), (138, 150, 180), (188, 198, 220), (238, 241, 248), (252, 253, 255), (255, 255, 255)],
    TUNIQUE: [(10, 40, 56), (14, 56, 72), (18, 76, 88), (26, 106, 112), (40, 148, 146), (76, 186, 176), (128, 218, 204)],
    TUBE: [(16, 16, 28), (26, 26, 40), (38, 40, 56), (52, 55, 72), (74, 80, 100), (112, 120, 144), (160, 170, 194)],
    BADGE: [(88, 96, 130), (120, 128, 158), (160, 168, 192), (200, 206, 222), (240, 242, 248), (252, 252, 255), (255, 255, 255)],
    CROIX: [(92, 16, 36), (120, 22, 42), (150, 28, 48), (184, 36, 54), (222, 54, 66), (240, 86, 90), (252, 130, 126)],
    ACIER: [(40, 44, 68), (62, 68, 96), (92, 100, 130), (138, 148, 176), (190, 200, 218), (228, 234, 244), (252, 253, 255)],
    OEIL: [(70, 66, 98), (104, 102, 134), (144, 146, 174), (186, 192, 212), (238, 241, 246), (252, 253, 255), (255, 255, 255)],
    IRIS: [(20, 36, 50), (24, 48, 62), (30, 66, 78), (38, 92, 100), (52, 128, 132), (92, 178, 172), (150, 216, 204)],
    PUPILLE: [(10, 8, 18), (12, 10, 20), (14, 12, 24), (16, 14, 26), (18, 16, 28), (22, 20, 34), (30, 28, 44)],
    CILS: [(24, 14, 26), (30, 18, 30), (34, 20, 32), (38, 22, 34), (44, 26, 38), (56, 34, 44), (70, 44, 52)],
    CASQUE: rampe((62, 74, 104), 7), GILET: rampe((50, 52, 64), 7, eclat=.18),
}
RAMPES.update({HOUPPE: RAMPES[CHEVEUX], MAIN: RAMPES[PEAU], ONGLE: RAMPES[ROSE],
               LAMPE: [(255, 236, 180), (255, 250, 226), (255, 255, 250)], PLANCHE: rampe((150, 104, 66), 7, eclat=.25),
               TISSU: rampe((92, 128, 104), 7, eclat=.22), LIN: rampe((222, 210, 182), 7, eclat=.5), CORNE: rampe((206, 174, 130), 7, eclat=.45),
               PAPIER: [(120, 122, 146), (150, 152, 172), (180, 182, 196), (212, 212, 218), (244, 243, 236), (253, 252, 247), (255, 255, 252)]})

# Qui voit-on ? Le docteur par défaut ; un agent de la Fondation, ou un personnage fait avec personne(...).
DOCTEUR = dict(lunettes=True, miroir=True, moustache=True, casque=False, nez=1.0, coiffure='docteur', chapeau=False, bois=False,
               fin=0.0, yeux=1.0, cils=0.0, sourcil=1.0, levres=1.0, barbe=1.0, rides=1.0, tenue='blouse')
AGENT = {**DOCTEUR, **dict(lunettes=False, miroir=False, moustache=False, casque=True, nez=.82, barbe=.6, rides=.4)}


# ============================================================ tracé
SUR = 4                                            # finesse du calcul des contours (chaque gros pixel est rempli s'il est couvert à moitié)


def _catmull(p0, p1, p2, p3, n):
    d = lambda a, b: max(1e-3, math.hypot(b[0] - a[0], b[1] - a[1])) ** .5
    t1 = d(p0, p1); t2 = t1 + d(p1, p2); t3 = t2 + d(p2, p3)
    out = []
    for i in range(n):
        t = t1 + (t2 - t1) * i / n
        a = lambda pa, pb, ta, tb: ((tb - t) / (tb - ta) * pa[0] + (t - ta) / (tb - ta) * pb[0], (tb - t) / (tb - ta) * pa[1] + (t - ta) / (tb - ta) * pb[1])
        A1, A2, A3 = a(p0, p1, 0, t1), a(p1, p2, t1, t2), a(p2, p3, t2, t3)
        out.append(a(a(A1, A2, 0, t2), a(A2, A3, t1, t3), t1, t2))
    return out


@lru_cache(maxsize=4096)
def _courbe(pts, ferme, n):
    P, vif = [p[:2] for p in pts], [len(p) > 2 for p in pts]
    if ferme and not any(vif):
        Q = [P[-1]] + P + P[:2]; out = []
        for i in range(len(P)):
            out += _catmull(*Q[i:i + 4], n)
        return np.array(out)
    if ferme:
        i = vif.index(True); P, vif = P[i:] + P[:i] + [P[i]], vif[i:] + vif[:i] + [True]
    vif[0] = vif[-1] = True
    out, i = [], 0
    while i < len(P) - 1:
        j = i + 1
        while not vif[j]:
            j += 1
        r = P[i:j + 1]
        if len(r) == 2:
            out += [(r[0][0] + (r[1][0] - r[0][0]) * k / n, r[0][1] + (r[1][1] - r[0][1]) * k / n) for k in range(n)]
        else:
            Q = [(2 * r[0][0] - r[1][0], 2 * r[0][1] - r[1][1])] + r + [(2 * r[-1][0] - r[-2][0], 2 * r[-1][1] - r[-2][1])]
            for k in range(len(r) - 1):
                out += _catmull(*Q[k:k + 4], n)
        i = j
    return np.array(out + [P[-1]])


def courbe(pts, ferme=True, n=6):
    """Courbe douce passant par les points (x, y) ; un point (x, y, 1) est un angle vif."""
    return _courbe(tuple((round(float(p[0]), 4), round(float(p[1]), 4)) + ((1,) if len(p) > 2 and p[2] else ()) for p in pts), ferme, n)


def _decale(m, dx, dy):
    """Décale un masque ; une forme coupée par le bord de l'image est supposée continuer dehors."""
    dx, dy = int(round(dx)), int(round(dy))
    h, w = m.shape
    return m[np.clip(np.arange(h) - dy, 0, h - 1)][:, np.clip(np.arange(w) - dx, 0, w - 1)]


def _gonfle(m, coins=False):
    o = m.copy()
    o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    if coins:
        o[1:, 1:] |= m[:-1, :-1]; o[:-1, :-1] |= m[1:, 1:]; o[1:, :-1] |= m[:-1, 1:]; o[:-1, 1:] |= m[1:, :-1]
    return o


def _lisse(m):
    """Retire les pixels qui dépassent tout seuls et bouche les encoches d'un pixel."""
    v = np.zeros(m.shape, np.int8)
    v[1:] += m[:-1]; v[:-1] += m[1:]; v[:, 1:] += m[:, :-1]; v[:, :-1] += m[:, 1:]
    return (m & (v > 1)) | (~m & (v > 3)) if m.sum() > 12 else m


def _sans_miettes(m, mini=4):
    """Retire les petits morceaux détachés (bouts de mèches trop fins pour la grille)."""
    lab, n = label(m, np.ones((3, 3), int))
    return m if n < 2 else m & (np.bincount(lab.ravel()) >= mini)[lab]


class Toile:
    """La grille de gros pixels. On y pose des formes pleines ; chaque pixel retient sa matière (M) et son ton (V)."""

    def __init__(self, w, h, s, ox, oy, ton, lum):
        self.w, self.h, self.s, self.ox, self.oy, self.nv, self.lum = w, h, s, ox, oy, ton, lum
        self.M, self.V = np.zeros((h, w), np.uint8), np.zeros((h, w), F)
        self.touches = []                          # retouches de couleur posées à la fin : [masque, fonction(rgb, masque)]

    # ---- masques
    def masque(self, poly):
        X, Y = self.ox + poly[:, 0] * self.s, self.oy - poly[:, 1] * self.s
        x0, x1 = max(0, int(X.min()) - 1), min(self.w, int(X.max()) + 2)
        y0, y1 = max(0, int(Y.min()) - 1), min(self.h, int(Y.max()) + 2)
        m = np.zeros((self.h, self.w), bool)
        if x1 <= x0 or y1 <= y0:
            return m
        im = Image.new('L', ((x1 - x0) * SUR, (y1 - y0) * SUR))
        ImageDraw.Draw(im).polygon(list(zip((X - x0) * SUR, (Y - y0) * SUR)), fill=255)
        m[y0:y1, x0:x1] = np.asarray(im).reshape(y1 - y0, SUR, x1 - x0, SUR).mean((1, 3)) > 127
        return _lisse(m)

    def forme(self, pts, n=6):
        return self.masque(courbe(pts, True, n))

    def ovale(self, x, y, rx, ry=None, rot=0.0, n=40):
        ry = rx if ry is None else ry
        a = np.linspace(0, math.tau, n, endpoint=False)
        u, v = rx * np.cos(a), ry * np.sin(a)
        return self.masque(np.stack([x + u * math.cos(rot) - v * math.sin(rot), y + u * math.sin(rot) + v * math.cos(rot)], 1))

    def ruban(self, pts, r, n=8):
        """Trait épais et souple ; r = rayon, ou liste de rayons du début à la fin (0 = pointe)."""
        c = courbe(pts, False, n)
        r = [r, r] if np.isscalar(r) else list(r)
        pas = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))]); pas /= max(1e-6, pas[-1])
        rr = np.interp(pas, np.linspace(0, 1, len(r)), r)
        d = np.gradient(c, axis=0); d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)[:, None]
        nrm = np.stack([-d[:, 1], d[:, 0]], 1) * rr[:, None]
        m = self.masque(np.concatenate([c + nrm, (c - nrm)[::-1]]))
        for i in (0, -1):
            if rr[i] * self.s > .8:
                m |= self.ovale(c[i][0], c[i][1], rr[i], n=16)
        return _sans_miettes(m)

    def fil(self, pts, ferme=False):
        """Trait d'un seul pixel, sans escalier double (« pixel perfect »)."""
        c = courbe(pts, ferme, 14)
        X, Y = np.floor(self.ox + c[:, 0] * self.s).astype(int), np.floor(self.oy - c[:, 1] * self.s).astype(int)
        ch = []
        for x, y in zip(X, Y):
            if ch and ch[-1] == (x, y):
                continue
            while ch and max(abs(x - ch[-1][0]), abs(y - ch[-1][1])) > 1:
                a, b = ch[-1]; k = max(abs(x - a), abs(y - b))
                ch.append((a + int(round((x - a) / k)), b + int(round((y - b) / k))))
            if not ch or ch[-1] != (x, y):
                ch.append((x, y))
        i = 1
        while i < len(ch) - 1:
            (a, b), (e, f) = ch[i - 1], ch[i + 1]
            if abs(a - e) == 1 and abs(b - f) == 1 and (ch[i][0] == a or ch[i][1] == b):
                del ch[i]
            else:
                i += 1
        m = np.zeros((self.h, self.w), bool)
        for x, y in ch:
            if 0 <= x < self.w and 0 <= y < self.h:
                m[y, x] = True
        return m

    # ---- pose
    def _couvre(self, m):
        for t in self.touches:
            t[0] = t[0] & ~m

    def poser(self, m, mat, ton='B', trait='T'):
        """Pose une forme pleine ; trait = ton du contour tracé tout autour, sur ce qui est derrière (None = pas de contour)."""
        if trait:
            r = _gonfle(m) & ~m & (self.M > 0)
            self.V[r] = np.minimum(self.V[r], self.nv[trait]); self._couvre(r)
        self.M[m] = mat; self.V[m] = self.nv[ton]; self._couvre(m)
        return m

    def ton(self, m, ton, sur=None):
        m = m if sur is None else m & sur
        self.V[m] = self.nv[ton]
        return m

    def ombre(self, m, k, ton='O', sur=None):
        """Ombre propre : le bord de la forme opposé à la lumière, sur une épaisseur k."""
        lx, ly = self.lum
        return self.ton(_sans_miettes(m & ~_decale(m, lx * k * self.s, -ly * k * self.s)), ton, sur)

    def eclat(self, m, k, ton='L', sur=None):
        """Le bord tourné vers la lumière."""
        lx, ly = self.lum
        return self.ton(_sans_miettes(m & ~_decale(m, -lx * k * self.s, ly * k * self.s)), ton, sur)

    def portee(self, m, dx, dy, sur, ton='O'):
        """Ombre portée d'une forme sur une autre (dy < 0 : vers le bas)."""
        z = _decale(m, dx * self.s, -dy * self.s) & sur & ~m
        self.V[z] = np.minimum(self.V[z], self.nv[ton])
        return z

    def teindre(self, m, col, k):
        c = np.array(col[:3], F)

        def f(rgb, m_):
            rgb[m_] = rgb[m_] * (1 - k) + c * k
        self.touches.append([m.copy(), f])

    def epurer(self, mats, mini=4):
        """Efface les miettes : tout petit îlot de ton perdu dans une grande surface de la même matière."""
        z = np.isin(self.M, mats)
        ton = np.where(z, self.M.astype(int) * 1000 + np.round(self.V * 999).astype(int), 0)
        for t in np.unique(ton[z]):
            lab, n = label(ton == t, np.ones((3, 3), int))
            for i in np.nonzero(np.bincount(lab.ravel(), minlength=n + 1)[1:] < mini)[0] + 1:
                m = lab == i
                v = _gonfle(m) & ~m & (self.M == self.M[m][0])
                if v.sum() > m.sum():
                    vals, k = np.unique(self.V[v], return_counts=True)
                    self.V[m] = vals[k.argmax()]

    # ---- couleurs
    def couleurs(self, pal, teinte):
        rgb = np.zeros((self.h, self.w, 3), F)
        for mat in np.unique(self.M):
            if mat:
                s = self.M == mat; r = np.array(pal[mat], F)
                n = np.clip((self.V[s] * 7).astype(int), 0, 6)                     # 7 tons, étalés sur la longueur de la palette
                rgb[s] = r[np.round(n / 6 * (len(r) - 1)).astype(int)]
        if teinte is not None:
            k = np.round(np.clip(self.V * 1.25, 0, 1) * 5)[:, :, None] / 5
            t = np.array(teinte[0], F) * (1 - k) + np.array(teinte[1], F) * k
            o = self.M == OEIL                     # le blanc de l'oeil prend moins la couleur de la nuit
            t[o] = t[o] * .45 + t[o].mean(1, keepdims=True) * .55
            rgb *= t
        for m, f in self.touches:
            f(rgb, m)
        return rgb


# ============================================================ pose de la tête et du buste
class Pose:
    """Place les morceaux selon l'angle. Tout est dessiné tourné vers la DROITE ; vers la gauche, l'image finale est retournée."""

    def __init__(self, yaw, pitch, roll, tyaw):
        self.yaw, self.c, self.s = yaw, math.cos(yaw), math.sin(yaw)
        self.u = yaw / .62; self.ub = tyaw / .347
        self.sp, self.cr, self.sr = math.sin(pitch), math.cos(roll), math.sin(roll)
        self.incl = roll

    def _roule(self, x, y):
        y = y + 1.0
        return x * self.cr - y * self.sr, x * self.sr + y * self.cr - 1.0

    def p(self, x, y, z):
        """Un point de la tête (z = avancée vers nous) -> (x, y) du dessin."""
        return self._roule(x * self.c + z * self.s, y + z * self.sp)

    def t(self, face, quart, z=.5):
        """Contour intermédiaire entre la vue de face et la vue de trois quarts."""
        out = []
        for a, b in zip(face, quart):
            x, y = a[0] + (b[0] - a[0]) * self.u, a[1] + (b[1] - a[1]) * self.u
            out.append(self._roule(x, y + z * self.sp) + ((1,) if len(a) > 2 or len(b) > 2 else ()))
        return out

    def b(self, face, quart=None):
        """Même chose pour le buste, qui tourne moins que la tête."""
        if quart is None:
            quart = [(x * .94 + .20,) + tuple(r) for x, *r in face]
        return [(a[0] + (b[0] - a[0]) * self.ub, a[1] + (b[1] - a[1]) * self.ub) + ((1,) if len(a) > 2 or len(b) > 2 else ()) for a, b in zip(face, quart)]


def sym(pts):
    """L'autre moitié d'un dessin symétrique."""
    return [(-p[0],) + tuple(p[1:]) for p in pts]


def personne(coiffure='court', cheveux=(96, 66, 48), peau=None, iris=None, tenue='pull', tissu=(92, 104, 128), chemise=(226, 224, 216), jeune=0.0,
             lunettes=False, barbe=0.0, rides=0.0, nez=.8, yeux=1.0, bois=False, chapeau=False, **autres):
    """Un autre personnage humain, au même niveau de rendu que le docteur. Rend les réglages à passer à fx.closeup :

        ELLE = face.personne(coiffure='long', cheveux=(150, 78, 44), jeune=1, yeux=1.12, tenue='chale', tissu=(92, 128, 104))
        img = fx.closeup(decor, t, 'inquiet', light='jour', **ELLE)

    coiffure 'court', 'long', 'chauve' ; tenue 'pull', 'chale', 'costume', 'blouse' ; jeune 0..1 (traits plus fins) ;
    peau, iris, cheveux, tissu, chemise = couleurs (r, v, b) ; bois=True : bois de renne ; chapeau=True : chapeau et visage dans l'ombre."""
    p = {**DOCTEUR, **dict(lunettes=lunettes, miroir=False, moustache=False, coiffure=coiffure, tenue=tenue, fin=jeune, barbe=barbe, rides=rides, nez=nez,
                           yeux=yeux, bois=bois, chapeau=chapeau, cils=.9 * jeune, sourcil=1 - .58 * jeune, levres=1 + .05 * jeune), **autres}
    cl = tuple(min(255, int(v * k + 38)) for v, k in zip(cheveux, (1.55, 1.45, 1.35)))
    ch = rampe(tuple(int(a * .68 + b * .32) for a, b in zip(cheveux, cl)), 7, clair=cl, eclat=.95)
    c = {CHEVEUX: ch, GRIS: ch, HOUPPE: ch, POIL: rampe(tuple(int(v * .72) for v in cheveux), 7, eclat=.3), TISSU: rampe(tissu, 7, eclat=.22), LIN: rampe(chemise, 7, eclat=.5),
         BLOUSE: rampe(tissu if tenue in ('costume', 'pull') else chemise, 7, eclat=.25 if tenue in ('costume', 'pull') else .5), TUNIQUE: rampe(chemise, 7, eclat=.5)}
    if peau:
        p['pale'] = clamp((sum(peau) / 3 - 90) / 110, .2, 1.0)            # une peau foncée ne devient pas grise quand il a peur
        c[PEAU] = rampe(peau, 7, (44, 22, 40), (255, 240, 220), .62); c[ROSE] = rampe(tuple(int(v * k) for v, k in zip(peau, (1.0, .84, .80))), 7, (46, 20, 40), (255, 236, 220), .62)
        c[MAIN], c[ONGLE] = c[PEAU], c[ROSE]
    elif jeune > .5:                              # teint plus clair
        c[PEAU] = [(70, 34, 50), (124, 66, 70), (178, 108, 94), (220, 154, 124), (249, 207, 172), (255, 226, 198), (255, 242, 224)]
        c[ROSE] = [(70, 34, 50), (128, 62, 70), (188, 98, 92), (226, 132, 114), (250, 178, 150), (255, 206, 180), (255, 232, 214)]
        c[MAIN], c[ONGLE] = c[PEAU], c[ROSE]
    if jeune > .5:
        c[LEVRE] = [(96, 38, 54), (124, 52, 64), (158, 70, 78), (192, 96, 96), (222, 128, 120), (240, 162, 148), (252, 196, 180)]
    if iris:
        c[IRIS] = rampe(iris, 7, eclat=.55)
    if chapeau:
        c[CASQUE] = rampe(autres.get('feutre', (40, 38, 52)), 7, eclat=.18); c[GILET] = rampe((24, 22, 34), 7)
    p.pop('feutre', None)
    return dict(perso=p, couleurs=c)


# ============================================================ le dessin
def _mix(a, b, k):
    return a + (b - a) * k


def _rect(cx, cy, w, h):
    return np.array([(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx - w, cy + h)])


class Dessin:
    """Un personnage, de la tête au buste. Tout est tourné vers la droite ; m = -1 quand l'image sera retournée ensuite."""

    def __init__(self, T, P, q, L, m):
        self.T, self.P, self.q, self.L, self.m = T, P, q, L, m
        self.px = 1.0 / T.s                        # taille d'un gros pixel, en unités de dessin
        self.verre, self.vitre, self.iris = {}, {}, {}
        self.devant_verre = np.zeros((T.h, T.w), bool)      # ce qui passe devant les lunettes (nez, main)

    def lam(self, nx, ny, nz):
        """Lumière reçue par un pan du visage (normale dans le repère de la tête)."""
        c, s = self.P.c, self.P.s
        return (nx * c + nz * s) * self.L[0] + ny * self.L[1] + (-nx * s + nz * c) * self.L[2]

    def trait(self, pts, ton='T', sur=None, r=None):
        """Trait de dessin : un pixel de large, ou un ruban effilé si r est donné."""
        T = self.T
        m = T.fil(pts) if r is None else T.ruban(pts, r)
        m = m & (T.M > 0 if sur is None else sur)
        T.V[m] = np.minimum(T.V[m], T.nv[ton])
        return m

    def lueur(self, m, ton, sur):
        """Reflet d'une mèche ; il se devine encore quand il n'y a presque plus de lumière."""
        m = self.T.ton(m, ton, sur)
        self.T.V[m] = np.maximum(self.T.V[m], .30 if ton == 'H' else .17)

    # -------------------------------------------------------- buste
    def bx(self, pts):
        """Largeur d'épaules : resserre le buste sans toucher à l'encolure."""
        c = self.q['carrure']
        return [(p[0] * _mix(min(1.0, c + .10), c, clamp((abs(p[0]) - .5) / .8)),) + tuple(p[1:]) for p in pts]

    def cou(self, l, ouvert=True):
        T, P = self.T, self.P
        F_ = [(-l, -.70, 1), (l, -.70, 1), (l, -1.45), (l * .84, -1.85), (0, -2.44, 1), (-l * .84, -1.85), (-l, -1.45)]
        Q_ = [(-l - .06, -.60, 1), (l + .02, -.80, 1), (l - .04, -1.45), (l * .84 + .04, -1.85), (.14, -2.44, 1), (-l * .84 + .04, -1.85), (-l - .02, -1.45)]
        if not ouvert:
            F_ = [(x, max(y, -1.70), 1) for x, y, *_ in F_]; Q_ = [(x, max(y, -1.70), 1) for x, y, *_ in Q_]
        m = T.poser(T.forme(P.b(F_, Q_)), PEAU)
        T.ombre(m, .16)
        self.m_cou = m
        return m

    def epaules(self, mat, pli='D'):
        """Le vêtement du dessus : épaules, manches et plis."""
        T, P = self.T, self.P
        F_ = [(-.62, -1.42), (-1.0, -1.55), (-1.55, -1.66), (-1.95, -1.98), (-2.1, -2.5), (-2.2, -4.6, 1), (2.2, -4.6, 1), (2.1, -2.5), (1.95, -1.98), (1.55, -1.66), (1.0, -1.55), (.62, -1.42)]
        Q_ = [(-.70, -1.40), (-1.05, -1.55), (-1.6, -1.68), (-2.02, -2.0), (-2.2, -2.6), (-2.3, -4.6, 1), (2.0, -4.6, 1), (1.9, -2.5), (1.72, -1.98), (1.45, -1.66), (1.0, -1.52), (.58, -1.42)]
        m = T.poser(T.forme(self.bx(P.b(F_, Q_))), mat)
        T.ombre(m, .34)
        for s in (-1, 1):
            for f in ([(1.52 * s, -2.42), (1.40 * s, -2.95), (1.46 * s, -3.9)], [(1.42 * s, -2.10), (1.24 * s, -2.32), (1.16 * s, -2.62)], [(1.74 * s, -2.20), (1.66 * s, -2.46), (1.70 * s, -2.75)]):
                self.trait(self.bx(P.b(f)), pli, m, [.0, .034, .0])
            self.trait(self.bx(P.b([(1.50 * s, -2.55), (1.50 * s, -4.6)])), 'D', m)
        return m

    def buste_docteur(self):
        """Blouse blanche, tunique en V, stéthoscope, badge."""
        T, P = self.T, self.P
        b = lambda f, qv=None: self.bx(P.b(f, qv))
        co = self.epaules(BLOUSE, 'O')
        self.cou(.50)
        # tunique en V
        tu = [(-.52, -1.58, 1), (-.40, -1.62, 1), (0, -2.36, 1), (.40, -1.62, 1), (.52, -1.58, 1), (.62, -2.6), (.50, -4.6, 1), (-.50, -4.6, 1), (-.62, -2.6)]
        tq = [(-.50, -1.60, 1), (-.36, -1.64, 1), (.14, -2.36, 1), (.44, -1.62, 1), (.55, -1.58, 1), (.62, -2.6), (.55, -4.6, 1), (-.40, -4.6, 1), (-.52, -2.6)]
        mt = T.poser(T.forme(b(tu, tq)), TUNIQUE)
        T.ombre(mt, .18)
        T.ton(T.ruban(b([(-.40, -1.70), (0, -2.44), (.40, -1.70)], [(-.36, -1.72), (.14, -2.44), (.44, -1.70)]), max(.022, .5 * self.px)), 'L', mt)
        # revers de la blouse
        for s in (-1, 1):
            rf = [(.44, -1.36, 1), (.66, -1.44), (.92, -1.98), (1.00, -2.44, 1), (.76, -2.50, 1), (.86, -2.66, 1), (.62, -3.4), (.22, -4.6, 1), (.06, -4.6, 1), (.40, -3.1), (.52, -2.3), (.46, -1.75)]
            rf = [(x * s,) + tuple(r) for x, *r in rf]
            rq = [(x * (.94 if s < 0 else .84) + (.10 if s < 0 else .14),) + tuple(r) for x, *r in rf]
            rv = T.forme(b(rf, rq))
            T.portee(rv, -.10 * self.L[0] / .3 if abs(self.L[0]) > .1 else 0, -.10, co)
            T.poser(rv, BLOUSE, 'B', 'D')
            T.ombre(rv, .10)
        # stéthoscope
        for s in (-1, 1):
            tf = [(.60 * s, -1.38), (.74 * s, -1.75), (.62 * s, -2.35), (.45 * s, -3.05), (.40 * s, -3.4)]
            tq = [(x * .92 + .12, y) for x, y in tf]
            t = T.poser(T.ruban(b(tf, tq), .060), TUBE, 'B')
            T.ton(T.fil([(x - .02, y) for x, y, *_ in b(tf, tq)]), 'L', t)
        (sx, sy), = self.bx(P.b([(.42 * self.m, -3.42)], [(.42 * self.m * .92 + .12, -3.42)]))
        pv = T.poser(T.ovale(sx, sy, .19, .19), ACIER); T.ombre(pv, .08); T.poser(T.ovale(sx, sy, .10, .10), ACIER, 'L', 'O')
        (sx, sy), = self.bx(P.b([(-.42 * self.m, -3.30)], [(-.42 * self.m * .92 + .12, -3.30)]))
        for d in (-.12, .12):
            T.poser(T.ruban([(sx, sy + .1), (sx + d, sy - .15), (sx + d, sy - .42)], .035), ACIER, 'B')
        # badge à la croix (toujours du même côté du corps)
        bx_ = -1.10 * self.m
        cx, cy = self.bx(P.b([(bx_, -2.86)], [(bx_ * .94 + .08, -2.86)]))[0]
        T.poser(T.masque(_rect(cx, cy, .21, .21)), BADGE, 'B')
        for w, h in ((.055, .15), (.15, .055)):
            T.poser(T.masque(_rect(cx, cy, w, h)), CROIX, 'B', None)

    # -------------------------------------------------------- tête
    def contour_visage(self):
        jd = -.20 * self.q['open']
        F_ = [(-.84, .62), (-.88, .10), (-.85, -.42), (-.68, -.92), (-.36, -1.26), (0, -1.36), (.36, -1.26), (.68, -.92), (.85, -.42), (.88, .10), (.84, .62), (.45, 1.05), (-.45, 1.05)]
        Q_ = [(-.78, .55), (-.80, .05), (-.72, -.40), (-.50, -.88), (.02, -1.24), (.46, -1.34), (.80, -1.17), (.97, -.84), (1.06, -.46), (1.10, -.05), (1.12, .42), (1.03, .85), (-.10, 1.05)]
        k = self.q['fin']
        if k:                                      # traits plus jeunes : visage plus court, joues rondes, petit menton
            f = [(-.76, .60), (-.82, .12), (-.80, -.30), (-.63, -.74), (-.32, -1.06), (0, -1.17), (.32, -1.06), (.63, -.74), (.80, -.30), (.82, .12), (.76, .60), (.40, 1.0), (-.40, 1.0)]
            v = [(-.70, .55), (-.75, .08), (-.68, -.30), (-.47, -.73), (-.02, -1.05), (.38, -1.17), (.66, -1.03), (.86, -.72), (.95, -.34), (.98, .02), (.99, .42), (.90, .85), (-.10, 1.0)]
            F_ = [(_mix(a, c, k), _mix(b, d, k)) for (a, b), (c, d) in zip(F_, f)]; Q_ = [(_mix(a, c, k), _mix(b, d, k)) for (a, b), (c, d) in zip(Q_, v)]
        bas = lambda L: [(x, y + jd * clamp((-y - .55) / .5)) for x, y in L]
        return self.P.t(bas(F_), bas(Q_), .35)

    def oreille(self, s):
        T, P = self.T, self.P
        x = _mix(.97 * s, -.80 if s < 0 else 1.02, P.u)
        x, y = P._roule(x, -.12)
        i = 1 if s < 0 else -1
        m = T.poser(T.forme([(x + a * i, y + b) for a, b in ((.12, .22), (-.04, .27), (-.16, .14), (-.13, -.08), (-.05, -.26), (.07, -.28), (.14, -.14))]), PEAU, 'B', 'T')
        T.ombre(m, .06)
        T.ton(T.forme([(x + a * i, y + b) for a, b in ((.09, .12), (-.03, .16), (-.08, .04), (-.02, -.12), (.07, -.10))]), 'D', m)
        return m

    def peau(self):
        T, P, q = self.T, self.P, self.q
        m = T.forme(self.contour_visage())
        if q['coiffure'] == 'chauve':              # le crâne entier
            m |= T.forme(P.t([(-.88, .10), (-.98, .62), (-.78, 1.14), (-.30, 1.42), (.30, 1.42), (.78, 1.14), (.98, .62), (.88, .10)], [(-.80, .10), (-1.0, .60), (-.82, 1.12), (-.28, 1.44), (.38, 1.46), (.90, 1.16), (1.12, .66), (1.10, .10)], .2))
        T.poser(m, PEAU, 'B', 'D')
        fA = [(-.95, .40), (-.80, .22), (-.77, -.20), (-.68, -.58), (-.52, -.92), (-.30, -1.18), (-.22, -1.45, 1), (-.8, -1.2), (-1.1, -.4)]
        qA = [(-.95, .35), (-.60, .16), (-.50, -.20), (-.36, -.56), (-.10, -.88), (.16, -1.10), (.34, -1.45, 1), (-.7, -1.2), (-1.1, -.4)]
        qB = [(1.3, .35), (1.03, .18), (1.0, -.20), (.93, -.58), (.82, -.90), (.68, -1.14), (.64, -1.45, 1), (1.1, -1.2), (1.3, -.4)]
        for f_, q_, n in ((fA, qA, (-.90, -.05, .35)), (sym(fA), qB, (.90, -.05, .35))):
            if self.lam(*n) < .52:
                T.ton(T.forme(P.t(f_, q_, .3)), 'O', m)
        t_ = clamp((.45 - self.lam(0, 0, 1)) / .6)
        if t_ > .05:                               # lumière de côté : l'ombre gagne la moitié du visage
            xx, yy = (np.arange(T.w) + .5 - T.ox) / T.s, (T.oy - np.arange(T.h) - .5) / T.s
            c = np.array([p[:2] for p in P.t([(0, y) for y in (1.0, .4, 0, -.4, -.8, -1.3)], [(.58, 1.0), (.80, .4), (.80, 0), (.86, -.4), (.62, -.8), (.46, -1.3)], .8)])
            cx = np.interp(yy, c[::-1, 1], c[::-1, 0])[:, None]
            g_, d_ = np.where(m.any(1), xx[m.argmax(1)], -1)[:, None], np.where(m.any(1), xx[T.w - 1 - m[:, ::-1].argmax(1)], 1)[:, None]
            cote = -1 if self.L[0] > 0 else 1      # côté de l'ombre
            s_ = np.where(xx[None] > cx, (xx[None] - cx) / np.maximum(d_ - cx, .05), (xx[None] - cx) / np.maximum(cx - g_, .05)) * cote
            y_ = yy[:, None]
            T.ton(m & (s_ > 1.02 - 1.2 * t_ + .20 * np.exp(-((y_ + .44) / .20) ** 2) - .10 * np.exp(-((y_ - .04) / .20) ** 2)), 'O')
        if self.L[1] < -.2:                        # éclairé par en dessous : le front passe dans l'ombre
            T.ton(T.forme(P.t([(-1.3, .30), (-.62, .40), (0, .33), (.62, .40), (1.3, .30), (1.3, 1.6), (-1.3, 1.6)], [(-1.2, .30), (.0, .42), (.70, .34), (1.0, .40), (1.4, .32), (1.4, 1.6), (-1.2, 1.6)], .8)), 'O', m)
        self.m_peau = m
        z = _decale(m, -self.L[0] * .10 * T.s, .30 * T.s) & self.m_cou & ~m & (T.M == PEAU)      # ombre de la mâchoire sur le cou
        T.V[z] = np.minimum(T.V[z], T.nv['O'])
        # pommettes
        for f_, q_ in (((-.60, -.40), (-.10, -.42)), ((.60, -.40), (.99, -.42))):
            (x, y), = [p[:2] for p in P.t([f_], [q_], .8)]
            z = T.ovale(x, y, .17 if f_[0] < 0 else _mix(.17, .07, P.u), .085 + .02 * q['fin']) & m
            T.M[z] = ROSE
        # rides : front quand il lève les sourcils, ride du lion quand il les fronce
        r = q['rides']
        if r * max(q['raise'], q['worry'] * .7) > .4:
            for y, l in ((.70, .22), (.78, .16)):
                self.trait(P.t([(-l, y), (0, y + .02), (l, y)], [(.58 - l, y), (.62, y + .03), (.58 + l, y)], .9), 'O', m)
        if r * q['frown'] > .4:
            for d in (-.05, .06):
                self.trait(P.t([(d, .36), (d * .8, .52)], [(.80 + d * .8, .36), (.80 + d * .6, .52)], 1.0), 'D', m)
        return m

    def yeux(self):
        q, P = self.q, self.P
        fi = q['fin']
        ry, y0 = (.235 + .015 * fi) * q['yeux'], .02 - .05 * fi
        for s in (1, -1):
            (cx, cy), = [p[:2] for p in P.t([((.43 - .02 * fi) * s, y0)], [((.345 - .03 * fi if s < 0 else 1.005 - .10 * fi), y0)], .9)]
            self.oeil(s, cx, cy, (.235 - .015 * fi) * q['yeux'] * _mix(1.0, .97 if s < 0 else .60, P.u), ry)

    def oeil(self, s, cx, cy, rx, ry):
        """Un oeil : orbite, blanc, iris, pupille, étincelle, paupières et cils. s = -1 : celui de gauche à l'image."""
        T, q, u = self.T, self.q, self.px
        p, pl = q['paupieres'], q['plisse']
        gx, gy = q['regard']
        yt = ry * min(1.02, -.42 + 1.26 * p)
        bs = clamp((-gy - .16) / .22)              # yeux baissés : la paupière descend avec le regard
        if p > .25:
            yt = _mix(yt, min(yt, (.38 if q['cils'] > .4 else .20) * ry), bs)
        yb = -ry * (.88 - .42 * pl - .42 * (1 - min(p, 1.0)))                                      # la paupière du bas remonte quand il plisse
        fille = q['cils'] > .4
        co = -.12 * ry
        t = np.linspace(-1, 1, 33)
        X = cx + rx * t
        coin = ((.16 if fille else 0) - .34 * q['worry'] + .10 * q['frown']) * ry * t * s                                                 # coin extérieur relevé
        haut = cy + co + coin + (yt - co) * np.sqrt(1 - np.abs(t) ** 2.6)
        bas = cy + co + coin + (yb - co) * np.sqrt(1 - np.abs(t) ** 2.2)
        vis = T.M > 0
        orb = T.ovale(cx, cy + .02, rx + .065, ry + .075) & self.m_peau & ((T.M == PEAU) | (T.M == ROSE))
        if not fille:
            T.V[orb] = np.minimum(T.V[orb], T.nv['O'])
            T.ton(T.ovale(cx, cy + ry * .62, rx * .80, ry * .34), 'B', orb & (T.V <= T.nv['O']) if self.L[1] > -.2 else np.zeros_like(orb))
        kx = clamp(rx / (.235 * q['yeux']), .60, 1)
        ri, rp = .150 * (1 + .16 * q['fin']) * q['yeux'], .076 * (1 + .16 * q['fin']) * q['pupille'] * q['yeux']
        ix, iy = cx + gx * .30 * kx, cy + gy * .26 - .01
        if yt - yb < 1.7 * u or p < .16 + .24 * pl:                                               # fermé
            y = cy + min(yt, co) - .03
            z = (T.ruban([(cx - rx, y + .05), (cx, y - .025), (cx + rx, y + .05)], [.5 * u, .9 * u, .5 * u]) | T.fil([(cx - rx, y + .05), (cx, y - .025), (cx + rx, y + .05)])) & vis
            if fille:                              # les cils dépassent au coin
                z |= T.ruban([(cx + s * rx * .55, y + .02), (cx + s * rx * 1.18, y + .02)], [.9 * u, .3 * u]) & vis
            T.M[z] = CILS; T.V[z] = T.nv['T']; T._couvre(z)
            self.iris[s] = (ix, iy, False)
            return
        o = T.masque(np.concatenate([np.stack([X, haut], 1), np.stack([X, bas], 1)[::-1]])) & vis
        T.poser(o, OEIL, 'B', None)
        self.trait(np.stack([X, bas - u * .5], 1)[4:-4:3], 'D', orb)                              # bord de la paupière du bas
        if q['rides'] > .5:
            self.trait([(cx - rx * .75, cy + yb - .055), (cx, cy + yb - .095), (cx + rx * .75, cy + yb - .055)], 'D' if q['worry'] > .5 else 'O', self.m_peau)
        rh = ri * (1.14 if fille else 1)
        ir = T.ovale(ix, iy, ri * kx, rh) & o
        T.poser(ir, IRIS, 'D', None)
        T.ton(T.ovale(ix, iy, ri * kx - u, rh - u), 'B', ir)
        T.ton(T.ovale(ix, iy - rh * .55, ri * .66 * kx, rh * .40), 'H', ir)
        T.poser(T.ovale(ix, iy, rp * max(kx, .8), rp * (rh / ri)) & o, PUPILLE, 'O', None)
        T.ton(_decale(~o, 0, max(1, round(T.s * .035))) & o, 'O')                                 # ombre de la paupière sur l'oeil
        # cils : un trait qui s'épaissit au milieu
        lig = [(x, y + u * .4) for x, y in np.stack([X, haut], 1)[::4]]
        if fille:                                  # cils épais, qui s'étirent vers l'extérieur
            lig = lig[::s]                         # du coin intérieur au coin extérieur
            z = T.fil(lig) | T.ruban([(x, y + .5 * u) for x, y in lig[1:]] + [(cx + s * rx * 1.20, lig[-1][1] + .55 * u)], [.5 * u, 1.0 * u, 1.35 * u, .9 * u, .3 * u])
            self.trait([(x, y + .085) for x, y in lig[2:-2:2]], 'D', self.m_peau & (T.M == PEAU))
        else:
            z = T.fil(lig) | T.ruban(lig[1:-1], [.45 * u, .85 * u, .85 * u, .45 * u])
        z &= vis
        T.M[z] = CILS; T.V[z] = T.nv['T']; T._couvre(z)
        # étincelle
        for ex, ey, n in ((-.055, .060, max(1, int(round(T.s / 15)))), (.060, -.060, max(1, int(round(T.s / 34))))):
            x0, y0 = int(round(T.ox + (ix + ex * kx) * T.s - n / 2)), int(round(T.oy - (iy + ey) * T.s - n / 2))
            z = np.zeros_like(o); z[max(0, y0):max(0, y0 + n), max(0, x0):max(0, x0 + n)] = True
            z &= (T.M == IRIS) | (T.M == PUPILLE)
            T.M[z] = OEIL; T.V[z] = T.nv['H'] if n > 1 else T.nv['O']
        self.iris[s] = (ix, iy, True)

    def sourcils(self):
        q, P, T = self.q, self.P, self.T
        br, fr, pn, e = q['raise'], q['frown'], q['worry'], q['sourcil'] * (1 if q['moustache'] else .86)
        for s in (1, -1):
            f = [(.12 * s, .52), (.40 * s, .605), (.72 * s, .505)]
            qv = [(.66, .52), (.36, .61), (.03, .505)] if s < 0 else [(.87, .52), (1.0, .595), (1.12, .505)]
            dy = (br * .13 - fr * .13 + pn * .14, br * .17 - fr * .02, br * .11 + fr * .06 - pn * .11)
            if e < .7:                             # sourcils fins : ils doivent se lire de loin
                dy = (dy[0] + .04 * pn + .02, dy[1] - .02, dy[2] - .05 * pn - .05)
            pts = [(x, y + d) for (x, y, *_), d in zip(P.t(f, qv, .9), dy)]
            if e < .7:
                z = (T.ruban(pts, [.030, .042, .008]) | T.fil(pts)) & (T.M > 0)
                T.M[z] = POIL; T.V[z] = T.nv['D']
                continue
            m = T.poser(T.ruban(pts, [.055 * e, .075 * e, .022 * e]), POIL, 'O')
            T.eclat(m, .045, 'B')

    def nez(self):
        q, P, T, u = self.q, self.P, self.T, self.px
        if q['fin'] > .5:
            (x, y), = [p[:2] for p in P.t([(0, -.40)], [(.66, -.40)], 1.2)]
            d = -1 if self.L[0] >= 0 else 1        # l'ombre du nez tombe du côté opposé à la lumière
            n = T.ovale(x + d * .045, y - .005, .075, .045) & self.m_peau
            T.V[n] = np.minimum(T.V[n], T.nv['O'])
            self.trait([(x - .045, y - .05), (x + .045, y - .05)], 'D', self.m_peau)
            T.ton(T.ovale(x - d * .015, y + .055, max(.030, .8 * u), max(.030, .8 * u)), 'L', self.m_peau)
            if P.u > .5:
                self.trait(P.t([(0, .10), (0, -.10)], [(.80, .12), (.83, -.10)], 1.0), 'O', self.m_peau)
            self.m_nez = n
            return
        F_ = [(0, .08), (.085, -.02), (.13, -.12), (.215, -.20), (.235, -.33), (.15, -.46), (0, -.50), (-.15, -.46), (-.235, -.33), (-.215, -.20), (-.13, -.12), (-.085, -.02)]
        Q_ = [(.80, .10), (.87, .02), (.96, -.07), (1.07, -.17), (1.10, -.31), (1.02, -.44), (.85, -.49), (.70, -.45), (.62, -.34), (.65, -.23), (.72, -.13), (.74, -.02)]
        k = q['nez']
        c = P.t(F_, Q_, 1.3)
        gx, gy = np.mean([p[0] for p in c[3:10]]), np.mean([p[1] for p in c[3:10]])
        c = [(gx + (x - gx) * k, gy + (y - gy) * k) for x, y, *_ in c]
        m = T.forme(c)
        r = _gonfle(m) & ~m & (T.M > 0) & (np.arange(T.h)[:, None] > T.oy - (gy + .16) * T.s)
        T.V[r] = np.minimum(T.V[r], T.nv['D']); T._couvre(r)
        T.poser(m, PEAU, 'B', None)
        T.ombre(m, .15)
        lx = clamp(self.L[0] * 1.6, -1, 1)
        T.ton(T.ovale(gx + .08 * lx * k, gy + .06 * k, .090 * k, .070 * k), 'L', m)
        T.ton(T.ovale(gx + .095 * lx * k, gy + .085 * k, max(.035 * k, .8 * u), max(.020 * k, .55 * u)), 'H', m)
        self.m_nez = m
        for v in self.verre.values():              # le bout du nez passe devant le verre déjà posé
            self.devant_verre |= m & v[0]

    def moustache(self):
        q, P, T = self.q, self.P, self.T
        sm = q['smile']
        F1 = [(0, -.50), (-.28, -.42), (-.55, -.55), (-.74, -.72), (-.86, -.86), (-.62, -.89), (-.38, -.83), (-.16, -.71), (0, -.64)]
        Q1 = [(.88, -.50), (.58, -.44), (.22, -.55), (-.03, -.72), (-.16, -.85), (.08, -.89), (.40, -.85), (.70, -.73), (.90, -.66)]
        F2 = sym(F1)
        Q2 = [(.88, -.50), (1.04, -.45), (1.16, -.52), (1.23, -.64), (1.23, -.77), (1.14, -.82), (1.05, -.78), (.96, -.70), (.88, -.66)]
        lev = (0, 0, .02, .07, .10, .08, .03, 0, 0)
        for f_, q_ in ((F2, Q2), (F1, Q1)):
            a = [(x, y + sm * d) for (x, y, *_), d in zip(P.t(f_, q_, 1.1), lev)]
            m = T.poser(T.forme(a), POIL)
            T.ombre(m, .10)
            T.ton(T.ruban([_entre(a[1], a[8], .25), _entre(a[2], a[6], .28), _entre(a[3], a[5], .35)], [.0, .040, .0]), 'L', m)
            T.ton(T.ruban([_entre(a[0], a[8], .75), _entre(a[2], a[6], .62), _entre(a[3], a[5], .66)], [.012, .030, .0]), 'D', m)
        self.trait(P.t([(0, -.50), (0, -.65)], [(.885, -.50), (.895, -.67)], 1.1), 'T')

    def bouche(self):
        q, P, T = self.q, self.P, self.T
        op, sm = q['open'], q['smile']
        (cx, cy), = [p[:2] for p in P.t([(0, -.965)], [(.60, -.955)], .9)]
        l = .19 + .05 * abs(sm)
        k = _mix(1, .86, P.u)
        nue = not q['moustache']
        if nue:
            fi = q['fin']
            (cx, cy), = [p[:2] for p in P.t([(0, -.80 + .06 * fi)], [(.64 - .04 * fi, -.80 + .06 * fi)], .9)]
            l = .235 - .085 * fi + .05 * abs(sm)
            op = 0.0 if op < .2 else op           # lèvres jointes tant qu'il ou elle ne parle pas vraiment
        self.c_bouche = (cx, cy)
        if op > .06:
            h = (.05 + .22 * op) * (1 - .25 * q['fin'])
            m = T.poser(T.forme([(cx - l * k, cy + .03 + .06 * sm), (cx, cy + .05), (cx + l * k, cy + .03 + .06 * sm), (cx + l * .7 * k, cy - h * .7), (cx, cy - h), (cx - l * .7 * k, cy - h * .7)]), BOUCHE, 'O', 'D')
            T.ton(T.ovale(cx, cy - h * .9, l * .55 * k, h * .42), 'L', m)
            if op > .25 or sm < -.4:
                T.poser(T.masque(np.array([(cx - l * .9 * k, cy + .10), (cx + l * .9 * k, cy + .10), (cx + l * .8 * k, cy - .015), (cx - l * .8 * k, cy - .015)])) & m, DENTS, 'B', None)
        else:
            pts = [(cx + t * l * k, cy + sm * .07 * t * t) for t in (-1, -.5, 0, .5, 1)]
            if nue and T.s < 20:                   # vu de loin : un simple trait
                z = T.fil(pts) & self.m_peau
                T.M[z] = LEVRE; T.V[z] = T.nv['B']
            elif nue and q['fin'] > .5:            # lèvres colorées
                z = (T.ruban([(a, b - .8 * self.px) for a, b in pts[1:-1]], [.4 * self.px, 1.0 * self.px, .4 * self.px]) | T.ruban([(a, b + .3 * self.px) for a, b in pts], [.3 * self.px, .8 * self.px, .3 * self.px])) & self.m_peau
                T.poser(z, LEVRE, 'B', None)
                z = T.fil(pts) & self.m_peau
                T.M[z] = LEVRE; T.V[z] = T.nv['D']
            else:
                u = self.px
                T.ton(T.fil([(a, b - u) for a, b in pts[1:-1]]) | (T.fil([(a, b - 2 * u) for a, b in pts[1:-1]]) if T.s > 36 else False), 'O', self.m_peau)      # la lèvre, juste dessous
                self.trait(pts, 'T')
        if q['fin'] < .6:
            self.trait([(cx - .11, cy - .215 - .2 * op), (cx, cy - .235 - .2 * op), (cx + .11, cy - .215 - .2 * op)], 'O', self.m_peau)                        # creux du menton

    def cheveux_docteur(self):
        q, P, T, mm = self.q, self.P, self.T, self.m
        F_ = [(-.78, -.02, 1), (-.77, .30), (-.66, .62), (-.36, .82), (0, .87), (.36, .82), (.66, .62), (.77, .30), (.78, -.02, 1), (.98, -.10, 1), (1.06, .14), (1.10, .46), (1.06, .84), (.86, 1.20), (.48, 1.46), (0, 1.56), (-.48, 1.46), (-.86, 1.20), (-1.06, .84), (-1.10, .46), (-1.06, .14), (-.98, -.10, 1)]
        Q_ = [(-.34, -.04, 1), (-.28, .28), (-.08, .60), (.26, .81), (.62, .87), (.92, .84), (1.06, .74), (1.10, .62), (1.12, .52, 1), (1.13, .54, 1), (1.15, .66), (1.16, .84), (1.12, 1.04), (.98, 1.28), (.62, 1.50), (.16, 1.62), (-.36, 1.52), (-.78, 1.22), (-1.05, .80), (-1.13, .40), (-1.12, .08), (-1.06, -.22, 1)]
        m = T.forme(P.t(F_, Q_, .1))
        T.portee(m, 0, -.045, self.m_peau)
        T.poser(m, CHEVEUX)
        self.m_chev = m
        ba = P.t([(-1.10, .67), (-.55, .80), (0, .85), (.55, .80), (1.10, .67)], [(-1.12, .64), (-.55, .74), (.10, .83), (.65, .87), (1.16, .84)], .3)
        self.l_bandeau = ba
        sous = T.masque(np.array([p[:2] for p in ba] + [(3, -1), (-3, -1)])) & m
        T.M[sous] = GRIS
        T.ombre(m, .20)
        # mèches peignées vers l'arrière : creux sombres et reflets clairs, en gros paquets
        cF = [[(-.52, .82), (-.74, 1.02), (-.70, 1.26)], [(-.24, .88), (-.40, 1.16), (-.34, 1.44)], [(.06, .90), (.02, 1.20), (.06, 1.50)], [(.34, .86), (.46, 1.14), (.40, 1.42)], [(.60, .78), (.80, 1.0), (.76, 1.22)]]
        cQ = [[(-.10, .80), (-.55, .92), (-.98, .74)], [(.16, .88), (-.32, 1.14), (-.92, 1.02)], [(.40, .94), (-.05, 1.30), (-.66, 1.32)], [(.66, 1.0), (.30, 1.42), (-.24, 1.52)], [(.98, .94), (.84, 1.24), (.52, 1.48)]]
        rF = [[(-.38, .92), (-.58, 1.12), (-.54, 1.34)], [(-.10, .96), (-.20, 1.20), (-.16, 1.46)], [(.20, .96), (.26, 1.20), (.24, 1.46)], [(.48, .90), (.66, 1.10), (.60, 1.30)]]
        rQ = [[(.02, .90), (-.45, 1.04), (-.92, .90)], [(.26, .98), (-.20, 1.24), (-.78, 1.18)], [(.52, 1.02), (.12, 1.38), (-.46, 1.44)], [(.80, 1.02), (.56, 1.36), (.18, 1.52)]]
        for f_, q_ in zip(rF, rQ):
            T.ton(T.ruban(P.t(f_, q_, .3), [.0, .055, .012]), 'L', m & ~sous)
        for f_, q_ in zip(cF, cQ):
            T.ton(T.ruban(P.t(f_, q_, .3), [.012, .034, .0]), 'D', m & ~sous)
        gF = [[(-.80, .56), (-.92, .34), (-.98, .06)], [(.80, .56), (.92, .34), (.98, .06)]]
        gQ = [[(-.20, .50), (-.62, .34), (-1.00, .06)], [(1.12, .62), (1.13, .60), (1.13, .56)]]
        hF = [[(-.86, .58), (-1.0, .40), (-1.04, .16)], [(.86, .58), (1.0, .40), (1.04, .16)]]
        hQ = [[(-.30, .60), (-.68, .50), (-1.06, .26)], [(1.12, .62), (1.13, .60), (1.13, .56)]]
        for f_, q_ in zip(gF, gQ):
            T.ton(T.ruban(P.t(f_, q_, .1), [.0, .030, .0]), 'D', sous)
        for f_, q_ in zip(hF, hQ):
            T.ton(T.ruban(P.t(f_, q_, .1), [.0, .040, .0]), 'L', sous)
        g2 = P.t([(-.76, .30), (-.84, .16), (-.90, -.04)], [(-.30, .24), (-.60, .14), (-.92, -.08)], .1)
        T.ton(T.ruban(g2, [.0, .026, .0]), 'D', sous)
        # la houppe : grosses mèches en pointe qui partent toujours du même côté de sa tête
        v = q['vent']
        F1 = [[(-.55, 1.02), (-.42, 1.46), (-.12, 1.70), (.30, 1.76 + .16 * v)], [(-.42, 1.12), (-.20, 1.44), (.18, 1.64), (.66, 1.60 + .10 * v)],
              [(-.06, 1.14), (.20, 1.46), (.54, 1.56), (.94, 1.44 + .12 * v)], [(.22, 1.10), (.46, 1.32), (.72, 1.36), (1.04, 1.22 + .10 * v)]]
        Q1 = [[(-.30, 1.24), (.02, 1.62), (.42, 1.80), (.90, 1.82 + .16 * v)], [(-.02, 1.26), (.32, 1.56), (.80, 1.74), (1.30, 1.66 + .10 * v)],
              [(.34, 1.20), (.66, 1.48), (1.02, 1.56), (1.44, 1.42 + .12 * v)], [(.66, 1.14), (.92, 1.34), (1.16, 1.34), (1.42, 1.18 + .10 * v)]]
        Q2 = [[(.30, 1.24), (.02, 1.62), (-.34, 1.78), (-.80, 1.76 + .16 * v)], [(.62, 1.20), (.40, 1.58), (-.02, 1.72), (-.50, 1.66 + .10 * v)],
              [(.86, 1.12), (.80, 1.42), (.50, 1.62), (.06, 1.62 + .12 * v)], [(1.02, 1.02), (1.10, 1.26), (.98, 1.46), (.66, 1.56 + .10 * v)]]
        for f_, q1, q2, r in zip(F1, Q1, Q2, (.11, .15, .15, .11)):
            pts = P.t(f_, q1, .6) if mm > 0 else P.t(sym(f_), q2, .6)
            h = T.poser(T.ruban(pts, [r * .4, r, r * .78, 0]), HOUPPE, 'B', 'D')
            T.ombre(h, .07); T.eclat(h, .06)

    def miroir(self):
        P, T, u = self.P, self.T, self.px
        ba = self.l_bandeau
        dans = _gonfle(self.m_chev) | self.m_peau
        b = T.poser(T.ruban(ba, .060) & dans, BANDEAU, 'B')
        T.ton(T.fil([(x, y + .035) for x, y, *_ in ba]), 'H', b)
        cx, cy = P.p(.25 * self.m, 1.13, 1.25)
        kx = clamp(math.cos(P.yaw - .10 * self.m), .55, 1)
        a = T.poser(T.ovale(cx, cy, .41 * kx, .41), ARGENT, 'B')
        T.ombre(a, .10, 'O'); T.eclat(a, .05, 'H')
        g = T.poser(T.ovale(cx, cy, .30 * kx, .30), MIROIR, 'O', 'D')
        x, y = np.meshgrid(np.arange(T.w) + .5, np.arange(T.h) + .5)
        d = ((x - (T.ox + cx * T.s)) / kx + (y - (T.oy - cy * T.s))) / T.s
        T.ton(d < -.04, 'B', g); T.ton((d < -.10) & (d > -.24), 'H', g)
        T.poser(T.ovale(cx, cy, max(.05, 1.1 * u)), MONTURE, 'O', None)

    def buste_chale(self):
        """Robe de lin à col rond et grand châle."""
        T, P = self.T, self.P
        b = lambda f, qv=None: self.bx(P.b(f, qv))
        lin = T.poser(T.forme(b([(-.50, -1.34, 1), (-1.1, -1.52), (-1.6, -1.9), (-1.6, -3.5), (-.90, -3.98), (0, -4.12), (.90, -3.98), (1.6, -3.5), (1.6, -1.9), (1.1, -1.52), (.50, -1.34, 1)])), LIN)
        T.ombre(lin, .2)
        cou = self.cou(.37)
        z = cou & (np.arange(T.h)[:, None] > T.oy + 1.62 * T.s)
        col = T.masque(courbe(b([(-.62, -1.40, 1), (-.40, -1.44, 1), (0, -1.66), (.40, -1.44, 1), (.62, -1.40, 1), (.60, -1.62, 1), (.30, -1.86), (0, -1.94), (-.30, -1.86), (-.60, -1.62, 1)])))
        T.poser(z & ~col, LIN, 'B', None)
        T.poser(col, LIN, 'L', 'O')
        self.trait(b([(0, -1.94), (.02, -2.5), (0, -4.6)]), 'O', T.M == LIN)
        for s in (-1, 1):
            f = [(.52, -1.36, 1), (1.0, -1.44), (1.55, -1.58), (1.98, -1.92), (2.16, -2.5), (2.22, -3.3), (2.02, -3.92), (1.62, -4.18, 1), (1.02, -3.86), (.60, -3.3), (.10, -2.98, 1), (.42, -2.3), (.62, -1.75)]
            m = T.poser(T.forme(b([(x * s,) + tuple(r) for x, *r in f])), TISSU)
            T.ombre(m, .22)
            for g in ([(.86, -1.60), (.95, -2.10), (.72, -2.75)], [(1.30, -1.72), (1.42, -2.25), (1.20, -3.0)], [(1.72, -1.98), (1.82, -2.5), (1.74, -3.3)]):
                T.ton(T.ruban(b([(x * s, y) for x, y in g]), [.0, .045, .0]), 'D', m)
                T.ton(T.ruban(b([((x + .10) * s, y) for x, y in g]), [.0, .040, .0]), 'L', m)
            T.ton(T.ruban(b([(x * s, y) for x, y in ((.56, -1.42), (.66, -1.78), (.46, -2.32), (.16, -2.94))]), .055), 'L', m)

    def cheveux_longs_fond(self):
        T, P = self.T, self.P
        F_ = [(-1.02, .60), (-1.10, -.2), (-1.12, -1.0), (-1.06, -1.9), (-.80, -2.5, 1), (.80, -2.5, 1), (1.06, -1.9), (1.12, -1.0), (1.10, -.2), (1.02, .60), (.6, 1.2), (-.6, 1.2)]
        Q_ = [(-1.06, .60), (-1.20, -.2), (-1.26, -1.0), (-1.22, -1.9), (-1.0, -2.5, 1), (.62, -2.5, 1), (.86, -1.9), (.92, -1.0), (.96, -.2), (.98, .60), (.6, 1.2), (-.6, 1.2)]
        T.poser(T.forme(P.t(F_, Q_, 0)), CHEVEUX, 'D')

    def cheveux_longs(self):
        """Raie au milieu, mèches de frange en pointe, deux longues mèches devant les épaules."""
        T, P = self.T, self.P
        dro = [(0, 1.45), (.46, 1.38), (.86, 1.12), (1.08, .66), (1.17, .05), (1.23, -.70), (1.27, -1.50), (1.20, -2.10), (1.02, -2.62, 1), (1.00, -2.05), (.92, -1.45), (.87, -.80),
               (.86, -.30), (.82, .02), (.76, .30), (.70, .16, 1), (.60, .48), (.50, .64), (.44, .40, 1), (.24, .70), (.0, 1.0, 1)]
        gau = sym(dro)
        qd = [(.52, 1.45), (.84, 1.32), (1.04, 1.08), (1.12, .70), (1.12, .10), (1.10, -.66), (1.10, -1.46), (1.04, -2.08), (.88, -2.62, 1), (.92, -2.05), (.94, -1.45), (.96, -.80),
              (.98, -.30), (.99, .02), (.98, .28), (.97, .18, 1), (.95, .46), (.93, .62), (.90, .42, 1), (.80, .74), (.60, 1.0, 1)]
        qg = [(.52, 1.45), (.02, 1.50), (-.52, 1.30), (-.92, .84), (-1.12, .16), (-1.20, -.62), (-1.24, -1.44), (-1.16, -2.08), (-.96, -2.62, 1), (-.88, -2.05), (-.76, -1.45), (-.66, -.80),
              (-.60, -.30), (-.52, .02), (-.42, .30), (-.30, .12, 1), (-.16, .46), (-.02, .64), (.06, .38, 1), (.30, .72), (.60, 1.0, 1)]
        tout = np.zeros((T.h, T.w), bool)
        for f_, q_, s in ((dro, qd, 1), (gau, qg, -1)):
            c = P.t(f_, q_, .1)
            m = T.forme(c)
            T.portee(m, 0, -.09, self.m_peau)
            T.poser(m, CHEVEUX)
            T.ombre(m, .13)
            tout |= m
            # creux et reflets des mèches, de la raie jusqu'aux pointes
            cF = [[(.10, 1.22), (.52, .98), (.70, .56), (.76, .30)], [(.22, 1.34), (.74, 1.06), (.96, .40), (1.02, -.50), (1.06, -1.5), (1.04, -2.4)], [(.92, .10), (.95, -.60), (1.02, -1.4), (1.06, -2.2)], [(1.10, .10), (1.15, -.70), (1.18, -1.4), (1.14, -2.0)]]
            cG = [[(.42, 1.22), (.0, 1.02), (-.24, .60), (-.32, .30)], [(.30, 1.36), (-.34, 1.12), (-.72, .46), (-.88, -.48), (-1.0, -1.5), (-.98, -2.4)], [(-.62, .10), (-.76, -.60), (-.90, -1.4), (-.98, -2.2)], [(-1.0, .10), (-1.08, -.70), (-1.12, -1.4), (-1.08, -2.0)]]
            cD = [[(.66, 1.22), (.86, 1.02), (.97, .60), (.99, .36)], [(.72, 1.32), (.98, 1.04), (1.06, .42), (1.04, -.50), (1.04, -1.5), (.98, -2.4)], [(1.03, .10), (1.02, -.60), (1.0, -1.4), (.96, -2.2)], [(1.09, .10), (1.07, -.70), (1.06, -1.4), (1.0, -2.0)]]
            for i, g in enumerate(cF):
                pts = P.t([(x * s, y) for x, y in g], cD[i] if s > 0 else cG[i], .2)
                T.ton(T.ruban(pts, [.0, .030, .030, .0]), 'D', m)
            # l'anneau de lumière en dents de scie, sur le dessus
            rF = [[(.16, 1.16), (.24, 1.02), (.34, .84)], [(.40, 1.14), (.50, .96), (.56, .80)], [(.62, 1.02), (.76, .80), (.82, .56)], [(.86, .78), (.96, .50), (1.0, .20)]]
            rG = [[(.36, 1.18), (.24, 1.04), (.12, .86)], [(.10, 1.18), (-.04, 1.0), (-.14, .82)], [(-.18, 1.12), (-.40, .86), (-.50, .60)], [(-.52, .96), (-.78, .60), (-.88, .26)]]
            rD = [[(.66, 1.18), (.74, 1.04), (.80, .88)], [(.80, 1.14), (.90, .96), (.94, .80)], [(.94, 1.02), (1.02, .80), (1.03, .58)], [(1.04, .80), (1.08, .52), (1.07, .22)]]
            for i, g in enumerate(rF):
                pts = P.t([(x * s, y) for x, y in g], rD[i] if s > 0 else rG[i], .2)
                self.lueur(T.ruban(pts, [.0, .060, .0]), 'L' if i % 3 else 'H', m & (T.V > T.nv['D']))
            for g, q1, q2 in (([(1.02, -.60), (1.10, -1.1), (1.13, -1.7)], [(1.06, -.60), (1.05, -1.1), (1.03, -1.7)], [(-.92, -.60), (-1.02, -1.1), (-1.06, -1.7)]), ([(.92, -.95), (.97, -1.45), (1.02, -2.0)], [(.99, -.95), (.97, -1.45), (.95, -2.0)], [(-.76, -.95), (-.86, -1.45), (-.94, -2.0)])):
                self.lueur(T.ruban(P.t([(x * s, y) for x, y in g], q1 if s > 0 else q2, .1), [.0, .040, .0]), 'L', m & (T.V > T.nv['D']))
        self.m_chev = tout

    def bois(self):
        """Bois de renne : une perche et ses andouillers."""
        T, P = self.T, self.P
        for s in ((1, -1) if P.u > .1 else (-1, 1)):
            mor = [([(.36, 1.16, .20), (.58, 1.60, .02), (.98, 2.00, .0), (1.04, 2.34, .04), (1.00, 2.66, .08)], [.105, .095, .080, .062, .012]),
                   ([(.62, 1.66, .0), (.86, 1.70, .10), (1.06, 1.84, .16)], [.070, .055, .010]), ([(1.00, 2.04, .0), (1.24, 2.14, .02), (1.42, 2.36, .04)], [.066, .054, .010]),
                   ([(1.02, 2.30, .02), (.86, 2.46, .06), (.78, 2.66, .10)], [.056, .046, .010]), ([(.44, 1.32, .10), (.40, 1.52, .26), (.46, 1.68, .32)], [.060, .046, .010])]
            z = np.zeros((T.h, T.w), bool)
            for pts, r in mor:
                z |= T.ruban([P.p(x * s, y, zz) for x, y, zz in pts], r)
            z = _lisse(z)
            T.poser(z, CORNE)
            T.ombre(z, .055); T.eclat(z, .040)
            for y in (1.44, 1.80, 2.12):           # petits creux de l'écorce
                x = float(np.interp(y, [1.16, 1.60, 2.00, 2.34], [.36, .58, .98, 1.04])) * s
                a = P.p(x, y, .05)
                T.ton(T.ruban([(a[0] - .03, a[1] - .05), (a[0] + .03, a[1] + .06)], [.0, .024, .0]), 'D', z)
            a = P.p(.36 * s, 1.17, .20)            # la base disparaît dans les cheveux
            t = T.masque(np.array([(a[0] + x, a[1] + y) for x, y in ((-.24, -.12), (-.13, .09), (-.07, -.02), (.01, .11), (.07, -.01), (.14, .08), (.24, -.12))])) & self.m_chev
            bord = _gonfle(t) & ~t & (T.M == CORNE)
            T.V[bord] = T.nv['D']
            T.M[t] = CHEVEUX; T.V[t] = T.nv['B']

    # -------------------------------------------------------- autres tenues et coiffures
    def buste_costume(self):
        """Veste, chemise et cravate."""
        T, P = self.T, self.P
        b = lambda f, qv=None: self.bx(P.b(f, qv))
        co = self.epaules(BLOUSE)
        self.cou(.48)
        che = [(-.46, -1.52, 1), (0, -1.86, 1), (.46, -1.52, 1), (.70, -2.2), (.42, -3.3), (.10, -4.6, 1), (-.10, -4.6, 1), (-.42, -3.3), (-.70, -2.2)]
        m = T.poser(T.forme(b(che)), TUNIQUE)
        T.ombre(m, .16)
        for s in (-1, 1):                          # pointes du col
            T.poser(T.forme(b([(.10 * s, -1.80, 1), (.50 * s, -1.42, 1), (.60 * s, -1.60, 1), (.40 * s, -2.18, 1)])), TUNIQUE, 'L', 'D')
        n = T.poser(T.forme(b([(-.15, -1.80, 1), (.15, -1.80, 1), (.10, -2.10, 1), (.20, -3.4), (.06, -4.6, 1), (-.06, -4.6, 1), (-.20, -3.4), (-.10, -2.10, 1)])), TISSU)
        T.ombre(n, .10)
        self.trait(b([(-.10, -2.10), (.10, -2.10)]), 'T', n)
        for s in (-1, 1):
            r = [(.44, -1.36, 1), (.70, -1.42), (1.0, -1.98), (1.10, -2.40, 1), (.84, -2.46, 1), (.96, -2.64, 1), (.66, -3.4), (.20, -4.6, 1), (.04, -4.6, 1), (.40, -3.1), (.56, -2.3), (.50, -1.75)]
            rv = T.forme(b([(x * s,) + tuple(k) for x, *k in r]))
            T.portee(rv, 0, -.10, co)
            T.poser(rv, BLOUSE, 'B'); T.ombre(rv, .10); T.eclat(rv, .05, 'L')

    def buste_pull(self):
        T, P = self.T, self.P
        self.epaules(BLOUSE)
        self.cou(.46, False)
        c = T.poser(T.forme(self.bx(P.b([(-.66, -1.36, 1), (-.44, -1.42, 1), (0, -1.60), (.44, -1.42, 1), (.66, -1.36, 1), (.72, -1.62), (.40, -1.86), (0, -1.94), (-.40, -1.86), (-.72, -1.62)]))), BLOUSE, 'L')
        for i in range(-6, 7):
            x = i * .11
            self.trait(self.bx(P.b([(x, -1.50 - .10 * (1 - abs(i) / 6)), (x * 1.08, -1.90 + .14 * abs(i) / 6)])), 'O', c)

    def buste_agent(self):
        """Veste, gilet, col montant et badge blanc."""
        T, P = self.T, self.P
        b = lambda f, qv=None: self.bx(P.b(f, qv))
        self.epaules(TUNIQUE)
        self.cou(.48)
        c = T.poser(T.forme(b([(-.66, -1.26, 1), (-.40, -1.44, 1), (0, -1.58), (.40, -1.44, 1), (.66, -1.26, 1), (.78, -1.62), (.40, -1.90), (0, -1.96), (-.40, -1.90), (-.78, -1.62)])), TUNIQUE, 'B')
        T.ombre(c, .10); T.eclat(c, .05)
        self.trait(b([(0, -1.60), (0, -1.94)]), 'T', c)
        g = T.poser(T.forme(b([(-1.05, -1.72, 1), (-.62, -1.84), (0, -2.04), (.62, -1.84), (1.05, -1.72, 1), (1.16, -2.4), (1.22, -4.6, 1), (-1.22, -4.6, 1), (-1.16, -2.4)])), GILET)
        T.ombre(g, .20)
        self.trait(b([(0, -2.04), (0, -4.6)]), 'T', g)
        for y in (-3.20, -3.32):
            self.trait(b([(-1.1, y), (1.1, y)]), 'D', g)
        (x, y), = [k[:2] for k in b([(-.62 * self.m, -2.74)])]
        T.poser(T.masque(_rect(x, y, .26, .10)), BADGE)

    def barbe(self):
        """Barbe de quelques jours : un aplat plus froid, posé sur les couleurs à la fin."""
        T, P = self.T, self.P
        F_ = [(-.90, -.20), (-.72, -.40), (-.48, -.62), (-.26, -.58), (0, -.56), (.26, -.58), (.48, -.62), (.72, -.40), (.90, -.20), (.95, -1.0), (.4, -1.5), (-.4, -1.5), (-.95, -1.0)]
        Q_ = [(-.84, -.18), (-.52, -.40), (-.06, -.64), (.36, -.58), (.62, -.56), (.84, -.58), (.94, -.62), (1.04, -.50), (1.2, -.30), (1.2, -1.0), (.8, -1.5), (.0, -1.5), (-.85, -1.0)]
        z = T.forme(P.t(F_, Q_, .8)) & self.m_peau
        (cx, cy), = [k[:2] for k in P.t([(0, -.82)], [(.62, -.82)], .9)]
        z &= ~T.ovale(cx, cy, .30, .11)
        T.teindre(z, (52, 46, 66), .30 * min(1.0, self.q['barbe']))

    def cheveux_courts(self):
        """Cheveux courts en épis, frange en pointes ; sous un chapeau ou un casque, seules les tempes dépassent."""
        T, P = self.T, self.P
        F_ = [(-.78, -.10, 1), (-.77, .26), (-.72, .48), (-.60, .42, 1), (-.52, .66), (-.34, .52, 1), (-.22, .76), (.02, .56, 1), (.14, .80), (.38, .60, 1), (.48, .76), (.66, .46, 1), (.75, .30), (.78, -.10, 1),
              (.98, -.06, 1), (1.05, .30), (1.09, .66), (1.18, .92, 1), (1.00, 1.04), (1.02, 1.28, 1), (.74, 1.30), (.64, 1.54, 1), (.34, 1.44), (.14, 1.64, 1), (-.10, 1.46), (-.40, 1.58, 1), (-.58, 1.32), (-.88, 1.32, 1), (-.92, 1.04), (-1.14, .92, 1), (-1.07, .62), (-1.05, .30), (-.98, -.06, 1)]
        Q_ = [(-.36, -.10, 1), (-.31, .22), (-.24, .46), (-.10, .38, 1), (.02, .64), (.22, .48, 1), (.34, .76), (.56, .56, 1), (.66, .82), (.84, .60, 1), (.92, .78), (1.02, .54, 1), (1.10, .56), (1.11, .46, 1),
              (1.12, .48, 1), (1.14, .60), (1.18, .78), (1.30, .98, 1), (1.12, 1.06), (1.18, 1.28, 1), (.92, 1.30), (.90, 1.54, 1), (.58, 1.46), (.42, 1.68, 1), (.14, 1.50), (-.18, 1.62, 1), (-.40, 1.36), (-.72, 1.36, 1), (-.82, 1.08), (-1.08, .96, 1), (-1.05, .62), (-1.07, .28), (-1.0, -.14, 1)]
        m = T.forme(P.t(F_, Q_, .1))
        if self.q['casque'] or self.q['chapeau']:
            m &= np.arange(T.h)[:, None] > T.oy - .60 * T.s
        T.portee(m, 0, -.08, self.m_peau)
        T.poser(m, CHEVEUX)
        T.ombre(m, .16)
        for (a, b, c), (d, e, f), r, t in (
                (((-.44, .74), (-.62, 1.06), (-.52, 1.32)), ((.12, .72), (-.20, 1.04), (-.30, 1.36)), .055, 'L'), (((-.06, .82), (-.14, 1.16), (.06, 1.44)), ((.44, .84), (.24, 1.16), (.26, 1.46)), .060, 'L'), (((.28, .84), (.40, 1.12), (.54, 1.36)), ((.74, .86), (.66, 1.14), (.74, 1.38)), .055, 'L'),
                (((.58, .74), (.76, .96), (.88, 1.18)), ((.96, .82), (1.0, 1.0), (1.04, 1.18)), .050, 'L'), (((-.26, .80), (-.40, 1.14), (-.26, 1.42)), ((.28, .80), (.02, 1.12), (-.02, 1.44)), .034, 'D'), (((.12, .84), (.12, 1.16), (.30, 1.40)), ((.60, .86), (.46, 1.16), (.50, 1.42)), .034, 'D'),
                (((.44, .80), (.60, 1.04), (.72, 1.26)), ((.86, .84), (.84, 1.06), (.90, 1.26)), .034, 'D'), (((-.62, .64), (-.82, .92), (-.78, 1.18)), ((-.06, .60), (-.46, .92), (-.60, 1.20)), .034, 'D'), (((-.88, .56), (-.94, .30), (-.90, .04)), ((-.42, .40), (-.64, .22), (-.88, .0)), .030, 'D'), (((.88, .56), (.94, .30), (.90, .04)), ((1.12, .6), (1.12, .58), (1.12, .56)), .030, 'D')):
            T.ton(T.ruban(P.t((a, b, c), (d, e, f), .3), [.0, r, .0]), t, m)
        self.m_chev = m

    def chapeau(self):
        """Feutre à large bord, un peu baissé : son ombre tombe sur les yeux."""
        T, P = self.T, self.P
        ex = P.sp * .9                             # tête baissée : le bord descend devant les yeux
        omb = T.forme(P.t([(-1.3, .24), (-.8, .30), (0, .34), (.8, .30), (1.3, .24), (1.3, 1.4), (-1.3, 1.4)], [(-1.2, .20), (-.5, .28), (.45, .32), (.95, .28), (1.4, .24), (1.4, 1.4), (-1.2, 1.4)], .4)) & self.m_peau
        T.V[omb] = np.minimum(T.V[omb], T.nv['O'])
        cF = [(-1.03, .70, 1), (-1.04, 1.14), (-.92, 1.58), (-.58, 1.86), (-.22, 1.84), (0, 1.74), (.22, 1.84), (.58, 1.86), (.92, 1.58), (1.04, 1.14), (1.03, .70, 1), (.5, .58), (-.5, .58)]
        cQ = [(-.99, .72, 1), (-1.02, 1.14), (-.90, 1.60), (-.52, 1.90), (-.06, 1.94), (.24, 1.84), (.50, 1.88), (.88, 1.80), (1.12, 1.48), (1.18, 1.10), (1.16, .72, 1), (.6, .60), (-.4, .60)]
        cal = T.poser(T.forme(P.t(cF, cQ, .1)), CASQUE)
        T.ombre(cal, .24); T.eclat(cal, .13)
        T.ton(T.ruban(P.t([(-.10, 1.72), (-.04, 1.50), (-.16, 1.26)], [(.22, 1.80), (.30, 1.56), (.16, 1.30)], .5), [.055, .040, .0]), 'O', cal)
        rub = T.forme(P.t([(-1.08, .62), (-.55, .52), (0, .50), (.55, .52), (1.08, .62), (1.08, .98), (.55, .90), (0, .88), (-.55, .90), (-1.08, .98)], [(-1.06, .64), (-.5, .54), (.1, .52), (.7, .54), (1.22, .64), (1.22, 1.0), (.7, .92), (.1, .90), (-.5, .92), (-1.06, 1.0)], .3)) & cal
        T.poser(rub, GILET, 'B', 'D')
        x, y = P._roule(_mix(0, .08, P.u), .68)
        a = T.ovale(x, y, 1.74, .25 - .5 * ex, P.incl)                # le bord, vu un peu par en dessous
        hau = a & ~_decale(a, 0, .30 * T.s) & ~cal
        T.poser(a & ~(cal & (np.arange(T.h)[:, None] < T.oy - (y - .02) * T.s)), CASQUE, 'D')
        T.ton(hau, 'B', a)
        T.ton(a & ~_decale(a, 0, -max(1, round(.05 * T.s))), 'O')
        self.bord = a

    def casque(self):
        """Casque d'agent, visière et jugulaire."""
        T, P = self.T, self.P
        cF = [(-.98, -.14, 1), (-1.14, .22), (-1.18, .74), (-1.02, 1.24), (-.62, 1.58), (0, 1.70), (.62, 1.58), (1.02, 1.24), (1.18, .74), (1.14, .22), (.98, -.14, 1), (.84, .04), (.80, .40), (.52, .56), (0, .62), (-.52, .56), (-.80, .40), (-.84, .04)]
        cQ = [(-.92, -.16, 1), (-1.12, .20), (-1.17, .74), (-.98, 1.26), (-.48, 1.62), (.16, 1.72), (.76, 1.56), (1.10, 1.20), (1.24, .76), (1.22, .54), (1.20, .50, 1), (1.12, .50), (1.08, .54), (.92, .58), (.52, .60), (.06, .54), (-.30, .36), (-.46, -.02)]
        m = T.forme(P.t(cF, cQ, .2))
        T.portee(m, 0, -.12, self.m_peau)
        for f_, q_ in (([(-.94, .0), (-.84, -.62), (-.40, -1.14), (0, -1.24)], [(-.70, .0), (-.56, -.60), (.0, -1.10), (.44, -1.24)]), ([(.94, .0), (.84, -.62), (.40, -1.14), (0, -1.24)], [(1.10, .1), (1.02, -.56), (.80, -1.02), (.44, -1.24)])):
            T.poser(T.ruban(P.t(f_, q_, .5), .045) & (self.m_peau | m | (T.M > 0)), GILET, 'B')
        T.poser(m, CASQUE)
        T.ombre(m, .22); T.eclat(m, .14)
        T.ton(T.ruban(P.t([(-.55, 1.34), (-.20, 1.48), (.20, 1.48)], [(-.30, 1.40), (.10, 1.52), (.50, 1.44)], .3), [.0, .055, .0]), 'H', m)
        ba = T.ruban(P.t([(-1.20, .56), (-.6, .66), (0, .70), (.6, .66), (1.20, .56)], [(-1.20, .54), (-.6, .62), (.1, .69), (.7, .68), (1.24, .62)], .3), .055) & m
        T.poser(ba, GILET, 'B', None)
        v = T.poser(T.forme(P.t([(-.86, .60), (-.5, .66), (0, .68), (.5, .66), (.86, .60), (.70, .46), (.36, .40), (0, .38), (-.36, .40), (-.70, .46)], [(-.10, .60), (.30, .67), (.72, .68), (1.10, .66), (1.36, .56), (1.26, .44), (1.02, .40), (.70, .39), (.32, .42), (.02, .50)], .8)), GILET, 'B')
        T.eclat(v, .05, 'H')

    # -------------------------------------------------------- vu de dos
    def dos(self, yaw):
        """De dos : v = 0 plein dos, 1 = on devine l'oreille et la joue. Le visage regarde au loin, vers la droite."""
        T, P, q = self.T, self.P, self.q
        v = clamp((math.pi - yaw) / .42, 0, 1.4)
        g = lambda a, b_: [(x + (X - x) * v, y + (Y - y) * v) + tuple(r) for (x, y, *r), (X, Y, *_) in zip(a, b_)]
        d = lambda a: [(x + .10 * v,) + tuple(r) for x, *r in a]
        co_ = q['coiffure']
        dessus = {'chale': TISSU, 'costume': BLOUSE, 'pull': BLOUSE}.get(q['tenue'], BLOUSE)
        if q['casque']:
            dessus = TUNIQUE
        db = lambda a: [(x - .34 * v,) + tuple(r) for x, *r in a]                              # le buste reste en arrière de la tête
        b = lambda f: self.bx(db(f))
        # dos du vêtement
        ep = T.poser(T.forme(b(g([(-.60, -1.36), (-1.0, -1.52), (-1.55, -1.66), (-1.95, -1.98), (-2.14, -2.6), (-2.25, -4.6, 1), (2.15, -4.6, 1), (2.05, -2.5), (1.90, -1.98), (1.52, -1.66), (1.0, -1.52), (.60, -1.36)],
                                  [(-.72, -1.36), (-1.02, -1.52), (-1.34, -1.70), (-1.62, -2.02), (-1.74, -2.6), (-1.80, -4.6, 1), (1.05, -4.6, 1), (1.02, -2.7), (.94, -2.2), (.82, -1.84), (.66, -1.56), (.48, -1.36)]))), dessus)
        if q['tenue'] == 'chale':                  # le châle s'arrête en arrondi
            z = ep & ~T.forme(b([(-2.6, -1.0, 1), (2.6, -1.0, 1), (2.3, -3.3), (1.60, -4.02), (.02, -4.22), (-1.56, -4.02), (-2.3, -3.3)]))
            T.M[z] = 0; T.V[z] = 0; ep &= ~z
        T.ombre(ep, .34)
        for s in (-1, 1):
            if s < 0 or v < .5:
                self.trait(b([(1.46 * s, -2.0), (1.40 * s, -2.6), (1.46 * s, -4.6)]) if v < .5 else b([(-.70, -2.0), (-.52, -2.6), (-.50, -4.6)]), 'D', ep)
            self.trait(b([(1.10 * s, -2.1), (.92 * s, -2.6), (.98 * s, -3.4)]), 'O', ep, [.0, .045, .0])
        if q['tenue'] != 'chale':
            self.trait(b([(.02, -1.8), (.03, -4.6)]), 'D', ep)
        # tête : la joue et l'oreille qu'on devine, puis la nuque
        l = .56 - .17 * q['fin']
        jo = g([(.70, .3), (.88, .0), (.84, -.35), (.62, -.62), (.10, -.70), (-.50, -.66), (-.80, -.35), (-.86, .1)], [(.70, .3), (1.04, .0), (1.0, -.42), (.90, -.80), (.58, -1.04), (.10, -.96), (-.70, -.50), (-.88, .1)])
        pe = T.poser(T.forme(jo), PEAU, 'B', 'D')
        self.m_peau = pe
        nu = T.poser(T.forme(d([(-l, -.30, 1), (l - .02, -.30, 1), (l - .04 - .10 * v, -.90)]) + db([(l, -1.60, 1), (-l - .02, -1.60, 1)]) + d([(-l + .02 - .16 * v, -.95)])), PEAU, 'B', None)
        T.ombre(nu, .18)
        if v > .3:
            self.trait([(.90 * v + .62 * (1 - v), -.82), (.70, -.98), (.50, -1.06)], 'D')
        T.ton(T.ovale(.05 * v, -.62, .95, .20), 'O', nu | pe)                                    # ombre des cheveux sur la nuque
        if q['moustache'] and v > .4:
            T.poser(T.forme([(.86, -.54), (1.00, -.53), (1.07, -.62), (1.08, -.74), (.99, -.72), (.88, -.68)]), POIL, 'O')
        if q['lunettes'] and v > .4:
            T.poser(T.ruban([(.80, .10), (1.09, .08)], max(.036, .95 * self.px)), MONTURE, 'B', None)
        # chevelure
        if co_ == 'long':
            c = [(0, 1.46), (.52, 1.37), (.92, 1.04), (1.12, .50), (1.20, -.20), (1.27, -1.10), (1.26, -1.90), (1.05, -2.50, 1), (.86, -2.34), (.66, -2.68, 1), (.42, -2.44), (.18, -2.74, 1), (0, -2.46), (-.18, -2.74, 1), (-.42, -2.44), (-.66, -2.68, 1), (-.86, -2.34), (-1.05, -2.50, 1), (-1.26, -1.90), (-1.27, -1.10), (-1.20, -.20), (-1.12, .50), (-.92, 1.04), (-.52, 1.37)]
            m = T.poser(T.forme(c), CHEVEUX)
            T.ombre(m, .16)
            for x in (-.92, -.62, -.34, -.08, .20, .48, .78, 1.0):
                T.ton(T.ruban([(x * .34, 1.20), (x * .92, .30), (x * 1.08, -.9), (x * 1.06, -2.2)], [.0, .032, .032, .0]), 'D', m)
            for i, x in enumerate((-.76, -.48, -.18, .10, .36, .62, .90)):                         # longues mèches qui ondulent
                a_ = .30 * (i % 3)
                self.lueur(T.ruban([(x * .62, 1.04), (x * .84 + .03, .72 - .2 * a_), (x * .94, .40 - .3 * a_)], [.0, .055, .0]), 'L', m)
                self.lueur(T.ruban([(x * 1.0, .10 - a_), (x * 1.02 + .06, -.45 - a_), (x * 1.04 - .04, -1.0 - a_), (x * 1.02 + .03, -1.5 - a_)], [.0, .046, .042, .0]), 'H' if i % 3 == 1 else 'L', m)
        elif co_ == 'chauve':
            m = T.poser(T.forme([(0, 1.36), (.56, 1.24), (.92, .80), (1.0, .20), (.80, -.30), (0, -.50), (-.80, -.30), (-1.0, .20), (-.92, .80), (-.56, 1.24)]), PEAU)
            T.ombre(m, .22)
        else:
            c = g([(0, 1.56), (.50, 1.46), (.88, 1.18), (1.06, .80), (1.10, .40), (1.02, .02), (.90, -.30), (.74, -.60, 1), (.56, -.52), (.38, -.70, 1), (.16, -.58), (-.04, -.76, 1), (-.22, -.58), (-.42, -.70, 1), (-.56, -.52), (-.76, -.60, 1), (-.90, -.30), (-1.02, .02), (-1.10, .40), (-1.06, .80), (-.88, 1.18), (-.50, 1.46)],
                  [(.10, 1.52), (.58, 1.42), (.94, 1.14), (1.10, .80), (1.10, .44), (.94, .14), (.74, -.16), (.62, -.52, 1), (.44, -.46), (.28, -.68, 1), (.06, -.56), (-.14, -.74, 1), (-.32, -.58), (-.52, -.70, 1), (-.64, -.52), (-.84, -.56, 1), (-.98, -.22), (-1.08, .10), (-1.12, .44), (-1.08, .82), (-.86, 1.20), (-.42, 1.48)])
            tufs = [([(-.02, 1.20), (-.30, 1.54), (-.70, 1.62)], .16), ([(.24, 1.20), (.16, 1.54), (-.20, 1.72)], .16), ([(.46, 1.10), (.48, 1.44), (.24, 1.62)], .15)] if co_ == 'docteur' else [([(-.40, 1.10), (-.50, 1.46), (-.74, 1.62)], .12), ([(.05, 1.20), (.10, 1.56), (.30, 1.74)], .12), ([(.46, 1.10), (.64, 1.40), (.90, 1.48)], .11)]
            if not (q['casque'] or q['chapeau']):
                for t_, r in tufs:                 # houppe et épis, de l'autre côté du crâne
                    T.eclat(T.poser(T.ruban(d(t_), [r, r, 0]), HOUPPE, 'B', 'D'), .06)
            m = T.poser(T.forme(c), CHEVEUX, 'B', 'D')
            if co_ == 'docteur' and not q['casque']:
                sous = m & (np.arange(T.h)[:, None] > T.oy - .62 * T.s)
                T.M[sous] = GRIS
            T.ombre(m, .22)
            x0 = -.10 * v
            for x, y1 in ((-.82, -.24), (-.46, -.44), (-.08, -.50), (.30, -.44), (.70, -.16)):
                T.ton(T.ruban([(x0 + x * .20, 1.30), (x0 + x * .72, .96), (x0 + x * .98, .50)], [.0, .034, .010]), 'D', m & (T.M != GRIS))
                T.ton(T.ruban([(x0 + x * 1.00, .46), (x0 + x * .98, .08), (x0 + x * .80, y1)], [.010, .034, .0]), 'D', m)
            for x in (-.64, -.28, .12, .50):
                T.ton(T.ruban([(x0 + x * .46, 1.16), (x0 + x * .86, .92), (x0 + x * .98, .70)], [.0, .055, .0]), 'L', m & (T.M != GRIS))
                T.ton(T.ruban([(x0 + x * 1.00, .44), (x0 + x * 1.02, .22), (x0 + x * .96, -.06)], [.0, .055, .0]), 'L', m)
        self.m_chev = m
        # oreilles
        if co_ != 'long':
            for s in ((1, -1) if v < .5 else (1,)):
                x = (.99 if s < 0 else _mix(.99, .84, v)) * s
                T.poser(T.forme([(x - .10 * s, .16), (x + .06 * s, .18), (x + .14 * s, .02), (x + .08 * s, -.20), (x - .06 * s, -.32), (x - .12 * s, -.10)]), PEAU)
                T.ton(T.ovale(x + .02 * s, -.02, .05, .12), 'O', T.M == PEAU)
        if q['bois']:
            self.bois()
        if q['miroir']:
            ba = d([(-1.12, .60), (-.55, .56), (0, .55), (.55, .58), (1.12, .66)])
            bn = T.poser(T.ruban(ba, .060) & _gonfle(m), BANDEAU, 'B')
            T.ton(T.fil([(x, y + .035) for x, y in ba]), 'H', bn)
        # col
        if q['tenue'] == 'chale':
            z = T.forme(b([(-.62, -1.30), (0, -1.40), (.62, -1.30), (.90, -1.56), (0, -1.78), (-.90, -1.56)])) & ~m
            T.poser(z, TISSU, 'L')
        else:
            z = T.poser(T.forme(b([(-.62, -1.18, 1), (0, -1.28), (.62, -1.18, 1), (.78, -1.60, 1), (0, -1.78), (-.78, -1.60, 1)])), dessus, 'B')
            T.ombre(z, .10); T.eclat(z, .05)
            if q['tenue'] == 'blouse' and not q['casque']:
                T.ton(T.fil(b([(-.86, -1.64), (-.40, -1.78), (0, -1.82), (.40, -1.78), (.86, -1.64)])), 'L', T.poser(T.ruban(b([(-.86, -1.66), (-.40, -1.80), (0, -1.84), (.40, -1.80), (.86, -1.66)]), .050), TUBE, 'B'))
        if q['chapeau']:
            cal = T.poser(T.forme(d([(-1.06, .66, 1), (-1.06, 1.14), (-.92, 1.58), (-.52, 1.88), (0, 1.86), (.52, 1.90), (.92, 1.60), (1.06, 1.14), (1.06, .66, 1), (.5, .56), (-.5, .56)])), CASQUE)
            T.ombre(cal, .24); T.eclat(cal, .13)
            rub = T.forme(d([(-1.12, .58), (0, .48), (1.12, .58), (1.12, .96), (0, .86), (-1.12, .96)])) & cal
            T.poser(rub, GILET, 'B', 'D')
            x, y = _mix(0, .10, v), .66
            a = T.ovale(x, y, 1.74, .22, .06 * v)
            T.poser(a & ~(cal & (np.arange(T.h)[:, None] < T.oy - (y - .02) * T.s)), CASQUE, 'O')
            T.ton(a & ~_decale(a, 0, .12 * T.s) & ~cal, 'L', a)
            T.ton(a & ~_decale(a, 0, -max(1, round(.05 * T.s))), 'D')
        if q['casque']:
            cal = T.poser(T.forme(d([(0, 1.70), (.62, 1.58), (1.02, 1.24), (1.18, .74), (1.14, .10), (.80, -.30), (0, -.42), (-.80, -.30), (-1.14, .10), (-1.18, .74), (-1.02, 1.24), (-.62, 1.58)])), CASQUE)
            T.ombre(cal, .24); T.eclat(cal, .14)
            T.poser(T.ruban(d([(-1.2, .30), (0, .22), (1.2, .30)]), .055) & cal, GILET, 'B', None)
        self.iris = {-1: (-.4, 0, False), 1: (.4, 0, False)}

    # -------------------------------------------------------- tout assembler
    def dessiner(self, yaw=0.0):
        q, P = self.q, self.P
        if yaw > 1.6:
            return self.dos(yaw)
        long_, tete = q['coiffure'] == 'long', q['chapeau'] or q['casque']
        if long_:
            self.cheveux_longs_fond()
        if q['casque']:
            self.buste_agent()
        else:
            {'chale': self.buste_chale, 'costume': self.buste_costume, 'pull': self.buste_pull}.get(q['tenue'], self.buste_docteur)()
        if not long_ and P.u < .7:
            self.oreille(1)
        self.peau()
        if q['barbe'] > .3 and not q['moustache']:
            self.barbe()
        self.yeux(); self.bouche()
        if q['moustache']:
            self.moustache()
        if not q['lunettes']:
            self.nez()
        if tete:
            self.sourcils()
        if long_:
            self.cheveux_longs()
        elif q['coiffure'] == 'docteur' and not q['casque']:
            self.cheveux_docteur()
        elif q['coiffure'] != 'chauve':
            self.cheveux_courts()
        if not long_:
            self.oreille(-1)
        if q['miroir'] and not tete:
            self.miroir()
        if q['bois']:
            self.bois()
        if q['lunettes']:
            self.lunettes(1)
            if P.u < .4:
                self.lunettes(-1); self.nez()
            else:
                self.nez(); self.lunettes(-1)
            self.pont()
        if q['casque']:
            self.casque()
        elif q['chapeau']:
            self.chapeau()
        if not tete:
            self.sourcils()

    def lunettes(self, s):
        """Un verre de lunettes et sa monture ; la teinte et les reflets du verre sont posés à la fin (voir visage)."""
        q, P, T, u = self.q, self.P, self.T, self.px
        (cx, cy), = [p[:2] for p in P.t([(.465 * s, .04 - q['glisse'])], [((.40 if s < 0 else 1.075), .04 - q['glisse'])], 1.1)]
        hw, hh, ep = .40 * _mix(1.0, (.94 if s < 0 else .60), P.u), .375, max(.080, 1.9 * u)

        def coins(e):
            w, h = hw - e, hh - e
            r, out = max(.03, min(.20, w * .7) - e), []
            for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
                for a in range(0, 91, 15):
                    an = math.radians(a0 + a)
                    out.append((cx + sx * (w - r) + r * math.cos(an), cy + sy * (h - r) + r * math.sin(an)))
            return np.array(out)
        inn = T.masque(coins(ep))
        self.verre[s] = (inn, cx, cy, hw, hh)
        an = T.poser(T.masque(coins(0)) & ~inn, MONTURE, 'B', None)
        T.eclat(an, .04, 'H', an & (np.arange(T.h)[:, None] < T.oy - (cy + hh - ep) * T.s))
        if s < 0:                                  # la branche, jusqu'à l'oreille
            ox, oy = P._roule(_mix(-1.0, -.80, P.u), .06)
            T.poser(T.ruban([(cx - hw + .04, cy + .12), (ox, oy)], max(.036, .95 * u)), MONTURE, 'B', None)

    def pont(self):
        T = self.T
        a, b = self.verre[-1], self.verre[1]
        x0, x1 = a[1] + a[3] - .05, b[1] - b[3] + .05
        T.poser(T.ruban([(x0, a[2] + .10), ((x0 + x1) / 2, a[2] + .16), (x1, b[2] + .10)], max(.040, .95 * self.px)), MONTURE, 'B', None)


def _entre(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


# ============================================================ rendu
def visage(scale=62, w=180, h=320, ox=86, oy=168, yaw=.62, pitch=0.0, roll=0.0, tyaw=None,
           sourcils=0.0, colere=0.0, peine=0.0, bouche=0.0, sourire=0.0,
           paupieres=.80, plisse=0.0, regard=(0.0, 0.0), pupille=1.0,
           lumiere=(.35, .45, .9), ambiance=.30, force=.80, teinte=None, contre=(), eclat=-.22, voile=0.0,
           reflet=None, sueur=0.0, paleur=0.0, carrure=1.0, contour=(18, 14, 28), perso=None, couleurs=None, vent=0.0,
           geste=None, gk=1.0, gcote=None, grain=None):
    """Un personnage, de la tête au buste, en pixel art à plat. Rend une image RGBA (w, h) transparente autour de lui.

    cadre      scale = pixels par demi-largeur de tête (30 : buste, 62 : gros plan, 120 : très gros plan) ;
               (ox, oy) = position du centre du visage ; grain = taille d'un pixel du dessin (choisie toute seule selon le cadre).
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
    yaw = (yaw + math.pi) % (2 * math.pi) - math.pi
    tyaw = yaw * .56 if tyaw is None else tyaw
    m = -1 if yaw < 0 else 1
    dos = yaw * m > 1.6                                # vu de dos ; de face, le dessin va jusqu'aux trois quarts prononcés
    q = {'open': round(bouche * 8) / 8, 'smile': round(sourire * 4) / 4, 'raise': round(sourcils * 4) / 4, 'frown': round(colere * 4) / 4, 'worry': round(peine * 4) / 4,
         'carrure': carrure, 'vent': round(vent * 4) / 4, 'paupieres': paupieres, 'plisse': plisse, 'regard': (regard[0] * m, regard[1]), 'pupille': pupille, 'glisse': 0.0}
    q.update({**DOCTEUR, **(perso or {})})
    gk = round(gk * 8) / 8 if geste and not dos else 0.0
    gc = (gcote or 0) * m * (-1 if geste and mains.GESTES[geste].get('proche') else 1) or 1            # -1 : la main vient de l'autre côté
    if geste == 'lunettes':
        q['glisse'] = mains.GLISSE * (1 - max(0.0, (gk - .6) / .4))
    n = grain or (1 if scale < 45 else 2 if scale < 92 else 3)
    L = np.array(lumiere, F); L /= np.linalg.norm(L); L[0] *= m
    A, K = ambiance, force
    ton = {'T': A * .30 + K * .02, 'D': A * .62 + K * .15, 'O': A * .85 + K * .22, 'B': A + K * .42, 'L': A + K * .62, 'H': A + K * .85}
    cw, ch = -(-w // n) + 2, -(-h // n) + 2
    X0, Y0 = int(math.floor((ox if m > 0 else w - ox) / n)), int(math.floor(oy / n))
    T = Toile(cw, ch, scale / n, X0 + .5, Y0 + .5, ton, (float(L[0]), float(L[1])))
    D = Dessin(T, Pose(yaw * m if dos else min(yaw * m, .85), pitch, roll * m, min(tyaw * m, .48)), q, L, m)
    D.dessiner(yaw * m)
    if gk > 0:
        mains.dessiner(D, geste, gk, gc, dict(main=MAIN, ongle=ONGLE, manche=BLOUSE if q['tenue'] != 'pull' and not q['casque'] else (TUNIQUE if q['casque'] else BLOUSE), objet=ACIER, lampe=LAMPE, planche=PLANCHE, papier=PAPIER))
    T.epurer((CHEVEUX, GRIS, HOUPPE, TISSU, LIN, BLOUSE, TUNIQUE, CASQUE, GILET))
    pal = {**RAMPES, **(couleurs or ({TUNIQUE: rampe((62, 80, 122), 7, eclat=.2)} if q['casque'] else {}))}
    rgb = T.couleurs(pal, teinte)
    paleur *= q.get('pale', 1.0)
    if paleur > 0:
        z = np.isin(T.M, (PEAU, ROSE, LEVRE, MAIN, ONGLE))
        rgb[z] = rgb[z] * (1 - .55 * paleur) + rgb[z].mean(1, keepdims=True) * np.array((1.0, 1.02, 1.04), F) * .55 * paleur
    plein = T.M > 0
    a = np.where(plein, 255.0, 0.0)
    _verres(T, D, rgb, a, plein, m, A, K, teinte, eclat, voile, contour)
    # liserés de contre-jour : une ligne d'un pixel, là où le bord du dessin fait face à la lumière
    dans = np.zeros_like(plein); dans[1:-1, 1:-1] = True
    bord = plein & dans & ~(_decale(plein, 1, 0) & _decale(plein, -1, 0) & _decale(plein, 0, 1) & _decale(plein, 0, -1))
    if contre and bord.any():
        g = gaussian_filter(np.pad(plein, 3, 'edge').astype(F), 1.4)[2:-2, 2:-2]
        gx, gy = (g[1:-1, :-2] - g[1:-1, 2:])[bord], (g[2:, 1:-1] - g[:-2, 1:-1])[bord]              # vers l'extérieur, y vers le haut
        nn = np.maximum(np.hypot(gx, gy), 1e-4)
        fin_ = np.where(T.M[bord] == CORNE, .55, 1.0)
        for d, col, f in contre:
            dx, dy = d[0] * m, d[1]
            k = (gx * dx + gy * dy) / nn / max(math.hypot(dx, dy), 1e-3)
            k = np.where(k > .92, 1.0, np.where(k > .58, .55, 0.0)) * min(1.0, f) * .88 * fin_
            rgb[bord] = rgb[bord] * (1 - k[:, None]) + np.array(col, F) * k[:, None]
    if sueur > 0:
        _sueur(T, D, rgb, sueur, min(1.0, .35 + .8 * (A + K) / 1.1))
    out = np.zeros((ch, cw, 4), np.uint8)
    out[:, :, :3] = np.clip(rgb, 0, 255); out[:, :, 3] = np.clip(a, 0, 255)
    img = Image.fromarray(out)
    if contour:
        img = outline(img, tuple(contour) + (255,))
    img = img.resize((cw * n, ch * n), Image.NEAREST)
    if reflet is not None and D.verre:
        img = _reflet(img, T, D, n, m, reflet)
    if m < 0:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    # la grille de pixels est attachée à la tête (pas à l'écran) : quand il bouge, le dessin glisse sans se déformer
    gx = (X0 + .5) * n if m > 0 else (cw - X0 - .5) * n
    fin = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    fin.paste(img, (int(round(ox - gx)), int(round(oy - (Y0 + .5) * n))))
    fin.yeux = [(ox + D.iris[s][0] * scale * m, oy - D.iris[s][1] * scale) for s in ((-1, 1) if m > 0 else (1, -1))]
    if getattr(D, 'lampe', None):                      # fx.closeup y accroche le faisceau
        x, y = D.lampe
        fin.lampe = (ox + x * scale * m, oy - y * scale, 0.0 if m > 0 else math.pi)
    return fin


def _verres(T, D, rgb, a, plein, m, A, K, teinte, eclat, voile, contour):
    """Teinte des verres et éclats de lumière."""
    lum = min(1.0, .35 + .8 * (A + K) / 1.1)
    clair = np.array((232, 246, 255), F) * lum * (1 if teinte is None else np.array(teinte[1], F))
    xx, yy = np.meshgrid(np.arange(T.w) + .5, np.arange(T.h) + .5)
    U, V = (xx - T.ox) / T.s, (T.oy - yy) / T.s
    derriere = ~np.isin(T.M, (MONTURE, MAIN, ONGLE, HOUPPE, ARGENT, MIROIR, ACIER, BLOUSE)) & ~D.devant_verre
    for s, (inn, cx, cy, hw, hh) in D.verre.items():
        z = inn & derriere
        ded, vide = z & plein, z & ~plein
        bord = _gonfle(ded) & vide                                     # le bord du visage, vu à travers le verre
        rgb[vide] = clair * np.array((.62, .78, .92), F); a[vide] = 60 + 180 * voile
        k = np.where(np.isin(T.M, (PUPILLE, CILS, IRIS)), .05, .13)[ded, None] * (1 - voile) + .90 * voile
        rgb[ded] = rgb[ded] * (1 - k) + clair * np.array((.82, .94, 1.0), F) * k
        r = (U - cx) * m - (V - cy) * .8
        r = z & (((r > -.20 + eclat) & (r < -.08 + eclat)) | ((r > -.01 + eclat) & (r < .035 + eclat)))
        rgb[ded & r] = rgb[ded & r] * .60 + clair * .40
        rgb[vide & r] = clair; a[vide & r] = np.maximum(a[vide & r], 130)
        if contour:
            rgb[bord] = np.array(contour[:3], F); a[bord] = 255
        D.vitre[s] = (z, r)


def _reflet(img, T, D, n, m, reflet):
    """Ce qu'il regarde, reflété dans ses verres : dessiné à la finesse du jeu pour rester lisible."""
    out, ima = np.array(img).astype(F), np.array(reflet.convert("RGBA")).astype(F)
    ih, iw = ima.shape[:2]
    zz = max(iw / .65, ih / .60)
    for s, (z, r) in D.vitre.items():
        _, cx, cy, hw, hh = D.verre[s]
        yy, xx = np.nonzero(np.repeat(np.repeat(z, n, 0), n, 1))
        u, v = ((xx + .5) / n - T.ox) / T.s - cx, (T.oy - (yy + .5) / n) / T.s - cy
        iu = np.clip((iw / 2 + u / hw * .325 * m * zz).astype(int), 0, iw - 1); iv = np.clip((ih / 2 - v / hh * .30 * zz).astype(int), 0, ih - 1)
        px = ima[iv, iu]
        k = px[:, 3:4] / 255.0 * np.where(r[yy // n, xx // n], .55, 1.0)[:, None]
        out[yy, xx, :3] = out[yy, xx, :3] * (1 - k) + px[:, :3] * k
        out[yy, xx, 3] = np.maximum(out[yy, xx, 3], px[:, 3])
    return Image.fromarray(out.astype(np.uint8))


GOUTTES = ((".w.", "wbb", "bbd", ".d."), ("..w..", ".wb..", ".bbb.", "wbbbd", "bbwbd", ".bbd.", "..d.."))


def _sueur(T, D, rgb, s, k):
    """Gouttes qui perlent au front et glissent le long de la joue la plus proche de nous."""
    P = D.P
    ch = ((((-.70, .50), (-.74, .05), (-.66, -.50), (-.44, -.96)), ((-.46, .42), (-.56, .00), (-.40, -.60), (-.02, -1.06))),
          (((-.40, .66), (-.70, .30), (-.70, -.20), (-.60, -.70)), ((.04, .66), (-.18, .28), (-.16, -.16), (-.16, -.62))),
          (((-.50, -.14), (-.52, -.45), (-.44, -.80), (-.30, -1.05)), ((.20, -.16), (.10, -.46), (.02, -.84), (.26, -1.10))))
    motif = GOUTTES[1 if T.s > 34 else 0]
    for i, (f_, q_) in enumerate(ch):
        if s < i * .22:
            continue
        u = (s + i * .37) % 1.0
        a = min(1.0, u * 6, (1 - u) * 6)
        c = P.t(f_, q_, .8)
        t = u ** 1.5 * (len(c) - 1); j = min(int(t), len(c) - 2)
        x, y = _entre(c[j], c[j + 1], t - j)
        X, Y = int(T.ox + x * T.s), int(T.oy - y * T.s)
        for yy, row in enumerate(motif):
            for xx, l in enumerate(row):
                x_, y_ = X + xx - len(row) // 2, Y + yy - len(motif) // 2
                if l != '.' and 0 <= x_ < T.w and 0 <= y_ < T.h and T.M[y_, x_] in (PEAU, ROSE, POIL):
                    c_ = np.array({'w': (238, 250, 255), 'b': (150, 204, 238), 'd': (70, 104, 150)}[l], F)
                    rgb[y_, x_] = rgb[y_, x_] * (1 - .9 * a) + c_ * (.35 + .65 * k) * .9 * a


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
