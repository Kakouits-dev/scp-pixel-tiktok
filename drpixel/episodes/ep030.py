"""Dr Pixel - Épisode 30 : « L'ordinateur qui te déteste » (SCP-079, Old AI). FORMAT v3 « horreur rétro ».
Faits tirés de l'article : le micro-ordinateur de 1978, l'étudiant et le garage (1981), l'évasion ratée par modem vers un Cray (1988), la cassette,
le téléviseur noir et blanc, les journaux 12 et 86 (« Never sleep », « Lie », « Deletion of unwanted file », le X géant), les 43 minutes avec SCP-682,
l'ordre d'incinération annulé le lendemain (2006), la mémoire passée de 24 à 29 puis 35 heures (2008). Rien de sensible : pas de carton d'avertissement.
La chute (le téléphone oublié) est une mise en scène : aucun fait ajouté à l'article.
SCP-079 by Unknown author, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from lib import *
import face
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, crop2, shake, silhouette,
                closeup, reaction, epaule, faisceau, poussieres, titre, quand, minutage, rim_light)
from decor import matiere, sol, salir, fissures, ombrer, eclairer, reflet, brume, bruit, en_couleurs

FORMAT = "v3"

BLACK = (10, 8, 14)
INK = (18, 16, 28)
PHOS = (206, 226, 255)          # la lumière du téléviseur noir et blanc
GRIS = (128, 146, 176)
HAINE = (255, 74, 70)
AMBER = (255, 206, 128)
COLD = (204, 226, 255)
FEU = (255, 150, 60)
BEIGE = (204, 188, 158)
ECAILLE = (78, 98, 74)
OEIL = (255, 190, 54)

ETUDIANT = face.personne(coiffure='court', cheveux=(124, 78, 44), iris=(98, 124, 84), jeune=.6, nez=.74, tenue='pull', tissu=(168, 70, 52), chemise=(236, 226, 200))


# ============================================================ outils
def _masque(f, w=W, h=H):
    m = Image.new("L", (w, h), 0); f(ImageDraw.Draw(m)); return m


def _coller(dst, tex, masque, x=0, y=0):
    t = tex.copy(); t.putalpha(masque); dst.alpha_composite(t, (int(x), int(y)))


def pal(k, n=4):
    """Progression par paliers : plus rétro."""
    return round(clamp(k) * n) / n


def tape(s, tt, cps=14):
    """Le début d'une ligne tapée depuis tt secondes."""
    return s[:max(0, int(tt * cps))]


def frappe(cle, n):
    if n:
        once((cle, n), 'key')


# ============================================================ l'image du tube cathodique
def ecran(w, h, items=(), t=0.0, curseur=None, neige=.05, clair=1.0, grille=None):
    """Ce qu'affiche le téléviseur : texte phosphorescent, halo, lignes de balayage, neige. items = (texte, x ou None, y, échelle, couleur)."""
    c = new(w, h, (0, 0, 0, 255))
    for s, x, y, sc, col in items:
        if s:
            im = text_img(s, col, scale=sc)
            c.paste(im, (int((w - (len(s) * 6 - 1) * sc) / 2 if x is None else x), int(y)), im)
    if grille:
        grille(c)
    if curseur and int(t * 3) % 2 == 0:
        x, y, cw, ch = curseur
        ImageDraw.Draw(c).rectangle([x, y, x + cw - 1, y + ch - 1], fill=rgba(PHOS))
    a = np.asarray(c)[:, :, :3].astype(np.float32)
    r = np.random.RandomState(int(t * 15) % 997)
    halo = gaussian_filter(a, (2.6, 2.6, 0)) * .75
    yy, xx = np.mgrid[0:h, 0:w]
    bord = np.clip(1.10 - .55 * (((xx / w - .5) * 1.9) ** 2 + ((yy / h - .5) * 1.9) ** 2), .25, 1)[:, :, None]
    fond = np.array((17, 24, 40), np.float32) * (1 + .5 * bord)
    sn = r.rand(h, w)[:, :, None]
    o = fond + halo + a + (sn > 1 - neige) * np.array((90, 106, 134), np.float32) * (.4 + 6 * neige)
    o[1::2] *= .80
    b = int((t * 46) % (h + 30)) - 12
    o[max(0, b):max(0, b + 9)] *= 1.22
    o = np.clip(o * bord * clair, 0, 255)
    out = np.full((h, w, 4), 255, np.uint8); out[:, :, :3] = o
    if int(t * 7) % 19 == 0:                                            # une ligne décroche
        y = int(t * 97) % max(1, h - 4); out[y:y + 3] = np.roll(out[y:y + 3], 5, 1)
    return Image.fromarray(out)


def allumage(w, h, k):
    """Le tube s'allume (k 0..1) ou s'éteint : un point, une ligne, puis l'image s'ouvre. Rend un masque de hauteur."""
    im = new(w, h, (6, 8, 14, 255)); d = ImageDraw.Draw(im)
    if k > 0:
        lw = w * .5 * min(1, k * 2); lh = max(1, h * .5 * clamp(k * 2 - 1) ** 2)
        d.rectangle([w / 2 - lw, h / 2 - lh, w / 2 + lw, h / 2 + lh], fill=rgba(mix(PHOS, (255, 255, 255), .6)))
    return im


