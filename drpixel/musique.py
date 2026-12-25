"""Musique de fond Dr Pixel : un thème original composé pour chaque épisode, accordé à l'univers du SCP.

Dans l'épisode : SOUND["theme"] = {"univers": "berceuse", "motif": [(temps, note), ...], "bpm": 80}
  univers : un nom de UNIVERS (voir sa description). Obligatoire en pratique : c'est lui qui colle au SCP.
  motif   : la mélodie propre à l'épisode, sur 32 temps (8 mesures), notes MIDI de 60 à 86 pensées en ré mineur
            (SOUND["root"] transpose tout). Sans motif, une mélodie est tirée au sort (toujours la même pour un épisode donné).
  bpm     : facultatif, sinon celui de l'univers.
L'arc de SOUND["music"] pilote l'intensité : curious = complet, box = mélodie presque seule, dark = grave et pulsation en avant,
silence = coupé, cut = fin. La musique passe sous la voix.
Écouter ou mesurer un univers seul : python3 musique.py berceuse sortie.wav [root]
"""
import sys, wave
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
# accords sur 8 mesures (basse, notes) en ré mineur
_LAMENT = [(50, (62, 65, 69)), (46, (62, 65, 70)), (43, (62, 67, 70)), (45, (61, 64, 69)), (50, (62, 65, 69)), (51, (63, 67, 70)), (43, (62, 67, 70)), (45, (61, 64, 67))]
_FIXE = [(50, (62, 65, 69)), (50, (62, 65, 68)), (51, (63, 67, 70)), (50, (62, 65, 69)), (50, (62, 65, 69)), (46, (62, 65, 70)), (51, (63, 67, 70)), (45, (61, 64, 67))]
_DOUX = [(50, (62, 65, 69)), (46, (62, 65, 70)), (41, (60, 65, 69)), (48, (60, 64, 67)), (43, (62, 67, 70)), (50, (62, 65, 69)), (46, (62, 65, 70)), (45, (61, 64, 69))]
UNIVERS = {
    # nom : quand l'utiliser, tempo, timbre de la mélodie, accords, rythme de basse (temps, intervalle), arpège, percussion, réverbération (s)
    "berceuse":   dict(pour="enfants, poupées, maison, corps qui change, horreur douce", bpm=80, voix="boite", acc=_LAMENT, basse=[(0, 0), (1.5, 0), (2.5, 7), (3, 0)], arp=.7, perc="coeur", rev=3.0),
    "traque":     dict(pour="prédateur, poursuite, créature rapide ou violente", bpm=112, voix="console", acc=_FIXE, basse=[(k / 2, (0, 0, 12, 0, 1, 0, 12, 7)[k]) for k in range(8)], arp=1., perc="tambour", rev=1.2),
    "abysses":    dict(pour="eau, profondeur, trou, espace, obscurité immense", bpm=62, voix="sonar", acc=_FIXE, basse=[(0, 0), (2.5, 0)], arp=.25, perc="coeur", rev=5.0),
    "machine":    dict(pour="objet, robot, usine, ordinateur, mécanisme", bpm=100, voix="console", acc=_LAMENT, basse=[(0, 0), (.75, 0), (1.5, 12), (2, 0), (2.75, 0), (3.5, 7)], arp=1.1, perc="rouage", rev=1.4),
    "rituel":     dict(pour="dieu, culte, forêt, légende, chose très ancienne", bpm=72, voix="cloche", acc=_FIXE, basse=[(0, 0), (3, 7)], arp=.3, perc="tambour", rev=4.5),
    "melancolie": dict(pour="SCP touchant, triste, amical, solitude, souvenir", bpm=76, voix="boite", acc=_DOUX, basse=[(0, 0), (2, 7)], arp=.45, perc=None, rev=3.4),
}
# intensité de chaque piste selon l'arc de SOUND["music"]
ARC = {"curious": dict(voix=1., arp=1., basse=.8, nappe=.9, perc=.7), "dark": dict(voix=.75, arp=.7, basse=1.2, nappe=1.3, perc=1.4),
       "box": dict(voix=1.15, arp=.15, basse=.2, nappe=.5, perc=.1), "silence": dict(), "cut": dict()}


def _t(d):
    return np.arange(int(d * SR)) / SR


def _bord(t, a, r):
    return np.minimum(1, t / a) * np.minimum(1, (t[-1] - t) / r)


