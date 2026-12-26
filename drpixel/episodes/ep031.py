"""Dr Pixel - Épisode 31 : « Les douze nuits » (SCP-4666, The Yule Man). FORMAT v3 « horreur rétro ».
Faits tirés de l'article : l'activité du 21 décembre au 2 janvier, les maisons isolées sous la neige avec un jeune enfant, l'observation au loin (nuits 1 à 7), les pas
sur le toit et l'odeur (nuits 8 à 11), la douzième nuit et ses deux issues, le sac, la brosse aux 43 dents de lait (Pays-Bas, 2006), les tunnels et les jouets
(entretien de 2018, « when you can't make the toys, you become the toys »). Mise en scène inventée : le docteur monte la garde, la chute à la fenêtre.
Contenu sensible : carton d'avertissement ; aucune violence à l'image (lumières qui s'éteignent, ours abandonné, tabouret vide) ; aucun enfant blessé n'est montré ;
le personnage, sans vêtement dans l'article, reste une silhouette décharnée ou un visage, sans aucun détail du corps.
« La sixième nuit » de la scène 7 est celle du 26 au 27 décembre, date de publication.
SCP-4666 by Hercules Rockefeller, SCP Wiki, CC BY-SA 3.0."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import *
import face
import fx
from fx import (doctor, caption, typewriter, once, auto_blink, ground_shadow, snow_layers, crop2, shake, silhouette,
                closeup, reaction, epaule, faisceau, poussieres, titre, quand, minutage, rim_light)
from decor import matiere, sol, salir, fissures, ombrer, eclairer, reflet, brume, bruit, en_couleurs

FORMAT = "v3"

BLACK = (10, 8, 14)
INK = (18, 16, 28)
AMBER = (255, 200, 112)
COLD = (170, 200, 255)
LUNE = (190, 212, 255)
AURORE = (96, 240, 176)
ROUGE = (214, 48, 58)
OS = (232, 222, 194)
BOIS = (128, 84, 54)
PEAU, PEAU_D, PEAU_L = (128, 140, 164), (74, 84, 114), (184, 198, 218)
CRIN = (216, 222, 234)
OEIL = (236, 246, 255)

# ============================================================ outils
def _masque(f, w=W, h=H):
    m = Image.new("L", (w, h), 0); f(ImageDraw.Draw(m)); return m


def _coller(dst, tex, masque, at=(0, 0)):
    t = tex.copy(); t.putalpha(masque); dst.alpha_composite(t, at)


def pal(x, n=4):
    return round(clamp(x) * n) / n


def x2(im, k=2):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def voile(img, col, a):
    if a > 0:
        img.alpha_composite(new(W, H, rgba(col, int(255 * clamp(a)))))
    return img


def bougie(img, x, y, t, i=0, h=7, halo=26):
    d = DR(img); f = .8 + .2 * math.sin(t * 13 + i * 2) * math.sin(t * 7 + i)
    d.rectangle([x - 1, y - h, x + 1, y], fill=rgba((226, 214, 186))); d.point((x + 1, y - h + 2), fill=rgba((170, 150, 126)))
    glow(img, x, y - h - 3, halo, AMBER, .55 * f)
    o = round(math.sin(t * 9 + i * 3))
    d.line([x, y - h - 4, x, y - h - 1], fill=rgba((255, 170, 60))); d.point([(x + (o if o > 0 else 0), y - h - 5), (x, y - h - 3)], fill=rgba((255, 244, 190)))


# ============================================================ LUI, en pied : une silhouette décharnée, jamais de détail
def _membre(d, p, q, w0, w1, c=PEAU, cl=PEAU_L, cd=PEAU_D):
    a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = -math.sin(a), math.cos(a)
    d.polygon([(p[0] + nx * w0, p[1] + ny * w0), (q[0] + nx * w1, q[1] + ny * w1), (q[0] - nx * w1, q[1] - ny * w1), (p[0] - nx * w0, p[1] - ny * w0)], fill=rgba(c))
    s = 1 if nx < 0 else -1
    d.line([(p[0] + s * nx * w0 * .8, p[1] + s * ny * w0 * .8), (q[0] + s * nx * w1 * .8, q[1] + s * ny * w1 * .8)], fill=rgba(cl))
    d.line([(p[0] - s * nx * w0 * .9, p[1] - s * ny * w0 * .9), (q[0] - s * nx * w1 * .9, q[1] - s * ny * w1 * .9)], fill=rgba(cd))
    d.ellipse([q[0] - w1 - .6, q[1] - w1 - .6, q[0] + w1 + .6, q[1] + w1 + .6], fill=rgba(c))


def _main(d, x, y, s=1):
    for i, o in enumerate((-3, -1, 1, 3)):
        d.line([x + o * .5, y, x + o, y + 11 - abs(o) + (i % 2)], fill=rgba(PEAU if i % 2 else PEAU_D))


@lru_cache(64)
def lui(pose='debout', ph=0, yeux=True):
    """debout (de face, bras ballants), marche (de profil, le sac sur le dos ; ph 0..7), plie (recroquevillé sous un toit). Toile 116x180, pieds à y=174."""
    im = new(116, 180); d = ImageDraw.Draw(im); OMBRE = (52, 60, 88)
    if pose == 'debout':
        for s in (-1, 1):
            _membre(d, (58 + 7 * s, 98), (58 + 9 * s, 132), 4.4, 2.6, mix(PEAU_D, PEAU, .4), PEAU, OMBRE); _membre(d, (58 + 9 * s, 132), (58 + 8 * s, 170), 2.8, 2)
            d.ellipse([58 + 9 * s - 4, 128, 58 + 9 * s + 4, 137], fill=rgba(PEAU)); d.polygon([(58 + 6 * s, 170), (58 + 11 * s, 170), (58 + 15 * s, 175), (58 + 5 * s, 175)], fill=rgba(PEAU_D))
        d.polygon([(38, 44), (78, 44), (73, 60), (70, 74), (65, 86), (70, 98), (66, 110), (59, 102), (57, 102), (50, 110), (46, 98), (51, 86), (46, 74), (43, 60)], fill=rgba(OMBRE))
        d.polygon([(38, 44), (78, 44), (74, 62), (42, 62)], fill=rgba(PEAU_D))
        for y in (52, 57, 62, 67):
            d.line([45, y, 54, y + 2], fill=rgba(PEAU)); d.line([62, y + 2, 71, y], fill=rgba(PEAU))
        for s in (-1, 1):
            _membre(d, (58 + 20 * s, 45), (58 + 25 * s, 84), 3, 2.2); _membre(d, (58 + 25 * s, 84), (58 + 22 * s, 122), 2.4, 1.7); _main(d, 58 + 22 * s, 122)
        d.rectangle([55, 32, 61, 45], fill=rgba(PEAU_D)); hx, hy = 58, 22
    elif pose == 'marche':
        a = ph / 8 * math.tau
        for s, o in ((1, 0), (-1, math.pi)):
            k = math.sin(a + o); lv = max(0, math.cos(a + o)) * 7
            g, p = (60 + 13 * k + 5, 132 - lv * .6), (58 + 22 * k, 171 - lv)
            c = (PEAU, PEAU_L, PEAU_D) if s < 0 else (PEAU_D, PEAU, OMBRE)
            _membre(d, (56, 94), g, 4, 2.8, *c); _membre(d, g, p, 2.9, 2, *c); d.polygon([(p[0] - 3, p[1]), (p[0] + 9, p[1] + 1), (p[0] + 11, p[1] + 4), (p[0] - 3, p[1] + 4)], fill=rgba(c[0]))
        d.polygon([(46, 60), (62, 42), (76, 46), (72, 66), (63, 100), (49, 100)], fill=rgba(OMBRE))
        d.line([(72, 48), (68, 66), (62, 96)], fill=rgba(PEAU_D))
        d.ellipse([2, 38, 58, 116], fill=rgba((96, 72, 56))); d.polygon([(30, 44), (62, 38), (70, 46), (48, 62)], fill=rgba((96, 72, 56)))          # le sac
        d.chord([2, 38, 58, 116], 100, 200, fill=rgba((70, 50, 44))); d.arc([6, 42, 54, 112], 200, 300, fill=rgba((150, 118, 88)))
        for q in ((20, 60, 26, 98), (34, 58, 42, 104), (12, 74, 14, 92)):
            d.line(q, fill=rgba((70, 50, 44)))
        d.rectangle([24, 82, 34, 92], fill=rgba((124, 60, 54))); d.rectangle([24, 82, 34, 92], outline=rgba((62, 42, 40)))
        _membre(d, (70, 48), (82, 68), 3, 2.2); _membre(d, (82, 68), (66, 44), 2.2, 1.8)
        hx, hy = 82, 34; d.polygon([(68, 44), (76, 48), (84, 38), (78, 32)], fill=rgba(PEAU_D))
    else:                                              # plie : genoux aux épaules, la tête touche les poutres
        d.polygon([(26, 118), (40, 84), (66, 70), (80, 80), (70, 104), (50, 150), (30, 154)], fill=rgba(OMBRE))
        for i in range(5):
            d.line([36 + i * 8, 96 - i * 5, 44 + i * 7, 108 - i * 4], fill=rgba(PEAU_D))
        _membre(d, (36, 146), (74, 104), 4, 3, PEAU_D, PEAU, OMBRE); _membre(d, (74, 104), (66, 170), 3, 2, PEAU_D, PEAU, OMBRE)
        _membre(d, (34, 148), (60, 100), 4.4, 3.2); _membre(d, (60, 100), (46, 170), 3.2, 2.2); d.polygon([(42, 170), (62, 171), (62, 175), (42, 175)], fill=rgba(PEAU))
        _membre(d, (72, 80), (96, 120), 3, 2.4); _membre(d, (96, 120), (84, 160), 2.4, 1.8); _main(d, 84, 160)
        hx, hy = 86, 82
    d.ellipse([hx - 10, hy - 14, hx + 10, hy + 13], fill=rgba(PEAU)); d.chord([hx - 10, hy - 14, hx + 10, hy + 13], 60, 200, fill=rgba(PEAU_D))
    d.polygon([(hx - 6, hy + 6), (hx + 6, hy + 6), (hx + 3, hy + 25), (hx - 2, hy + 29)], fill=rgba(CRIN)); d.line([hx - 1, hy + 9, hx, hy + 26], fill=rgba((150, 158, 180)))
    for s in (-1, 1):
        d.polygon([(hx + s * 7, hy - 12), (hx + s * 11, hy - 4), (hx + s * 13, hy + 24), (hx + s * 9, hy + 32), (hx + s * 8, hy + 2)], fill=rgba(CRIN)); d.line([hx + s * 10, hy, hx + s * 11, hy + 26], fill=rgba((150, 158, 180)))
        d.ellipse([hx + s * 4 - 3, hy - 4, hx + s * 4 + 3, hy + 2], fill=rgba((22, 20, 36)))
        if yeux:
            d.point([(hx + s * 4, hy - 1), (hx + s * 4, hy - 2)], fill=rgba(OEIL))
    d.line([hx, hy, hx + 1, hy + 4], fill=rgba(PEAU_D)); d.line([hx - 3, hy + 7, hx + 3, hy + 7], fill=rgba((36, 28, 44)))
    im = outline(im); im.tete = (hx, hy)
    return im


T_ = ((22, 20, 40), (48, 52, 86), (78, 88, 128), (114, 128, 166), (156, 174, 206), (200, 216, 236))          # ses tons de peau, du creux à l'arête


@lru_cache(64)
def tete(rire=0.0, regard=0, paup=1.0):
    """Le visage de SCP-4666, à plat (demi-taille puis x2) : un vieillard décharné, orbites creuses, cheveux blancs, une bouche trop large."""
    im = new(90, 160); d = ImageDraw.Draw(im); C = [rgba(c) for c in T_]; B, BD, BL = rgba((178, 190, 216)), rgba((108, 120, 162)), rgba((232, 240, 252)); cx = 45
    d.polygon([(20, 40), (28, 22), (45, 16), (62, 22), (70, 40), (74, 84), (78, 134), (70, 150), (64, 112), (26, 112), (20, 150), (12, 134), (16, 84)], fill=BD)             # cheveux derrière
    d.polygon([(38, 98), (52, 98), (54, 126), (74, 136), (86, 160), (4, 160), (16, 136), (36, 126)], fill=C[1])                                                         # cou et épaules
    d.line([(38, 104), (42, 132)], fill=C[2]); d.line([(52, 104), (48, 132)], fill=C[2]); d.line([(20, 138), (42, 134)], fill=C[3]); d.line([(48, 134), (70, 138)], fill=C[2]); d.line([(18, 141), (42, 137)], fill=C[0])
    d.polygon([(28, 34), (36, 24), (45, 21), (54, 24), (62, 34), (64, 52), (61, 66), (58, 80), (53, 100), (45, 108), (37, 100), (32, 80), (29, 66), (26, 52)], fill=C[3])     # crâne
    d.polygon([(54, 24), (62, 34), (64, 52), (61, 66), (58, 80), (53, 100), (45, 108), (47, 98), (52, 82), (55, 66), (58, 50), (56, 34)], fill=C[2])                            # côté dans l'ombre
    d.polygon([(33, 32), (42, 26), (48, 27), (44, 36), (34, 40)], fill=C[4]); d.line([(34, 32), (42, 27)], fill=C[5])
    for y, a, b in ((33, 34, 54), (37, 33, 56), (41, 35, 55)):                                                                                                           # rides du front
        d.line([(a, y + 1), (a + 5, y), (45, y + 1), (b - 5, y), (b, y + 1)], fill=C[1 if y == 37 else 2])
    d.polygon([(30, 68), (38, 72), (40, 88), (36, 94), (32, 80)], fill=C[1]); d.polygon([(60, 68), (52, 72), (50, 88), (54, 94), (58, 80)], fill=C[0])                            # joues creuses
    d.polygon([(28, 64), (38, 67), (40, 70), (31, 69)], fill=C[5]); d.polygon([(62, 64), (52, 67), (50, 70), (59, 69)], fill=C[3])                                                # pommettes
    for s_ in (-1, 1):                                                                                                                                                   # orbites
        x = cx + s_ * 10; d.ellipse([x - 8, 45, x + 8, 63], fill=C[1]); d.ellipse([x - 7, 47, x + 7, 62], fill=C[0]); d.line([(x - 8, 46 + (s_ > 0) * -1), (x, 43), (x + 8, 46 - (s_ < 0))], fill=C[4 if s_ < 0 else 3], width=2)
        d.arc([x - 7, 52, x + 7, 67], 30, 150, fill=C[2])
        h = max(0, round(4 * paup))
        if h:
            d.ellipse([x - 4, 55 - h, x + 4, 55 + h], fill=rgba((226, 236, 246))); d.ellipse([x - 4, 55 - h, x + 4, 55 + h], outline=rgba((130, 146, 180))); d.rectangle([x - 1 + regard, 54, x + regard, 56], fill=rgba((12, 10, 22)))
        else:
            d.line([x - 5, 56, x + 5, 56], fill=C[3])
        for q in range(-7, 6, 3):
            d.line([x + q, 43, x + q + 2 * s_, 40], fill=B)                                                                                                              # sourcils en broussaille
    d.polygon([(45, 50), (49, 72), (45, 77), (40, 74), (42, 60)], fill=C[4]); d.polygon([(46, 50), (51, 74), (45, 77), (47, 66)], fill=C[1]); d.line([(43, 56), (42, 70)], fill=C[5]); d.point([(42, 75), (48, 75)], fill=C[0])
    w = 7 + 6 * rire; o = 1 + 5 * rire                                                                                                                                    # bouche
    d.polygon([(cx - w, 85 - 4 * rire), (cx, 86), (cx + w, 85 - 4 * rire), (cx + w - 3, 86 + o), (cx, 87 + o), (cx - w + 3, 86 + o)], fill=rgba((14, 8, 20)))
    if rire > .3:
        for q in range(int(-w) + 2, int(w) - 1, 2):                                                                                                                       # des dents qui n'ont rien d'humain
            y = 86 - 3.4 * rire * (abs(q) / w) ** 1.6; d.line([cx + q, y, cx + q, y + 2 + (q % 4 == 0)], fill=rgba((214, 206, 176)))
    for s_ in (-1, 1):
        d.line([(cx + s_ * 7, 75), (cx + s_ * (w + 2), 85 - 5 * rire)], fill=C[1])
    r = rng(46)
    for i in range(17):                                                                                                                                                  # barbe rare
        x = 34 + i * 1.4; y0 = 93 + (6 - abs(i - 8)) * .9; L = 12 + 26 * (1 - abs(i - 8) / 9) + r.uniform(-4, 5); d.line([(x, y0), (x + r.uniform(-1, 1), y0 + L * .5), (cx + (x - cx) * .5, y0 + L)], fill=(B, BD, BL)[i % 3])
    for s_ in (-1, 1):                                                                                                                                                   # mèches devant
        for i in range(8):
            x0 = cx + s_ * (1 + i * 2.1); x1 = cx + s_ * (19 + i * 1.3); L = 96 + r.randint(-14, 40)
            d.line([(x0, 19 + i * .4), (cx + s_ * (13 + i * 1.6), 30 + i), (x1, 60 + i), (x1 + s_ * 2, L), (x1 + s_ * r.uniform(-2, 4), L + 10)], fill=(B, BD, BL, B)[(i + (s_ > 0)) % 4], width=2 if i % 3 else 1)
    im = outline(im, (12, 10, 26, 255), diag=True)
    o_ = x2(im); o_.yeux = [((cx + s_ * 10) * 2, 110) for s_ in (-1, 1)]
    return o_


def face_lui(fond, tt, rire=0.0, k=1.0, dy=0, lum=1.0, regard=0, paup=1.0, halo=.7):
    im = fx.backdrop(fond, 3.5, .8, 1.3); t_ = tete(round(rire * 4) / 4, regard, paup); lay = new(W, H); paste(lay, t_, 0, max(0, round(dy + math.sin(tt * 1.8)))) if dy >= 0 else lay.paste(t_, (0, int(dy + round(math.sin(tt * 1.8)))))
    lay = rim_light(lay, (170, 206, 255), 'gauche', .7)
    if lum != 1:
        a = np.array(lay).astype(np.float32); a[:, :, :3] = np.clip(a[:, :, :3] * lum, 0, 255); lay = Image.fromarray(a.astype(np.uint8))
    im.alpha_composite(lay)
    if paup > .2:
        for x, y in t_.yeux:
            glow(im, x, y + dy, 11, OEIL, halo)
    return im


@lru_cache(None)
def dos():
    """Son dos au premier plan : crâne, cheveux rares, omoplates et vertèbres (demi-taille puis x2)."""
    im = new(90, 120); d = ImageDraw.Draw(im); C = [rgba(c) for c in T_]; B, BD, BL = rgba((150, 164, 200)), rgba((84, 96, 140)), rgba((206, 218, 242))
    d.polygon([(28, 50), (42, 50), (46, 66), (66, 74), (74, 92), (80, 120), (0, 120), (0, 74), (22, 66)], fill=C[1])
    d.polygon([(46, 66), (66, 74), (74, 92), (80, 120), (72, 120), (64, 92), (56, 78)], fill=C[2]); d.line([(46, 66), (66, 74), (74, 92), (80, 119)], fill=C[4])
    d.polygon([(42, 84), (60, 82), (62, 100), (50, 114), (44, 100)], fill=C[2]); d.line([(43, 84), (60, 82), (62, 99)], fill=C[3]); d.line([(62, 101), (52, 113)], fill=C[1]); d.polygon([(26, 84), (10, 82), (6, 100), (18, 114), (24, 100)], fill=rgba(mix(T_[1], T_[2], .5))); d.line([(26, 84), (10, 82)], fill=C[2])
    for y in range(66, 120, 6):
        d.ellipse([32, y, 37, y + 4], fill=C[3]); d.line([32, y + 5, 37, y + 5], fill=C[0])
    d.ellipse([14, 6, 54, 56], fill=C[2]); d.chord([14, 6, 54, 56], 280, 60, fill=C[3]); d.ellipse([52, 30, 57, 40], fill=C[3]); d.line([57, 32, 57, 38], fill=C[4])
    r = rng(12)
    for i in range(26):
        x = 15 + i * 1.55; y0 = 8 + 20 * abs((i - 12) / 13) ** 2; L = 66 + r.randint(-10, 26) - abs(i - 12) * .8; q = x + (x - 34) * .22
        d.line([(34 + (x - 34) * .55, y0 + 2), (x, 28), (q, 50), (q + r.uniform(-2, 2), L)], fill=(BD, B, BD, C[1], BL if i > 18 else B)[i % 5], width=1 + (i % 3 > 0))
    return x2(outline(im, (12, 10, 26, 255)))


def lui_ombre(pose, ph=0, k=1.0, col=(20, 22, 42), bord=(120, 160, 230), cote='gauche', flip=False, yeux=.9, fond=.42, force=.75):
    """Sa silhouette en contre-jour, à l'échelle k ; seuls les yeux se devinent. Rend (image, position des yeux)."""
    s = lui(pose, ph); hx, hy = s.tete
    a = np.array(s).astype(np.float32); m = a[:, :, 3] > 0; lum = a[:, :, :3].mean(2, keepdims=True) / 128
    a[:, :, :3] = np.where(m[:, :, None], np.array(col, np.float32) * (1 - fond) + (a[:, :, :3] * .55 + np.array(col, np.float32) * lum * .9) * fond, 0)
    b = rim_light(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), bord, cote, force)
    d = ImageDraw.Draw(b)
    for q in (-4, 4):
        d.point([(hx + q, hy - 1), (hx + q, hy - 2)], fill=rgba(mix(col, OEIL, yeux)))
    if flip:
        b = b.transpose(FLIP); hx = b.width - 1 - hx
    if k != 1:
        b = fx.agrandir(b, k) if k in (2, 3) else b.resize((max(1, int(b.width * k)), max(1, int(b.height * k))), Image.NEAREST)
    return b, (hx * k, hy * k)