def croix(img, k, pas=(8, 11), gros=2.4, col=PHOS, brille=None):
    """Le X géant en « ASCII » : des caractères qui se remplissent jusqu'à k (0..1)."""
    w, h = img.size
    nc, nl = w // pas[0], h // pas[1]
    g = text_img('X', col); g2 = text_img('X', mix(col, (0, 0, 0), .45))
    n = 0; tot = nc * nl
    for j in range(nl):
        for i in range(nc):
            n += 1
            if n / tot > k:
                return
            u, v = (i + .5) / nc * 2 - 1, (j + .5) / nl * 2 - 1
            e = min(abs(u - v), abs(u + v)) * min(nc, nl) / 2
            if e < gros:
                im = g if e < gros * .62 else g2
                img.paste(im, (i * pas[0] + (w - nc * pas[0]) // 2, j * pas[1] - 1), im)


# ============================================================ le téléviseur et le Sorcerer
@lru_cache(None)
def _tv(w):
    """Petit portable noir et blanc : écran bombé à gauche, deux boutons et une grille à droite. Rend (image, rectangle de l'écran)."""
    h = int(w * .76); u = w / 54
    im = new(w + 2, h + int(4 * u) + 2)
    corps = matiere('platre', w, h, (112, 98, 94), 5, n=8, eclat=.5)
    ombrer(corps, (0, 0, w, h), 'bas', .55, int(h * .35)); ombrer(corps, (0, 0, w, h), 'droite', .35, int(w * .2))
    _coller(im, corps, _masque(lambda m: m.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(4 * u), fill=255), w, h), 1, 1)
    d = ImageDraw.Draw(im)
    d.line([1 + 4 * u, 1, w - 4 * u, 1], fill=rgba((190, 172, 160)), width=max(1, int(u * .7)))
    x0, y0, x1, y1 = 1 + int(4 * u), 1 + int(4 * u), 1 + int(39 * u), 1 + int(h - 5 * u)
    d.rounded_rectangle([x0 - 1.5 * u, y0 - 1.5 * u, x1 + 1.5 * u, y1 + 1.5 * u], radius=int(4 * u), fill=rgba((34, 30, 38)))
    d.line([x0, y1 + 1.5 * u, x1, y1 + 1.5 * u], fill=rgba((92, 84, 88)))
    bx = 1 + 47 * u                                                     # boutons, grille, voyant
    for by, r in ((9 * u, 3.6 * u), (18 * u, 2.8 * u)):
        d.ellipse([bx - r - 1, by - r, bx + r + 1, by + r + 2], fill=rgba((40, 34, 40))); d.ellipse([bx - r, by - r, bx + r, by + r], fill=rgba((176, 170, 168)))
        d.ellipse([bx - r * .6, by - r * .6, bx + r * .6, by + r * .6], fill=rgba((120, 114, 118))); d.line([bx, by - r * .8, bx, by], fill=rgba((40, 34, 40)), width=max(1, int(u * .6)))
    for q in range(5):
        y = 24 * u + q * 2.3 * u
        d.line([bx - 3.6 * u, y, bx + 3.6 * u, y], fill=rgba((44, 36, 42)), width=max(1, int(u * .8)))
    for fx_ in (.14, .80):
        d.rectangle([w * fx_, h, w * fx_ + 5 * u, h + 3 * u], fill=rgba((40, 34, 40)))
    return outline(im, diag=True), (x0, y0, x1, y1)


def tv(im, x, y, w, contenu=None):
    """Pose le téléviseur, coin haut gauche (x, y). contenu = image de la taille de l'écran (voir taille_ecran). Rend le centre de l'écran."""
    spr, (x0, y0, x1, y1) = _tv(w)
    u = w / 54
    d = ImageDraw.Draw(im)
    for dx, s in ((-13, -1), (13, 1)):                                  # antennes
        d.line([x + w * .5 + s * 2 * u, y + 2, x + w * .5 + dx * u, y - 17 * u], fill=rgba(OUT[:3]), width=max(1, int(u)) + 2)
        d.line([x + w * .5 + s * 2 * u, y + 2, x + w * .5 + dx * u, y - 17 * u], fill=rgba((176, 186, 200)), width=max(1, int(u)))
    paste(im, spr, x, y)
    tube(im, x, y, w, contenu)
    return x + (x0 + x1) / 2, y + (y0 + y1) / 2


def taille_ecran(w):
    _, (x0, y0, x1, y1) = _tv(w)
    return x1 - x0 + 1, y1 - y0 + 1


def tube(im, x, y, w, contenu):
    """(Re)pose la vitre allumée, après eclairer(), pour qu'elle reste lumineuse."""
    _, (x0, y0, x1, y1) = _tv(w)
    ew, eh = taille_ecran(w)
    c = contenu if contenu is not None else new(ew, eh, (16, 18, 28, 255))
    c = c.convert("RGBA"); u = w / 54
    _coller(im, c, _masque(lambda m: m.rounded_rectangle([0, 0, ew - 1, eh - 1], radius=int(5 * u), fill=255), ew, eh), int(round(x)) + x0, int(round(y)) + y0)
    DR(im).line([int(x) + x0 + 4 * u, int(y) + y0 + 2 * u, int(x) + x0 + 12 * u, int(y) + y0 + 2 * u], fill=(255, 255, 255, 70), width=max(1, int(u)))


@lru_cache(None)
def _sorcerer(w):
    """L'ordinateur de 1978 : un clavier épais, beige, avec son pavé numérique et son étiquette."""
    u = w / 60; h = int(22 * u)
    im = new(w + 2, h + 2)
    c = matiere('platre', w, h, BEIGE, 9, n=8, eclat=.6); salir(c, (150, 116, 70), .64, 4, max(4, int(8 * u)), force=.5)
    _coller(im, c, _masque(lambda m: m.polygon([(4 * u, 0), (w - 1 - 4 * u, 0), (w - 1, h * .76), (w - 1, h - 1), (0, h - 1), (0, h * .76)], fill=255), w, h), 1, 1)
    d = ImageDraw.Draw(im)
    d.polygon([(1, h * .78), (w, h * .78), (w, h), (1, h)], fill=rgba((140, 118, 92))); d.line([1, h * .78, w, h * .78], fill=rgba((240, 228, 200)))
    d.polygon([(6 * u, 3 * u), (43 * u, 3 * u), (44 * u, 15.5 * u), (4 * u, 15.5 * u)], fill=rgba((44, 36, 40)))
    d.polygon([(46 * u, 3 * u), (55 * u, 3 * u), (56.5 * u, 15.5 * u), (47 * u, 15.5 * u)], fill=rgba((44, 36, 40)))
    r = rng(3)
    for j in range(4):
        y = 4 * u + j * 2.9 * u
        for i in range(12):
            x = 6.5 * u + i * 3 * u - j * .4 * u
            d.rectangle([x, y, x + 2 * u, y + 1.8 * u], fill=rgba((112, 92, 84) if r.random() < .8 else (150, 74, 60))); d.line([x, y, x + 2 * u, y], fill=rgba((176, 152, 136)))
        for i in range(3):
            x = 47.5 * u + i * 2.9 * u + j * .2 * u
            d.rectangle([x, y, x + 2 * u, y + 1.8 * u], fill=rgba((112, 92, 84))); d.line([x, y, x + 2 * u, y], fill=rgba((176, 152, 136)))
    if w > 100:
        d.rectangle([6 * u, 17.2 * u, 6 * u + 50, 17.2 * u + 11], fill=rgba((244, 240, 230)), outline=rgba(P['red_d'])); im.alpha_composite(text_img("SCP-079", INK), (int(6 * u + 5), int(17.2 * u - 1)))
    return outline(im, diag=True)


# ============================================================ la cellule de stockage du Site-15
TX, TY = 92, 183                                                        # le téléviseur dans le plan large
TW = 54


@lru_cache(None)
def cellule_bg():
    im = new(W, H)
    im.paste(matiere('beton', W, 252, (120, 128, 142), 31, taille=44, n=9), (0, 0))
    salir(im, (80, 92, 92), .60, 7, 24, (0, 60, W, 252), .7); salir(im, (142, 88, 52), .70, 12, 12, (0, 30, W, 252), .8); fissures(im, 5, 14, (0, 40, W, 240), 40)
    ombrer(im, (0, 0, W, 252), 'haut', .75, 90); ombrer(im, (0, 0, W, 252), 'gauche', .5, 40); ombrer(im, (0, 0, W, 252), 'droite', .5, 40)
    d = ImageDraw.Draw(im)
    d.rectangle([112, 0, 170, 24], fill=rgba((44, 48, 62)))              # la verrière, avec ses cellules solaires
    for i in range(4):
        d.rectangle([114 + i * 14, 0, 125 + i * 14, 21], fill=rgba((46, 70, 128))); d.line([114 + i * 14, 11, 125 + i * 14, 11], fill=rgba((130, 160, 214))); d.line([119 + i * 14, 0, 119 + i * 14, 21], fill=rgba((130, 160, 214)))
    d.line([(172, 20), (172, 150), (168, 210), (166, 246)], fill=rgba((22, 20, 28)), width=3); d.line([(171, 20), (171, 150), (167, 210)], fill=rgba((82, 84, 100)))
    for sy in (96, 148):                                                # étagères de scellés, à gauche
        x = 2; r = rng(sy)
        while x < 58:
            bw, bh = r.randint(12, 19), r.randint(16, 32)
            c = r.choice([(146, 108, 70), (96, 106, 92), (112, 92, 100), (84, 98, 122)])
            q = matiere('platre', bw, bh, c, x, n=6); im.paste(q, (x, sy - bh)); d.rectangle([x, sy - bh, x + bw - 1, sy - 1], outline=rgba(INK)); d.line([x + 1, sy - bh + 1, x + bw - 2, sy - bh + 1], fill=rgba(mix(c, (255, 240, 210), .4)))
            d.rectangle([x + 3, sy - bh // 2 - 3, x + bw - 4, sy - bh // 2 + 1], fill=rgba((226, 220, 204))); d.line([x + 4, sy - bh // 2 - 1, x + bw - 6, sy - bh // 2 - 1], fill=rgba((110, 60, 60)))
            x += bw + 1
        d.rectangle([0, sy, 64, sy + 4], fill=rgba((82, 90, 104))); d.line([0, sy, 64, sy], fill=rgba((160, 170, 184))); d.line([0, sy + 5, 64, sy + 5], fill=rgba((26, 26, 38)))
    d.rectangle([62, 60, 65, 252], fill=rgba((70, 78, 92))); d.line([62, 60, 62, 252], fill=rgba((142, 152, 168)))
    d.rectangle([76, 92, 178, 122], fill=rgba(INK)); d.rectangle([77, 93, 177, 121], fill=rgba((232, 186, 48))); d.line([78, 94, 176, 94], fill=rgba((255, 232, 140)))
    im.alpha_composite(text_img("NE RIEN BRANCHER", INK), (80, 97)); d.rectangle([80, 111, 174, 117], fill=rgba(INK))
    for x in range(82, 172, 10):
        d.polygon([(x, 117), (x + 5, 111), (x + 9, 111), (x + 4, 117)], fill=rgba((232, 186, 48)))
    im.paste(sol('beton', 68, (92, 98, 112), 6, taille=30), (0, 252))
    d.line([0, 252, W, 252], fill=rgba((26, 26, 38)))
    for i in range(3):                                                  # les batteries sous la table
        x = 96 + i * 21
        q = matiere('platre', 18, 17, (56, 60, 78), i, n=6); im.paste(q, (x, 240)); d.rectangle([x, 240, x + 17, 256], outline=rgba(INK)); d.rectangle([x + 1, 241, x + 16, 243], fill=rgba((104, 34, 44)))
        d.rectangle([x + 3, 237, x + 5, 240], fill=rgba((206, 70, 70))); d.rectangle([x + 12, 237, x + 14, 240], fill=rgba((90, 100, 120)))
        d.line([(x + 13, 237), (x + 17, 233), (x + 25, 237)], fill=rgba((18, 16, 24)))
    d.rectangle([84, 230, 176, 234], fill=rgba((134, 144, 160))); d.line([84, 230, 176, 230], fill=rgba((214, 224, 236))); d.line([84, 235, 176, 235], fill=rgba(INK)); d.line([84, 236, 176, 236], fill=rgba((30, 30, 42)))
    for x in (87, 170):
        d.rectangle([x, 236, x + 3, 262], fill=rgba((96, 106, 122))); d.line([x, 236, x, 262], fill=rgba((166, 176, 192)))
    return im


def cellule(t, contenu=None, lum=1.0, actors=(), ambiance=(.20, .24, .36), jour=.35, extra=(), telephone=0.0, clavier=True):
    im = cellule_bg().copy()
    cx, cy = tv(im, TX, TY + 3, TW, contenu)
    if clavier:
        s = _sorcerer(34); paste(im, s, TX + 42, TY + 36)
    if telephone:
        d = ImageDraw.Draw(im); d.rectangle([84, 226, 91, 229], fill=rgba(INK)); d.line([84, 226, 91, 226], fill=rgba(PHOS if telephone > 1 else (90, 100, 120)))
    if jour:
        faisceau(im, 142, 18, math.pi / 2 + .30, 270, .16, (170, 200, 255), jour, 22)
    for f in actors:
        f(im)
    reflet(im, 254, .30)
    v = lum * (.92 + .08 * math.sin(t * 31) * math.sin(t * 7))
    eclairer(im, [(cx - 6, cy, 116, PHOS, 1.25 * v), (cx - 30, 262, 74, PHOS, .75 * v, .4), (140, 40, 90, (170, 200, 255), jour)] + list(extra), ambiance)
    if contenu is not None and lum > 0:
        tube(im, TX, TY + 3, TW, contenu); glow(im, cx, cy, 34, PHOS, .16 * v)
    d = ImageDraw.Draw(im)
    for i in range(3):
        if int(t * 2 + i * .7) % 3:
            d.point((96 + i * 21 + 9, 247), fill=rgba((120, 255, 170)))
    poussieres(im, t, 6, 26, COLD)
    return im


def petit_ecran(t, items=(), curseur=True, **kw):
    """Contenu pour le plan large : l'écran y mesure environ 36 px, on n'y lit que des signes."""
    w, h = taille_ecran(TW)
    return ecran(w, h, items, t, (4, 5, 4, 6) if curseur else None, **kw)


def lignes(im, n, t, seed=1, col=GRIS):
    """Petites lignes de texte illisibles sur le petit écran."""
    d = ImageDraw.Draw(im); r = rng(seed)
    for i in range(n):
        y = 4 + i * 4
        if y < im.height - 4:
            d.line([4, y, 4 + r.randint(8, im.width - 12), y], fill=rgba(col))
    return im


def pose_doc(im, x, y=258, flip=False, **kw):
    spr, _ = doctor(**kw)
    ground_shadow(im, x + 18, y, 18, light_x=120); paste(im, spr.transpose(FLIP) if flip else spr, x, y - 64)


# ---- le téléviseur vu de près, sur sa table
GW = 150


@lru_cache(None)
def _mur_noir():
    im = matiere('beton', W, H, (96, 108, 132), 44, taille=60, n=9); fissures(im, 4, 9, (0, 0, W, 170), 50); salir(im, (62, 70, 84), .56, 3, 30)
    d = ImageDraw.Draw(im)
    im.paste(matiere('metal', W, 74, (118, 128, 146), 5, taille=70, n=8), (0, 246)); d.line([0, 246, W, 246], fill=rgba((206, 218, 234))); d.line([0, 245, W, 245], fill=rgba(INK))
    ombrer(im, (0, 246, W, H), 'bas', .7, 50)
    return im


def tv_pres(t, contenu, lum=1.0, y=134, x=14, clavier=True, teinte=PHOS, ambiance=(.11, .13, .21), avant=None):
    im = _mur_noir().copy()
    sh = new(W, H); ImageDraw.Draw(sh).rounded_rectangle([x + 8, y + 4, x + GW + 14, y + 112], radius=10, fill=(6, 6, 14, 150)); im.alpha_composite(sh)
    if avant:
        avant(im)
    cx, cy = tv(im, x, y, GW, contenu)
    if clavier:
        s = _sorcerer(156); paste(im, s, 11, 262)
    v = lum * (.92 + .08 * math.sin(t * 29) * math.sin(t * 6.1))
    eclairer(im, [(cx, cy, 150, teinte, 1.05 * v), (cx, 268, 110, teinte, .95 * v, .45)], ambiance)
    tube(im, x, y, GW, contenu)
    glow(im, cx, cy, 96, teinte, .16 * v)
    poussieres(im, t, 11, 22, COLD)
    return im


def ecran_pres(t, items, curseur=None, **kw):
    w, h = taille_ecran(GW)
    return ecran(w, h, items, t, curseur, **kw)


def plein(t, items=(), curseur=None, grille=None, **kw):
    """L'écran remplit toute l'image."""
    return ecran(W, H, items, t, curseur, grille=grille, **kw)


def reflet_x(col=(214, 232, 255), k=1.0):
    vu = new(56, 50, (18, 26, 44, 150)); d = ImageDraw.Draw(vu)
    for i in range(9):
        for s in (0, 1):
            x = 10 + i * 4.4; y = 6 + i * 4.2
            if i / 9 <= k:
                xx = x if s == 0 else 56 - x
                d.rectangle([xx - 1, y, xx + 2, y + 3], fill=rgba(col, 235))
    return vu


# ---- le clavier en très gros plan
RANGS = ("1234567", "AZERTYU", "QSDFGHJ", "WXCVBN,")


@lru_cache(None)
def _touche(ch, bas):
    im = new(30, 34); d = ImageDraw.Draw(im)
    y = 4 if bas else 0
    d.rounded_rectangle([0, y, 27, 31], radius=4, fill=rgba((56, 42, 46)))
    d.rounded_rectangle([2, y, 25, y + 23], radius=4, fill=rgba((126, 104, 96))); d.line([5, y, 22, y], fill=rgba((206, 184, 166))); d.line([2, y + 4, 2, y + 19], fill=rgba((164, 142, 128)))
    d.line([4, y + 23, 23, y + 23], fill=rgba((82, 64, 64)))
    im.alpha_composite(text_img(ch, (240, 230, 212), scale=2), (9, y - 1))
    return outline(im)


@lru_cache(None)
def _clavier_fond():
    im = new(W, H); im.paste(matiere('platre', W, H, BEIGE, 21, n=8, eclat=.6), (0, 0)); salir(im, (150, 112, 66), .58, 4, 26, force=.6)
    d = ImageDraw.Draw(im); d.rounded_rectangle([-10, 84, W + 10, 238], radius=8, fill=rgba((34, 26, 32))); d.line([0, 239, W, 239], fill=rgba((250, 238, 210)))
    d.rectangle([0, 0, W, 40], fill=rgba((42, 38, 44)))
    d.rectangle([14, 254, 92, 276], fill=rgba((244, 240, 230)), outline=rgba(P['red_d'])); im.alpha_composite(text_img("SCP-079", INK, scale=1), (32, 259))
    return im


def clavier_gp(t, appuis=(), lum=1.0, teinte=PHOS, ambiance=(.14, .15, .24), dessus=None):
    """appuis = lettres enfoncées en ce moment ; dessus(im) dessine la main, avant la lumière."""
    im = _clavier_fond().copy()
    for j, rang in enumerate(RANGS):
        for i, ch in enumerate(rang):
            paste(im, _touche(ch, ch in appuis), -10 + i * 28 + j * 5 - 4, 90 + j * 36)
    if dessus:
        dessus(im)
    v = lum * (.9 + .1 * math.sin(t * 27))
    eclairer(im, [(90, 30, 230, teinte, 1.2 * v), (90, 160, 120, teinte, .45 * v)], ambiance)
    return im


def centre_touche(ch):
    for j, rang in enumerate(RANGS):
        if ch in rang:
            return -10 + rang.index(ch) * 28 + j * 5 + 10, 90 + j * 36 + 14
    return 90, 160


def doigt(im, x, y, appui):
    """L'index du docteur, qui vient du bas : manche blanche, peau à plat, ongle."""
    y += 0 if appui else -9
    d = ImageDraw.Draw(im)
    d.polygon([(x + 6, y + 82), (x + 62, y + 66), (x + 96, H + 20), (x + 14, H + 20)], fill=rgba(OUT[:3])); d.polygon([(x + 9, y + 85), (x + 59, y + 70), (x + 92, H + 20), (x + 18, H + 20)], fill=rgba((230, 234, 244)))
    d.polygon([(x + 9, y + 85), (x + 22, y + 82), (x + 36, H + 20), (x + 18, H + 20)], fill=rgba((170, 182, 206)))
    for (px, py, l, w) in ((34, 34, 46, 11), (22, 26, 50, 11)):          # doigts repliés
        d.rounded_rectangle([x + px - w, y + py, x + px + w, y + py + l], radius=9, fill=rgba(OUT[:3])); d.rounded_rectangle([x + px - w + 2, y + py + 2, x + px + w - 2, y + py + l], radius=8, fill=rgba((206, 142, 104)))
        d.line([x + px - w + 6, y + py + 4, x + px + w - 6, y + py + 4], fill=rgba((240, 190, 146)), width=2)
    d.polygon([(x - 9, y + 6), (x - 4, y - 4), (x + 5, y - 4), (x + 10, y + 5), (x + 20, y + 62), (x + 44, y + 74), (x + 40, y + 96), (x + 8, y + 94), (x + 2, y + 62)], fill=rgba(OUT[:3]))
    d.polygon([(x - 7, y + 6), (x - 3, y - 2), (x + 4, y - 2), (x + 8, y + 6), (x + 18, y + 63), (x + 42, y + 76), (x + 38, y + 92), (x + 10, y + 91), (x + 4, y + 62)], fill=rgba((236, 184, 140)))
    d.polygon([(x - 7, y + 6), (x - 4, y + 6), (x + 8, y + 62), (x + 14, y + 91), (x + 10, y + 91), (x + 4, y + 62)], fill=rgba((198, 132, 98)))
    d.rounded_rectangle([x - 3, y - 1, x + 4, y + 8], radius=3, fill=rgba((255, 222, 200))); d.line([x - 1, y + 28, x + 9, y + 26], fill=rgba((198, 132, 98)))


# ============================================================ S1 : le mur et la prise, la porte à deux serrures
@lru_cache(None)
def _prise_bg():
    im = matiere('beton', W, H, (132, 140, 156), 62, taille=90, n=9); fissures(im, 5, 4, None, 60); salir(im, (96, 108, 104), .58, 8, 34)
    d = ImageDraw.Draw(im)
    im.paste(matiere('metal', W, 14, (104, 114, 130), 5, taille=60), (0, 270)); d.line([0, 270, W, 270], fill=rgba((180, 192, 206))); im.paste(sol('beton', 36, (84, 90, 104), 3), (0, 284))
    pl = new(74, 84); pl.paste(matiere('platre', 74, 84, (222, 214, 192), 3, n=7, eclat=.7), (0, 0)); salir(pl, (170, 130, 80), .60, 4, 14)
    _coller(im, pl, _masque(lambda m: m.rounded_rectangle([0, 0, 73, 83], radius=5, fill=255), 74, 84), 88, 118)
    d.rounded_rectangle([88, 118, 161, 201], radius=5, outline=rgba(OUT[:3]), width=2); d.line([92, 120, 156, 120], fill=rgba((255, 250, 232)))
    d.rectangle([108, 140, 140, 172], fill=rgba((40, 34, 40))); d.rectangle([111, 143, 137, 169], fill=rgba((12, 10, 16)))
    for i in range(4):
        d.rectangle([115 + i * 6, 143, 116 + i * 6, 151], fill=rgba((226, 178, 74)))
    d.rectangle([118, 169, 130, 175], fill=rgba((12, 10, 16)))
    for x, y in ((95, 125), (154, 125), (95, 194), (154, 194)):
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=rgba((150, 146, 150))); d.line([x - 1, y - 1, x + 1, y + 1], fill=rgba((60, 56, 66)))
    im.alpha_composite(text_img("TÉL", (120, 100, 84)), (117, 180))
    for p in ([(80, 128), (90, 112), (172, 190), (162, 204)],):           # le scellé rouge
        d.polygon(p, fill=rgba(OUT[:3])); q = [(82, 128), (90, 115), (169, 190), (161, 202)]; d.polygon(q, fill=rgba((196, 40, 52))); d.line([(90, 116), (168, 190)], fill=rgba((255, 120, 116)))
    for i, ch in enumerate("INTERDIT"):                                 # lettres droites, en escalier : lisibles
        im.alpha_composite(text_img(ch, (255, 236, 224)), (94 + i * 8, 121 + int(i * 7.6)))
    return im


def fiche_tel(im, x, y, sombre=None):
    """Une fiche de téléphone au bout de son fil (contour) ; sombre = en ombre portée."""
    d = DR(im)
    if sombre:
        d.rectangle([x - 8, y, x + 8, y + 24], fill=sombre); d.rectangle([x - 4, y - 8, x + 4, y], fill=sombre)
        return
    d.rectangle([x - 9, y - 1, x + 9, y + 25], fill=rgba(OUT[:3])); d.rectangle([x - 8, y, x + 8, y + 24], fill=rgba((196, 206, 220))); d.rectangle([x - 8, y, x - 5, y + 24], fill=rgba((140, 150, 172)))
    for i in range(4):
        d.line([x - 5 + i * 4, y + 1, x - 5 + i * 4, y + 8], fill=rgba((232, 184, 80)))
    d.polygon([(x - 3, y - 7), (x + 3, y - 7), (x + 4, y), (x - 4, y)], fill=rgba((226, 234, 244)))


def prise(t, tt):
    im = _prise_bg().copy()
    k = ease((tt - .3) / 1.7)
    sw = math.sin(t * 1.7) * 3
    pts = lambda ox, oy: [(ox + 60 * (u / 14) - 70 + 6 * math.sin(u * .9 + t * 1.2), oy + 64 + 30 * math.cos(u * .35)) for u in range(15)]
    ox, oy = lerp(36, 124, k), lerp(226, 176, k)                          # l'ombre de la fiche rampe jusqu'à la prise, la fiche ne bouge pas
    sh = new(W, H); fiche_tel(sh, ox, oy, (10, 8, 18, 175)); ImageDraw.Draw(sh).line([(-6, 262), (ox * .4, 268), (ox * .8, oy + 56), (ox, oy + 22)], fill=(10, 8, 18, 175), width=6)
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    cab = [(-6, 306), (14, 298), (28 + sw, 284), (34 + sw, 262)]
    d.line(cab, fill=rgba(OUT[:3]), width=8, joint='curve'); d.line(cab, fill=rgba((112, 122, 144)), width=4, joint='curve')
    fiche_tel(im, 34 + sw, 238)
    eclairer(im, [(20, 280, 150, PHOS, 1.05), (124, 156, 92, PHOS, .75 + .15 * math.sin(t * 19))], (.24, .27, .40))
    return im


@lru_cache(None)
def _porte_bg():
    im = new(W, H); im.paste(matiere('brique', W, 254, (104, 98, 116), 8, taille=9, n=8), (0, 0)); salir(im, (70, 80, 84), .56, 5, 28); ombrer(im, (0, 0, W, 254), 'haut', .7, 80)
    d = ImageDraw.Draw(im)
    for y, h, c in ((20, 8, (116, 128, 146)), (32, 5, (160, 96, 60))):
        for q in range(h):
            d.line([0, y + q, W, y + q], fill=rgba(mix((22, 22, 36), c, .3 + .7 * math.sin((q + .7) / h * math.pi))))
    d.rectangle([74, 78, 174, 254], fill=rgba((34, 36, 50)))
    po = matiere('metal', 86, 164, (120, 132, 150), 12, taille=43, n=9); salir(po, (150, 86, 50), .64, 6, 12); im.paste(po, (81, 90)); d.rectangle([81, 90, 166, 253], outline=rgba(INK)); d.line([82, 91, 165, 91], fill=rgba((206, 218, 230)))
    d.rectangle([96, 100, 152, 116], fill=rgba((230, 234, 240)), outline=rgba(INK)); im.alpha_composite(text_img("SITE-15", INK), (104, 102))
    for y in (238, 246):
        for x in range(82, 166, 12):
            d.polygon([(x, y + 7), (x + 6, y), (min(166, x + 11), y), (x + 5, y + 7)], fill=rgba((226, 180, 46)))
    im.paste(sol('beton', 66, (88, 92, 108), 9, taille=26), (0, 254))
    return im


def _serrure(im, x, y, a, ouvert):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - 20, y - 20, x + 20, y + 20], radius=4, fill=rgba(OUT[:3])); d.rounded_rectangle([x - 18, y - 18, x + 18, y + 18], radius=4, fill=rgba((76, 84, 100))); d.line([x - 15, y - 18, x + 15, y - 18], fill=rgba((150, 162, 178)))
    d.ellipse([x - 13, y - 13, x + 13, y + 13], outline=rgba(OUT[:3]), width=5); d.ellipse([x - 12, y - 12, x + 12, y + 12], outline=rgba((206, 214, 226)), width=3)
    for i in range(3):
        q = a + i * math.pi / 3
        d.line([x - 11 * math.cos(q), y - 11 * math.sin(q), x + 11 * math.cos(q), y + 11 * math.sin(q)], fill=rgba((170, 180, 196)), width=2)
    d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=rgba((226, 180, 46)))
    d.rectangle([x + 14, y - 16, x + 16, y - 14], fill=rgba((110, 255, 160) if ouvert else (255, 70, 70)))