def _timbre(nom, f, d, rng):
    t = _t(d)
    if nom == "console":                                       # carré de vieille console, léger vibrato
        w = 2 * np.pi * f * (t + .0006 * np.sin(2 * np.pi * 5.5 * t) / 5.5)
        x = sum(np.sin(np.pi * n * .25) * 2 / (n * np.pi) * np.cos(n * w) for n in range(1, 12) if f * n < 8000)
        return .8 * x * np.exp(-t * 2.4) * _bord(t, .004, .05)
    f = f * (1 + rng.normal(0, .0012))
    part = {"boite": ((1, 1, 2.2), (2.003, .35, 4), (4.07, .22, 9), (6.6, .08, 18)),
            "cloche": ((.5, .5, .9), (1, 1, 1.2), (1.19, .4, 1.6), (2.0, .35, 2.2), (2.74, .25, 3.5), (5.4, .1, 8)),
            "sonar": ((1, 1, 1.5), (1.004, .5, 1.3), (2, .12, 5))}[nom]
    w = t + .0018 * np.sin(2 * np.pi * .7 * t) / (2 * np.pi * .7)          # vieille bande : la hauteur flotte un peu
    return sum(a * np.sin(2 * np.pi * f * r * w) * np.exp(-t * k) for r, a, k in part) * _bord(t, .003, .1)


def motif_auto(acc, graine):
    """Mélodie de secours, stable pour un épisode donné : notes de l'accord sur les temps forts, broderies d'un demi-ton."""
    rng = np.random.default_rng(graine)
    out = []
    for m, (_, ch) in enumerate(acc):
        for b in [(0, 1, 2, 3), (0, 1.5, 2), (0, 2, 3), (0, 1, 1.5, 2)][rng.integers(4)]:
            n = ch[rng.integers(3)] + 12 * int(rng.random() < .75)
            out.append((m * 4 + b, n + (1 if b % 1 and rng.random() < .5 else 0)))
    return out


