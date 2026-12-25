"""Dr Pixel - Épisode 29 : « La pièce maudite » (SCP-701, The Hanged King's Tragedy). FORMAT v3 « horreur rétro ».
Faits tirés de l'article, du rapport d'incident SCP-701-19██-1 (la cassette vidéo) et du document SCP-701-1640-B-1 (résumé de la pièce).
Sujet sensible (mort des acteurs) : carton d'avertissement au début, et tout se passe derrière le rideau. On ne montre ni méthode, ni corps, ni sang ;
le mot du titre qui y fait allusion est noirci sur la page de garde.
SCP-701 by tinwatchman, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import *
import face
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, crop2, shake, silhouette,
                closeup, reaction, epaule, faisceau, poussieres, titre, quand, minutage, rim_light)
from decor import matiere, sol, salir, fissures, ombrer, eclairer, reflet, brume, bruit, en_couleurs

FORMAT = "v3"

BLACK = (10, 8, 14)
INK = (18, 16, 28)
OR = (214, 164, 72)
OR_D = (128, 84, 40)
OR_L = (255, 224, 140)
VELOURS = (158, 26, 44)
AMBER = (255, 206, 128)
COLD = (200, 226, 255)
RED = (226, 58, 70)
ECRAN = (150, 214, 236)
OS = (206, 200, 206)
PEAU = (238, 192, 156)
PEAU_D = (196, 140, 112)

# les comédiens, en gros plan (dessinés à plat par face.py)
ALINDA = dict(face.personne(coiffure='long', cheveux=(168, 104, 52), iris=(92, 132, 96), jeune=1.0, yeux=1.12, nez=.52, tenue='chale', tissu=(58, 112, 96), chemise=(238, 228, 204)), carrure=.76)
ANTONIO = face.personne(coiffure='court', cheveux=(52, 40, 44), iris=(84, 112, 150), jeune=.4, nez=.72, tenue='costume', tissu=(48, 66, 118), chemise=(236, 230, 214))
GONZALO = face.personne(coiffure='court', cheveux=(116, 78, 44), iris=(110, 88, 60), nez=.95, tenue='costume', tissu=(132, 34, 48), chemise=(236, 226, 200), barbe=1.0, rides=.5, moustache=True)
EDITEUR = face.personne(coiffure='chauve', cheveux=(150, 140, 126), nez=1.05, tenue='costume', tissu=(48, 42, 44), chemise=(232, 224, 204), barbe=.9, rides=1.0)


# ============================================================ outils
def _masque(f, w=W, h=H):
    m = Image.new("L", (w, h), 0); f(ImageDraw.Draw(m)); return m


def _coller(dst, tex, masque, x=0, y=0):
    t = tex.copy(); t.putalpha(masque)
    dst.alpha_composite(t, (x, y))


def poser(img, spr, x, y):
    """Colle un dessin même s'il dépasse du cadre."""
    img.paste(spr, (int(round(x)), int(round(y))), spr)


def quart(k):
    return round(clamp(k) * 4) / 4


# ============================================================ le velours
@lru_cache(None)
def velours(w, h, pli=13, seed=1, base=VELOURS, frange=True):
    """Un pan de rideau de théâtre : plis profonds, lourds, avec une frange dorée en bas."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx + 2.2 * np.sin(yy / 47 + seed) + (bruit(w, h, 30, seed, 2, .3) - .5) * 9
    p = (u / pli) % 1
    v = .20 + .62 * np.sin(p * math.pi) ** 1.5 - .16 * (p > .72) + (bruit(w, h, 3, seed + 5, 1) - .5) * .07
    v = v + np.where(np.abs(p - .36) < .07, .16, 0) - .20 * np.clip(1 - yy / 40, 0, 1)
    im = en_couleurs(np.clip(v, .02, .97), base, 8, eclat=.40, sombre=(26, 6, 24), clair=(255, 150, 120))
    if frange:
        d = ImageDraw.Draw(im)
        for x in range(w):
            c = mix(OR_D, OR_L, clamp(v[h - 14, x] * 1.1))
            d.line([x, h - 11, x, h - 8], fill=rgba(c))
            if x % 2 == 0:
                d.line([x, h - 7, x, h - 1 - (x // 2) % 2], fill=rgba(mix(c, OR_D, .25)))
            else:
                im.putpixel((x, h - 7), rgba(OR_D)); d.line([x, h - 6, x, h - 1], fill=(0, 0, 0, 0))
        d.line([0, h - 12, w, h - 12], fill=rgba((70, 14, 32)))
    return im


@lru_cache(None)
def lambrequin(w=W, h=44):
    """Le bandeau festonné, en haut de la scène."""
    im = velours(w, h, 9, 7, (138, 20, 40), frange=False).copy()
    a = np.array(im)
    x = np.arange(w)
    bas = (h - 15 + 13 * np.abs(np.sin((x + 2) / 36 * math.pi))).astype(int)
    for i in x:
        a[bas[i]:, i, 3] = 0
        q = max(0, bas[i] - 4)
        a[q:bas[i], i, :3] = mix(OR_D, OR_L, .30 + .5 * (i % 3 == 0))
        a[max(0, q - 1), i, :3] = (56, 8, 28)
    return Image.fromarray(a)


# ============================================================ les comédiens en pied
ROLES = {
    #          étoffe            ombre            garniture        cheveux          jambes
    'roi':     ((150, 34, 48), (98, 18, 42), (240, 232, 214), (116, 78, 44), (84, 50, 60)),
    'antonio': ((56, 78, 140), (34, 48, 98), (206, 176, 96), (52, 40, 44), (222, 216, 204)),
    'alinda':  ((60, 128, 108), (34, 84, 80), (226, 206, 140), (168, 104, 52), None),
    'reine':   ((120, 66, 138), (78, 38, 98), (226, 206, 140), (64, 40, 38), None),
    'noble':   ((176, 122, 52), (118, 74, 40), (84, 44, 36), (146, 138, 130), (72, 52, 52)),
    'valet':   ((92, 104, 84), (58, 68, 62), (190, 176, 140), (124, 72, 44), (70, 62, 66)),
}


def comedien(role, t=0.0, bras='bas', sens=1, civil=False, vide=False, regard=0, bouche=False, page=False):
    """Un comédien en costume (toile 54x80, pieds à y=76), tourné à droite (sens=1), à gauche (-1) ou vers nous (0).
    bras : 'bas', 'declame', 'coupe', 'mains' ; civil = en tenue de tous les jours ; vide = regard blanc."""
    et, ed, ga, ch, ja = ROLES[role]
    im = new(54, 80); d = ImageDraw.Draw(im)
    cx = 27
    br = 1 if math.sin(t * 2.1 + len(role)) > .25 else 0
    robe = ja is None and not civil
    if robe:
        d.polygon([(cx - 6, 44 + br), (cx + 6, 44 + br), (cx + 15, 76), (cx - 15, 76)], fill=rgba(et))
        d.polygon([(cx - 6, 44 + br), (cx - 2, 44 + br), (cx - 7, 76), (cx - 15, 76)], fill=rgba(ed))
        d.polygon([(cx, 46 + br), (cx + 4, 76), (cx - 3, 76)], fill=rgba(mix(ga, et, .25)))
        for q in (-11, -5, 7, 11):
            d.line([cx + q * .45, 50 + br, cx + q, 75], fill=rgba(ed))
        d.line([cx - 15, 75, cx + 15, 75], fill=rgba(ga)); d.line([cx + 12, 60, cx + 14, 74], fill=rgba(mix(et, (255, 255, 230), .35)))
    else:
        j = (66, 82, 124) if civil else ja
        jd = mix(j, (20, 16, 40), .4)
        for sx in (-5, 2):
            d.rectangle([cx + sx, 54, cx + sx + 4, 72], fill=rgba(j)); d.line([cx + sx, 54, cx + sx, 72], fill=rgba(jd))
            d.rectangle([cx + sx, 73, cx + sx + 5, 76], fill=rgba((232, 230, 226) if civil else (58, 38, 42)))
        if not civil:
            d.ellipse([cx - 9, 48 + br, cx + 1, 60], fill=rgba(ed)); d.ellipse([cx - 1, 48 + br, cx + 9, 60], fill=rgba(et))
            for q in (-6, -2, 3, 6):
                d.line([cx + q, 50 + br, cx + q, 58], fill=rgba(ga))
        elif ja is None:
            d.rectangle([cx - 6, 50, cx + 6, 62], fill=rgba((98, 60, 74)))
    d.rounded_rectangle([cx - 7, 32 + br, cx + 7, 52 + br], radius=2, fill=rgba(et)); d.rectangle([cx - 7, 34 + br, cx - 4, 51 + br], fill=rgba(ed))
    if civil:
        d.line([cx - 6, 51 + br, cx + 6, 51 + br], fill=rgba(ed)); d.rectangle([cx - 2, 32 + br, cx + 2, 34 + br], fill=rgba(PEAU_D))
    else:
        d.line([cx, 36 + br, cx, 50 + br], fill=rgba(ga))
        for q in range(37, 50, 4):
            d.point((cx + 1, q + br), fill=rgba(OR_L))
        d.line([cx - 7, 51 + br, cx + 7, 51 + br], fill=rgba(ga))
    if role == 'roi' and not civil:                                       # manteau bordé d'hermine
        d.polygon([(cx - 8, 33 + br), (cx - 5, 33 + br), (cx - 9, 73), (cx - 17, 73)], fill=rgba((112, 20, 44)))
        d.polygon([(cx + 8, 33 + br), (cx + 5, 33 + br), (cx + 10, 73), (cx + 17, 73)], fill=rgba((164, 38, 54)))
        d.line([cx - 5, 34 + br, cx - 9, 73], fill=rgba(ga), width=2); d.line([cx + 5, 34 + br, cx + 9, 73], fill=rgba(ga), width=2)
        for q in range(38, 72, 7):
            d.point([(cx - 5 - (q - 34) // 10, q), (cx + 6 + (q - 34) // 10, q + 3)], fill=rgba(INK))
    # bras
    m1 = m2 = None
    man = rgba(et); mad = rgba(ed)
    if bras == 'declame':
        k = round(math.sin(t * 2.4) * 1.5)
        d.line([cx + 7, 36 + br, cx + 14, 32 + br + k], fill=man, width=4); d.line([cx + 14, 32 + br + k, cx + 19, 24 + br + k], fill=man, width=3); m1 = (cx + 20, 21 + br + k)
        d.line([cx - 7, 36 + br, cx - 10, 45 + br], fill=mad, width=4); m2 = (cx - 7, 47 + br)
    elif bras == 'coupe':
        d.line([cx + 7, 36 + br, cx + 13, 40 + br], fill=man, width=4); d.line([cx + 13, 40 + br, cx + 16, 33 + br], fill=man, width=3); m1 = (cx + 16, 30 + br)
        d.polygon([(cx + 13, 23 + br), (cx + 20, 23 + br), (cx + 18, 28 + br), (cx + 15, 28 + br)], fill=rgba(OR_L)); d.line([cx + 16, 28 + br, cx + 16, 31 + br], fill=rgba(OR))
        d.line([cx - 7, 36 + br, cx - 9, 47 + br], fill=mad, width=4); m2 = (cx - 9, 50 + br)
    elif bras == 'mains':
        d.line([cx + 7, 36 + br, cx + 8, 43 + br], fill=man, width=4); d.line([cx + 8, 43 + br, cx + 4, 45 + br], fill=man, width=3)
        d.line([cx - 7, 36 + br, cx - 8, 43 + br], fill=mad, width=4); d.line([cx - 8, 43 + br, cx - 4, 45 + br], fill=mad, width=3); m1 = (cx + 2, 45 + br); m2 = (cx - 2, 45 + br)
    else:
        d.line([cx + 7, 36 + br, cx + 9, 49 + br], fill=man, width=4); m1 = (cx + 9, 52 + br)
        d.line([cx - 7, 36 + br, cx - 9, 49 + br], fill=mad, width=4); m2 = (cx - 9, 52 + br)
    for m in (m1, m2):
        if m:
            d.ellipse([m[0] - 2, m[1] - 2, m[0] + 1, m[1] + 1], fill=rgba(PEAU))
    if page:
        d.polygon([(cx - 4, 38 + br), (cx + 6, 37 + br), (cx + 7, 48 + br), (cx - 3, 49 + br)], fill=rgba((244, 238, 220)))
        for q in range(4):
            d.line([cx - 1, 40 + q * 2 + br, cx + 4, 40 + q * 2 + br], fill=rgba((130, 120, 130)))
    # fraise et tête
    if not civil:
        d.ellipse([cx - 9, 28 + br, cx + 9, 35 + br], fill=rgba((246, 242, 232)))
        for q in range(-7, 9, 3):
            d.line([cx + q, 31 + br, cx + q * 1.2, 34 + br], fill=rgba((184, 180, 190)))
    lg = ja is None
    if lg:
        d.rounded_rectangle([cx - 8, 15 + br, cx + 8, 36 + br], radius=5, fill=rgba(mix(ch, (20, 12, 30), .35)))
        if not civil:
            d.ellipse([cx - 9, 28 + br, cx + 9, 35 + br], fill=rgba((246, 242, 232)))
    d.rounded_rectangle([cx - 6, 15 + br, cx + 6, 30 + br], radius=5, fill=rgba(PEAU)); d.rectangle([cx - 6, 19 + br, cx - 5, 27 + br], fill=rgba(PEAU_D))
    d.rounded_rectangle([cx - 7, 12 + br, cx + 7, 19 + br], radius=4, fill=rgba(ch)); d.line([cx - 3, 13 + br, cx + 3, 13 + br], fill=rgba(mix(ch, (255, 240, 200), .4)))
    if lg:
        d.rectangle([cx - 8, 16 + br, cx - 6, 32 + br], fill=rgba(ch)); d.rectangle([cx + 6, 16 + br, cx + 8, 32 + br], fill=rgba(ch))
    o = 2 * sens + regard
    if role in ('roi', 'noble'):
        d.rounded_rectangle([cx - 5, 25 + br, cx + 6, 32 + br], radius=2, fill=rgba(ch)); d.line([cx - 1 + sens, 27 + br, cx + 2 + sens, 27 + br], fill=rgba((150, 80, 76)))
    if bouche and int(t * 7) % 2:
        d.rectangle([cx - 1 + sens, 26 + br, cx + 1 + sens, 28 + br], fill=rgba((90, 28, 40)))
    elif role not in ('roi', 'noble'):
        d.line([cx - 1 + sens, 27 + br, cx + 1 + sens, 27 + br], fill=rgba((170, 88, 82)))
    for ex in (cx - 4 + o, cx + 2 + o):
        if vide:
            d.rectangle([ex, 21 + br, ex + 1, 23 + br], fill=rgba((244, 250, 255)))
        elif auto_blink(t, 3.0, len(role) * .7):
            d.line([ex, 23 + br, ex + 1, 23 + br], fill=rgba((90, 56, 52)))
        else:
            d.rectangle([ex, 21 + br, ex + 1, 23 + br], fill=rgba((34, 28, 44))); im.putpixel((ex, 21 + br), (255, 255, 255, 255))
    if not civil:
        if role == 'roi':
            d.polygon([(cx - 7, 14 + br), (cx - 8, 6 + br), (cx - 4, 10 + br), (cx, 5 + br), (cx + 4, 10 + br), (cx + 8, 6 + br), (cx + 7, 14 + br)], fill=rgba(OR))
            d.line([cx - 7, 13 + br, cx + 7, 13 + br], fill=rgba(OR_L)); d.point([(cx - 4, 12 + br), (cx + 4, 12 + br)], fill=rgba(RED)); d.point((cx, 12 + br), fill=rgba((90, 190, 220)))
        elif role == 'reine':
            d.line([cx - 6, 12 + br, cx + 6, 12 + br], fill=rgba(OR_L)); d.point([(cx - 4, 11 + br), (cx, 10 + br), (cx + 4, 11 + br)], fill=rgba(OR_L))
        elif role in ('antonio', 'noble', 'valet'):
            d.ellipse([cx - 9, 9 + br, cx + 8, 16 + br], fill=rgba(ed)); d.line([cx - 7, 11 + br, cx + 4, 10 + br], fill=rgba(et))
            if role == 'antonio':
                d.line([cx - 6, 11 + br, cx - 12, 5 + br], fill=rgba((244, 240, 228)), width=2); d.point((cx - 13, 4 + br), fill=rgba((255, 255, 250)))
    out = outline(im)
    return out.transpose(FLIP) if sens < 0 else out


@lru_cache(None)
def _visiteur():
    """SCP-701-1 : l'article n'en décrit que la silhouette. Une forme drapée, trop grande, le visage couvert. Toile 60x112, pieds à y=110."""
    im = new(60, 112); d = ImageDraw.Draw(im)
    c, cl, cm = (24, 18, 34), (62, 50, 78), (40, 32, 54)
    d.polygon([(30, 2), (38, 8), (40, 22), (50, 34), (53, 70), (57, 110), (3, 110), (7, 70), (10, 34), (20, 22), (22, 8)], fill=rgba(c))
    for (a, b) in (((18, 34), (10, 108)), ((25, 40), (22, 108)), ((36, 40), (39, 108)), ((43, 34), (50, 108)), ((30, 60), (30, 108))):
        d.line([a, b], fill=rgba(cm))
    for (a, b) in (((44, 32), (48, 70)), ((48, 70), (54, 108)), ((36, 7), (39, 21))):
        d.line([a, b], fill=rgba(cl))
    d.polygon([(25, 10), (35, 10), (37, 20), (34, 30), (30, 33), (26, 30), (23, 20)], fill=rgba(OS))                      # l'étoffe pâle sur le visage
    d.polygon([(25, 10), (28, 10), (27, 31), (26, 30), (23, 20)], fill=rgba((146, 138, 156)))
    d.rectangle([25, 17, 28, 20], fill=rgba((84, 72, 98))); d.rectangle([32, 17, 35, 20], fill=rgba((84, 72, 98)))
    d.line([29, 21, 30, 26], fill=rgba((146, 138, 156))); d.line([27, 27, 33, 27], fill=rgba((110, 98, 124)))
    d.polygon([(22, 11), (21, 1), (25, 6), (28, 0), (30, 5), (33, 0), (35, 6), (39, 1), (38, 11)], fill=rgba((66, 60, 74)))                      # une couronne de fer noir
    d.line([22, 11, 38, 11], fill=rgba((120, 112, 130)))
    return outline(im)


def visiteur(k=1.0, sombre=0.0, haut=1.0):
    v = _visiteur()
    if haut != 1.0:
        v = v.resize((int(60 * haut), int(112 * haut)), Image.NEAREST)
    a = np.array(v).astype(np.float32)
    a[:, :, :3] *= 1 - sombre
    a[:, :, 3] *= k
    return Image.fromarray(a.astype(np.uint8))


@lru_cache(None)
def _voile():
    """Son visage couvert, en gros plan : à plat, quatre tons, en pixels de 2. Toile 180x320."""
    im = new(90, 160); d = ImageDraw.Draw(im)
    N, N1, N2 = (18, 13, 28), (38, 30, 54), (64, 52, 84)
    T = [(92, 80, 108), (138, 128, 150), (186, 178, 192), (226, 220, 222)]
    d.polygon([(45, 26), (62, 32), (70, 52), (72, 86), (86, 104), (90, 160), (0, 160), (4, 104), (18, 86), (20, 52), (28, 32)], fill=rgba(N))
    for pts in ([(68, 50), (70, 86), (84, 106), (88, 158)], [(22, 50), (20, 86), (6, 106), (2, 158)]):
        d.line(pts, fill=rgba(N2), width=2)
    for pts in ([(30, 112), (22, 160)], [(60, 112), (68, 160)], [(45, 118), (44, 160)], [(76, 110), (80, 160)], [(14, 110), (10, 160)]):
        d.line(pts, fill=rgba(N1), width=2)
    f = [(31, 44), (59, 44), (65, 62), (63, 84), (55, 104), (45, 112), (35, 104), (27, 84), (25, 62)]
    d.polygon(f, fill=rgba(T[2]))
    d.polygon([(31, 44), (37, 44), (34, 64), (35, 86), (40, 108), (35, 104), (27, 84), (25, 62)], fill=rgba(T[1]))
    d.polygon([(48, 46), (56, 46), (59, 58), (50, 60)], fill=rgba(T[3])); d.polygon([(56, 76), (62, 72), (60, 86), (54, 92)], fill=rgba(T[3]))
    for x in (30, 50):                                                     # deux creux là où devraient être les yeux
        d.polygon([(x, 62), (x + 4, 59), (x + 10, 60), (x + 11, 67), (x + 7, 71), (x + 1, 69)], fill=rgba(T[0]))
        d.polygon([(x + 2, 63), (x + 5, 61), (x + 9, 62), (x + 9, 66), (x + 6, 69), (x + 3, 67)], fill=rgba((52, 42, 68)))
    d.polygon([(44, 66), (47, 66), (49, 82), (45, 85), (42, 82)], fill=rgba(T[3])); d.polygon([(44, 66), (42, 82), (45, 85), (45, 70)], fill=rgba(T[1]))
    d.line([(35, 92), (40, 90), (45, 91), (50, 90), (56, 92)], fill=rgba(T[0]), width=1); d.line([(37, 94), (45, 96), (54, 94)], fill=rgba(T[0]))
    for (a, b) in (((30, 74), (40, 90)), ((62, 72), (51, 89)), ((33, 98), (44, 97)), ((57, 98), (47, 97)), ((38, 46), (42, 58)), ((52, 46), (47, 58)), ((40, 104), (45, 98)), ((50, 104), (46, 98))):
        d.line([a, b], fill=rgba(T[1]))
    d.polygon([(24, 46), (20, 16), (31, 32), (37, 8), (45, 30), (53, 8), (59, 32), (70, 16), (66, 46), (56, 50), (45, 51), (34, 50)], fill=rgba((58, 52, 68)))
    d.polygon([(24, 46), (20, 16), (26, 28), (28, 47)], fill=rgba((36, 30, 46)))
    d.line([(24, 41), (34, 45), (45, 46), (56, 45), (66, 41)], fill=rgba((104, 96, 116)))
    d.line([(24, 46), (34, 50), (45, 51), (56, 50), (66, 46)], fill=rgba((24, 18, 32)))
    for (a, b) in (((37, 8), (41, 24)), ((53, 8), (57, 26)), ((70, 16), (66, 38))):
        d.line([a, b], fill=rgba((136, 128, 150)))
    for x, y in ((34, 47), (45, 48), (56, 47)):
        d.rectangle([x - 1, y - 1, x + 1, y], fill=rgba((120, 30, 46)))
    im = outline(im)
    return im.resize((W, H), Image.NEAREST)


# ============================================================ la scène du théâtre (vue de la salle)
@lru_cache(None)
def toile_palais(acte=0):
    """La toile peinte du fond : la salle d'un palais. acte change l'heure peinte dans les arches."""
    im = matiere('pierre', W, 180, (142, 126, 116), 40, taille=11, n=8)
    d = ImageDraw.Draw(im)
    cx = [((92, 130, 170), (214, 206, 180)), ((60, 82, 130), (206, 140, 110)), ((30, 36, 76), (112, 86, 130)), ((14, 16, 40), (60, 44, 84))][acte % 4]
    for x in (34, 74, 114):
        ciel_ = dither_grad(32, 82, [(0, cx[0]), (1, cx[1])], 9)
        m = _masque(lambda q: (q.pieslice([0, 0, 31, 34], 180, 360, fill=255), q.rectangle([0, 17, 31, 81], fill=255)), 32, 82)
        d.pieslice([x - 3, 37, x + 34, 78], 180, 360, fill=rgba((92, 78, 78))); d.rectangle([x - 3, 57, x + 34, 122], fill=rgba((92, 78, 78)))
        _coller(im, ciel_, m, x, 40)
        d.polygon([(x, 121), (x, 108), (x + 8, 100), (x + 14, 107), (x + 22, 97), (x + 31, 106), (x + 31, 121)], fill=rgba(mix(cx[0], (30, 40, 50), .55)))
        d.rectangle([x + 18, 92, x + 23, 106], fill=rgba(mix(cx[0], (30, 30, 46), .45))); d.polygon([(x + 17, 92), (x + 20.5, 86), (x + 24, 92)], fill=rgba(mix(cx[0], (90, 30, 40), .55)))
        d.rectangle([x - 4, 122, x + 35, 125], fill=rgba((176, 160, 142))); d.line([x - 4, 126, x + 35, 126], fill=rgba((66, 54, 60)))
    for x in (29, 69, 109, 149):                                           # colonnes peintes
        for q in range(8):
            d.line([x - 1 + q, 34, x - 1 + q, 140], fill=rgba(mix((78, 64, 70), (222, 206, 178), math.sin((q + .6) / 8 * math.pi))))
        d.rectangle([x - 3, 30, x + 8, 34], fill=rgba((210, 190, 158))); d.rectangle([x - 3, 140, x + 8, 144], fill=rgba((186, 166, 140)))
    for x in (52, 92, 132):                                                # bannières
        d.polygon([(x - 6, 6), (x + 6, 6), (x + 6, 30), (x, 36), (x - 6, 30)], fill=rgba((120, 26, 44))); d.line([x - 6, 6, x - 6, 30], fill=rgba((176, 50, 60)))
        d.polygon([(x - 3, 20), (x - 4, 13), (x, 17), (x + 4, 13), (x + 3, 20)], fill=rgba(OR))
    im = Image.fromarray(np.array(im)); salir(im, (90, 70, 60), .66, 4, 20, force=.45)
    return im


@lru_cache(None)
def plancher():
    return sol('planches', 60, (150, 98, 62), 5, recul=.9, taille=20)


@lru_cache(None)
def cadre_scene():
    """L'arche dorée, le nez de scène et les coquilles de la rampe (calque transparent)."""
    im = new(W, H)
    b = matiere('platre', W, H, (112, 66, 56), 3); salir(b, (70, 34, 44), .6, 8, 26)
    _coller(im, b, _masque(lambda m: (m.rectangle([0, 0, W, 236], fill=255), m.rectangle([20, 38, 159, 236], fill=0))))
    d = ImageDraw.Draw(im)
    for q in range(9):                                                     # moulure dorée
        c = rgba(mix(OR_D, OR_L, max(0, math.sin((q + .5) / 9 * math.pi) - .18 * (q in (3, 6)))))
        d.line([12 + q, 30 + q, 12 + q, 238], fill=c); d.line([167 - q, 30 + q, 167 - q, 238], fill=c); d.line([12 + q, 30 + q, 167 - q, 30 + q], fill=c)
    for y in range(48, 236, 12):
        for x in (14, 162):
            d.ellipse([x, y, x + 4, y + 4], fill=rgba(OR)); d.point((x + 1, y + 1), fill=rgba((255, 246, 200))); d.point((x + 3, y + 4), fill=rgba(OR_D))
    for x in range(28, 156, 12):
        d.ellipse([x, 32, x + 4, 36], fill=rgba(OR)); d.point((x + 1, 33), fill=rgba((255, 246, 200)))
    # les deux masques, au sommet
    for x, s in ((74, 1), (93, -1)):
        d.polygon([(x - 7, 8), (x + 8, 8), (x + 8, 19), (x + 1, 27), (x, 27), (x - 7, 19)], fill=rgba(OR_D)); d.polygon([(x - 6, 9), (x + 7, 9), (x + 7, 18), (x + 1, 25), (x - 6, 18)], fill=rgba(OR))
        d.line([x - 6, 9, x + 7, 9], fill=rgba(OR_L))
        for ex in (x - 4, x + 2):
            d.rectangle([ex, 13, ex + 3, 14], fill=rgba(INK))
        d.arc([x - 4, 15 if s > 0 else 18, x + 5, 21 if s > 0 else 24], 10 if s > 0 else 190, 170 if s > 0 else 350, fill=rgba(INK))
    nez = matiere('bois', W, 26, (92, 52, 42), 9, taille=13); im.paste(nez, (0, 238)); d = ImageDraw.Draw(im)
    d.rectangle([0, 236, W, 239], fill=rgba(OR)); d.line([0, 236, W, 236], fill=rgba(OR_L)); d.line([0, 240, W, 240], fill=rgba((40, 20, 26)))
    ombrer(im, (0, 241, W, 264), 'bas', .8, 24)
    return im