def poser_lui(img, x, sol_, pose='debout', ph=0, k=1.0, halo=.5, **kw):
    b, (hx, hy) = lui_ombre(pose, ph, k, **kw)
    x0, y0 = int(x - b.width / 2), int(sol_ - 174 * k)
    if x0 > -b.width and x0 < W:
        lay = new(W, H); lay.paste(b, (x0, y0)); img.alpha_composite(lay)
        for q in (-4, 4):
            glow(img, x0 + hx + q * k, y0 + hy - k, 3 + 4 * k, OEIL, halo)


def yeux_lui(img, x, sol_, pose='debout', k=1.0, flip=False, force=1.0):
    """Ses yeux, rallumés après l'éclairage de la scène : deux points nets et leur halo."""
    if force <= 0:
        return
    hx, hy = lui(pose).tete; hx = 115 - hx if flip else hx
    x0, y0, n = int(x - int(116 * k) / 2), int(sol_ - 174 * k), 1 if k > .7 else 0
    for q in (-4, 4):
        ex, ey = x0 + (hx + q) * k, y0 + (hy - 1) * k
        glow(img, ex, ey, 1.2 + 7.8 * k, OEIL, (.8 if k > .7 else .35) * force); DR(img).rectangle([ex - n, ey - n, ex, ey], fill=rgba((244, 250, 255), int(255 * force)))


# ============================================================ dehors : la neige, l'aurore, la maison rouge
@lru_cache(None)
def _nuit():
    s = dither_grad(W, H, [(0, (8, 10, 32)), (.38, (18, 34, 74)), (.68, (52, 92, 122)), (1, (70, 110, 130))], 16)
    d = ImageDraw.Draw(s); r = rng(12)
    for i in range(110):
        x, y = r.randrange(W), int(r.random() ** 1.3 * 190)
        d.point((x, y), fill=rgba(mix((90, 110, 160), (240, 246, 255), r.random())))
        if i % 14 == 0:
            d.point([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)], fill=rgba((110, 134, 190)))
    return s