def composer(theme, total, sections, root=0, graine=28):
    """Musique stéréo (2, n) de la durée de l'épisode. sections = [(début en s, style de l'arc), ...]."""
    theme = theme or {}
    nom = theme.get("univers", "berceuse")
    if nom not in UNIVERS:
        raise ValueError(f"univers inconnu : {nom} (choix : {', '.join(UNIVERS)})")
    u = UNIVERS[nom]
    motif = theme.get("motif") or motif_auto(u["acc"], graine)
    if any(not (0 <= b < 32 and 55 <= m <= 90) for b, m in motif):
        raise ValueError("motif : temps de 0 à 32 et notes MIDI de 55 à 90")
    bt = 60 / float(theme.get("bpm", u["bpm"]))
    rng, N = np.random.default_rng(graine), int(total * SR)
    bus = {k: np.zeros((2, N)) for k in ("voix", "arp", "basse", "nappe", "perc")}

    def hz(m):
        return 440 * 2 ** ((m + root - 69) / 12)

    def pose(piste, x, t, g, pan=0.):
        i = max(0, int(t * SR))
        x = x[:max(0, N - i)]
        for c, s in ((0, -1), (1, 1)):
            bus[piste][c][i:i + len(x)] += x * g * np.sqrt((1 + s * pan) / 2)

    for bar in range(int(total / (4 * bt)) + 1):
        t0, (fond, ch) = bar * 4 * bt, u["acc"][bar % 8]
        tour = bar // 8
        for b, m in motif:                                      # la mélodie revient, avec des trous et un écho à l'octave au 2e tour
            if int(b // 4) == bar % 8 and not (tour and rng.random() < .12):
                pose("voix", _timbre(u["voix"], hz(m), 2.8, rng), t0 + (b % 4) * bt + abs(rng.normal(0, .006)), .30 * rng.uniform(.82, 1), rng.uniform(-.35, .35))
                if tour % 2 and rng.random() < .5:
                    pose("voix", _timbre(u["voix"], hz(m + 12), 1.6, rng), t0 + (b % 4 + .5) * bt, .07, rng.uniform(-.7, .7))
        d = 4 * bt + 1.2
        t = _t(d)
        for m in ch:
            f = hz(m - 12 * (bar % 16 < 8))
            x = sum(np.sin(2 * np.pi * f * c * t + p) + .3 * np.sin(4 * np.pi * f * c * t + p) for c, p in ((1, 0), (1.004, 1), (.996, 2))) / 3
            pose("nappe", x * _bord(t, 1.1, 1.1), t0, .065, rng.uniform(-.6, .6))
        if bar >= 2:
            for b, iv in u["basse"]:
                t = _t(bt * .9)
                f = hz(fond + iv)
                x = sum((-1) ** ((n - 1) // 2) * np.sin(2 * np.pi * f * n * t) / n ** 2 for n in (1, 3, 5, 7))
                pose("basse", x * _bord(t, .015, .12) * np.exp(-t * 1.2), t0 + b * bt, .20)
        if bar >= 4:
            for k in range(8):
                if (bar + k) % 7 == 3:
                    continue
                m = (ch + (ch[1] + 12,))[(0, 2, 1, 3, 2, 1, 0, 2)[k]] + 12
                pose("arp", _timbre("console", hz(m), bt * .45, rng) * .9, t0 + k * bt / 2, .11 * u["arp"], (-.5, .5)[k % 2])
        if u["perc"] == "coeur":
            t = _t(.3)
            x = np.sin(2 * np.pi * (52 * t + 1.5 * (1 - np.exp(-t * 30)))) * np.exp(-t * 16) + .15 * np.sin(2 * np.pi * 150 * t) * np.exp(-t * 40)
            pose("perc", x, t0, .5); pose("perc", x, t0 + .26, .33)
        elif u["perc"] == "tambour":
            t = _t(.6)
            x = np.sin(2 * np.pi * (70 * t + 2.2 * (1 - np.exp(-t * 25)))) * np.exp(-t * 9) + .25 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26)
            for b, g in ((0, .5), (2.5, .28), (3, .4)):
                pose("perc", x, t0 + b * bt, g, .15 if b else 0)
        elif u["perc"] == "rouage":
            for k in range(8):
                t = _t(.07)
                x = (np.sin(2 * np.pi * (1900 if k % 2 else 1400) * t) + .5 * np.sin(2 * np.pi * 3170 * t)) * np.exp(-t * 90)
                pose("perc", x, t0 + k * bt / 2, .10 if k % 4 else .16, (-.4, .4)[k % 2])
            t = _t(.25)
            pose("perc", np.sin(2 * np.pi * (60 * t + 1.2 * (1 - np.exp(-t * 40)))) * np.exp(-t * 18), t0, .4)

    # l'arc de l'épisode règle le volume de chaque piste, avec des passages doux
    sections = sorted(sections) or [(0, "curious")]
    if sections[0][0] > 0:
        sections = [(0, "curious")] + sections
    mix = np.zeros((2, N))
    lisse = np.hanning(int(.5 * SR)); lisse /= lisse.sum()
    n = int(u["rev"] * SR)
    porte = np.ones(N)                                          # silence : vraie coupure, sans queue de réverbération
    for i, (a, st) in enumerate(sections):
        b = sections[i + 1][0] if i + 1 < len(sections) else total
        if st in ("silence", "cut"):
            porte[int(a * SR):int(b * SR)] = 0 if st == "cut" else .06
        if st == "cut":
            porte[int(a * SR):] = 0
    court = np.hanning(int(.16 * SR)); court /= court.sum()
    porte = np.clip(fftconvolve(np.pad(porte, len(court), mode="edge"), court, "same")[len(court):-len(court)], 0, 1)
    for k, x in bus.items():
        g = np.zeros(N)
        for i, (a, st) in enumerate(sections):
            b = sections[i + 1][0] if i + 1 < len(sections) else total
            g[int(a * SR):int(b * SR)] = ARC.get(st, ARC["curious"]).get(k, 0)
        x = x * fftconvolve(np.pad(g, len(lisse), mode="edge"), lisse, "same")[len(lisse):-len(lisse)]
        if k in ("voix", "arp", "nappe"):
            for c in range(2):
                ir = sosfilt(butter(2, [250, 4200], "band", fs=SR, output="sos"), rng.normal(0, 1, n) * np.exp(-np.arange(n) / n * 5))
                x[c] = x[c] + .5 * fftconvolve(x[c], ir / np.sqrt((ir ** 2).sum()))[:N]
        mix += x
    fr = np.fft.rfftfreq(N, 1 / SR)                             # craquements de vieille bande
    cr = np.zeros(N); cr[rng.integers(0, N, int(total * 5))] = rng.normal(0, 1, int(total * 5))
    cr = np.fft.irfft(np.fft.rfft(cr) * np.exp(-((fr - 2600) / 1500) ** 2), N)
    mix = (mix + cr / np.abs(cr).max() * .02) * porte
    mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.35)
    return mix * .89 / (np.abs(mix).max() + 1e-9)


def sous_la_voix(mixe, voix, musique, ecart=13.):
    """Ajoute la musique (2, n) au mixage mono : `ecart` dB sous l'ensemble, encore plus bas pendant que le narrateur parle."""
    n = len(mixe)
    voix = np.pad(voix, (0, max(0, n - len(voix))))[:n]
    musique = np.pad(musique, ((0, 0), (0, max(0, n - musique.shape[1]))))[:, :n]
    env = sosfilt(butter(1, 5, fs=SR, output="sos"), np.abs(voix))
    env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1) if np.abs(voix).max() > 1e-4 else np.zeros(n)
    musique = musique * (1 - .45 * env)

    def fort(x):                                                # niveau des passages audibles (blocs de 0,4 s)
        b = x[..., :x.shape[-1] // 19200 * 19200].reshape(-1, 19200)
        p = np.sort((b ** 2).mean(1))
        return np.sqrt(p[len(p) // 3:].mean() + 1e-12)
    out = mixe[None] + musique * fort(mixe) / fort(musique) * 10 ** (-ecart / 20)
    return out / max(1e-6, np.abs(out).max()) * .95


def ecrire(path, st):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(st.T, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    ecrire(sys.argv[2], composer({"univers": sys.argv[1]}, 60, [(0, "curious"), (24, "silence"), (27, "dark"), (45, "box"), (57, "cut")],
                                 int(sys.argv[3]) if len(sys.argv) > 3 else 0))