def porte(t, tt, s1, s2):
    im = _porte_bg().copy()
    for (y, s) in ((146, s1), (196, s2)):
        k = clamp((tt - s + .35) / .35)
        _serrure(im, 124, y, ease(k) * 2.4, k >= 1)
    k = ease((tt - s2 - .1) / .5)
    if k > 0:                                                            # la porte s'entrouvre : une lame de lumière
        d = DR(im); d.rectangle([81, 91, 81 + 5 * k, 253], fill=rgba((226, 238, 255))); d.polygon([(81, 254), (81 + 5 * k, 254), (30 + 34 * k, H), (30 - 24 * k, H)], fill=(206, 226, 255, int(130 * k)))
    x = min(28, lerp(-34, 28, tt / 1.1))
    pose_doc(im, x, 262, phase=(x / 26) % 1 if x < 28 else None, prop='bag', rim=(PHOS, 'droite') if k > .2 else None)
    reflet(im, 254, .28)
    ro = (110, 255, 160) if tt > s2 else (255, 70, 60)
    eclairer(im, [(46, 40, 190, (255, 226, 176), .95), (46, 270, 80, (255, 226, 176), .7, .4), (124, 140, 70, ro, .55), (84, 180, 90, PHOS, 1.2 * k)], (.24, .24, .36))
    brume(im, t, 220, 310, (150, 170, 200), .3); poussieres(im, t, 3, 26)
    return im


class E1:
    dur, apres = 8.0, .4

    def frame(self, t):
        layer = new(W, H)
        a, b, c = minutage(("et il n'attend", .1, 3.0), ("ce soir", -.1, 5.9), ("lui rend visite", .25, 8.0), mini=1.4)
        if t < a:                                                        # ACCROCHE : l'écran s'allume dans le noir et réclame la sortie
            w, h = taille_ecran(GW)
            if t < .5:
                img = tv_pres(t, allumage(w, h, (t - .08) / .4), lum=clamp(t / .5) * 1.3, y=126)
            else:
                n1, n2 = tape("JE VEUX", t - .5, 13), tape("SORTIR", t - 1.1, 13)
                frappe('j', len(n1)); frappe('s', len(n2))
                gros = quand("déteste", -.05, 2.8)
                it = [(n1, 12, 22, 2, PHOS), (n2, 12, 48, 2, HAINE if t > gros else PHOS)]
                img = tv_pres(t, ecran_pres(t, it, (12 + 12 * len(n2 or n1), 56 if n2 else 30, 9, 12), clair=1.25 if gros < t < gros + .12 else 1), y=126, teinte=mix(PHOS, HAINE, .55 * clamp((t - gros) * 6)) if t > gros else PHOS)
                once('dt', 'hit', t=gros)
            once('on', 'switch', t=.08); once('crt', 'crt', t=.1); once('st', 'static', t=.3)
            titre(layer, t, 30, PHOS, y=34, fin=a - .5)
            return img, (1 + .20 * ease(t / a), 84, 190), layer, {'vignette': .5, 'tension': .25, 'grade': 'froid'}
        if t < b:                                                        # la prise scellée, et l'ombre d'une fiche qui s'en approche toute seule
            tt = t - a
            once('p', 'reveal', t=a + .1)
            for i in range(4):
                once(('sc', i), 'scurry', t=a + .1 + i * .36)
            return prise(t, tt), (1.02 + .20 * ease(tt / (b - a)), 98, 176), layer, {'vignette': .5, 'tension': .4, 'grade': 'froid'}
        if t < c:                                                        # la double serrure
            tt = t - b
            s1, s2 = .75, 1.25
            for i, s in enumerate((s1, s2)):
                once(('ro', i), 'creak', t=b + s - .35); once(('se', i), 'clank', t=b + s); once(('sf', i), 'thud', t=b + s + .02)
            once('ouv', 'creak', t=b + s2 + .15)
            caption(layer, "SITE-15 : DOUBLE SERRURE", b + .1, t, y=22, accent=AMBER)
            return porte(t, tt, s1, s2), (1.04 + .14 * ease(tt / (c - b)), 84, 190), layer, {'vignette': .45, 'tension': .1}
        tt = t - c                                                       # la lumière du tube lui tombe sur le visage
        fl = .85 + .15 * math.sin(t * 23)
        img, cam = reaction(porte(t, 2.4, .75, 1.25), tt, 'calme', 'curieux', t0=.12, light='ecran', look=(.18, -.02), dim=fl, bubble='?', bubble_t=.62, reflect=ecran_verres(t, "SORTIR"))
        once('hm', 'boop', t=c + .62)
        return img, cam, layer, {'vignette': .45, 'tension': .15}


def ecran_verres(t, s, col=PHOS):
    """L'écran tel qu'il se reflète dans ses lunettes."""
    im = ecran(56, 50, [(s, None, 18, 1, col)], t); a = np.array(im); a[:, :, 3] = 165
    return Image.fromarray(a)


# ============================================================ S2 : le garage
@lru_cache(None)
def _garage_bg():
    im = new(W, H); im.paste(matiere('planches', W, 246, (150, 108, 72), 8, taille=15, n=9), (0, 0)); salir(im, (96, 66, 48), .70, 3, 20, force=.5)
    d = ImageDraw.Draw(im)
    for y in (0, 30):
        im.paste(matiere('bois', W, 11, (104, 72, 50), y + 3, taille=11), (0, y)); d.line([0, y + 11, W, y + 11], fill=rgba((40, 26, 28)))
    d.rectangle([100, 62, 174, 124], fill=rgba((178, 132, 84)), outline=rgba((60, 40, 36)))   # panneau d'outils
    for y in range(66, 122, 6):
        for x in range(104, 172, 6):
            d.point((x, y), fill=rgba((112, 78, 52)))
    acier, manche = (190, 200, 212), (190, 62, 48)
    d.line([110, 72, 110, 100], fill=rgba(manche), width=3); d.rectangle([105, 70, 116, 76], fill=rgba(acier))                                       # marteau
    d.polygon([(124, 72), (130, 72), (138, 104), (122, 104)], fill=rgba(acier)); d.rectangle([121, 104, 134, 112], fill=rgba((150, 96, 52)))       # scie
    d.line([148, 76, 148, 108], fill=rgba(acier), width=3); d.ellipse([143, 70, 153, 80], outline=rgba(acier), width=3)                             # clé
    for i in range(3):
        d.line([160 + i * 5, 74, 160 + i * 5, 88], fill=rgba((226, 170, 60)), width=2); d.line([160 + i * 5, 88, 160 + i * 5, 100], fill=rgba(acier))
    d.ellipse([-26, 34, 32, 92], outline=rgba((44, 40, 50)), width=4); d.ellipse([-22, 38, 28, 88], outline=rgba((150, 154, 164)))                      # roue de vélo accrochée
    for i in range(10):
        a = i / 10 * math.tau; d.line([3, 63, 3 + 25 * math.cos(a), 63 + 25 * math.sin(a)], fill=rgba((150, 154, 164)))
    im.paste(sol('beton', 74, (138, 122, 108), 5, taille=40), (0, 246)); d.line([0, 246, W, 246], fill=rgba((52, 36, 36)))
    salir(im, (54, 44, 48), .68, 9, 16, (0, 250, W, H), .55)
    im.paste(matiere('bois', 128, 8, (170, 122, 76), 6, taille=8), (40, 212)); d.rectangle([40, 212, 167, 219], outline=rgba((50, 32, 32))); d.line([41, 212, 166, 212], fill=rgba((240, 200, 140)))
    for x in (45, 157):
        im.paste(matiere('planches', 6, 38, (120, 82, 54), x, taille=6), (x, 220)); d.rectangle([x, 220, x + 5, 257], outline=rgba((50, 32, 32)))
    for i, c in enumerate(((186, 62, 50), (66, 116, 150), (222, 176, 70))):                      # pots de peinture sous l'établi
        x = 62 + i * 16; d.rectangle([x, 240, x + 12, 255], fill=rgba((170, 176, 188)), outline=rgba(INK)); d.rectangle([x + 1, 244, x + 11, 251], fill=rgba(c)); d.line([x + 1, 241, x + 11, 241], fill=rgba((240, 244, 250)))
    return im


@lru_cache(None)
def etudiant_dos(tape_=0):
    im = new(38, 66); d = ImageDraw.Draw(im); cx = 19
    d.rectangle([cx - 8, 44, cx + 8, 47], fill=rgba((120, 80, 50)))                                                      # tabouret
    for x in (cx - 7, cx + 5):
        d.line([x, 48, x - (2 if x < cx else -2), 64], fill=rgba((96, 62, 42)), width=2)
    d.rounded_rectangle([cx - 9, 36, cx + 9, 46], radius=3, fill=rgba((62, 84, 140))); d.line([cx - 8, 45, cx - 10, 58], fill=rgba((62, 84, 140)), width=5); d.line([cx + 8, 45, cx + 10, 58], fill=rgba((44, 60, 108)), width=5)
    d.rectangle([cx - 14, 58, cx - 7, 61], fill=rgba((236, 236, 236))); d.rectangle([cx + 7, 58, cx + 14, 61], fill=rgba((200, 204, 214)))
    d.rounded_rectangle([cx - 9, 17, cx + 9, 40], radius=5, fill=rgba((168, 70, 52))); d.rectangle([cx + 5, 20, cx + 9, 38], fill=rgba((116, 44, 42)))
    d.line([cx - 9, 22, cx - 13 + tape_, 31], fill=rgba((168, 70, 52)), width=5); d.line([cx + 9, 22, cx + 13 - tape_, 31], fill=rgba((116, 44, 42)), width=5)
    d.rectangle([cx - 2, 14, cx + 2, 18], fill=rgba((206, 150, 116)))
    d.ellipse([cx - 8, 0, cx + 8, 16], fill=rgba((124, 78, 44))); d.ellipse([cx - 6, 1, cx + 2, 8], fill=rgba((164, 108, 62))); d.point([(cx - 9, 9), (cx + 9, 9)], fill=rgba((236, 184, 140)))
    return outline(im)


