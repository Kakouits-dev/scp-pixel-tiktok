"""Planche-contact d'une scène, avec le vrai rendu final, sans fabriquer toute la vidéo (quelques secondes) :

    python3 planche.py episodes/ep027.py 3                       scène 3, une image toutes les 0,8 s  -> /tmp/planche_3.png
    python3 planche.py episodes/ep027.py 3 0.5 1.6 4.2           scène 3, à ces instants précis
    python3 planche.py episodes/ep027.py 3 4.2 --grand           une seule image en 1080x1920

La voix est estimée d'après la longueur du texte, donc les plans calés sur des mots (fx.quand) tombent à peu près au bon moment."""
import os
import sys
os.environ["DRY_RUN"] = "1"
import numpy as np
from PIL import Image
import build
import fx


def preparer(ep):
    """Remplit fx.VOIX avec des instants estimés ; rend la durée de chaque scène."""
    texts = [n.get("say", n["text"]) for n in ep.NARRATION]
    fx.VOIX[:] = []; durs = []
    for i, tx in enumerate(texts):
        lead, d = (.8 if i == 0 else .35), max(1.5, len(tx) / 13.8)
        n = build.norm(tx)
        fx.VOIX.append({"texte": n, "t": [round(float(x), 3) for x in np.linspace(lead, lead + d, len(n) + 1)]})
        S = ep.SCENES[i]
        durs.append(max(S.dur, lead + d + (1.6 if i == len(texts) - 1 else .3) + getattr(S, "apres", 0.0)))
    return durs


def image(ep, scene, i, t):
    for q in (max(0.0, t - 1.4), max(0.0, t - .7), t):                 # les textes ont le temps de se taper
        fx.set_now(i, q)
        r = scene.frame(q)
    return Image.fromarray(np.clip(fx.compose(r), 0, 255).astype(np.uint8))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ep, i = build.load_episode(args[0]), int(args[1]) - 1
    durs = preparer(ep)
    fx.reset()
    scene = ep.SCENES[i](); scene.dur = durs[i]
    ts = [float(a) for a in args[2:]] or [round(.4 + .8 * k, 2) for k in range(int((durs[i] - .4) / .8) + 1)]
    out = f"/tmp/planche_{i + 1}.png"
    if "--grand" in sys.argv:
        image(ep, scene, i, ts[0]).save(out)
    else:
        w, cols = 300, min(6, len(ts))
        o = Image.new("RGB", (w * cols, w * 16 // 9 * ((len(ts) + cols - 1) // cols)))
        for k, t in enumerate(ts):
            o.paste(image(ep, scene, i, t).resize((w, w * 16 // 9), Image.LANCZOS), (k % cols * w, k // cols * (w * 16 // 9)))
        o.save(out)
    print(f"{out} : scène {i + 1} ({durs[i]:.1f} s estimées), instants", ts)