RAMPE = tuple(range(28, 160, 21))


def rampe_feux(img, k, t):
    """Les lampes au bord de la scène, dans leurs coquilles."""
    d = DR(img)
    for i, x in enumerate(RAMPE):
        v = k * (.94 + .06 * math.sin(t * 9 + i * 2))
        d.pieslice([x - 5, 229, x + 5, 241], 180, 360, fill=rgba(OR_D)); d.arc([x - 5, 229, x + 5, 241], 180, 360, fill=rgba(OR))
        if v > .05:
            glow(img, x, 233, 17, AMBER, .55 * v); d.rectangle([x - 2, 231, x + 2, 233], fill=rgba(mix((120, 80, 50), (255, 246, 210), v)))


@lru_cache(None)
def tetes(seed=0):
    """Deux rangées de spectateurs, de dos, au bas de l'image."""
    im = new(W + 30, 70)
    d = ImageDraw.Draw(im); r = rng(701 + seed)
    for rang, (y, e, c) in enumerate(((22, 21, (44, 26, 40)), (44, 27, (24, 15, 28)))):
        x = -8 + rang * 9
        while x < W + 30:
            h = r.randint(-3, 3)
            w = e * .40
            d.rounded_rectangle([x - w * 1.35, y + h + 9, x + w * 1.35, 80], radius=6, fill=rgba(c))
            d.ellipse([x - w * .72, y + h - 9, x + w * .72, y + h + 11], fill=rgba(c))
            q = r.random()
            if q < .3:
                d.ellipse([x - 4, y + h - 14, x + 4, y + h - 6], fill=rgba(c))
            elif q < .55:
                d.rounded_rectangle([x - w * .85, y + h - 7, x + w * .85, y + h + 16], radius=5, fill=rgba(c))
            d.arc([x - w * .72, y + h - 9, x + w * .72, y + h + 11], 205, 335, fill=rgba(mix(c, AMBER, .55 - .2 * rang)))
            d.arc([x - w * 1.35, y + h + 9, x + w * 1.35, y + h + 24], 215, 325, fill=rgba(mix(c, AMBER, .35 - .12 * rang)))
            x += e + r.randint(-1, 4)
    return im


def scene(t, rideau=1.0, acte=0, acteurs=(), rampe=1.0, spots=1.0, public=True, teinte=AMBER, trone=False, ambiance=(.22, .17, .28), derriere=(), secousse=0.0, extra=()):
    """Le théâtre vu de la salle. rideau 0 = baissé, 1 = levé ; acteurs = fonctions f(img) ; derriere = ce qui passe derrière le décor (ombres)."""
    im = new(W, H, rgba(BLACK))
    im.paste(toile_palais(acte), (0, 36))
    im.paste(plancher(), (0, 206)); ombrer(im, (0, 180, W, 208), 'bas', .4, 24)
    for f in derriere:
        f(im)
    if trone:
        d = ImageDraw.Draw(im)
        d.polygon([(72, 208), (108, 208), (112, 214), (68, 214)], fill=rgba((108, 30, 44))); d.line([72, 208, 108, 208], fill=rgba((176, 60, 66)))
        d.rounded_rectangle([77, 136, 103, 210], radius=4, fill=rgba(OR_D)); d.rounded_rectangle([79, 138, 101, 208], radius=3, fill=rgba(OR)); d.rectangle([82, 146, 98, 186], fill=rgba((126, 22, 44)))
        d.line([79, 140, 79, 206], fill=rgba(OR_L)); d.polygon([(77, 138), (80, 126), (86, 134), (90, 122), (94, 134), (100, 126), (103, 138)], fill=rgba(OR)); d.point([(80, 126), (90, 122), (100, 126)], fill=rgba((255, 250, 210)))
        d.rectangle([75, 176, 81, 180], fill=rgba(OR)); d.rectangle([99, 176, 105, 180], fill=rgba(OR)); d.rectangle([80, 186, 100, 192], fill=rgba((150, 30, 50)))
    for f in acteurs:
        f(im)
    if rideau < 1:
        v = velours(150, 206, 13, 3)
        y = 36 - 200 * ease(rideau) + secousse
        poser(im, v, 15, y)
        if rideau <= 0:
            ombrer(im, (15, 36, 165, 80), 'haut', .5, 36)
    for x, q in ((14, 0), (146, 1)):                                       # pendrillons de côté
        poser(im, velours(20, 206, 8, 11 + q, (122, 18, 38)), x, 34)
    poser(im, lambrequin(146), 17, 36)
    im.alpha_composite(cadre_scene())
    if spots > 0:
        for (x, a) in ((44, .30), (136, -.30)):
            faisceau(im, x, 44, math.pi / 2 - a, 215, .17, teinte, .20 * spots, 5)
    rampe_feux(im, rampe, t)
    ImageDraw.Draw(im).rectangle([0, 262, W, H], fill=rgba((20, 12, 22)))
    if public:
        r = round(math.sin(t * .9) * 1)
        poser(im, tetes(), -14 + r, 252)
    L = [(90, 168, 118, teinte, 1.05 * spots), (90, 222, 104, (255, 190, 120), .85 * rampe, .6), (90, 30, 90, OR_L, .35 * max(spots, rampe), .5), (90, 262, 110, teinte, .5 * rampe, .35)]
    eclairer(im, L + list(extra), ambiance)
    poussieres(im, t, 5, 26, zone=(20, 50, 160, 236))
    return im


def acteur(role, x, y=232, k=1.0, **kw):
    """Fonction à passer dans acteurs=[...] : le comédien, pieds en (x, y)."""
    def f(im):
        spr = comedien(role, **kw)
        ground_shadow(im, x, y, 20, light_x=90)
        poser(im, spr, x - 27, y - 76)
    return f