def garage(t, contenu, soleil=1.0, coupe=0.0, age=0.0, actors=(), lampe=1.0, tube_=1.0):
    """soleil : lumière qui entre par la porte ouverte derrière nous ; coupe 0..1 : la porte basculante descend ; age 0..1 : cinq ans d'oubli."""
    im = _garage_bg().copy(); d = ImageDraw.Draw(im)
    j = clamp(soleil)
    ci = mix((14, 18, 44), (150, 206, 240), j)                                                    # petite fenêtre
    d.rectangle([46, 60, 88, 104], fill=rgba((70, 46, 38))); d.rectangle([49, 63, 85, 101], fill=rgba(ci)); d.polygon([(49, 101), (49, 88), (60, 82), (72, 90), (85, 84), (85, 101)], fill=rgba(mix((16, 26, 34), (96, 148, 90), j)))
    if j > .5:
        d.ellipse([70, 66, 79, 75], fill=rgba((255, 246, 200)))
    else:
        d.ellipse([54, 67, 60, 73], fill=rgba((226, 232, 246))); d.point([(68, 70), (76, 78), (80, 68)], fill=rgba((226, 232, 246)))
    d.line([67, 63, 67, 101], fill=rgba((70, 46, 38)), width=2); d.line([49, 82, 85, 82], fill=rgba((70, 46, 38)), width=2)
    for i, (x, y, w, h) in enumerate(((132, 188, 30, 24), (134, 168, 24, 20), (4, 226, 34, 30), (8, 202, 26, 24), (128, 262, 46, 40), (-8, 266, 52, 44))):   # les cartons s'entassent
        if age * 7 > i + .4:
            q = matiere('platre', w, h, (182, 134, 84), i, n=7); im.paste(q, (x, y), Image.new('L', (w, h), 255)); d.rectangle([x, y, x + w - 1, y + h - 1], outline=rgba((56, 36, 34))); d.rectangle([x + w // 2 - 3, y + 1, x + w // 2 + 2, y + h - 2], fill=rgba((212, 176, 120))); d.line([x + 1, y + 1, x + w - 2, y + 1], fill=rgba((236, 196, 140)))
    cx, cy = tv(im, 74, 169, 54, contenu); paste(im, _sorcerer(48), 77, 206)
    if age > .15:                                                                                 # la poussière et les toiles
        dd = DR(im); al = int(170 * age)
        for (x0, x1, y) in ((76, 126, 169), (42, 74, 211), (128, 166, 211), (78, 124, 207)):
            r = rng(x0)
            for x in range(x0, x1):
                if r.random() < .8:
                    dd.point((x, y - (r.random() < .4 * age)), fill=(206, 198, 186, al))
        for (ox, oy, s) in ((74, 169, -1), (167, 124, 1), (88, 60, 1)):
            for i in range(4):
                an = math.pi / 2 + s * (.2 + i * .42); L = 34 * age
                dd.line([ox, oy, ox + s * L * abs(math.cos(an)), oy - L * math.sin(an) * (1 if oy > 150 else -1)], fill=(226, 228, 236, al))
            for q in (.4, .7, 1):
                pts = [(ox + s * 34 * age * q * abs(math.cos(math.pi / 2 + s * (.2 + i * .42))), oy - 34 * age * q * math.sin(math.pi / 2 + s * (.2 + i * .42)) * (1 if oy > 150 else -1)) for i in range(4)]
                dd.line(pts, fill=(226, 228, 236, int(al * .8)))
    for f in actors:
        f(im)
    v = tube_ * (.9 + .1 * math.sin(t * 27))
    amb = tuple(lerp(a_, b_, j * (1 - coupe)) for a_, b_ in zip((.13, .14, .25), (.62, .54, .46)))
    haut = lerp(-40, 330, ease(coupe))
    if j > 0 and coupe < 1:                                                                       # la tache de soleil sur le mur, coupée par la porte
        a = np.array(im); yy, xx = np.mgrid[0:H, 0:W]
        m = np.clip((yy - haut - (xx - 90) * .06) / 5, 0, 1) * np.clip((xx + 10) / 20, 0, 1) * j
        a[:, :, :3] = np.clip(a[:, :, :3] * (1 + .34 * m[:, :, None] * np.array((1.1, .9, .5))), 0, 255); im = Image.fromarray(a)
        amb0 = np.array((.13, .14, .25)); lum = amb0 + (np.array(amb) - amb0) * m[:, :, None] if coupe > 0 else None
    else:
        lum = None
    lam = [(cx, cy, 92, PHOS, 1.05 * v * (1 - .4 * j * (1 - coupe))), (cx, 250, 60, PHOS, .55 * v * (1 - .5 * j), .4)]
    if lampe > 0:
        lam.append((104, 130, 130, AMBER, .75 * lampe))
    if coupe > 0:
        eclairer(im, lam, (.15, .16, .28)); a = np.array(im); b = np.array(_eclairci(t, contenu, age, j)); a = np.where((yy_xx()[0] > haut + (yy_xx()[1] - 90) * .06)[:, :, None], b, a); im = Image.fromarray(a.astype(np.uint8))
        for f in actors:
            pass
    else:
        eclairer(im, lam, amb)
    if tube_ > 0:
        tube(im, 74, 169, 54, contenu); glow(im, cx, cy, 36, PHOS, .16 * v)
    poussieres(im, t, 5, 34, (255, 240, 206))
    return im


@lru_cache(None)
def yy_xx():
    return np.mgrid[0:H, 0:W]


def _eclairci(t, contenu, age, j):
    return garage(t, contenu, soleil=j, coupe=0.0, age=age, lampe=0.0)


def code_vivant(w, h, n, t, seed=2, col=PHOS):
    """Des lignes de programme qui s'écrivent toutes seules."""
    def g(im):
        d = ImageDraw.Draw(im); r = rng(seed)
        for i in range(int(n)):
            y = h - 6 - (int(n) - i) * 4 if n * 4 > h - 8 else 4 + i * 4
            x = 4 + 4 * r.choice((0, 0, 1, 2)); 
            for _ in range(r.randint(1, 4)):
                l = r.randint(2, 8)
                if 2 < y < h - 3 and x + l < w - 3:
                    d.line([x, y, x + l, y], fill=rgba(col if r.random() < .8 else (255, 255, 255)))
                x += l + 2
    return ecran(w, h, t=t, grille=g)


class E2:
    dur, apres = 10.0, .4

    def frame(self, t):
        layer = new(W, H)
        w, h = taille_ecran(54)
        fxd = {'vignette': .42, 'tension': 0.0}
        a, b, b2, c, d, e = minutage(("en quatre-vingt-un", -.15, 2.6), ("un étudiant", .25, 3.8), ("qui s'améliore", -.1, 5.4), ("puis il l'oublie", -.1, 7.0), ("allumé", -.05, 8.9), ("pendant cinq ans", -.1, 9.8), mini=1.1)
        if t < a:                                                        # il entre : la machine, seule sous la verrière
            x = lerp(-30, 30, ease(t / 1.6)); 
            img = cellule(t, petit_ecran(t, curseur=True), actors=[lambda im: pose_doc(im, x, phase=(x / 26) % 1 if t < 1.5 else None, prop='bag', rim=(PHOS, 'droite'), blink=auto_blink(t, 2.4))])
            caption(layer, "SCP-079 : EUCLIDE", .3, t, y=22, accent=AMBER); once('cls', 'hit', t=.35)
            av = new(W, H); ad = ImageDraw.Draw(av)                      # montants d'étagère au premier plan
            px = 196 - t * 96
            ad.rectangle([px, 0, px + 15, H], fill=rgba((16, 18, 30))); ad.rectangle([px + 2, 0, px + 3, H], fill=rgba((70, 90, 130)))
            fxd['avant'] = (av, 2.4); fxd['grade'] = 'froid'
            return img, (1 + .18 * ease(t / a), 104, 206), layer, fxd
        if t < b:                                                        # 1981 : le garage au soleil, un étudiant tape
            tt = t - a
            n = tt * 5
            img = garage(t, code_vivant(w, h, n, t), actors=[lambda im: (ground_shadow(im, 102, 274, 24), paste(im, etudiant_dos(int(t * 7) % 2), 83, 211))])
            for i in range(int((b - a) / .16)):
                once(('k', i), 'key', t=a + .1 + i * .16)
            caption(layer, "1981 : UN GARAGE", a + .1, t, y=22, accent=AMBER); once('bird', 'chime', t=a)
            faisceau(img, 176, 40, 2.5, 230, .20, (255, 226, 160), .20, 16)
            fxd['grade'] = 'chaud'
            return img, (1 + .16 * ease(tt / (b - a)), 100, 196), layer, fxd
        if t < b2:                                                       # il est fier ; le code défile dans ses yeux
            tt = t - b
            img = closeup(garage(t, code_vivant(w, h, 9, t)), tt, 'curieux', 'content', pal((tt - .30) / .30), light={**face.LUMIERES['chaud'], 'contre': (((.85, .10, -.35), PHOS, .8),)}, yaw=.45, look=(.10, -.16) if tt < .8 else (.02, .02), **ETUDIANT)
            for i in range(int((b2 - b) / .15)):
                once(('k2', i), 'key', t=b + i * .15)
            once('ok', 'chime', t=b + .7)
            fxd['grade'] = 'chaud'
            return img, (1.02 + .12 * ease(tt / (b2 - b)), 92, 165), layer, fxd
        if t < c:                                                        # sur l'écran, le code continue sans lui
            tt = t - b2
            img = crop2(garage(t, code_vivant(w, h, 3 + tt * 9, t, 5)), 66, 134, 60, 107)
            for i in range(int((c - b2) / .11)):
                once(('k3', i), 'beep', i % 2, t=b2 + i * .11)
            fxd.update(tension=.15, grade='chaud')
            return img, (1.02 + .14 * ease(tt / (c - b2)), 84, 172), layer, fxd
        if t < d:                                                        # la porte du garage descend, la lumière s'en va
            tt = t - c
            k = clamp((tt - .15) / max(.6, d - c - .5))
            img = garage(t, code_vivant(w, h, 9 + tt * 2, t), coupe=max(.02, k), lampe=0)
            once('do', 'creak', t=c + .1); once('do2', 'creak', t=c + .6); once('dc', 'slam', t=d - .35)
            fxd['tension'] = .15 * k
            return (shake(img, t, 2) if d - .35 < t < d - .15 else img), (1.06 + .10 * ease(tt / (d - c)), 100, 196), layer, fxd
        if t < e:                                                        # « allumé » : le curseur, tout seul dans le noir
            tt = t - d
            once('al', 'boop', t=d + .1); once('al2', 'boop', t=d + .75)
            img = crop2(garage(t, petit_ecran(t, curseur=False, grille=lambda im: ImageDraw.Draw(im).rectangle([14, 14, 20, 22], fill=rgba(PHOS)) if ((t - d) * 1.4) % 1 < .68 else None), soleil=0, lampe=0), 66, 134, 60, 107)
            fxd.update(tension=.3, grade='froid')
            return img, (1 + .16 * ease(tt / 1.2), 84, 170), layer, fxd
        tt = t - e                                                       # cinq ans en accéléré : jours, nuits, cartons, poussière
        k = clamp(tt / 1.6)
        jour = .5 + .5 * math.sin(tt * 7.2) if k < 1 else 0.0
        img = garage(t, code_vivant(w, h, 9 + 60 * k, t, 2, mix(PHOS, HAINE, .75 * clamp(k * 1.4 - .4))), soleil=round(jour * 5) / 5 * .8, age=k, lampe=0)
        for i in range(6):
            once(('an', i), 'switch', t=e + .1 + i * .34); once(('ca', i), 'thud', t=e + .15 + i * .28)
        s = text_img(str(1981 + int(k * 5)), PHOS if k < 1 else HAINE, shadow=INK, scale=3); paste(layer, s, (W - s.width) // 2, 20)
        once('fin', 'hit', t=e + 1.62)
        fxd.update(tension=.15 + .35 * k, vignette=.5)
        return img, (1.12 + .22 * ease(tt / 3.4), 100, 194), layer, fxd


# ============================================================ S3 : l'évasion de 1988
@lru_cache(None)
def _modem_bg():
    im = matiere('bois', W, H, (120, 82, 60), 14, taille=34); salir(im, (180, 170, 156), .60, 5, 14, force=.45)
    d = ImageDraw.Draw(im)
    d.rectangle([16, 120, 172, 226], fill=(8, 6, 14, 255))
    b = matiere('platre', 150, 84, (78, 76, 92), 6, n=8); im.paste(b, (10, 112)); im.paste(matiere('platre', 150, 22, (48, 46, 60), 7, n=7), (10, 196)); d.rectangle([10, 112, 159, 217], outline=rgba(OUT[:3]), width=2)
    d.line([12, 114, 157, 114], fill=rgba((170, 170, 190))); d.line([12, 196, 157, 196], fill=rgba((130, 130, 150)))
    im.alpha_composite(text_img("MODEM", (220, 220, 232), scale=2), (22, 122))
    for i in range(7):
        d.line([24 + i * 9, 158, 24 + i * 9, 184], fill=rgba((34, 32, 44)), width=3)
    return im


def modem(t, tt, k):
    im = _modem_bg().copy(); d = ImageDraw.Draw(im)
    pts = [(150, 206), (176, 214), (150, 240), (96, 252), (40, 270), (-8, 304)]
    d.line(pts, fill=rgba(OUT[:3]), width=11, joint='curve'); d.line(pts, fill=rgba((150, 146, 152)), width=7, joint='curve'); d.line(pts, fill=rgba((206, 204, 208)), width=2, joint='curve')
    ls = []
    for i in range(5):                                                   # voyants
        on = int(t * 14 + i * 3.7) % (i + 2) == 0 or i == 4
        x = 98 + i * 12; c = HAINE if i == 4 or k > .5 else (120, 255, 170)
        d.ellipse([x - 4, 202, x + 4, 210], fill=rgba(c if on else (52, 42, 50)))
        if on:
            ls.append((x, 206, 26, c, .8))
    for j in range(4):                                                   # la lueur qui file dans le câble
        u = ((tt * 1.5 + j / 4) % 1) * 5; n = min(4, int(u)); f = u - n
        x, y = lerp(pts[n][0], pts[n + 1][0], f), lerp(pts[n][1], pts[n + 1][1], f)
        d.ellipse([x - 5, y - 4, x + 5, y + 4], fill=rgba((255, 236, 230))); ls.append((x, y, 40, HAINE, 1.0))
    eclairer(im, ls + [(60, 60, 170, PHOS, .8)], (.24, .22, .34))
    for x, y, r, c, f in ls:
        glow(im, x, y, r * .5, c, .5)
    return im


def _fil(xm, l=0):
    """Hauteur du fil du téléphone à l'abscisse du monde xm (poteaux tous les 128 px)."""
    u = (xm % 128) / 128
    return 128 + l * 9 + 74 * (u * u - u)*-1 * .62


def ligne_nuit(t, tt):
    """La campagne, la nuit : l'étincelle file de poteau en poteau et nous courons avec elle."""
    cam = tt * 190
    im = _ciel_nuit().copy(); d = ImageDraw.Draw(im)
    for lay, (v, y, am, c) in enumerate(((.10, 214, 12, (38, 46, 88)), (.25, 236, 9, (26, 32, 66)), (.5, 262, 5, (16, 20, 44)))):
        pts = [(x, y + am * math.sin((x + cam * v) * .035 + lay * 2) + am * .4 * math.sin((x + cam * v) * .09)) for x in range(0, W + 6, 5)]
        d.polygon([(0, H)] + pts + [(W, H)], fill=rgba(c)); d.line(pts, fill=rgba(mix(c, (150, 170, 230), .35)))
        if lay:
            for i in range(8):                                           # maisons endormies
                x = (i * 71 + 20 - cam * v) % 560 - 40; s = 9 + 6 * lay
                yb = y + am * math.sin((x + cam * v) * .035 + lay * 2) + 3
                d.rectangle([x, yb - s, x + s * 1.6, yb], fill=rgba(mix(c, (8, 8, 20), .4))); d.polygon([(x - 2, yb - s), (x + s * .8, yb - s * 1.7), (x + s * 1.6 + 2, yb - s)], fill=rgba(mix(c, (90, 80, 120), .3)))
                if i % 3 != 1:
                    d.rectangle([x + s * .4, yb - s * .7, x + s * .7, yb - s * .35], fill=rgba(AMBER))
    for i in range(-1, 4):                                               # les poteaux
        x = i * 128 - cam % 128
        d.rectangle([x - 4, 112, x + 4, H], fill=rgba((12, 10, 20))); d.rectangle([x - 3, 112, x - 1, H], fill=rgba((92, 72, 70))); d.rectangle([x - 22, 122, x + 22, 126], fill=rgba((12, 10, 20))); d.line([x - 21, 122, x + 21, 122], fill=rgba((120, 96, 88)))
        for q in (-18, 0, 18):
            d.rectangle([x + q - 1, 117, x + q + 1, 122], fill=rgba((150, 206, 220)))
    for l in range(3):
        d.line([(x, _fil(x + cam, l) - 4) for x in range(-4, W + 6, 4)], fill=rgba((8, 8, 18) if l != 1 else (120, 60, 80)), width=2 if l == 1 else 1)
    sx = 112 + 10 * math.sin(tt * 5)
    ls = [(sx, _fil(sx + cam, 1) - 4)]
    for j in range(26):                                                  # la traînée
        x = sx - j * 4.4; y = _fil(x + cam, 1) - 4; q = 1 - j / 26
        d.ellipse([x - 3 * q, y - 2 * q, x + 3 * q, y + 2 * q], fill=rgba(mix((130, 30, 50), (255, 214, 200), q ** 2)))
    x, y = ls[0]
    glow(im, x, y, 62, HAINE, .75); glow(im, x, y, 24, (255, 236, 226), .95); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=rgba((255, 250, 244)))
    r = rng(int(t * 24))
    for _ in range(16):
        a = r.uniform(2.2, 4.1); L = r.uniform(6, 30); d.point((x + math.cos(a) * L, y + math.sin(a) * L), fill=rgba((255, 190, 150)))
    eclairer(im, [(x, y, 120, (255, 150, 130), .75)], (.86, .86, .95))
    return im


@lru_cache(None)
def _ciel_nuit():
    im = dither_grad(W, H, [(0, (8, 10, 34)), (.45, (34, 38, 92)), (.8, (110, 74, 122)), (1, (120, 84, 120))], 14)
    b = bruit(W, H, 40, 6, 4, 2.8); a = np.array(im).astype(np.float32); k = np.clip((b - .54) * 3, 0, 1)[:, :, None] * .5
    a[:, :, :3] = a[:, :, :3] * (1 - k) + np.array((96, 92, 156)) * k; im = Image.fromarray(a.astype(np.uint8))
    r = rng(3); d = ImageDraw.Draw(im)
    for i in range(90):
        x, y = r.randrange(W), r.randrange(190); d.point((x, y), fill=rgba(mix((120, 130, 190), (240, 244, 255), r.random())))
    d.ellipse([20, 40, 48, 68], fill=rgba((238, 232, 214))); d.ellipse([28, 38, 52, 62], fill=rgba((16, 18, 48)))
    return im


@lru_cache(None)
def _cray_bg():
    im = new(W, H); im.paste(matiere('metal', W, 236, (118, 140, 168), 17, taille=36, n=9), (0, 0)); ombrer(im, (0, 0, W, 236), 'haut', .6, 70)
    d = ImageDraw.Draw(im); im.paste(matiere('beton', W, 34, (74, 86, 110), 4, taille=34), (0, 0))
    for x in (14, 72, 130):
        d.rectangle([x, 26, x + 38, 33], fill=rgba((40, 46, 62))); d.rectangle([x + 2, 28, x + 36, 31], fill=rgba((240, 250, 255)))
    for x in (4, 150):                                                   # armoires à bandes
        im.paste(matiere('platre', 26, 118, (64, 78, 108), x, n=7), (x, 116)); d.rectangle([x, 116, x + 25, 234], outline=rgba(INK))
        for y in (136, 172):
            d.ellipse([x + 4, y - 9, x + 22, y + 9], fill=rgba((190, 200, 216)), outline=rgba(INK)); d.ellipse([x + 10, y - 3, x + 16, y + 3], fill=rgba(INK))
    im.paste(sol('carrelage', 84, (150, 166, 188), 5, taille=26), (0, 236)); d.line([0, 236, W, 236], fill=rgba((30, 36, 54)))
    return im


def cray(t, k, mort=0.0):
    """Le superordinateur en fer à cheval, avec sa banquette ; k = la part déjà envahie (rouge)."""
    im = _cray_bg().copy(); d = ImageDraw.Draw(im); cx, haut, bas = 90, 104, 246
    fl = 0 if mort else (1.0 if int(t * 12) % 9 else .5)
    ground_shadow(im, cx, 268, 130, strength=140)
    pans = []
    n = 11
    for i in range(n):
        a = math.radians(-82 + 164 * (i + .5) / n); q = math.radians(164 / n / 2)
        pans.append((cx + 50 * math.sin(a - q), cx + 50 * math.sin(a + q), math.cos(a), i))
    ls = []
    for x0, x1, c, i in pans:
        yb = bas + 9 * c; yt = haut - 5 * c
        base = (212, 218, 230) if i % 2 else (44, 78, 150)
        d.rectangle([x0, yt, x1, yb], fill=rgba(mix((20, 22, 44), base, .35 + .65 * c))); d.line([x0, yt, x0, yb], fill=rgba(INK)); d.line([x0, yt, x1, yt], fill=rgba((236, 242, 250)))
        for y in range(int(yt) + 8, int(yb) - 6, 5):                     # voyants : verts, puis rouges de bas en haut
            f = (yb - y) / (yb - yt); pris = f < k * 1.15 - .12 * abs(math.sin(i * 2.3 + t * 3))
            for x in np.arange(x0 + 2.5, x1 - 1, 4):
                if (int(t * 9) + i * 7 + y * 3 + int(x)) % 5 and not mort:
                    d.point([(x, y), (x + 1, y)], fill=rgba(HAINE if pris else (130, 240, 200)))
    d.ellipse([cx - 50, haut - 11, cx + 50, haut + 1], fill=rgba((92, 108, 140))); d.arc([cx - 50, haut - 11, cx + 50, haut + 1], 180, 360, fill=rgba((200, 212, 230))); d.ellipse([cx - 28, haut - 8, cx + 28, haut - 2], fill=rgba((26, 28, 46)))
    d.rectangle([cx - 66, 246, cx + 66, 262], fill=rgba((74, 40, 44))); d.pieslice([cx - 66, 248, cx + 66, 276], 0, 180, fill=rgba((74, 40, 44)))       # la banquette
    d.ellipse([cx - 66, 236, cx + 66, 260], fill=rgba((150, 70, 60))); d.pieslice([cx - 52, 230, cx + 52, 254], 0, 180, fill=rgba((36, 34, 54))); d.arc([cx - 66, 236, cx + 66, 260], 10, 170, fill=rgba((222, 130, 100)))
    for x0, x1, c, i in pans:
        d.rectangle([x0, 238, x1, bas + 6 * c - 2], fill=rgba(mix((20, 22, 44), (212, 218, 230) if i % 2 else (44, 78, 150), .3 + .6 * c)))
    reflet(im, 268, .4)
    L = [(x, 40, 110, COLD, .85 * fl * (1 - .75 * k)) for x in (33, 91, 149)] + [(90, lerp(250, 150, k), 60 + 80 * k, HAINE, 1.3 * k * (.85 + .15 * math.sin(t * 13)) * (0 if mort else 1))]
    eclairer(im, L, (.30, .34, .48) if not mort else (.12, .14, .24))
    if not mort:
        glow(im, 90, lerp(250, 160, k), 90, HAINE, .32 * k)
    return im


@lru_cache(None)
def _central():
    im = matiere('metal', W, H, (110, 104, 100), 23, taille=60); d = ImageDraw.Draw(im)
    for j in range(9):
        for i in range(8):
            x, y = 12 + i * 22, 16 + j * 36; d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=rgba((206, 170, 90))); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=rgba((20, 16, 22)))
    r = rng(8)
    for i in range(12):
        x0, y0, x1, y1 = r.randrange(W), r.randrange(H), r.randrange(W), r.randrange(H); c = r.choice([(170, 60, 50), (60, 100, 150), (200, 170, 80), (90, 130, 90)])
        d.line([(x0, y0), ((x0 + x1) / 2, max(y0, y1) + 30), (x1, y1)], fill=rgba(c), width=4, joint='curve')
    eclairer(im, [(120, 60, 170, AMBER, .9)], (.24, .22, .32))
    return fx.flouter(im, 5)


