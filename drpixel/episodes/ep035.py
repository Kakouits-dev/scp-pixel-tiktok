"""Dr Pixel - Épisode 35 : « Derrière la porte » (SCP-303, The Doorman). FORMAT v3 « horreur rétro ».
Faits tirés de l'article : la chose apparaît derrière une porte ou une trappe fermée ; respiration sifflante audible à travers la porte ; peur paralysante chez
qui veut ouvrir, comparée à celle des araignées et des serpents, d'origine génétique ; jamais plus de 10 % du corps visible (givre et buée sur les vitres) ; tous les
témoins la décrivent pourtant en entier (pas de visage, une bouche démesurée, des dents humaines) ; incident 303-3 (le placard de la salle de pause, le pot de lait en
poudre) ; tests 303-1 et 303-2 (ordre d'ouvrir sous peine de mort, refus) ; incident 303-6 (un docteur mort de soif, cinq jours, sas de 4 m sur 4) ; addendum du
5/1/10 (la réserve du 2e étage, matériel de chirurgie, groupe électrogène, deux corps, caisson cryogénique, lait en poudre) ; deux entrées par pièce, à 10 m l'une de l'autre.
Mis en scène pour la visite : le docteur qui essaie d'ouvrir, la bouilloire, la fenêtre. Dans l'article la créature est décrite sans vêtement : elle n'est ici
qu'une ombre, une bouche ou des doigts ; il n'en est pas question. Aucune violence à l'image, les morts restent hors champ.
SCP-303 by AJAlkaline, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from lib import *
import chars
import face
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, snow_layers, crop2, shake, silhouette,
                closeup, reaction, epaule, faisceau, poussieres, titre, quand, minutage)
from decor import matiere, sol, salir, fissures, ombrer, eclairer, reflet, brume, bruit, en_couleurs
from sculpt import rampe

FORMAT = "v3"

NOIR = (10, 8, 14)
INK = (18, 16, 28)
GIVRE = (200, 226, 240)
AMBRE = (255, 206, 124)
FROID = (196, 226, 255)
VIOLET = (176, 120, 255)
ACIDE = (190, 232, 150)
ALERTE = (236, 70, 70)
ORANGE = (226, 104, 40)
OS = (226, 212, 176)
PEAU303 = (112, 58, 46)

SUJET = face.personne(coiffure='chauve', cheveux=(70, 54, 48), tenue='pull', tissu=(222, 100, 38), chemise=(230, 224, 212), barbe=.55, rides=.7, nez=.88, iris=(108, 84, 58), peau=(214, 162, 128))
CHERCHEUR = face.personne(coiffure='court', cheveux=(150, 96, 52), tenue='blouse', tissu=(120, 140, 160), chemise=(226, 230, 236), lunettes=True, jeune=.35, nez=.70, iris=(92, 116, 140), barbe=.15)
AGENT = dict(perso=face.AGENT)


# ============================================================ bruitages propres à l'épisode (synthèse originale)
_base = getattr(fx, '_sfx_base', fx.sfx)
fx._sfx_base = _base


def _sfx(kind, p=None):
    SR, T, dec = fx.SR, fx._T, fx._dec
    if kind == 'siffle':                                              # une respiration malade : inspiration, puis long souffle qui siffle
        g = 1.0 if p is None else float(p); d = 2.3; t = T(d)
        e = np.exp(-((t - .42) / .22) ** 2) * .6 + np.clip((t - .78) / .25, 0, 1) * np.clip((2.25 - t) / .9, 0, 1)
        x = fx.bp(fx._noise(d), 380, 1500) * e * .75
        for f, a, v in ((612, .10, 5.1), (905, .075, 6.7), (1370, .035, 4.3)):
            f_ = f * (1 + .035 * np.sin(2 * np.pi * v * t) + .05 * np.sin(2 * np.pi * .9 * t))
            x += np.sin(2 * np.pi * np.cumsum(f_) / SR) * e * a * (.6 + .4 * np.sign(np.sin(2 * np.pi * 19 * t)))
        return x * .50 * g
    if kind == 'bouilloire':                                          # p = durée ; monte, chante, retombe
        d = float(p or 2.5); t = T(d)
        f = 1500 + 760 * np.clip(t / (d * .45), 0, 1) - 900 * np.clip((t - d + .5) / .5, 0, 1) ** 2 + 22 * np.sin(2 * np.pi * 7 * t)
        e = np.clip(t / (d * .4), 0, 1) ** 1.4 * np.clip((d - t) / .45, 0, 1)
        ph = 2 * np.pi * np.cumsum(f) / SR
        return (np.sin(ph) + .35 * np.sin(2 * ph) + fx.bp(fx._noise(d), 1800, 6000) * .5) * e * .085
    if kind == 'givre':                                               # craquements de glace
        d = .9; x = fx.hp(fx._noise(d), 2600) * (fx._rs.rand(int(d * SR)) > .9965) * 5
        return fx._echo(fx.bp(x, 2400, 9000) * dec(d, 1.8), ((.03, .5), (.07, .3))) * .34
    if kind == 'poignee':                                             # une poignée qui grelotte
        d = .42; out = np.zeros(int(d * SR))
        for i in range(6):
            q = fx._ps(fx._sine(1180 + 90 * (i % 3), .04) * dec(.04, 90), fx.hp(fx._noise(.01), 3000) * dec(.01, 260))
            fx._add(out, i * .062, q, .30 * (1 - i * .1))
        return out * .55
    if kind == 'moteur':                                              # le groupe électrogène, derrière le mur ; p = durée
        d = float(p or 4); t = T(d)
        x = fx.lp(fx._sq(31 + .8 * np.sin(t * 3), d, .35) + fx._sq(62.5, d, .5) * .5 + fx._noise(d) * .6, 260)
        return x * np.minimum(1, t / .5) * np.clip((d - t) / .5, 0, 1) * .22
    return _base(kind, p)


fx.sfx = _sfx
CYCLE = 2.6                                                           # une respiration complète


def haleine(t):
    """0..1 : la buée posée sur la vitre par le souffle (inspiration, souffle, puis elle s'efface)."""
    u = (t % CYCLE) / CYCLE
    return ease((u - .28) / .24) if u < .55 else 1 - .92 * ease((u - .60) / .40)


def souffler(cle, t0, t1, g=1.0):
    """Une respiration sifflante toutes les CYCLE secondes entre t0 et t1, calée sur haleine(t - t0)."""
    n = 0
    while t0 + n * CYCLE < t1 - .5:
        once((cle, n), 'siffle', g, t=t0 + n * CYCLE); n += 1


# ============================================================ la chose : une bouche, une ombre, des doigts
@lru_cache(maxsize=256)
def bouche(w, h, ouv=.35, sans_fond=False):
    """Une rangée de dents humaines, trop grandes et trop nombreuses, à plat en gros pixels. ouv 0..1 : mâchoires serrées ou écartées."""
    im = new(w, h); d = ImageDraw.Draw(im)
    cx, cy = w / 2, h * .5
    tons = ((112, 86, 72), (170, 148, 112), (222, 206, 166), (248, 240, 212))
    if not sans_fond:
        pts = [(cx + math.cos(a) * w * .495, cy + math.sin(a) * h * (.44 + .06 * ouv) - math.cos(a) ** 2 * h * .13) for a in np.linspace(0, math.tau, 40)]
        d.polygon(pts, fill=rgba((92, 34, 40)))
        d.polygon([(cx + (x - cx) * .95, cy + (y - cy) * .84 + h * .02) for x, y in pts], fill=rgba((140, 58, 58)))
        d.polygon([(cx + (x - cx) * .91, cy + (y - cy) * .62) for x, y in pts], fill=rgba((20, 8, 14)))
    n = 11 if w > 90 else (9 if w >= 34 else (7 if w > 24 else 5))
    ec = h * .20 * ouv
    for haut in (0, 1):                                               # les dents du bas d'abord, celles du haut par-dessus
        m = n if haut else n - 1
        for i in range(m):
            a, b = [math.sin(((i + k) / m * 2 - 1) * 1.28) / math.sin(1.28) for k in (0, 1)]
            u = (a + b) / 2
            x0, x1 = cx + a * w * .455, cx + b * w * .455
            hd_ = h * (.40 if haut else .33) * (1 - .42 * u * u) * (1 + .10 * math.sin(i * 2.7 + haut))
            base = cy - u * u * h * .13
            if haut:
                y0, y1 = base - hd_ + h * .06 - ec, base + h * .06 - ec
            else:
                y0, y1 = base + h * .07 + ec, base + h * .07 + ec + hd_
            r = max(1, int((x1 - x0) * .32)); x1 = max(x1, x0 + 2); y1 = max(y1, y0 + 1)
            d.rounded_rectangle([x0, y0, x1 - 1, y1], radius=r, fill=rgba(tons[0]))
            if x1 - x0 > 3:
                d.rounded_rectangle([x0 + 1, y0 + 1, x1 - 2, y1 - 1], radius=r, fill=rgba(tons[2]))
                d.line([x1 - 2, y0 + r, x1 - 2, y1 - r], fill=rgba(tons[1])); d.line([x0 + 1 + r // 2, (y1 if haut else y0) + (-1 if haut else 1), x1 - 2 - r // 2, (y1 if haut else y0) + (-1 if haut else 1)], fill=rgba(tons[1]))
            if x1 - x0 > 6:
                d.line([x0 + 3, y0 + r + 1, x0 + 3, y1 - r - 2], fill=rgba(tons[3])); d.line([x0 + 4, y0 + r + 2, x0 + 4, (y0 + y1) / 2], fill=rgba(tons[3]))
    return im


@lru_cache(maxsize=64)
def ombre(h, pose='debout', bras=0):
    """La silhouette, toujours pleine et sans détail : trop maigre, des bras trop longs, une tête lourde. Toile (h x .62, h)."""
    k = 3; S = h * k; w = int(h * (.62 if pose != 'accroupi' else 1.0))
    im = Image.new('L', (w * k, S), 0); d = ImageDraw.Draw(im)
    cx = w * k / 2

    def P(x, y):
        return cx + x * S, S * (1 - y)

    def os_(pts, r0, r1):
        n = 14
        for (xa, ya), (xb, yb), ra, rb in zip(pts, pts[1:], np.linspace(r0, r1, len(pts))[:-1], np.linspace(r0, r1, len(pts))[1:]):
            for i in range(n + 1):
                u = i / n; x, y = P(lerp(xa, xb, u), lerp(ya, yb, u)); r = lerp(ra, rb, u) * S
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)

    def main_(x, y, s, bas=-1, L=.10):
        for j, a in enumerate((-.5, -.17, .17, .5)):
            os_([(x, y), (x + math.sin(a) * L * .6 + s * .01, y + bas * L * .55), (x + math.sin(a * .7) * L + s * .012, y + bas * L * (1.05 - .1 * abs(j - 1.5)))], .013, .005)
    if pose == 'debout':
        os_([(-.010, .922), (.008, .920), (0, .885), (0, .858)], .058, .064); os_([(-.026, .846), (.026, .846)], .046, .046)     # crâne bas, mâchoire énorme
        os_([(0, .82), (0, .74)], .022, .030); os_([(-.125, .745), (0, .770), (.125, .74)], .024, .024)
        os_([(0, .72), (0, .62), (0, .53), (0, .50)], .088, .044)
        for s in (-1, 1):
            os_([(s * .026, .50), (s * .072, .26), (s * .056, .012)], .030, .014); os_([(s * .058, .012), (s * .085, .008)], .013, .008)
            l = .06 * bras * (s > 0)
            os_([(s * .118, .75), (s * (.165 + l), .56 + l * 2.2), (s * (.135 + l * 2), .37 + l * 6)], .022, .013); main_(s * (.135 + l * 2), .36 + l * 6, s, -1 if not l else 1)
    elif pose == 'accroupi':                                          # en boule, de profil, le front contre les genoux
        d.polygon([P(-.30, .06), P(-.34, .34), P(-.24, .62), P(-.02, .76), (P(.10, .60)), P(.02, .30), P(.0, .06)], fill=255)
        os_([(-.24, .11), (-.30, .36), (-.22, .60), (-.02, .72)], .11, .085); os_([(.06, .70), (.17, .60)], .085, .075); os_([(.10, .57), (.26, .56)], .05, .045)
        os_([(-.20, .10), (.20, .47)], .085, .055); os_([(.21, .47), (.13, .05)], .050, .030); os_([(.12, .03), (.32, .022)], .026, .018)
        os_([(-.06, .60), (.08, .34), (.29, .30)], .036, .022)
        for j in range(4):
            os_([(.29, .32 - j * .025), (.36, .28 - j * .03), (.33, .20 - j * .02)], .013, .007)
    a = np.asarray(im.resize((w, h), Image.BOX)) > 110
    out = np.zeros((h, w, 4), np.uint8); out[a] = (12, 9, 16, 255)
    return Image.fromarray(out)


def avec_dents(spr, h, force=.6):
    """Un éclat de dents dans l'ombre : on ne voit rien d'autre d'elle."""
    out = spr.copy(); d = ImageDraw.Draw(out); cx, y = spr.width // 2, int(h * .138); u = max(1, round(h / 63))
    n = 5; x0 = cx - (n * (u + 1)) // 2; iv, om = mix((12, 9, 16), (236, 222, 184), force), mix((12, 9, 16), (150, 128, 104), force)
    for i in range(n):
        x = x0 + i * (u + 1); c = abs(i - n // 2) // 2
        d.rectangle([x, y + c, x + u - 1, y + u + 1], fill=rgba(iv)); d.point((x + u - 1, y + u + 1), fill=rgba(om)); d.rectangle([x, y + u + 3, x + u - 1, y + 2 * u + 3 - c], fill=rgba(om))
    return out


def liserer(spr, col, cote='droite', force=.7):
    """Un bord allumé sur une silhouette noire."""
    a = np.array(spr); m = a[:, :, 3] > 0
    dx = -1 if cote == 'droite' else 1
    b = m & ~np.roll(m, dx, 1)
    a[b, :3] = (a[b, :3] * (1 - force) + np.array(col) * force).astype(np.uint8)
    return Image.fromarray(a)


def doigts(im, x, y, L, sens=1, n=4, ecart=15, col=(118, 74, 66), ep=6, t=0.0, contour=True):
    """De longs doigts secs qui se referment sur le bord d'une porte (sens = 1 : vers la droite) : phalanges fines, jointures, ongles."""
    c = new(im.width, im.height); d = ImageDraw.Draw(c)
    fonce, clair = mix(col, (24, 12, 24), .55), mix(col, (236, 190, 160), .42)
    for i in range(n):
        l = L * (.78, 1.0, .94, .70)[i % 4]; yy = y + i * ecart; q = math.sin(t * 2.1 + i * 1.3) * 1.2
        pts = [(x - sens * 6, yy + 3), (x + sens * l * .30, yy - 4 - q), (x + sens * l * .66, yy + 1 - q * .5), (x + sens * l * .92, yy + l * .20 + q)]
        ray = [ep * .5, ep * .46, ep * .40, ep * .28]
        for dy, cc in ((0, col), (.55, fonce), (-.55, clair)):
            for (a, b, ra, rb) in zip(pts, pts[1:], ray, ray[1:]):
                for k in range(13):
                    u = k / 12; px, py, r = lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(ra, rb, u) * (1 - .16 * math.sin(u * math.pi))
                    if dy == 0:
                        d.ellipse([px - r, py - r, px + r, py + r], fill=rgba(cc))
                    elif u % .1 < .09:
                        d.point((px, py + dy * r * 1.5), fill=rgba(cc))
        for (jx, jy), r in zip(pts[1:3], ray[1:3]):
            d.ellipse([jx - r * 1.25, jy - r * 1.2, jx + r * 1.25, jy + r * 1.2], fill=rgba(col)); d.line([jx - r * .7, jy - r * .6, jx + r * .5, jy - r * .7], fill=rgba(clair)); d.line([jx - 1, jy + r * .5, jx + 1, jy + r * .5], fill=rgba(fonce))
        tx, ty = pts[3]
        d.polygon([(tx - sens * 2, ty - 2), (tx + sens * ep * .7, ty + ep * .9), (tx - sens * 2, ty + 2)], fill=rgba((214, 200, 168)))
    im.alpha_composite(outline(c) if contour else c)


@lru_cache(maxsize=128)
def _verre(w, h, col, force):
    """Verre cathédrale rétroéclairé : grain martelé, plus clair au centre."""
    yy, xx = np.mgrid[0:h, 0:w]
    q = np.hypot((xx - w * .5) / (w * .75), (yy - h * .45) / (h * .72))
    v = np.clip(.80 - .34 * q + (bruit(w, h, 4, 41, 2) - .5) * .20, 0, .99) * force
    return en_couleurs(v.astype(np.float32), col, 9, eclat=.55)


@lru_cache(maxsize=64)
def _flou_ombre(w, h, hs, dx, dy, r):
    """L'ombre derrière la vitre (alpha 0..1), floue comme un corps à vingt centimètres du verre."""
    m = Image.new('L', (w, h), 0); o = ombre(hs)
    m.paste(255, (int(w / 2 - o.width / 2 + dx), int(dy)), o.split()[3])
    return gaussian_filter(np.asarray(m).astype(np.float32) / 255, r)


def vitre(w, h, t, col=(206, 184, 112), presence=1.0, buee=None, givre=.45, dents=True, force=1.0, haut=None, sc=2.6, seed=7, dx=0):
    """Une vitre dépolie avec quelque chose derrière : ombre, givre qui mord les bords, buée du souffle, et la marque des dents dedans."""
    a = np.asarray(_verre(w, h, tuple(col), round(force, 1))).astype(np.float32)[:, :, :3].copy()
    buee = haleine(t) if buee is None else buee
    if presence > 0:
        o = _flou_ombre(w, h, int(h * sc * .72), dx + round(math.sin(t * .9) * 1.2), int(h * .16 if haut is None else haut), max(1.0, w * .022))
        a *= 1 - .80 * presence * o[:, :, None]
    yy, xx = np.mgrid[0:h, 0:w]
    tr = BAYER[yy % 4, xx % 4] - .5
    bord = np.minimum(np.minimum(xx, w - 1 - xx) / (w * .5), np.minimum(yy, h - 1 - yy) / (h * .5))
    g = np.clip((givre * 1.05 - bord + (bruit(w, h, 9, seed, 3) - .5) * .75 + tr * .14) * 3.2, 0, 1)[:, :, None] * (givre > 0)
    cristal = (bruit(w, h, 3, seed + 2, 2) > .55)[:, :, None]
    a = a * (1 - g * .80) + np.where(cristal, np.array((232, 244, 252)), np.array((152, 186, 214))) * g * .80
    if buee > .02:
        mx, my = w * .5 + dx, h * .60
        r = w * (.20 + .30 * buee)
        k = np.clip((1.15 - np.hypot((xx - mx) / r, (yy - my) / (r * .78)) + (bruit(w, h, 7, seed + 5, 2) - .5) * .5 + tr * .12) * 2.4, 0, 1)[:, :, None] * min(1, buee * 1.3) * .88 * presence
        a = a * (1 - k) + np.array((226, 238, 242)) * k
        if dents and buee > .45:                                       # les dents touchent le verre
            bw, bh = int(w * .66), int(w * .34)
            b = np.asarray(bouche(bw, bh, .20)).astype(np.float32)
            x0, y0 = int(mx - bw / 2), int(my - bh / 2)
            q = (b[:, :, 3:] / 255) * ease((buee - .45) / .4) * .86 * presence * np.clip(k[y0:y0 + bh, x0:x0 + bw] * 1.5, 0, 1)
            z = a[y0:y0 + bh, x0:x0 + bw]
            a[y0:y0 + bh, x0:x0 + bw] = z * (1 - q) + (b[:, :, :3] * .92 + np.array((18, 20, 26))) * q
    out = np.full((h, w, 4), 255, np.uint8); out[:, :, :3] = np.clip(a, 0, 255)
    return Image.fromarray(out)


# ============================================================ figurants
def figurant(perso, tissu, pantalon, peau=(222, 176, 148), t=0.0, marche=None, front='down', back='down', cri=False, rim=(FROID, 'droite'), tete=(0, 0), regard=(0, 0), blink=None, tenue='uniforme'):
    """Un figurant en pied (36x66, pieds à y = 63) : le corps animé des agents, avec sa propre tête dessinée à plat."""
    blink = auto_blink(t, 2.3) if blink is None else blink
    im, X = _figurant(perso, tissu, pantalon, peau, None if marche is None else round((marche % 1) * 16) % 16 / 16, front, back, cri, tete, blink, tenue)
    out = fx.rim_light(im, *rim, .62) if rim else im.copy()
    out.main = X
    return out


@lru_cache(maxsize=512)
def _figurant(nom, tissu, pantalon, peau, marche, front, back, cri, tete, blink, tenue):
    perso = {'sujet': SUJET, 'chercheur': CHERCHEUR}[nom]
    out, P_, g = chars._corps(marche, False, front, back, 0, True, 0, tenue, (tissu, pantalon, peau))
    out = out.copy(); o = rampe(tissu, 6, eclat=.22)
    gris = [sum(c) for c in rampe((56, 58, 70), 5, eclat=.2)]
    for y, x in zip(*np.nonzero(P_ == 11)):                            # pas de gilet : de la toile
        k = int(np.argmin([abs(int(out[y, x, :3].sum()) - v) for v in gris])); out[y, x, :3] = o[min(5, k + 1)]
    im = Image.fromarray(out); cx, up = g['cx'], int(round(g['up']))
    v = face.visage(scale=7.4, w=40, h=34, ox=18, oy=14, yaw=.55, paupieres=0.0, bouche=.9 if cri else 0.0, grain=1, contour=None, ambiance=.34, force=.72, perso={**perso['perso'], 'sourcil': .05, 'rides': 0, 'barbe': .3}, couleurs=perso['couleurs'])
    vd = ImageDraw.Draw(v)
    for ex, ey in v.yeux:                                              # des yeux lisibles à cette taille
        ex, ey = round(ex), round(ey)
        vd.rectangle([ex - 2, ey - 3, ex + 2, ey + 2], fill=rgba(peau)); vd.line([ex - 1, ey - 3, ex + 1, ey - 3], fill=rgba(mix(peau, (40, 24, 30), .7)))
        if blink:
            vd.line([ex - 1, ey, ex + 1, ey], fill=rgba(mix(peau, (40, 24, 30), .7)))
        else:
            vd.rectangle([ex - 1, ey - 1, ex + 1, ey + 1], fill=rgba((244, 246, 248))); vd.rectangle([ex, ey - 1, ex + 1, ey + 1], fill=rgba((34, 28, 40)))
    v = np.array(v); v[24:] = 0
    im2 = new(36, 66); im2.alpha_composite(im)
    paste(im2, Image.fromarray(v).crop((2, 0, 38, 34)), cx - 16 + tete[0], max(0, up - 1 + tete[1]))
    a = np.array(im2); m = (P_ == 8) | (P_ == 9); a[m] = out[m]
    return outline(Image.fromarray(a)), (int(round(g['hx'])), int(round(g['hy'])))


def detenu(**kw):
    return figurant('sujet', ORANGE, (186, 82, 40), (214, 162, 128), **kw)


@lru_cache(maxsize=32)
def assis(jour=0, blink=False):
    """Le chercheur assis contre le mur, genoux relevés, tourné vers la droite (46x44, sol à y = 42). jour 0..2 : il s'affaisse."""
    im = new(46, 44); d = ImageDraw.Draw(im); b = jour * 2
    bl, bo, bh = (206, 212, 224), (150, 158, 182), (240, 243, 248)
    d.polygon([(7, 40), (6, 24 + b), (10, 17 + b), (18, 17 + b), (22, 26 + b), (22, 40)], fill=rgba(bl)); d.polygon([(7, 40), (6, 24 + b), (9, 18 + b), (11, 22 + b), (11, 40)], fill=rgba(bo)); d.line([(11, 17 + b), (17, 17 + b)], fill=rgba(bh))
    d.line([(18, 38), (31, 24 + b // 2)], fill=rgba((66, 78, 104)), width=7); d.line([(31, 24 + b // 2), (35, 39)], fill=rgba((54, 64, 90)), width=6); d.line([(18, 36), (29, 24 + b // 2)], fill=rgba((92, 106, 134)))
    d.rounded_rectangle([32, 38, 42, 42], radius=1, fill=rgba((70, 48, 42))); d.line([33, 38, 38, 38], fill=rgba((116, 82, 64)))
    d.line([(15, 22 + b), (24, 30 + b // 2), (31, 25 + b)], fill=rgba(bl), width=4); d.line([(15, 24 + b), (24, 32 + b // 2), (31, 27 + b)], fill=rgba(bo)); d.ellipse([29, 22 + b, 34, 27 + b], fill=rgba((236, 184, 146)))
    hx, hy = 10 + jour, 2 + b + jour * 2
    d.rounded_rectangle([hx, hy + 2, hx + 13, hy + 15], radius=4, fill=rgba((238, 190, 152))); d.rectangle([hx, hy + 8, hx + 4, hy + 14], fill=rgba((196, 138, 112))); d.rectangle([hx + 12, hy + 8, hx + 14, hy + 11], fill=rgba((246, 206, 170)))
    d.rounded_rectangle([hx - 1, hy, hx + 13, hy + 6], radius=3, fill=rgba((136, 86, 50))); d.rectangle([hx - 1, hy + 3, hx + 3, hy + 11], fill=rgba((112, 68, 42))); d.line([hx + 3, hy + 1, hx + 10, hy + 1], fill=rgba((188, 132, 80)))
    if blink or jour == 2:
        d.line([hx + 9, hy + 9, hx + 11, hy + 9], fill=rgba((90, 52, 46)))
    else:
        d.rectangle([hx + 9, hy + 8, hx + 10, hy + 10], fill=rgba((36, 34, 48))); d.point((hx + 9, hy + 8), fill=rgba((255, 255, 255)))
    d.rectangle([hx + 7, hy + 7, hx + 12, hy + 11], outline=rgba((40, 38, 58))); d.line([hx + 3, hy + 8, hx + 7, hy + 8], fill=rgba((40, 38, 58)))
    d.line([hx + 9, hy + 13, hx + 11, hy + (13 if jour == 0 else 14)], fill=rgba((150, 78, 72)))
    if jour:
        d.point([(hx + 6, hy + 13), (hx + 8, hy + 14), (hx + 10, hy + 15), (hx + 5, hy + 12)], fill=rgba((168, 118, 88)))
    return outline(im)


@lru_cache(maxsize=32)
def _main(tendue=1.0, col=(236, 184, 140)):
    """La main du docteur en très gros plan (gros pixels de 2) : manche de blouse, poignet, doigts ouverts vers la gauche. Toile 180x150."""
    im = new(90, 75); d = ImageDraw.Draw(im)
    om, cl = mix(col, (110, 44, 52), .42), mix(col, (255, 240, 214), .6)
    d.polygon([(90, 40), (58, 28), (54, 48), (90, 74)], fill=rgba((236, 240, 248))); d.polygon([(90, 60), (55, 44), (54, 48), (90, 74)], fill=rgba((170, 182, 208))); d.line([(58, 28), (90, 40)], fill=rgba((255, 255, 255)))
    d.polygon([(58, 28), (62, 29), (58, 50), (54, 48)], fill=rgba((46, 168, 160)))
    d.polygon([(57, 31), (40, 24), (30, 26), (28, 38), (36, 46), (54, 46)], fill=rgba(col)); d.polygon([(36, 46), (28, 38), (34, 40), (54, 43), (54, 46)], fill=rgba(om)); d.line([(41, 25), (56, 31)], fill=rgba(cl))
    for i, (y, L, dy) in enumerate(((27, 25, -5), (31, 28, -2), (35, 26, 1), (39, 20, 4))):
        x0 = 33; L = L * tendue; mx, my = x0 - L * .5, y + dy * .6 - (1 - tendue) * 3; ex, ey = x0 - L, y + dy + (1 - tendue) * 8
        d.line([(x0 + 3, y), (mx, my), (ex, ey)], fill=rgba(col), width=5, joint='curve'); d.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=rgba(col))
        d.line([(x0 + 1, y + 2), (mx, my + 2), (ex, ey + 2)], fill=rgba(om)); d.line([(x0, y - 2), (mx, my - 2)], fill=rgba(cl)); d.rectangle([ex - 2, ey - 2, ex, ey - 1], fill=rgba((255, 222, 206)))
    d.line([(44, 26), (36, 17), (27, 13)], fill=rgba(col), width=6, joint='curve'); d.ellipse([24, 10, 30, 16], fill=rgba(col)); d.line([(45, 28), (37, 20), (28, 15)], fill=rgba(om)); d.rectangle([24, 11, 26, 12], fill=rgba((255, 222, 206)))
    return outline(im).resize((180, 150), Image.NEAREST)


# ============================================================ S1 : le vieux couloir, la porte vitrée
def _poser(dst, tex, x, y):
    dst.paste(tex, (int(x), int(y)))


@lru_cache(None)
def _couloir():
    im = new(W, H)
    _poser(im, matiere('platre', W, 190, (128, 118, 92), 11), 0, 0); salir(im, (84, 74, 48), .56, 5, 30, (0, 0, W, 180)); fissures(im, 5, 4, (0, 20, W, 170), 44)
    _poser(im, matiere('carrelage', W, 78, (52, 92, 84), 6, taille=11), 0, 184)
    d = DR(im)
    d.rectangle([0, 178, W, 185], fill=rgba((64, 44, 38))); d.line([0, 178, W, 178], fill=rgba((128, 92, 70))); d.line([0, 186, W, 186], fill=rgba((20, 26, 30)))
    d.rectangle([0, 254, W, 262], fill=rgba((38, 40, 44))); d.line([0, 254, W, 254], fill=rgba((92, 100, 102)))
    im.alpha_composite(sol('carrelage', 58, (96, 92, 82), 21, taille=22), (0, 262))
    # l'encadrement, l'imposte et la porte de bois
    d.rectangle([34, 62, 146, 262], fill=rgba((40, 28, 28))); _poser(im, matiere('planches', 106, 197, (96, 62, 44), 3, taille=18), 37, 65)
    d.rectangle([44, 98, 136, 262], fill=rgba((22, 16, 20)))
    _poser(im, matiere('planches', 86, 158, (128, 76, 48), 8, taille=22), 47, 101)
    d.rectangle([44, 70, 136, 92], fill=rgba((26, 20, 24))); im.alpha_composite(_verre(88, 18, (206, 184, 112), .8), (46, 72))
    for x in (74, 104):
        d.rectangle([x, 70, x + 3, 92], fill=rgba((60, 40, 34)))
    for (x0, y0, x1, y1) in ((54, 214, 86, 248), (94, 214, 126, 248)):                                         # panneaux moulurés
        d.rectangle([x0, y0, x1, y1], outline=rgba((62, 34, 28))); d.line([x0, y1, x1, y1], fill=rgba((176, 116, 76))); d.line([x1, y0, x1, y1], fill=rgba((170, 110, 72)))
    d.rectangle([54, 108, 126, 206], fill=rgba((44, 26, 26))); d.line([54, 207, 126, 207], fill=rgba((176, 116, 76)))
    d.line([47, 101, 47, 258], fill=rgba((176, 116, 76)))
    salir(im, (50, 30, 28), .66, 9, 16, (47, 101, 133, 258)); ombrer(im, (0, 0, W, 180), 'haut', .7, 60)
    ombrer(im, (0, 62, 34, 262), 'droite', .5, 14); ombrer(im, (146, 62, W, 262), 'gauche', .5, 18)
    return im


@lru_cache(None)
def plaque(s, col=(214, 176, 92)):
    w = len(s) * 6 + 7
    im = new(w, 13, rgba(mix(col, (30, 20, 30), .6))); d = ImageDraw.Draw(im); d.rectangle([1, 1, w - 2, 11], fill=rgba(col)); d.line([1, 1, w - 2, 1], fill=rgba(mix(col, (255, 255, 240), .6)))
    im.alpha_composite(text_img(s, INK), (4, 0))
    return im


def pieds_lumiere(im, x0, x1, y, h, col, t, ecart=9, la=6, appui=0.0):
    """La lumière sous une porte, coupée par deux pieds."""
    d = DR(im); d.rectangle([x0, y, x1, y + h], fill=rgba(col))
    c = (x0 + x1) / 2
    for s in (-1, 1):
        dx = s * ecart + math.sin(t * .8 + s) * .8 + s * appui
        d.rectangle([c + dx - la / 2, y, c + dx + la / 2, y + h], fill=rgba((16, 12, 18)))


def couloir(t, col=(206, 184, 112), presence=1.0, givre=.42, buee=None, acteurs=(), appliques=1.0, amb=(.27, .28, .38), poignee=0.0):
    im = _couloir().copy(); d = DR(im)
    v = vitre(68, 94, t, col, presence, buee, givre); im.alpha_composite(v, (56, 110))
    d.rectangle([55, 109, 124, 204], outline=rgba((30, 18, 22))); d.line([89, 110, 89, 203], fill=(40, 26, 26, 0))
    pieds_lumiere(im, 48, 132, 259, 3, mix(col, (255, 250, 220), .4), t)
    j = round(math.sin(t * 60) * poignee)                                                     # la poignée
    d.rounded_rectangle([124, 208, 131, 230], radius=2, fill=rgba((92, 72, 44))); d.line([125, 209, 125, 228], fill=rgba((190, 156, 92)))
    d.rounded_rectangle([113, 214 + j, 128, 218 + j], radius=2, fill=rgba((206, 170, 96))); d.line([114, 214 + j, 126, 214 + j], fill=rgba((255, 236, 170))); d.rectangle([127, 223, 128, 225], fill=rgba((20, 14, 16)))
    for x in (17, 163):                                                                       # deux appliques
        d.polygon([(x - 7, 118), (x + 7, 118), (x + 4, 134), (x - 4, 134)], fill=rgba((250, 214, 140) if appliques > .4 else (90, 78, 66))); d.rectangle([x - 2, 134, x + 2, 142], fill=rgba((70, 52, 44))); d.line([x - 7, 118, x + 7, 118], fill=rgba((255, 246, 210)))
    for f in acteurs:
        f(im)
    reflet(im, 262, .42)
    c2 = mix(col, (255, 246, 210), .3)
    eclairer(im, [(30, 240, 74, AMBRE, .75), (90, 150, 108, c2, .95), (90, 268, 90, c2, .85, .34), (90, 82, 60, c2, .35), (17, 128, 78, AMBRE, .85 * appliques), (163, 128, 78, AMBRE, .85 * appliques)], amb)
    faisceau(im, 90, 262, math.pi / 2, 74, .85, c2, .30, 40)
    poussieres(im, t, 5, 24)
    return im


# ============================================================ S2 : le site en coupe ; le mur des témoins
PIECES = [("carrelage", (112, 134, 138)), ("papier", (132, 84, 78)), ("beton", (104, 108, 116)), ("carrelage", (150, 136, 96)), ("metal", (84, 104, 128)), ("platre", (112, 128, 104)), ("bois", (112, 82, 60)), ("beton", (92, 96, 84))]


@lru_cache(None)
def _site():
    im = dither_grad(W, H, [(0, (8, 12, 34)), (.6, (22, 30, 62)), (1, (40, 50, 80))], 12)
    d = DR(im)
    d.rectangle([2, 20, 177, 306], fill=rgba((38, 38, 50))); _poser(im, matiere('beton', 176, 10, (96, 98, 108), 3), 2, 12); d.line([2, 12, 177, 12], fill=rgba((150, 156, 170)))
    im.alpha_composite(sol('terre', 16, (52, 58, 52), 3), (0, 304))
    for i, (g, c) in enumerate(PIECES):
        x, y = 6 + (i % 2) * 86, 24 + (i // 2) * 70
        _poser(im, matiere(g, 82, 58, c, 20 + i), x, y); _poser(im, matiere('bois' if i in (1, 6) else 'carrelage', 82, 6, mix(c, (60, 50, 50), .5), i, taille=6), x, y + 58)
        ombrer(im, (x, y, x + 82, y + 58), 'haut', .5, 18); ombrer(im, (x, y, x + 82, y + 58), 'gauche', .35, 12)
        d.line([x, y + 58, x + 81, y + 58], fill=rgba((26, 24, 34)))
        px = x + (50 if i % 2 == 0 else 8)
        d.rectangle([px - 2, y + 4, px + 25, y + 58], fill=rgba((34, 30, 40))); _poser(im, matiere('metal' if i in (0, 2, 4, 7) else 'planches', 24, 53, mix(c, (120, 86, 60), .55), 40 + i, taille=12), px, y + 6)
    def boite(x, y, w, h, c):
        d.rectangle([x, y - h, x + w, y], fill=rgba(c)); d.line([x, y - h, x + w, y - h], fill=rgba(mix(c, (255, 250, 230), .45))); d.line([x + w, y - h, x + w, y], fill=rgba(mix(c, (10, 10, 24), .5)))
    y = 82                                                                                     # labo
    boite(12, y, 30, 14, (120, 130, 144)); boite(16, y - 15, 5, 8, (120, 220, 190)); boite(24, y - 15, 4, 11, (230, 120, 150)); boite(31, y - 15, 6, 6, (120, 170, 240))
    boite(132, y, 36, 9, (150, 70, 70)); boite(134, y - 10, 12, 4, (236, 230, 216)); boite(164, y - 9, 6, 13, (92, 58, 46))      # chambre
    y = 152                                                                                    # archives, cuisine
    for q in range(3):
        boite(10, y - q * 16, 34, 2, (120, 86, 62))
        for k in range(7):
            boite(12 + k * 4.4, y - 2 - q * 16, 3, 8 + (k * 5 + q) % 5, ((150, 60, 52), (70, 96, 120), (170, 140, 74), (88, 110, 84))[(k + q) % 4])
    boite(136, y, 18, 16, (196, 190, 174)); boite(156, y, 14, 34, (206, 214, 220)); d.line([157, y - 20, 169, y - 20], fill=rgba((120, 130, 144))); boite(140, y - 17, 8, 8, (60, 58, 66))
    y = 222                                                                                    # serveurs, infirmerie
    for k in range(3):
        boite(10 + k * 12, y, 10, 40, (44, 50, 66))
    boite(132, y - 5, 34, 4, (232, 236, 240)); d.line([134, y - 4, 134, y], fill=rgba((160, 170, 180))); d.line([164, y - 4, 164, y], fill=rgba((160, 170, 180))); d.rectangle([142, y - 34, 150, y - 26], fill=rgba((240, 240, 236))); d.rectangle([145, y - 33, 147, y - 27], fill=rgba(P['red'])); d.rectangle([143, y - 31, 149, y - 29], fill=rgba(P['red']))
    return im


def site(t, ou, docx=None, etage=3):
    """Le site vu en coupe. ou = numéro de la pièce derrière la porte de laquelle elle se tient (None : nulle part)."""
    im = _site().copy(); d = DR(im); L = []
    for i in range(8):
        x, y = 6 + (i % 2) * 86, 24 + (i // 2) * 70
        px = x + (50 if i % 2 == 0 else 8)
        ici = i == ou
        im.alpha_composite(vitre(16, 26, t, (196, 214, 226) if not ici else (150, 190, 214), 1.0 if ici else 0.0, .9 if ici else 0, .55 if ici else 0.0, False, .9, haut=2, sc=3.4), (px + 4, y + 12))
        d.rectangle([px + 3, y + 11, px + 20, y + 38], outline=rgba((30, 28, 38))); d.point([(px + 21, y + 36), (px + 21, y + 37)], fill=rgba(AMBRE))
        lx = x + (26 if i % 2 == 0 else 56)
        d.rectangle([lx - 6, y, lx + 6, y + 2], fill=rgba((90, 96, 108))); f = 0.0 if ici else 1.0
        d.rectangle([lx - 5, y + 2, lx + 5, y + 3], fill=rgba((255, 236, 184) if f else (60, 62, 74)))
        c = (AMBRE, (255, 190, 130), FROID, AMBRE, (170, 210, 255), FROID, AMBRE, (200, 220, 210))[i]
        if f:
            L.append((lx, y + 16, 54, c, .92))
        else:
            L.append((px + 12, y + 28, 34, (150, 200, 240), .85)); d.rectangle([px, y + 57, px + 23, y + 58], fill=rgba((206, 232, 250)))
        if i == 4:
            for k in range(12):
                if (int(t * 6) + k * 5) % 7 < 3 and f:
                    d.point((13 + (k % 3) * 12 + k % 2 * 3, 190 + (k // 3) * 8), fill=rgba((110, 255, 170) if k % 4 else (255, 90, 80)))
    for (r, x, fl) in ((3, 118, False), (4, 26, True)):                                        # deux agents, chacun chez soi
        s, _ = chars.agent(prop=None, front='down', blink=auto_blink(t, 2.6, r), breath=int(math.sin(t * 2.4 + r) > .2)); s = s.transpose(FLIP) if fl else s
        y = 24 + (r // 2) * 70 + 62; paste(im, s, x if not fl else x - 16, y - 64)
    if docx is not None:
        s, _ = doctor(phase=(docx / 26) % 1, prop='bag'); y = 24 + 3 * 70 + 63; ground_shadow(im, docx + 18, y, 16); paste(im, s, docx, y - 64)
    eclairer(im, L, (.30, .33, .46))
    if ou is not None:
        x, y = 6 + (ou % 2) * 86, 24 + (ou // 2) * 70; px = x + (50 if ou % 2 == 0 else 8)
        glow(im, px + 12, y + 26, 26, (170, 214, 255), .40)
    return im


@lru_cache(maxsize=16)
def croquis(i=0, s=1):
    """Un dessin de témoin, à la craie grasse : la même tête sans yeux, la même bouche, refaite par une autre main. 44x56 x s."""
    w, h = 44 * s, 56 * s
    im = matiere('platre', w, h, ((236, 228, 206), (226, 224, 214), (240, 232, 196), (222, 214, 204))[i % 4], i, contraste=.5).copy(); d = ImageDraw.Draw(im); r = rng(300 + i)
    cr = ((44, 36, 52), (58, 44, 46), (36, 40, 58), (52, 38, 44))[i % 4]; pap = (228, 220, 200)
    j = lambda q=1.0: r.uniform(-q, q) * s * .7
    cx = w * .5
    for k in range(4 + 4 * s):                                         # côtes et ventre creux, au fusain
        y = lerp(h * .66, h * .92, k / (3 + 4 * s)); q = w * (.19 - .10 * k / (3 + 4 * s))
        d.arc([cx - q + j(), y - h * .05, cx + q + j(), y + h * .03], 200, 340, fill=rgba(mix(cr, pap, .35)), width=1)
    d.line([(cx + j(.4), h * .60), (cx + j(.4), h * .96)], fill=rgba(mix(cr, pap, .3)))
    for sd in (-1, 1):                                                 # épaules larges, bras levés, griffes
        d.line([(cx + sd * w * .06, h * .58), (cx + sd * w * .25 + j(), h * .62), (cx + sd * w * .40 + j(), h * .80), (cx + sd * w * .42 + j(), h * .56)], fill=rgba(cr), width=s)
        d.line([(cx + sd * w * .22, h * .64), (cx + sd * w * .12, h * .97)], fill=rgba(cr), width=s)
        for q in (-.05, .0, .05):
            d.line([(cx + sd * w * .42, h * .57), (cx + sd * w * (.42 + q), h * .47 + abs(q) * h * .5)], fill=rgba(cr))
    for k in range(6 + 5 * s):                                         # la tête, noircie : pas d'yeux
        a = r.uniform(0, math.pi); d.line([(cx - math.cos(a) * w * .19, h * .25 - math.sin(a) * h * .11), (cx + math.cos(a + .5) * w * .19, h * .25 + math.sin(a) * h * .09)], fill=rgba(mix(cr, pap, .15 + .4 * r.random())))
    for k in range(2):
        d.line([(cx + math.cos(a) * w * .23 + j(.6), h * .27 + math.sin(a) * h * .16 + j(.6)) for a in np.linspace(0, math.tau * 1.05, 22)], fill=rgba(cr), width=s)
    b = bouche(int(w * .70), int(h * .27), .25); paste(im, b, cx - b.width / 2 + j(), h * .27 + j())
    d.rectangle([0, 0, w - 1, h - 1], outline=rgba((150, 140, 120)))
    return im


@lru_cache(None)
def _temoins():
    im = matiere('bois', W, H, (92, 62, 48), 14, taille=40)
    lg = matiere('terre', W - 12, 246, (150, 112, 74), 9, contraste=.55); im.paste(lg, (6, 34)); d = DR(im)
    d.rectangle([5, 33, W - 6, 280], outline=rgba((52, 32, 28)), width=2); ombrer(im, (7, 35, W - 7, 279), 'haut', .5, 26)
    r = rng(12); k = 0; ancres = []
    for (x, y) in ((14, 46), (66, 40), (120, 48), (24, 108), (112, 112), (10, 170), (66, 178), (124, 174), (36, 226), (96, 232)):
        c = croquis(k).rotate(r.uniform(-9, 9), expand=True, resample=Image.NEAREST)
        sh = silhouette(c, (10, 6, 8), 110); paste(im, sh, x + 2, y + 3); paste(im, c, x, y); ancres.append((x + 22, y + 5)); k += 1
    g = new(W, H); gd = ImageDraw.Draw(g)
    for a, b in zip(ancres, ancres[1:] + ancres[:1]):
        gd.line([a, b], fill=rgba((196, 40, 46)))
    im.alpha_composite(g)
    for (x, y) in ancres:
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=rgba((230, 60, 60))); d.point((x - 1, y - 1), fill=rgba((255, 200, 190)))
    return im


def temoins(t):
    im = _temoins().copy(); sw = math.sin(t * 1.5) * 16
    eclairer(im, [(90 + sw, 128, 150, (255, 224, 164), 1.25)], (.15, .15, .24)); poussieres(im, t, 3, 26)
    return im


def entrebaillee(t, k=1.0):
    """Une porte de métal entrebâillée, en gros plan : le noir, quatre doigts, et une seule rangée de dents. Jamais plus."""
    im = _entre().copy(); d = DR(im)
    x = 104
    b = bouche(150, 92, .30 + .12 * haleine(t)); fen = b.crop((52, 0, 52 + 26, 92))                                # on n'en voit qu'une tranche
    a = np.array(fen); a[:, :, :3] = (a[:, :, :3] * np.linspace(.18, .92, 26)[None, :, None] * k).astype(np.uint8); fen = Image.fromarray(a)
    im.alpha_composite(fen, (x - 27, 128))
    im.alpha_composite(_battant(), (x, 0))
    d.line([x, 0, x, H], fill=rgba((206, 226, 240))); d.line([x + 1, 0, x + 1, H], fill=rgba((120, 140, 158)))
    doigts(im, x - 1, 56 + 2 * math.sin(t * 1.3), 58 * k, 1, 4, 16, ep=8, t=t)
    eclairer(im, [(150, 60, 150, FROID, 1.05), (110, 180, 90, (200, 220, 255), .55)], (.17, .18, .28))
    u = haleine(t)
    for i in range(12):                                                                       # son haleine passe par la fente
        q = (t * .45 + i / 12) % 1
        d.ellipse([x + q * 50 - 5 - 8 * q, 170 + math.sin(i * 2 + t) * 8 - q * 20 - 4 - 9 * q, x + q * 50 + 5 + 8 * q, 170 + math.sin(i * 2 + t) * 8 - q * 20 + 4 + 9 * q], fill=(206, 226, 238, int(70 * u * (1 - q))))
    return im


@lru_cache(None)
def _entre():
    im = new(W, H, rgba((9, 7, 13))); im.paste(matiere('beton', 58, H, (86, 92, 104), 5), (0, 0)); d = DR(im)
    d.rectangle([58, 0, 76, H], fill=rgba((58, 66, 80))); d.line([58, 0, 58, H], fill=rgba((130, 142, 160))); d.line([76, 0, 76, H], fill=rgba((26, 28, 40))); ombrer(im, (0, 0, 58, H), 'droite', .4, 20)
    return im


@lru_cache(None)
def _battant():
    im = matiere('metal', W - 104, H, (112, 126, 142), 6, taille=38); salir(im, (120, 70, 50), .62, 4, 14)
    d = DR(im); d.rounded_rectangle([22, 214, 36, 258], radius=3, fill=rgba((44, 50, 62))); d.rounded_rectangle([6, 226, 34, 234], radius=3, fill=rgba((196, 206, 218))); d.line([8, 226, 32, 226], fill=rgba((255, 255, 255)))
    return im


# ============================================================ S3 : la salle de pause, le placard
@lru_cache(None)
def _cuisine():
    im = matiere('platre', W, H, (176, 150, 104), 8); _poser(im, matiere('carrelage', W, 66, (196, 178, 132), 3, taille=11), 0, 142)
    salir(im, (140, 104, 62), .62, 7, 24, (0, 0, W, 142)); d = DR(im)
    im.alpha_composite(sol('carrelage', 58, (150, 104, 74), 4, taille=20), (0, 262))
    d.rectangle([0, 204, W, 211], fill=rgba((214, 202, 176))); d.line([0, 204, W, 204], fill=rgba((255, 246, 222))); d.line([0, 212, W, 212], fill=rgba((40, 28, 30)))
    for x in range(0, W, 45):                                                                   # meubles bas
        _poser(im, matiere('planches', 43, 46, (86, 118, 112), x, taille=44), x + 1, 213); d.rectangle([x + 5, 218, x + 39, 254], outline=rgba((50, 74, 76))); d.rectangle([x + 34, 224, x + 36, 232], fill=rgba((220, 196, 130)))
    d.rectangle([0, 259, W, 262], fill=rgba((36, 30, 36)))
    for x in (4, 128):                                                                         # deux placards hauts ordinaires
        d.rectangle([x, 62, x + 48, 130], fill=rgba((40, 50, 54))); _poser(im, matiere('planches', 45, 65, (86, 118, 112), x + 3, taille=46), x + 2, 64); d.rectangle([x + 7, 70, x + 41, 122], outline=rgba((50, 74, 76)))
    d.rectangle([14, 172, 40, 204], fill=rgba((48, 46, 56))); d.rectangle([16, 174, 38, 182], fill=rgba((86, 88, 102))); d.rectangle([20, 188, 34, 202], fill=rgba((90, 50, 34))); d.rectangle([20, 184, 34, 189], fill=rgba((160, 190, 200))); d.point((36, 178), fill=rgba((255, 70, 60)))
    d.rectangle([138, 180, 172, 204], fill=rgba((206, 206, 200))); d.rectangle([140, 183, 160, 201], fill=rgba((40, 52, 60))); d.rectangle([163, 184, 170, 187], fill=rgba((120, 230, 160)))
    d.rectangle([66, 20, 114, 46], fill=rgba((236, 230, 210)), outline=rgba((120, 100, 80))); im.alpha_composite(text_img("PAUSE", (176, 60, 50)), (76, 26))
    ombrer(im, (0, 0, W, 142), 'haut', .6, 50)
    return im


POTS = ((8, 30, 13, 16, (170, 60, 52), "THÉ"), (24, 30, 14, 20, (74, 104, 140), ""), (8, 62, 15, 20, (206, 170, 76), "SEL"), (27, 62, 14, 14, (98, 126, 84), ""))


def pot_lait(im, x, y, s=1):
    """Le pot de lait en poudre : boîte crème, couvercle rouge, une goutte bleue."""
    d = ImageDraw.Draw(im); w, h = 18 * s, 24 * s
    d.rectangle([x, y - h, x + w, y], fill=rgba(OUT[:3])); d.rectangle([x + s, y - h + 6 * s, x + w - s, y - s], fill=rgba((244, 236, 212))); d.rectangle([x + w - 4 * s, y - h + 6 * s, x + w - s, y - s], fill=rgba((204, 188, 158)))
    d.rectangle([x, y - h + s, x + w, y - h + 5 * s], fill=rgba((206, 50, 56))); d.line([x + s, y - h + s, x + w - s, y - h + s], fill=rgba((255, 140, 130)))
    d.ellipse([x + 5 * s, y - 13 * s, x + 11 * s, y - 6 * s], fill=rgba((78, 140, 210))); d.polygon([(x + 5 * s, y - 10 * s), (x + 8 * s, y - 16 * s), (x + 11 * s, y - 10 * s)], fill=rgba((78, 140, 210))); d.point((x + 7 * s, y - 9 * s), fill=rgba((230, 246, 255)))


def cuisine(t, ouvert=False, lait=True, acteurs=(), presence=1.0, tic=0.0, lum=1.0, amb=(.34, .30, .34)):
    """Le placard du milieu (x 60..120, y 62..150) est celui qui siffle."""
    im = _cuisine().copy(); d = DR(im)
    d.rectangle([58, 58, 122, 152], fill=rgba((38, 40, 48)))
    if ouvert:
        d.rectangle([61, 61, 119, 149], fill=rgba((52, 36, 32))); ombrer(im, (61, 61, 119, 149), 'haut', .7, 30)
        d.rectangle([61, 102, 119, 104], fill=rgba((150, 108, 72))); d.rectangle([61, 146, 119, 149], fill=rgba((150, 108, 72)))
        for (x, y, w, h, c, s) in ((64, 102, 12, 20, (170, 60, 52), 0), (79, 102, 13, 26, (74, 104, 140), 0), (97, 102, 16, 16, (98, 126, 84), 0), (64, 146, 14, 24, (206, 170, 76), 0), (104, 146, 13, 28, (150, 96, 130), 0)):
            d.rectangle([x, y - h, x + w, y - 1], fill=rgba(OUT[:3])); d.rectangle([x + 1, y - h + 4, x + w - 1, y - 2], fill=rgba(c)); d.rectangle([x + 1, y - h + 1, x + w - 1, y - h + 3], fill=rgba((214, 206, 190))); d.line([x + 3, y - h + 5, x + 3, y - 4], fill=rgba(mix(c, (255, 250, 230), .5)))
        if lait:
            pot_lait(im, 82, 145)
        else:
            d.ellipse([82, 142, 101, 148], fill=rgba((210, 194, 166))); d.ellipse([84, 143, 99, 147], fill=rgba((118, 84, 58)))           # le rond propre dans la poussière
        for x, s in ((38, -1), (120, 1)):                                                      # battants ouverts, vus de biais
            d.polygon([(x + (22 if s < 0 else 0), 60), (x + (0 if s < 0 else 22), 54), (x + (0 if s < 0 else 22), 158), (x + (22 if s < 0 else 0), 150)], fill=rgba((66, 94, 92)), outline=rgba((30, 40, 44)))
    else:
        for i, x in enumerate((61, 91)):
            j = round(math.sin(t * 55 + i) * tic)
            _poser(im, matiere('planches', 28, 88, (94, 128, 120), 33 + i, taille=30), x + j, 61); d.rectangle([x + 4 + j, 68, x + 23 + j, 142], outline=rgba((52, 78, 78))); d.line([x + 5 + j, 142, x + 23 + j, 142], fill=rgba((150, 184, 170))); d.rectangle([x + (23 if i == 0 else 3) + j, 100, x + (25 if i == 0 else 5) + j, 112], fill=rgba((226, 200, 130)))
        d.line([90, 61, 90, 148], fill=rgba((12, 10, 14)))
    for f in acteurs:
        f(im)
    reflet(im, 262, .25)
    eclairer(im, [(90, 26, 150, (255, 222, 160), 1.0 * lum), (70, 236, 110, (255, 220, 160), .85 * lum), (154, 192, 40, (190, 230, 220), .4)], amb)
    if not ouvert and presence:
        u = haleine(t)
        for i in range(8):                                                                     # une buée froide sort de la fente
            q = (t * .4 + i / 8) % 1; x = 90 + math.sin(i * 2.4 + t) * 9 * q; y = 118 - 26 * q + (i % 3) * 8
            d.ellipse([x - 2 - 5 * q, y - 2 - 4 * q, x + 2 + 5 * q, y + 2 + 4 * q], fill=(214, 232, 242, int(110 * u * (1 - q))))
    poussieres(im, t, 9, 20)
    return im


@lru_cache(None)
def _placard():
    """L'intérieur du placard, vu depuis le fond : planches, pots à contre-jour, les deux battants et leur fente."""
    im = matiere('planches', W, H, (76, 50, 40), 6, taille=26); d = DR(im)
    ombrer(im, (0, 0, W, H), 'gauche', .85, 70); ombrer(im, (0, 0, W, H), 'droite', .85, 70)
    d.rectangle([0, 226, W, 236], fill=rgba((96, 62, 44))); d.line([0, 226, W, 226], fill=rgba((160, 110, 76))); d.rectangle([0, 236, W, H], fill=rgba((26, 18, 22)))
    d.rectangle([0, 0, W, 38], fill=rgba((26, 18, 22))); d.line([0, 38, W, 38], fill=rgba((120, 80, 56)))
    return im


def placard(t, oeil=1.0):
    """Subjectif : dans le noir du placard, à la place de la chose. L'oeil de l'agent dans la fente, ses doigts à elle devant nous."""
    im = _placard().copy(); d = DR(im)
    vu = closeup(None, t, 'peur', light='chaud', shot=(150, 52, 176), yaw=.05, look=(0, 0), blink=False, derive=.4, **AGENT)
    a = np.array(vu); m = np.zeros((H, W), bool); m[40:226, 78:102] = True
    ex, ey = vu.yeux[-1]; a = np.roll(a, (round(118 - ey), round(90 - ex)), (0, 1))                 # son oeil, pile dans la fente
    im.paste(Image.fromarray(a), (0, 0), Image.fromarray((m * 255).astype(np.uint8)))
    d.line([77, 40, 77, 226], fill=rgba((255, 224, 160))); d.line([102, 40, 102, 226], fill=rgba((255, 224, 160)))
    for (x, w, h, c) in ((4, 30, 52, (150, 54, 48)), (128, 26, 66, (70, 96, 130)), (156, 28, 40, (180, 150, 70))):
        d.rectangle([x, 226 - h, x + w, 225], fill=rgba(OUT[:3])); d.rectangle([x + 2, 234 - h, x + w - 2, 224], fill=rgba(c)); d.rectangle([x + 2, 228 - h, x + w - 2, 233 - h], fill=rgba((196, 188, 170)))
    pot_lait(im, 38, 226, 2)
    eclairer(im, [(90, 130, 96, (255, 220, 160), 1.15), (90, 226, 70, (255, 214, 150), .6)], (.16, .13, .20))
    faisceau(im, 90, 40, math.pi / 2, 260, .10, (255, 230, 170), .20, 13)
    return im


@lru_cache(None)
def _coupe_placard():
    """Le même placard, en coupe : ce que l'agent « sait » sans l'avoir vu."""
    im = matiere('platre', W, H, (120, 98, 76), 8); d = DR(im)
    ombrer(im, (0, 0, W, H), 'haut', .6, 90)
    d.rectangle([12, 70, 168, 246], fill=rgba((58, 80, 80))); d.rectangle([18, 76, 162, 240], fill=rgba((24, 17, 22)))
    _poser(im, matiere('planches', 142, 162, (64, 42, 36), 6, taille=24), 19, 77); ombrer(im, (19, 77, 161, 239), 'haut', .8, 60)
    d.rectangle([19, 230, 161, 239], fill=rgba((112, 76, 52))); d.line([19, 230, 161, 230], fill=rgba((180, 130, 88)))
    return im


# ============================================================ S4 : le couloir d'essai, la main, l'hélice
@lru_cache(None)
def _essai():
    im = matiere('beton', W, 262, (112, 116, 128), 17, taille=52); full = new(W, H); full.paste(im, (0, 0)); im = full; d = DR(im)
    salir(im, (60, 62, 76), .58, 8, 28, (0, 0, W, 262)); fissures(im, 4, 9, (0, 60, W, 240), 40)
    d.rectangle([0, 214, W, 220], fill=rgba((196, 158, 44))); d.line([0, 214, W, 214], fill=rgba((246, 216, 110)))
    d.rectangle([98, 74, 172, 262], fill=rgba((36, 40, 52))); d.rectangle([98, 74, 172, 262], outline=rgba((150, 160, 176)))
    for y in range(74, 262, 14):                                                             # chambranle rayé
        for x in (99, 166):
            d.polygon([(x, y + 7), (x + 5, y), (x + 5, y + 7), (x, y + 14)], fill=rgba((224, 180, 50)))
    p = matiere('metal', 58, 180, (132, 60, 56), 5, taille=30); salir(p, (70, 36, 40), .56, 4, 12); _poser(im, p, 106, 82)
    d.line([106, 82, 106, 261], fill=rgba((210, 130, 120))); d.rectangle([116, 96, 154, 108], fill=rgba((230, 222, 206))); im.alpha_composite(text_img("303", INK), (127, 95))
    d.rectangle([106, 170, 163, 172], fill=rgba((72, 34, 38))); d.rectangle([106, 173, 163, 173], fill=rgba((190, 110, 104)))
    im.alpha_composite(sol('beton', 58, (104, 106, 116), 5, taille=40), (0, 262))
    d.polygon([(66, 262), (70, 262), (40, H), (28, H)], fill=rgba((214, 60, 54)))
    ombrer(im, (0, 0, W, 262), 'haut', .7, 70)
    return im


def projecteur(im, x, y, sens=1):
    d = DR(im)
    d.line([x, y, x - 8, 268], fill=rgba((40, 42, 54)), width=2); d.line([x, y, x + 8, 268], fill=rgba((40, 42, 54)), width=2); d.line([x, y, x, 266], fill=rgba((66, 70, 86)), width=2)
    d.rounded_rectangle([x - 8, y - 9, x + 8, y + 5], radius=2, fill=rgba((44, 46, 58))); d.rectangle([x + (4 if sens > 0 else -8), y - 7, x + (8 if sens > 0 else -4), y + 3], fill=rgba((255, 250, 226)))


def essai(t, acteurs=(), tremble=0.0, rouge=0.0, lum=1.0):
    im = _essai().copy(); d = DR(im)
    j = round(math.sin(t * 58) * tremble)
    d.rounded_rectangle([112, 178, 120, 202], radius=2, fill=rgba((40, 40, 52))); d.rounded_rectangle([110 + 0, 187 + j, 130, 192 + j], radius=2, fill=rgba((206, 214, 226))); d.line([111, 187 + j, 128, 187 + j], fill=rgba((255, 255, 255)))
    pieds_lumiere(im, 106, 163, 258, 4, (176, 214, 236), t, 8, 5)
    projecteur(im, 14, 150)
    for f in acteurs:
        f(im)
    reflet(im, 262, .30)
    L = [(56, 236, 92, (255, 240, 214), .95 * lum), (20, 146, 60, (255, 244, 214), .7 * lum), (134, 170, 104, (255, 244, 220), 1.15 * lum), (70, 268, 100, (255, 240, 210), .7 * lum, .4), (134, 264, 46, (180, 220, 250), .7, .4)]
    if rouge:
        L.append((134, 60, 190, (255, 60, 50), .8 * rouge * (.5 + .5 * math.sin(t * 8))))
    eclairer(im, L, (.27, .29, .40))
    faisceau(im, 22, 146, .13, 168, .26, (255, 246, 220), .30 * lum, 6); poussieres(im, t, 13, 30)
    u = haleine(t)
    glow(im, 134, 258, 34, (190, 226, 250), .25 + .35 * u)
    return im


@lru_cache(None)
def _serrure():
    im = matiere('metal', W, H, (128, 58, 56), 5, taille=66); salir(im, (66, 34, 40), .56, 4, 26); d = DR(im)
    d.rounded_rectangle([26, 104, 74, 236], radius=6, fill=rgba((30, 30, 42))); im2 = matiere('metal', 42, 126, (112, 120, 138), 9, taille=60); _poser(im, im2, 29, 107); d.rectangle([29, 107, 70, 232], outline=rgba((186, 196, 212)))
    d.ellipse([42, 196, 58, 212], fill=rgba((18, 16, 26))); d.polygon([(47, 206), (53, 206), (56, 224), (44, 224)], fill=rgba((18, 16, 26)))
    for (x, y) in ((36, 114), (62, 114), (36, 224), (62, 224)):
        d.ellipse([x, y, x + 5, y + 5], fill=rgba((206, 214, 226))); d.line([x + 1, y + 3, x + 4, y + 2], fill=rgba((60, 64, 80)))
    return im


def serrure(t, main=0.0, tremble=0.0, givre=0.0, repli=0.0):
    """Très gros plan : la poignée de la porte rouge, la main du docteur qui approche. main 0..1 ; givre 0..1 gagne le métal."""
    im = _serrure().copy(); d = DR(im)
    j = round(math.sin(t * 58) * tremble * 2)
    d.ellipse([38, 140, 62, 164], fill=rgba((40, 42, 56))); d.rounded_rectangle([44, 143 + j, 112, 161 + j], radius=8, fill=rgba(OUT[:3])); d.rounded_rectangle([46, 145 + j, 110, 159 + j], radius=7, fill=rgba((178, 188, 206))); d.rounded_rectangle([50, 146 + j, 106, 150 + j], radius=2, fill=rgba((244, 248, 252))); d.rectangle([52, 155 + j, 106, 157 + j], fill=rgba((110, 120, 144)))
    if givre > 0:                                                                              # le givre part de la serrure
        yy, xx = np.mgrid[0:H, 0:W]; q = np.hypot(xx - 50, yy - 170) / 170
        k = np.clip((givre * 1.1 - q + (bruit(W, H, 13, 5, 3) - .5) * .7 + (BAYER[yy % 4, xx % 4] - .5) * .1) * 3.0, 0, 1)[:, :, None] * .82
        a = np.array(im).astype(np.float32); c = np.where((bruit(W, H, 3, 8, 2) > .56)[:, :, None], np.array((232, 244, 252)), np.array((148, 184, 214)))
        a[:, :, :3] = a[:, :, :3] * (1 - k) + c * k; im = Image.fromarray(a.astype(np.uint8))
    if main > 0:
        m = _main(round(1 - .30 * repli, 1)); x = lerp(176, 62, main) + (round(math.sin(t * 47) * 1.4) if tremble else 0); y = 104 + (round(math.cos(t * 39) * 1.2) if tremble else 0)
        sh = silhouette(m, (10, 6, 14), 90); lay = new(W, H); lay.paste(sh, (int(x) + 6, int(y) + 9), sh); im.alpha_composite(lay)
        lay = new(W, H); lay.paste(m, (int(x), int(y)), m); im.alpha_composite(lay)
    eclairer(im, [(66, 110, 170, (255, 240, 214), 1.10), (50, 214, 70, (170, 214, 250), .5 + .5 * givre)], (.24, .24, .34))
    u = haleine(t)
    for i in range(9):                                                                         # l'haleine sort par la serrure
        q = (t * .5 + i / 9) % 1; x = 50 + q * 30 + math.sin(i * 3 + t) * 5; y = 210 - q * 34
        d = DR(im); d.ellipse([x - 3 - 8 * q, y - 3 - 7 * q, x + 3 + 8 * q, y + 3 + 7 * q], fill=(214, 232, 244, int(95 * u * (1 - q))))
    return im


def helice(t, serp=0.0, acteurs=()):
    """Une hélice d'ADN haute comme un immeuble ; serp 0..1 : l'un des brins devient un serpent."""
    im = _nuit_genes().copy(); d = DR(im)
    n = 46; pts = []
    for s in (0, 1):
        L = []
        for i in range(n):
            y = 2 + i * 6.4; a = y * .038 + t * .9 + s * math.pi
            L.append((90 + math.sin(a) * 40, y, math.cos(a)))
        pts.append(L)
    for i in range(0, n, 2):                                                                   # barreaux
        (xa, y, za), (xb, _, zb) = pts[0][i], pts[1][i]
        c1, c2 = ((226, 84, 92), (240, 190, 84)) if i % 4 else ((84, 176, 206), (150, 214, 120))
        m = (xa + xb) / 2; f = 1 - .45 * serp
        d.line([xa, y, m, y], fill=rgba(mix((20, 18, 40), c1, f)), width=2); d.line([m, y, xb, y], fill=rgba(mix((20, 18, 40), c2, f)), width=2)
    for avant in (0, 1):
        for s, L in enumerate(pts):
            for i in range(n - 1):
                (xa, ya, za), (xb, yb, zb) = L[i], L[i + 1]
                if (za > 0) != bool(avant):
                    continue
                k = .45 + .55 * (za * .5 + .5)
                if s == 0 and serp > 0:                                                         # écailles
                    base = mix((90, 130, 200), (70, 142, 74) if (i // 2) % 2 else (196, 170, 70), serp); w = 7 + 5 * serp
                else:
                    base, w = (110, 156, 226) if s == 0 else (196, 128, 222), 7
                d.line([xa, ya, xb, yb], fill=rgba(mix((14, 12, 30), (10, 8, 20), .5)), width=int(w) + 3); d.line([xa, ya, xb, yb], fill=rgba(mix((18, 16, 40), base, k)), width=int(w))
                d.line([xa - w * .28, ya, xb - w * .28, yb], fill=rgba(mix(base, (255, 255, 240), .45 * k)), width=2)
    if serp > .35:                                                                             # la tête du serpent, qui descend vers lui
        u = ease((serp - .35) / .65); x, y = 90 + math.sin(t * 1.6) * 12, lerp(-30, 92, u)
        x0, y0 = pts[0][1][0], -4; sgn = 1 if x0 < x else -1
        q = [(lerp(lerp(x0, x + sgn * 34, v), lerp(x + sgn * 34, x, v), v), lerp(lerp(y0, y - 34, v), lerp(y - 34, y - 6, v), v)) for v in np.linspace(0, 1, 17)]
        for ww, cc in ((22, None), (17, 1)):
            for i in range(16):
                c = (14, 12, 26) if cc is None else ((70, 142, 74) if (i // 2) % 2 else (196, 170, 70)); d.line([q[i], q[i + 1]], fill=rgba(c), width=ww); d.ellipse([q[i + 1][0] - ww / 2, q[i + 1][1] - ww / 2, q[i + 1][0] + ww / 2, q[i + 1][1] + ww / 2], fill=rgba(c))
        d.line([(a - 4, b) for a, b in q], fill=rgba((206, 224, 140)), width=2)
        g = new(60, 52); gd = ImageDraw.Draw(g)
        gd.polygon([(14, 2), (44, 2), (56, 20), (48, 38), (34, 48), (24, 48), (10, 38), (2, 20)], fill=rgba((70, 134, 74))); gd.polygon([(14, 2), (22, 2), (14, 38), (24, 48), (10, 38), (2, 20)], fill=rgba((44, 92, 66))); gd.polygon([(26, 4), (36, 4), (40, 18), (29, 28), (20, 18)], fill=rgba((206, 178, 74)))
        for ex in (13, 45):
            gd.ellipse([ex - 6, 16, ex + 6, 27], fill=rgba((255, 214, 70))); gd.rectangle([ex - 1, 16, ex + 1, 27], fill=rgba((18, 10, 14))); gd.point((ex - 3, 19), fill=rgba((255, 255, 240)))
        gd.line([16, 40, 42, 40], fill=rgba((26, 44, 36))); gd.point([(26, 34), (32, 34)], fill=rgba((20, 34, 30)))
        paste(im, outline(g), x - 30, y - 22)
        if int(t * 3) % 2:
            d.line([x, y + 26, x, y + 36], fill=rgba((230, 60, 70)), width=2); d.line([x, y + 36, x - 4, y + 42], fill=rgba((230, 60, 70))); d.line([x, y + 36, x + 4, y + 42], fill=rgba((230, 60, 70)))
    for f in acteurs:
        f(im)
    eclairer(im, [(90, 130, 170, (214, 226, 255), 1.0), (90, 270, 80, (150, 190, 255), .6)], (.34, .34, .50))
    return im


@lru_cache(None)
def _nuit_genes():
    im = dither_grad(W, H, [(0, (10, 10, 28)), (.55, (26, 24, 60)), (1, (12, 12, 30))], 14); a = np.array(im).astype(np.float32)
    k = np.clip((bruit(W, H, 40, 3, 4) - .45) * 2, 0, 1)[:, :, None]; a[:, :, :3] = a[:, :, :3] * (1 - .5 * k) + np.array((64, 44, 110)) * .5 * k; im = Image.fromarray(a.astype(np.uint8))
    im.alpha_composite(sol('metal', 50, (56, 60, 96), 4, taille=44), (0, 270))
    return im


# ============================================================ S5 : la réserve, le sas, le couloir, en coupe
@lru_cache(None)
def _coupe():
    im = new(W, H, rgba((24, 24, 34))); d = DR(im)
    _poser(im, matiere('beton', W, 84, (62, 64, 78), 3), 0, 0); _poser(im, matiere('terre', W, 40, (56, 48, 48), 4), 0, 280); d.line([0, 84, W, 84], fill=rgba((120, 126, 142)))
    _poser(im, matiere('platre', 80, 174, (112, 122, 96), 6), 0, 88); salir(im, (74, 78, 52), .55, 5, 20, (0, 88, 80, 262))
    _poser(im, matiere('metal', 38, 174, (92, 106, 126), 7, taille=19), 87, 88)
    _poser(im, matiere('carrelage', 49, 174, (150, 158, 150), 2, taille=9), 131, 88); _poser(im, matiere('platre', 49, 80, (166, 160, 134), 2), 131, 88)
    for (x0, x1, c) in ((0, 80, (92, 86, 76)), (87, 125, (74, 84, 102)), (131, 180, (120, 116, 104))):
        d.rectangle([x0, 262, x1, 268], fill=rgba(c)); d.line([x0, 262, x1, 262], fill=rgba(mix(c, (255, 250, 230), .4)))
    d.rectangle([0, 269, W, 281], fill=rgba((44, 44, 56)))
    for (x, y) in ((2, 128), (2, 160), (2, 192)):                                               # étagères de la réserve
        d.rectangle([x, y, x + 34, y + 2], fill=rgba((92, 96, 106))); d.line([x, y, x + 34, y], fill=rgba((160, 166, 178)))
        for k in range(3):
            w, h = 9 + (k + x) % 3, 10 + (k * 7 + y) % 12; c = ((150, 112, 72), (92, 108, 126), (166, 130, 84), (120, 74, 66))[(k + y) % 4]
            d.rectangle([x + 1 + k * 12, y - h, x + k * 12 + w, y - 1], fill=rgba(c)); d.line([x + 1 + k * 12, y - h, x + k * 12 + w, y - h], fill=rgba(mix(c, (255, 244, 220), .4))); d.line([x + 5 + k * 12, y - h, x + 5 + k * 12, y - 1], fill=rgba(mix(c, (30, 20, 30), .35)))
    d.rectangle([148, 176, 172, 204], fill=rgba((230, 222, 200)), outline=rgba((110, 90, 80))); d.rectangle([152, 180, 168, 190], fill=rgba((96, 160, 176)))       # une affiche, dans le couloir
    for x in (80, 125):                                                                        # murs et portes, coupés
        d.rectangle([x, 84, x + 6, 269], fill=rgba((52, 54, 68))); d.line([x, 84, x, 269], fill=rgba((110, 116, 134)))
        d.rectangle([x + 1, 176, x + 5, 261], fill=rgba((176, 62, 58))); d.line([x + 1, 176, x + 1, 261], fill=rgba((236, 130, 116))); d.rectangle([x - 2, 216, x + 8, 218], fill=rgba((220, 224, 232)))
    ombrer(im, (0, 88, 80, 262), 'haut', .5, 40); ombrer(im, (131, 88, W, 262), 'haut', .4, 40)
    return im


def coupe(t, jour=0, homme=True, la=1.0, sas=.35, eau=1.0, passant=None, regard=1, fin=False, traits=0):
    """la = lampe de la réserve ; sas = lueur du sas ; eau = ce qui reste dans la bonbonne ; traits = jours gravés dans le mur."""
    im = _coupe().copy(); d = DR(im)
    d.rectangle([42, 88, 44, 98], fill=rgba((40, 40, 50))); d.polygon([(36, 104), (50, 104), (46, 98), (40, 98)], fill=rgba((70, 96, 84))); d.rectangle([40, 104, 46, 107], fill=rgba((255, 236, 170) if la > .2 else (80, 76, 70)))
    d.rectangle([146, 88, 166, 91], fill=rgba((240, 250, 255)))
    d.rounded_rectangle([64, 238, 76, 261], radius=3, fill=rgba((96, 130, 150))); d.rounded_rectangle([66, 240, 74, 260], radius=2, fill=rgba((30, 42, 58)))      # la bonbonne d'eau
    if eau > 0:
        d.rectangle([66, 260 - 19 * eau, 74, 259], fill=rgba((92, 184, 232))); d.line([66, 260 - 19 * eau, 74, 260 - 19 * eau], fill=rgba((210, 244, 255)))
    for k in range(traits):                                            # quatre barres, puis celle qui les raye
        x = 44 + k * 5; a, b = ((x, 176), (x + (k % 2), 188)) if k < 4 else ((41, 187), (62, 177))
        d.line([(a[0] + 1, a[1] + 1), (b[0] + 1, b[1] + 1)], fill=rgba((62, 66, 54))); d.line([a, b], fill=rgba((236, 236, 214)))
    if homme:
        s = assis(jour, auto_blink(t, 2.4)); ground_shadow(im, 48, 262, 34); paste(im, s, 26, 262 - 42)
    elif fin:
        d.ellipse([46, 258, 51, 262], outline=rgba((210, 220, 236))); d.ellipse([54, 258, 59, 262], outline=rgba((210, 220, 236))); d.line([51, 260, 54, 260], fill=rgba((210, 220, 236)))
    if sas > 0:
        o = ombre(126); s_ = liserer(o if regard > 0 else o.transpose(FLIP), FROID, 'droite', .35 + .4 * sas); s_ = avec_dents(liserer(s_, AMBRE, 'gauche', .25), 126, .35 + .35 * sas)
        paste(im, s_, 106 - s_.width / 2 + math.sin(t * 1.1) * .7, 262 - 126 + (haleine(t) > .5))
    if passant is not None:                                                                    # dans le couloir, des gens passent sans savoir
        s, _ = chars.agent(phase=(passant / 26) % 1, prop=None, front='down', back='down'); c = new(W, H); paste(c, s, clamp(passant, -40, W - 47), 262 - 64); c.paste((0, 0, 0, 0), (0, 0, 131, H)); im.alpha_composite(c)
    L = [(43, 112, 96, AMBRE, 1.05 * la), (46, 236, 84, AMBRE, 1.0 * la), (156, 104, 96, FROID, 1.0), (156, 226, 64, FROID, .95), (106, 150, 60, (150, 190, 230), sas)]
    if fin:
        L.append((52, 258, 30, (150, 190, 240), .9, .6))
    eclairer(im, L, (.20, .21, .31)); poussieres(im, t, 6, 22)
    return im


# ============================================================ S6 : la porte de la réserve, ce qui manque, le dessous de la porte
@lru_cache(None)
def _reserve():
    im = matiere('beton', W, H, (92, 98, 104), 23, taille=60); d = DR(im)
    _poser(im, matiere('brique', W, 88, (108, 70, 64), 5, taille=8), 0, 174); d.rectangle([0, 170, W, 174], fill=rgba((60, 66, 78))); d.line([0, 170, W, 170], fill=rgba((140, 150, 166)))
    salir(im, (66, 82, 66), .56, 3, 30, (0, 0, W, 262)); salir(im, (120, 70, 46), .66, 13, 14, (0, 0, W, 262)); fissures(im, 6, 21, (0, 30, W, 250), 50)
    for (y, h, c) in ((30, 10, (112, 122, 134)), (44, 6, (158, 92, 58)), (53, 4, (80, 104, 120))):
        for q in range(h):
            k = math.sin((q + .7) / h * math.pi); d.line([0, y + q, W, y + q], fill=rgba(mix((20, 22, 34), c, .3 + .7 * k)))
    im.alpha_composite(sol('beton', 58, (86, 88, 94), 8, taille=44), (0, 262))
    d.rectangle([40, 88, 140, 262], fill=rgba((28, 30, 42))); d.rectangle([40, 88, 140, 262], outline=rgba((120, 130, 146)))
    for x in (45, 91):
        p = matiere('metal', 44, 170, (96, 110, 112), x, taille=22); salir(p, (110, 64, 44), .58, x, 12); _poser(im, p, x, 92); d.line([x, 92, x, 261], fill=rgba((168, 184, 186)))
    d.line([90, 92, 90, 261], fill=rgba((10, 10, 16)))
    for (x, w, a) in ((60, 6, .7), (72, 3, .5), (104, 8, .8), (118, 3, .5), (88, 4, .45)):       # des traces de choses traînées vers la porte
        x2 = 90 + (x - 90) * 2.6
        d.polygon([(x, 262), (x + w, 262), (x2 + w * 2.6, H), (x2, H)], fill=(8, 6, 12, int(235 * a)))
    im.alpha_composite(plaque("RÉSERVE 2", (196, 204, 206)), (59, 70)); ombrer(im, (0, 0, W, 170), 'haut', .75, 70)
    return im


def reserve(t, acteurs=(), travail=1.0, amb=(.27, .27, .38), double=0.0, lampe=1.0):
    im = _reserve().copy(); d = DR(im)
    p = .75 + .25 * math.sin(t * 7) * math.sin(t * 2.3)
    for x, dx in ((52, 1), (98, -1)):                                                         # deux hublots givrés, une lueur violette qui bat
        v = vitre(30, 48, t, mix((90, 60, 150), VIOLET, p), 0, 0, .50, False, .75 + .2 * p, seed=x)
        k = math.sin(t * 2.6) * 6
        o = ombre(150, 'debout', 1 if math.sin(t * 5.2) > 0 else 0); lay = new(30, 48); paste_(lay, o, 15 + dx * 22 + k * dx * .4 - o.width / 2, 2)
        if double:                                                                            # une deuxième forme, derrière
            o2 = ombre(120); paste_(lay, o2, 15 - dx * 6 - o2.width / 2, lerp(60, 14, double))
        a = np.array(lay); a[:, :, 3] = (gaussian_filter(a[:, :, 3].astype(np.float32), 1.6) * .78 * travail).astype(np.uint8); a[:, :, :3] = (14, 8, 22)
        v.alpha_composite(Image.fromarray(a)); im.alpha_composite(v, (x, 112)); d.rectangle([x - 1, 111, x + 30, 160], outline=rgba((26, 26, 36)))
    d.rectangle([84, 184, 87, 206], fill=rgba((206, 214, 220))); d.rectangle([94, 184, 97, 206], fill=rgba((206, 214, 220)))
    d.rectangle([45, 259, 135, 262], fill=rgba(mix(VIOLET, (255, 240, 255), .4 * p)))
    for f in acteurs:
        f(im)
    reflet(im, 262, .45)
    eclairer(im, [(67, 136, 66, VIOLET, .75 * p), (113, 136, 66, VIOLET, .75 * p), (90, 266, 92, VIOLET, .95 * p, .42), (20, 40, 110, (200, 220, 220), lampe), (26, 246, 84, (206, 210, 255), .95 * lampe)], amb)
    brume(im, t, 226, H, (150, 130, 200), .34); poussieres(im, t, 6, 24, (230, 214, 255))
    return im


def paste_(dst, src, x, y):
    lay = new(dst.width, dst.height); lay.paste(src, (int(round(x)), int(round(y))), src); dst.alpha_composite(lay)


@lru_cache(None)
def _plateau(quoi):
    """Ce qui manque : l'emplacement vide, l'étiquette, l'empreinte dans la poussière."""
    if quoi == 'scalpels':
        im = matiere('carrelage', W, H, (120, 146, 150), 4, taille=26); d = DR(im)
        d.rounded_rectangle([14, 92, 166, 238], radius=8, fill=rgba((38, 44, 56))); _poser(im, matiere('metal', 142, 136, (170, 182, 196), 3, taille=150), 19, 97)
        d.rounded_rectangle([28, 106, 152, 224], radius=4, fill=rgba((58, 104, 104))); salir(im, (44, 84, 88), .55, 3, 9, (30, 108, 150, 222))
        for i, (h, w) in enumerate(((92, 3), (86, 3), (96, 5), (80, 9), (88, 4))):                 # seules les empreintes restent
            x = 42 + i * 24; d.rounded_rectangle([x - w, 118, x + w, 118 + h], radius=2, fill=rgba((30, 62, 66))); d.line([x + w, 120, x + w, 116 + h], fill=rgba((110, 162, 156)))
            d.polygon([(x - w, 136), (x + w, 136), (x, 110)], fill=rgba((30, 62, 66)))
        d.line([(120, 200), (140, 212)], fill=rgba((230, 236, 244)), width=2)
    elif quoi == 'generateur':
        im = matiere('beton', W, H, (110, 104, 92), 6, taille=50); d = DR(im); im.paste(sol('beton', 110, (118, 108, 92), 3, taille=36), (0, 210)); salir(im, (60, 52, 46), .56, 8, 26)
        d.polygon([(34, 236), (146, 236), (166, 290), (14, 290)], fill=rgba((58, 50, 48))); d.polygon([(40, 239), (140, 239), (158, 286), (22, 286)], fill=rgba((82, 74, 68)))
        for (x, y) in ((44, 242), (134, 242), (30, 280), (148, 280)):
            d.ellipse([x - 4, y - 2, x + 4, y + 2], fill=rgba((180, 184, 190))); d.ellipse([x - 2, y - 1, x + 2, y + 1], fill=rgba((20, 18, 24)))
        for i, (x0, x1, c) in enumerate(((56, 70, (200, 60, 50)), (78, 88, (40, 40, 52)), (100, 108, (206, 176, 60)))):      # câbles arrachés
            pts = [(x0, 60)] + [(lerp(x0, x1, q / 9) + math.sin(q * .9 + i) * 7, 60 + q * 19) for q in range(1, 10)]
            d.line(pts, fill=rgba(OUT[:3]), width=8, joint='curve'); d.line(pts, fill=rgba(c), width=5, joint='curve'); d.line([(x - 1, y) for x, y in pts], fill=rgba(mix(c, (255, 255, 255), .4)))
            for q in (-3, 0, 3):
                d.line([pts[-1][0], pts[-1][1], pts[-1][0] + q, pts[-1][1] + 8], fill=rgba((236, 160, 90)))
        d.rectangle([48, 34, 132, 62], fill=rgba((66, 72, 86)), outline=rgba((150, 158, 172)))
    else:                                                                                      # deux tiroirs de la morgue, ouverts et vides
        im = matiere('metal', W, H, (126, 142, 152), 7, taille=88); d = DR(im)
        for i, y in enumerate((38, 112, 186, 260)):
            for x in (6, 94):
                d.rectangle([x, y, x + 80, y + 66], fill=rgba((40, 48, 60))); _poser(im, matiere('metal', 76, 62, (158, 174, 184), y + x, taille=80), x + 2, y + 2); d.rectangle([x + 28, y + 30, x + 52, y + 35], fill=rgba((60, 70, 84))); d.line([x + 28, y + 30, x + 52, y + 30], fill=rgba((230, 238, 244))); d.rectangle([x + 30, y + 10, x + 50, y + 20], fill=rgba((200, 200, 190)))
        for x in (6, 94):
            y = 112; d.rectangle([x, y, x + 80, y + 66], fill=rgba((12, 12, 20))); d.polygon([(x + 6, y + 40), (x + 74, y + 40), (x + 86, 244), (x - 6, 244)], fill=rgba((92, 106, 120))); d.polygon([(x + 12, y + 44), (x + 68, y + 44), (x + 78, 238), (x + 2, 238)], fill=rgba((112, 126, 140)))
            for q in range(260):                                       # du givre partout, sauf là où quelqu'un était couché
                gx, gy = rng(q + x * 7).uniform(x + 8, x + 72), rng(q * 3 + x).uniform(158, 236)
                d.point([(gx, gy), (gx + 1, gy), (gx, gy + 1)], fill=rgba((214, 230, 240) if q % 3 else (160, 184, 204)))
            c = x + 40; vide = (52, 62, 78)
            d.ellipse([c - 7, 158, c + 7, 172], fill=rgba(vide)); d.polygon([(c - 5, 170), (c + 5, 170), (c + 19, 178), (c + 23, 212), (c + 17, 213), (c + 14, 192), (c + 13, 237), (c + 2, 238), (c, 214), (c - 2, 238), (c - 13, 237), (c - 14, 192), (c - 17, 213), (c - 23, 212), (c - 19, 178)], fill=rgba(vide))
            d.polygon([(x - 6, 244), (x + 86, 244), (x + 86, 256), (x - 6, 256)], fill=rgba((134, 150, 162))); d.rectangle([x + 28, 247, x + 52, 251], fill=rgba((50, 58, 72)))
            d.line([(x + 40, 236), (x + 42, 246), (x + 38, 262)], fill=rgba((220, 210, 180))); d.rectangle([x + 32, 262, x + 48, 274], fill=rgba((240, 226, 180)), outline=rgba((120, 100, 80)))
    return im


def manque(quoi, t):
    im = _plateau(quoi).copy(); sw = math.sin(t * 2) * 6
    eclairer(im, [(90 + sw, 170, 150, (226, 240, 255) if quoi != 'generateur' else (255, 232, 190), 1.12 if quoi != 'corps' else .85)], (.15, .16, .24))
    faisceau(im, 90 + sw, -6, math.pi / 2, 330, .20, (236, 244, 255), .30, 14)
    if quoi == 'corps':
        brume(im, t, 120, 262, (206, 226, 240), .5)
    poussieres(im, t, 4, 30)
    return im


@lru_cache(None)
def _dessous():
    im = new(W, H, rgba((16, 10, 26))); d = DR(im)
    im.paste(sol('carrelage', 140, (104, 88, 132), 9, taille=30, recul=.8), (0, 180))
    _poser(im, matiere('metal', W, 128, (84, 96, 100), 4, taille=58), 0, 0); salir(im, (110, 64, 44), .56, 4, 24, (0, 0, W, 128))
    d.rectangle([0, 118, W, 132], fill=rgba((34, 32, 40))); d.line([0, 118, W, 118], fill=rgba((150, 160, 166))); ombrer(im, (0, 0, W, 118), 'haut', .6, 70)
    return im


def pied(d, x, y, s, col, clair):
    """Un pied osseux, à plat."""
    d.polygon([(x - 6 * s, y - 120), (x + 4 * s, y - 120), (x + 5 * s, y - 12), (x + 9 * s, y - 3), (x + 9 * s, y), (x - 9 * s, y), (x - 8 * s, y - 8)], fill=rgba(col))
    for i in range(4):
        d.ellipse([x - 9 * s + i * 5 * s, y - 4, x - 4 * s + i * 5 * s, y + 3], fill=rgba(col)); d.point((x - 7 * s + i * 5 * s, y + 1), fill=rgba(clair))
    d.line([x - 5 * s, y - 60, x - 8 * s, y - 8], fill=rgba(clair)); d.line([x - 1, y - 40, x + s, y - 10], fill=rgba(mix(col, clair, .35)))


def dessous(t, k=0.0):
    """L'oeil au ras du sol : sous la porte. Un caisson, des câbles, un pot de lait, et deux pieds qui passent."""
    im = _dessous().copy(); d = DR(im); p = .7 + .3 * math.sin(t * 7) * math.sin(t * 2.1)
    d.rectangle([0, 132, W, 186], fill=rgba(mix((40, 22, 70), VIOLET, .30 * p)))
    d.rectangle([110, 132, 160, 192], fill=rgba((44, 50, 70))); d.rectangle([116, 132, 154, 186], fill=rgba((120, 236, 226))); d.rectangle([116, 132, 121, 186], fill=rgba((214, 255, 250)))     # le caisson
    for i in range(9):
        y = 186 - (t * 24 + i * 13) % 52; d.ellipse([124 + (i * 11) % 26, y, 127 + (i * 11) % 26, y + 3], outline=rgba((224, 255, 250)))
    o = ombre(118); lay = new(38, 54); paste_(lay, o, 19 - o.width / 2, 2 + math.sin(t * 1.3) * 1.5); a = np.array(lay); a[:, :, 3] = (a[:, :, 3] * .72).astype(np.uint8); a[:, :, :3] = (16, 46, 60); im.alpha_composite(Image.fromarray(a), (116, 132))
    d.rectangle([106, 186, 164, 194], fill=rgba((70, 78, 100))); d.line([106, 186, 164, 186], fill=rgba((170, 184, 204)))
    for i, (c, y) in enumerate((((180, 50, 60), 196), ((40, 38, 54), 202), ((206, 170, 60), 192))):
        pts = [(110 - q * 15, y + math.sin(q * 1.2 + i) * 4 + q * .8) for q in range(9)]; d.line(pts, fill=rgba((14, 10, 20)), width=5, joint='curve'); d.line(pts, fill=rgba(c), width=3, joint='curve')
    pot_lait(im, 78, 206, 1)
    pas_ = lerp(-34, 62, k)                                                                     # elle passe devant nous
    for s, ph in ((-1, 0), (1, .5)):
        u = (k * 2.0 + ph) % 1; lev = max(0, math.sin(u * math.tau)) * 7
        pied(d, pas_ + s * 13 + math.sin(u * math.tau) * 7, 212 - lev, 1.1, (24, 14, 26), (176, 110, 150))
    im.paste(_dessous().crop((0, 0, W, 133)), (0, 0))
    eclairer(im, [(136, 170, 84, (150, 244, 236), .95), (40, 178, 110, VIOLET, 1.0 * p), (90, 236, 150, (206, 170, 255), 1.0 * p, .7), (70, 60, 110, (190, 200, 220), .5)], (.28, .25, .38))
    brume(im, t, 170, 262, (190, 170, 236), .40, 12)
    return im


# ============================================================ S7 : le bureau, la bouilloire, ta porte, la fenêtre
@lru_cache(None)
def _bureau():
    im = matiere('papier', W, 262, (70, 96, 92), 5, taille=16); f = new(W, H); f.paste(im, (0, 0)); im = f; d = DR(im)
    _poser(im, matiere('planches', W, 62, (112, 70, 46), 6, taille=15), 0, 200); d.rectangle([0, 196, W, 201], fill=rgba((140, 92, 60))); d.line([0, 196, W, 196], fill=rgba((206, 152, 104))); d.rectangle([0, 256, W, 262], fill=rgba((60, 36, 30)))
    im.alpha_composite(sol('bois', 58, (118, 74, 48), 11, taille=20), (0, 262))
    # la fenêtre, à gauche
    d.rectangle([8, 88, 64, 178], fill=rgba((96, 62, 44))); d.rectangle([4, 177, 68, 182], fill=rgba((150, 104, 70)))
    # l'unique porte
    d.rectangle([114, 104, 168, 262], fill=rgba((48, 30, 28))); _poser(im, matiere('planches', 48, 154, (136, 82, 52), 9, taille=16), 117, 108); d.rectangle([122, 116, 160, 176], fill=rgba((40, 26, 26)))
    d.rectangle([124, 190, 158, 246], outline=rgba((76, 44, 34))); d.line([124, 246, 158, 246], fill=rgba((190, 128, 84)))
    for (x, y, w, h, c) in ((74, 92, 30, 24, (240, 232, 210)), (76, 124, 26, 32, (226, 232, 236))):                       # diplôme, planche d'anatomie
        d.rectangle([x - 2, y - 2, x + w + 2, y + h + 2], fill=rgba((92, 58, 40))); d.rectangle([x, y, x + w, y + h], fill=rgba(c))
    for q in range(4):
        d.line([79, 98 + q * 4, 98 - q * 3, 98 + q * 4], fill=rgba((130, 120, 120)))
    d.ellipse([97, 108, 102, 113], fill=rgba(P['red'])); d.ellipse([85, 127, 93, 135], fill=rgba((206, 120, 100))); d.line([89, 135, 89, 150], fill=rgba((206, 120, 100)), width=5)
    d.rectangle([70, 214, 106, 220], fill=rgba((150, 100, 64))); d.line([70, 214, 106, 214], fill=rgba((214, 160, 112)))                    # la petite table et la plaque
    for x in (72, 102):
        d.rectangle([x, 220, x + 2, 262], fill=rgba((96, 60, 42)))
    d.rectangle([76, 207, 100, 213], fill=rgba((52, 52, 64))); d.rectangle([94, 209, 97, 211], fill=rgba((255, 90, 60)))
    ombrer(im, (0, 0, W, 196), 'haut', .7, 70)
    return im


@lru_cache(None)
def _nuit_neige():
    im = dither_grad(W, H, [(0, (12, 16, 44)), (.6, (40, 52, 96)), (1, (96, 108, 150))], 14); d = DR(im); r = rng(44)
    for lay, (c, y0) in enumerate((((44, 54, 92), 178), ((26, 34, 64), 206))):
        x = -6
        while x < W:
            w, h = r.randint(16, 30), r.randint(20, 64); d.rectangle([x, y0 - h, x + w, H], fill=rgba(c)); d.line([x, y0 - h, x + w, y0 - h], fill=rgba((206, 220, 240)))
            for wy in range(y0 - h + 5, 262, 8):
                for wx in range(x + 3, x + w - 3, 6):
                    if r.random() < .28:
                        d.rectangle([wx, wy, wx + 2, wy + 3], fill=rgba(AMBRE))
            x += w + r.randint(-1, 4)
    return im


def bouilloire(im, x, y, s, t, bout=1.0):
    """Une bouilloire d'émail rouge, à plat : quatre tons, un contour. (x, y) = milieu du fond."""
    k = new(60, 54); d = ImageDraw.Draw(k)
    d.arc([12, 0, 44, 34], 180, 360, fill=rgba((44, 40, 52)), width=4); d.arc([13, 1, 43, 33], 200, 280, fill=rgba((120, 116, 136)))
    d.polygon([(40, 30), (54, 16), (58, 18), (48, 40)], fill=rgba((168, 34, 46))); d.line([(41, 30), (54, 17)], fill=rgba((250, 130, 120)))
    d.rounded_rectangle([6, 20, 48, 50], radius=11, fill=rgba((206, 44, 54))); d.polygon([(6, 34), (14, 48), (44, 50), (48, 38), (44, 44), (16, 42)], fill=rgba((140, 26, 44)))
    d.rounded_rectangle([12, 24, 18, 38], radius=2, fill=rgba((255, 170, 156))); d.rectangle([14, 25, 15, 34], fill=rgba((255, 236, 226))); d.rounded_rectangle([18, 15, 36, 21], radius=2, fill=rgba((168, 34, 46))); d.ellipse([24, 10, 30, 16], fill=rgba((36, 32, 44)))
    k = outline(k)
    if s != 1:
        k = k.resize((int(k.width * s), int(k.height * s)), Image.NEAREST)
    j = round(math.sin(t * 50) * .9 * bout)
    paste(im, k, x - 27 * s + j, y - 51 * s)
    return x + 29 * s, y - 37 * s


def vapeur(im, x, y, t, f, s=1.0, n=16):
    d = DR(im)
    for i in range(n):
        u = (t * .9 + i / n) % 1
        if f > .02:
            xx, yy = x + u * 34 * s + math.sin(i + t * 3) * 3 * u * s, y - u * 40 * s; r = (2 + 11 * u) * s
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(236, 240, 246, int(120 * f * (1 - u) ** 1.2)))


def bureau(t, acteurs=(), feu=1.0, presence=0.0, lampe=1.0, givre=0.0, fen=0.0, amb=(.26, .22, .30), rideau=1.0):
    """presence : elle est derrière la porte ; fen : elle est à la fenêtre."""
    im = _bureau().copy(); d = DR(im)
    v = _nuit_neige().crop((20, 120, 68, 200)).copy(); snow_layers(v, t, 4, (0, 0, 48, 80), .6)
    if fen > 0:
        g = vitre(48, 80, t, (120, 140, 180), fen, None, .5 * fen, True, .8, haut=6); g.putalpha(int(235 * fen)); v.alpha_composite(g)
    im.alpha_composite(v, (12, 93)); d.line([36, 92, 36, 174], fill=rgba((96, 62, 44)), width=2); d.line([11, 132, 60, 132], fill=rgba((96, 62, 44)), width=2)
    for x0, s in ((2, 1), (70, -1)):                                                           # rideaux
        for q in range(9):
            xx = x0 + s * q * 1.3; c = mix((150, 60, 58), (90, 30, 44), (q % 3) / 2.5); d.line([xx, 82, xx + s * math.sin(t * .8 + q) * .8, 186], fill=rgba(c), width=2)
    d.rectangle([0, 79, 74, 82], fill=rgba((206, 170, 96)))
    im.alpha_composite(vitre(37, 59, t, (226, 200, 140), presence, None if presence else 0, givre, True, .9, haut=6), (123, 117)); d.rectangle([122, 116, 160, 176], outline=rgba((40, 26, 26)))
    d.rounded_rectangle([154, 182, 162, 186], radius=1, fill=rgba((226, 190, 110)))
    pieds_lumiere(im, 118, 164, 259, 3, (255, 230, 170), t, 7, 5) if presence else d.rectangle([118, 259, 164, 262], fill=rgba((255, 230, 170)))
    ex, ey = bouilloire(im, 87, 207, .5, t, feu); vapeur(im, ex, ey, t, feu, .5)
    for f in acteurs:
        f(im)
    reflet(im, 262, .22)
    eclairer(im, [(88, 60, 150, AMBRE, 1.05 * lampe), (70, 246, 100, AMBRE, .95 * lampe), (36, 132, 60, (150, 180, 255), .55), (141, 146, 50, (255, 226, 160), .55), (92, 210, 26, (255, 110, 70), .5 * feu)], amb)
    faisceau(im, 88, -4, math.pi / 2, 280, .32, AMBRE, .16 * lampe, 12); poussieres(im, t, 4, 24)
    return im


@lru_cache(None)
def _plaque():
    im = matiere('carrelage', W, H, (110, 128, 120), 12, taille=24); d = DR(im)
    _poser(im, matiere('bois', W, 90, (132, 84, 54), 4, taille=30), 0, 230); d.line([0, 230, W, 230], fill=rgba((220, 164, 112)))
    d.rounded_rectangle([18, 196, 162, 250], radius=6, fill=rgba((28, 28, 38))); d.rounded_rectangle([20, 198, 160, 246], radius=5, fill=rgba((70, 72, 88))); d.line([24, 198, 156, 198], fill=rgba((170, 176, 196))); d.rectangle([34, 190, 130, 197], fill=rgba((30, 28, 36)))
    ombrer(im, (0, 0, W, 230), 'haut', .6, 90)
    return im


def plaque_(t, feu, cran, main=0.0):
    im = _plaque().copy(); d = DR(im); c = mix((60, 40, 46), (255, 104, 48), feu)
    d.rectangle([38, 190, 126, 193], fill=rgba(c))
    a = lerp(-2.3, -.6, 1 - cran); d.ellipse([134, 212, 154, 232], fill=rgba((28, 26, 34))); d.ellipse([136, 214, 152, 230], fill=rgba((206, 200, 190))); d.line([144, 222, 144 + math.cos(a) * 7, 222 + math.sin(a) * 7], fill=rgba((200, 40, 50)), width=2)
    d.ellipse([124, 206, 128, 210], fill=rgba((255, 80, 60) if feu > .3 else (80, 40, 44)))
    ex, ey = bouilloire(im, 80, 190, 2, t, feu); vapeur(im, ex, ey, t, feu, 2.0, 20)
    if main > 0:
        m = _main(.7).rotate(-18, expand=True, resample=Image.NEAREST); lay = new(W, H); lay.paste(m, (int(lerp(200, 104, main)), 152), m); im.alpha_composite(lay)
    eclairer(im, [(84, 120, 160, AMBRE, 1.1), (82, 196, 70, (255, 110, 60), .8 * feu), (140, 220, 74, AMBRE, .9)], (.30, .27, .34))
    return im


@lru_cache(None)
def _ta_chambre():
    im = matiere('platre', W, 262, (74, 78, 112), 4); f = new(W, H); f.paste(im, (0, 0)); im = f; d = DR(im)
    im.alpha_composite(sol('bois', 58, (74, 62, 82), 6, taille=22), (0, 262)); d.rectangle([0, 252, W, 262], fill=rgba((96, 100, 132)))
    d.rectangle([52, 66, 134, 262], fill=rgba((46, 48, 72))); _poser(im, matiere('planches', 72, 188, (138, 116, 104), 8, taille=74), 57, 72)
    for (y0, y1) in ((82, 148), (160, 244)):
        for x0 in (64, 96):
            d.rectangle([x0, y0, x0 + 26, y1], outline=rgba((58, 60, 88))); d.line([x0, y1, x0 + 26, y1], fill=rgba((170, 172, 204))); d.line([x0 + 26, y0, x0 + 26, y1], fill=rgba((160, 162, 196)))
    d.rectangle([148, 96, 174, 134], fill=rgba((160, 90, 80))); d.polygon([(150, 132), (160, 112), (172, 132)], fill=rgba((240, 200, 110)))         # une affiche
    d.rectangle([2, 180, 38, 262], fill=rgba((86, 62, 66))); d.line([2, 180, 38, 180], fill=rgba((150, 116, 114))); d.rectangle([4, 206, 36, 207], fill=rgba((50, 36, 44))); d.ellipse([18, 192, 22, 196], fill=rgba((206, 180, 120)))
    d.ellipse([10, 160, 26, 180], fill=rgba((206, 176, 120))); d.ellipse([12, 154, 17, 160], fill=rgba((206, 176, 120))); d.ellipse([20, 154, 25, 160], fill=rgba((206, 176, 120)))                   # la peluche monte la garde
    d.point([(15, 166), (21, 166)], fill=rgba(INK)); d.line([17, 171, 19, 171], fill=rgba(INK))
    return im


def ta_chambre(t, poignee=0.0):
    im = _ta_chambre().copy(); d = DR(im)
    pieds_lumiere(im, 57, 129, 258, 5, (255, 226, 150), t, 11, 8)
    j = round(math.sin(t * 60) * poignee); d.rounded_rectangle([110, 164 + j, 126, 168 + j], radius=2, fill=rgba((222, 194, 120))); d.rectangle([122, 158, 127, 176], fill=rgba((150, 124, 80)))
    reflet(im, 262, .35)
    eclairer(im, [(93, 262, 92, (255, 220, 140), 1.0, .5), (93, 250, 60, (255, 220, 140), .6), (20, 120, 140, (150, 170, 255), .8), (118, 168, 60, (190, 190, 250), .6)], (.36, .36, .54))
    faisceau(im, 93, 260, math.pi / 2, 78, .75, (255, 226, 150), .42, 36)
    u = haleine(t)
    for i in range(10):
        q = (t * .4 + i / 10) % 1; x = 93 + math.sin(i * 2.4) * 30 + math.sin(t + i) * 3; y = 262 + q * 26
        d.ellipse([x - 5 - 9 * q, y - 2 - 4 * q, x + 5 + 9 * q, y + 2 + 4 * q], fill=(214, 226, 244, int(80 * u * (1 - q))))
    return im


@lru_cache(None)
def _couette():
    """Le bord de ta couette, tout près : premier plan flou."""
    im = new(W, H); d = ImageDraw.Draw(im)
    d.polygon([(0, 286), (30, 274), (66, 282), (104, 270), (146, 280), (W, 268), (W, H), (0, H)], fill=rgba((52, 66, 120)))
    for x in range(-20, W, 26):
        d.line([x, H, x + 34, 268], fill=rgba((84, 102, 164)), width=5)
    return im


@lru_cache(None)
def _cadre_fenetre():
    im = new(W, H); d = DR(im); w = matiere('bois', W, H, (112, 70, 48), 5, taille=30); m = Image.new('L', (W, H), 255); md = ImageDraw.Draw(m); md.rectangle([22, 40, 158, 268], fill=0); md.rectangle([22, 84, 158, 91], fill=255)
    w.putalpha(m); im.alpha_composite(w); d.rectangle([21, 39, 159, 269], outline=rgba((44, 26, 26)))
    d.line([22, 268, 158, 268], fill=rgba((206, 226, 246))); d.line([22, 84, 158, 84], fill=rgba((190, 130, 90)))
    return im


def fenetre(t, k=0.0, buee=None):
    """La fenêtre en gros plan ; k 0..1 : quelque chose vient se coller derrière."""
    im = _nuit_neige().copy(); snow_layers(im, t, 8, (0, 0, W, H), 1.0)
    if k > 0:
        v = vitre(138, 230, t, (96, 116, 168), k, haleine(t) * k if buee is None else buee, .40 * k, True, .85, haut=44, sc=1.75, dx=14); a = np.array(v); a[:, :, 3] = int(255 * min(1, k * 1.05) * .93)
        im.alpha_composite(Image.fromarray(a), (22, 40))
    im.alpha_composite(_cadre_fenetre())
    d = DR(im)
    for x0, s in ((0, 1), (W, -1)):
        for q in range(12):
            xx = x0 + s * q * 2.2; c = mix((160, 60, 58), (84, 28, 44), (q % 4) / 3); d.line([xx, 0, xx + s * math.sin(t * .8 + q * .7) * 1.6, H], fill=rgba(c), width=4)
    eclairer(im, [(90, 160, 170, (206, 222, 255), .95), (20, 60, 90, AMBRE, .5)], (.42, .40, .52))
    return im


# ============================================================ les scènes
def doc_en(x, y=276, flip=False, **kw):
    def f(im):
        s, _ = doctor(**kw); ground_shadow(im, x + 18, y, 18); paste(im, s.transpose(FLIP) if flip else s, x, y - 64)
    return f


class E1:
    dur, apres = 8.6, .7

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .15}; cam = None
        a, b, c, d = minutage((("quelqu'un respire"), -.15, 2.2), ("n'ouvre pas", -.10, 3.5), ("ce soir", -.12, 4.5), ("lui rend visite", -.15, 6.3), mini=1.05)
        titre(layer, t, 35, ACIDE, y=34, fin=3.0)
        if t < b:
            souffler('sf', .05, b, .9)
        if t < a:                                                     # la vitre se couvre de buée ; des dents s'y posent
            im = couloir(t + .80)
            once('h0', 'hit', t=.05); once('gl', 'givre', t=.7); once('gl2', 'givre', t=1.7)
            cam = (1.25 + .30 * ease(t / a), 90, 158)
        elif t < b:                                                   # sous la porte, deux pieds
            tt = t - a
            im = crop2(couloir(t, amb=(.34, .34, .44)), 60, 200, 60, 107)
            once('pp', 'creak', t=a + .35); cam = (1 + .12 * ease(tt / 1.4), 90, 170); fxd['tension'] = .3
        elif t < c:                                                   # la poignée grelotte
            tt = t - b
            im = couloir(t, poignee=1.6 if .15 < tt < .75 else 0, amb=(.36, .34, .40)); im = crop2(im, 90, 166, 60, 107)
            for i in range(2):
                once(('po', i), 'poignee', t=b + .15 + i * .32)
            once('poh', 'thud', t=b + .12); fxd.update(tension=.45, choc=.5 * math.exp(-max(0, tt - .15) * 7) if tt > .15 else 0)
        elif t < d:                                                   # plan large : il arrive
            tt = t - c; x = min(lerp(-22, 10, tt / 1.2), 10)
            im = couloir(t, acteurs=[doc_en(x, 286, phase=(x / 26) % 1 if tt < 1.2 else None, prop='bag', blink=auto_blink(t, 2.4))])
            if int(t * 9) % 13 == 0:
                once(('bz', int(t * 2)), 'buzz')
            caption(layer, "SITE - AILE DES DORTOIRS", c + .1, t, y=22, accent=AMBRE)
            cam = (1 + .10 * ease(tt / 2), 74, 190)
        else:                                                         # il entend
            tt = t - d
            im, cam = reaction(couloir(t), tt, 'calme', 'inquiet', t0=.35, light={**face.LUMIERES['chaud'], 'ambiance': .26}, look=(.22, .02), bubble='?', bubble_t=.75)
            once('hm', 'boop', t=d + .75); once('sfd', 'siffle', .9, t=d + .1); fxd['tension'] = .2
        return im, cam, layer, fxd


class E2:
    dur, apres = 11.6, .9

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .4, 'tension': .1}; cam = None
        a, b, c, d, e = minutage(("apparait", -.05, 2.3), ("personne n'en", -.12, 5.3), ("pourtant", -.12, 8.2), ("pas de visage", -.12, 10.2), ("une bouche", -.10, 11.4), mini=1.05)
        if t < b:                                                     # le site en coupe : elle saute de porte en porte, les lampes meurent
            suite = (1, 5, 0, 2, 3, 3, 4, 7, 1, 5)
            pas_ = .46; n = int((t - a) / pas_) if t > a else -1
            ou = None if n < 0 else suite[n % len(suite)]
            im = site(t, ou, lerp(-10, 62, clamp(t / b)))
            for i in range(int((b - a) / pas_) + 1):
                once(('sw', i), 'switch', t=a + i * pas_); once(('swb', i), 'whisper', t=max(0, a + i * pas_ - .3)); once(('swg', i), 'givre', t=a + i * pas_)
            caption(layer, "SCP-303 : LE PORTIER", .3, t, y=22, accent=ALERTE)
            cam = (1 + .10 * ease(t / b), 90, 160)
            if n >= 0:
                fxd['choc'] = .25 * math.exp(-((t - a) % pas_) * 9); fxd['tension'] = .25
                if n in (4, 5):                                       # deux coupes plus près : la cuisine, puis les serveurs
                    cam = (2.15 + .10 * ((t - a) - 4 * pas_), 118, 126)
                elif n in (6,):
                    cam = (2.15, 58, 196)
        elif t < c:                                                   # dix pour cent : une tranche de dents, quatre doigts
            tt = t - b
            im = entrebaillee(t, 1.0)
            once('en', 'creak', t=b + .05); once('ens', 'siffle', 1.0, t=b + .3); once('enk', 'reveal', t=b + .02)
            caption(layer, "JAMAIS PLUS D'UN DIXIÈME", b + .5, t, y=286, accent=GIVRE)
            cam = (1 + .26 * ease(tt / (c - b)), 88, 168); fxd.update(tension=.5, choc=.6 * math.exp(-tt * 6), grade='horreur')
        elif t < d:                                                   # le mur des témoins : le même dessin partout
            tt = t - c
            im = temoins(t); epaule(im, tt, 'gauche', nuance=.45, light='chaud')
            for i in range(4):
                once(('pa', i), 'paper', t=c + .1 + i * .22)
            caption(layer, "TOUS LA MÊME DESCRIPTION", c + .4, t, y=22, accent=AMBRE)
            cam = (1.02 + .14 * ease(tt / (d - c)), 112, 140); fxd['grade'] = 'chaud'
        elif t < e:                                                   # un dessin de près
            tt = t - d
            im = _table_croquis().copy(); eclairer(im, [(90 + math.sin(t * 1.4) * 10, 150, 160, (255, 226, 170), 1.2)], (.18, .17, .26))
            once('zo', 'paper', t=d); once('zoh', 'hit', t=d + .1)
            cam = (1.0 + .35 * ease(tt / (e - d)), 90, lerp(120, 150, ease(tt / 1.4))); fxd['grade'] = 'chaud'
        else:                                                         # la bouche, dans ses lunettes
            tt = t - e
            vu = new(60, 46, rgba((250, 236, 206), 70)); paste(vu, bouche(54, 28, .3), 3, 10)
            im = closeup(temoins(t), tt, 'inquiet', 'peur', round(clamp((tt - .35) / .3) * 4) / 4, light='chaud', shot='yeux', yaw=.16, look=(0, -.03), reflect=vu, eclat=-.62, blink=False, derive=0)
            caption(layer, "CLASSE : EUCLIDE", e + .5, t, y=286, accent=ALERTE); once('cls', 'hit', t=e + .5); once('bo', 'reveal', t=e + .05); once('bos', 'siffle', .7, t=e + .4)
            cam = (1.03 + .13 * ease(tt / 2), 90, 168); fxd.update(tension=.45, choc=.5 * math.exp(-tt * 6))
        return im, cam, layer, fxd


@lru_cache(None)
def _table_croquis():
    im = matiere('bois', W, H, (96, 62, 46), 24, taille=34); d = DR(im); c = croquis(2, 3).rotate(4, expand=True, resample=Image.NEAREST)
    paste(im, silhouette(c, (8, 5, 8), 130), 20, 72); paste(im, c, 15, 66)
    d.line([(12, 262), (70, 276)], fill=rgba((30, 20, 26)), width=8); d.line([(12, 262), (62, 274)], fill=rgba((168, 70, 52)), width=6); d.line([(12, 260), (60, 272)], fill=rgba((232, 140, 110)), width=2); d.polygon([(62, 271), (72, 277), (62, 278)], fill=rgba((240, 206, 160)))
    return im


class E3:
    dur, apres = 11.0, .6

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .4, 'tension': .05, 'grade': 'chaud'}; cam = None
        a, b, c, d, e = minutage(("dans le placard", -.12, 2.8), ("il n'ouvre pas", -.12, 4.6), ("il le sait", -.12, 5.7), ("recroquevill", -.75, 7.2), ("depuis", -.12, 8.2), mini=1.1)

        def agent_(x, **kw):
            def f(im):
                s, h = chars.agent(prop=None, **kw); ground_shadow(im, x + 18, 276, 18); paste(im, s, x, 276 - 64)
                if kw.get('front') != 'down':
                    d_ = DR(im); hx, hy = x + h[0] - 7, 276 - 64 + h[1]; d_.rectangle([hx, hy - 6, hx + 6, hy], fill=rgba((244, 240, 230)), outline=rgba(OUT[:3])); d_.rectangle([hx + 1, hy - 5, hx + 5, hy - 4], fill=rgba((96, 54, 36)))
            return f
        if t < a:                                                     # salle de pause : il cherche le lait
            x = min(lerp(-30, 30, t / 1.5), 30)
            im = cuisine(t, presence=0, acteurs=[agent_(x, phase=(x / 26) % 1 if t < 1.5 else None, front=(40, -40), blink=auto_blink(t, 2))])
            once('caf', 'drip', t=.5); once('caf2', 'drip', t=1.3); once('caf3', 'boop', t=1.7)
            caption(layer, "SALLE DE PAUSE, 2E ÉTAGE", .3, t, y=286, accent=AMBRE)
            cam = (1.02 + .14 * ease(t / a), 84, 190)
        elif t < b:                                                   # le placard siffle et tremble
            tt = t - a
            im = crop2(cuisine(t, tic=1.0 if .5 < tt < .9 else 0, lum=.8 if int(t * 12) % 9 else .5, amb=(.38, .34, .38)), 60, 52, 60, 107)
            once('pls', 'siffle', 1.1, t=a + .05); once('plk', 'poignee', t=a + .5); once('plk2', 'clank', t=a + .7)
            cam = (1 + .22 * ease(tt / 1.8), 90, 160); fxd.update(tension=.25)
        elif t < c:                                                   # il lâche sa tasse des yeux : la peur
            tt = t - b
            im, cam = reaction(cuisine(t), tt, 'curieux', 'terreur', t0=.12, light={**face.LUMIERES['chaud'], 'ambiance': .28}, look=(.16, .16), sweat=.4 + tt * .1, **AGENT)
            once('peu', 'hit', t=b + .38); fxd.update(tension=.4, grade='cinema')
        elif t < d:                                                   # de l'intérieur du placard : son oeil dans la fente
            tt = t - c
            im = placard(t)
            av = new(W, H); doigts(av, -8, 150, 74, 1, 4, 30, col=(44, 26, 32), ep=13, t=t, contour=False); doigts(av, W + 8, 172, 62, -1, 4, 30, col=(44, 26, 32), ep=13, t=t + 1, contour=False)
            fxd.update(avant=(av, .9), tension=.4, grade='horreur'); once('pli', 'siffle', 1.2, t=c + .1); once('plw', 'scurry', t=c + .5)
            cam = (1.02 + .12 * ease(tt / 1.6), 90, 150)
        elif t < e:                                                   # en coupe : ce qu'il « sait »
            tt = t - d
            im = _coupe_placard().copy(); s = ombre(148, 'accroupi'); s = liserer(s, (236, 190, 140), 'droite', .55); br = 1 if haleine(t) > .5 else 0
            paste(im, s, 88 - s.width / 2, 230 - 148 + br)
            dd = DR(im)
            for (x, w, h, col) in ((20, 14, 30, (150, 54, 48)), (146, 14, 40, (70, 96, 130))):
                dd.rectangle([x, 230 - h, x + w, 229], fill=rgba(OUT[:3])); dd.rectangle([x + 1, 234 - h, x + w - 1, 228], fill=rgba(col)); dd.rectangle([x + 1, 231 - h, x + w - 1, 233 - h], fill=rgba((196, 188, 170)))
            pot_lait(im, 124, 230, 1)
            b_ = bouche(40, 22, .1); a_ = np.array(b_); a_[:, :, :3] = (a_[:, :, :3] * .8).astype(np.uint8); paste(im, Image.fromarray(a_).crop((22, 0, 40, 22)), 116, 139 + br); eclairer(im, [(110, 130, 130, (255, 214, 150), 1.35), (40, 110, 100, (150, 190, 230), .9)], (.34, .30, .42)); poussieres(im, t, 3, 20)
            once('rc', 'reveal', t=d + .02); fxd.update(tension=.55, choc=.7 * math.exp(-tt * 6), grade='horreur'); cam = (1 + .16 * ease(tt / 1.4), 92, 170)
        else:                                                         # le docteur ouvre : un rond propre dans la poussière
            tt = t - e; m = clamp(quand("un pot de lait", .55, e + 1.9) - e, 1.3, 2.6)
            if tt < m:
                im = crop2(cuisine(t, ouvert=True, lait=False, presence=0, amb=(.44, .40, .42)), 60, 58, 60, 107)
                once('op', 'creak', t=e); once('opb', 'boop', t=e + .9)
                k = clamp((tt - .7) / .3)
                if k > 0:
                    dd = DR(im)
                    for i in range(16):                               # un cercle en pointillé autour du vide
                        g = i / 16 * math.tau + t; dd.rectangle([95 + math.cos(g) * 34 * k - 1, 262 + math.sin(g) * 16 * k - 1, 95 + math.cos(g) * 34 * k + 1, 262 + math.sin(g) * 16 * k + 1], fill=rgba((255, 90, 80)))
                caption(layer, "MANQUANT : LAIT EN POUDRE", e + .8, t, y=286, accent=ALERTE); cam = (1 + .30 * ease(tt / m), 94, 226)
            else:
                u = tt - m
                im = closeup(cuisine(t, ouvert=True, lait=False, presence=0), u, 'curieux', 'pensif', round(clamp((u - .3) / .3) * 4) / 4, light='chaud', yaw=.55, look=(.10, .08), geste='menton', gk=clamp(u / .4), bubble='?', bubble_t=.45)
                once('q', 'boop', t=e + m + .45); cam = (1 + .10 * ease(u / 2), 90, 165)
        return im, cam, layer, fxd


class E4:
    dur, apres = 10.8, .7

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .15}; cam = None
        a, b, c, d, e, f = minutage(("sous peine", -.12, 2.3), ("il refuse", -.12, 3.8), ("le docteur", -.12, 4.8), ("se fige", -.10, 6.6), ("c'est dans nos", -.05, 7.6), ("la peur des serpents", -.35, 10.0), mini=.95)

        def det(x, **kw):
            def g(im):
                s = detenu(t=t, **kw); ground_shadow(im, x + 18, 274, 18, light_x=20); paste(im, s, x, 274 - 64)
            return g

        def garde(x, **kw):
            def g(im):
                s, _ = chars.agent(prop=None, front=(6, -6), blink=auto_blink(t, 2.9), **kw); ground_shadow(im, x + 18, 284, 18, light_x=20); paste(im, s, x, 284 - 64)
            return g
        if t < a:                                                     # l'ordre
            x = min(lerp(26, 66, t / 1.6), 66)
            im = essai(t, [garde(4), det(x, marche=(x / 26) % 1 if t < 1.6 else None)])
            once('spot', 'switch', t=.1); once('spot2', 'buzz', t=.2); once('s4', 'siffle', .8, t=.6)
            caption(layer, "TEST 303 : OUVRIR LA PORTE", .3, t, y=22, accent=ALERTE)
            cam = (1 + .14 * ease(t / a), 100, 200)
        elif t < b:                                                   # son visage
            tt = t - a
            im = closeup(essai(t), tt, 'inquiet', 'terreur', round(clamp((tt - .4) / .5) * 4) / 4, light={**face.LUMIERES['froid'], 'ambiance': .30}, shot='tres_gros' if tt > .75 else 'gros', yaw=.45, look=(.14, .0), sweat=.45 + tt * .14, blink=False if tt > .6 else True, **SUJET)
            once('co', 'thud', t=a + .1); once('co2', 'thud', t=a + .5); once('co3', 'thud', t=a + .9); once('br', 'whisper', t=a + .3)
            cam = (1.02 + .10 * ease(tt / 1.5), 88, 165); fxd['tension'] = .4
        elif t < c:                                                   # il recule
            tt = t - b; x = lerp(66, 40, ease(tt / .7))
            im = essai(t, [garde(-6), det(x, marche=(-x / 26) % 1 if tt < .7 else None, front=(-40, -60), back=(30, -80), cri=tt > .15)], tremble=1.0 if tt < .5 else 0, rouge=1.0)
            once('ref', 'hit', t=b + .05); once('refp', 'poignee', t=b + .02); caption(layer, "REFUS", b + .1, t, y=286, accent=ALERTE, glitch=True)
            cam = (1.16, 104, 205); fxd.update(tension=.4, choc=.5 * math.exp(-tt * 6), grade='alerte')
        elif t < d:                                                   # le docteur tend la main
            tt = t - c; u = d - c
            im = serrure(t, ease((tt + .25 * u) / (1.25 * u)) * .88, 0, .15 * ease(tt / u))
            once('mm', 'step', 'stone', t=c + .1); once('mg', 'givre', t=c + .7); once('ms', 'siffle', 1.0, t=c)
            cam = (1 + .14 * ease(tt / u), 90, 165); fxd['tension'] = .25
        elif t < e:                                                   # elle se fige : le givre gagne, puis son visage
            tt = t - d; m = max(.62, (e - d) * .5)
            if tt < m:
                im = serrure(t, .88, 1.0, .15 + .75 * ease(tt / m), ease(tt / .3)); cam = (1.14 + .06 * tt, 86, 165)
                once('fg', 'hit', t=d + .02); once('fg2', 'givre', t=d + .05); once('fg3', 'givre', t=d + .35); fxd.update(tension=.55, choc=.6 * math.exp(-tt * 6), grade='froid')
            else:
                u = tt - m
                im = closeup(essai(t), u, 'peur', 'terreur', round(clamp((u - .05) / .2) * 4) / 4, light={**face.LUMIERES['froid'], 'ambiance': .30}, shot='tres_gros', yaw=.40, look=(.10, -.06), blink=False, sweat=.5 + u * .2)
                once('tr', 'breath', t=d + m); cam = (1.04 + .10 * ease(u), 88, 165); fxd.update(tension=.55, grade='froid')
        else:                                                         # nos gènes ; un brin de l'hélice ouvre les yeux
            tt = t - e; k = ease((t - f) / 1.1)
            im = helice(t, k, [lambda im: (ground_shadow(im, 90, 296, 20), paste(im, doctor(front='down', prop='bag', back='down', mouth='open' if k > .4 else 'neutral', rim=((170, 200, 255), 'haut'), blink=False)[0], 72, 296 - 64))])
            once('ad', 'chime', t=e + .1); once('ad2', 'whisper', t=max(e, f - .5)); once('srp', 'reveal', t=f + .35)
            for i in range(4):
                once(('ec', i), 'scurry', t=f + .15 + i * .3); once(('ad3', i), 'boop', t=e + .3 + i * .42)
            cam = (1.02 + .14 * ease(tt / 3), 90, lerp(190, 150, ease(tt / 3))); fxd.update(tension=.2 + .4 * k, grade='reve' if k < .3 else 'cinema', choc=.5 * math.exp(-(t - f - .45) * 6) if t > f + .45 else 0)
        return im, cam, layer, fxd


class E5:
    dur, apres = 11.0, 1.2

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .5, 'tension': .15}; cam = None
        a, b, c1, c2, c3, m, g = minutage(("une seule sortie", -.12, 2.4), ("et dedans", -.12, 4.2), ("un jour", -.12, 5.8), ("deux", -.10, 6.6), ("cinq", -.10, 7.3), ("mort de soif", -.05, 8.1), ("a quatre metres", -.10, 9.3), mini=.75)
        pas_ = lambda v, d0: lerp(120, 190, ((t - d0) * v) % 1.4)
        if t < a:                                                     # une réserve, un homme, une lampe
            im = coupe(t, 0, la=1, sas=0, eau=1, passant=lerp(122, 186, t / 2.4))
            caption(layer, "RÉSERVE, 2E ÉTAGE", .3, t, y=286, accent=AMBRE); once('la', 'buzz', t=.2); once('dr', 'drip', t=1.2)
            for i in range(5):
                once(('ps', i), 'step', 'tile', t=.2 + i * .42)
            cam = (1.62 - .10 * t / a, 46, 210)
        elif t < b:                                                   # la caméra glisse : la porte, le sas
            tt = t - a; im = coupe(t, 0, la=1, sas=0, passant=None)
            cam = (lerp(1.52, 1.75, ease(tt / 1.4)), lerp(46, 104, ease(tt / 1.3)), 205); once('sg', 'whisper', t=a + .4); once('sk', 'clank', t=a + .5)
        elif t < c1:                                                  # quelque chose est debout dans le sas
            tt = t - b; on = tt > .42 and not .55 < tt < .63
            im = coupe(t, 0, la=1, sas=1.0 if on else 0, passant=None, regard=-1)
            once('sl', 'buzz', t=b + .42); once('sl2', 'reveal', t=b + .44); souffler('s5', b + .5, c1 + 1, 1.0)
            cam = (1.75 + .10 * ease(tt / 1.6), 104, 200); fxd.update(tension=.5, choc=.7 * math.exp(-(tt - .42) * 6) if tt > .42 else 0)
        elif t < m:                                                   # un jour, deux, cinq : la bonbonne se vide
            n = 0 if t < c2 else (1 if t < c3 else 2); d0 = (c1, c2, c3)[n]; tt = t - d0
            haut = tt < (.42 if n < 2 else .40)
            for i, q in enumerate((c1, c2, c3)):
                once(('jr', i), 'thud', t=q); once(('jc', i), 'key', t=q + .06); once(('jd', i), 'drip', t=q + .35)
            if haut:                                                  # l'horloge des jours : traits sur le mur, eau qui baisse
                im = crop2(coupe(t, n, la=(1, .8, .5)[n], sas=.6, eau=(.62, .30, .0)[n], traits=(1, 2, 5)[n], regard=-1), 30, 146, 60, 107)
                cam = (1.02 + .05 * tt, 90, 160)
            else:
                im = closeup(coupe(t, n, la=(1, .8, .5)[n], sas=.6), tt + n, ('inquiet', 'peur', 'pensif')[n], light={**face.LUMIERES['chaud'], 'ambiance': (.30, .24, .16)[n]}, dim=(1, .85, .6)[n], shot=('gros', 'tres_gros', 'tres_gros')[n], yaw=.5, pitch=(0, -.04, -.12)[n], look=((.16, 0), (.12, .02), (.05, -.2))[n], blink=(True, True, .35)[n], paleur=(.2, .5, .9)[n], sweat=0, **CHERCHEUR)
                cam = (1.03, 90, 165)
            caption(layer, ("JOUR 1", "JOUR 2", "JOUR 5")[n], d0 - .3, t, y=22, accent=(AMBRE, (236, 150, 80), ALERTE)[n], glitch=n == 2)
            fxd.update(tension=.25 + .15 * n, choc=.35 * math.exp(-tt * 8))
        elif t < g:                                                   # la lampe s'éteint ; il ne reste que ses lunettes
            tt = t - m; la = .5 if tt < .22 else 0
            im = crop2(coupe(t, 2, homme=tt < .22, la=la, sas=.5, eau=0, fin=tt >= .22, traits=5), 22, 172, 60, 107)
            once('mo', 'switch', t=m + .22); once('mo2', 'hit', t=m + .24); cam = (1 + .10 * ease(tt), 90, 175); fxd.update(tension=.3, grade='froid')
        else:                                                         # tout le plan : quatre mètres ; dans le couloir, on passe
            tt = t - g
            im = coupe(t, 2, homme=False, la=0, sas=.7, eau=0, fin=True, traits=5, passant=lerp(112, 178, (tt - .3) / 2.6), regard=1 if tt < 1.7 else -1)
            k = ease((tt - .15) / .6); d = DR(im); cam = (1.22 + .08 * ease(tt / 3), 104, 204)
            if k > 0:                                                 # la cote, comme sur un plan d'architecte
                x0, x1 = 86, 86 + 40 * k; d.line([x0, 274, x1, 274], fill=rgba(GIVRE)); d.line([x0, 270, x0, 278], fill=rgba(GIVRE)); d.line([x1, 270, x1, 278], fill=rgba(GIVRE))
                if k > .9:
                    q = text_img("4 M", GIVRE, shadow=INK); paste(im, q, 106 - q.width / 2, 277)
            once('q4', 'boop', t=g + .75); souffler('s6', g + .9, g + 3.6, .9)
            for i in range(7):
                once(('pt', i), 'step', 'tile', t=g + .7 + i * .34)
            once('tou', 'creak', t=g + 1.7); fxd.update(tension=.35, grade='froid')
        return im, cam, layer, fxd


class E6:
    dur, apres = 11.6, 1.4

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .5, 'tension': .2}; cam = None
        a, b, c, d, e, f = minutage(("elle y rapporte", -.12, 2.3), ("des scalpels", -.10, 4.1), ("un generateur", -.10, 5.1), ("deux cadavres", -.10, 6.2), ("pour en faire", -.12, 7.3), ("personne ne sait", -.10, 8.7), mini=.85)
        if t < a:                                                     # le docteur devant la réserve
            x = min(lerp(-36, 12, t / 1.7), 12)
            im = reserve(t, [doc_en(x, 292, phase=(x / 26) % 1 if t < 1.7 else None, prop='bag', rim=(VIOLET, 'droite'), blink=auto_blink(t, 2))], double=0)
            once('mot', 'moteur', 9.0, t=.1); caption(layer, "PLUS PERSONNE N'ENTRE", .3, t, y=22, accent=VIOLET); cam = (1 + .12 * ease(t / a), 84, 195)
        elif t < b:                                                   # les traces au sol
            tt = t - a
            im = closeup(reserve(t), tt, 'curieux', 'inquiet', round(clamp((tt - .5) / .3) * 4) / 4, light={**face.LUMIERES['nuit'], 'ambiance': .30, 'force': .75, 'contre': (((.9, .2, -.3), VIOLET, 1.0),)}, shot='poitrine', geste='torche', gk=clamp(tt / .35), yaw=.55, look=(.12, -.20 if tt < .8 else 0))
            once('to', 'switch', t=a + .32); cam = (1 + .08 * ease(tt / 2), 92, 165)
            if tt > .95:
                im = crop2(reserve(t, amb=(.42, .40, .48)), 60, 212, 60, 107); cam = (1 + .14 * ease((tt - .95) / 1), 90, 150); once('trn', 'creak', t=a + 1.0)
        elif t < e:                                                   # ce qui manque : trois coupes sèches
            n = 0 if t < c else (1 if t < d else 2); d0 = (b, c, d)[n]; tt = t - d0
            im = manque(('scalpels', 'generateur', 'corps')[n], t)
            for i, q in enumerate((b, c, d)):
                once(('mq', i), 'hit', t=q); once(('mq2', i), ('clank', 'static', 'slam')[i], t=q + .05); once(('mq3', i), 'drip', t=q + .5)
            caption(layer, ("CHIRURGIE : VOLÉ", "GÉNÉRATEUR : VOLÉ", "MORGUE : 2 ABSENTS")[n], d0 - .40, t, y=286, accent=(GIVRE, AMBRE, ALERTE)[n])
            cam = (1.02 + .14 * ease(tt / 1.2), 90, 175); fxd.update(tension=.25 + .1 * n, choc=.45 * math.exp(-tt * 7), grade='froid' if n != 1 else 'cinema')
        elif t < f:                                                   # au ras du sol, sous la porte
            tt = t - e
            im = dessous(t, clamp((tt + .30) / 2.0)); once('ds', 'scurry', t=e + .3); once('mot2', 'moteur', 5.0, t=e); once('dsf', 'siffle', 1.1, t=e + .2)
            for i in range(3):
                once(('dp', i), 'thud', t=e + .35 + i * .55); once(('db', i), 'boop', t=e + .5 + i * .5)
            cam = (1.22 + .16 * ease(tt / 2), 92, 186); fxd.update(tension=.45, choc=.4 * math.exp(-tt * 6))
        else:                                                         # son visage, puis les hublots : une ombre, puis deux
            tt = t - f; m = 1.15
            if tt < m:
                im = closeup(reserve(t), tt, 'inquiet', 'terreur', round(clamp((tt - .3) / .25) * 4) / 4, light={**face.LUMIERES['dessous'], 'teinte': ((.42, .30, .62), (.94, .72, 1.12)), 'force': 1.0}, shot='tres_gros', yaw=.30, look=(.05, .10), blink=False)
                once('fv', 'thud', t=f + .3); cam = (1.03 + .10 * ease(tt / 1.2), 90, 165); fxd['tension'] = .45
            else:
                u = tt - m
                im = reserve(t, double=ease((u - .35) / .8), amb=(.20, .19, .30)); im = crop2(im, 45, 84, 90, 160)
                once('dbl', 'reveal', t=f + m + .5); once('dbs', 'siffle', 1.0, t=f + m + .1); once('dbs2', 'siffle', .9, t=f + m + .75)
                cam = (1.0 + .16 * ease(u / 2.4), 90, 130); fxd.update(tension=.6, choc=.6 * math.exp(-(u - .5) * 6) if u > .5 else 0)
        return im, cam, layer, fxd


class E7:
    dur, apres = 14.0, 4.3

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .42, 'tension': .05, 'grade': 'chaud'}; cam = None
        a, b, c, d, e, f, g = minutage(("ca siffle", -.12, 2.2), ("il la coupe", -.12, 4.2), ("ca siffle encore", -.45, 5.0), ("ca respire", .12, 6.9), ("n'ouvre pas", -.10, 8.3), ("abonne", -.12, 9.3), ("une deuxieme sortie", -.10, 10.9), mini=.85)
        coupe_ = max(g + 1.8, quand("une deuxieme sortie", 2.6, 13.6))
        if t >= coupe_:
            t0 = coupe_ + .35
            if t < t0 + 1.2:
                typewriter(layer, "PROCHAIN", t0, t, y=128)
            else:
                l = text_img("PROCHAIN", (236, 232, 226), shadow=(40, 10, 16), scale=2); paste(layer, l, (W - l.width) // 2, 128); typewriter(layer, "PATIENT...", t0 + 1.2, t, y=150)
            if t > coupe_ + .8:
                for i, s in enumerate(("SCP-303 : AJALKALINE", "SCP WIKI - CC BY-SA 3.0")):
                    q = text_img(s, (150, 144, 160)); paste(layer, q, (W - q.width) // 2, 274 + 12 * i)
            return new(W, H, rgba(NOIR)), None, layer, {'vignette': .4}
        if t < a:                                                     # chez lui, enfin
            x = max(lerp(116, 40, t / 1.9), 40)
            im = bureau(t, [doc_en(x, 286, flip=True, phase=(-x / 26) % 1 if t < 1.9 else None, prop='bag', mouth='smile')], feu=.5 + .5 * ease(t / a))
            once('pf', 'thud', t=.15); once('bo', 'bouilloire', b - a + .9, t=max(.1, a - .5)); caption(layer, "BUREAU DU DOCTEUR", .3, t, y=22, accent=AMBRE); cam = (1 + .10 * ease(t / a), 92, 195)
        elif t < b:                                                   # la bouilloire
            tt = t - a; im = plaque_(t, 1.0, 1.0)
            for i in range(3):
                once(('gg', i), 'drip', t=a + .2 + i * .4)
            cam = (1 + .14 * ease(tt / 1.8), 96, 160)
        elif t < c:                                                   # il tourne le bouton ; soulagé
            tt = t - b
            if tt < .62 or c - b < 1.1:
                k = ease((tt - .22) / .2); im = plaque_(t, 1 - k, 1 - k, ease(tt / .25)); once('cl', 'switch', t=b + .28); cam = (1.14, 104, 175)
            else:
                im = closeup(bureau(t, feu=0), tt - .62, 'soulage', light='chaud', yaw=.35, look=(.06, -.08)); cam = (1.04, 90, 165)
        elif t < d:                                                   # et ça siffle encore
            tt = t - c; m = clamp(quand("ca siffle encore", .55, c + 1.0) - c, .5, 1.1)
            dec = bureau(t, feu=0, presence=1.0, givre=.45)
            im, cam = reaction(dec, tt, 'soulage', 'terreur', t0=max(.1, m - .3), light='chaud', yaw0=.10, yaw=.62, look=(.26, 0), sweat=.25 + tt * .2)
            once('sfa', 'siffle', 1.4, t=c + max(0, m - .5)); once('sfh', 'hit', t=c + m); fxd.update(tension=.45 if tt > m else .1, grade='cinema' if tt > m else 'chaud')
        elif t < e:                                                   # chez toi : ta porte, vue de ton lit
            tt = t - d; im = ta_chambre(t); fxd.update(avant=(_couette(), 2.2), tension=.3, grade='cinema')
            souffler('tc', d + .1, e + .6, 1.2); once('tcg', 'creak', t=d + .8); cam = (1 + .16 * ease(tt / 2), 92, 205)
        elif t < f:                                                   # ta poignée
            tt = t - e; im = crop2(ta_chambre(t, 1.4 if .2 < tt < .75 else 0), 70, 118, 60, 107)
            once('tp', 'poignee', t=e + .2); once('tp2', 'poignee', t=e + .5); fxd.update(tension=.5, grade='cinema', choc=.5 * math.exp(-(tt - .2) * 7) if tt > .2 else 0); cam = (1 + .12 * ease(tt), 100, 150)
        elif t < g:                                                   # le docteur file vers la fenêtre, dos à la porte
            tt = t - f; x = lerp(84, 34, ease(tt / 1.3))
            im = bureau(t, [doc_en(x, 286, flip=True, phase=(-x / 13) % 1 if tt < 1.3 else None, run=True, mouth='open')], feu=0, presence=1.0, givre=.5, lampe=.55 if int(t * 13) % 6 == 0 else .9)
            once('fz', 'buzz', t=f + .3); once('fz2', 'buzz', t=f + .9); once('sfp', 'siffle', 1.0, t=f + .1); fxd.update(tension=.3, grade='cinema'); cam = (1.04 + .12 * ease(tt / 1.5), 84, 200)
        else:                                                         # la fenêtre : elle est déjà là
            tt = t - g; k = ease((tt - .45) / .5); reste = coupe_ - g
            im = fenetre(t, k, clamp((tt - .75) / .55)); epaule(im, tt, 'gauche', nuance=.5, light='froid', taille=.92)
            once('fg', 'givre', t=g + .4); once('fg1', 'givre', t=g + .7); once('fg2', 'reveal', t=g + .8); once('fg3', 'siffle', 1.4, t=g + .5); once('fg4', 'switch', t=coupe_ - .16)
            fxd.update(tension=.2 + .5 * k, choc=.8 * math.exp(-(tt - .8) * 5) if tt > .8 else 0, grade='froid'); cam = (1.02 + .20 * ease(tt / reste), 106, 178)
            if t > coupe_ - .14:
                return new(W, H, rgba(NOIR)), None, layer, {'vignette': .4}
        return im, cam, layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("black", 0.6), ("wipe", 0.5), ("flash", 0.3), ("cross", 0.6), ("black", 0.8), ("door", 0.8)]

SOUND = {
    "surface": ["tile", "tile", "tile", "stone", "tile", "stone", "wood"],
    "ambience": ["hum", "wind", "hum", "hum", "none", "hum", "wind"],
    "music": [(0, 0.0, "dark"), (0, ("ce soir", -.1, 4.5), "curious"), (1, ("personne n'en", -.1, 5.3), "dark"), (2, 0.0, "box"), (2, ("dans le placard", -.1, 2.8), "silence"), (2, ("il le sait", 0, 5.7), "dark"), (2, ("depuis", 0, 8.2), "curious"),
              (3, 0.0, "dark"), (3, ("se fige", -.05, 6.6), "silence"), (3, ("c'est dans nos", 0, 7.6), "dark"), (4, 0.0, "curious"), (4, ("et dedans", .3, 4.6), "dark"), (4, ("mort de soif", .15, 8.3), "silence"), (4, ("a quatre metres", .2, 9.6), "dark"),
              (5, 0.0, "dark"), (6, 0.0, "box"), (6, ("ca siffle encore", -.45, 5.0), "silence"), (6, ("si ca respire", -.1, 6.6), "dark"), (6, ("une deuxieme sortie", 2.6, 13.6), "cut")],
    "root": 4,
    # trois coups frappés à une porte, toujours sur la même note, et de l'autre côté une réponse qui sonne à côté (la bémol, mi bémol)
    "theme": {"univers": "rituel", "bpm": 76,
              "motif": [(0, 74), (.5, 74), (1, 74), (2.5, 77), (4, 74), (4.5, 74), (5, 74), (6.5, 80), (8, 75), (8.5, 75), (9, 75), (10.5, 79), (12, 77), (13.5, 74), (15, 69),
                        (16, 81), (16.5, 81), (17, 81), (18.5, 77), (20, 82), (21, 77), (22.5, 74), (24, 79), (24.5, 79), (25, 79), (26.5, 75), (28, 73), (29, 76), (30.5, 68)]},
}

META = {
    "title": "Dr Pixel - Épisode 35 : Derrière la porte (SCP-303)",
    "file": "DrPixel-EP035-SCP-303.mp4",
    "voice": "Charon",
    "tiktok_title": "N'ouvre pas cette porte ! Dr Pixel et SCP-303",
    "caption": ("Si ça respire derrière la porte, n'ouvre pas. Personne n'y arrive, de toute façon 🚪🦷 "
                "Et toi, ta chambre a combien de sorties ? "
                "#scp #scpfoundation #scp303 #pixelart #animation "
                "· SCP-303 par AJAlkaline, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Derrière cette porte, quelqu'un respire. N'ouvre pas. Ce soir, le docteur Pixel lui rend visite."},
    {"text": "SCP-303 apparaît derrière les portes fermées. Personne n'en a vu plus de dix pour cent. Pourtant, tous la décrivent. Pas de visage. Une bouche immense.",
     "say": "S.C.P. trois zéro trois apparaît derrière les portes fermées. Personne n'en a vu plus de dix pour cent. Pourtant, tous la décrivent. Pas de visage. Une bouche immense."},
    {"text": "Un agent veut du lait en poudre. Dans le placard, ça siffle. Il n'ouvre pas. Il le sait, elle est là, recroquevillée. Depuis, il manque un pot de lait."},
    {"text": "Un homme doit ouvrir, sous peine de mort. Il refuse. Le docteur essaie. Sa main se fige. C'est dans nos gènes, comme la peur des serpents."},
    {"text": "Un chercheur, dans une réserve. Une seule sortie, un sas. Et dedans, la chose. Un jour. Deux. Cinq. Mort de soif, à quatre mètres du couloir."},
    {"text": "Elle garde une réserve. Elle y rapporte ce qu'elle vole. Des scalpels. Un générateur. Deux cadavres. Pour en faire quoi ? Personne ne sait."},
    {"text": "Le docteur rentre au bureau. Ça siffle. C'est la bouilloire. Il la coupe. Ça siffle encore. Si ça respire derrière ta porte, n'ouvre pas. Abonne-toi, et garde une deuxième sortie."},
]