def aurore(img, t, force=1.0, y0=112):
    """Rideaux d'aurore boréale : bas net et vert, haut violet qui s'efface."""
    x = np.arange(W); yy = np.arange(H)[:, None]
    a = np.array(img).astype(np.float32)
    for q, (dy, sp, am) in enumerate(((0, .22, 1.0), (-34, -.16, .62))):
        yc = y0 + dy + 17 * np.sin(x * .032 + t * sp + q * 2) + 7 * np.sin(x * .085 - t * .5 + q)
        inten = (.55 + .45 * np.sin(x * .21 + t * 1.1 + q)) * (.6 + .4 * np.sin(x * .05 - t * .35 + q * 3)) * am * force
        u = yc[None] - yy
        k = np.where(u >= 0, np.exp(-np.clip(u, 0, 400) / 46), np.exp(np.clip(u, -200, 0) / 3.0)) * inten[None]
        k = np.floor(k * 12 + BAYER[np.arange(H) % 4][:, np.arange(W) % 4]) / 12 * .95
        m = np.clip(u / 60, 0, 1)[:, :, None]
        c = np.array(AURORE, np.float32) * (1 - m) + np.array((130, 84, 214), np.float32) * m
        a[:, :, :3] += (255 - a[:, :, :3]) / 255 * c * k[:, :, None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    return img


@lru_cache(None)
def sapin(h, seed, col=(40, 74, 84), neige=(206, 222, 246), charge=.46):
    """Sapin en étages : branches tombantes, paquets de neige éclairés à gauche."""
    w = int(h * .58) | 1; im = new(w + 4, h + 5); px = im.load(); r = rng(seed); n = max(3, round(h / 17)); c = w // 2 + 2
    for y in range(h - h // 9, h + 3):
        for q in range(-max(1, h // 30), max(1, h // 30) + 1):
            px[c + q, y] = rgba((44, 34, 40))
    H_ = h - h // 11; pas = H_ / (n + .35)
    for e in range(n - 1, -1, -1):                                   # du bas vers le haut : chaque étage recouvre le suivant
        y0, hh = e * pas - (pas * .35 if e else 0), pas * 1.42; la = (w / 2) * ((e + 1) / n) ** .82
        bas = [r.uniform(-.16, .10) + .13 * math.sin(x * 1.9 + e) for x in range(w + 4)]; nei = [r.uniform(-.09, .09) + .10 * math.sin(x * .8 + e * 2) for x in range(w + 4)]
        for y in range(int(max(0, y0)), int(min(H_, y0 + hh * 1.12))):
            f = max(0.0, (y - y0) / hh); half = la * (.10 + .92 * f ** .85)
            for x in range(int(-half), int(half) + 1):
                u = x / max(1, half)
                if not 0 <= c + x < w + 4 or f > .84 + .14 * abs(u) + bas[c + x]:
                    continue
                k = mix(col, (12, 20, 42), clamp(.18 + (u + .5) * .42 + (f > .74 + bas[c + x]) * .28 + r.uniform(-.10, .10)))
                if f < charge + .30 * abs(u) + nei[c + x] - (.22 if u > .35 else 0):
                    k = mix(neige, (98, 126, 188), clamp(.10 + (u + .6) * .42 + f * .25 + r.uniform(-.07, .07)))
                px[c + x, y] = rgba(k)
    return im


def _sap(img, x, y, h, seed, **k):
    s = sapin(h, seed, **k); lay = new(img.width, img.height); lay.paste(s, (int(x - s.width / 2), int(y - s.height + 3))); img.alpha_composite(lay)


@lru_cache(None)
def neige_sol(h, seed=2, base=(150, 172, 222), w=W):
    b = bruit(w, h, 24, seed, 4, 3.4); gy, gx = np.gradient(b * 9)
    v = .62 + (b - .5) * .36 - gy * .42 - gx * .20 + (bruit(w, h, 2, seed + 3, 1) - .5) * .07
    v[np.random.RandomState(seed).rand(h, w) > .994] = .99
    return en_couleurs(np.clip(v, 0, .99).astype(np.float32), base, 10, eclat=.85, sombre=(26, 32, 78))


@lru_cache(None)
def lande(seed=1):
    """La forêt au loin et le champ de neige (transparent en haut)."""
    im = new(W, H); r = rng(seed * 77)
    for lay, (y, n, h0, h1, c) in enumerate(((200, 30, 14, 30, (44, 74, 104)), (208, 24, 22, 46, (32, 58, 82)), (214, 15, 34, 66, (28, 50, 66)))):
        for i in range(n):
            _sap(im, i * W / (n - 1) + r.uniform(-4, 4), y + r.uniform(-1, 3), r.randint(h0, h1), r.randrange(9), col=c, neige=mix((120, 148, 198), (190, 208, 238), lay / 2))
    im.alpha_composite(neige_sol(116, 2 + seed), (0, 204))
    ombrer(im, (0, 204, W, 232), 'haut', .45, 26)
    return im


FEN = ((11, 42, 22, 53), (48, 42, 59, 53), (30, 19, 40, 28))


@lru_cache(None)
def maison(lits=(1, 1, 1)):
    """La maison rouge, 76x74, bas des murs à y=68. lits = quelles fenêtres sont allumées."""
    im = new(76, 74); d = ImageDraw.Draw(im)
    im.paste(matiere('planches', 62, 34, (158, 54, 50), 3, taille=5), (6, 34))
    d.rectangle([6, 34, 8, 67], fill=rgba((222, 224, 232))); d.rectangle([65, 34, 67, 67], fill=rgba((170, 178, 200)))
    d.rectangle([48, 3, 55, 16], fill=rgba((104, 84, 84))); d.rectangle([47, 1, 56, 4], fill=rgba((228, 236, 250)))
    d.polygon([(0, 37), (11, 11), (64, 11), (75, 37)], fill=rgba((196, 212, 240))); d.polygon([(0, 37), (4, 28), (71, 28), (75, 37)], fill=rgba((150, 172, 216)))
    d.line([(11, 11), (64, 11)], fill=rgba((244, 248, 255))); d.line([(0, 37), (75, 37)], fill=rgba((98, 118, 168)))
    for x in range(5, 72, 7):
        d.line([x, 38, x, 39 + (x * 5) % 4], fill=rgba((206, 224, 250)))
    d.polygon([(26, 30), (35, 13), (44, 30)], fill=rgba((144, 48, 46))); d.line([(25, 30), (35, 12), (45, 30)], fill=rgba((240, 246, 255)), width=2)
    d.rectangle([30, 48, 40, 67], fill=rgba((66, 42, 40))); d.rectangle([32, 50, 38, 65], fill=rgba((92, 58, 48))); d.point((38, 58), fill=rgba((230, 190, 90)))
    for (x0, y0, x1, y1), on in zip(FEN, lits):
        d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], fill=rgba((226, 228, 236)))
        d.rectangle([x0, y0, x1, y1], fill=rgba((255, 206, 110) if on else (24, 28, 52)))
        if on:
            d.rectangle([x0, y0, x1, y0 + 2], fill=rgba((255, 234, 170)))
        else:
            d.line([x0 + 1, y1 - 1, x0 + 5, y0 + 1], fill=rgba((52, 64, 104)))
        d.line([(x0 + x1) // 2, y0, (x0 + x1) // 2, y1], fill=rgba((92, 60, 54))); d.line([x0, (y0 + y1) // 2, x1, (y0 + y1) // 2], fill=rgba((92, 60, 54)))
    d.ellipse([-6, 64, 30, 78], fill=rgba((186, 204, 238))); d.ellipse([44, 65, 84, 80], fill=rgba((150, 172, 216))); d.rectangle([0, 69, 76, 74], fill=(0, 0, 0, 0))
    return outline(im)


def empreintes(img, pts, n, s=1.0):
    """Traces de pieds nus. pts = polyligne ; n = combien sont visibles ; elles rétrécissent vers le haut."""
    d = DR(img); tot = len(pts)
    for i in range(min(tot, int(n))):
        x, y = pts[i]; k = s * (.28 + (y - 206) / 90); o = (3.4 if i % 2 else -3.4) * k
        d.ellipse([x + o - 1.8 * k, y - 1.5 * k, x + o + 1.8 * k, y + 1.6 * k], fill=(56, 74, 138, 230))
        d.ellipse([x + o - 1.3 * k, y + 1.2 * k, x + o + 1.3 * k, y + 3.2 * k], fill=(56, 74, 138, 230))
        if k > .55:
            for q in range(4):
                d.point((x + o - 1.8 * k + q * 1.2 * k, y - 2.4 * k), fill=(56, 74, 138, 230))


def champ(t, lits=(1, 1, 1), mx=112, my=222, k=1, traces=None, aur=1.0, actors=(), ambiance=(.60, .66, .84), seed=1, avec=True, fumee=True):
    img = _nuit().copy(); aurore(img, t, aur); img.alpha_composite(lande(seed))
    m = maison(tuple(lits)); m = fx.agrandir(m, 2) if k == 2 else m
    if avec:
        if fumee:
            fx.smoke(img, t, mx - m.width / 2 + 52 * k, my - 68 * k, 12, (150, 164, 200))
        DR(img).ellipse([mx - 40 * k, my - 4, mx + 42 * k, my + 7 * k], fill=(38, 50, 104, 120))
        lay = new(W, H); lay.paste(m, (int(mx - m.width / 2), int(my - 68 * k))); img.alpha_composite(lay)
    if traces:
        empreintes(img, *traces)
    for f in actors:
        f(img)
    L = []
    if avec:
        for (x0, y0, x1, y1), on in zip(FEN, lits):
            if on:
                x, y = mx - m.width / 2 + (x0 + x1) / 2 * k, my - 68 * k + (y0 + y1) / 2 * k
                L.append((x, y, 26 * k, AMBER, .9))
                if y0 > 30:
                    L.append((x, my + 14 * k, 34 * k, AMBER, .75, .42))
    eclairer(img, L, ambiance)
    if avec:
        for (x0, y0, x1, y1), on in zip(FEN, lits):
            if on:
                glow(img, mx - m.width / 2 + (x0 + x1) / 2 * k, my - 68 * k + (y0 + y1) / 2 * k, 15 * k, AMBER, .5)
    snow_layers(img, t, 3, dens=.9)
    return img


def branches(t, dx=0, col=(12, 20, 34)):
    """Branches de sapin enneigées tout près de l'objectif (premier plan flou)."""
    im = new(W, H); d = ImageDraw.Draw(im)
    for (x, y, a, L) in ((-8, 30, .28, 96), (-10, 86, .10, 66), (188, 14, 2.75, 90), (190, 120, 3.05, 54), (-6, 300, -.35, 80), (190, 306, 3.55, 84)):
        x += dx * (1 if x < 90 else -1); a += .03 * math.sin(t * 1.1 + y)
        for i in range(0, int(L), 5):
            px, py = x + math.cos(a) * i, y + math.sin(a) * i; q = (1 - i / L) * 20 + 5
            for s in (-1, 1):
                d.line([px, py, px + math.cos(a + s * .9) * q, py + math.sin(a + s * .9) * q], fill=rgba(col), width=4)
        d.line([x, y - 3, x + math.cos(a) * L * .8, y - 3 + math.sin(a) * L * .8], fill=rgba((150, 170, 214)), width=3)
    return im


# ---- ses jambes au premier plan, dans la neige
@lru_cache(None)
def jambe():
    """Un mollet décharné et un pied nu, 78x336 : le genou reste hors champ. Talon au sol à y=322."""
    im = new(78, 336); d = ImageDraw.Draw(im); B, D_, L_, V = (104, 116, 150), (58, 66, 100), (160, 178, 212), (72, 82, 128)
    G = ((0, 14, 41), (60, 13, 42), (120, 9, 42), (160, 9, 41), (200, 13, 38), (240, 18, 34), (270, 19, 33), (300, 17, 34), (306, 15, 35))        # y, bord gauche, bord droit
    xs = [q[0] for q in G]; r = rng(3)
    for y in range(0, 306):
        a, b = np.interp(y, xs, [q[1] for q in G]), np.interp(y, xs, [q[2] for q in G]); lar = b - a
        for x in range(int(a), int(b) + 1):
            u = (x - a) / lar + r.uniform(-.03, .03); k = L_ if u < .14 else B if u < .56 else mix(B, D_, .55) if u < .74 else D_
            t_ = .38 + .05 * math.sin(y * .02)
            if abs(u - t_) < .05 and y > 30:
                k = L_                                                # l'arête du tibia
            elif t_ + .05 < u < t_ + .13 and y > 30:
                k = mix(B, D_, .7)
            im.putpixel((x, y), rgba(k))
    for v in (((17, 96), (15, 122), (18, 146), (16, 170), (19, 196)), ((34, 130), (31, 152), (34, 176), (31, 204)), ((31, 152), (28, 164), (29, 180))):
        d.line(v, fill=rgba(V))
    d.line([(14, 232), (18, 262), (17, 296)], fill=rgba(D_))                                   # tendon
    d.ellipse([18, 288, 29, 300], fill=rgba(B)); d.arc([18, 288, 29, 300], 160, 300, fill=rgba(L_)); d.arc([18, 288, 29, 300], 0, 120, fill=rgba(D_))
    d.polygon([(15, 300), (35, 297), (46, 307), (62, 313), (73, 320), (70, 326), (17, 326), (10, 319), (12, 308)], fill=rgba(B)); d.polygon([(11, 320), (73, 321), (70, 326), (17, 326)], fill=rgba(D_)); d.line([(35, 299), (46, 309), (60, 314)], fill=rgba(L_))
    for i in range(4):
        d.line([37 + i * 6, 305 + i * 2, 47 + i * 6, 318], fill=rgba(D_)); d.line([36 + i * 6, 305 + i * 2, 46 + i * 6, 318], fill=rgba(L_ if i < 2 else B))
    for i, x in enumerate((53, 59, 65, 71)):
        d.ellipse([x - 4, 315 - (i == 3), x + 3, 325], fill=rgba((L_, B)[i % 2])); d.arc([x - 4, 315, x + 3, 325], 20, 160, fill=rgba(D_)); d.rectangle([x, 316, x + 2, 318], fill=rgba((38, 36, 54)))
    return outline(im)


def pas_geants(t, t0=0.0):
    """Il passe devant l'objectif : deux jambes, l'une après l'autre."""
    img = champ(t, mx=128, my=216, aur=1.1)
    P = .92; av = []
    for i in range(-1, 5):
        u = (t - i * P * .78) / P                             # chaque pas : il descend, tient, puis remonte
        if u < -.05 or u > 1.95:
            continue
        x = 4 + i * 40
        haut = ease(clamp(1 - u / .32)) if u < .4 else ease(clamp((u - 1.35) / .5))
        y = 292 - 322 - 330 * haut + (4 if .32 < u < 1.35 else 0)
        av.append((x + 26 * (haut if u > .4 else -haut), y, u))
    d = DR(img)
    for x, y, u in av:
        if .3 < u < 1.5:
            d.ellipse([x + 2, 284, x + 80, 302], fill=(40, 54, 112, 150))
        lay = new(W, H); lay.paste(jambe(), (int(x), int(y))); lay = rim_light(lay, (150, 200, 255), 'gauche', .6); img.alpha_composite(lay)
        if .32 < u < 1.4:
            r = rng(int(x)); e = u - .32
            for q in range(18):                               # la neige gicle puis retombe
                vx, vy = r.uniform(-30, 34), r.uniform(20, 70)
                yy = 290 - vy * e + 190 * e * e
                if yy < 298:
                    d.rectangle([x + 34 + vx * e * 1.4, yy, x + 35 + vx * e * 1.4, yy + 1], fill=rgba((226, 236, 255)))
            d.ellipse([x + 4, 288, x + 30, 298], fill=rgba((186, 204, 240))); d.ellipse([x + 42, 290, x + 78, 299], fill=rgba((206, 222, 250)))
    for i in range(4):
        tt = t0 + i * P * .78 + P * .32
        once(('pas', i), 'step', 'snow', t=tt); once(('pasb', i), 'thud', t=tt)
    return img


# ============================================================ la chambre et sa fenêtre
@lru_cache(None)
def _cadre(clair=1.0):
    """La fenêtre vue de l'intérieur, plein écran : montants, givre, rideaux, un soldat de bois sur le rebord."""
    im = new(W, H); r = rng(6)
    mur = matiere('papier', W, H, (74, 86, 128), 5); b = matiere('bois', W, H, (150, 112, 84), 6, taille=12); v = matiere('planches', W, H, (150, 112, 84), 8, taille=9)
    _coller(im, mur, _masque(lambda m: (m.rectangle([0, 0, W, H], fill=255), m.rectangle([16, 20, 164, 252], fill=0))))
    _coller(im, v, _masque(lambda m: (m.rectangle([12, 14, 20, 254], fill=255), m.rectangle([160, 14, 168, 254], fill=255), m.rectangle([87, 20, 93, 252], fill=255))))
    _coller(im, b, _masque(lambda m: (m.rectangle([12, 14, 168, 22], fill=255), m.rectangle([20, 130, 160, 136], fill=255), m.rectangle([4, 248, 176, 260], fill=255))))
    d = DR(im)
    for q in ((20, 22, 20, 248), (93, 22, 93, 248), (20, 136, 160, 136)):
        d.line(q, fill=rgba((66, 46, 44)))
    d.line([4, 248, 176, 248], fill=rgba((214, 172, 130))); d.rectangle([4, 260, 176, 264], fill=(10, 10, 26, 150))
    g = bruit(W, H, 7, 14, 3); yy, xx = np.mgrid[0:H, 0:W]                                     # givre dans les coins des carreaux
    a = np.zeros((H, W, 4), np.uint8); a[:, :, :3] = (206, 226, 255)
    for (x0, y0, x1, y1) in ((21, 23, 86, 129), (94, 23, 159, 129), (21, 137, 86, 247), (94, 137, 159, 247)):
        e = np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, (y1 - yy) * .55))
        k = np.clip(1.10 - e / (3 + 34 * np.clip(g - .42, 0, 1) + 9 * (yy > y1 - 12)), 0, 1) * ((xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1))
        a[:, :, 3] = np.maximum(a[:, :, 3], np.floor(k * 6 + BAYER[yy % 4, xx % 4]) / 6 * 190)
    im.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    for s in (0, 1):                                                                           # rideaux
        c = new(40, 262); cd = ImageDraw.Draw(c)
        for x in range(34):
            k = .5 + .5 * math.sin(x * .72 + 1); L = 250 - int(3 * math.sin(x * .7))
            cd.line([x, 0, x * (.62 + .1 * math.sin(x)), L], fill=rgba(mix((78, 30, 50), (176, 62, 66), k)), width=4)
        im.alpha_composite(c.transpose(FLIP) if s else c, (140 if s else 0, 6))
    d.rectangle([0, 4, W, 9], fill=rgba((92, 64, 50))); d.line([0, 4, W, 4], fill=rgba((168, 124, 90)))
    sol_ = new(20, 40); sd = ImageDraw.Draw(sol_)                                               # le soldat de bois
    sd.rectangle([5, 14, 14, 28], fill=rgba((196, 52, 56))); sd.rectangle([5, 14, 7, 28], fill=rgba((140, 34, 46))); sd.rectangle([6, 28, 9, 38], fill=rgba((52, 62, 110))); sd.rectangle([11, 28, 14, 38], fill=rgba((52, 62, 110)))
    sd.rectangle([6, 7, 13, 14], fill=rgba((232, 188, 148))); sd.rectangle([5, 1, 14, 7], fill=rgba((34, 34, 52))); sd.point([(8, 10), (11, 10)], fill=rgba(INK)); sd.line([9, 15, 9, 27], fill=rgba((240, 206, 110))); sd.rectangle([2, 15, 4, 25], fill=rgba((196, 52, 56))); sd.rectangle([15, 15, 17, 25], fill=rgba((140, 34, 46)))
    im.alpha_composite(outline(sol_), (30, 210))
    ombrer(im, (0, 256, W, H), 'bas', .8, 64)
    eclairer(im, [(90, 130, 150, LUNE, .7)], (.34, .36, .52))
    return im


def fenetre(t, k=None, x=90, sol_=214, buee=0.0, bx=90, by=170, fond=None, aur=.8, yeux=.9):
    """À travers la fenêtre de la chambre ; k = taille de sa silhouette dehors (None : personne)."""
    if fond is None:
        def f(im):
            if k:
                DR(im).ellipse([x - 40 * k, sol_ - 3, x + 40 * k, sol_ + 5], fill=(34, 44, 96, 130)); glow(im, x, sol_ - 90 * k, 78 * k, (150, 186, 240), .50); poser_lui(im, x, sol_, k=k, halo=.45 + .5 * k, yeux=yeux, col=(10, 10, 26), bord=(170, 206, 255), fond=.20, force=.9)
        img = champ(t, avec=False, seed=2, aur=aur, actors=[f], ambiance=(.62, .70, .90))
        if k:
            yeux_lui(img, x, sol_, 'debout', k, force=clamp(yeux))
    else:
        img = fond
    if buee > 0:
        glow(img, bx, by, 34, (206, 222, 246), .85 * buee); glow(img, bx + 9, by + 6, 24, (206, 222, 246), .5 * buee)
    img.alpha_composite(_cadre())
    return img


@lru_cache(None)
def _enfant():
    """Un enfant qui dépasse de sa couette (dessiné à plat, demi-taille puis x2)."""
    im = new(90, 160); d = ImageDraw.Draw(im)
    d.ellipse([4, 48, 88, 118], fill=rgba((196, 206, 232))); d.ellipse([8, 52, 84, 112], fill=rgba((230, 236, 250))); d.chord([4, 48, 88, 118], 20, 130, fill=rgba((146, 160, 204)))
    d.ellipse([22, 50, 68, 100], fill=rgba((104, 62, 42))); d.ellipse([24, 60, 66, 106], fill=rgba((240, 190, 150))); d.chord([24, 60, 66, 106], 330, 80, fill=rgba((206, 146, 116)))
    d.polygon([(22, 76), (25, 56), (44, 48), (64, 55), (69, 78), (63, 67), (56, 71), (50, 64), (42, 72), (36, 65), (30, 73), (26, 69)], fill=rgba((104, 62, 42)))
    d.line([(32, 56), (44, 52), (54, 55)], fill=rgba((158, 102, 64))); d.line([(28, 62), (32, 58)], fill=rgba((158, 102, 64)))
    d.ellipse([20, 80, 26, 90], fill=rgba((206, 146, 116))); d.ellipse([64, 80, 70, 90], fill=rgba((190, 128, 104)))
    return im


def enfant(t, tt, ouvert=1.0):
    """Gros plan : deux grands yeux au-dessus de la couette, la croix de la fenêtre se dessine dessus."""
    im = new(W, H); im.paste(matiere('papier', W, H, (64, 76, 118), 5), (0, 0)); d = DR(im)
    d.rectangle([0, 60, W, 140], fill=rgba((96, 62, 50))); d.rectangle([0, 60, W, 66], fill=rgba((150, 104, 76))); d.line([0, 67, W, 67], fill=rgba((52, 32, 36)))
    for x in range(12, W, 26):
        d.rectangle([x, 74, x + 12, 140], fill=rgba((70, 44, 42)))
    e = _enfant().copy(); d = ImageDraw.Draw(e); gx = -1 if tt < .5 else 1
    for ex in (35, 55):
        if ouvert < .4:
            d.line([ex - 4, 86, ex + 4, 86], fill=rgba((70, 34, 36)))
        else:
            d.ellipse([ex - 5, 79, ex + 5, 92], fill=rgba((44, 26, 40))); d.ellipse([ex - 4, 80, ex + 4, 91], fill=rgba((248, 250, 255)))
            d.ellipse([ex - 3 + gx, 82, ex + 3 + gx, 90], fill=rgba((62, 92, 136))); d.ellipse([ex - 1 + gx, 84, ex + 1 + gx, 88], fill=rgba((16, 14, 28))); d.rectangle([ex - 2 + gx, 82, ex - 1 + gx, 83], fill=rgba((255, 255, 255)))
        d.line([ex - 5, 74 - (ex > 45), ex + 4, 73 + (ex > 45)], fill=rgba((92, 54, 40)))
    y = 97 + round(math.sin(t * 5) * .6)
    for q in range(y, 160):                                                                    # la couette à carreaux, tirée sous les yeux
        u = (q - y) / 60; x0, x1 = int(12 - 20 * u), int(78 + 20 * u)
        for x in range(max(0, x0), min(90, x1)):
            c = ((178, 60, 70), (122, 38, 60), (228, 214, 210))[((x // 7) % 2) + ((q // 7) % 2)] if True else 0
            e.putpixel((x, q), rgba(mix(c, (30, 24, 60), clamp(.10 + .30 * u + .25 * (x > 60)))))
    d.line([12, y, 78, y], fill=rgba((250, 236, 230)))
    for hx in (22, 62):
        d.rounded_rectangle([hx, y - 4, hx + 9, y + 3], radius=2, fill=rgba((240, 190, 150)))
        d.line([hx + 3, y - 2, hx + 3, y + 2], fill=rgba((206, 146, 116))); d.line([hx + 6, y - 2, hx + 6, y + 2], fill=rgba((206, 146, 116)))
    im.alpha_composite(x2(outline(e, diag=True)))
    eclairer(im, [(84, 170, 150, LUNE, .78)], (.24, .26, .46))
    dl = new(W, H); q = ImageDraw.Draw(dl)                                                     # ombre des montants
    q.line([112, 40, 78, 320], fill=(12, 14, 44, 92), width=7); q.line([0, 236, W, 214], fill=(12, 14, 44, 92), width=7); im.alpha_composite(dl)
    return im


@lru_cache(None)
def _chambre():
    """La chambre d'enfant : papier peint, lambris, fenêtre, lit, dessins, étagère."""
    im = new(W, H); im.paste(matiere('papier', W, 252, (86, 104, 150), 5), (0, 0)); im.paste(matiere('planches', W, 58, (150, 116, 92), 4, taille=9), (0, 194))
    d = DR(im); d.rectangle([0, 191, W, 195], fill=rgba((196, 156, 120))); d.line([0, 196, W, 196], fill=rgba((72, 48, 48))); d.rectangle([0, 246, W, 252], fill=rgba((116, 84, 68)))
    im.alpha_composite(sol('bois', 68, (128, 86, 62), 6, taille=22), (0, 252))
    ombrer(im, (0, 0, W, 252), 'haut', .6, 70); d = DR(im)
    d.rectangle([28, 66, 88, 160], fill=rgba((220, 206, 196))); d.rectangle([32, 70, 84, 156], fill=rgba((20, 34, 74)))
    ext = champ(0, avec=False, seed=2, aur=.9).crop((60, 110, 112, 196)); im.paste(ext, (32, 70)); d.rectangle([57, 70, 59, 156], fill=rgba((206, 190, 180))); d.rectangle([32, 112, 84, 114], fill=rgba((206, 190, 180)))
    d.rectangle([24, 160, 92, 165], fill=rgba((236, 222, 208))); d.line([24, 166, 92, 166], fill=rgba((66, 50, 60)))
    for s, x in ((0, 18), (1, 86)):
        for q in range(12):
            d.line([x + q, 58, x + q + (0 if s else -2), 172], fill=rgba(mix((96, 36, 54), (190, 70, 70), .5 + .5 * math.sin(q * 1.3 + s))))
    d.rectangle([12, 55, 104, 58], fill=rgba((110, 78, 58)))
    for (x, y, c) in ((112, 92, (250, 244, 226)), (142, 86, (236, 240, 250))):               # dessins d'enfant : un grand monsieur près de la maison
        d.rectangle([x, y, x + 23, y + 28], fill=rgba(c)); d.line([x, y + 28, x + 23, y + 28], fill=rgba((130, 120, 120))); d.rectangle([x + 10, y - 2, x + 13, y + 1], fill=rgba(ROUGE))
    d.rectangle([115, 108, 122, 115], outline=rgba(ROUGE)); d.line([(114, 108), (118, 103), (123, 108)], fill=rgba(ROUGE)); d.line([130, 100, 130, 114], fill=rgba(INK)); d.line([127, 118, 130, 113], fill=rgba(INK)); d.line([133, 118, 130, 113], fill=rgba(INK)); d.ellipse([128, 95, 132, 99], outline=rgba(INK))
    d.ellipse([150, 92, 158, 100], outline=rgba((230, 160, 40))); d.line([146, 110, 162, 110], fill=rgba((60, 130, 80))); d.line([152, 104, 152, 110], fill=rgba((60, 130, 80)))
    d.rectangle([108, 140, 172, 143], fill=rgba((140, 98, 70))); d.line([108, 144, 172, 144], fill=rgba((60, 40, 42)))
    for i, (w, h, c) in enumerate(((6, 15, (196, 70, 60)), (5, 18, (70, 120, 160)), (7, 13, (220, 176, 80)), (5, 17, (86, 140, 96)))):
        x = 112 + i * 8; d.rectangle([x, 140 - h, x + w, 139], fill=rgba(c)); d.line([x, 140 - h, x, 139], fill=rgba(mix(c, (255, 255, 255), .4)))
    d.ellipse([150, 125, 164, 139], fill=rgba((206, 62, 66))); d.arc([150, 125, 164, 139], 200, 330, fill=rgba((250, 230, 210)), width=2)
    return im


@lru_cache(None)
def _aube():
    s = dither_grad(W, H, [(0, (150, 176, 226)), (.45, (250, 206, 178)), (1, (255, 226, 190))], 12); s.alpha_composite(lande(2)); glow(s, 86, 176, 60, (255, 236, 200), .9)
    return s.crop((60, 110, 112, 196))


@lru_cache(None)
def _lit():
    im = new(104, 74); d = ImageDraw.Draw(im)
    im.paste(matiere('bois', 96, 26, (150, 96, 64), 9, taille=9), (4, 40)); d.rectangle([4, 62, 9, 72], fill=rgba((104, 64, 46))); d.rectangle([94, 62, 99, 72], fill=rgba((104, 64, 46)))
    d.rounded_rectangle([90, 8, 100, 68], radius=3, fill=rgba((168, 110, 74))); d.line([91, 10, 91, 66], fill=rgba((214, 156, 110))); d.rounded_rectangle([2, 26, 9, 68], radius=3, fill=rgba((168, 110, 74)))
    d.ellipse([62, 20, 94, 42], fill=rgba((230, 236, 250))); d.ellipse([70, 14, 88, 34], fill=rgba((104, 62, 42))); d.ellipse([72, 20, 86, 35], fill=rgba((240, 190, 150))); d.line([75, 28, 78, 28], fill=rgba((110, 58, 50))); d.line([81, 28, 84, 28], fill=rgba((110, 58, 50))); d.chord([70, 13, 88, 30], 170, 370, fill=rgba((104, 62, 42)))
    d.polygon([(8, 34), (30, 28), (66, 30), (88, 36), (92, 58), (6, 58)], fill=rgba((178, 60, 70)))
    for x in range(12, 92, 12):
        d.line([x, 32, x - 2, 57], fill=rgba((228, 214, 210)))
    for y in (39, 49):
        d.line([8, y, 90, y], fill=rgba((122, 38, 60)))
    d.line([(8, 34), (30, 28), (66, 30), (88, 36)], fill=rgba((250, 236, 230)))
    return outline(im)


def chambre(t, lampe=1.0, matin=False, actors=(), lit=True, cadeaux=False):
    im = _chambre().copy(); d = DR(im)
    if matin:
        a = _aube(); im.paste(a, (32, 70)); d.rectangle([57, 70, 59, 156], fill=rgba((206, 190, 180))); d.rectangle([32, 112, 84, 114], fill=rgba((206, 190, 180)))
    if lit:
        ground_shadow(im, 126, 284, 104, strength=110); im.alpha_composite(_lit(), (76, 212))
    if cadeaux:
        for i, (x, y, w, h) in enumerate(((52, 279, 24, 18), (74, 288, 17, 13), (38, 291, 15, 12))):
            paquet(im, x, y, w, h, i)
    for f in actors:
        f(im)
    if matin:
        faisceau(im, 58, 96, .95, 260, .20, (255, 232, 204), .34, 24)
        eclairer(im, [(58, 112, 110, (255, 236, 214), .30), (84, 268, 110, (255, 232, 206), .75, .5)], (.60, .60, .68)); poussieres(im, t, 5, 30)
    else:
        L = [(58, 112, 70, LUNE, .65), (72, 266, 70, LUNE, .30, .4)]
        if lampe:
            L += [(164, 176, 110, AMBER, 1.05 * lampe), (150, 262, 90, AMBER, .5 * lampe, .4)]
        d.polygon([(158, 186), (170, 186), (168, 176), (160, 176)], fill=rgba((206, 90, 70)))
        eclairer(im, L, (.24, .27, .44)); poussieres(im, t, 5, 18)
    return im


def paquet(im, x, y, w, h, i=0, ouvert=0.0):
    """Un cadeau grossier : toile de sac et ficelle rouge."""
    d = DR(im); c = ((130, 100, 74), (112, 92, 84), (142, 116, 82))[i % 3]
    d.ellipse([x - w // 2 - 3, y - 3, x + w // 2 + 5, y + 4], fill=(14, 10, 26, 120))
    s = matiere('platre', w, h, c, 11 + i, contraste=1.6); s = outline(ImageOpsBord(s)); im.alpha_composite(s, (int(x - w // 2 - 1), int(y - h - 1)))
    d.line([x, y - h, x, y - 1], fill=rgba(ROUGE), width=2); d.line([x - w // 2, y - h // 2, x + w // 2 - 1, y - h // 2], fill=rgba((160, 32, 48)))
    d.line([(x - 5, y - h - 4), (x, y - h), (x + 5, y - h - 4)], fill=rgba((236, 80, 80)))


def ImageOpsBord(s):
    o = new(s.width + 2, s.height + 2); o.paste(s, (1, 1)); return o


# ============================================================ le salon : rondins, cheminée, sapin
@lru_cache(None)
def _salon():
    im = new(W, H); im.paste(matiere('bois', W, 256, (142, 92, 60), 12, taille=17), (0, 0)); ombrer(im, (0, 40, W, 256), 'haut', .55, 60)
    im.paste(matiere('planches', W, 46, (96, 62, 48), 9, taille=15), (0, 0)); d = DR(im)
    for x in (8, 66, 126):
        im.alpha_composite(matiere('bois', 16, 54, (120, 76, 50), 14 + x, taille=8), (x, 0)); d.line([x, 0, x, 53], fill=rgba((172, 116, 78))); d.line([x + 16, 0, x + 16, 53], fill=rgba((34, 22, 28))); d.line([x, 54, x + 16, 54], fill=rgba((34, 22, 28)))
    d.line([0, 46, W, 46], fill=rgba((40, 26, 32)))
    im.alpha_composite(sol('bois', 66, (126, 80, 54), 7, taille=20), (0, 254))
    im.alpha_composite(matiere('pierre', 66, 204, (132, 128, 132), 5), (0, 50)); d.line([66, 50, 66, 253], fill=rgba((40, 32, 40)))
    im.alpha_composite(matiere('bois', 76, 10, (112, 70, 46), 3, taille=10), (0, 158)); d.line([0, 158, 76, 158], fill=rgba((190, 132, 90))); d.rectangle([0, 168, 74, 171], fill=(16, 10, 20, 150))
    d.pieslice([10, 186, 56, 232], 180, 360, fill=rgba((18, 12, 18))); d.rectangle([10, 208, 56, 252], fill=rgba((18, 12, 18)))
    for x, c in ((14, (190, 46, 54)), (32, (70, 120, 90)), (50, (190, 46, 54))):             # bas de Noël
        d.rectangle([x, 170, x + 8, 184], fill=rgba(c)); d.rectangle([x, 182, x + 12, 187], fill=rgba(c)); d.rectangle([x - 1, 168, x + 9, 171], fill=rgba((240, 238, 232)))
    d.rectangle([16, 92, 50, 130], fill=rgba((84, 54, 42))); d.rectangle([19, 95, 47, 127], fill=rgba((214, 200, 172)))
    for x in (22, 30, 39):                                                                     # portrait de famille
        d.ellipse([x, 104, x + 6, 111], fill=rgba((206, 160, 130))); d.rectangle([x - 1, 112, x + 7, 126], fill=rgba(((60, 70, 110), (150, 60, 70), (90, 120, 90))[x % 3]))
    d.ellipse([44, 276, 146, 308], fill=rgba((128, 40, 50))); d.ellipse([50, 279, 140, 305], outline=rgba((226, 200, 150))); d.ellipse([62, 284, 128, 300], outline=rgba((226, 200, 150)))
    return im


@lru_cache(None)
def _sapin_noel():
    s = sapin(140, 4, (44, 104, 74), (90, 150, 104), .22); o = new(s.width, s.height + 12); o.alpha_composite(s, (0, 4)); d = ImageDraw.Draw(o); c = s.width // 2
    d.rectangle([c - 9, 138, c + 9, 151], fill=rgba((146, 60, 54))); d.rectangle([c - 3, 126, c + 3, 138], fill=rgba((70, 46, 40))); d.line([c - 9, 138, c + 9, 138], fill=rgba((220, 140, 110)))
    d.polygon([(c, 0), (c + 2, 5), (c + 7, 5), (c + 3, 8), (c + 5, 13), (c, 10), (c - 5, 13), (c - 3, 8), (c - 7, 5), (c - 2, 5)], fill=rgba((255, 220, 110)))
    return outline(o)


def salon(t, pas=(), x_doc=84, pose=None, lum=1.0, odeur=0.0):
    """pas = [(instant, x)] : à chaque pas là-haut, la poussière tombe et la lampe tremble."""
    im = _salon().copy(); d = DR(im); f = .85 + .15 * math.sin(t * 11) * math.sin(t * 5.3)
    r = rng(int(t * 10))
    for i in range(16):                                                                          # le feu
        x = 18 + i * 2; h = r.randint(8, 26) * (1 - abs(i - 8) / 11)
        d.line([x, 250, x + r.randint(-1, 1), 250 - h], fill=rgba((232, 96, 40)), width=2); d.line([x, 250, x, 250 - h * .55], fill=rgba((255, 196, 80)))
    d.rectangle([15, 246, 51, 251], fill=rgba((70, 40, 34))); d.line([15, 246, 51, 246], fill=rgba((255, 140, 60)))
    im.alpha_composite(_sapin_noel(), (92, 116)); r = rng(8); L = []
    for i in range(22):
        y = 140 + i * 5; hw = (y - 128) * .30; x = 136 + math.sin(i * 2.4) * hw; on = (int(t * 2.5) + i) % 3 > 0
        c = ((255, 90, 80), (255, 214, 100), (100, 200, 255), (120, 240, 140))[i % 4]
        d.rectangle([x, y, x + 1, y + 1], fill=rgba(c if on else mix(c, (20, 30, 40), .7)))
        if on:
            glow(im, x, y, 6, c, .30)
    sec = sum(math.exp(-(t - a) * 5) for a, _ in pas if t > a)
    sw = math.sin(t * 9) * 5 * min(1, sec) + math.sin(t * 1.2)
    lx, ly = 98 + sw, 84
    d.line([98, 46, lx, ly - 8], fill=rgba((30, 22, 30))); d.polygon([(lx - 11, ly), (lx + 11, ly), (lx + 5, ly - 9), (lx - 5, ly - 9)], fill=rgba((74, 104, 92))); d.ellipse([lx - 3, ly - 1, lx + 3, ly + 4], fill=rgba((255, 238, 180)))
    if pose:
        spr, _ = doctor(**pose); ground_shadow(im, x_doc + 18, 284, 20, light_x=30); paste(im, spr, x_doc, 284 - 64)
    eclairer(im, [(34, 236, 118, (255, 150, 70), 1.1 * f * lum), (lx, ly + 12, 150, (255, 226, 170), .85 * lum), (lx, 280, 90, (255, 226, 170), .45 * lum, .4)], (.24, .22, .32))
    glow(im, lx, ly + 2, 18, (255, 226, 160), .6 * lum); d = DR(im)
    for j, (a, px) in enumerate(pas):
        e = t - a
        if 0 < e < 2.0:
            q = rng(50 + j)
            for i in range(26):
                x = px + q.uniform(-9, 9) + math.sin(e * 3 + i) * 2; y = 48 + q.uniform(60, 120) * e * q.uniform(.4, 1.1) + 30 * e * e
                if y < 284:
                    d.rectangle([x, y, x + (i % 5 == 0), y], fill=(232, 214, 184, int(230 * (1 - e / 2))))
            if e < .3:
                d.line([px - 10, 47, px + 10, 47], fill=(255, 236, 200, int(200 * (1 - e / .3))))
    if odeur > 0:
        brume(im, t * 2.2, 60, 300, (120, 150, 84), .75 * odeur, 9, 30)
    poussieres(im, t, 9, 22)
    return im


# ============================================================ le grenier
@lru_cache(None)
def _grenier():
    im = new(W, H); im.paste(matiere('planches', W, 256, (112, 84, 68), 21, taille=13), (0, 0)); d = DR(im)
    im.alpha_composite(sol('bois', 70, (118, 86, 64), 11, taille=20), (0, 250))
    d.ellipse([66, 74, 114, 122], fill=rgba((70, 50, 44))); d.ellipse([70, 78, 110, 118], fill=rgba((40, 62, 116)))
    ext = champ(2, avec=False, seed=3).crop((60, 60, 101, 101)); _coller(im, ext, _masque(lambda m: m.ellipse([1, 1, 39, 39], fill=255), 41, 41), (70, 78)); d.line([90, 78, 90, 118], fill=rgba((70, 50, 44)), width=3); d.line([70, 98, 110, 98], fill=rgba((70, 50, 44)), width=3)
    for s in (0, 1):                                                                              # le toit en pente et ses chevrons
        t_ = matiere('bois', W, H, (92, 64, 52), 30 + s, taille=14); m = _masque(lambda q: q.polygon([(0, 0), (90, 0), (0, 150)] if not s else [(90, 0), (W, 0), (W, 150)], fill=255)); _coller(im, t_, m)
        for i in range(3):
            o = i * 34; p = [(90 - o * .2, -6 + o * 1.2), (0, 150 + o * .0 - 46 * i)] if False else [(84 - i * 30, 0), (0, 140 - i * 50)]
            p = [((x if not s else W - x), y) for x, y in p]; d.line(p, fill=rgba((34, 22, 28)), width=9); d.line([(x, y - 2) for x, y in p], fill=rgba((150, 108, 80)), width=5)
    d.line([(90, 0), (0, 152)], fill=rgba((30, 20, 28)), width=2); d.line([(90, 0), (W, 152)], fill=rgba((30, 20, 28)), width=2)
    im.alpha_composite(matiere('bois', 12, 256, (124, 88, 64), 5, taille=12).crop((0, 0, 12, 250)), (22, 90)) if False else None
    d.rectangle([0, 60, W, 70], fill=rgba((116, 80, 58))); d.line([0, 60, W, 60], fill=rgba((180, 130, 94))); d.line([0, 71, W, 71], fill=rgba((34, 22, 28)))
    # malle, cheval à bascule, cartons, drap
    im.alpha_composite(outline(ImageOpsBord(matiere('bois', 50, 28, (122, 74, 52), 2, taille=9))), (6, 236)); d.rounded_rectangle([5, 224, 58, 240], radius=6, fill=rgba((140, 86, 58)), outline=rgba(INK)); d.rectangle([28, 234, 35, 244], fill=rgba((216, 178, 84)))
    for x in (14, 48):
        d.rectangle([x, 225, x + 3, 264], fill=rgba((84, 70, 74)))
    c = new(56, 56); q = ImageDraw.Draw(c)
    q.arc([2, 14, 54, 54], 20, 160, fill=rgba((176, 66, 60)), width=4); q.rectangle([12, 28, 40, 38], fill=rgba((168, 146, 122))); q.rectangle([14, 38, 18, 50], fill=rgba((132, 112, 100))); q.rectangle([35, 38, 39, 50], fill=rgba((168, 146, 122)))
    q.polygon([(34, 30), (42, 8), (50, 10), (54, 18), (50, 20), (46, 18), (43, 32)], fill=rgba((168, 146, 122))); q.line([(40, 9), (34, 28)], fill=rgba((140, 70, 56)), width=3); q.point((48, 13), fill=rgba(INK)); q.rectangle([20, 24, 32, 29], fill=rgba((176, 66, 60))); q.line([12, 28, 6, 40], fill=rgba((140, 70, 56)), width=2)
    im.alpha_composite(outline(c), (52, 216))
    for (x, y, w, h) in ((132, 236, 42, 32), (142, 214, 30, 22)):
        im.alpha_composite(outline(ImageOpsBord(matiere('platre', w, h, (164, 126, 84), 5 + w))), (x, y)); d.rectangle([x + w // 2 - 2, y + 1, x + w // 2 + 3, y + h], fill=rgba((206, 176, 124)))
    for (x, y, s) in ((0, 72, 1), (W - 1, 72, -1)):                                               # toiles d'araignée
        for i in range(5):
            d.line([x, y, x + s * (30 - i * 5), y + 6 + i * 8], fill=(214, 220, 236, 110))
        for i in range(1, 4):
            d.arc([x - 9 * i, y - 9 * i, x + 9 * i, y + 9 * i], 0 if s > 0 else 90, 90 if s > 0 else 180, fill=(214, 220, 236, 110))
    salir(im, (70, 74, 60), .62, 7, 20, (0, 70, W, 250), .5)
    return im


def grenier(t, vise=0.0, x_doc=60, montre=0.0, doc=True, phase=None, ambiance=(.44, .47, .66)):
    """Il balaie le grenier avec sa lampe. montre = ce qui est plié sous le toit, à droite, sort de l'ombre."""
    im = _grenier().copy()
    if montre > 0:
        poser_lui(im, 150, 266, 'plie', k=1.0, halo=1.0 * montre, col=mix((8, 8, 18), (56, 64, 94), montre), bord=mix((20, 24, 44), (206, 236, 255), montre), cote='gauche', flip=True, yeux=montre, fond=.50, force=1.0)
    L = [(90, 98, 60, LUNE, .9), (90, 270, 70, LUNE, .45, .4), (150, 190, 84, LUNE, .55 * montre)] + ([(x_doc + 18, 244, 46, (255, 240, 214), .60)] if doc else [])
    if doc:
        spr, main = doctor(phase=phase, front='point', mouth='neutral')
        spr = spr.transpose(FLIP); mx = x_doc + spr.width - 1 - main[0]; my = 276 - 64 + main[1]
        a = math.pi - vise
        faisceau(im, mx, my, a, 190, .27, (255, 240, 200), .85, 4)
        ground_shadow(im, x_doc + 18, 276, 20, light_x=x_doc - 40); paste(im, spr, x_doc, 276 - 64)
        for q in (40, 80):
            L.append((mx + math.cos(a) * q, my + math.sin(a) * q, 46 + q * .2, (255, 236, 190), .95))
    eclairer(im, L, ambiance); yeux_lui(im, 150, 266, 'plie', 1.0, True, montre)
    if doc:
        DR(im).rectangle([mx - 5, my - 2, mx + 3, my + 1], fill=rgba((70, 76, 96))); glow(im, mx - 5, my, 12, (255, 246, 214), .9)
    poussieres(im, t, 6, 40)
    return im


# ============================================================ le couloir de l'étage et le bas de la porte
@lru_cache(None)
def _couloir():
    im = new(W, H); im.paste(matiere('papier', W, 250, (104, 112, 92), 15), (0, 0)); im.paste(matiere('planches', W, 66, (110, 74, 58), 6, taille=10), (0, 184)); d = DR(im)
    d.rectangle([0, 180, W, 185], fill=rgba((156, 108, 80))); d.line([0, 186, W, 186], fill=rgba((40, 26, 34))); ombrer(im, (0, 0, W, 250), 'haut', .7, 80)
    im.alpha_composite(sol('bois', 72, (116, 76, 56), 8, taille=20), (0, 248)); d = DR(im)
    d.polygon([(50, 262), (132, 262), (170, H), (12, H)], fill=rgba((112, 36, 48))); d.polygon([(56, 264), (126, 264), (158, H), (24, H)], outline=rgba((206, 170, 120)))
    for i, x in enumerate((10, 122)):
        d.rectangle([x, 112, x + 50, 250], fill=rgba((176, 130, 96))); im.alpha_composite(matiere('planches', 42, 132, (132, 88, 62), 5 + i, taille=14), (x + 4, 117)); d.rectangle([x + 10, 128, x + 40, 172], outline=rgba((84, 52, 42))); d.rectangle([x + 10, 184, x + 40, 238], outline=rgba((84, 52, 42)))
        d.ellipse([x + 38, 180, x + 43, 185], fill=rgba((230, 194, 104)))
    d.rectangle([74, 96, 106, 134], fill=rgba((90, 58, 44))); d.rectangle([77, 99, 103, 131], fill=rgba((196, 206, 224))); im.alpha_composite(maison((1, 1, 1)).resize((26, 25), Image.BOX), (77, 104))
    d.rectangle([126, 140, 162, 152], fill=rgba((250, 240, 214))); im.alpha_composite(text_img("BÉBÉ" if False else "CHUT !", (190, 60, 70)), (127, 139))
    d.rectangle([80, 196, 100, 248], fill=rgba((128, 84, 58))); d.rectangle([78, 193, 102, 197], fill=rgba((176, 122, 84)))
    d.rectangle([87, 180, 93, 193], fill=rgba((90, 120, 150))); d.ellipse([82, 168, 98, 182], fill=rgba((60, 104, 74))); d.point([(86, 172), (92, 170), (94, 176)], fill=rgba(ROUGE))
    return im


def couloir(t, x, lum=1.0, taille=1.55):
    """Une ombre immense glisse sur le mur ; celui qui la projette reste hors champ."""
    im = _couloir().copy(); ph = int(x / 6) % 8
    b = silhouette(lui('marche', ph, False), (14, 8, 26), 205); b = b.resize((int(116 * taille), int(180 * taille)), Image.NEAREST)
    lay = new(W, H); lay.paste(b, (int(x), int(262 - 174 * taille))); a = np.array(lay); a[252:, :, 3] = (a[252:, :, 3] * .5).astype(np.uint8); im.alpha_composite(Image.fromarray(a))
    f = lum * (.9 + .1 * math.sin(t * 17))
    eclairer(im, [(20, 214, 190, AMBER, 1.0 * f), (150, 170, 130, AMBER, .45 * f), (60, 280, 130, AMBER, .5 * f, .5)], (.36, .37, .54)); poussieres(im, t, 3, 20)
    return im


def jambe_couloir(im, tt, t0=0.0):
    """Sa jambe traverse le premier plan : un seul mollet, du plafond au tapis, avec un contour froid."""
    for i, (a, x) in enumerate(((.55, 14), (1.45, 84))):
        u = tt - a
        once(('jc', i), 'thud', t=t0 + a + .28); once(('jd', i), 'creak', t=t0 + a + .34)
        haut = 1 - ease(u / .28) if u < .28 else ease((u - 1.15) / .4)
        if u < 0 or haut >= .999:
            continue
        j = np.array(jambe()).astype(np.float32); m = j[:, :, 3] > 0; j[:, :, :3] *= .62; j = Image.fromarray(np.clip(j, 0, 255).astype(np.uint8))
        lay = new(W, H); y = 304 - 322 - 330 * haut
        if haut < .05:
            DR(im).ellipse([x, 296, x + 84, 312], fill=(10, 6, 18, 150))
        lay.paste(j, (int(x), int(y))); im.alpha_composite(rim_light(rim_light(lay, (188, 222, 255), 'gauche', 1.0), (120, 160, 230), 'droite', .9))
    return im


@lru_cache(None)
def _bas_porte():
    im = new(W, H); im.paste(matiere('planches', W, 190, (110, 74, 60), 5, taille=36), (0, 0)); d = DR(im)
    d.rectangle([0, 0, 14, 192], fill=rgba((150, 108, 84))); d.rectangle([166, 0, W, 192], fill=rgba((150, 108, 84))); d.line([15, 0, 15, 190], fill=rgba((40, 26, 34))); d.rectangle([34, 0, 146, 150], outline=rgba((70, 44, 42)), width=3); d.line([38, 146, 142, 146], fill=rgba((170, 122, 92)))
    d.rectangle([14, 184, 166, 189], fill=rgba((62, 40, 42)))
    im.alpha_composite(sol('bois', 124, (118, 80, 60), 6, taille=30, recul=.7), (0, 196)); d = DR(im)
    # un petit canard à roulettes oublié là
    c = new(44, 36); q = ImageDraw.Draw(c); q.ellipse([4, 14, 32, 30], fill=rgba((240, 196, 70))); q.ellipse([22, 3, 38, 19], fill=rgba((240, 196, 70))); q.polygon([(36, 10), (43, 13), (36, 15)], fill=rgba((230, 110, 50))); q.polygon([(4, 20), (0, 10), (12, 16)], fill=rgba((206, 150, 50))); q.chord([4, 14, 32, 30], 20, 150, fill=rgba((200, 146, 50))); q.rectangle([30, 8, 31, 10], fill=rgba(INK))
    q.rectangle([6, 28, 32, 31], fill=rgba((150, 60, 60))); q.ellipse([6, 28, 13, 35], fill=rgba((70, 100, 160))); q.ellipse([25, 28, 32, 35], fill=rgba((70, 100, 160)))
    im.alpha_composite(outline(c), (112, 236))
    return im


def bas_porte(t, k, x=80):
    """Le rai de lumière sous la porte ; k 0..1 = deux pieds arrivent et s'arrêtent."""
    im = _bas_porte().copy()
    eclairer(im, [(90, 214, 120, AMBER, .75, .55), (90, 100, 150, COLD, .34)], (.30, .31, .48)); d = DR(im)
    d.rectangle([15, 190, 165, 195], fill=rgba((255, 214, 130))); d.rectangle([15, 192, 165, 194], fill=rgba((255, 240, 196)))
    lay = new(W, H); q = ImageDraw.Draw(lay)
    q.polygon([(15, 196), (165, 196), (226, H), (-46, H)], fill=(255, 196, 100, 62)); im.alpha_composite(lay)
    if k > 0:
        lay = new(W, H); q = ImageDraw.Draw(lay); dx = lerp(-90, 0, k)
        for o in (0, 32):
            a = x + dx + o
            q.rectangle([a - 9, 189, a + 9, 196], fill=(14, 8, 24, 255)); q.polygon([(a - 9, 196), (a + 9, 196), (a + 25 + (a - 90) * .6, H), (a - 19 + (a - 90) * .6, H)], fill=(14, 8, 24, 150))
        m = _masque(lambda z: z.rectangle([15, 186, 165, H], fill=255)); al = np.array(lay); al[:, :, 3] = np.minimum(al[:, :, 3], np.array(m)); im.alpha_composite(Image.fromarray(al))
    glow(im, 90, 193, 70, AMBER, .18); poussieres(im, t, 3, 24, zone=(10, 190, 170, 300))
    return im


# ---- l'ours dans la neige
@lru_cache(None)
def _ours():
    im = new(60, 60); d = ImageDraw.Draw(im); C, CD, CL = (176, 116, 68), (122, 74, 50), (220, 164, 104)
    d.ellipse([12, 28, 44, 58], fill=rgba(C)); d.chord([12, 28, 44, 58], 330, 110, fill=rgba(CD)); d.ellipse([18, 34, 34, 54], fill=rgba(CL))
    for x, y in ((6, 32), (40, 34)):
        d.ellipse([x, y, x + 12, y + 14], fill=rgba(C if x < 20 else CD))
    d.ellipse([8, 48, 22, 60], fill=rgba(C)); d.ellipse([34, 48, 48, 60], fill=rgba(CD)); d.ellipse([11, 51, 18, 57], fill=rgba(CL)); d.ellipse([37, 51, 44, 57], fill=rgba(C))
    d.ellipse([10, 2, 21, 13], fill=rgba(C)); d.ellipse([35, 2, 46, 13], fill=rgba(CD)); d.ellipse([13, 5, 18, 10], fill=rgba(CL))
    d.ellipse([12, 5, 44, 34], fill=rgba(C)); d.chord([12, 5, 44, 34], 340, 90, fill=rgba(CD)); d.ellipse([20, 18, 36, 31], fill=rgba(CL)); d.rectangle([26, 19, 30, 21], fill=rgba(INK)); d.line([28, 22, 28, 26], fill=rgba(INK))
    d.rectangle([19, 14, 21, 17], fill=rgba(INK)); d.point((19, 14), fill=rgba((255, 255, 255))); d.line([33, 13, 36, 17], fill=rgba(INK)); d.line([36, 13, 33, 17], fill=rgba(INK))
    d.polygon([(18, 33), (38, 33), (35, 38), (21, 38)], fill=rgba(ROUGE)); d.polygon([(33, 34), (42, 44), (37, 46), (30, 37)], fill=rgba((160, 32, 48)))
    return outline(im)


def ours(t, tt):
    im = neige_sol(H, 9).copy(); d = DR(im)
    d.polygon([(100, 0), (148, 0), (176, 130), (W + 40, H), (84, H), (96, 140)], fill=(60, 78, 146, 110))                      # le sillon du sac
    for i, (x, y) in enumerate(((36, 34), (64, 78), (30, 128))):
        s = 1.5 + i * .25
        d.ellipse([x - 7 * s, y - 9 * s, x + 7 * s, y + 8 * s], fill=(52, 68, 134, 220)); d.ellipse([x - 5 * s, y + 5 * s, x + 5 * s, y + 17 * s], fill=(52, 68, 134, 220))
        for q in range(5):
            d.ellipse([x - 8 * s + q * 3.3 * s, y - 14 * s + abs(q - 1) * s, x - 5.6 * s + q * 3.3 * s, y - 11 * s + abs(q - 1) * s], fill=(52, 68, 134, 220))
    b = x2(_ours()).rotate(-14, expand=True, resample=Image.NEAREST); d.ellipse([24, 246, 156, 282], fill=(44, 58, 122, 170)); im.alpha_composite(b, (20, 136))
    n = neige_sol(H, 9)
    _coller(im, n, _masque(lambda m: (m.ellipse([14, 254, 100, 300], fill=255), m.ellipse([70, 258, 166, 306], fill=255))))
    r = rng(3)
    for i in range(int(40 + 26 * tt)):                                                                                       # la neige le recouvre
        d.rectangle([r.uniform(40, 132), r.uniform(150, 256), 0, 0], fill=None) if False else d.point((r.uniform(44, 128), r.uniform(150, 250)), fill=rgba((232, 240, 255)))
    eclairer(im, [(84, 190, 150, LUNE, .7)], (.42, .48, .74)); snow_layers(im, t, 8, dens=1.2)
    return im


# ============================================================ la brosse
@lru_cache(None)
def _brosse():
    im = new(200, 96); w = matiere('bois', 200, 96, (138, 92, 58), 33, taille=7)
    _coller(im, w, _masque(lambda m: (m.rounded_rectangle([96, 44, 194, 78], radius=14, fill=255), m.polygon([(6, 58), (60, 52), (104, 50), (104, 72), (60, 70), (8, 70)], fill=255)), 200, 96)); d = ImageDraw.Draw(im)
    r = rng(43)
    for _ in range(26):                                                                                                       # taillée au couteau
        x = r.randint(12, 184); y = r.randint(54, 72); d.line([x, y, x + r.randint(4, 12), y + r.randint(-2, 2)], fill=rgba((92, 58, 44) if r.random() < .6 else (184, 132, 88)))
    d.line([(104, 77), (180, 77)], fill=rgba((74, 46, 42)), width=2)
    n = 0
    for rang in range(4):
        for i in range(11 if rang < 3 else 10):
            x = 104 + i * 8 + (rang % 2) * 4 + r.randint(-1, 1); y = 34 + rang * 6 + r.randint(-1, 1); c = mix((250, 244, 224), (214, 184, 130), r.random() * .8); a, h = r.choice(((5, 9), (4, 8), (5, 8), (6, 9)))
            d.rounded_rectangle([x - 1, y - 1, x + a + 1, y + h + 1], radius=2, fill=rgba((46, 32, 44))); d.rounded_rectangle([x, y, x + a, y + h], radius=2, fill=rgba(c))
            d.line([x + a, y + 2, x + a, y + h - 1], fill=rgba(mix(c, (110, 80, 70), .5))); d.point((x + 1, y + 1), fill=rgba((255, 255, 250))); d.line([x + a // 2, y, x + a // 2, y + 1], fill=rgba(mix(c, (110, 80, 70), .4)))
            n += 1
    assert n == 43
    return outline(im)


def brosse(t, tt, gros=False):
    im = new(W, H); im.paste(matiere('bois', W, H, (112, 78, 66), 17, taille=30), (0, 0)); d = DR(im)
    toile = matiere('platre', W, H, (140, 110, 80), 12, contraste=1.7)
    d.polygon([(14, 96), (92, 70), (172, 104), (166, 236), (86, 256), (10, 222)], fill=(8, 6, 16, 130)); _coller(im, toile, _masque(lambda m: m.polygon([(10, 90), (52, 82), (88, 66), (126, 84), (170, 98), (158, 150), (164, 226), (120, 232), (84, 248), (46, 228), (8, 216), (20, 150)], fill=255)))
    d.line([(20, 150), (60, 138), (158, 150)], fill=(96, 70, 56, 160)); d.line([(88, 66), (80, 130)], fill=(96, 70, 56, 160)); d.line([(6, 262), (60, 250), (90, 270), (150, 256), (176, 274)], fill=rgba(ROUGE), width=2)
    b = _brosse().rotate(24, expand=True, resample=Image.NEAREST)
    sh = silhouette(b, (10, 6, 18), 120); lay = new(W, H); lay.paste(sh, (-34, 104)); im.alpha_composite(lay); lay = new(W, H); lay.paste(b, (-40, 92)); im.alpha_composite(lay)
    eclairer(im, [(112 + 6 * math.sin(t), 128, 140, (226, 236, 255), 1.15)], (.24, .26, .38)); poussieres(im, t, 4, 20)
    return crop2(im, 74, 88, 90, 160) if gros else im


# ============================================================ sous la terre
TH = 900


@lru_cache(None)
def _coupe():
    """La grande coupe de terrain, du champ de neige jusqu'à l'atelier (180 x 900)."""
    im = new(W, TH); im.paste(champ(1.0, mx=126, my=212, aur=1.0), (0, 0))
    te = matiere('terre', W, 700, (98, 74, 66), 41); im.alpha_composite(te, (0, 232)); d = DR(im); r = rng(5)
    for x in range(W):
        h = 5 + int(3 * math.sin(x * .09) + 2 * math.sin(x * .23)); d.line([x, 228, x, 232 + h], fill=rgba((206, 220, 248))); d.point((x, 233 + h), fill=rgba((110, 130, 180)))
    for i in range(12):                                                                                                        # racines
        x, y = r.uniform(0, W), 238; a = 1.57
        for k in range(r.randint(20, 60)):
            a += r.uniform(-.4, .4) + (1.57 - a) * .1; nx, ny = x + math.cos(a) * 2, y + math.sin(a) * 2; d.line([x, y, nx, ny], fill=rgba((62, 42, 44)), width=2 if k < 20 else 1); x, y = nx, ny
    for i in range(26):                                                                                                        # glace et cailloux
        x, y = r.uniform(0, W), r.uniform(330, 600); w = r.uniform(6, 26)
        if i % 2:
            d.polygon([(x - w, y), (x - w * .3, y - 5), (x + w, y - 2), (x + w * .5, y + 5)], fill=(120, 170, 220, 200)); d.line([(x - w, y), (x - w * .3, y - 5), (x + w, y - 2)], fill=rgba((206, 234, 255)))
        else:
            d.ellipse([x - 5, y - 3, x + 5, y + 4], fill=rgba((92, 86, 96))); d.arc([x - 5, y - 3, x + 5, y + 4], 180, 300, fill=rgba((150, 146, 158)))
    for i in range(17):                                                                                                        # ossements, de loin
        x, y, a = r.uniform(8, W - 8), r.uniform(400, 610), r.uniform(0, 3); q = r.uniform(4, 8); dx, dy = math.cos(a) * q, math.sin(a) * q
        d.line([x - dx, y - dy, x + dx, y + dy], fill=rgba(OS), width=2)
        for s in (-1, 1):
            d.ellipse([x + s * dx - 2, y + s * dy - 2, x + s * dx + 1, y + s * dy + 1], fill=rgba(OS))
    for (x, y, w, h) in ((30, 392, 60, 26), (152, 446, 70, 28), (20, 512, 66, 28), (140, 560, 56, 24)):                          # d'autres trous, d'autres petits ateliers
        d.ellipse([x - w / 2 - 2, y - h / 2 - 2, x + w / 2 + 2, y + h / 2 + 2], fill=rgba((56, 40, 44))); d.ellipse([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=rgba((26, 18, 28)))
        for q in (-9, 2):
            d.ellipse([x + q, y - 1, x + q + 5, y + 4], fill=rgba((90, 62, 54))); d.rectangle([x + q - 1, y + 4, x + q + 6, y + 9], fill=rgba((76, 58, 62)))
        d.rectangle([x + 12, y + 2, x + 13, y + 7], fill=rgba((240, 220, 180)))
    im.paste(_atelier(), (0, TH - H))
    a = np.array(im); u = np.linspace(0, 1, 40)[:, None]; b = np.asarray(te)[340:380]; b0 = TH - H                              # raccord terre / grotte
    q = (np.random.RandomState(2).rand(40, W) > u)
    a[b0:b0 + 40][q] = b[q]
    return Image.fromarray(a)


@lru_cache(None)
def _atelier():
    im = new(W, H); im.paste(matiere('terre', W, H, (92, 74, 72), 44), (0, 0)); d = DR(im); r = rng(9)
    b = bruit(W, H, 26, 5, 3); g = en_couleurs(np.clip(.5 + (bruit(W, H, 9, 6, 3) - .5) * .8, 0, .99).astype(np.float32), (112, 156, 204), 8, eclat=.9)
    g.putalpha(Image.fromarray(((b > .60) * 235).astype(np.uint8))); im.alpha_composite(g); ombrer(im, (0, 0, W, 250), 'haut', .75, 120); d = DR(im)
    for i in range(16):                                                                                                        # stalactites de glace et racines
        x = i * 12 + r.randint(-3, 3); h = r.randint(12, 46); d.polygon([(x - 4, 0), (x + 4, 0), (x, h)], fill=rgba((104, 146, 196))); d.line([x - 2, 0, x, h], fill=rgba((206, 232, 255)))
    im.alpha_composite(sol('terre', 84, (96, 78, 74), 8), (0, 236))
    for (y, x0, x1) in ((112, 4, 70), (128, 112, 176)):                                                                        # étagères de jouets
        d.rectangle([x0, y, x1, y + 4], fill=rgba((126, 86, 60))); d.line([x0, y, x1, y], fill=rgba((180, 130, 92))); d.line([x0, y + 5, x1, y + 5], fill=rgba((36, 24, 30)))
        for i, x in enumerate(range(x0 + 4, x1 - 9, 13)):
            _jouet(d, x, y - 1, (i + y) % 5)
    return im


def _jouet(d, x, y, k):
    if k == 0:
        d.rectangle([x, y - 8, x + 9, y], fill=rgba((170, 60, 58))); d.line([x, y - 8, x + 9, y - 8], fill=rgba((236, 220, 190))); d.line([x, y, x + 9, y], fill=rgba((226, 190, 90)))
    elif k == 1:
        d.rectangle([x + 1, y - 7, x + 8, y - 4], fill=rgba((200, 160, 110))); d.rectangle([x + 1, y - 3, x + 2, y], fill=rgba((150, 112, 80))); d.rectangle([x + 7, y - 3, x + 8, y], fill=rgba((150, 112, 80))); d.rectangle([x + 7, y - 11, x + 10, y - 7], fill=rgba((200, 160, 110)))
    elif k == 2:
        d.ellipse([x, y - 9, x + 9, y], fill=rgba((196, 170, 140))); d.arc([x, y - 9, x + 9, y], 30, 200, fill=rgba((120, 92, 80)))
    elif k == 3:
        d.rectangle([x + 2, y - 7, x + 7, y], fill=rgba((92, 104, 150))); d.ellipse([x + 1, y - 13, x + 8, y - 6], fill=rgba((222, 196, 168))); d.point([(x + 3, y - 10), (x + 6, y - 10)], fill=rgba(INK))
    else:
        d.rectangle([x, y - 5, x + 9, y - 1], fill=rgba((94, 134, 100))); d.rectangle([x + 6, y - 9, x + 9, y - 5], fill=rgba((94, 134, 100))); d.ellipse([x, y - 3, x + 3, y], fill=rgba(INK)); d.ellipse([x + 6, y - 3, x + 9, y], fill=rgba(INK))


@lru_cache(None)
def petit(i, bras):
    """Un enfant de dos, assis à l'établi (34x58) : une capuche ou des cheveux, une couverture rapiécée."""
    im = new(36, 60); d = ImageDraw.Draw(im); c = ((104, 84, 100), (84, 98, 108), (112, 88, 70), (90, 92, 80), (110, 78, 80))[i % 5]; ch = ((96, 62, 44), (190, 150, 92), (52, 42, 48), (140, 84, 54), (80, 60, 52))[i % 5]
    cd, cl = mix(c, (18, 16, 32), .45), mix(c, (230, 220, 210), .25)
    d.rectangle([10, 48, 26, 51], fill=rgba((140, 96, 66))); d.rectangle([11, 51, 13, 59], fill=rgba((96, 64, 50))); d.rectangle([23, 51, 25, 59], fill=rgba((96, 64, 50)))
    d.polygon([(10, 22), (26, 22), (30, 48), (6, 48)], fill=rgba(c)); d.polygon([(21, 22), (26, 22), (30, 48), (23, 48)], fill=rgba(cd)); d.line([(10, 22), (6, 48)], fill=rgba(cl)); d.rectangle([11, 34, 17, 41], fill=rgba(mix(c, (170, 70, 60), .6))); d.line([18, 24, 18, 46], fill=rgba(cd))
    d.line([(25, 26), (31, 32 - bras * 2), (30, 24 - bras * 6)], fill=rgba(cd), width=4); d.rectangle([28, 20 - bras * 6, 31, 24 - bras * 6], fill=rgba((214, 164, 132)))
    d.rectangle([27, 14 - bras * 6, 34, 18 - bras * 6], fill=rgba((150, 150, 164))) if i % 2 == 0 else None
    d.ellipse([9, 5, 27, 24], fill=rgba(ch)); d.chord([9, 5, 27, 24], 310, 80, fill=rgba(mix(ch, (18, 16, 32), .45))); d.arc([11, 7, 24, 20], 190, 280, fill=rgba(mix(ch, (255, 240, 210), .4)))
    if i % 2:
        d.line([(11, 18), (8, 32)], fill=rgba(ch), width=3); d.line([(25, 18), (28, 30)], fill=rgba(mix(ch, (18, 16, 32), .45)), width=3)
    return outline(im)


def atelier(t, ombre=None, absent=None, vite=1.0, base=None):
    """Cinq petits établis dans la grotte. ombre = x de son ombre géante ; absent = le tabouret vide."""
    im = (_atelier() if base is None else base).copy(); d = DR(im)
    if ombre is not None:
        b = silhouette(lui('debout', 0, False), (10, 6, 20), 190); b = b.resize((int(116 * 1.7), int(180 * 1.7)), Image.NEAREST); lay = new(W, H); lay.paste(b, (int(ombre - b.width / 2), -10)); im.alpha_composite(lay)
    for (y, xs, ids) in ((236, (30, 90, 150), (0, 1, 2)), (284, (56, 124), (3, 4))):
        k = 1 if y < 250 else 1
        im.alpha_composite(ImageOpsBord(matiere('bois', W - 14, 9, (134, 92, 64), y % 50, taille=9)), (6, y - 32)); d.line([7, y - 32, W - 8, y - 32], fill=rgba((196, 146, 104))); d.rectangle([7, y - 22, W - 8, y - 20], fill=(14, 10, 22, 170))
        for x in (14, W - 18):
            d.rectangle([x, y - 21, x + 4, y - 2], fill=rgba((92, 62, 50)))
        for x, i in zip(xs, ids):
            _jouet(d, x + 15, y - 33, i); bougie(im, x - 18, y - 32, t, i, 7, 20)
            s = petit(i, 1 if (t * 3.2 * vite + i * .37) % 1 < .45 else 0)
            if absent == i:
                d.rectangle([x - 8, y - 11, x + 8, y - 8], fill=rgba((168, 118, 82))); d.line([x - 8, y - 11, x + 8, y - 11], fill=rgba((226, 176, 128))); d.rectangle([x - 7, y - 7, x - 5, y + 1], fill=rgba((110, 74, 56))); d.rectangle([x + 5, y - 7, x + 7, y + 1], fill=rgba((110, 74, 56)))
            else:
                im.alpha_composite(s, (int(x - 18), y - 59))
    return im


def eclair_atelier(im, t, ambiance=(.20, .24, .40)):
    f = .92 + .08 * math.sin(t * 13)
    eclairer(im, [(x, y, 66, AMBER, .80 * f) for x, y in ((12, 194), (72, 194), (132, 194), (38, 242), (106, 242))] + [(90, 110, 120, (90, 130, 200), .35)], ambiance)
    return im


# ---- la poupée
@lru_cache(None)
def _poupee():
    """Une poupée assise, dessinée à plat (demi-taille puis x2) : deux tresses blondes, deux galets peints à la place des yeux."""
    im = new(90, 130); d = ImageDraw.Draw(im); P_, PD, PL = (214, 196, 184), (156, 134, 142), (240, 228, 214); B, BD, BL = (222, 184, 98), (164, 120, 66), (250, 226, 150)
    for y in range(52, 100, 7):                                                                                               # tresses
        for x, c in ((18, B), (66, BD)):
            d.ellipse([x, y, x + 8, y + 8], fill=rgba(c)); d.line([x + 2, y + 2, x + 5, y + 5], fill=rgba(BL if x < 40 else B))
    for x in (17, 65):
        d.rectangle([x, 98, x + 10, 101], fill=rgba(ROUGE)); d.polygon([(x + 2, 102), (x + 8, 102), (x + 9, 109), (x + 1, 109)], fill=rgba(B))
    d.polygon([(32, 74), (60, 74), (74, 124), (18, 124)], fill=rgba((110, 92, 112)))                                              # robe de morceaux
    for (x0, y0, x1, y1, c) in ((32, 84, 44, 98, (150, 74, 70)), (48, 78, 60, 90, (84, 108, 116)), (26, 104, 42, 118, (92, 108, 88)), (50, 98, 66, 114, (150, 126, 88))):
        d.rectangle([x0, y0, x1, y1], fill=rgba(c)); d.line([x1, y0, x1, y1], fill=rgba(mix(c, (16, 12, 28), .4)))
        for q in range(x0, x1, 4):
            d.line([q, y0 - 1, q + 1, y0 + 1], fill=rgba((230, 220, 200)))
    d.line([(32, 76), (22, 96), (30, 108)], fill=rgba(PD), width=5); d.line([(60, 76), (70, 96), (62, 108)], fill=rgba(PD), width=5); d.ellipse([27, 104, 35, 112], fill=rgba(P_)); d.ellipse([57, 104, 65, 112], fill=rgba(PD))
    d.rectangle([42, 66, 50, 76], fill=rgba(PD))
    d.ellipse([18, 12, 74, 72], fill=rgba(BD)); d.ellipse([23, 20, 69, 72], fill=rgba(P_)); d.chord([23, 20, 69, 72], 330, 100, fill=rgba(PD)); d.ellipse([28, 26, 46, 48], fill=rgba(PL)); d.ellipse([26, 40, 62, 70], fill=rgba(P_))
    d.polygon([(18, 46), (20, 24), (34, 11), (58, 11), (72, 24), (74, 46), (66, 30), (47, 22), (45, 15), (44, 22), (26, 31)], fill=rgba(B)); d.line([(24, 26), (34, 16), (43, 14)], fill=rgba(BL)); d.line([(22, 34), (25, 27)], fill=rgba(BL)); d.line([(45, 13), (45, 23)], fill=rgba(BD)); d.line([(66, 24), (71, 34)], fill=rgba(BD))
    for x, y, r_, dx in ((35, 45, 7, 1), (57, 44, 7, -2)):                                                                       # les galets
        d.ellipse([x - r_ - 1, y - r_ - 1, x + r_ + 1, y + r_ + 1], fill=rgba((44, 32, 50))); d.ellipse([x - r_, y - r_ + 1, x + r_, y + r_ - 1], fill=rgba((150, 152, 166))); d.arc([x - r_, y - r_ + 1, x + r_, y + r_ - 1], 180, 280, fill=rgba((220, 224, 234)))
        d.ellipse([x - 4 + dx, y - 3, x + 4 + dx, y + 4], fill=rgba((240, 238, 230))); d.ellipse([x - 2 + dx, y - 1, x + 2 + dx, y + 3], fill=rgba((36, 60, 130))); d.point((x + dx, y + 1), fill=rgba(INK))
    d.ellipse([26, 54, 33, 59], fill=rgba((224, 140, 136))); d.ellipse([58, 54, 65, 59], fill=rgba((196, 112, 120))); d.line([46, 50, 47, 53], fill=rgba(PD)); d.rectangle([43, 60, 49, 62], fill=rgba((190, 34, 48))); d.point([(42, 60), (50, 60)], fill=rgba((190, 34, 48)))
    return outline(im)


@lru_cache(None)
def _niche():
    im = new(W, H); im.paste(matiere('terre', W, H, (84, 70, 74), 52), (0, 0)); g = en_couleurs(np.clip(.5 + (bruit(W, H, 9, 16, 3) - .5) * .8, 0, .99).astype(np.float32), (112, 156, 204), 8, eclat=.9)
    g.putalpha(Image.fromarray(((bruit(W, H, 24, 15, 3) > .62) * 230).astype(np.uint8))); im.alpha_composite(g); ombrer(im, (0, 0, W, 270), 'haut', .7, 110)
    im.alpha_composite(matiere('bois', W, 50, (132, 88, 62), 6, taille=25), (0, 270)); d = DR(im); d.line([0, 270, W, 270], fill=rgba((204, 152, 106))); d.rectangle([0, 292, W, 296], fill=(10, 8, 18, 160))
    j = new(40, 20); q = ImageDraw.Draw(j); _jouet(q, 2, 16, 0); _jouet(q, 22, 16, 1); im.alpha_composite(j.resize((160, 80), Image.NEAREST).crop((0, 0, 44, 80)), (0, 206)); im.alpha_composite(j.resize((160, 80), Image.NEAREST).crop((84, 0, 130, 80)), (138, 206))
    return im


def poupee(t, lum=1.0, souffle=0.0, vue=1.0):
    im = _niche().copy(); d = DR(im); d.ellipse([28, 262, 156, 282], fill=(8, 6, 16, 160))
    im.alpha_composite(x2(_poupee()), (0, 26)); f = lum * (.94 + .06 * math.sin(t * 12))
    eclairer(im, [(38, 150, 170, AMBER, 1.0 * f), (150, 90, 90, (110, 150, 230), .4)], (.18, .20, .34))
    if souffle > 0:                                                                                                            # une buée, devant sa bouche
        for i in range(12):
            u = clamp(souffle * 1.5 - i * .06)
            if 0 < u < 1:
                x, y = 94 + 34 * u + 5 * math.sin(i * 2.1), 148 - 26 * u + 7 * math.cos(i * 1.7); r_ = 9 + 16 * u; glow(im, x, y, r_, (224, 236, 255), .62 * (1 - u))
    return im


# ============================================================ le calendrier
@lru_cache(None)
def _calendrier():
    im = new(W, H); im.paste(matiere('bois', W, H, (120, 78, 56), 23, taille=20), (0, 0)); d = DR(im)
    d.polygon([(20, 60), (166, 56), (170, 262), (24, 266)], fill=(10, 6, 16, 130)); _coller(im, matiere('platre', W, H, (232, 222, 200), 4, contraste=.7), _masque(lambda m: m.polygon([(14, 52), (162, 48), (164, 254), (16, 258)], fill=255)))
    _coller(im, matiere('platre', W, H, (176, 46, 54), 6, contraste=.7), _masque(lambda m: m.polygon([(14, 52), (162, 48), (162, 76), (14, 80)], fill=255))); x = text_img("12 NUITS", (250, 240, 220), scale=2); im.alpha_composite(x, ((W - x.width) // 2, 52))
    d.ellipse([84, 42, 93, 51], fill=rgba((200, 206, 220))); d.point((87, 44), fill=rgba((255, 255, 255)))
    for i in range(12):
        x0, y0 = 22 + i % 3 * 46, 86 + i // 3 * 41; d.rectangle([x0, y0, x0 + 42, y0 + 36], outline=rgba((150, 134, 124))); n = 21 + i if i < 11 else 1
        s = text_img(str(n), (60, 48, 64), scale=2); im.alpha_composite(s, (x0 + 21 - s.width // 2, y0 + 5))
    return im


def calendrier(t, n, trait=1.0, cercle=False):
    """n cases marquées en rouge ; la dernière se trace (trait 0..1)."""
    im = _calendrier().copy(); d = DR(im)
    for i in range(n):
        x0, y0 = 22 + i % 3 * 46, 86 + i // 3 * 41; k = trait if i == n - 1 else 1
        if cercle:
            d.arc([x0 + 4, y0 + 3, x0 + 39, y0 + 34], -90, -90 + 350 * k, fill=rgba(ROUGE), width=3)
        else:
            u = clamp(k * 2); d.line([x0 + 7, y0 + 6, x0 + 7 + 28 * u, y0 + 6 + 25 * u], fill=rgba(ROUGE), width=3); u = clamp(k * 2 - 1)
            if u > 0:
                d.line([x0 + 35, y0 + 6, x0 + 35 - 28 * u, y0 + 6 + 25 * u], fill=rgba(ROUGE), width=3)
    eclairer(im, [(84 + 8 * math.sin(t * 1.3), 150, 160, (255, 222, 164), 1.12)], (.20, .20, .32)); poussieres(im, t, 4, 14)
    return im


# ============================================================ S1 AVERTISSEMENT, les pieds nus, la maison, il attend
def doc_chambre(t, lampe=1.0, x=36, **kw):
    def f(im):
        spr, _ = doctor(**kw); ground_shadow(im, x + 18, 290, 20, light_x=150); paste(im, spr, x, 290 - 64)
    return chambre(t, lampe, actors=[f])


class E1:
    dur, apres = 9.0, .5

    def frame(self, t0):
        layer = new(W, H)
        if fx.warning_card(layer, ("SCÈNES CHOQUANTES", "ENFANTS EN DANGER"), t0):
            return new(W, H, rgba(BLACK)), None, layer, {'bloom': 0}
        b, c, e = minutage(("il cherche", -.1, 4.7), ("ce soir", -.15, 7.2), ("l'attend", -.45, 8.7), mini=1.2)
        b = max(b, 4.5); c = max(c, b + 1.6); e = max(e, c + 1.1)
        t = t0 - 2.4; titre(layer, t, 31, (150, 206, 255), fin=3.3)
        if t0 < b:                                                        # ACCROCHE : des jambes décharnées, pieds nus dans la neige
            img = pas_geants(t, 2.4); av = None
            q = max([math.exp(-(t - (i * .92 * .78 + .30)) * 9) for i in range(4) if t > i * .92 * .78 + .30] or [0])
            if q > .45:
                img = shake(img, t, 1)
            return img, (1.04 + .05 * ease(t / 2.2), 96, 220), layer, {'vignette': .45, 'tension': .35, 'grade': 'froid', 'choc': .35 * q}
        if t0 < c:                                                        # la maison, et les traces qui avancent vers elle
            tt = t0 - b; pts = [(lerp(26, 104, (i / 21) ** .8) + 7 * math.sin(i * .5), lerp(306, 226, (i / 21) ** .72)) for i in range(22)]
            n = 5 + 15 * tt / (c - b)
            for i in range(9):
                once(('tr', i), 'step', 'snow', t=b + .12 + i * .24)
            img = champ(t, mx=122, my=222, traces=(pts, n, 1.0)); z = 1 + .55 * ease(tt / (c - b))
            return img, (z, lerp(90, 118, ease(tt / 1.6)), lerp(180, 206, ease(tt / 1.6))), layer, {'vignette': .4, 'grade': 'froid', 'avant': (branches(t, tt * 7), 2.6)}
        if t0 < e:                                                        # la chambre : il veille, une lampe allumée
            tt = t0 - c; once('cr', 'creak', t=c + .3)
            img = doc_chambre(t, prop='bag', blink=auto_blink(t, 2.3))
            return img, (1.02 + .10 * ease(tt / 1.5), 70, 220), layer, {'vignette': .45}
        tt = t0 - e; once('hm', 'boop', t=e + .72)
        img, cam = reaction(doc_chambre(t), tt, 'calme', 'inquiet', t0=.35, light='froid', yaw0=.45, yaw=-.55, look=(-.20, .02), bubble='!' if tt > .7 else None, bubble_t=.72)
        return img, cam, layer, {'vignette': .4, 'tension': .15}


# ============================================================ S2 LES PREMIÈRES NUITS : par-dessus son épaule à LUI, le calendrier, la fenêtre
class E2:
    dur, apres = 13.0, 1.0

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .42, 'tension': .15, 'grade': 'froid'}
        a, b, c, d, e = minutage(("du vingt", -.1, 2.6), ("il choisit", -.1, 5.0), ("les premières nuits", -.1, 6.7), ("ce sont les enfants", -.1, 9.4), ("le voient", -.1, 10.6), mini=1.1)
        if t < a:                                                        # il est de dos, immense, et il regarde la maison
            img = champ(t, mx=128, my=226)
            lay = new(W, H); lay.paste(dos(), (-14, 86 + round(math.sin(t * 1.9)))); img.alpha_composite(rim_light(lay, (170, 206, 255), 'droite', .7))
            fx.smoke(img, t, 74, 176, 7, (190, 206, 236)); once('sou', 'whisper', t=.2)
            caption(layer, "SCP-4666 : KETER", .35, t, y=22, accent=ROUGE, glitch=True)
            fxd['tension'] = .35
            return img, (1.02 + .10 * ease(t / a), 104, 190), layer, fxd
        if t < b:                                                        # les douze cases se cochent, puis lui qui lit
            tt = t - a; m = min(1.5, (b - a) * .56)
            if tt < m:
                n = min(12, int(tt / (m * .86) * 12) + 1)
                for i in range(12):
                    once(('ca', i), 'paper' if i % 2 else 'key', t=a + i * m * .86 / 12)
                fxd['grade'] = 'cinema'
                return calendrier(t, n, 1, True), (1.05 + .12 * ease(tt / m), 90, lerp(130, 190, tt / m)), layer, fxd
            tt -= m; once('fi', 'paper', t=a + m + .05)
            img = closeup(doc_chambre(t), tt, 'pensif', 'inquiet', pal((tt - .5) / .3), light='chaud', shot='poitrine', yaw=.5, geste='fiche', gk=clamp(tt / .35), look=(.12, .18))
            fxd['grade'] = 'cinema'
            return img, (1 + .08 * ease(tt / 1.5), 92, 160), layer, fxd
        if t < c:                                                        # à l'orée du bois, un tronc de trop
            tt = t - b; k = ease(tt / 1.0); once('hh', 'hit', t=b + .5)
            img = champ(t, mx=136, my=220, actors=[lambda im: (poser_lui(im, lerp(-6, 58, k), 292, k=1.0, halo=.7), _sap(im, 2, 314, 236, 3))])
            fxd.update(tension=.4, avant=(branches(t, -tt * 5), 2.6))
            return img, (1.04 + .10 * ease(tt / 1.6), 84, 214), layer, fxd
        if t < d:                                                        # la fenêtre : nuit 1, nuit 3, nuit 6. Il se rapproche
            tt = t - c; p = (d - c) / 3; i = min(2, int(tt / p)); u = tt - i * p
            for q in range(3):
                once(('nu', q), 'switch', t=c + q * p); once(('nh', q), 'thud', t=c + q * p + .06)
            img = fenetre(t, (.20, .38, .60)[i], (116, 62, 118)[i], (213, 224, 241)[i], aur=(.9, .6, .35)[i])
            caption(layer, ("NUIT 1", "NUIT 3", "NUIT 6")[i], c + i * p, t, y=286, accent=COLD)
            fxd.update(tension=.15 + .15 * i, choc=.35 * math.exp(-u * 9))
            z = (1.30, 1.18, 1.06)[i] + .08 * ease(u / p)
            return img, (z, (112, 70, 112)[i], (190, 184, 170)[i]), layer, fxd
        if t < e:                                                        # deux grands yeux au-dessus de la couette
            tt = t - d; once('cou', 'paper', t=d + .15); once('co2', 'scurry', t=d + .5)
            return enfant(t, tt, 0 if .32 < tt < .42 else 1), (1.02 + .14 * ease(tt / 1.4), 90, 176), layer, fxd
        tt = t - e                                                       # nuit 7 : il est derrière la vitre
        once('rv', 'reveal', t=e + .02); once('so', 'whisper', t=e + .8); once('so2', 'whisper', t=e + 2.1)
        ext = champ(t, avec=False, seed=2, aur=.5)
        im = face_lui(ext, tt, rire=clamp((tt - 1.3) / .8), dy=46, paup=0 if .9 < tt < 1.0 else 1)
        img = fenetre(t, fond=im, buee=max(0, .45 * math.sin(tt * 2.6)), bx=112, by=232)
        if tt < .35:
            img = shake(img, t, 2)
        fxd.update(tension=.75, grade='horreur' if tt < .12 else 'froid', choc=math.exp(-tt * 6))
        return img, (1.03 + .16 * ease(tt / 2.6), 90, 158), layer, fxd


# ============================================================ S3 HUITIÈME NUIT : le toit, l'odeur, le grenier
class E3:
    dur, apres = 10.0, 1.1

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .2}
        a, b, c, d = minutage(("une odeur", -.55, 3.0), ("une odeur", .1, 3.9), ("le docteur", -.1, 5.6), ("personne", -.15, 8.2), mini=.9)
        s0 = max(.7, quand("des pas", -.1, 1.4)); pas = [(s0 + i * .62, 26 + i * 34) for i in range(5)]
        for i, (q, _) in enumerate(pas):
            once(('p', i), 'thud', t=q); once(('pb', i), 'creak' if i % 2 else 'paper', t=q + .05)
        if t < a:                                                        # le salon ; la poussière tombe au rythme des pas
            img = salon(t, pas, pose=dict(front='coffee', prop='coffee', blink=auto_blink(t, 2.1), mouth='open' if t > s0 + .1 else 'neutral', bob=1 if s0 < t < s0 + .15 else 0))
            caption(layer, "NUIT 8", .2, t, y=22, accent=AMBER)
            q = max([math.exp(-(t - x) * 8) for x, _ in pas if t > x] or [0])
            if q > .5:
                img = shake(img, t, 1)
            return img, (1.02 + .12 * ease(t / a), 92, lerp(190, 150, ease(t / a))), layer, fxd
        if t < b:                                                        # ses yeux suivent les pas au plafond
            tt = t - a; img = closeup(salon(t, pas), tt, 'inquiet', 'peur', pal((tt - .3) / .3), light='chaud', yaw=.4, pitch=.22, look=(lerp(-.25, .30, pal(tt / 1.0, 6)), .30), blink=False)
            d_ = DR(img); r = rng(4)
            for i in range(14):
                y = (r.uniform(0, 300) + tt * 130) % 320; d_.point((r.uniform(10, 170), y), fill=rgba((232, 214, 184)))
            fxd['tension'] = .35
            return img, (1.02 + .08 * tt, 92, 160), layer, fxd
        if t < c:                                                        # l'odeur : la main sur la bouche
            tt = t - b; once('od', 'whisper', t=b); once('od2', 'hop', t=b + .35)
            img = closeup(salon(t, odeur=1.0, lum=.8), tt, 'effort', light={**face.LUMIERES['chaud'], 'teinte': ((.52, .60, .44), (.96, 1.0, .72))}, yaw=-.5, geste='bouche', gk=clamp(tt / .3), look=(-.1, -.02), sweat=.3)
            brume(img, t * 2.5, 40, 320, (132, 160, 84), .55, 9, 30)
            fxd.update(tension=.3)
            return img, (1.02 + .10 * ease(tt / 1.6), 88, 165), layer, fxd
        if t < d:                                                        # le grenier, le faisceau qui balaie ; à droite, quelque chose est plié
            tt = t - c; D = d - c; v = .10 + .34 * math.sin(tt * 1.7)
            x = lerp(98, 108, clamp(tt / D)) - 4; mt = ease((tt - D * .42) / .6)
            once('g1', 'creak', t=c + .1); once('g2', 'creak', t=c + D * .5); once('g3', 'drip', t=c + D * .7)
            img = grenier(t, v, x, montre=.75 * mt)
            caption(layer, "LE GRENIER", c + .15, t, y=286, accent=AMBER)
            fxd.update(tension=.25 + .3 * mt, grade='froid')
            return img, (1.03 + .22 * ease(tt / D), lerp(82, 112, ease((tt - .5) / D)), 208), layer, fxd
        tt = t - d                                                       # soulagé... derrière lui, ça se déplie
        k = ease((tt - .55) / 1.5); once('ou', 'boop', t=d + .1); once('dep', 'creak', t=d + .7); once('dep2', 'creak', t=d + 1.25); once('dep3', 'whisper', t=d + 1.0); once('dep4', 'hit', t=d + 1.5)
        fo = grenier(t, doc=False, ambiance=(.42, .46, .66))
        poser_lui(fo, 134, lerp(330, 262, k), k=1.25, halo=1.0 * k, col=(26, 30, 56), bord=(190, 222, 255), cote='gauche', yeux=k, force=1.0); fo = fx.flouter(fo, 1.8)
        img = closeup(None, tt, 'soulage', 'inquiet', pal((tt - 2.0) / .3), light='chaud', shot=(54, 62, 176), yaw=-.45, geste='front', gk=clamp(tt / .3) * clamp((2.0 - tt) / .3), fond=fo, look=(-.12, 0) if tt < 2.0 else (.28, .06), dim=.95)
        fxd.update(tension=.2 + .5 * k, grade='froid')
        return img, (1.0 + .10 * ease(tt / 2.5), 100, 150), layer, fxd


# ============================================================ S4 DOUZIÈME NUIT : le couloir, la porte, les lumières, le sac
class E4:
    dur, apres = 11.5, .8

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .5, 'tension': .35}
        a, b, c, d, e, f = minutage(("aucune porte", -.75, 3.0), ("aucune porte", .55, 4.2), ("au matin", -.1, 5.6), ("sauf un enfant", -.1, 7.9), ("dans son sac", -.1, 9.6), ("dans son sac", 1.0, 10.8), mini=1.0)
        if t < a:                                                        # l'ombre traverse le couloir
            x = lerp(-190, 40, t / a)
            for i in range(5):
                once(('w', i), 'step', 'wood', t=.45 + i * .55); once(('wc', i), 'creak', t=.5 + i * .55) if i % 2 == 0 else None
            caption(layer, "NUIT 12", .15, t, y=22, accent=ROUGE, glitch=True)
            return jambe_couloir(couloir(t, x), t), (1.02 + .06 * ease(t / a), 92, 200), layer, fxd
        if t < b:                                                        # sous la porte : deux pieds s'arrêtent
            tt = t - a; k = ease(tt / .62); once('s1', 'step', 'wood', t=a + .2); once('s2', 'step', 'wood', t=a + .55); once('s3', 'hit', t=a + .66)
            fxd['tension'] = .55
            return bas_porte(t, k), (1.04 + .16 * ease(tt / 1.4), 88, 208), layer, fxd
        if t < c:                                                        # derrière la porte, il ne respire plus
            tt = t - b; once('br', 'whisper', t=b + .2)
            img = closeup(bas_porte(t, 1), tt, 'peur', light='dessous', shot='tres_gros', yaw=-.35, look=(-.22, -.10), blink=False, dim=.95 + .05 * math.sin(t * 20))
            fxd['tension'] = .5
            return img, (1.02 + .08 * tt, 96, 165), layer, fxd
        if t < d:                                                        # dehors : les fenêtres s'éteignent, une à une
            tt = t - c; D = d - c; q = [D * .28, D * .52, D * .76]; n = sum(tt > x for x in q)
            for i, x in enumerate(q):
                once(('off', i), 'switch', t=c + x); once(('oft', i), 'hit', t=c + x + .02)
            lits = tuple(int(i >= n) for i in range(3)); lits = (lits[0], lits[1], lits[2])
            img = champ(t, lits, 90, 246, 2, aur=.75 - .2 * n, ambiance=(.52 - .05 * n, .58 - .05 * n, .80 - .05 * n), fumee=n < 3)
            ch = max([math.exp(-(tt - x) * 8) for x in q if tt > x] or [0])
            fxd.update(tension=.2 + .2 * n, grade='froid', choc=.35 * ch)
            return img, (1.02 + .12 * ease(tt / D), 90, 196), layer, fxd
        if t < e:                                                        # il s'en va vers la forêt
            tt = t - d; D = e - d; x = lerp(96, 38, tt / D); ph = int(tt * 7) % 8
            for i in range(4):
                once(('sn', i), 'step', 'snow', t=d + .1 + i * .42); once(('snt', i), 'thud', t=d + .1 + i * .42)
            pts = [(150 - i * 9, 270 + (i % 2) * 2) for i in range(int((150 - x) / 9))]

            def f_(im):
                d_ = DR(im); d_.polygon([(x + 20, 262), (W, 246), (W, 262), (x + 20, 276)], fill=(60, 78, 146, 150)); empreintes(im, pts, 99, .9); poser_lui(im, x, 276, 'marche', ph, 1.0, halo=.3, flip=True, col=(36, 40, 66), bord=(196, 226, 255), cote='droite', fond=.6, force=1.0)
                if int(tt * 4) % 3 == 1:                                  # dans le sac, ça bouge
                    d_.ellipse([x + 46, 168, x + 61, 184], fill=rgba((52, 50, 74))); d_.arc([x + 46, 168, x + 61, 184], 280, 80, fill=rgba((196, 226, 255)))
            img = champ(t, (0, 0, 0), 142, 222, 1, aur=.5, actors=[f_], fumee=False); yeux_lui(img, x, 276, 'marche', 1.0, True)
            fxd.update(grade='froid', avant=(branches(t, 4), 2.6), tension=.45)
            return img, (1.05 + .10 * ease(tt / D), lerp(96, 78, tt / D), 214), layer, fxd
        if t < f:                                                        # il ne reste que l'ours
            tt = t - e; once('ou', 'chime', t=e + .1); fxd.update(grade='froid', tension=.1)
            return ours(t, tt), (1.02 + .10 * ease(tt / 1.2), 90, 190), layer, fxd
        tt = t - f; once('cl', 'hit', t=f + .5)
        img, cam = reaction(champ(t, (0, 0, 0), 120, 224, aur=.5, fumee=False), tt, 'inquiet', 'terreur', t0=.15, light={**face.LUMIERES['nuit'], 'ambiance': .30, 'force': .84, 'teinte': ((.54, .58, .86), (.90, .96, 1.10))}, yaw=.5, look=(.12, -.16), geste='bouche')
        snow_layers(img, t, 21, dens=.7); fxd.update(grade='froid', tension=.3)
        return img, cam, layer, fxd


# ============================================================ S5 LES CADEAUX : le matin, le paquet, la brosse
class E5:
    dur, apres = 11.0, .8

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .36, 'tension': .05, 'grade': 'chaud'}
        a, b, c, d, e = minutage(("il laisse", -.1, 2.2), ("comme cette", -.1, 4.0), ("à la place", -.1, 5.2), ("dents de lait", -.15, 7.4), ("enfants différents", -.15, 10.0), mini=1.0)
        if t < a:                                                        # au matin, l'enfant dort encore
            x = lerp(-26, 6, t / a)

            def f(im):
                spr, _ = doctor(phase=(x / 26) % 1, prop='bag'); ground_shadow(im, x + 18, 296, 20, light_x=58); paste(im, spr, x, 296 - 64)
            for i in range(4):
                once(('oi', i), 'chime', t=.3 + i * .5) if i % 2 == 0 else once(('oi', i), 'boop', t=.3 + i * .5)
            return chambre(t, matin=True, actors=[f], cadeaux=True), (1.02 + .06 * ease(t / a), 90, 200), layer, fxd
        if t < b:                                                        # trois paquets au pied du lit
            tt = t - a; img = crop2(chambre(t, matin=True, cadeaux=True), 20, 226, 90, 94 if False else 160) if False else crop2(chambre(t, matin=True, cadeaux=True), 16, 160, 90, 160)
            once('no', 'paper', t=a + .3); once('no2', 'chime', t=a + .1); once('no3', 'paper', t=a + 1.0)
            return img, (1.0 + .28 * ease(tt / (b - a)), lerp(84, 78, tt), lerp(210, 236, tt / (b - a))), layer, fxd
        if t < c:                                                        # il déballe, curieux
            tt = t - b; once('pa', 'paper', t=b + .1); once('pb', 'paper', t=b + .45); once('pc', 'switch', t=b + .75)
            img = closeup(chambre(t, matin=True), tt, 'curieux', 'content', pal((tt - .3) / .3), light='jour', shot='poitrine', yaw=.5, look=(.10, -.26), pitch=-.08, glint=(tt - .3) / .6 if .3 < tt < .9 else None)
            return img, (1.02 + .10 * ease(tt), 92, 165), layer, fxd
        if t < d:                                                        # une brosse en bois, mal taillée
            tt = t - c; fxd.update(grade='cinema', tension=.1 + .1 * tt); once('br', 'hit', t=c + .05)
            return brosse(t, tt), (1.0 + .18 * ease(tt / (d - c)), lerp(84, 96, ease(tt / 1.8)), lerp(172, 156, ease(tt / 1.8))), layer, fxd
        if t < e:                                                        # tout près : ce ne sont pas des poils
            tt = t - d; once('rev', 'reveal', t=d + .05)
            for i in range(6):
                once(('de', i), 'key', t=d + .25 + i * .13)
            v = max(d + 1.6, quand("de quarante-trois enfants", -.1, 9.0)); caption(layer, "43 DENTS DE LAIT" if t < v else "43 ENFANTS", d + .15 if t < v else v, t, y=286, accent=OS if t < v else ROUGE)
            if t > v:                                                     # la caméra glisse d'une dent à l'autre
                once('v', 'hit', t=v); w = t - v
                fxd.update(grade='froid', tension=.55, choc=.5 * math.exp(-w * 7))
                return crop2(brosse(t, tt), lerp(66, 108, clamp(w / 1.8)), lerp(118, 98, clamp(w / 1.8)), 60, 107), (1.04 + .06 * w, 90, 160), layer, fxd
            fxd.update(grade='horreur' if tt < .1 else 'froid', tension=.5, choc=.8 * math.exp(-tt * 6))
            return brosse(t, tt, True), (1.02 + .14 * ease(tt / 1.5), 96, 150), layer, fxd
        tt = t - e; once('cl', 'clank', t=e + .85); once('cl2', 'thud', t=e + .88)
        rf = brosse(t, 0).crop((60, 70, 170, 200)); fxd.update(tension=.35, grade='froid')
        img, cam = reaction(chambre(t, matin=True), tt, 'curieux', 'peur', t0=.30, light='froid', shot='tres_gros', yaw0=.35, yaw=.12, look=(.02, -.20), reflect=rf)
        return img, cam, layer, fxd


# ============================================================ S6 SOUS LA TERRE : la descente, l'atelier, le tabouret vide, la poupée
class E6:
    dur, apres = 13.5, 1.5

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .45, 'tension': .2, 'grade': 'froid'}
        a, b, c, d, e = minutage(("les enfants du sac", .95, 3.6), ("une petite fille", -.1, 5.2), ("quand tu ne peux", -.1, 7.8), ("tu deviens", -.35, 10.4), ("tu deviens", .5, 11.2), mini=1.1)
        e = max(e, d + .9)
        if t < a:                                                        # la caméra s'enfonce sous la neige, jusqu'à la grotte
            u = clamp((t - .35) / (a - .5)); y = (TH - H) * ease(u)
            base = _coupe().copy(); y = int(y)
            im = base.crop((0, y, W, y + H))
            if y > TH - H - 300:                                          # l'atelier vit déjà quand on arrive
                at = atelier(t); o = TH - H - y; z = new(W, H); z.paste(at, (0, o)); m = np.array(z); s = np.asarray(im)[:, :, :3]
                if o >= 0:
                    lim = min(H, o + 40); m[o:lim, :, :3] = np.where((np.random.RandomState(2).rand(40, W) > np.linspace(0, 1, 40)[:, None])[:lim - o, :, None], s[o:lim], m[o:lim, :, :3])
                im.alpha_composite(Image.fromarray(m))
            L = [(126, 212 - 20 - y, 70, AMBER, .5)] + [(x, yy - y, 34, AMBER, .95) for x, yy in ((43, 394), (165, 448), (33, 514), (153, 562))] + [(x, yy + TH - H - y, 66, AMBER, .8) for x, yy in ((12, 194), (72, 194), (132, 194), (38, 242), (106, 242))]
            k = clamp(y / 260); amb = (lerp(.95, .22, k), lerp(.95, .26, k), lerp(1.0, .42, k))
            eclairer(im, [l for l in L if -80 < l[1] < H + 80], amb)
            for i in range(7):
                once(('de', i), 'drip' if i % 2 else 'thud', t=.4 + i * (a - .5) / 7)
            once('de', 'whisper', t=.5); fxd['choc'] = .25 * math.sin(u * math.pi)
            return im, None, layer, fxd
        if t < b:                                                        # l'atelier : l'ombre passe, ils tapent plus vite
            tt = t - a; D = b - a; k = tt / D
            for i in range(9):
                once(('ma', i), 'clank' if i % 3 else 'key', t=a + .1 + i * D / 9)
            img = eclair_atelier(atelier(t, ombre=lerp(-70, 150, k), vite=1 + 1.2 * k), t); fxd['tension'] = .4; once('om', 'hit', t=a + D * .35)
            return img, (1.02 + .12 * ease(k), 90, 206), layer, fxd
        if t < c:                                                        # il lit la déposition
            tt = t - b; once('fi', 'paper', t=b + .1)
            img = closeup(doc_chambre(t, .8), tt, 'inquiet', 'peur', pal((tt - 1.3) / .3), light='chaud', shot='poitrine', yaw=.45, geste='fiche', gk=clamp(tt / .3), look=(.10, .16), dim=.9 + .06 * math.sin(t * 15))
            caption(layer, "TÉMOIGNAGE, 2018", b + .1, t, y=22, accent=OS)
            m = (c - b) * .52
            if tt > m:                                                    # dans ses verres, l'atelier
                u = tt - m; once('ve', 'thud', t=b + m); rf = eclair_atelier(atelier(t), t, (.42, .46, .62)).crop((20, 150, 160, 290)); fxd.update(grade='froid', tension=.3)
                return closeup(doc_chambre(t, .8), u, 'peur', light='chaud', shot='tres_gros', yaw=.18, look=(.05, .10), reflect=rf, blink=False), (1.02 + .10 * ease(u / 1.5), 92, 172), layer, fxd
            fxd['grade'] = 'cinema'
            return img, (1.0 + .12 * ease(tt / 2.4), 92, 160), layer, fxd
        if t < d:                                                        # ils sont quatre, maintenant
            tt = t - c; D = d - c; p = D * .5
            img = eclair_atelier(atelier(t, absent=1, vite=.7), t, (.24, .28, .44))
            for i in range(5):
                once(('mb', i), 'key', t=c + .2 + i * .42)
            if tt < p:
                return img, (1.04 + .05 * tt, 90, 206), layer, fxd
            once('vi', 'hit', t=c + p); img = crop2(img, 45, 140, 90, 160); fxd['tension'] = .35
            return img, (1.04 + .26 * ease((tt - p) / p), 90, 176), layer, fxd
        if t < e:                                                        # sur l'étagère : deux tresses, une ficelle rouge
            tt = t - d; once('tr', 'chime', t=d + .1); fxd['tension'] = .4
            return crop2(poupee(t, 1.0), 24, 122, 90, 160), (1.02 + .10 * tt, 90, 160), layer, fxd
        tt = t - e; once('rv', 'reveal', t=e + .02); once('sf', 'whisper', t=e + 1.35); once('sf1', 'boop', t=e + 1.5)
        img = poupee(t, 1.0 if tt < 2.7 else .9, souffle=clamp((tt - 1.3) / 1.7) if tt > 1.3 else 0)          # et devant sa bouche peinte, une buée
        fxd.update(tension=.6, choc=.7 * math.exp(-tt * 6))
        return img, (1.02 + .34 * ease(tt / 2.8), 92, lerp(150, 136, ease(tt / 2.8))), layer, fxd


# ============================================================ S7 LA SIXIÈME NUIT : il vérifie dehors. Mais la buée est à l'intérieur
@lru_cache(None)
def _vitre_dehors():
    """La fenêtre vue du dehors : bois rouge, neige sur le rebord, givre."""
    im = new(W, H); _coller(im, matiere('planches', W, H, (150, 52, 50), 3, taille=13), _masque(lambda m: (m.rectangle([0, 0, W, H], fill=255), m.rectangle([18, 26, 162, 274], fill=0))))
    _coller(im, matiere('bois', W, H, (206, 210, 222), 6, taille=30, contraste=.6), _masque(lambda m: (m.rectangle([8, 16, 172, 284], fill=255), m.rectangle([18, 26, 162, 274], fill=0), m.rectangle([18, 62, 162, 67], fill=255)))); d = DR(im)
    d.rectangle([18, 26, 19, 274], fill=(20, 18, 40, 190)); d.rectangle([18, 26, 162, 28], fill=(20, 18, 40, 190)); d.rectangle([18, 68, 162, 69], fill=(20, 18, 40, 170)); d.line([7, 15, 173, 15], fill=rgba(INK)); d.line([7, 285, 173, 285], fill=rgba(INK))
    r = np.random.RandomState(4); yy, xx = np.mgrid[0:H, 0:W]; g = bruit(W, H, 7, 24, 3); e = np.minimum(np.minimum(xx - 20, 162 - xx), np.minimum(yy - 70, (274 - yy) * .5))
    k = np.clip(1.1 - e / (3 + 34 * np.clip(g - .42, 0, 1)), 0, 1) * ((xx > 19) & (xx <= 162) & (yy > 69) & (yy <= 274)); a = np.zeros((H, W, 4), np.uint8); a[:, :, :3] = (206, 226, 255); a[:, :, 3] = np.floor(k * 6 + BAYER[yy % 4, xx % 4]) / 6 * 180
    im.alpha_composite(Image.fromarray(a))
    for x in range(4, 176):
        h = 9 + 3 * math.sin(x * .13) + 2 * math.sin(x * .31); d.line([x, 276 - h, x, 284], fill=rgba((214, 226, 250))); d.point((x, 276 - h), fill=rgba((250, 252, 255)))
        if 8 < x < 172:
            h = 5 + 2 * math.sin(x * .17 + 1); d.line([x, 16 - h, x, 17], fill=rgba((214, 226, 250)))
    eclairer(im, [(90, 200, 150, AMBER, .35)], (.52, .60, .86))
    return im


def fond_chambre(t, lampe, k, monte):
    """La chambre derrière lui, vue du dehors ; k = l'homme sort de l'ombre."""
    im = chambre(t, lampe * 1.3, lit=False).transpose(FLIP); eclairer(im, [(60, 200, 190, AMBER, 1.5 * lampe)], (1.15, 1.0, .95) if lampe else (1.0, 1.0, 1.1))
    if k > 0:
        poser_lui(im, 136, lerp(420, 376, monte), k=1.8, halo=.9 * k, col=mix((30, 28, 44), (8, 8, 18), k), bord=(130, 160, 220), cote='gauche', yeux=k)
    return fx.flouter(im, 1.6)


class E7:
    dur, apres = 13.0, 4.7

    def frame(self, t):
        layer = new(W, H); fxd = {'vignette': .42, 'tension': .12, 'grade': 'froid'}
        a, b, c, d = minutage(("pour l'instant", -.1, 2.4), ("si un enfant", -.1, 4.4), ("crois-le", -.5, 7.6), ("abonne", -.15, 8.6), mini=1.1)
        f = max(quand("douzième nuit", .15, d + 1.6), d + 1.3); g = f + 1.35; coupe = g + 1.15              # deuxième buée ; noir ; coupure
        if t >= coupe:
            t0 = coupe + .35
            if t < t0 + 1.2:
                typewriter(layer, "PROCHAIN", t0, t, y=128)
            else:
                l = text_img("PROCHAIN", (236, 232, 226), shadow=(40, 10, 16), scale=2); paste(layer, l, (W - l.width) // 2, 128)
                typewriter(layer, "PATIENT...", t0 + 1.2, t, y=150)
            if t > coupe + 1.2:
                for i, s in enumerate(("SCP-4666", "HERCULES ROCKEFELLER", "SCP WIKI - CC BY-SA 3.0")):
                    x = text_img(s, (150, 144, 160)); paste(layer, x, (W - x.width) // 2, 270 + 12 * i)
            return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
        if t < a:                                                        # sixième croix
            q = max(.5, quand("sixième", -.1, 1.4)); once('x1', 'paper', t=q); once('x2', 'paper', t=q + .2); once('x3', 'hit', t=q + .3); fxd['grade'] = 'cinema'
            return calendrier(t, 6 if t > q else 5, clamp((t - q) / .4) if t > q else 1), (1.06 + .22 * ease(t / a), 112, 150), layer, fxd
        if t < b:                                                        # dehors : le champ, les arbres... et l'un d'eux cligne
            tt = t - a; D = b - a; once('ve', 'whisper', t=a + .2); y_ = 1 if tt > D * .45 and not D * .72 < tt < D * .80 else 0; once('cl', 'switch', t=a + D * .45)
            img = fenetre(t, .36, 128, 216, aur=.8, yeux=.9 * y_) if y_ else fenetre(t, .36, 128, 216, aur=.8, yeux=0)
            return img, (1.05 + .50 * ease(tt / D), lerp(90, 124, ease(tt / D)), lerp(170, 168, ease(tt / D))), layer, fxd
        lampe = 1.0 if t < f else (.0 if t > f + .55 or int(t * 16) % 3 == 0 else .7)
        if t < c:                                                        # vu du dehors, il guette, puis se détend
            tt = t - b; D = c - b
            img = closeup(None, tt, 'inquiet', 'soulage', pal((tt - D * .5) / .4), light='chaud', shot=(52, 74, 186), yaw=.25, look=(.16 * math.sin(tt * 1.6), -.02), fond=fond_chambre(t, 1, 0, 0), geste='lunettes' if tt < 1.3 else None, gk=clamp((tt - .3) / .5))
            glow(img, 98, 226, 26, (214, 228, 250), .35 + .3 * math.sin(tt * 2.1))
            img.alpha_composite(_vitre_dehors()); snow_layers(img, t, 7, dens=1.1); once('lu', 'switch', t=b + .8); once('ou', 'boop', t=b + D * .5)
            return img, (1.02 + .10 * ease(tt / D), 88, 176), layer, fxd
        if t < d:                                                        # l'enfant, qui montre quelque chose des yeux
            tt = t - c; once('co', 'paper', t=c + .1); once('co2', 'scurry', t=c + .35)
            return enfant(t, tt), (1.10 + .10 * ease(tt), 92, 172), layer, {**fxd, 'tension': .35}
        tt = t - d; u = t - f                                             # derrière lui, à l'intérieur
        k = ease((tt - .15) / 1.0)
        for i, q in enumerate((0, .12, .3, .5)):
            once(('la', i), 'buzz', t=f + q)
        once('bu', 'whisper', t=d + .3); once('mo', 'creak', t=d + .5); once('h', 'hit', t=f); once('off', 'switch', t=f + .55); once('rv', 'reveal', t=f + .58)
        if t >= g + .9:
            once('noir', 'slam', t=g + .9)
            return new(W, H, rgba(BLACK)), None, layer, {'vignette': .4}
        if t >= g:                                                        # il est à dix centimètres
            v = t - g; once('gr', 'reveal', t=g); once('gr2', 'hit', t=g)
            img = face_lui(chambre(t, 0), v, rire=1.0, dy=-6, lum=.92, halo=.9); img = shake(img, t, 3 if v < .3 else 1)
            return img, (1.10 + .45 * ease(v / .9), 90, 130), layer, {'vignette': .5, 'tension': .9, 'grade': 'froid', 'choc': math.exp(-v * 7)}
        tour = pal((u - .75) / .35)
        img = closeup(None, tt, 'content' if u < 0 else 'peur', 'terreur', pal((u - .75) / .3), light='chaud' if lampe else 'nuit', shot=(52, 74, 186), yaw=lerp(.25, .66, tour), look=(.04, .02) if u < .35 else (.34, .12), blink=u < 0, fond=fond_chambre(t, lampe, k, k), dim=max(.55, lampe))
        glow(img, 136, 138, 20, (224, 234, 252), .9 * ease((tt - .6) / .6) * (.7 + .3 * math.sin(tt * 3))); glow(img, 98, 226, 24, (214, 228, 250), .35)                    # une buée de trop, au-dessus de la sienne
        img.alpha_composite(_vitre_dehors()); snow_layers(img, t, 7, dens=1.1)
        fxd.update(tension=.2 + .4 * k + (.3 if u > .55 else 0), choc=.7 * math.exp(-(u - .55) * 7) if u > .55 else 0)
        if .55 < u < .85:
            img = shake(img, t, 2)
        return img, (1.03 + .16 * ease(tt / 3.0), 100, 160), layer, fxd


SCENES = [E1, E2, E3, E4, E5, E6, E7]

TRANSITIONS = [("cross", 0.5), ("black", 0.6), ("wipe", 0.5), ("door", 0.8), ("black", 0.6), ("cross", 0.6)]

SOUND = {
    "surface": ["snow", "snow", "wood", "wood", "wood", "stone", "wood"],
    "ambience": ["wind", "wind", "hum", "wind", "none", "muffled", "wind"],
    "music": [(0, 0.3, "dark"), (0, ("ce soir", 0, 7.2), "curious"), (2, ("personne", -.2, 8.2), "silence"), (2, ("personne", 1.4, 9.8), "dark"),
              (3, ("aucune porte", -.75, 3.0), "silence"), (3, ("au matin", -.1, 5.6), "dark"), (4, 0.0, "box"), (4, ("dents de lait", -.15, 7.4), "dark"),
              (5, ("une petite fille", 0, 5.2), "box"), (5, ("tu deviens", -.35, 10.4), "silence"), (5, ("tu deviens", .5, 11.2), "dark"),
              (6, 0.0, "curious"), (6, ("abonne", 0, 8.6), "dark"), (6, ("douzième nuit", 2.40, 12.5), "cut")],
    "root": 3,
    # une boîte à musique de Noël qui boite : une valse d'enfant, douze petits coups, et la bonne note qui glisse d'un demi-ton (mi bémol, la bémol)
    "theme": {"univers": "berceuse", "bpm": 76,
              "motif": [(0, 81), (1, 77), (1.5, 74), (3, 76), (4, 77), (5, 74), (5.5, 70), (7, 75), (8, 74), (9, 70), (9.5, 67), (11, 70), (12, 73), (13.5, 76), (15, 80),
                        (16, 81), (17, 77), (17.5, 74), (19, 81), (20, 82), (21, 79), (21.5, 75), (23, 74), (24, 79), (25, 74), (25.5, 70), (28, 69), (29.5, 73), (31, 68)]},
}

META = {
    "title": "Dr Pixel - Épisode 31 : Les douze nuits (SCP-4666)",
    "file": "DrPixel-EP031-SCP-4666.mp4",
    "voice": "Charon",
    "tts_model": "gemini-3.1-flash-tts-preview",
    "rev": 2,
    "tiktok_title": "Dr Pixel et l'homme des douze nuits, SCP-4666",
    "caption": ("Du 21 décembre au 2 janvier, il cherche une maison isolée sous la neige... et ses cadeaux, il vaut mieux ne pas les ouvrir ❄️🎁 "
                "Tu regarderais par la fenêtre cette nuit, toi ? "
                "#scp #scpfoundation #scp4666 #pixelart #animation "
                "· SCP-4666 par Hercules Rockefeller, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "En ce moment même, il marche pieds nus dans la neige. Il cherche une maison où dort un enfant. Ce soir, le docteur Pixel l'attend."},
    {"text": "Voici SCP-4666. Du 21 décembre au 2 janvier, il choisit une maison isolée. Les premières nuits, il reste au loin, il regarde. Ce sont les enfants qui le voient.",
     "say": "Voici S.C.P. quatre six six six. Du vingt et un décembre au deux janvier, il choisit une maison isolée. Les premières nuits, il reste au loin, il regarde. Ce sont les enfants qui le voient."},
    {"text": "Huitième nuit. Des pas sur le toit. Une odeur horrible dans la maison. Le docteur fouille le grenier. Personne."},
    {"text": "Douzième nuit. Des pas dans le couloir. Aucune porte forcée. Au matin, il ne reste personne. Sauf un enfant, qu'il emporte dans son sac."},
    {"text": "Parfois, il épargne la maison, il laisse des cadeaux. Comme cette brosse. À la place des poils, 43 dents de lait. De 43 enfants différents.",
     "say": "Parfois, il épargne la maison, il laisse des cadeaux. Comme cette brosse. À la place des poils, quarante-trois dents de lait. De quarante-trois enfants différents."},
    {"text": "Qui les fabrique ? Les enfants du sac. Loin sous la terre. Une petite fille en est revenue. Elle a dit, quand tu ne peux plus faire les jouets, tu deviens le jouet."},
    {"text": "Cette nuit, c'est la sixième. Pour l'instant, il regarde. Si un enfant te parle d'un grand monsieur dans la neige, crois-le. Abonne-toi, avant la douzième nuit."},
]