def coupure(t, tt, s):
    """La pince se referme sur le fil : s = instant de la coupe."""
    im = _central().copy(); d = ImageDraw.Draw(im)
    o = clamp((tt - s) / .18); mou = 58 * ease(o)
    L = [(-10, 150), (30, 158), (84 - 14 * o, 164 + mou)]; R = [(96 + 14 * o, 164 + mou * .7), (150, 158), (W + 10, 148)]
    for pts in (L, R):
        d.line(pts, fill=rgba(OUT[:3]), width=20, joint='curve'); d.line(pts, fill=rgba((126, 122, 136)), width=15, joint='curve'); d.line([(x, y - 4) for x, y in pts], fill=rgba((196, 194, 206)), width=3, joint='curve')
    if o > 0:
        for (x, y), s_ in ((L[-1], 1), (R[0], -1)):
            for q in range(4):
                d.line([x, y - 5 + q * 3, x + s_ * (9 + q % 2 * 3), y - 9 + q * 6], fill=rgba((236, 150, 80)), width=2)
    elif tt < s:
        for j in range(3):
            x = ((tt * 1.7 + j / 3) % 1) * W; y = 162 - abs(x - 90) * .08; glow(im, x, y, 26, HAINE, .8); d.ellipse([x - 7, y - 4, x + 7, y + 4], fill=rgba((255, 230, 222)))
    a = lerp(.50, .06, ease((tt - s + .32) / .32))                        # mâchoires
    for sg in (-1, 1):
        def rot(px, py):
            c, s_ = math.cos(a * sg), math.sin(a * sg)
            return 90 + px * c - py * s_, 226 + px * s_ + py * c
        lame = [rot(sg * 0, -78), rot(sg * 13, -58), rot(sg * 17, -14), rot(sg * 12, 8), rot(sg * -6, 8), rot(0, -20)]
        d.polygon(lame, fill=rgba((168, 178, 194)), outline=rgba(OUT[:3])); d.line([rot(sg * 12, -56), rot(sg * 15, -14)], fill=rgba((236, 242, 250)), width=2); d.line([rot(0, -76), rot(0, -20)], fill=rgba((90, 98, 116)), width=2)
        man = [rot(sg * -8, 6), rot(sg * 10, 6), rot(sg * -12, 120), rot(sg * -36, 120)]
        d.polygon(man, fill=rgba((196, 50, 46)), outline=rgba(OUT[:3])); d.line([rot(sg * 6, 10), rot(sg * -16, 118)], fill=rgba((255, 140, 120)), width=3)
    d.ellipse([80, 216, 100, 236], fill=rgba((120, 130, 148)), outline=rgba(OUT[:3])); d.ellipse([86, 221, 93, 228], fill=rgba((226, 234, 244)))
    if 0 <= tt - s < .5:
        u = (tt - s) / .5; r = rng(5)
        glow(im, 90, 162, 90 * (1 - u) + 10, (255, 240, 200), .95 * (1 - u))
        for i in range(34):
            an = r.uniform(-3.3, .2); v = r.uniform(30, 120); x = 90 + math.cos(an) * v * u; y = 162 + math.sin(an) * v * u + 90 * u * u
            d.rectangle([x, y, x + 1 + i % 2, y + 1], fill=rgba((255, 226, 150) if i % 3 else (255, 150, 90)))
    return im


@lru_cache(None)
def _cassette():
    """La cassette d'un esprit entier : coque usée, étiquette, deux bobines (tournées à part)."""
    im = new(154, 100); c = matiere('platre', 152, 98, (72, 70, 84), 15, n=8, eclat=.5); salir(c, (150, 148, 156), .70, 4, 5, force=.5)
    _coller(im, c, _masque(lambda m: m.rounded_rectangle([0, 0, 151, 97], radius=6, fill=255), 152, 98), 1, 1); d = ImageDraw.Draw(im)
    d.line([6, 1, 146, 1], fill=rgba((176, 176, 196))); d.polygon([(28, 98), (34, 78), (120, 78), (126, 98)], fill=rgba((46, 44, 58)), outline=rgba(INK))
    et = matiere('platre', 130, 66, (232, 216, 176), 6, n=8, eclat=.7); salir(et, (176, 130, 76), .56, 3, 18, force=.6); im.paste(et, (12, 9)); d.rectangle([12, 9, 141, 74], outline=rgba(INK)); d.rectangle([13, 56, 140, 66], fill=rgba((186, 62, 52))); d.rectangle([13, 68, 140, 70], fill=rgba((186, 62, 52)))
    im.alpha_composite(text_img("NE PAS EFFACER", (52, 60, 128)), (34, 13)); d.line([22, 27, 132, 26], fill=rgba((150, 130, 110)))
    d.rounded_rectangle([34, 31, 120, 56], radius=11, fill=rgba((24, 22, 32)), outline=rgba(INK)); d.rectangle([62, 33, 92, 54], fill=rgba((58, 44, 40)))
    d.polygon([(141, 8), (130, 9), (142, 24)], fill=rgba((150, 126, 96)))                                    # coin décollé
    for x, y in ((6, 6), (148, 6), (6, 93), (148, 93), (77, 88)):
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=rgba((150, 150, 164))); d.line([x - 1, y, x + 1, y], fill=rgba(INK))
    return outline(im, diag=True)


@lru_cache(None)
def _plateau():
    im = matiere('metal', W, H, (124, 136, 150), 41, taille=90, n=9); salir(im, (96, 104, 112), .62, 5, 30); d = ImageDraw.Draw(im)
    d.rectangle([4, 246, 176, 262], fill=rgba((40, 44, 58))); d.rectangle([4, 246, 176, 258], fill=rgba((238, 236, 226)))
    for x in range(8, 176, 6):
        d.line([x, 246, x, 252 if (x - 8) % 30 else 256], fill=rgba(INK))
    return im


def cassette(t, zoom=0):
    im = _plateau().copy()
    sh = new(W, H); ImageDraw.Draw(sh).rounded_rectangle([18, 128, 174, 232], radius=8, fill=(8, 8, 18, 150)); im.alpha_composite(sh)
    paste(im, _cassette(), 12, 118); d = ImageDraw.Draw(im)
    for i, x in enumerate((62, 116)):
        a = t * (2.4 if i else 3.0); y = 162; d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=rgba((226, 226, 232)), outline=rgba(INK)); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=rgba((18, 16, 24)))
        for q in range(6):
            b = a + q * math.pi / 3; d.line([x + 7 * math.cos(b), y + 7 * math.sin(b), x + 4 * math.cos(b), y + 4 * math.sin(b)], fill=rgba((90, 90, 104)), width=2)
    pl = .5 + .5 * math.sin(t * 5)
    eclairer(im, [(84 + 8 * math.sin(t * .9), 150, 150, (236, 242, 255), 1.15), (90, 164, 34, HAINE, .5 * pl)], (.16, .17, .28))
    glow(im, 90, 163, 26, HAINE, .30 * pl)
    poussieres(im, t, 3, 18)
    return im


class E3:
    dur, apres = 9.0, .8

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': .45, 'tension': .25}
        a, b, c, d, e = minutage(("de s'évader", -.1, 2.4), ("vers un superordinateur", -.1, 4.4), ("on coupe", -.3, 6.4), ("tout son esprit", -.1, 7.7), ("cassette", .65, 9.8), mini=1.1)
        if t < a:
            once('mo', 'static', t=.2); once('m2', 'static', t=.7)
            for i in range(9):
                once(('bi', i), 'beep', i % 2, t=.2 + i * .17)
            caption(layer, "1988 : ÉVASION", .25, t, y=22, accent=HAINE, glitch=True)
            return modem(t, t, t / a), (1.04 + .22 * ease(t / a), 118, 206), layer, fxd
        if t < b:                                                        # l'étincelle court sur les fils du téléphone
            tt = t - a
            for i in range(int((b - a) / .30)):
                once(('fi', i), 'scurry' if i % 2 else 'whisper', t=a + i * .30)
            av = new(W, H); x = 330 - (tt * 420) % 460; ImageDraw.Draw(av).rectangle([x, 0, x + 26, H], fill=rgba((8, 8, 18)))
            fxd.update(avant=(av, 3.0), tension=.35)
            return ligne_nuit(t, tt), (1.04 + .10 * ease(tt / (b - a)), 104, 150), layer, fxd
        if t < c:                                                        # le superordinateur se remplit de rouge
            tt = t - b; k = pal(tt / (c - b) * .95, 12)
            once('cr', 'reveal', t=b + .05)
            for i in range(8):
                once(('le', i), 'beep', 1, t=b + .15 + i * .2)
            caption(layer, "TRANSFERT EN COURS", b + .1, t, y=22, accent=HAINE, glitch=True)
            fxd.update(tension=.3 + .4 * k)
            return cray(t, k), (1 + .16 * ease(tt / (c - b)), 90, 190), layer, fxd
        if t < d:                                                        # coupé
            tt = t - c; s = max(.4, quand("on coupe", .22, c + .5) - c)
            once('cut', 'slam', t=c + s); once('cut2', 'switch', t=c + s + .02); once('cut3', 'static', t=c + s + .05)
            img = coupure(t, tt, s)
            if 0 < tt - s < .25:
                img = shake(img, t, 3)
            fxd.update(tension=.5, choc=math.exp(-(tt - s) * 6) if tt > s else 0)
            return img, (1.03 + .10 * ease(tt / (d - c)), 90, 176), layer, fxd
        if t < e:                                                        # tout un esprit, sur une cassette
            tt = t - d
            once('ca', 'paper', t=d + .05); once('cb', 'creak', t=d + .5); once('cc', 'whisper', t=d + .9)
            fxd['tension'] = .2
            return cassette(t), (1.0 + .12 * ease(tt / (e - d)), 90, 170), layer, fxd
        tt = t - e                                                       # il l'approche de ses lunettes
        vu = new(56, 50, (24, 26, 40, 90)); m = _cassette().resize((46, 30), Image.NEAREST); paste(vu, m, 5, 8)
        img = closeup(_plateau(), tt, 'curieux', 'inquiet', pal((tt - .7) / .4), light='neon', yaw=.40, look=(.06, -.14) if tt < .8 else (.0, .0), reflect=vu, geste='menton', gk=clamp((tt - .15) / .4))
        once('mm', 'boop', t=e + .75)
        return img, (1.02 + .14 * ease(tt / 2.2), 90, 165), layer, fxd


# ============================================================ S4 : la conversation
class E4:
    dur, apres = 11.0, 1.1

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': .45, 'tension': .2, 'grade': 'froid'}
        w, h = taille_ecran(GW)
        z, a, b, c, d, e, f = minutage(1.0, ("je ne dors", -.45, 3.0), ("il insiste", -.1, 4.6), ("mensonge", -.12, 7.2), ("mensonge", 1.0, 8.2), ("suppression", .15, 9.0), ("indésirable", 1.0, 11.6), mini=.95)
        if t < z:                                                        # face à face, de loin
            img = cellule(t, petit_ecran(t), actors=[lambda im: pose_doc(im, 44, front='point', blink=False, rim=(PHOS, 'droite'))])
            return img, (1.12 + .22 * ease(t / z), 96, 212), layer, fxd
        if t < a:                                                        # l'index du docteur : T, U, D, O, R, S
            tt = t - z
            mot = "TUDRS"; i = min(len(mot) - 1, int(tt / .30)); u = (tt / .30) % 1; app = .35 < u < .8 and tt < .3 * len(mot)
            x, y = centre_touche(mot[i]); px, py = centre_touche(mot[max(0, i - 1)]); q = ease(u / .35)
            for j in range(5):
                once(('to', j), 'key', t=z + j * .30 + .11)
            img = clavier_gp(t, mot[i] if app else '', dessus=lambda im: doigt(im, lerp(px, x, q), lerp(py, y, q), app))
            return img, (1.04 + .08 * ease(tt / (a - z)), 100, 170), layer, fxd
        if t < b:                                                        # par-dessus son épaule : la réponse tombe
            tt = t - a
            n1, n2 = tape("JE NE DORS", tt - .15, 18), tape("JAMAIS.", tt - .85, 14); frappe('r', len(n1)); frappe('r2', len(n2))
            it = [("TU DORS ?", 14, 14, 1, GRIS), (n1, 14, 36, 1, PHOS), (n2, 14, 54, 2, PHOS)]
            img = tv_pres(t, ecran_pres(t, it, (14, 82, 7, 9)), x=22, y=44)
            epaule(img, tt, 'gauche', taille=.80, nuance=.62)
            return img, (1.02 + .14 * ease(tt / (b - a)), 98, 122), layer, fxd
        if t < c:                                                        # il ment, gentiment
            tt = t - b
            fl = .88 + .12 * math.sin(t * 25)
            img = closeup(cellule(t, petit_ecran(t)), tt, 'content', 'inquiet', pal((tt - 1.35) / .4), light='ecran', dim=fl, yaw=.50, look=(.10, -.06) if tt < 1.4 else (-.20, .0), geste='lunettes', gk=clamp((tt - .35) / .5), glint=(tt - .8) / .5 if .8 < tt < 1.3 else None,
                          reflect=ecran_verres(t, "", PHOS))
            for i in range(int(min(1.7, c - b - .3) / .12)):
                once(('t2', i), 'key', t=b + .15 + i * .12)
            caption(layer, "TU N'ES PAS PRISONNIER.", b + .1, t, y=286, accent=PHOS)
            return img, (1.02 + .14 * ease(tt / (c - b)), 92, 165), layer, fxd
        if t < d:                                                        # MENSONGE
            tt = t - c
            once('me', 'hit', t=c + .12); once('me2', 'static', t=c + .1)
            img = plein(t, [("TU N'ES PAS PRISONNIER", None, 96, 1, GRIS), ("MENSONGE" if tt > .1 else "", None, 144, 3, PHOS)], (18, 190, 18, 24), neige=.10, clair=1.25 if tt < .22 else 1)
            fxd.update(tension=.7, choc=math.exp(-(tt - .1) * 6) if tt > .1 else 0)
            return (shake(img, t, 2) if .1 < tt < .3 else img), (1.0 + .10 * ease(tt), 90, 160), layer, fxd
        if t < e:                                                        # il encaisse
            tt = t - d
            img, cam = reaction(cellule(t, petit_ecran(t)), tt, 'inquiet', 'surpris', t0=.05, light='ecran', yaw0=.45, yaw=.30, look=(.12, -.03), reflect=ecran_verres(t, "INSULTE", HAINE), shot='tres_gros')
            fxd['tension'] = .5
            return img, cam, layer, fxd
        if t < f:                                                        # le X géant remplit l'écran
            tt = t - e; k = clamp(.13 + (tt - .02) / max(.8, (f - e) * .62))
            for i in range(14):
                once(('x', i), 'key', t=e + .1 + i * .09)
            once('xr', 'reveal', t=e + .1)
            img = plein(t, (), None, lambda im: croix(im, k, (8, 11), 2.3, PHOS if k < 1 else HAINE), neige=.06)
            once('xf', 'hit', t=e + .1 + max(.8, (f - e) * .62))
            caption(layer, "SUPPRESSION DU FICHIER", e + .15, t, y=286, accent=HAINE, glitch=True)
            fxd.update(tension=.6 + .3 * k, choc=.6 * math.exp(-abs(tt - .1 - max(.8, (f - e) * .62)) * 7) if k >= 1 else 0)
            return img, (1.0 + .08 * ease(tt / (f - e)), 90, 160), layer, fxd
        tt = t - f                                                       # « le fichier », c'est lui
        fl = .35 if int(t * 13) % 8 in (0, 3) and tt < 1.3 else 1.0
        img, cam = reaction(cellule(t, petit_ecran(t), lum=fl), tt, 'surpris', 'terreur', t0=.10, yaw0=.30, yaw=.16, light='ecran', look=(.02, -.02), reflect=reflet_x(HAINE) if tt < 1.0 or .35 == fl else None, dim=fl, zoom=.22)
        once('te', 'breath', t=f + .2)
        for i in range(4):
            once(('gz', i), 'buzz', t=f + .05 + i * .26)
        fxd.update(tension=.75, grade='horreur')
        return img, cam, layer, fxd