def table_banquet(im):
    d = ImageDraw.Draw(im)
    d.rectangle([32, 206, 148, 212], fill=rgba((248, 240, 224))); d.rectangle([32, 212, 148, 228], fill=rgba((206, 192, 184)))
    for x in range(34, 148, 8):
        d.line([x, 212, x + 1, 227], fill=rgba((168, 150, 156))); d.line([x + 3, 212, x + 3, 227], fill=rgba((230, 218, 206)))
    d.line([32, 206, 148, 206], fill=rgba((255, 252, 240))); d.line([32, 228, 148, 228], fill=rgba(OR))
    for x in (46, 90, 134):                                                # chandeliers
        d.line([x, 196, x, 207], fill=rgba(OR)); d.line([x - 5, 197, x + 5, 197], fill=rgba(OR_L)); d.rectangle([x - 3, 206, x + 3, 207], fill=rgba(OR_D))
        for q in (-5, 0, 5):
            d.line([x + q, 191, x + q, 196], fill=rgba((248, 240, 220))); d.point([(x + q, 189), (x + q, 190)], fill=rgba((255, 236, 150)))
    for x, c in ((60, (190, 80, 50)), (76, (120, 140, 70)), (106, (170, 100, 60)), (120, (190, 80, 50))):
        d.ellipse([x - 7, 204, x + 7, 209], fill=rgba((196, 190, 196))); d.ellipse([x - 5, 199, x + 5, 207], fill=rgba(c)); d.arc([x - 5, 199, x + 5, 207], 200, 300, fill=rgba(mix(c, (255, 240, 200), .5)))


# ============================================================ la salle, vue depuis la scène
TETES_COL = [(238, 192, 156), (206, 150, 112), (156, 104, 78), (244, 206, 176), (118, 78, 62)]


@lru_cache(None)
def murs_salle():
    im = matiere('papier', W, H, (86, 42, 56), 21, taille=12)
    d = ImageDraw.Draw(im)
    ombrer(im, (0, 0, W, 150), 'haut', .8, 90)
    d.rectangle([0, 58, W, 88], fill=rgba((74, 34, 44)))                    # le balcon
    b = matiere('platre', W, 22, (150, 92, 62), 5); im.paste(b, (0, 62)); d = ImageDraw.Draw(im)
    d.rectangle([0, 60, W, 63], fill=rgba(OR)); d.line([0, 60, W, 60], fill=rgba(OR_L)); d.rectangle([0, 84, W, 86], fill=rgba(OR_D))
    for x in range(8, W, 18):
        d.ellipse([x - 5, 67, x + 5, 80], outline=rgba(OR)); d.point((x, 73), fill=rgba(OR_L))
    ombrer(im, (0, 87, W, 140), 'haut', .75, 44)
    d.rectangle([76, 22, 104, 42], fill=rgba((38, 26, 36))); d.rectangle([82, 26, 98, 37], fill=rgba((230, 214, 170)))              # la cabine
    for x in (20, 146):
        d.rectangle([x - 1, 98, x + 16, 146], fill=rgba((44, 22, 32))); d.rectangle([x + 1, 100, x + 14, 146], fill=rgba((110, 62, 48))); d.line([x + 7, 100, x + 7, 146], fill=rgba((44, 22, 32)))
        d.rectangle([x, 90, x + 15, 96], fill=rgba((26, 70, 54)))
    return im


RANGS = ((132, 9.0, 15), (156, 11.5, 19), (186, 15.0, 25), (224, 19.5, 33), (274, 26.0, 44))


@lru_cache(None)
def _spectateur(e, i, tourne, noir):
    """Un spectateur assis, de face, à plat. e = largeur de tête ; tourne -1, 0, 1 ; noir = seuls les yeux restent."""
    r = rng(i * 131 + 7)
    n = 1
    w, h = int(e * 2.3), int(e * 2.5)
    im = new(w, h); d = ImageDraw.Draw(im)
    p = TETES_COL[r.randrange(5)]; ch = r.choice([(52, 38, 40), (120, 74, 44), (176, 128, 70), (150, 146, 144), (30, 24, 34)]); v = r.choice([(92, 104, 128), (132, 70, 72), (74, 104, 88), (150, 128, 92), (88, 72, 112)])
    if noir:
        p, ch, v = (104, 100, 150), (52, 46, 84), (74, 66, 116)
    cx, cy = w / 2, e * .78
    o = tourne * e * .14
    d.rounded_rectangle([cx - e * .95, cy + e * .62, cx + e * .95, h + 4], radius=int(e * .3), fill=rgba(v))
    d.polygon([(cx - e * .95, cy + e * .9), (cx - e * .55, cy + e * .62), (cx - e * .5, h), (cx - e * .95, h)], fill=rgba(mix(v, (16, 10, 30), .4)))
    d.rectangle([cx - e * .16, cy + e * .4, cx + e * .16, cy + e * .72], fill=rgba(mix(p, (60, 20, 40), .35)))
    longs = r.random() < .45
    if longs:
        d.rounded_rectangle([cx - e * .56, cy - e * .5, cx + e * .56, cy + e * .75], radius=int(e * .3), fill=rgba(mix(ch, (16, 10, 26), .3)))
    d.rounded_rectangle([cx - e * .45, cy - e * .5, cx + e * .45, cy + e * .52], radius=int(e * .34), fill=rgba(p))
    d.rectangle([cx - e * .45, cy - e * .1, cx - e * .32, cy + e * .25], fill=rgba(mix(p, (90, 30, 50), .35)))
    d.pieslice([cx - e * .52, cy - e * .66, cx + e * .52, cy + e * .34], 180, 360, fill=rgba(ch))
    if longs:
        d.rectangle([cx - e * .55, cy - e * .2, cx - e * .42, cy + e * .6], fill=rgba(ch)); d.rectangle([cx + e * .42, cy - e * .2, cx + e * .55, cy + e * .6], fill=rgba(ch))
    q = max(1, round(e * .09))
    for s in (-1, 1):
        x = cx + s * e * .21 + o - q / 2
        d.rectangle([x, cy - q * .4, x + q, cy + q * 1.1], fill=rgba((44, 40, 70) if noir else (30, 24, 40)))
    if not noir:
        d.line([cx - e * .1 + o, cy + e * .32, cx + e * .1 + o, cy + e * .32], fill=rgba(mix(p, (120, 30, 50), .55)), width=max(1, int(e * .06)))
    return outline(im, rgba((14, 10, 22)))


def salle(t, noir=0.0, tourne=None, saute=0.0, faisc=1.0, rouge=0.0, seul_yeux=False):
    """Le public vu de la scène. noir : les lumières baissent ; tourne(i, rang) -> -1, 0, 1 ; saute : ils se bousculent."""
    im = murs_salle().copy()
    d = DR(im)
    yeux = []
    for rang, (y, e, pas) in enumerate(RANGS):
        bras = []
        n = int(W / pas) + 2
        x0 = (W - (n - 1) * pas) / 2 + (pas / 2 if rang % 2 else 0)
        c = mix((60, 16, 32), (124, 26, 44), rang / 4)
        r = rng(rang)
        for j in range(n):
            x = x0 + j * pas; i = rang * 20 + j
            d.rounded_rectangle([x - e * .98, y - e * .10, x + e * .98, y + e * 2.6], radius=int(e * .3), fill=rgba(c)); d.arc([x - e * .98, y - e * .10, x + e * .98, y + e * .9], 200, 340, fill=rgba(mix(c, (255, 170, 140), .35)))
            if r.random() < .92:
                to = tourne(j, rang) if tourne else 0
                s = _spectateur(e, i, to, seul_yeux)
                dx = to * saute * e * .30 + (math.sin(t * 23 + i * 2.1) * saute * 1.6)
                dy = -abs(math.sin(t * 13 + i * 1.3)) * saute * e * .35 + (math.sin(t * 1.3 + i) > .7)
                poser(im, s, x - s.width / 2 + dx, y - e * .75 + dy)
                if saute > .3 and to and rang > 1:                         # il empoigne son voisin
                    r2 = rng(i * 131 + 7); r2.randrange(5); r2.choice(range(5))
                    c_ = (74, 66, 116) if seul_yeux else r2.choice([(92, 104, 128), (132, 70, 72), (74, 104, 88), (150, 128, 92), (88, 72, 112)])
                    h_ = math.sin(t * 9 + i) * e * .10
                    A = (x + dx + to * e * .55, y + dy + e * .62); B = (x + dx + to * e * 1.02, y + dy + e * .30 + h_)
                    bras.append((A, B, max(3, int(e * .30)), c_, (104, 100, 150) if seul_yeux else (222, 168, 132)))
                if seul_yeux and int(t * 1.3 + i * .37) % 6:
                    q = max(1, round(e * .09))
                    for sg in (-1, 1):
                        yeux.append((round(x + dx + sg * e * .21 + to * e * .14 - q / 2), round(y + dy + e * .03 - q * .4), q))
        # (les bras passent devant toute la rangée)
        for A, B, l_, c_, m_ in bras:
            d.line([A, B], fill=rgba((14, 10, 22)), width=l_ + 2); d.line([A, B], fill=rgba(c_), width=l_)
            q = l_ * .62
            d.ellipse([B[0] - q - 1, B[1] - q - 1, B[0] + q + 1, B[1] + q + 1], fill=rgba((14, 10, 22))); d.ellipse([B[0] - q, B[1] - q, B[0] + q, B[1] + q], fill=rgba(m_))
    if faisc > 0:
        faisceau(im, 90, 32, math.pi / 2, 300, .30, (255, 236, 196), .34 * faisc, 7)
    amb = tuple(lerp(a, b, noir) for a, b in zip((.42, .32, .40), (.20, .22, .38)))
    eclairer(im, [(90, 330, 230, AMBER, 1.25 * (1 - noir)), (90, 34, 60, (255, 236, 196), .8 * faisc), (28, 94, 26, (110, 255, 190), .7), (154, 94, 26, (110, 255, 190), .7), (90, 200, 220, (255, 50, 50), rouge)], amb)
    for (x, y, q) in yeux:                                                 # leurs yeux restent allumés dans le noir
        glow(im, x + q / 2, y + q / 2, 3 + 2.4 * q, (190, 214, 255), .5); d.rectangle([x, y, x + q - 1, y + q], fill=rgba((232, 244, 255)))
    poussieres(im, t, 7, 24)
    return im


# ============================================================ la chambre forte de la Fondation
@lru_cache(None)
def coffre_bg():
    im = matiere('metal', W, 236, (92, 108, 126), 17, taille=45, n=9)
    d = ImageDraw.Draw(im)
    im2 = new(W, H); im2.paste(im, (0, 0)); im2.paste(sol('beton', 84, (84, 92, 106), 3), (0, 236))
    d = ImageDraw.Draw(im2)
    salir(im2, (70, 76, 84), .60, 4, 24, (0, 60, W, 236), .7)
    for y in (70, 112, 154):                                               # étagères grillagées, à droite
        d.rectangle([118, y, W, y + 3], fill=rgba((52, 62, 78))); d.line([118, y, W, y], fill=rgba((140, 156, 172)))
        x = 121; r = rng(y)
        while x < W:
            w = r.randint(4, 9); hh = r.randint(17, 29)
            c = r.choice([(150, 126, 92), (112, 40, 46), (72, 88, 104), (176, 160, 126), (64, 56, 76)])
            d.rectangle([x, y - hh, x + w, y - 1], fill=rgba(c)); d.line([x, y - hh, x, y - 1], fill=rgba(mix(c, (255, 244, 220), .35))); d.line([x + w, y - hh, x + w, y - 1], fill=rgba(mix(c, (10, 8, 24), .5)))
            if r.random() < .5:
                d.rectangle([x + 1, y - hh + 5, x + w - 1, y - hh + 9], fill=rgba((236, 230, 214)))
            x += w + 1 + r.randint(0, 2)
    d.rectangle([115, 36, 118, 236], fill=rgba((52, 62, 78))); d.line([115, 36, 115, 236], fill=rgba((150, 166, 182)))
    ombrer(im2, (0, 0, W, 120), 'haut', .7, 70)
    d.rectangle([14, 60, 74, 82], fill=rgba((206, 44, 56))); d.rectangle([16, 62, 72, 80], outline=rgba((250, 236, 230))); im2.alpha_composite(text_img("SCP-701", (255, 244, 238)), (24, 65))
    return im2


def televiseur(im, x, y, contenu=None, t=0.0, allume=1.0, k=1):
    """Un vieux poste cathodique et son magnétoscope (écran 56x42). contenu = image à montrer."""
    d = DR(im)
    d.rounded_rectangle([x, y, x + 76, y + 60], radius=4, fill=rgba(OUT[:3])); d.rounded_rectangle([x + 1, y + 1, x + 75, y + 59], radius=4, fill=rgba((74, 66, 70))); d.line([x + 4, y + 2, x + 72, y + 2], fill=rgba((140, 128, 126)))
    d.rounded_rectangle([x + 4, y + 5, x + 63, y + 50], radius=4, fill=rgba((26, 22, 32)))
    if allume > 0 and contenu is not None:
        e = contenu.convert("RGBA").resize((56, 42), Image.BILINEAR)
        im.paste(e, (int(x + 6), int(y + 7))); fx.crt(im, (int(x + 6), int(y + 7), int(x + 61), int(y + 48)), t)
    else:
        d.rounded_rectangle([x + 6, y + 7, x + 61, y + 48], radius=3, fill=rgba((20, 24, 34))); d.line([x + 10, y + 10, x + 22, y + 10], fill=rgba((70, 80, 98)))
    d.ellipse([x + 66, y + 10, x + 72, y + 16], fill=rgba((40, 34, 40))); d.ellipse([x + 66, y + 21, x + 72, y + 27], fill=rgba((40, 34, 40)))
    for q in range(33, 48, 3):
        d.line([x + 66, y + q, x + 72, y + q], fill=rgba((34, 28, 36)))
    d.rectangle([x + 4, y + 61, x + 72, y + 72], fill=rgba(OUT[:3])); d.rectangle([x + 5, y + 61, x + 71, y + 71], fill=rgba((52, 52, 62))); d.rectangle([x + 10, y + 64, x + 40, y + 67], fill=rgba((16, 14, 22)))
    d.rectangle([x + 48, y + 64, x + 60, y + 67], fill=rgba((20, 60, 50) if allume else (24, 24, 30))); d.point((x + 66, y + 66), fill=rgba((255, 60, 60) if int(t * 2) % 2 else (90, 24, 30)))


def coffre(t, contenu=None, ecran=1.0, lampe=1.0, acteurs=(), ombre=None, livre=True, ambiance=(.24, .27, .38), rideau=None):
    """La chambre forte : une table d'acier, un poste cathodique, le livre sous sa cloche de verre, une lampe qui se balance."""
    im = coffre_bg().copy()
    if ombre is not None:
        o = silhouette(visiteur(haut=1.55), (10, 8, 18), int(170 * ombre)); poser(im, o, 40, 66)
    if rideau is not None:
        poser(im, velours(150, 206, 13, 3), 15, 36 - 200 * ease(rideau)); poser(im, lambrequin(W), 0, 0)
    d = DR(im)
    tb = matiere('metal', 116, 9, (122, 136, 150), 8, taille=60)
    d.rectangle([12, 214, 16, 268], fill=rgba((44, 52, 66))); d.rectangle([116, 214, 120, 268], fill=rgba((44, 52, 66)))
    d.rectangle([7, 204, 125, 215], fill=rgba(OUT[:3])); im.paste(tb, (8, 205)); d.line([8, 205, 123, 205], fill=rgba((206, 220, 232)))
    televiseur(im, 12, 132, contenu, t, ecran)
    if livre:
        x = 98
        d.rectangle([x - 1, 198, x + 21, 204], fill=rgba((92, 50, 42))); d.line([x - 1, 198, x + 21, 198], fill=rgba((150, 92, 70)))
        d.rectangle([x + 3, 190, x + 17, 197], fill=rgba((112, 34, 40))); d.rectangle([x + 4, 192, x + 17, 195], fill=rgba((236, 222, 190))); d.line([x + 3, 190, x + 17, 190], fill=rgba((176, 72, 66)))
        d.pieslice([x, 172, x + 20, 196], 180, 360, fill=(190, 226, 246, 46)); d.rectangle([x, 184, x + 20, 198], fill=(190, 226, 246, 46)); d.arc([x, 172, x + 20, 196], 180, 360, fill=(226, 244, 255, 190)); d.line([x, 184, x, 198], fill=(226, 244, 255, 150)); d.line([x + 20, 184, x + 20, 198], fill=(226, 244, 255, 110)); d.line([x + 4, 180, x + 4, 192], fill=(255, 255, 255, 150))
    for f in acteurs:
        f(im)
    lx = 90 + 9 * math.sin(t * 1.3)
    d = DR(im); d.line([90, 0, lx, 40], fill=rgba((30, 30, 40))); d.polygon([(lx - 4, 38), (lx + 4, 38), (lx + 13, 48), (lx - 13, 48)], fill=rgba((52, 74, 72))); d.line([lx - 13, 48, lx + 13, 48], fill=rgba((110, 146, 138)))
    d.rectangle([lx - 5, 48, lx + 5, 50], fill=rgba((255, 244, 206) if lampe > .3 else (80, 76, 70)))
    if lampe > 0:
        faisceau(im, lx, 49, math.pi / 2 - .04 * math.sin(t * 1.3), 230, .44, (255, 236, 190), .20 * lampe, 9)
    reflet(im, 270, .20)
    fl = .9 + .1 * math.sin(t * 31) * math.sin(t * 7)
    eclairer(im, [(lx, 96, 170, (255, 232, 186), 1.0 * lampe), (46, 160, 84, ECRAN, .75 * ecran * fl), (lx, 262, 90, (255, 232, 186), .45 * lampe, .4)], ambiance)
    poussieres(im, t, 3, 26)
    return im