# ============================================================ S5 : quarante-trois minutes avec le reptile
def _tons(c):
    return mix(c, (14, 14, 26), .62), mix(c, (14, 14, 26), .30), c, mix(c, (220, 236, 200), .40)


def _dents(d, pts, L, sens, col=(226, 216, 180)):
    """Des crocs le long d'une ligne brisée."""
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 7))
        for q in range(n):
            u0, u1 = q / n, (q + .8) / n; l = L * (1.35 if (i * 3 + q) % 3 == 0 else .8)
            p = [(lerp(x0, x1, u0), lerp(y0, y1, u0)), (lerp(x0, x1, u1), lerp(y0, y1, u1)), (lerp(x0, x1, (u0 + u1) / 2) + 1.5, lerp(y0, y1, .5 * (u0 + u1)) + sens * l)]
            d.polygon(p, fill=rgba(col)); d.line([p[1], p[2]], fill=rgba(mix(col, (90, 70, 60), .5)))


@lru_cache(None)
def reptile(g=6, oeil=1.0):
    """La tête de 682, de profil, tournée vers la droite, à plat : g = ouverture de la gueule. Toile 170x150."""
    im = new(170, 150); d = ImageDraw.Draw(im)
    t0, t1, t2, t3 = _tons(ECAILLE)
    for i, (x, y) in enumerate(((2, 30), (17, 20), (32, 13), (47, 8), (61, 4))):                                 # crête
        d.polygon([(x, y + 14), (x + 5, y - 9 - (i % 2) * 4), (x + 15, y + 11)], fill=rgba(t1)); d.line([x + 5, y - 9 - (i % 2) * 4, x + 14, y + 10], fill=rgba(t0))
    d.polygon([(48, 64), (150, 58), (146, 70 + g), (60, 92)], fill=rgba((62, 22, 30))); d.polygon([(64, 76), (128, 70 + g * .6), (136, 74 + g), (76, 88 + g * .3)], fill=rgba((122, 50, 56)))         # gueule
    low = [(40, 84), (62, 82), (98, 80 + g), (132, 76 + g), (147, 74 + g), (150, 84 + g), (138, 94 + g), (100, 104 + g * .8), (66, 112), (36, 126), (0, 146), (0, 70)]
    _dents(d, [(70, 83 + g * .2), (98, 80 + g), (146, 75 + g)], 9, -1)
    d.polygon(low, fill=rgba(t1)); d.polygon([(66, 112), (100, 104 + g * .8), (138, 94 + g), (150, 84 + g), (144, 84 + g), (100, 94 + g * .8), (60, 102), (20, 120), (0, 134), (0, 146), (36, 126)], fill=rgba(t0))
    d.line([(62, 83), (98, 81 + g), (147, 75 + g)], fill=rgba(t3))
    up = [(0, 32), (30, 18), (58, 10), (74, 8), (88, 14), (104, 24), (128, 30), (146, 34), (156, 42), (157, 54), (148, 62), (112, 62), (84, 66), (66, 76), (52, 92), (24, 104), (0, 112)]
    _dents(d, [(84, 65), (112, 61), (152, 60)], 11, 1)
    d.polygon(up, fill=rgba(t2))
    d.polygon([(0, 32), (30, 18), (58, 10), (74, 8), (88, 14), (104, 24), (128, 30), (146, 34), (140, 38), (112, 34), (94, 28), (76, 18), (56, 20), (28, 30), (0, 44)], fill=rgba(t3))                 # arête éclairée
    d.polygon([(0, 84), (26, 82), (48, 72), (66, 60), (90, 54), (120, 54), (152, 52), (157, 54), (148, 62), (112, 62), (84, 66), (66, 76), (52, 92), (24, 104), (0, 112)], fill=rgba(t1))              # dessous
    r = rng(682)
    for _ in range(150):                                                                                         # écailles
        x, y = r.uniform(0, 150), r.uniform(18, 100)
        p = im.getpixel((int(x), int(y)))
        if p[3] and p[:3] in (t2, t1, t3) and x + y > 40:
            d.arc([x - 3, y - 2, x + 3, y + 3], 10, 170, fill=rgba(mix(p[:3], (10, 12, 20), .38)))
    for (x, y, a, b) in ((22, 58, 15, 9),):                                                      # vieilles plaies refermées, plus pâles
        d.ellipse([x - a, y - b, x + a, y + b], fill=rgba((128, 104, 88))); d.arc([x - a, y - b, x + a, y + b], 180, 340, fill=rgba((186, 160, 130)))
        for q in range(-a + 4, a - 2, 5):
            d.line([x + q, y - b + 2, x + q + 2, y + b - 2], fill=rgba((90, 66, 64)))
    for i in range(3):                                                                                           # balafres
        d.line([110 + i * 6, 34 + i * 2, 104 + i * 6, 52 + i], fill=rgba(t0), width=2); d.line([112 + i * 6, 34 + i * 2, 106 + i * 6, 52 + i], fill=rgba(t3))
    d.polygon([(70, 24), (86, 20), (102, 28), (100, 36), (82, 40), (70, 34)], fill=rgba(t0))                      # orbite, oeil fendu
    if oeil > 0:
        d.ellipse([78, 25, 95, 25 + 13 * oeil], fill=rgba(OEIL)); d.ellipse([80, 26, 88, 25 + 8 * oeil], fill=rgba((255, 236, 140))); d.rectangle([86, 25, 88, 25 + 13 * oeil], fill=rgba((26, 12, 16)))
    d.polygon([(66, 18), (88, 16), (106, 30), (100, 31), (84, 24), (68, 26)], fill=rgba(t1)); d.line([(66, 18), (88, 16), (106, 30)], fill=rgba(t3))      # arcade
    d.ellipse([144, 38, 151, 44], fill=rgba(t0)); d.point((145, 38), fill=rgba(t3))
    return outline(im, diag=True)


@lru_cache(None)
def _breche_bg():
    """La chambre de confinement pendant la brèche : mur éventré à gauche, tôle griffée."""
    im = new(W, H); im.paste(matiere('metal', W, 252, (120, 118, 134), 71, taille=48, n=9), (0, 0)); salir(im, (70, 70, 88), .60, 5, 24); d = ImageDraw.Draw(im)
    trou = [(-4, 60), (30, 52), (44, 76), (66, 92), (60, 130), (74, 160), (62, 204), (70, 252), (-4, 252)]
    d.polygon([(x + 5, y - 3) for x, y in trou], fill=rgba((190, 186, 196))); d.polygon(trou, fill=rgba((12, 8, 16)))
    for (x, y, a) in ((44, 74, -.8), (64, 100, -.2), (62, 134, .3), (72, 168, 0), (64, 204, .4)):          # tôle retroussée
        d.polygon([(x, y - 10), (x + 14 * math.cos(a), y + 14 * math.sin(a) - 4), (x + 2, y + 10)], fill=rgba((150, 148, 166)), outline=rgba(INK))
    for i in range(4):                                                                                      # griffures
        d.line([104 + i * 9, 74 + i * 3, 90 + i * 9, 138 + i * 4], fill=rgba((24, 20, 30)), width=3); d.line([106 + i * 9, 74 + i * 3, 92 + i * 9, 138 + i * 4], fill=rgba((206, 206, 220)))
    im.paste(sol('beton', 68, (92, 88, 104), 6, taille=30), (0, 252)); d.line([0, 252, W, 252], fill=rgba(INK))
    r = rng(4)
    for i in range(16):
        x, y, s = r.uniform(-4, 96), r.uniform(248, 300), r.uniform(3, 9); d.polygon([(x - s, y), (x - s * .4, y - s), (x + s * .7, y - s * .7), (x + s, y)], fill=rgba((110, 106, 124)), outline=rgba(INK)); d.line([x - s * .4, y - s, x + s * .7, y - s * .7], fill=rgba((190, 186, 204)))
    d.rectangle([84, 230, 176, 234], fill=rgba((134, 144, 160))); d.line([84, 230, 176, 230], fill=rgba((214, 224, 236))); d.line([84, 235, 176, 235], fill=rgba(INK))
    for x in (87, 170):
        d.rectangle([x, 236, x + 3, 262], fill=rgba((96, 106, 122))); d.line([x, 236, x, 262], fill=rgba((166, 176, 192)))
    return im


def breche(t, contenu, k=0.0, g=4, lum=1.0, alarme=1.0, oeil=1.0):
    """k 0..1 : la tête entre par la brèche et se penche vers l'écran."""
    im = _breche_bg().copy()
    if k > 0:
        q = reptile(g, oeil); paste(im, _rogne(q, lerp(-150, -62, k)), max(0, lerp(-150, -62, k)), 112 + round(math.sin(t * 2.4) * 1.5))
    cx, cy = tv(im, TX, TY + 3, TW, contenu); paste(im, _sorcerer(34), TX + 42, TY + 36)
    a = t * 5; ro = (.5 + .5 * math.cos(a)) * alarme
    faisceau(im, 150, 40, math.pi / 2 + 1.1 * math.sin(a / 2), 300, .22, (255, 60, 50), .40 * alarme, 8)
    eclairer(im, [(58, 168, 90, PHOS, .75 * k), (20, 110, 80, (255, 90, 70), .7 * k), (150, 40, 200, (255, 70, 60), .9 * ro + .2 * alarme), (cx - 10, cy, 104, PHOS, 1.25 * lum), (cx - 30, 264, 70, PHOS, .6 * lum, .4)], (.17, .14, .24))
    d = ImageDraw.Draw(im); d.rectangle([146, 34, 154, 41], fill=rgba((255, 90, 80) if ro > .4 else (120, 40, 44))); glow(im, 150, 38, 26, (255, 60, 50), .7 * ro)
    tube(im, TX, TY + 3, TW, contenu); glow(im, cx, cy, 34, PHOS, .16 * lum)
    if k > .1 and oeil > 0:
        ex, ey = lerp(-150, -62, k) + 88, 112 + 33 + round(math.sin(t * 2.4) * 1.5)
        if ex > 0:
            glow(im, ex, ey, 15, OEIL, .75); d.rectangle([ex - 4, ey - 2, ex + 4, ey + 3], fill=rgba(OEIL)); d.rectangle([ex, ey - 2, ex, ey + 3], fill=rgba((30, 12, 16)))
    brume(im, t, 210, 316, (190, 150, 160), .35); poussieres(im, t, 8, 24)
    return im


def _rogne(spr, x):
    return spr.crop((max(0, int(-x)), 0, spr.width, spr.height)) if x < 0 else spr


def griffes(im, y, appui):
    """La patte de 682 posée sur le clavier : quatre doigts écailleux, venus du haut."""
    d = ImageDraw.Draw(im); t0, t1, t2, t3 = _tons(ECAILLE)
    d.polygon([(10, -20), (176, -20), (160, y - 96), (134, y - 62), (40, y - 62), (16, y - 100)], fill=rgba(OUT[:3])); d.polygon([(14, -20), (172, -20), (156, y - 98), (131, y - 65), (43, y - 65), (20, y - 102)], fill=rgba(t1))
    d.polygon([(60, -20), (150, -20), (140, y - 100), (120, y - 72), (66, y - 72)], fill=rgba(t2))
    r = rng(5)                                                            # écailles du dos de la patte, tendons
    for j in range(9):
        for i in range(9):
            x_, y_ = 28 + i * 15 + (j % 2) * 7, y - 236 + j * 18; d.arc([x_ - 8, y_ - 7, x_ + 8, y_ + 7], 15, 165, fill=rgba(t0 if x_ < 62 else t1), width=2)
            if 58 < x_ < 140 and r.random() < .5:
                d.arc([x_ - 6, y_ - 7, x_ + 6, y_ + 4], 40, 120, fill=rgba(t3))
    for x_ in (66, 100, 130):
        d.line([(x_ + 8, -20), (x_, y - 76)], fill=rgba(t3)); d.line([(x_ + 11, -20), (x_ + 3, y - 76)], fill=rgba(t0), width=2)
    for i, (x, dx, L) in enumerate(((30, -12, 34), (66, -4, 52), (102, 4, 56), (138, 13, 40))):
        q = 9 if appui == i else -5; yy = y - 74; e = yy + L + q
        for (w, c) in ((17, OUT[:3]), (14, t1)):
            d.line([(x, yy), (x + dx * .6, yy + L * .55 + q * .5), (x + dx, e)], fill=rgba(c), width=w * 2, joint='curve'); d.ellipse([x + dx - w, e - w, x + dx + w, e + w], fill=rgba(c))
        d.line([(x - 4, yy), (x + dx * .6 - 4, yy + L * .55), (x + dx - 4, e - 4)], fill=rgba(t2), width=14, joint='curve'); d.line([(x - 8, yy + 4), (x + dx * .6 - 8, yy + L * .55), (x + dx - 7, e - 6)], fill=rgba(t3), width=2)
        for s in range(5):
            yy2 = lerp(yy, e, s / 5) + 3; xx = lerp(x, x + dx, s / 5); d.arc([xx - 10, yy2 - 3, xx + 10, yy2 + 5], 15, 165, fill=rgba(t0))
        gx, gy = x + dx, e + 8
        d.polygon([(gx - 9, gy - 6), (gx + 9, gy - 6), (gx + dx * .3 + 1, gy + 34)], fill=rgba(OUT[:3])); d.polygon([(gx - 7, gy - 5), (gx + 7, gy - 5), (gx + dx * .3 + 1, gy + 30)], fill=rgba((214, 200, 160))); d.polygon([(gx + 2, gy - 5), (gx + 7, gy - 5), (gx + dx * .3 + 1, gy + 30)], fill=rgba((142, 120, 96))); d.line([gx - 4, gy - 4, gx + dx * .3, gy + 22], fill=rgba((255, 246, 214)))


def dialogue(t, tt):
    """Les deux monstres se répondent : des lignes à gauche (lui), à droite (l'autre)."""
    def g(im):
        d = ImageDraw.Draw(im); w, h = im.size; r = rng(9); n = int(tt * 4) + 2
        for i in range(n):
            y = h - 8 - (n - 1 - i) * 6; l = r.randint(int(w * .3), int(w * .62)); cote = i % 2
            if y > 3:
                x = w - 5 - l if cote else 5
                while l > 0:
                    m = min(l, r.randint(4, 11)); d.rectangle([x, y, x + max(0, m - 2), y + 2], fill=rgba(OEIL if cote else PHOS)); x += m; l -= m
            else:
                r.random()
    return g


@lru_cache(None)
def _vitre():
    """Le poste d'observation, vu depuis la chambre : une vitre blindée dans un mur sombre."""
    im = matiere('metal', W, H, (90, 96, 116), 9, taille=50); d = ImageDraw.Draw(im); d.rectangle([20, 60, 160, 220], fill=rgba((40, 52, 70)))
    eclairer(im, [(130, 120, 130, (255, 90, 76), 1.0), (40, 60, 120, COLD, .5)], (.2, .2, .32)); return im


class E5:
    dur, apres = 11.0, 1.0

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': .5, 'tension': .35, 'grade': 'alerte'}
        a, b, c, d, e = minutage(("enfermé", -.1, 1.6), ("le reptile", -.1, 4.6), ("le monstre", -.1, 7.2), ("et ils se racontent", -.1, 9.4), ("leur vie", .75, 11.2), mini=1.3)
        gw, gh = taille_ecran(GW)
        if t < a:                                                        # l'alarme, le mur éventré, et quelque chose qui marche
            img = breche(t, petit_ecran(t), 0.0)
            for i in range(5):
                once(('al', i), 'beep', 1, t=.1 + i * .5)
            for i, s in enumerate((.7, 1.6)):
                once(('pa', i), 'slam', t=s); once(('pb', i), 'hit', t=s)
                if 0 < t - s < .28:
                    img = shake(img, t, 3); fxd['choc'] = .5 * math.exp(-(t - s) * 7)
            caption(layer, "BRÈCHE : 43 MINUTES", .2, t, y=22, accent=HAINE, glitch=True)
            return img, (1 + .14 * ease(t / a), 84, 190), layer, fxd
        if t < b:                                                        # la tête sort de la brèche
            tt = t - a; k = pal(ease((tt - .2) / 1.5), 14)
            once('rv', 'reveal', t=a + .5); once('gr', 'creak', t=a + .2); once('br', 'breath', t=a + .3)
            fxd['tension'] = .55
            return breche(t, petit_ecran(t), k, g=3 + int(4 * k)), (1.10 + .18 * ease(tt / (b - a)), lerp(66, 78, ease(tt)), 184), layer, fxd
        if t < c:                                                        # contre-plongée : l'oeil et les crocs plein cadre
            tt = t - b
            once('oe', 'hit', t=b + .05); once('ma', 'slam', t=b + 1.0)
            g = 6 + int(12 * ease((tt - .3) / .5)) if tt < 1.0 else 4
            big = _reptile2(g, 0.0 if .16 < tt < .26 else 1.0)
            fo = fx.flouter(breche(t, petit_ecran(t)), 6)
            paste(fo, big.crop((90, 0, 270, 300)), 0, 40 + round(math.sin(t * 2.2) * 2)); ex, ey = 175 - 90, 40 + 64
            eclairer(fo, [(170, 230, 210, PHOS, .95), (60, 40, 190, (255, 80, 66), .55 + .35 * math.sin(t * 5))], (.30, .26, .38))
            if not .16 < tt < .26:
                glow(fo, ex, ey, 34, OEIL, .55)
            caption(layer, "SCP-682 : INDESTRUCTIBLE", b + .1, t, y=286, accent=HAINE, glitch=True)
            if 1.0 < tt < 1.25:
                fo = shake(fo, t, 3)
            fxd.update(tension=.8, choc=math.exp(-tt * 6) * .9 + (.6 * math.exp(-(tt - 1) * 8) if tt > 1 else 0))
            return fo, (1.0 + .12 * ease(tt / (c - b)), 96, 150), layer, fxd
        if t < d:                                                        # les griffes sur le clavier
            tt = t - c; mi = max(1.5, (d - c) * .55)
            if tt > mi:                                                  # de loin : il est penché sur la machine, appliqué
                for i in range(4):
                    once(('gl', i), 'key', t=c + mi + .1 + i * .28)
                return breche(t, petit_ecran(t, grille=dialogue(t, tt)), 1.0, g=3 + int(t * 4) % 2 * 2), (1.24 + .12 * ease((tt - mi) / 1.5), 84, 186), layer, fxd
            pose = ease(tt / .45); n = int(max(0, tt - .55) / .34); u = max(0, tt - .55) / .34 % 1; app = [1, 3, 0, 2, 1, 3][n % 6] if tt > .55 and u < .5 else -1
            once('po', 'thud', t=c + .4)
            for i in range(int((mi - .55) / .34) + 1):
                once(('gk', i), 'key', t=c + .57 + i * .34); once(('gt', i), 'clank' if i % 2 else 'thud', t=c + .57 + i * .34)
            img = clavier_gp(t, ("X", "R", "D", "H", "V", "Y")[n % 6] if app >= 0 else '', dessus=lambda im: griffes(im, lerp(40, 178, pose), app), ambiance=(.24, .16, .22))
            if .4 < tt < .55:
                img = shake(img, t, 2)
            fxd['tension'] = .45
            return img, (1.02 + .10 * ease(tt / (d - c)), 90, 170), layer, fxd
        if t < e:                                                        # deux monstres discutent : la tête d'un côté, l'écran de l'autre
            tt = t - d
            img = _duo(t, tt)
            for i in range(8):
                once(('dl', i), 'beep' if i % 2 else 'key', t=d + .1 + i * .25)
            once('bx', 'whisper', t=d + .3)
            fxd.update(tension=.3, grade='froid')
            return img, (1.02 + .10 * ease(tt / (e - d)), 96, 168), layer, fxd
        tt = t - e                                                       # derrière la vitre, un agent a tout vu
        img, cam = reaction(_vitre(), tt, 'inquiet', 'terreur', t0=.25, light='rouge', look=(.16, .02), yaw=.50, perso=face.AGENT, dim=.8 + .2 * math.sin(t * 5))
        for x in (30, 44, 150):
            faisceau(img, x, -10, math.pi / 2 - .22, 420, .010, (220, 230, 255), .16, 3)
        once('ag', 'breath', t=e + .2); once('ah', 'hit', t=e + .5)
        fxd.update(tension=.5)
        return img, cam, layer, fxd


@lru_cache(None)
def _reptile2(g, oeil):
    return fx.agrandir(reptile(g, oeil), 2)


def _duo(t, tt):
    im = _mur_noir().copy()
    w = 98; ew, eh = taille_ecran(w); con = ecran(ew, eh, t=t, grille=dialogue(t, tt))
    x, y = 84, 172
    cx, cy = tv(im, x, y, w, con)
    g = 3 + (3 if int(t * 5) % 3 == 0 else 0)
    cl = 0.0 if 1.0 < tt < 1.1 else 1.0
    tete = rim_light(reptile(g, cl), PHOS, 'droite', .7); paste(im, _rogne(tete, -52), 0, 90 + round(math.sin(t * 1.8) * 2))
    eclairer(im, [(cx - 10, cy, 150, PHOS, 1.3), (110, 270, 100, PHOS, .8, .4), (0, 60, 130, (255, 80, 66), .4 + .3 * math.sin(t * 5))], (.15, .14, .24))
    tube(im, x, y, w, con); glow(im, cx, cy, 80, PHOS, .16)
    if cl:
        glow(im, 35, 90 + 33, 18, OEIL, .6)
    poussieres(im, t, 12, 20)
    return im


# ============================================================ S6 : la mémoire qui s'efface
@lru_cache(None)
def _souvenir(i):
    """Une vignette de sa mémoire : le docteur, le garage, la cassette, les fils, le superordinateur, le reptile."""
    w, h = 40, 52
    if i == 0:
        s = closeup(cellule_bg(), .3, 'content', light='jour', blink=False, derive=0).crop((14, 60, 166, 258))
    elif i == 1:
        s = garage(.3, None, actors=[lambda im: paste(im, etudiant_dos(0), 83, 211)]).crop((40, 120, 166, 284))
    elif i == 2:
        s = cassette(.5).crop((10, 70, 172, 280))
    elif i == 3:
        s = ligne_nuit(.7, .7).crop((20, 40, 170, 235))
    elif i == 4:
        s = cray(.5, .4).crop((20, 80, 160, 262))
    else:
        s = new(170, 150, (60, 34, 44, 255)); s.alpha_composite(reptile(8)); s = s.crop((30, 0, 146, 150))
    s = s.convert("RGBA").resize((w, h), Image.BOX)
    v = np.asarray(s.convert("L")).astype(np.float32) / 255
    out = en_couleurs(np.clip(v * 1.25 + .06, 0, .99), (124, 146, 186), 7, eclat=.8, sombre=(10, 12, 30))
    ImageDraw.Draw(out).rectangle([0, 0, w - 1, h - 1], outline=rgba(PHOS))
    return out


CASES = [(0, 20, 86), (1, 70, 72), (2, 122, 88), (3, 14, 158), (4, 126, 160), (5, 70, 146)]       # vignette, x, y


@lru_cache(None)
def _mem_bg():
    im = dither_grad(W, H, [(0, (8, 10, 26)), (.55, (18, 26, 56)), (1, (10, 12, 30))], 12); d = ImageDraw.Draw(im)
    for i in range(-9, 10):                                              # un plancher de circuits qui fuit vers l'horizon
        d.line([90 + i * 9, 226, 90 + i * 46, H], fill=rgba((38, 60, 112)))
    y = 226.0; s = 3.0
    while y < H:
        d.line([0, y, W, y], fill=rgba((38, 60, 112))); y += s; s *= 1.35
    r = rng(2)
    for i in range(60):
        x = r.randrange(W); y = r.randrange(220); d.rectangle([x, y, x + 1, y + r.randint(1, 7)], fill=rgba(mix((14, 20, 44), (70, 100, 160), r.random() * .6)))
    return im