@lru_cache(None)
def porte_bg():
    """La porte de la chambre forte, dans son couloir de béton."""
    im = matiere('beton', W, 250, (108, 116, 126), 31, taille=44)
    b = new(W, H); b.paste(im, (0, 0)); b.paste(sol('carrelage', 72, (92, 102, 112), 7), (0, 248))
    salir(b, (70, 74, 66), .62, 8, 26, (0, 0, W, 250), .7); fissures(b, 4, 6, (0, 40, 60, 240)); ombrer(b, (0, 0, W, 250), 'haut', .7, 80)
    d = ImageDraw.Draw(b)
    d.rectangle([70, 78, 172, 250], fill=rgba((34, 40, 52)))
    b.paste(matiere('metal', 94, 168, (126, 140, 154), 12, taille=47, n=9), (74, 82)); d = ImageDraw.Draw(b)
    for y in (84, 246):
        d.line([74, y, 167, y], fill=rgba((206, 218, 228) if y < 100 else (50, 58, 72)))
    for x in range(74, 168, 12):
        d.polygon([(x, 98), (x + 6, 90), (x + 12, 90), (x + 6, 98)], fill=rgba((226, 184, 52)))
    d.rectangle([68, 60, 174, 76], fill=rgba((26, 30, 40))); b.alpha_composite(text_img("ARCHIVE SCELLÉE", (236, 214, 120)), (77, 62))
    d.rectangle([66, 78, 70, 250], fill=rgba((66, 76, 92))); d.rectangle([170, 78, 174, 250], fill=rgba((66, 76, 92)))
    return b


def porte(t, fermees=0, x=120, acteurs=(), force=1.0):
    im = porte_bg().copy(); d = DR(im)
    L = [(118, 60, 150, (255, 236, 200), 1.05 * force), (30, 60, 80, COLD, .6), (56, 250, 74, (255, 232, 196), .75 * force, .7)]
    for i, y in enumerate((122, 164, 206)):
        ok = i < fermees
        d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=rgba((36, 42, 54))); d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=rgba((150, 162, 174))); d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=rgba((96, 108, 124)))
        d.arc([x - 15, y - 15, x + 15, y + 15], 190, 290, fill=rgba((232, 242, 250)))
        a = math.radians(90 if ok else 0) + .02
        for q in range(4):
            aa = a + q * math.pi / 2 + math.pi / 4
            d.line([x, y, x + math.cos(aa) * 13, y + math.sin(aa) * 13], fill=rgba((206, 216, 226)), width=2)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=rgba((52, 60, 74))); d.line([x - 1, y - 2, x + 1, y - 2], fill=rgba((180, 196, 210)))
        d.rectangle([x + 19, y - 5, x + (40 if ok else 31), y + 5], fill=rgba((36, 42, 54))); d.rectangle([x + 20, y - 3, x + (40 if ok else 30), y + 3], fill=rgba((196, 206, 216))); d.line([x + 20, y - 3, x + (39 if ok else 30), y - 3], fill=rgba((244, 250, 255)))
        c = (255, 62, 62) if ok else (96, 236, 150)
        d.rectangle([x - 30, y - 3, x - 24, y + 3], fill=rgba((24, 24, 34))); d.rectangle([x - 29, y - 2, x - 25, y + 2], fill=rgba(c)); L.append((x - 27, y, 26, c, .9))
    for f in acteurs:
        f(im)
    reflet(im, 250, .34)
    eclairer(im, L, (.34, .38, .50))
    for i, y in enumerate((122, 164, 206)):
        glow(im, x - 27, y, 12, (255, 62, 62) if i < fermees else (96, 236, 150), .5)
    poussieres(im, t, 9, 20)
    return im


# ============================================================ la répétition, au lycée
@lru_cache(None)
def repetition_bg():
    im = new(W, H); im.paste(matiere('brique', W, 236, (150, 104, 84), 14, taille=7), (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 150, W, 236], fill=None)
    a = np.array(im); a[168:236, :, :3] = (a[168:236, :, :3] * np.array((.55, .78, .80))).astype(np.uint8); im = Image.fromarray(a); d = ImageDraw.Draw(im)    # soubassement peint
    d.line([0, 167, W, 167], fill=rgba((54, 60, 66)))
    for x in (12, 74, 136):                                                # hautes fenêtres
        d.rectangle([x - 3, 25, x + 33, 91], fill=rgba((70, 60, 64))); d.rectangle([x, 28, x + 30, 88], fill=rgba((190, 214, 226))); im.paste(dither_grad(31, 61, [(0, (150, 190, 220)), (1, (240, 236, 214))], 8), (x, 28))
        d = ImageDraw.Draw(im); d.line([x + 15, 28, x + 15, 88], fill=rgba((70, 60, 64)), width=2); d.line([x, 48, x + 30, 48], fill=rgba((70, 60, 64))); d.line([x, 68, x + 30, 68], fill=rgba((70, 60, 64))); d.rectangle([x - 5, 91, x + 35, 94], fill=rgba((206, 190, 168)))
    # château en carton-pâte, à moitié peint
    m = _masque(lambda q: (q.rectangle([96, 142, 172, 238], fill=255), q.rectangle([92, 120, 116, 238], fill=255), q.rectangle([152, 128, 176, 238], fill=255), [q.rectangle([92 + i * 9, 114, 97 + i * 9, 121], fill=255) for i in range(3)], [q.rectangle([152 + i * 9, 122, 157 + i * 9, 129], fill=255) for i in range(3)]))
    c = new(W, H); _coller(c, matiere('pierre', W, H, (158, 156, 162), 5, taille=9), m); cd = ImageDraw.Draw(c)
    _coller(c, matiere('platre', W, H, (190, 158, 112), 2), _masque(lambda q: (q.polygon([(140, 238), (150, 190), (152, 128), (176, 128), (176, 238)], fill=255), q.rectangle([161, 100, 169, 127], fill=0))))
    cd.pieslice([118, 176, 150, 210], 180, 360, fill=rgba((36, 28, 40))); cd.rectangle([118, 193, 150, 238], fill=rgba((36, 28, 40))); cd.rectangle([101, 138, 107, 154], fill=rgba((36, 28, 40)))
    im.alpha_composite(outline(c))
    im.paste(sol('planches', 84, (166, 116, 74), 8, recul=.9, taille=22), (0, 236)); d = ImageDraw.Draw(im)
    # portant à costumes
    d.line([6, 150, 72, 150], fill=rgba((180, 190, 200)), width=2); d.line([8, 150, 8, 240], fill=rgba((120, 130, 142)), width=2); d.line([70, 150, 70, 240], fill=rgba((120, 130, 142)), width=2)
    for i, cc in enumerate(((150, 34, 48), (60, 128, 108), (56, 78, 140), (120, 66, 138), (176, 122, 52), (70, 60, 74))):
        x = 14 + i * 9
        d.line([x, 147, x, 153], fill=rgba((210, 216, 224))); d.polygon([(x - 5, 156), (x, 152), (x + 5, 156), (x + 6, 214 - i % 3 * 7), (x - 6, 214 - i % 3 * 7)], fill=rgba(cc)); d.line([x - 5, 157, x - 6, 212 - i % 3 * 7], fill=rgba(mix(cc, (20, 10, 30), .5))); d.line([x + 3, 157, x + 4, 210 - i % 3 * 7], fill=rgba(mix(cc, (255, 240, 220), .3)))
    ombrer(im, (0, 0, W, 236), 'haut', .45, 60)
    return im


def repetition(t, acteurs=()):
    im = repetition_bg().copy()
    for f in acteurs:
        f(im)
    for x in (27, 89, 151):
        faisceau(im, x, 40, math.pi / 2 + .28, 270, .10, (255, 240, 204), .34, 13)
    eclairer(im, [(70, 60, 190, (255, 240, 210), .85), (80, 262, 110, (255, 226, 176), .7, .45)], (.44, .42, .50))
    poussieres(im, t, 12, 40)
    return im


def acteur_libre(role, x, y=262, **kw):
    def f(im):
        ground_shadow(im, x, y, 22, light_x=150)
        poser(im, comedien(role, **kw), x - 27, y - 76)
    return f


# ============================================================ les pages
@lru_cache(None)
def papier(seed=1, neuf=False):
    """Une feuille posée sur un bois sombre."""
    im = matiere('bois', W, H, (84, 52, 44), 6, taille=30); d = DR(im)
    p = [(12, 26), (168, 22), (171, 296), (15, 300)]
    d.polygon([(x + 5, y + 6) for x, y in p], fill=(6, 4, 10, 150))
    c = (240, 236, 226) if neuf else (222, 200, 156)
    v = np.clip(.72 + (bruit(W, H, 40, seed, 3) - .5) * (.16 if neuf else .42) + (bruit(W, H, 3, seed + 1, 1) - .5) * .05, 0, .99).astype(np.float32)
    f = en_couleurs(v, c, 9, eclat=.7)
    if not neuf:
        salir(f, (142, 98, 58), .66, seed + 3, 24, force=.5)
        for cote in ('haut', 'bas', 'gauche', 'droite'):
            ombrer(f, (12, 24, 171, 298), cote, .30, 20)
    _coller(im, f, _masque(lambda m: m.polygon(p, fill=255)))
    d.line([p[0], p[1]], fill=rgba((255, 248, 226)))
    return im


def couronne_encre(d, cx, cy, s, c, p=None):
    """La gravure : une couronne, à l'encre."""
    pts = [(-13, 8), (-15, -7), (-8, 0), (-4, -11), (0, -2), (4, -11), (8, 0), (15, -7), (13, 8)]
    d.polygon([(cx + x * s, cy + y * s) for x, y in pts], fill=c)
    d.rectangle([cx - 13 * s, cy + 9 * s, cx + 13 * s, cy + 12 * s], fill=c)