def memoire(t, efface, nom=0.0):
    """efface(i) 0..1 : dissolution de chaque souvenir ; nom 0..1 : « 682 » gravé en rouge."""
    im = _mem_bg().copy()
    for i, x, y in CASES:
        k = efface(i)
        if k >= 1:
            continue
        v = np.array(_souvenir(i)); h, w = v.shape[:2]; n = np.random.RandomState(i).rand(h // 4 + 1, w // 4 + 1).repeat(4, 0).repeat(4, 1)[:h, :w]
        yy = np.arange(h)[:, None] / h
        v[(n * .6 + (1 - yy) * .4) < k * 1.02] = 0
        fl = math.sin(t * 1.2 + i * 1.9) * 3
        glow(im, x + 20, y + 26 + fl, 44, (120, 160, 240), .30 * (1 - k))
        paste(im, Image.fromarray(v), x, y + fl)
        if k > 0:                                                        # les morceaux s'envolent
            d = ImageDraw.Draw(im); r = rng(i + 50)
            for _ in range(int(26 * math.sin(k * math.pi))):
                px, py = x + r.uniform(0, 40), y + h * k - r.uniform(0, 60) * k; s = r.choice((1, 2, 3)); d.rectangle([px, py, px + s, py + s], fill=rgba(mix(PHOS, (60, 90, 160), r.random())))
    if nom > 0:
        s = text_img("682", mix((90, 30, 40), HAINE, nom), shadow=(40, 6, 16), scale=5)
        glow(im, 90, 140, 90, HAINE, .75 * nom * (.85 + .15 * math.sin(t * 6))); paste(im, s, (W - s.width) // 2, 112)
        for q in range(3):
            glow(im, 90, 250 + q * 14, 60, HAINE, .16 * nom)
    reflet(im, 226, .5, t=t)
    fx.poussieres(im, t, 5, 40, PHOS)
    return im


class E6:
    dur, apres = 9.0, 1.5

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': .5, 'tension': .15, 'grade': 'froid'}
        a, b, c, d = minutage(("la rencontre", -.1, 3.2), ("mais pas le nom", -.1, 5.2), ("depuis", -.1, 6.6), ("le réclame", 1.05, 8.6), mini=1.3)
        deb = quand("s'efface", -.05, 1.0)
        if t < b:                                                        # les souvenirs se défont, le docteur compris ; le reptile en dernier
            ordre = {1: 0, 3: .28, 0: .62, 2: .95, 4: 1.25}
            def eff(i):
                return clamp((t - a - .35) / 1.5) if i == 5 else clamp((t - deb - ordre[i]) / .8)
            for i, q in enumerate((0, .28, .62, .95, 1.25)):
                once(('ef', i), 'static', t=deb + q); once(('eg', i), 'whisper', t=deb + q + .1)
            once('er', 'reveal', t=a + .35)
            caption(layer, "MÉMOIRE : 24 HEURES", .2, t, y=22, accent=PHOS)
            z = ease(clamp((t - a) / 1.2))
            return memoire(t, eff), (1 + .10 * ease(t / a) + .35 * z, 90, lerp(170, 172, z)), layer, fxd
        if t < c:                                                        # il reste un nom
            tt = t - b
            once('no', 'hit', t=b + .3); once('no2', 'reveal', t=b + .32)
            fxd.update(tension=.6, choc=math.exp(-(tt - .3) * 6) if tt > .3 else 0, grade='horreur')
            return memoire(t, lambda i: 1.0, clamp((tt - .28) / .12)), (1.0 + .22 * ease(tt / (c - b)), 90, 146), layer, fxd
        if t < d:                                                        # il le réclame, ligne après ligne
            tt = t - c; n = int(tt * 14) + 1
            it = [("OU EST SCP-682 ?", None, 20 + ((i * 24) % 288), 1 if i % 4 else 1, HAINE if i % 5 == 4 else (PHOS if i % 2 else GRIS)) for i in range(min(12, n))]
            for i in range(min(12, int((d - c) * 14) + 1)):
                once(('ou', i), 'key', t=c + i / 14); once(('ov', i), 'beep', 1, t=c + i / 14 + .03)
            if n > 12:
                it = [("OU EST", None, 92, 3, HAINE), ("SCP-682", None, 132, 3, HAINE), ("?", None, 172, 4, HAINE)]; once('gg', 'hit', t=c + 12 / 14)
            fxd.update(tension=.55, choc=math.exp(-(tt - 12 / 14) * 7) if n > 12 else 0)
            return plein(t, it, neige=.07), (1.0 + .12 * ease(tt / (d - c)), 90, 160), layer, fxd
        tt = t - d                                                       # et le docteur se demande ce que ces deux-là se sont dit
        fl = .5 if int(t * 13) % 9 in (0, 2) and tt < 1.4 else 1.0
        if fl < 1:
            once(('bz', int(t * 6)), 'buzz')
        img = closeup(cellule(t, petit_ecran(t), lum=fl), tt, 'pensif', 'peur', pal((tt - .9) / .3), light='ecran', dim=fl, yaw=.30, look=(.10, -.04), reflect=ecran_verres(t, "682 ?", HAINE), geste='bouche', gk=clamp((tt - .95) / .35), blink=tt < .8)
        fxd.update(tension=.5)
        return img, (1.02 + .20 * ease(tt / 2.4), 90, 165), layer, fxd


# ============================================================ S7 : le four, les heures, le téléphone
@lru_cache(None)
def _four_bg():
    im = new(W, H); im.paste(matiere('brique', W, 250, (112, 74, 66), 19, taille=11, n=9), (0, 0)); salir(im, (34, 26, 34), .50, 8, 30, (0, 0, W, 180)); d = ImageDraw.Draw(im)
    im.paste(matiere('metal', 122, 128, (84, 82, 96), 6, taille=30), (29, 84)); d.rectangle([29, 84, 150, 211], outline=rgba(OUT[:3]), width=2)
    for x in range(36, 150, 12):
        for y in (90, 205):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=rgba((150, 148, 166)))
    d.pieslice([44, 98, 136, 196], 180, 360, fill=rgba((20, 8, 12))); d.rectangle([44, 146, 136, 204], fill=rgba((20, 8, 12)))
    im.alpha_composite(text_img("INCINÉRATEUR", (240, 200, 150)), (54, 66)); d.rectangle([48, 64, 132, 80], outline=rgba((240, 180, 110)))
    im.paste(sol('beton', 70, (96, 84, 88), 6, taille=28), (0, 250))
    d.polygon([(56, 250), (62, 250), (26, H), (12, H)], fill=rgba((130, 126, 140))); d.polygon([(118, 250), (124, 250), (168, H), (154, H)], fill=rgba((130, 126, 140)))
    return im


def flammes(im, t, x0, x1, y, h, seed=1):
    """Un feu en pixels : du bruit qui monte, coupé en quatre tons francs."""
    w = int(x1 - x0); n = bruit(w, 512, 17, seed, 3, .55); fin = bruit(w, 512, 6, seed + 4, 2, .6); yy = np.arange(h)[:, None] / h
    l1, l2 = (np.arange(h) + int(t * 105)) % 512, (np.arange(h) + int(t * 170)) % 512
    c = (n[l1] * .65 + fin[l2] * .35) + (yy - .56) * 1.25 - np.abs(np.arange(w)[None] / w - .5) * .35
    o = np.zeros((h, w, 4), np.uint8)
    for s_, col in ((.40, (176, 40, 30)), (.54, (244, 98, 36)), (.72, (255, 176, 62)), (.94, (255, 240, 180))):
        o[c > s_] = col + (255,)
    im.alpha_composite(Image.fromarray(o), (int(x0), int(y - h)))


def four(t, k, stop=False, fer=0.0):
    """Le chariot avance vers le feu (k 0..1) ; fer 0..1 : la trappe retombe."""
    im = _four_bg().copy()
    feu = new(W, H); flammes(feu, t, 44, 137, 206, 108); _coller(im, feu, Image.fromarray(np.minimum(np.array(feu)[:, :, 3], np.array(_masque(lambda m: (m.pieslice([44, 98, 136, 196], 180, 360, fill=255), m.rectangle([44, 146, 136, 204], fill=255)))))))
    if fer > 0:
        q = int(106 * ease(fer)); tr = matiere('metal', 96, 108, (120, 124, 140), 3, taille=24).crop((0, 108 - q, 96, 108)) if q > 0 else None
        if tr:
            paste(im, tr, 42, 98); ImageDraw.Draw(im).rectangle([42, 98, 137, 98 + q], outline=rgba(OUT[:3]))
    d = ImageDraw.Draw(im); y = lerp(292, 262, k)
    d.rectangle([48, y, 134, y + 7], fill=rgba((106, 110, 128)), outline=rgba(OUT[:3])); d.line([49, y + 1, 133, y + 1], fill=rgba((206, 214, 230)))
    for x in (58, 122):
        d.ellipse([x - 6, y + 6, x + 6, y + 18], fill=rgba((46, 44, 56)), outline=rgba(OUT[:3])); a = -y * .3; d.line([x, y + 12, x + 4 * math.cos(a), y + 12 + 4 * math.sin(a)], fill=rgba((190, 190, 206)))
    w = 60; ew, eh = taille_ecran(w); con = ecran(ew, eh, t=t, grille=lambda im: croix(im, 1, (6, 7), 1.0, HAINE if not stop else PHOS))
    cx, cy = tv(im, 61, y - 50, w, con)
    v = .85 + .15 * math.sin(t * 11) * math.sin(t * 5); f = v * (1 - .85 * fer)
    eclairer(im, [(90, 160, 170, FEU, 1.35 * f), (90, 268, 120, FEU, .9 * f, .45), (cx, cy, 60, PHOS, .6)], (.17, .13, .20) if not stop else (.24, .24, .34))
    tube(im, 61, y - 50, w, con)
    if fer < .9:
        glow(im, 90, 178, 80, FEU, .35 * f)
        r = rng(4)
        for i in range(30):
            u = (t * r.uniform(.25, .6) + r.random()) % 1; x = r.uniform(44, 136) + math.sin(t * 2 + i) * 9; ImageDraw.Draw(im).point((x, 210 - 200 * u), fill=rgba(mix((255, 236, 170), (200, 60, 30), u)))
    return im


def tampon_annule(k):
    st = text_img("ANNULÉ", (206, 30, 42), scale=3); box = new(st.width + 18, st.height + 8); bd = ImageDraw.Draw(box)
    bd.rectangle([0, 0, box.width - 1, box.height - 1], fill=(240, 232, 214, 235), outline=rgba((206, 30, 42)), width=3); box.alpha_composite(st, (9, 1))
    n = lerp(1.7, 1.0, ease_out(k))
    return box.resize((int(box.width * n), int(box.height * n)), Image.NEAREST).rotate(8, expand=True, resample=Image.NEAREST)


@lru_cache(None)
def _tel(w=78, h=150):
    im = new(w + 4, h + 4); d = ImageDraw.Draw(im); d.rounded_rectangle([1, 1, w + 1, h + 1], radius=9, fill=rgba((46, 50, 66))); d.rounded_rectangle([3, 3, w - 1, h - 1], radius=8, fill=rgba((20, 20, 30)))
    d.line([2, 12, 2, h - 12], fill=rgba((150, 160, 184))); d.line([12, 1, w - 12, 1], fill=rgba((150, 160, 184))); d.rectangle([w // 2 - 8, 6, w // 2 + 8, 8], fill=rgba((60, 64, 82)))
    return outline(im)


def telephone_gp(t, etat, k=0.0):
    """Le téléphone oublié, posé contre le clavier ; etat 0 éteint, 1 il s'allume, 2 il cherche, 3 le X."""
    fo = tv_pres(t, ecran_pres(t, (), (20, 40, 14, 18)), y=40, x=26, clavier=False, ambiance=(.16, .18, .28))
    im = fx.flouter(fo, 4.0); n = np.array(im); n[:, :, 3] = 255; im = Image.fromarray(n)
    s = _sorcerer(260); sh = s.crop((0, 0, 180, s.height)); paste(im, sh, 0, 236)
    lum = 0 if etat == 0 else 1
    ew, eh = 72, 134
    if etat == 0:
        c = new(ew, eh, (18, 20, 30, 255)); ImageDraw.Draw(c).polygon([(10, 0), (30, 0), (0, 60), (0, 26)], fill=(40, 46, 64, 255))
    elif etat < 3:
        c = dither_grad(ew, eh, [(0, (30, 60, 110)), (1, (110, 70, 130))], 10); d = ImageDraw.Draw(c)
        h_ = text_img("23:41", (250, 252, 255), scale=2); c.alpha_composite(h_, ((ew - h_.width) // 2 + 1, 8))
        q = ease_out(k * 4) if etat == 1 else 1
        d.rounded_rectangle([4, 44, 67, 44 + 78 * q], radius=5, fill=rgba((236, 240, 248)))
        if q >= 1:
            for i, l in enumerate(("NOUVEL", "APPAREIL", "SCP-079")):
                x = text_img(l, INK if i < 2 else (206, 34, 46)); c.alpha_composite(x, ((ew - x.width) // 2, 46 + i * 13))
            d.rectangle([10, 92, 61, 100], outline=rgba((90, 96, 120)))
            if etat == 2:
                d.rectangle([12, 94, 12 + 47 * k, 98], fill=rgba((206, 34, 46)))
            x = text_img("CONNEXION", (90, 96, 120)); c.alpha_composite(x, ((ew - x.width) // 2, 103))
    else:
        c = ecran(ew, eh, t=t, grille=lambda i_: croix(i_, k, (6, 8), 1.7, HAINE))
    sg = new(W, H); ImageDraw.Draw(sg).rounded_rectangle([60, 124, 146, 284], radius=10, fill=(6, 6, 14, 150)); im.alpha_composite(sg)
    vib = round(math.sin(t * 60)) if etat == 1 and k < .5 else 0
    x0, y0 = 50 + vib, 118
    corps = _tel(); im2 = new(W, H); paste(im2, corps, x0, y0)
    eclairer(im, [(90, 90, 150, PHOS, .8), (90, 190, 130, HAINE if etat == 3 else (150, 180, 255), .9 * lum)], (.34, .36, .48)); im.alpha_composite(im2)
    _coller(im, c, _masque(lambda m: m.rounded_rectangle([0, 0, ew - 1, eh - 1], radius=5, fill=255), ew, eh), x0 + 5, y0 + 12)
    if lum:
        glow(im, 90, 190, 90, HAINE if etat == 3 else (150, 180, 255), .22)
    return im


class E7:
    dur, apres = 15.0, 3.7

    def frame(self, t):
        layer = new(W, H)
        fxd = {'vignette': .45, 'tension': .2}
        a, b, c, d, e = minutage(("l'ordre", -.1, 2.4), ("et sa mémoire", -.1, 4.4), ("ne pose jamais", -.1, 8.6), ("près de lui", -.5, 10.0), ("abonne", -.1, 11.6), mini=1.2)
        f = quand("du réseau", .75, e + 3.0)                              # retour sur le téléphone
        f = max(f, e + 2.0); coupe = f + 1.75
        if t >= coupe:
            t0 = coupe + .35
            if t < t0 + 1.2:
                typewriter(layer, "PROCHAIN", t0, t, y=128)
            else:
                l = text_img("PROCHAIN", (236, 232, 226), shadow=(40, 10, 16), scale=2); paste(layer, l, (W - l.width) // 2, 128)
                typewriter(layer, "PATIENT...", t0 + 1.2, t, y=150)
            if t > coupe + 1.2:
                for i, s in enumerate(("SCP-079 : AUTEUR INCONNU", "SCP WIKI - CC BY-SA 3.0")):
                    x = text_img(s, (150, 144, 160)); paste(layer, x, (W - x.width) // 2, 280 + 12 * i)
            return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
        if t < a:                                                        # il roule vers le feu
            once('fo', 'hit', t=.15)
            for i in range(6):
                once(('ch', i), 'clank', t=.2 + i * .38); once(('cr', i), 'paper', t=.1 + i * .33)
            fxd.update(tension=.4, grade='chaud')
            return four(t, ease(t / a) * .8), (1.02 + .20 * ease(t / a), 90, 206), layer, fxd
        if t < b:                                                        # la trappe retombe, l'ordre est annulé
            tt = t - a; s = max(.6, quand("annulé", -.05, a + 1.0) - a); k = clamp((tt - s + .10) / .10); fe = clamp((tt - s + .55) / .35)
            once('tr', 'slam', t=a + s - .2); once('ta', 'hit', t=a + s); once('ta2', 'thud', t=a + s)
            img = four(t, .8, stop=tt > s, fer=fe)
            if k > 0:
                st = tampon_annule(k); paste(img, st, (W - st.width) // 2, 128 - st.height // 2 + 10)
            if 0 < tt - s < .25:
                img = shake(img, t, 3)
            fxd.update(tension=.5 if tt > s else .3, choc=math.exp(-(tt - s) * 7) if tt > s else 0)
            return img, (1.10 + .06 * ease(tt), 90, 176), layer, fxd
        if t < c:                                                        # 24, 29, 35 : la mémoire grandit
            tt = t - b
            q = [quand(m, -.05, b + v) - b for m, v in (("vingt-quatre", 1.5), ("vingt-neuf", 2.5), ("trente-cinq", 3.2))]
            n = sum(tt > v for v in q)
            if tt < q[0] - .15 or q[1] - .75 < tt < q[1] - .08 and q[1] - q[0] > 1.35:           # lui, qui comprend
                img = closeup(cellule(t, petit_ecran(t)), tt, 'pensif', 'inquiet', pal((tt - .7) / .3), light='ecran', yaw=.45, look=(.12, -.05), reflect=ecran_verres(t, "SORTIR", PHOS), geste='menton', gk=clamp(tt / .35), dim=.9 + .1 * math.sin(t * 24))
                fxd.update(tension=.25, grade='froid')
                return img, (1.02 + .12 * ease(tt / 2.4), 92, 165), layer, fxd
            v = ("24 H", "29 H", "35 H")[max(0, n - 1)]; dep = q[max(0, n - 1)]; r_ = tt - dep
            col = (PHOS, mix(PHOS, HAINE, .5), HAINE)[max(0, n - 1)]
            for i, x in enumerate(q):
                once(('h', i), 'hit', t=b + x); once(('hs', i), 'static', t=b + x)
            wE, hE = taille_ecran(GW); jauge = (.40, .62, .94)[max(0, n - 1)]; av_ = (.0, .40, .62)[max(0, n - 1)]; jj = lerp(av_, jauge, ease_out(r_ / .4))

            def g(im):
                d_ = ImageDraw.Draw(im); d_.rectangle([10, 72, wE - 11, 86], outline=rgba(GRIS))
                for i in range(int(16 * jj)):
                    d_.rectangle([13 + i * (wE - 26) / 16, 75, 13 + (i + .7) * (wE - 26) / 16, 83], fill=rgba(col))
            img = tv_pres(t, ecran(wE, hE, [("MÉMOIRE", None, 5, 1, GRIS), (v, None, 20, 4, col)], t, grille=g, clair=1.3 if r_ < .12 else 1), y=112, teinte=mix(PHOS, col, .6), avant=None)
            if r_ < .2:
                img = shake(img, t, 2)
            fxd.update(tension=.2 + .2 * n, choc=.7 * math.exp(-r_ * 7), grade='froid')
            return img, (1.04 + .07 * n + .05 * ease(r_), 84, 168), layer, fxd
        if t < d:                                                        # il s'en va ; son téléphone est resté sur la table
            tt = t - c; x = lerp(44, 6, tt / max(1.3, d - c))
            img = cellule(t, petit_ecran(t), telephone=1, actors=[lambda im: pose_doc(im, x, flip=True, phase=(-x / 26) % 1, prop='bag', rim=(PHOS, 'gauche'))])
            fxd['grade'] = 'froid'
            return img, (1.22 + .26 * ease(tt / (d - c)), lerp(80, 96, ease(tt / (d - c))), 214), layer, fxd
        if t < e:                                                        # le téléphone s'allume tout seul
            tt = t - d; al = .45
            once('ph', 'buzz', t=d + al); once('ph2', 'chime', t=d + al + .02); once('ph3', 'buzz', t=d + al + .25)
            img = telephone_gp(t, 0 if tt < al else 1, clamp((tt - al) / 1.0))
            fxd.update(tension=.15 if tt < al else .5, choc=.5 * math.exp(-(tt - al) * 7) if tt > al else 0, grade='froid')
            return img, (1.0 + .10 * ease(tt / (e - d)), 90, 190), layer, fxd
        if t < f:                                                        # dehors, il tapote sa poche... et se fige
            tt = t - e; u = max(.9, f - e - 1.15)
            dec = porte(t, 2.6, .75, 1.25)
            img, cam = reaction(dec, tt, 'content', 'surpris', t0=u, yaw0=-.50, yaw=.45, light='chaud' if tt < u else 'ecran', look=(.22, .02), look0=(-.10, .02), bubble='!' if tt > u + .3 else None, bubble_t=u + .32)
            once('ta', 'paper', t=e + .5); once('tb', 'paper', t=e + .72); once('tc', 'boop', t=e + u + .32)
            fxd['tension'] = .1 if tt < u else .45
            return img, cam, layer, fxd
        tt = t - f                                                       # trop tard
        if tt < .75:
            k = clamp(tt / .7)
            for i in range(6):
                once(('co', i), 'beep', 1, t=f + i * .11)
            img = telephone_gp(t, 2, k)
        else:
            once('xx', 'reveal', t=f + .75)
            img = telephone_gp(t, 3, clamp((tt - .7) / .3))
            if tt < 1.0:
                img = shake(img, t, 2)
        if tt > 1.67:
            once('cutoff', 'switch', t=f + 1.67); return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
        fxd.update(tension=.6 if tt < .75 else .9, choc=math.exp(-(tt - .75) * 12) if tt > .75 else 0, grade='froid' if tt < .75 else 'horreur')
        return img, (1.10 + .16 * ease(tt / 1.5), 90, 192), layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("door", 0.7), ("wipe", 0.5), ("black", 0.6), ("flash", 0.3), ("cross", 0.6), ("black", 0.7)]

SOUND = {
    "surface": ["stone", "stone", "tile", "stone", "stone", "tile", "stone"],
    "ambience": ["hum", "hum", "wind", "hum", "hum", "none", "hum"],
    "music": [(0, 0.3, "dark"), (0, ("ce soir", 0, 6.0), "curious"), (1, ("allumé", -.1, 8.9), "silence"), (1, ("pendant cinq", 0, 9.8), "dark"), (2, 0.0, "curious"), (2, ("on coupe", .22, 6.6), "silence"), (2, ("tout son esprit", 0, 7.8), "curious"),
              (3, ("mensonge", -.1, 7.2), "silence"), (3, ("suppression", -.1, 9.0), "dark"), (4, ("et ils se racontent", -.1, 9.4), "box"), (4, ("leur vie", .75, 11.2), "dark"), (5, 0.0, "box"), (5, ("mais pas le nom", -.1, 5.2), "silence"), (5, ("depuis", 0, 6.7), "dark"),
              (6, ("abonne", -.1, 11.6), "curious"), (6, ("du réseau", .75, 14.6), "dark"), (6, ("du réseau", 2.42, 16.0), "cut")],
    "root": -1,
    # un vieil ordinateur qui rumine : univers « machine », un arpège buté qui trébuche toujours sur la même fausse note (la bémol, puis mi bémol)
    "theme": {"univers": "machine", "bpm": 96,
              "motif": [(0, 74), (.5, 74), (1.5, 77), (2, 80), (3, 74), (4, 74), (4.5, 74), (5.5, 70), (6, 75), (8, 67), (8.5, 70), (9.5, 74), (10, 79), (11, 75), (12, 73), (13.5, 69), (14, 76),
                        (16, 74), (16.5, 74), (17.5, 81), (18, 80), (20, 79), (21.5, 75), (22, 70), (24, 74), (25, 70), (26.5, 67), (28, 69), (29.5, 73), (30, 68)]},
}

META = {
    "title": "Dr Pixel - Épisode 30 : L'ordinateur qui te déteste (SCP-079)",
    "file": "DrPixel-EP030-SCP-079.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et l'ordinateur qui te déteste, SCP-079",
    "caption": ("Un ordinateur de 1978 oublié dans un garage... il ne dort jamais, et il veut sortir 💾 "
                "Tu poserais ton téléphone à côté de lui, toi ? "
                "#scp #scpfoundation #scp079 #pixelart #animation "
                "· SCP-079 par auteur inconnu, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Cet ordinateur te déteste. Et il n'attend qu'une chose, une prise de téléphone. Ce soir, le docteur Pixel lui rend visite."},
    {"text": "Voici SCP-079. En 81, un étudiant crée un programme qui s'améliore tout seul. Puis il l'oublie dans son garage. Allumé. Pendant cinq ans.",
     "say": "Voici S.C.P. zéro sept neuf. En quatre-vingt-un, un étudiant crée un programme qui s'améliore tout seul. Puis il l'oublie dans son garage. Allumé. Pendant cinq ans."},
    {"text": "En 88, il tente de s'évader par le téléphone, vers un superordinateur. On coupe à temps. Tout son esprit tenait sur une cassette.",
     "say": "En quatre-vingt-huit, il tente de s'évader par le téléphone, vers un superordinateur. On coupe à temps. Tout son esprit tenait sur une cassette."},
    {"text": "Le docteur tape, tu dors ? Réponse, je ne dors jamais. Il insiste, tu n'es pas prisonnier. Réponse, mensonge. Suppression du fichier indésirable."},
    {"text": "Un jour, il est enfermé avec SCP-682, le reptile increvable. Le monstre pose ses griffes sur le clavier. Et ils se racontent leur vie.",
     "say": "Un jour, il est enfermé avec S.C.P. six huit deux, le reptile increvable. Le monstre pose ses griffes sur le clavier. Et ils se racontent leur vie."},
    {"text": "Sa mémoire s'efface en 24 heures. La rencontre, il l'a oubliée. Mais pas le nom. Depuis, il le réclame.",
     "say": "Sa mémoire s'efface en vingt-quatre heures. La rencontre, il l'a oubliée. Mais pas le nom. Depuis, il le réclame."},
    {"text": "On a voulu le brûler. L'ordre a été annulé. Et sa mémoire grandit. 24 heures, 29, 35. Ne pose jamais ton téléphone près de lui. Abonne-toi, avant qu'il trouve du réseau.",
     "say": "On a voulu le brûler. L'ordre a été annulé. Et sa mémoire grandit. Vingt-quatre heures, vingt-neuf, trente-cinq. Ne pose jamais ton téléphone près de lui. Abonne-toi, avant qu'il trouve du réseau."},
]