@lru_cache(None)
def _page_titre():
    im = papier(3).copy(); d = DR(im)
    E = (46, 32, 38)
    d.rectangle([24, 38, 158, 284], outline=rgba(E)); d.rectangle([27, 41, 155, 281], outline=rgba((120, 86, 66)))
    for (s, y, k) in (("LA", 50, 1), ("TRAGÉDIE", 62, 2), ("DU ROI", 90, 2)):
        ti = text_img(s, E, scale=k); im.alpha_composite(ti, ((W - ti.width) // 2 + 1, y))
    d.rectangle([48, 116, 134, 133], fill=rgba((14, 12, 20))); d.line([49, 117, 133, 117], fill=rgba((52, 48, 62)))                       # le mot noirci par la Fondation
    couronne_encre(d, 91, 166, 1.9, rgba(E))
    for x in (76, 91, 106):
        d.ellipse([x - 2, 176, x + 2, 180], fill=rgba((206, 178, 136)))
    for q in range(-26, 28, 4):
        d.line([91 + q, 186, 91 + q, 187], fill=rgba((206, 178, 136)))
    for y in (198, 201):
        d.line([44, y, 138, y], fill=rgba((90, 62, 54)))
    im.alpha_composite(text_img("PAR", E), (46, 210)); d.line([68, 219, 134, 219], fill=rgba((120, 86, 66)))
    ti = text_img("1640", E, scale=3); im.alpha_composite(ti, ((W - ti.width) // 2 + 1, 236))
    return im


def page_titre(t):
    im = _page_titre().copy()
    eclairer(im, [(92 + 12 * math.sin(t * 1.2), 150, 175, (255, 224, 168), 1.2)], (.20, .18, .28))
    return im


def portrait_efface(t, k):
    """Le portrait de l'éditeur, dans son cadre ; k 0..1 : il s'efface, le cadre reste vide."""
    im = matiere('papier', W, H, (74, 66, 58), 9, taille=16).copy() if False else _mur_portrait().copy()
    p = _editeur().copy()
    a = np.array(p)
    seuil = bruit(W, H, 13, 5, 3) * .8 + BAYER[np.arange(H) % 4][:, np.arange(W) % 4] * .2
    m = np.asarray(_masque(lambda q: q.ellipse([34, 66, 146, 226], fill=255))) > 0
    a[:, :, 3] = np.where(m & (seuil > k * 1.12 - .06), 255, 0)
    im.alpha_composite(Image.fromarray(a))
    d = DR(im)
    for q in range(9):
        c = rgba(mix(OR_D, OR_L, max(0, math.sin((q + .5) / 9 * math.pi)) * .85))
        d.ellipse([33 - q, 65 - q, 147 + q, 227 + q], outline=c, width=2)
    d.rounded_rectangle([52, 244, 128, 262], radius=2, fill=rgba(OR_D)); d.rounded_rectangle([53, 245, 127, 261], radius=2, fill=rgba((66, 30, 30))); d.line([54, 245, 126, 245], fill=rgba(OR_L)); d.line([54, 261, 126, 261], fill=rgba(OR))
    s = text_img("ÉDITEUR", (255, 240, 200)); b = np.array(s); b[:, :, 3] = (b[:, :, 3] * (1 - .85 * k)).astype(np.uint8); im.alpha_composite(Image.fromarray(b), (70, 247))
    eclairer(im, [(90, 90, 150, (255, 222, 170), 1.25 - .35 * k), (90, 254, 62, (255, 226, 180), 1.1 - .4 * k, .6)], (.24, .20, .28))
    return im


@lru_cache(None)
def _mur_portrait():
    im = matiere('papier', W, H, (66, 84, 78), 9, taille=16); d = DR(im)
    d.line([90, 0, 60, 62], fill=rgba((40, 30, 34))); d.line([90, 0, 120, 62], fill=rgba((40, 30, 34)))
    d.ellipse([28, 66, 162, 244], fill=(8, 6, 14, 130))
    im.paste(matiere('platre', W, H, (54, 44, 44), 3), (0, 0), _masque(lambda q: q.ellipse([34, 66, 146, 226], fill=255)))
    return im


def fraise_gp(img, cx, cy, rx=62, ry=17):
    """Une fraise (grand col plissé) sous un visage en gros plan."""
    im = new(W // 2, H // 2); d = ImageDraw.Draw(im)
    cx, cy, rx, ry = cx / 2, cy / 2, rx / 2, ry / 2
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=rgba((240, 234, 222)))
    d.pieslice([cx - rx, cy - ry, cx + rx, cy + ry], 0, 180, fill=rgba((206, 198, 200)))
    for i in range(27):
        a = math.pi * i / 26
        x1, y1 = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        d.line([cx + math.cos(a) * rx * .55, cy + math.sin(a) * ry * .30, x1, y1], fill=rgba((150, 140, 156) if i % 2 else (255, 252, 244)))
    im = outline(im)
    img.alpha_composite(im.resize((W, H), Image.NEAREST))


def couronne_gp(img, cx, cy, s=1.0):
    im = new(W // 2, H // 2); d = ImageDraw.Draw(im); cx /= 2; cy /= 2
    pts = [(-25, 6), (-28, -14), (-17, -4), (-10, -21), (0, -6), (10, -21), (17, -4), (28, -14), (25, 6)]
    d.polygon([(cx + x * s, cy + y * s) for x, y in pts], fill=rgba(OR)); d.polygon([(cx + x * s, cy + y * s) for x, y in ((-25, 6), (-28, -14), (-20, -6), (-19, 6))], fill=rgba(OR_D))
    d.polygon([(cx + 10 * s, cy - 21 * s), (cx + 17 * s, cy - 4 * s), (cx + 12 * s, cy - 2 * s)], fill=rgba(OR_L))
    d.rectangle([cx - 25 * s, cy + 4 * s, cx + 25 * s, cy + 9 * s], fill=rgba((232, 188, 92))); d.line([cx - 25 * s, cy + 4 * s, cx + 25 * s, cy + 4 * s], fill=rgba(OR_L)); d.line([cx - 25 * s, cy + 9 * s, cx + 25 * s, cy + 9 * s], fill=rgba(OR_D))
    for x, c in ((-16, RED), (0, (90, 180, 220)), (16, RED)):
        d.rectangle([cx + x * s - 1, cy + 5.5 * s, cx + x * s + 1, cy + 7.5 * s], fill=rgba(c))
    for x, y in ((-28, -14), (-10, -21), (10, -21), (28, -14)):
        d.rectangle([cx + x * s - 1, cy + y * s - 2, cx + x * s + 1, cy + y * s], fill=rgba(OR_L))
    img.alpha_composite(outline(im).resize((W, H), Image.NEAREST))


@lru_cache(None)
def _editeur():
    im = closeup(None, 0.0, 'calme', light='chaud', shot=(40, 88, 142), yaw=.4, blink=False, derive=0, **EDITEUR)
    fraise_gp(im, 88, 196, 54, 16)
    g = np.asarray(im.convert('L')).astype(np.float32) / 255
    return en_couleurs(np.clip(g * 1.2 + .06, 0, .99), (166, 134, 92), 7, eclat=.6)


@lru_cache(None)
def _mots():
    """La page du texte : (réplique, position d'origine, position d'arrivée)."""
    r = rng(1640); out = []
    for rep, y in enumerate(range(66, 272, 14)):
        x = 26
        while x < 146:
            w = r.randint(7, 19)
            if x + w > 158:
                break
            mot = new(w, 7); d = ImageDraw.Draw(mot)
            pts = [(q, 3 + round(1.8 * math.sin(q * 1.15 + r.random() * .6 + rep)) - (2 if (q + rep) % 6 == 0 else 0)) for q in range(w)]
            d.line(pts, fill=rgba((46, 40, 62)))
            out.append([mot, x, y, x, y]); x += w + 4
    idx = list(range(len(out))); r.shuffle(idx)
    for a, b in zip(out, idx):
        a[3], a[4] = 26 + (out[b][1] - 26) * .96, out[b][2]
    return out


def page_texte(t, k):
    """Le texte de la pièce ; k 0..1 : les mots se décollent, changent de place, se reposent."""
    im = papier(11, True).copy(); d = DR(im)
    im.alpha_composite(text_img("ACTE I", (150, 34, 48), scale=2), (28, 34))
    e = math.sin(clamp(k) * math.pi)
    for i, (mot, x0, y0, x1, y1) in enumerate(_mots()):
        q = ease(clamp(k * 1.5 - (i % 11) * .045))
        x, y = lerp(x0, x1, q) + math.sin(q * math.pi) * 9 * math.sin(i * 2.1), lerp(y0, y1, q) - math.sin(q * math.pi) * (5 + i % 7)
        if 0 < q < 1:
            a = np.array(mot); a[a[:, :, 3] > 0, :3] = mix((46, 40, 62), (190, 30, 48), math.sin(q * math.pi)); mot2 = Image.fromarray(a)
            sh = silhouette(mot, (20, 10, 20), 60); poser(im, sh, x + 2, y + 5)
            poser(im, mot2, x, y)
        else:
            poser(im, mot, x, y)
    eclairer(im, [(96, 140, 180, (255, 236, 200), 1.15 - .2 * e)], (.30, .28, .36))
    return im


NOMS = ("GONZALO, LE ROI", "ISABELLA, LA REINE", "ANTONIO", "ALINDA", "FRANCISCO", "CORNARI")


def distribution(t, n=0):
    """La liste des personnages ; n = lettres déjà écrites sur la dernière ligne."""
    im = papier(23, True).copy(); d = DR(im)
    ti = text_img("PERSONNAGES", (150, 34, 48), scale=2); im.alpha_composite(ti, ((W - ti.width) // 2 + 1, 40)); d.line([28, 66, 154, 66], fill=rgba((120, 100, 110)))
    for i, s in enumerate(NOMS):
        im.alpha_composite(text_img(s, (46, 40, 62)), (32, 80 + i * 20)); d.point([(27, 88 + i * 20), (28, 88 + i * 20), (27, 87 + i * 20), (28, 87 + i * 20)], fill=rgba((46, 40, 62)))
    d.line([28, 206, 154, 206], fill=rgba((196, 188, 184)))
    if n > 0:
        a = "LE DOCTEUR"[:min(n, 10)]; b = "PIXEL"[:max(0, n - 10)]
        im.alpha_composite(text_img(a, (150, 14, 34), scale=2), (32, 212))
        if b:
            im.alpha_composite(text_img(b, (150, 14, 34), scale=2), (32, 236))
        r = rng(4)
        for i in range(min(n, 15)):                                        # l'encre est encore fraîche
            x = 36 + (i % 10) * 12; y = 233 if i < 10 else 257
            if r.random() < .6:
                d.line([x, y - 3, x, y - 3 + min(9, (t * 3 + i) % 11)], fill=rgba((150, 14, 34)))
    eclairer(im, [(92 + 10 * math.sin(t * 1.2), 150, 176, (255, 228, 180), 1.2)], (.22, .20, .30))
    return im


# ============================================================ le poignard
@lru_cache(None)
def _poignard(cote):
    """Une main gantée tend un long poignard ; de l'autre côté, la main ouverte du comédien. Dessin en pixels de 2."""
    im = new(150, 160); d = ImageDraw.Draw(im); lame = d
    N, N1, N2 = (24, 18, 34), (44, 36, 60), (76, 66, 96)
    d.polygon([(0, 58), (26, 70), (34, 80), (32, 96), (22, 104), (0, 122)], fill=rgba(N)); d.line([(0, 60), (26, 71), (33, 80)], fill=rgba(N2)); d.line([(0, 84), (24, 86)], fill=rgba(N1)); d.line([(0, 104), (24, 96)], fill=rgba(N1))
    # la lame
    d.polygon([(48, 78), (79, 47), (84, 43), (82, 49), (54, 84)], fill=rgba((206, 218, 230))); d.polygon([(51, 81), (83, 44), (82, 49), (54, 84)], fill=rgba((126, 142, 164))); d.line([(50, 78), (81, 46)], fill=rgba((255, 255, 255)))
    d.polygon([(40, 72), (44, 69), (60, 85), (57, 89)], fill=rgba(OR)); d.line([(43, 70), (59, 85)], fill=rgba(OR_L)); d.rectangle([39, 70, 42, 73], fill=rgba(OR_D)); d.rectangle([57, 86, 61, 90], fill=rgba(OR_D))
    d.polygon([(46, 78), (51, 83), (32, 102), (27, 97)], fill=rgba((92, 34, 40)))
    for q in range(4):
        d.line([31 + q * 5, 93 - q * 5, 36 + q * 5, 98 - q * 5], fill=rgba((150, 74, 60)))
    d.ellipse([24, 96, 33, 105], fill=rgba(OR)); d.rectangle([27, 99, 29, 101], fill=rgba(RED)); d.point((26, 98), fill=rgba(OR_L))
    for i, (x, y) in enumerate(((30, 80), (33, 85), (32, 91), (28, 95))):                                # les doigts gantés
        d.rounded_rectangle([x, y, x + 13 - i, y + 5], radius=2, fill=rgba(N1)); d.line([x + 2, y, x + 11 - i, y], fill=rgba(N2)); d.line([x + 1, y + 5, x + 11 - i, y + 5], fill=rgba((12, 8, 18)))
    d.polygon([(22, 72), (34, 74), (44, 80), (42, 84), (32, 82), (24, 80)], fill=rgba(N1)); d.line([(23, 72), (34, 74), (43, 80)], fill=rgba(N2))
    if cote == 'gauche':
        return outline(im).resize((300, H), Image.NEAREST)
    im = new(150, 160); d = ImageDraw.Draw(im)                              # la main du comédien, sa manche sort du cadre
    d.polygon([(150, 92), (90, 104), (74, 108), (68, 118), (74, 130), (90, 138), (150, 160)], fill=rgba((56, 78, 140))); d.line([(74, 108), (69, 118), (74, 130)], fill=rgba((206, 176, 96)), width=2)
    d.polygon([(72, 108), (62, 106), (56, 112), (58, 122), (68, 126), (73, 128)], fill=rgba(PEAU)); d.polygon([(58, 118), (68, 122), (73, 128), (68, 126), (58, 122)], fill=rgba(PEAU_D))
    for i, (x0, y0, x1, y1) in enumerate(((62, 107, 50, 98), (58, 110, 44, 104), (57, 114, 43, 111), (58, 119, 46, 118))):
        d.line([x0, y0, x1, y1], fill=rgba((116, 62, 58)), width=6); d.line([x0, y0, x1, y1], fill=rgba(PEAU), width=4); d.line([x0, y0 - 1, x1, y1 - 1], fill=rgba((255, 222, 190)))
    d.line([68, 107, 62, 97], fill=rgba((116, 62, 58)), width=6); d.line([68, 107, 62, 97], fill=rgba(PEAU), width=4)
    return outline(im).resize((300, H), Image.NEAREST)


def poignard(t, tt):
    im = fx.flouter(scene(t, acte=3, ambiance=(.16, .12, .24)), 4)
    k = ease_out(tt / .45)
    poser(im, _poignard('droite'), 50 * (1 - ease_out((tt - .1) / .5)), 6 + 1.2 * math.sin(tt * 2.2))
    poser(im, _poignard('gauche'), -70 * (1 - k), 6 + 1.5 * math.sin(tt * 3))
    u = (tt - .45) / .5
    if 0 < u < 1:                                                          # un éclat court sur la lame
        x, y = lerp(100, 164, u), lerp(160, 96, u)
        glow(im, x, y, 24, (255, 255, 255), .9 * math.sin(u * math.pi)); d = DR(im)
        d.line([x - 12, y, x + 12, y], fill=(255, 255, 255, 230)); d.line([x, y - 12, x, y + 12], fill=(255, 255, 255, 230))
    return im


# ============================================================ l'écran
def neige(t, w=W, h=H, k=1.0):
    r = np.random.RandomState(int(t * 30) % 997)
    g = r.rand((h + 1) // 2, (w + 1) // 2)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)[:h, :w]
    g = g * (.65 + .35 * np.sin(np.arange(h) / 9 + t * 8)[:, None])
    a = np.full((h, w, 4), 255, np.uint8)
    a[:, :, :3] = np.clip(np.stack([g * 190 + 14, g * 206 + 18, g * 220 + 26], 2) * k, 0, 255)
    return Image.fromarray(a)


def bande(img, t, heure, layer=None):
    """Aspect de la cassette : lignes, bavures, horodatage."""
    a = np.array(img).astype(np.float32)
    a[:, :, 0] = np.roll(a[:, :, 0], 1, 1); a[:, :, 2] = np.roll(a[:, :, 2], -1, 1)
    a[::2, :, :3] *= .88
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    b = int(t * 47) % (H + 60) - 30
    if 0 < b < H - 8:
        z = np.array(im); z[b:b + 6] = np.clip(np.roll(z[b:b + 6], 5, 1).astype(int) + 26, 0, 255); im = Image.fromarray(z.astype(np.uint8))
    if layer is not None:
        paste(layer, text_img(heure, (236, 244, 240), shadow=(10, 10, 20)), 10, 298)
        if int(t * 2) % 2:
            DR(layer).ellipse([160, 302, 166, 308], fill=rgba((255, 60, 60)))
    return im


@lru_cache(None)
def _ecran_noir_bg():
    im = matiere('platre', W, H, (62, 54, 60), 4); d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 22, 177, 290], radius=22, fill=rgba((18, 14, 22))); d.line([24, 20, 156, 20], fill=rgba((132, 118, 122)))
    v = en_couleurs(np.clip(.36 - .20 * np.hypot((np.mgrid[0:H, 0:W][1] - 90) / 90, (np.mgrid[0:H, 0:W][0] - 150) / 150), .02, .9).astype(np.float32), (46, 66, 86), 8, sombre=(8, 8, 16))
    _coller(im, v, _masque(lambda q: q.rounded_rectangle([9, 30, 170, 282], radius=18, fill=255)))
    return im


def ecran_noir(t, tt, k):
    """La télé éteinte : le verre noir reflète le docteur. Puis quelque chose, derrière lui (k 0..1)."""
    im = _ecran_noir_bg().copy()
    lay = new(W, H)
    v = _visiteur().resize((144, 269), Image.NEAREST)
    if k > 0:
        a = np.array(v).astype(np.float32); a[:, :, :3] = a[:, :, :3] * .62 + np.array((10, 16, 24)); a[:, :, 3] *= .95 * k
        poser(lay, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 58, 44 + 3 * math.sin(t))
    q = quart((tt - 1.35) / .25)
    with BOUCHE_PEUR:
        f = face.visage(scale=37, w=W, h=H, ox=62, oy=196, yaw=.30, regard=(lerp(-.02, .34, q), .0), paupieres=lerp(.9, 1.2, q), **peur(q), lumiere=(.5, .5, .8), ambiance=.24, force=.42, teinte=((.5, .6, .8), (.8, .95, 1.1)))
    lay.alpha_composite(f)
    a = np.array(lay); m = np.asarray(_masque(lambda q: q.rounded_rectangle([9, 30, 170, 282], radius=18, fill=255))) > 0
    a[~m, 3] = 0; a[:, :, 3] = (a[:, :, 3] * .86).astype(np.uint8)
    im.alpha_composite(Image.fromarray(a))
    d = DR(im)
    d.polygon([(22, 40), (62, 34), (26, 120), (16, 130), (14, 60)], fill=(200, 224, 246, 26)); d.line([(24, 38), (70, 33)], fill=(220, 236, 250, 90))
    if tt < .35:                                                           # le point blanc de l'écran qui meurt
        q = 1 - tt / .35
        glow(im, 90, 156, 60 * q, (230, 246, 255), .9); d.rectangle([90 - 70 * q, 155, 90 + 70 * q, 157], fill=rgba((250, 254, 255)))
    return im


# ============================================================ la fin : trois scènes, des écrans, un lycée
def trois_scenes(t, k):
    """Trois représentations. Sur la troisième, les lumières changent (k 0..1)."""
    im = new(W, H, rgba((14, 10, 18)))
    A = [scene(t, acte=0, acteurs=[acteur('alinda', 64, t=t, bras='declame'), acteur('antonio', 116, t=t, sens=-1)]),
         scene(t + 2, acte=2, acteurs=[acteur('noble', 66, t=t, bras='declame'), acteur('reine', 116, t=t + 1, sens=-1)])]
    if k <= 0:
        A.append(scene(t + 4, acte=1, acteurs=[acteur('valet', 62, t=t, bras='coupe'), acteur('roi', 114, t=t, sens=-1, bras='declame')]))
    else:
        A.append(scene(t + 4, acte=3, spots=0, rampe=.25, teinte=(255, 60, 60), ambiance=(.30, .06, .10), acteurs=[lambda i: poser(i, visiteur(haut=.78), 67, 232 - 86)], extra=[(90, 170, 100, (255, 40, 50), 1.3)]))
    d = DR(im)
    for i, a in enumerate(A):
        y = 9 + i * 103
        d.rectangle([9, y - 2, 170, y + 97], fill=rgba(OR_D if i < 2 or k <= 0 else (120, 20, 36))); im.paste(a.crop((12, 142, 168, 236)), (12, y + 1))
        q = clamp((t - .15 - i * .5) / .12)                                # elles s'allument l'une après l'autre
        if q < 1:
            d.rectangle([12, y + 1, 167, y + 94], fill=(8, 5, 12, int(225 * (1 - q))))
    return im


def telephones(t, tt):
    """Le même texte, sur des fenêtres qui s'ouvrent les unes par-dessus les autres."""
    im = _bureau_nuit().copy(); d = DR(im)
    noms = ("TRAGEDIE.PDF", "PIECE 1640.TXT", "LE ROI.PDF", "THEATRE.DOC", "SANS TITRE", "ACTE V.PDF", "TEXTE LIBRE", "COPIE 27.PDF")
    pos = ((18, 58), (54, 92), (10, 128), (64, 150), (26, 186), (60, 212), (8, 84), (44, 170))
    for i, ((x, y), s) in enumerate(zip(pos, noms)):
        u = clamp((tt - i * .22) / .14)
        if u <= 0:
            continue
        w, h = int(104 * (.6 + .4 * u)), int(58 * (.6 + .4 * u))
        d.rectangle([x + 3, y + 4, x + w + 3, y + h + 4], fill=(4, 4, 12, 110)); d.rectangle([x, y, x + w, y + h], fill=rgba((14, 14, 26))); d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=rgba((222, 230, 236)))
        d.rectangle([x + 1, y + 1, x + w - 1, y + 13], fill=rgba((44, 84, 128) if i % 2 else (124, 34, 52))); d.rectangle([x + w - 10, y + 4, x + w - 4, y + 10], fill=rgba((226, 70, 70)))
        if u >= 1:
            im.alpha_composite(text_img(s, (244, 248, 250)), (x + 5, y + 1)); d = DR(im)
            couronne_encre(d, x + 20, y + 33, .8, rgba((60, 44, 56)))
            for q in range(5):
                d.line([x + 40, y + 21 + q * 6, x + 94 - (q * 17 + i * 7) % 26, y + 21 + q * 6], fill=rgba((150, 158, 172)), width=2)
    return im


@lru_cache(None)
def _bureau_nuit():
    im = dither_grad(W, H, [(0, (14, 20, 44)), (.6, (26, 46, 78)), (1, (18, 24, 48))], 12); d = DR(im)
    for y in range(0, H, 2):
        d.line([0, y, W, y], fill=(0, 0, 0, 40))
    d.rectangle([0, 300, W, H], fill=rgba((26, 30, 46))); d.line([0, 300, W, 300], fill=rgba((90, 110, 140)))
    for i in range(6):
        d.rectangle([8 + i * 16, 305, 18 + i * 16, 315], fill=rgba([(214, 84, 70), (84, 170, 140), (226, 180, 70), (96, 130, 200), (170, 110, 180), (150, 160, 170)][i]))
    return im


@lru_cache(None)
def _lycee():
    im = new(W, H); im.paste(matiere('platre', W, 250, (150, 152, 134), 6), (0, 0)); im.paste(sol('carrelage', 72, (128, 122, 108), 5), (0, 248))
    d = ImageDraw.Draw(im)
    for i in range(5):                                                     # casiers
        x = -8 + i * 17; c = (62, 102, 122) if i % 2 else (56, 92, 112)
        im.paste(matiere('metal', 16, 148, c, 3 + i, taille=60), (x, 100)); d = ImageDraw.Draw(im)
        d.rectangle([x, 100, x + 16, 248], outline=rgba((26, 34, 48))); d.line([x + 1, 101, x + 1, 246], fill=rgba((130, 170, 186)))
        for q in range(4):
            d.line([x + 4, 110 + q * 3, x + 12, 110 + q * 3], fill=rgba((26, 40, 54)))
        d.rectangle([x + 11, 172, x + 13, 178], fill=rgba((206, 214, 220)))
    d.rectangle([86, 92, 174, 250], fill=rgba((44, 34, 40)))
    for x in (90, 131):
        im.paste(matiere('bois', 39, 154, (122, 70, 50), x, taille=38), (x, 96)); d = ImageDraw.Draw(im); d.rectangle([x, 96, x + 38, 249], outline=rgba((52, 28, 32))); d.ellipse([x + 11, 118, x + 27, 134], fill=rgba((30, 16, 26))); d.arc([x + 11, 118, x + 27, 134], 0, 360, fill=rgba(OR))
        d.rectangle([x + (31 if x < 100 else 3), 176, x + (35 if x < 100 else 7), 196], fill=rgba(OR)); d.line([x + (31 if x < 100 else 3), 176, x + (31 if x < 100 else 3), 196], fill=rgba(OR_L))
    d.rectangle([98, 70, 164, 86], fill=rgba((40, 34, 44))); im.alpha_composite(text_img("THÉÂTRE", (255, 220, 130)), (110, 72))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 116, 74, 208], fill=rgba((20, 16, 26))); im.paste(matiere('platre', 64, 90, (170, 40, 54), 9), (9, 117)); d = DR(im)
    couronne_encre(d, 41, 150, 1.5, rgba(OR))
    for s, y in (("CE SOIR", 172), ("GRANDE", 183), ("TRAGÉDIE", 194)):
        ti = text_img(s, (255, 238, 210)); im.alpha_composite(ti, (41 - ti.width // 2, y - 3))
    ombrer(im, (0, 0, W, 250), 'haut', .55, 70)
    return im


def lycee(t, lueur):
    """Le couloir d'un lycée ; sous la porte du théâtre, la lumière est rouge et quelqu'un attend derrière."""
    im = _lycee().copy(); d = DR(im)
    d.rectangle([129, 97, 130, 248], fill=rgba(mix((60, 20, 26), (255, 90, 70), lueur)))
    for x in (109, 150):
        d.ellipse([x - 7, 119, x + 7, 133], fill=rgba(mix((30, 16, 26), (230, 50, 56), lueur)))
    if lueur > .5:
        d.polygon([(143, 133), (144, 124), (147, 127), (150, 122), (153, 127), (156, 124), (157, 133)], fill=rgba((20, 8, 16)))
    d.polygon([(90, 250), (170, 250), (186, 300), (70, 300)], fill=(255, 70, 60, int(120 * lueur)))
    d.polygon([(134, 250), (150, 250), (156, 300), (126, 300)], fill=(20, 6, 14, int(150 * lueur)))
    fl = .35 if int(t * 12) % 19 in (0, 3) else 1
    reflet(im, 250, .3)
    eclairer(im, [(40, 70, 150, (220, 240, 230), .75 * fl), (130, 170, 110, (255, 70, 60), .85 * lueur), (130, 262, 70, (255, 70, 60), .8 * lueur, .5)], (.38, .38, .48))
    poussieres(im, t, 2, 18)
    return im


# ============================================================ petites aides de mise en scène
class _BouchePeur:
    """Le temps d'un plan : une petite bouche en « o », sans dents (la grande bouche ouverte de 'terreur' ressemble à un rire).
        with BOUCHE_PEUR: img = closeup(...)"""
    def __enter__(self):
        self.avant = face.Dessin.bouche

        def bouche(d):
            q, P, T = d.q, d.P, d.T
            if q['open'] < .2:
                return self.avant(d)
            (cx, cy), = [p_[:2] for p_ in P.t([(0, -.965)], [(.60, -.955)], .9)]
            d.c_bouche = (cx, cy)
            k = 1 - .14 * P.u
            m = T.poser(T.ovale(cx, cy - .115, .115 * k, .125), face.BOUCHE, 'O')
            T.ton(T.ovale(cx, cy - .185, .060 * k, .040), 'D', m)
            for sg in (-1, 1):                                             # les coins tombent
                d.trait([(cx + sg * .17 * k, cy - .09), (cx + sg * .225 * k, cy - .17)], 'O', d.m_peau)
            d.trait([(cx - .09, cy - .325), (cx, cy - .345), (cx + .09, cy - .325)], 'O', d.m_peau)
        face.Dessin.bouche = bouche

    def __exit__(self, *a):
        face.Dessin.bouche = self.avant


BOUCHE_PEUR = _BouchePeur()


def peur(k=1.0, sourire0=0.0):
    """Réglages d'un visage qui prend peur (k 0..1) : sourcils peinés, coins de la bouche vers le bas."""
    return dict(bouche=.5 * k, sourire=lerp(sourire0, -.5, k), sourcils=.25 * (1 - k), peine=k)


def doc_pose(im, x, y, flip=False, ombre=18, **kw):
    spr, _ = doctor(**kw)
    ground_shadow(im, x + 18, y, ombre)
    poser(im, spr.transpose(FLIP) if flip else spr, x, y - 64)


def passant(x, y=232, k=1.0, sombre=0.0, haut=1.0):
    """SCP-701-1 sur la scène, pieds en (x, y)."""
    def f(im):
        v = visiteur(k, sombre, haut)
        ground_shadow(im, x, y, int(34 * haut), light_x=90)
        poser(im, v, x - v.width / 2, y - 110 * haut)
    return f


def ombre_mur(x, k=1.0, haut=.98):
    """Son ombre sur la toile du fond, sans personne pour la projeter."""
    def f(im):
        o = silhouette(visiteur(haut=haut), (14, 8, 22), int(185 * k)); poser(im, o, x - o.width / 2, 212 - 110 * haut)
    return f


def tele_scene(t, **kw):
    """Une image de la scène, cadrée pour l'écran du poste."""
    return scene(t, **kw).crop((12, 118, 168, 236))


def trio(t, bouche, vide=0.0):
    """Trois visages côte à côte : les mêmes mots, au même instant."""
    im = fx.flouter(repetition(t), 5)
    for q, (qui, ox, oy, yaw, sc) in enumerate(((GONZALO, 34, 118, .30, 30), (ANTONIO, 142, 132, -.30, 30), (ALINDA, 90, 214, .0, 40))):
        v = face.visage(scale=sc, w=W, h=H + 40, ox=ox, oy=oy + round(math.sin(t * 2.4 + q) * .7), yaw=yaw, bouche=bouche, regard=(0, .0), paupieres=1.0, pupille=1 - .35 * vide, **{**face.LUMIERES['jour'], **qui})
        poser(im, v, 0, 0)
    return im


def costume(img, qui, sc, ox, oy):
    """Fraise (et couronne pour le roi) sur un gros plan de comédien."""
    if qui != 'alinda':
        fraise_gp(img, ox, oy + sc * 1.50, sc * 1.12, sc * .30)
    if qui == 'roi':
        couronne_gp(img, ox, oy - sc * 1.34, sc / 56)
    return img


@lru_cache(None)
def _piece_a_conviction():
    """Le poignard dans son bac, étiqueté par la Fondation."""
    im = matiere('metal', W, H, (112, 126, 142), 5, taille=90).copy(); d = DR(im)
    d.rectangle([14, 92, 166, 236], fill=rgba((20, 22, 34))); im.paste(matiere('platre', 146, 138, (52, 62, 84), 4), (17, 95)); d = DR(im)
    d.line([14, 92, 166, 92], fill=rgba((206, 220, 232))); d.line([14, 236, 166, 236], fill=rgba((70, 80, 96))); ombrer(im, (17, 95, 163, 233), 'haut', .6, 30)
    lay = new(90, 160); l = ImageDraw.Draw(lay)
    l.polygon([(34, 78), (76, 78), (80, 81), (76, 85), (34, 85)], fill=rgba((206, 218, 230))); l.polygon([(34, 82), (79, 82), (76, 85), (34, 85)], fill=rgba((126, 142, 164))); l.line([34, 78, 76, 78], fill=rgba((255, 255, 255)))
    l.rectangle([30, 72, 33, 91], fill=rgba(OR)); l.line([30, 72, 30, 91], fill=rgba(OR_L)); l.rectangle([15, 79, 29, 84], fill=rgba((92, 34, 40)))
    for q in range(4):
        l.line([17 + q * 4, 79, 19 + q * 4, 84], fill=rgba((150, 74, 60)))
    l.ellipse([10, 77, 16, 86], fill=rgba(OR)); l.rectangle([12, 80, 14, 82], fill=rgba(RED))
    g = outline(lay).resize((W, H), Image.NEAREST)
    poser(im, silhouette(g, (6, 6, 14), 130), 3, 5); im.alpha_composite(g); d = DR(im)
    d.line([52, 178, 60, 204], fill=rgba((220, 214, 200))); d.polygon([(40, 204), (116, 200), (118, 222), (42, 226)], fill=rgba((236, 224, 190))); d.line([40, 204, 116, 200], fill=rgba((255, 250, 226))); d.ellipse([44, 211, 48, 215], fill=rgba((60, 50, 56)))
    im.alpha_composite(text_img("SCP-701-B", (150, 30, 44)), (56, 206))
    return im


@lru_cache(None)
def _couronne_sol(a):
    im = new(34, 34); d = ImageDraw.Draw(im)
    d.polygon([(6, 24), (4, 9), (11, 15), (17, 5), (23, 15), (30, 9), (28, 24)], fill=rgba(OR)); d.polygon([(6, 24), (4, 9), (9, 13), (10, 24)], fill=rgba(OR_D)); d.rectangle([6, 22, 28, 26], fill=rgba((236, 194, 98))); d.line([6, 22, 28, 22], fill=rgba(OR_L))
    d.point([(11, 24), (12, 24), (22, 24), (23, 24)], fill=rgba(RED)); d.point([(17, 24), (16, 24)], fill=rgba((90, 190, 220)))
    return outline(im.rotate(a, resample=Image.NEAREST))


def rideau_ferme(t, tt, rouge=0.0, noir=0.0, roule=0.0, choc=0.0):
    """Le rideau est tombé. Sous la frange, la lumière vire au rouge, puis s'éteint ; une couronne roule jusqu'à la rampe."""
    im = scene(t, rideau=0, spots=.75 * (1 - rouge), rampe=1 - noir, secousse=choc, ambiance=(.20 - .08 * noir, .15 - .07 * noir, .26), public=True)
    d = DR(im)
    if rouge > 0 and noir < 1:
        f = rouge * (1 - noir) * (.75 + .25 * math.sin(t * 17))
        d.rectangle([24, 226, 156, 236], fill=(255, 40, 40, int(150 * f)))
        faisceau(im, 90, 236, -math.pi / 2, 90, .75, (255, 40, 40), .5 * f, 62)
        for x in RAMPE:                                                    # la rampe reste devant
            glow(im, x, 233, 10, (255, 120, 80), .5 * f)
    if roule > 0:
        k = ease_out(roule); x = lerp(74, 112, k); a = -round(k * 24) * 15 % 360
        q = _couronne_sol(a); ground_shadow(im, x, 243, 16, strength=150); poser(im, q, x - 17, 243 - 27 - abs(math.sin(k * 9)) * 5 * (1 - k))
        glow(im, x, 230, 22, OR_L, .35 * (1 - noir * .5))
    return im


def noir_final(layer, t, coupe):
    """Écran noir : PROCHAIN PATIENT... puis le crédit."""
    t0 = coupe + .35
    if t < t0 + 1.2:
        typewriter(layer, "PROCHAIN", t0, t, y=128)
    else:
        ligne = text_img("PROCHAIN", (236, 232, 226), shadow=(40, 10, 16), scale=2)
        paste(layer, ligne, (W - ligne.width) // 2, 128)
        typewriter(layer, "PATIENT...", t0 + 1.2, t, y=150)
    if t > t0 + .8:
        for i, s in enumerate(("SCP-701 : TINWATCHMAN", "SCP WIKI - CC BY-SA 3.0")):
            c = text_img(s, (150, 144, 160)); paste(layer, c, (W - c.width) // 2, 280 + 12 * i)
    return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}


# ============================================================ S1 AVERTISSEMENT, le rideau se lève sur une ombre, le public nous fixe, l'archive
class E1:
    dur, apres = 10.4, .5

    def frame(self, t0):
        layer = new(W, H)
        if fx.warning_card(layer, ("THÈMES SENSIBLES", "VIOLENCE ET MORT"), t0):
            return new(W, H, rgba(BLACK)), None, layer, {'bloom': 0}
        a, b, c = minutage(("elle s'occupe", -.15, 4.4), ("ce soir", -.15, 6.2), ("rendez-vous", -.2, 8.1), mini=1.7)
        a = max(a, 4.5); b = max(b, a + 1.7); c = max(c, b + 2.1)
        titre(layer, t0 - 2.4, 29, (255, 120, 120), fin=b - 2.4 - .55)
        if t0 < a:                                                    # le rideau se lève : personne, sauf une ombre
            t = t0 - 2.4
            k = clamp((t - .05) / 1.2)
            x = lerp(-10, 118, ease(clamp((t - .55) / 1.5)))
            img = scene(t0, rideau=k, acte=2, derriere=[ombre_mur(x)])
            once('lev', 'creak', t=2.45); once('lev2', 'scurry', t=2.6); once('om', 'reveal', t=3.2); once('om2', 'whisper', t=3.5)
            return img, (1 + .34 * ease(t / (a - 2.4)), 90, 186), layer, {'vignette': .45, 'tension': .25}
        if t0 < b:                                                    # contrechamp : toute la salle tourne ses yeux vers nous
            tt = t0 - a
            n = clamp((tt - .45) / .25)
            img = salle(t0, noir=.80 * n, seul_yeux=n >= 1, faisc=1 - .7 * n)
            once('sp', 'switch', t=a + .45); once('sp2', 'hit', t=a + .7); once('sp3', 'whisper', t=a + .2)
            return img, (1 + .22 * ease(tt / (b - a)), 90, 200), layer, {'vignette': .5, 'tension': .2 + .4 * n, 'choc': .6 * math.exp(-(tt - .7) * 7) if tt > .7 else 0}
        if t0 < c:                                                    # la porte de l'archive : il arrive avec sa mallette
            tt = t0 - b
            x = lerp(-24, 36, min(1, tt / 1.75))
            n = 0
            img = porte(t0, n, acteurs=[lambda im: doc_pose(im, x, 274, phase=(x / 26) % 1 if tt < 1.75 else None, prop='bag', bob=1 if 1.75 <= tt < 1.9 else 0, blink=auto_blink(t0, 2.3))])
            caption(layer, "SITE DE STOCKAGE", b + .2, t0, y=286, accent=COLD)
            once('g1', 'clank', t=b + .1); once('g2', 'buzz', t=b + 1.2)
            return img, (1.04 + .20 * ease(tt / 2.2), 104, 200), layer, {'vignette': .4}
        tt = t0 - c
        img, cam = reaction(porte(t0, 0), tt, 'content', 'inquiet', t0=.45, light='froid', look=(.20, .04), glint=(tt - 1.0) / .4 if 1.0 < tt < 1.4 else None)
        once('hm', 'boop', t=c + .7)
        return img, cam, layer, {'vignette': .45}


# ============================================================ S2 L'ARCHIVE : le livre, l'auteur absent, l'éditeur effacé, trois serrures
class E2:
    dur, apres = 13.6, .4

    def tele(self, t):
        return neige(t, 90, 68, .8)

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .05}; cam = None
        a, b, c, d, e = minutage(("une tragédie", -.1, 2.0), ("l'auteur", -.1, 4.7), ("l'éditeur", -.1, 6.2), ("les derniers", -.2, 8.8), ("trois serrures", -.35, 11.9), mini=1.2)
        if t < a:                                                     # la chambre forte, un travelling vers le livre
            x = lerp(150, 118, ease(t / 1.6))
            img = coffre(t, self.tele(t), ecran=.7, acteurs=[lambda im: doc_pose(im, x, 270, True, phase=(-x / 26) % 1 if t < 1.6 else None, prop='bag', blink=auto_blink(t, 2.4))])
            cam = (1 + .42 * ease(t / a), 104, 196)
            caption(layer, "SCP-701 - CLASSE EUCLIDE", .35, t, y=286, accent=(236, 190, 80))
            once('cls', 'hit', t=.45); once('neige', 'static', t=.1)
        elif t < c:                                                   # la page de garde, puis le nom qui manque
            tt = t - a
            img = page_titre(t)
            k = ease(clamp((t - b + .1) / .7))
            q = clamp((t - a) / .35)
            if q < 1:                                                 # la page se tourne
                DR(img).rectangle([lerp(0, W, q), 0, W, H], fill=(16, 10, 14, 255)); DR(img).rectangle([lerp(0, W, q) - 7, 0, lerp(0, W, q), H], fill=rgba((240, 224, 184)))
            cam = (1.02 + .10 * ease(tt / (b - a)) + .62 * k, 90, lerp(150, 214, k))
            once('pg', 'paper', t=a + .02); once('pg2', 'paper', t=a + .2); once('enc', 'hit', t=a + .55); once('vide', 'boop', t=b + .55); once('vide2', 'drip', t=b + .9)
            fxd['grade'] = 'chaud'
        elif t < d:                                                   # le portrait de l'éditeur se dissout
            tt = t - c
            k = clamp((tt - .60) / 1.35)
            img = portrait_efface(t, k)
            once('port', 'chime', t=c + .1); once('eff', 'whisper', t=c + .55)
            for i in range(5):
                once(('gr', i), 'paper' if i % 2 else 'scurry', t=c + .6 + i * .2)
            cam = (1.05 + .18 * ease(tt / (d - c)), 90, 150)
            fxd.update(grade='chaud', tension=.15 + .25 * k)
        elif t < e:                                                   # il s'éponge le front ; derrière lui, un bruit de serrure
            tt = t - d
            img = closeup(coffre(t, self.tele(t), ecran=.7), tt, 'curieux', 'inquiet', quart((tt - .8) / .3), light='chaud', yaw=.62 if tt < 1.0 else -.45, look=(.05, -.04) if tt < .85 else (-.30, .02),
                          geste='front' if tt < 1.0 else None, gk=clamp(tt / .35), sweat=.4, blink=True if tt < .8 else False)
            once('bru', 'clank', t=d + .85)
            cam = (1 + .10 * ease(tt / 2), 90, 165)
        else:                                                         # trois serrures se ferment : il est enfermé avec le livre
            tt = t - e
            n = sum(tt > q for q in (.40, .85, 1.30))
            img = crop2(porte(t, n), 74, 88, 90, 160)
            for i, q in enumerate((.40, .85, 1.30)):
                once(('ser', i), 'clank', t=e + q); once(('ser2', i), 'slam' if i == 2 else 'thud', t=e + q + .03); once(('ser3', i), 'beep', 1, t=e + q + .12)
                if 0 < tt - q < .14:
                    img = shake(img, t, 1 + (i == 2))
            u = tt - 1.30
            fxd.update(tension=.15 * n, choc=.55 * math.exp(-u * 7) if u > 0 else 0)
            cam = (1 + .14 * ease(tt / 2.4), 90, 160)
        return img, cam, layer, fxd


# ============================================================ S3 LA RÉPÉTITION : le texte se réécrit, et tous le savent par coeur
class E3:
    dur, apres = 10.7, 1.0

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .4, 'tension': .0, 'grade': 'chaud'}; cam = None
        a, b, c, d = minutage(("changent", -.15, 3.6), ("tous ensemble", -.1, 4.9), ("et ils jurent", -.1, 7.0), ("rien n'a", .35, 8.3), mini=1.4)
        if t < a:                                                     # le théâtre d'un lycée, de jour
            img = repetition(t, [acteur_libre('noble', 142, 256, t=t, civil=True, sens=-1, page=True, bras='mains'), acteur_libre('alinda', 60, t=t, civil=True, bras='declame', bouche=True),
                                 acteur_libre('antonio', 102, 266, t=t + 1, civil=True, sens=-1, page=True)])
            av = new(W, H); dr = ImageDraw.Draw(av)                   # rangée de fauteuils devant nous
            for i in range(6):
                dr.rounded_rectangle([-16 + i * 40 - t * 5, 292, 18 + i * 40 - t * 5, 330], radius=8, fill=rgba((60, 18, 30)))
            fxd['avant'] = (av, 2.6)
            caption(layer, "RÉPÉTITION - J MOINS 7", .3, t, y=22, accent=AMBER)
            cam = (1 + .34 * ease(t / a), 88, 226)
            once('ri', 'hop', t=.4); once('pp', 'paper', t=1.0); once('pp2', 'paper', t=2.0); once('mb', 'key', t=1.5)
        elif t < b:                                                   # les mots se décollent de la page
            tt = t - a
            k = clamp((tt - .20) / 1.05)
            img = page_texte(t, k)
            for i in range(9):
                once(('mot', i), ('scurry', 'key', 'paper')[i % 3], t=a + .22 + i * .11)
            once('fin', 'hit', t=a + 1.25)
            cam = (1.04 + .24 * ease(tt / (b - a)), 92, 172)
            fxd.update(tension=.35 * math.sin(k * math.pi), grade='cinema')
        elif t < c:                                                   # trois bouches, un seul rythme
            tt = t - b
            m = (0, .5, .75, .25, 0, .62, .25, .5)[int(tt * 8) % 8] if tt < 2.0 else 0
            f = clamp((tt - 1.1) / .4)
            img = trio(t, m, f)
            for i in range(8):
                once(('voix', i), 'whisper' if i % 2 else 'boop', t=b + .15 + i * .24)
            cam = (1 + .14 * ease(tt / (c - b)), 90, 170)
            fxd.update(tension=.1 + .3 * f, grade='chaud' if tt < 1.25 else 'froid')
        elif t < d:                                                   # « ça a toujours été comme ça » : elle sourit, ses yeux non
            tt = t - c
            img = closeup(repetition(t), tt, 'content', light='jour', shot=(60, 90, 186), yaw=lerp(.45, .0, quart((tt - .25) / .3)), roll=.10 * quart((tt - 1.0) / .4), look=(0, 0), pupille=1 - .45 * clamp((tt - 1.0) / .4),
                          blink=False if tt > .4 else .3, derive=0, **ALINDA)
            once('ch', 'chime', t=c + .15); once('ch2', 'whisper', t=c + 1.0)
            cam = (1.02 + .18 * ease(tt / (d - c)), 90, 176)
            fxd.update(tension=.1 + .25 * clamp((tt - 1) / .4))
        else:                                                         # le docteur regarde la cassette, par-dessus son épaule puis de face
            tt = t - d
            ec = fx.flouter(repetition(t), 5).resize((256, 192), Image.BILINEAR); ec.paste(trio(t, 0, 1).crop((0, 82, 180, 274)), (38, 0))
            if tt < .95:
                img = crop2(coffre(t, ec), 12, 108, 90, 160)
                epaule(img, tt, 'droite', nuance=.45)
                cam = (1 + .12 * ease(tt), 76, 140)
            else:
                img, cam = reaction(coffre(t, ec), tt - .95, 'pensif', 'inquiet', t0=.15, light='ecran', look=(.12, .02), reflect=ec.resize((60, 45), Image.BILINEAR))
            once('crt', 'crt', t=d + .05); once('crt2', 'static', t=d + .02); once('gl', 'boop', t=d + 1.35)
            fxd.update(tension=.2, grade='froid')
        return img, cam, layer, fxd


# ============================================================ S4 LE SOIR DE LA PREMIÈRE : quelqu'un de trop sur la scène
class E4:
    dur, apres = 13.3, .4

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .42, 'tension': .05}; cam = None
        a, b, c, d, e, f = minutage(("une silhouette", -.1, 1.3), ("elle n'est pas", -.1, 3.6), ("personne", -.1, 6.3), ("acte après", -.1, 7.8), ("puis elle tend", -.1, 10.1), ("un vrai", -.05, 12.1), mini=1.2)
        if t < a:                                                     # le rideau se lève, la salle est pleine
            img = scene(t, rideau=clamp(t / .9), acteurs=[acteur('alinda', 62, t=t, bras='declame', bouche=True), acteur('antonio', 112, t=t, sens=-1)])
            once('r', 'creak', t=.05); once('r2', 'scurry', t=.2)
            for i in range(6):
                once(('cl', i), 'paper', t=.3 + i * .11)              # applaudissements
            cam = (1 + .10 * ease(t / a), 90, 180)
        elif t < b:                                                   # elle est là, au bord de la scène
            tt = t - a
            x = lerp(14, 46, ease((tt - .1) / 1.2))
            img = crop2(scene(t, acteurs=[passant(x, 228, sombre=.15), acteur('alinda', 82, t=t, bras='declame', bouche=True), acteur('antonio', 122, t=t, sens=-1)]), 14, 90, 90, 160)
            caption(layer, "SOIR DE LA PREMIÈRE", a + .1, t, y=22, accent=OR)
            once('ent', 'reveal', t=a + .25)
            for i in range(3):
                once(('pas', i), 'step', 'wood', t=a + .2 + i * .4)
            cam = (1 + .12 * ease(tt / (b - a)), 60, 150)
            fxd['tension'] = .3
        elif t < c:                                                   # le docteur compte les comédiens dans l'écran
            tt = t - b
            liste = max(.95, quand("distribution", -.15, b + 1.0) - b)
            ks = quart((tt - .7) / .3)
            sc_ = tele_scene(t, acteurs=[passant(48, 228), acteur('alinda', 82, t=t), acteur('antonio', 122, t=t, sens=-1)])
            with BOUCHE_PEUR:
                img = closeup(coffre(t, sc_), tt, 'curieux', 'surpris', ks, bouche=.5 * ks, sourire=-.5 * ks, light='ecran', shot='yeux', yaw=.16, look=(-.04 + .05 * math.sin(tt * 5), 0) if tt < .7 else (0, 0), reflect=sc_.resize((72, 55), Image.BILINEAR), eclat=-.62, blink=False, derive=0)
            once('c0', 'crt', t=b); once('c1', 'boop', t=b + .7)
            cam = (1.03 + .10 * ease(tt / (c - b)), 90, 168)
            fxd.update(tension=.2, grade='froid')
            if tt > liste:                                            # il vérifie la liste : aucun nom ne correspond
                u = tt - liste
                img = distribution(t)
                y = 88 + 20 * min(5, int(u / .13)); glow(img, 96, y - 2, 30, (255, 220, 120), .35); DR(img).rectangle([25, y + 5, 146, y + 6], fill=rgba(RED))
                for i in range(6):
                    once(('ligne', i), 'key', t=b + liste + i * .13)
                once('pasla', 'hit', t=b + liste + .82); once('pasl', 'paper', t=b + liste)
                cam = (1.10 + .10 * ease(u), 88, 150)
                fxd['grade'] = 'cinema'
        elif t < d:                                                   # ils jouent, à un pas d'elle, sans rien voir
            tt = t - c
            img = crop2(scene(t, acte=1, acteurs=[passant(92, 224), acteur('valet', 66, t=t, bras='coupe', bouche=True), acteur('noble', 120, t=t + 1, sens=-1, bras='declame', bouche=True)]), 46, 86, 90, 160)
            for i in range(4):
                once(('rire', i), 'hop' if i % 2 else 'boing', t=c + .25 + i * .3)
            once('sf', 'whisper', t=c + .9)
            cam = (1 + .16 * ease(tt / (d - c)), 92, 140)
            fxd['tension'] = .2
        elif t < e:                                                   # quatre actes, quatre coupes : elle gagne le centre
            tt = t - d
            pas = max(.42, (e - d) / 4)
            n = min(3, int(tt / pas)); q = tt - n * pas
            x, h, kk = ((150, 1.0, 0), (128, 1.08, 1), (108, 1.18, 2), (90, 1.32, 3))[n]
            r1, r2 = (('alinda', 'antonio'), ('noble', 'valet'), ('reine', 'antonio'), ('roi', 'valet'))[n]
            img = scene(t, acte=n, acteurs=[acteur(r1, 46, t=t, bras='declame'), passant(x, 226, haut=h), acteur(r2, 80 - n * 5 if n < 3 else 134, t=t, sens=-1 if n < 3 else -1)], spots=1 - .16 * n, rampe=1 - .12 * n)
            img = bande(img, t, ("0:23:24", "0:31:14", "0:38:13", "1:09:12")[n], layer)
            if q < .07:
                img = neige(t)
            ti = text_img("ACTE " + ("I", "II", "III", "IV")[n], (255, 236, 200), shadow=(60, 10, 22), scale=2); paste(layer, ti, (W - ti.width) // 2, 18)
            once(('ac', n), 'hit', t=d + n * pas); once(('acs', n), 'static', t=d + n * pas)
            cam = (1 + .10 * n + .05 * ease(q / pas), lerp(110, 90, n / 3), 176)
            fxd.update(tension=.15 + .15 * n, choc=.45 * math.exp(-q * 9))
        elif t < f:                                                   # le poignard
            tt = t - e
            img = poignard(t, tt)
            once('lame', 'reveal', t=e + .1); once('lame2', 'chime', t=e + .6); once('lame3', 'clank', t=e + .45)
            cam = (1.02 + .10 * ease(tt / (f - e)), 94, 160)
            if tt > max(1.25, f - e - .85):                           # le comédien le prend ; son regard est vide
                u = tt - max(1.25, f - e - .85)
                img = costume(closeup(scene(t, acte=3), u, 'calme', light='chaud', shot=(54, 90, 186), yaw=.25, look=(0, 0), pupille=.5, blink=False, derive=0, **ANTONIO), 'antonio', 54, 90, 186)
                once('vide', 'whisper', t=e + tt - u); cam = (1.04 + .12 * ease(u), 90, 176)
            fxd.update(tension=.45, choc=.5 * math.exp(-tt * 7))
        else:                                                         # il est là, dans l'archive, sur la table du docteur
            tt = t - f
            if tt < .85:
                img = _piece_a_conviction().copy()
                eclairer(img, [(90 + 10 * math.sin(t * 2), 150, 150, (255, 238, 200), 1.2)], (.26, .28, .38))
                u = tt / .7
                if u < 1:
                    glow(img, lerp(70, 160, u), 158, 20, (255, 255, 255), .8 * math.sin(u * math.pi))
                once('piece', 'clank', t=f); once('piece2', 'hit', t=f + .03)
                cam = (1.02 + .10 * tt, 90, 164)
            else:
                with BOUCHE_PEUR:
                    img, cam = reaction(coffre(t, None, ecran=0), tt - .85, 'inquiet', 'peur', t0=.10, **peur(quart((tt - 1.2) / .2)), light='chaud', look=(.06, -.30))
                once('gulp', 'boop', t=f + 1.1)
            fxd['tension'] = .35
        return img, cam, layer, fxd


# ============================================================ S5 LE BANQUET : ils la voient. Et le rideau tombe.
class E5:
    dur, apres = 11.6, 1.0

    def tablee(self, t, vu=0, x=None):
        s1, s2 = (1, -1) if not vu else (-1, -1)
        A = [acteur('roi', 90 if x is None or x < 60 else 108, 206, t=t, bras='coupe' if not vu else 'bas', sens=1 if not vu else -1), acteur('reine', 62, 210, t=t, sens=s1, bras='mains'), acteur('noble', 118, 210, t=t, sens=s2, bras='bas' if vu else 'coupe'), table_banquet,
             acteur('alinda', 34 if x is None else 44, 236, t=t, sens=1 if not vu else -1), acteur('antonio', 146, 236, t=t, sens=-1)]
        if x is not None:
            A.insert(3, passant(x, 228, haut=1.1))
        return A

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .42, 'tension': .05}; cam = None
        a, b, c, d, e = minutage(("d'un coup", -.05, 1.8), ("la voit", .15, 3.2), ("elle s'arrête", -.1, 3.8), ("la suite", -.05, 6.1), ("aucun acteur", -.2, 8.0), mini=1.0)
        if t < a:                                                     # le banquet : chandelles, vin, rires
            img = scene(t, acte=3, trone=True, acteurs=self.tablee(t), ambiance=(.26, .19, .26), extra=[(x, 190, 40, (255, 200, 110), .7) for x in (46, 90, 134)])
            caption(layer, "ACTE V - LE BANQUET", .2, t, y=22, accent=OR)
            for i in range(5):
                once(('ver', i), 'chime' if i % 2 else 'clank', t=.3 + i * .34)
            cam = (1 + .30 * ease(t / a), 90, 196)
            fxd['grade'] = 'chaud'
        elif t < b:                                                   # toutes les têtes tournent d'un seul mouvement
            tt = t - a
            v = tt > .25
            img = crop2(scene(t, acte=3, trone=True, acteurs=self.tablee(t, vu=int(v)), ambiance=(.24, .18, .28), spots=1 if not v else .8), 45, 96, 90, 160)
            once('tour', 'hit', t=a + .25); once('tour2', 'switch', t=a + .27)
            cam = (1 + (.10 if v else 0) + .05 * tt, 90, 140)
            fxd.update(tension=.1 if not v else .45, choc=.6 * math.exp(-(tt - .25) * 8) if v else 0)
        elif t < c:                                                   # le roi, en gros plan : son sourire tombe
            tt = t - b
            k = quart((tt - .15) / .25)
            with BOUCHE_PEUR:
                img = closeup(scene(t, acte=3, trone=True), tt, 'content', 'terreur', k, light='chaud', shot=(54, 90, 178), yaw=-.30, look=(-.16, .04), blink=False, derive=0, sweat=.4, **{**GONZALO, **peur(k, 1.0)})
            costume(img, 'roi', 54, 90, 186)
            once('roi', 'whisper', t=b + .2); once('roi2', 'breath', t=b + .1)
            cam = (1.02 + .14 * ease(tt / (c - b)), 90, 176)
            fxd['tension'] = .5
        elif t < d:                                                   # contre-plongée : le visage couvert, devant le trône
            tt = t - c
            if tt < .95:                                              # de dos aux convives, elle prend la place
                x = lerp(26, 90, ease(tt / .8))
                img = scene(t, acte=3, trone=True, acteurs=self.tablee(t, 1, x), ambiance=(.18, .14, .26), spots=.7, rampe=.8)
                for i in range(3):
                    once(('g', i), 'step', 'wood', t=c + .1 + i * .28); once(('gb', i), 'thud', t=c + .1 + i * .28)
                cam = (1.10 + .25 * ease(tt / .95), 90, 184)
                fxd['tension'] = .5
            else:
                tt -= .95
                img = fx.flouter(scene(t, acte=3, trone=True, spots=.6), 5)
                v = _voile().copy()
                y = round(math.sin(t * 1.6) * 2)
                poser(img, v, 0, lerp(26, 0, ease_out(tt / .3)) + y)
                eclairer(img, [(90, 300, 270, (255, 178, 116), 1.35), (90, 150, 120, (255, 226, 200), .45)], (.42, .36, .46))
                once('vo', 'reveal', t=c + .95)
                cam = (1.0 + .20 * ease(tt / 1.6), 90, 150)
                fxd.update(tension=.7, choc=.8 * math.exp(-tt * 6))
                if tt < .25:
                    img = shake(img, t, 2)
        elif t < e:                                                   # le rideau tombe : on ne verra pas la suite
            tt = t - d
            k = clamp(tt / .30)
            if k < 1:
                img = scene(t, rideau=1 - k * k, acte=3, trone=True, acteurs=self.tablee(t, 1, 90), spots=.7)
            else:
                img = rideau_ferme(t, tt, choc=round(5 * math.exp(-(tt - .3) * 7) * math.sin(tt * 40)))
            once('chute', 'slam', t=d + .28); once('chute2', 'thud', t=d + .34); once('chute3', 'scurry', t=d + .05)
            if .3 < tt < .55:
                img = shake(img, t, 2)
            cam = (1 + .10 * ease(tt / 1.8), 90, 170)
            fxd.update(tension=.2, choc=.6 * math.exp(-(tt - .3) * 7) if tt > .3 else 0)
        else:                                                         # sous la frange, la lumière vire au rouge ; une couronne roule ; noir
            tt = t - e
            rouge, noir_ = ease(clamp((tt - .1) / .4)), ease(clamp((tt - 2.35) / .5))
            img = rideau_ferme(t, tt, rouge, noir_, clamp((tt - .75) / 1.5))
            img = crop2(img, 45, 136, 90, 160)
            for i in range(5):
                once(('rl', i), 'clank', t=e + .80 + i * (.16 + i * .05))
            once('rg', 'buzz', t=e + .12); once('rg2', 'hit', t=e + .3); once('rn', 'switch', t=e + 2.4)
            cam = (1 + .16 * ease(tt / 3), 100, 180)
            fxd.update(tension=.45)
        return img, cam, layer, fxd


# ============================================================ S6 LE NOIR DANS LA SALLE, puis l'écran éteint
class E6:
    dur, apres = 10.2, 2.1

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .5, 'tension': .3, 'grade': 'froid'}; cam = None
        a, b, c, d = minutage(("dans la salle", -.1, 2.6), ("chacun", -.1, 3.6), ("voisin", .30, 5.3), ("la cassette", -.1, 6.1), mini=.9)
        fin = max(d + 1.0, quand("s'arrête", .15, 7.0))
        if t < b:                                                     # les lumières tombent une à une ; il ne reste que les yeux
            n = clamp(sum(t > q for q in (.55, .9, 1.25)) / 3)
            tourne = (lambda j, r: 0) if t < a + .35 else (lambda j, r: 1 if j % 2 else -1)
            img = salle(t, noir=n, seul_yeux=n >= 1, faisc=1 - n, tourne=tourne)
            for i, q in enumerate((.55, .9, 1.25)):
                once(('off', i), 'switch', t=q); once(('offb', i), 'thud', t=q + .02)
            once('tt', 'whisper', t=a + .3)
            cam = (1 + .20 * ease(t / b), 90, 206)
            fxd['tension'] = .2 + .3 * n
        elif t < c:                                                   # chacun se jette sur son voisin : des éclairs, des ombres
            tt = t - b
            ecl = int(tt * 5) % 2 == 0                                # des éclairs assez longs pour lire les silhouettes
            img = salle(t, noir=.80 if not ecl else .45, seul_yeux=not ecl, faisc=0, tourne=lambda j, r: 1 if j % 2 else -1, saute=clamp(tt / .3), rouge=.45 if ecl else .12)
            img = crop2(img, 24 + 10 * math.sin(tt * 3), 118 + 8 * math.sin(tt * 5), 90, 160) if int(tt / .7) % 2 else img
            img = shake(img, t, 1)
            for i in range(9):
                once(('coup', i), ('thud', 'hit', 'slam')[i % 3], t=b + .1 + i * .23)
            for i in range(4):
                once(('cri', i), 'whisper', t=b + .15 + i * .5)
            cam = (1.05 + .10 * ease(tt / (c - b)), 90, 190)
            fxd.update(tension=.22, grade='alerte' if ecl else 'froid')
        elif t < d:                                                   # la caméra tombe : le sol, des pieds, la neige
            tt = t - c
            k = ease(clamp(tt / .55))
            g = salle(t, noir=.7, seul_yeux=True, faisc=0, tourne=lambda j, r: 1 if j % 2 else -1, saute=1, rouge=.5)
            im = g.convert("RGB").rotate(-78 * k, resample=Image.NEAREST, center=(90, 160), translate=(0, int(60 * k)), fillcolor=(12, 9, 18)).convert("RGBA")
            z = 1.0 + .5 * k; w_, h_ = int(W / z), int(H / z)
            img = im.crop(((W - w_) // 2, (H - h_) // 2, (W - w_) // 2 + w_, (H - h_) // 2 + h_)).resize((W, H), Image.NEAREST)
            img = bande(img, t, "1:48:22", layer)
            if tt > .55 and int(tt * 16) % 3 == 0 or tt > d - c - .22:
                img = Image.blend(img, neige(t), .75)
            if tt < .7:
                img = shake(img, t, 3)
            once('ch', 'slam', t=c + .5); once('ch2', 'clank', t=c + .55); once('ch3', 'static', t=c + .6); once('ch4', 'static', t=d - .2)
            fxd.update(tension=.6, choc=.7 * math.exp(-(tt - .5) * 7) if tt > .5 else 0)
        elif t < fin:                                                 # la neige dans ses lunettes
            tt = t - d
            with BOUCHE_PEUR:
                img = closeup(coffre(t, neige(t, 90, 68)), tt, 'peur', 'terreur', quart((tt - .2) / .3), **peur(1), light='ecran', shot='tres_gros', yaw=.20, look=(0, 0), reflect=neige(t, 60, 46), blink=False, dim=.8 + .2 * math.sin(t * 40), geste='bouche', gk=clamp(tt / .35))
            once('st', 'static', t=d); once('st2', 'breath', t=d + .1)
            cam = (1.02 + .10 * ease(tt), 92, 166)
            fxd['tension'] = .5
        else:                                                         # la télé s'éteint : dans le verre noir, il n'est pas seul
            tt = t - fin
            k = round(clamp((tt - 1.15) / .5) * 5) / 5
            img = ecran_noir(t, tt, k)
            once('ex', 'switch', t=fin); once('ex2', 'crt', t=fin + .02); once('ex3', 'reveal', t=fin + 1.25); once('ex4', 'whisper', t=fin + 1.1)
            cam = (1 + .16 * ease(tt / 3.0), 104, 166)
            fxd.update(tension=.15 + .5 * k, choc=.5 * math.exp(-(tt - 1.35) * 6) if tt > 1.35 else 0)
        return img, cam, layer, fxd


# ============================================================ S7 LA DISTRIBUTION : un nom de plus. Et le rideau est dans l'archive.
class E7:
    dur, apres = 18.2, 2.7

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .1}; cam = None
        a, b, c, d = minutage(("et le texte", -.1, 4.0), ("si ton lycée", -.1, 6.4), ("lis bien", -.1, 9.4), ("abonne", -.15, 11.3), mini=1.5)
        coupe = d + 2.85
        if t >= coupe:
            once('cutoff', 'switch', t=coupe)
            return noir_final(layer, t, coupe)
        if t < a:                                                     # trois représentations ; la troisième bascule sur « sur trois »
            q = quand("sur trois", .15, 1.8)
            k = clamp((t - q) / .2)
            img = trois_scenes(t, k)
            for i in range(3):
                once(('th', i), 'switch', t=.15 + i * .5); once(('thb', i), 'thud', t=.18 + i * .5)
            once('trois', 'slam', t=q); once('trois2', 'hit', t=q + .02)
            if 0 < t - q < .25:
                img = shake(img, t, 2)
            zk = ease(clamp((t - q - .5) / 1.0))
            cam = (1 + .06 * ease(t / 2) + .34 * zk, 90, lerp(160, 262, zk))
            fxd.update(tension=.1 + .35 * k, choc=.6 * math.exp(-(t - q) * 7) if t > q else 0)
        elif t < b:                                                   # les copies se multiplient
            tt = t - a
            img = telephones(t, tt - .15)
            for i in range(8):
                once(('win', i), 'boop' if i % 2 else 'key', t=a + .15 + i * .22)
            if tt > 2.05:                                             # elles sont dans ses lunettes
                u = tt - 2.05
                e_ = telephones(t, 3)
                img = closeup(e_, u, 'inquiet', light='ecran', shot='gros', yaw=.45, look=(.05, .0), reflect=e_.crop((0, 50, 180, 250)).resize((60, 66), Image.BILINEAR), eclat=-.62, geste='doigt' if False else None)
                cam = (1.02 + .10 * ease(u), 90, 165)
                once('soupir', 'breath', t=b - .9)
            else:
                cam = (1 + .14 * ease(tt / 2), 90, 150)
            fxd['grade'] = 'froid'
        elif t < c:                                                   # un lycée ordinaire ; la lumière rouge sous la porte
            tt = t - b
            l = ease(clamp((tt - 1.1) / .5))
            img = lycee(t, l)
            caption(layer, "UN LYCÉE, CE SOIR", b + .2, t, y=286, accent=RED)
            once('cl', 'chime', t=b + .15); once('ne', 'buzz', t=b + .8); once('po', 'creak', t=b + 1.1); once('po2', 'whisper', t=b + 1.4)
            cam = (1 + .46 * ease(tt / (c - b)), 128, 196)
            fxd['tension'] = .1 + .35 * l
        elif t < d:                                                   # la liste des personnages : une ligne s'écrit toute seule
            tt = t - c
            q = .40
            n = int(max(0, tt - q) * 16)
            img = distribution(t, min(15, n))
            if n:
                once(('en', min(15, n)), 'paper' if n % 2 else 'key')
            once('ligne', 'reveal', t=c + q)
            kz = ease(clamp((tt - q + .2) / .5))
            cam = (1.03 + .20 * kz, 92, lerp(150, 222, kz))
            fxd.update(tension=.1 + .5 * kz, grade='cinema')
        else:                                                         # il se fige : derrière lui, un rideau rouge se lève
            tt = t - d
            noir_ = tt > 2.74
            lev = clamp((tt - .40) / .75)
            tete = quart((tt - 1.0) / .28)
            k = quart((tt - .85) / .25)
            with BOUCHE_PEUR:
                img = closeup(None, tt, 'inquiet', 'terreur', k, fond=_derriere(t, tt, lev), **peur(k), light={**face.LUMIERES['chaud'], 'contre': (((.85, .3, -.4), (255, 60, 60), .4 + .6 * lev),)}, shot=(46, 54, 188), yaw=lerp(.10, .62, tete),
                              look=(0, .02) if tt < .7 else (.36, .06), blink=True if tt < .6 else False, derive=0, vent=.7 if 1.05 < tt < 1.25 else 0, dim=.9 if not noir_ else .08)
            if noir_:
                eclairer(img, [], (.08, .06, .12))
            once('vel', 'scurry', t=d + .40); once('vel2', 'creak', t=d + .45); once('vel3', 'reveal', t=d + .95); once('pa', 'step', 'stone', t=d + 1.85); once('pb', 'step', 'stone', t=d + 2.25); once('ds', 'drip', t=d + .2); once('lmp', 'switch', t=d + 2.74)
            cam = (1 + .10 * ease(tt / 2.8), 98, 160)
            fxd.update(tension=.12 + .28 * k, vignette=.32, choc=.35 * math.exp(-(tt - .95) * 7) if tt > .95 else 0)
        return img, cam, layer, fxd


@lru_cache(None)
def _visiteur_final():
    v = _visiteur().resize((120, 224), Image.NEAREST)
    a = np.array(v).astype(np.float32)
    noir = (a[:, :, 3] > 0) & (a[:, :, :3].sum(2) < 330)
    a[noir, :3] = np.clip(a[noir, :3] * 1.15 + np.array((10, 2, 8)), 0, 255)
    v = Image.fromarray(a.astype(np.uint8))
    return rim_light(rim_light(v, (255, 70, 60), 'gauche', .9), (255, 70, 60), 'droite', .9)


def _derriere(t, tt, lev):
    """Ce qu'il y a derrière lui à la fin : le velours se lève et découvre SCP-701-1, net, dans une lueur rouge."""
    im = fx.flouter(coffre(t, None, ecran=0, livre=False, lampe=.35, ambiance=(.26, .13, .20)), 3)
    p = clamp((tt - 1.8) / .7)                                             # deux pas vers nous
    x, y = 134 - 5 * round(p * 2) / 2, 74 + 6 * round(p * 2) / 2
    glow(im, x, y + 60, 112, (255, 46, 46), 1.0); glow(im, x, y + 26, 56, (255, 120, 90), .7)
    poser(im, _visiteur_final(), x - 60, y)
    bas = int(lerp(300, 22, ease(lev)))
    r = _rideau_flou(); im.paste(r.crop((0, r.height - bas, W, r.height)), (0, 0))
    for q in range(8):                                                     # l'ombre du rideau sur ce qu'il découvre
        DR(im).line([0, bas + q, W, bas + q], fill=(10, 2, 8, 150 - q * 18))
    return im


@lru_cache(None)
def _rideau_flou():
    b = new(W, H, rgba((40, 8, 20))); b.alpha_composite(velours(W, H, 15, 3)); eclairer(b, [(110, 200, 200, (255, 226, 190), .85)], (.30, .24, .30))
    return fx.flouter(b, 1.5)


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("door", 0.7), ("wipe", 0.5), ("black", 0.6), ("cross", 0.5), ("black", 0.6), ("flash", 0.3)]

SOUND = {
    "surface": ["stone", "stone", "wood", "wood", "wood", "wood", "stone"],
    "ambience": ["hum", "hum", "none", "none", "none", "muffled", "hum"],
    "music": [(0, 2.4, "dark"), (0, ("ce soir", 0, 6.2), "curious"), (3, ("puis elle tend", -.1, 10.1), "dark"), (4, 0.0, "curious"), (4, ("d'un coup", .15, 1.8), "silence"), (4, ("elle s'arrête", .8, 3.8), "dark"),
              (5, ("la cassette", -.1, 6.1), "silence"), (6, 0.0, "curious"), (6, ("si ton lycée", -.1, 6.4), "dark"), (6, ("abonne", 2.53, 11.3), "cut")],
    "root": 2,
    # musique de cour ancienne et funèbre : univers « rituel » (cloches), une pavane qui trébuche sur le la bémol et le mi bémol
    "theme": {"univers": "rituel", "bpm": 74,
              "motif": [(0, 74), (1.5, 69), (2, 77), (3, 76), (4, 74), (5.5, 80), (6, 77), (8, 75), (9, 79), (10.5, 82), (11, 79), (12, 77), (13.5, 76), (14, 74),
                        (16, 81), (17.5, 77), (18, 74), (19, 69), (20, 70), (21, 74), (22.5, 77), (24, 79), (25.5, 75), (26, 70), (28, 69), (29, 73), (30.5, 76)]},
}

META = {
    "title": "Dr Pixel - Épisode 29 : La pièce maudite (SCP-701)",
    "file": "DrPixel-EP029-SCP-701.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel et la pièce maudite, SCP-701",
    "caption": ("Cette pièce de théâtre réécrit son texte toute seule... et elle compte sur son public 🎭 "
                "Tu prendrais une place au premier rang, toi ? "
                "#scp #scpfoundation #scp701 #pixelart #animation "
                "· SCP-701 par tinwatchman, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Cette pièce de théâtre tue ses acteurs. Ensuite, elle s'occupe du public. Ce soir, le docteur Pixel a rendez-vous avec elle."},
    {"text": "Voici SCP-701, une tragédie de 1640. L'auteur est inconnu. L'éditeur a disparu des registres. Les derniers originaux dorment derrière trois serrures.",
     "say": "Voici S.C.P. sept zéro un, une tragédie de seize cent quarante. L'auteur est inconnu. L'éditeur a disparu des registres. Les derniers originaux dorment derrière trois serrures."},
    {"text": "Une semaine avant la première, les acteurs changent de texte. Tous ensemble, sans hésiter. Et ils jurent que rien n'a changé."},
    {"text": "Le soir venu, une silhouette entre en scène. Elle n'est pas dans la distribution. Personne ne la voit. Acte après acte, elle revient. Puis elle tend un poignard. Un vrai."},
    {"text": "Arrive le banquet. D'un coup, la troupe la voit. Elle s'arrête devant le trône. La suite, je te l'épargne. Aucun acteur n'en sort vivant."},
    {"text": "Les projecteurs s'éteignent. Dans la salle, chacun se jette sur son voisin. Et la cassette s'arrête là."},
    {"text": "Plus d'une représentation sur trois finit ainsi. Et le texte circule sur Internet. Si ton lycée monte une vieille tragédie, lis bien la distribution. Abonne-toi, avant le lever du rideau."},
]
