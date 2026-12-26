"""Fabrique un épisode Dr Pixel : images pixel art + voix Gemini « Charon » calée scène par scène.

Usage : python3 drpixel/build.py drpixel/episodes/ep003.py out/dp-003
Sans GEMINI_API_KEY (ou avec DRY_RUN=1) : voix remplacée par du silence de durée estimée (test local).

Refaire seulement l'IMAGE d'un épisode déjà publié, sans toucher à sa bande-son : META["reprise"] = "dp-027-r2" (la version dont
on garde le son) et episodes/ep027.plan.json (son minutage : le plan.json publié avec cette version). Voir refaire_image().
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")            # chaque scène a son propre processus : pas de fils en trop
import difflib, importlib.util, json, re, subprocess, sys, unicodedata, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "render"))
from lib import upscale, FPS, W, H, SCALE  # noqa: E402

SR = 48000
STYLE = ("Lis ce texte en français, comme le narrateur d'un dessin animé rétro en pixel art : voix d'homme grave, "
         "chaleureuse et posée, avec une pointe d'humour et de mystère, proche du micro. Débit fluide et naturel, "
         "phrases enchaînées sans pauses inutiles, intonation vivante qui accompagne l'histoire. "
         "Prononce « SCP » en lettres : èss-cé-pé.\n\n")
TTS_MODEL = "gemini-3.1-flash-tts-preview"      # voix officielle : imposée, sinon le rendu échoue (demande du propriétaire, 26/12/2026)
VOICE_FX = "highpass=f=60,acompressor=threshold=-22dB:ratio=2:attack=8:release=120"


def run(cmd):
    subprocess.run(cmd, check=True)


def load_episode(path):
    spec = importlib.util.spec_from_file_location("episode", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def read_wav(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


def aligner(texts, words, vend):
    """Où commence chaque scène dans la voix : on compare le texte attendu aux mots reconnus (difflib), puis on se cale sur
    la vraie pause entre deux phrases. Rend ([0, début scène 2, ..., fin], instant de chaque lettre du texte) en secondes, ou
    None si le texte n'est pas reconnu."""
    attendu, reconnu = "".join(norm(t) for t in texts), "".join(w[2] for w in words)
    if not reconnu:
        return None
    blocs = [b for b in difflib.SequenceMatcher(None, attendu, reconnu, autojunk=False).get_matching_blocks() if b.size >= 3]
    if sum(b.size for b in blocs) < .55 * len(attendu):
        return None
    ax = [0] + [v for b in blocs for v in (b.a, b.a + b.size)] + [len(attendu)]
    bx = [0] + [v for b in blocs for v in (b.b, b.b + b.size)] + [len(reconnu)]
    fin = np.cumsum([len(w[2]) for w in words])                              # position de la fin de chaque mot
    bornes, pos = [0.0], 0
    for i, tx in enumerate(texts[:-1]):
        pos += len(norm(tx))
        cible = float(np.interp(pos, ax, bx))
        j = int(np.argmin(np.abs(fin - cible))) + 1                          # premier mot de la scène suivante
        j = min(max(j, 1), len(words) - 1)
        # une pause nette juste à côté vaut mieux qu'un mot mal reconnu
        j = max((q for q in (j - 1, j, j + 1) if 1 <= q < len(words)),
                key=lambda q: min(words[q][0] - words[q - 1][1], .6) * 3 - abs(fin[q - 1] - cible) * .22)
        bornes.append(max(bornes[-1] + .5, (words[j - 1][1] + words[j][0]) / 2))
    # instant de chaque lettre attendue : lettre reconnue correspondante, puis place dans le mot
    debut = fin - np.array([len(w[2]) for w in words])
    qx = np.stack([debut, fin], 1).ravel().astype(float); qt = np.array([(w[0], w[1]) for w in words]).ravel()
    lettres = np.interp(np.interp(np.arange(len(attendu) + 1), ax, bx), qx, qt)
    return bornes + [vend], lettres


def reperes(texts, segs, lettres=None):
    """Pour chaque scène : son texte normalisé et l'instant (dans la voix) de chacune de ses lettres. Sert à fx.quand()."""
    out, pos = [], 0
    for tx, (a, b) in zip(texts, segs):
        n = norm(tx)
        t = np.linspace(a, b, len(n) + 1) if lettres is None else np.clip(np.maximum.accumulate(lettres[pos:pos + len(n) + 1]), a, b)
        out.append((n, t)); pos += len(n)
    return out


def narrate(ep, tmp):
    """Rend (voix @SR, [(début, fin)] de chaque scène dans cette voix, repères des mots de chaque scène)."""
    texts = [n.get("say", n["text"]) for n in ep.NARRATION]
    if os.environ.get("DRY_RUN") or not os.environ.get("GEMINI_API_KEY"):
        segs, t = [], 0.0
        for tx in texts:
            d = max(1.5, len(tx) / 15.5)
            segs.append((t, t + d)); t += d + 0.25
        return np.zeros(int(t * SR), np.float32), segs, reperes(texts, segs)
    from gemini_tts import synth
    gw = os.path.join(tmp, "gemini.wav"); nar = os.path.join(tmp, "nar.wav"); n16 = os.path.join(tmp, "nar16.wav")
    voix, style, modele = ep.META.get("voice", "Charon"), ep.META.get("style", STYLE), ep.META.get("tts_model", TTS_MODEL)
    if modele:                                    # modèle vocal imposé : jamais de repli sur une autre voix
        try:
            synth(" ".join(texts), voix, gw, style=style, retries=5, models=[modele])
        except RuntimeError as e:                 # texte entier refusé : deux moitiés, même modèle, même voix
            print("texte entier impossible, essai en deux parties :", e, flush=True)
            m, bouts = (len(texts) + 1) // 2, []
            for i, bloc in enumerate((texts[:m], texts[m:])):
                w = os.path.join(tmp, f"gemini_{i}.wav"); bouts.append(w)
                synth(" ".join(bloc), voix, w, style=style, retries=6, models=[modele])
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", bouts[0], "-i", bouts[1], "-filter_complex",
                 "[0:a]apad=pad_dur=0.35[a];[a][1:a]concat=n=2:v=0:a=1", gw])
    else:
        synth(" ".join(texts), voix, gw, style=style)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", gw, "-af", VOICE_FX, "-ar", str(SR), "-ac", "1", nar])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", nar, "-ar", "16000", "-ac", "1", n16])
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    s16, _ = wm.transcribe(read_wav(n16), language="fr", word_timestamps=True, vad_filter=False)
    words = [(w.start, w.end, norm(w.word)) for s in s16 for w in s.words if norm(w.word)]
    voice = read_wav(nar)
    vend = len(voice) / SR
    cale = aligner(texts, words, vend)
    if cale:
        b, lettres = cale
        print("minutage des scènes (texte reconnu) :", [round(float(x), 2) for x in b])
        segs = [(b[i], b[i + 1]) for i in range(len(texts))]
        for i, (a, z) in enumerate(segs):                                    # pour vérifier le calage dans le journal
            print(f"  voix, scène {i + 1} :", " ".join(f"{w[2]}@{w[0]:.1f}" for w in words if a <= (w[0] + w[1]) / 2 < z))
        return voice, segs, reperes(texts, segs, lettres)
    # scene boundaries: proportional position in the text, snapped to the longest nearby pause
    lens = [len(norm(t)) for t in texts]
    total_txt = sum(lens)
    wl = [len(w[2]) for w in words]
    cum = np.cumsum([0] + wl) / max(1, sum(wl))
    bounds = [0.0]
    acc = 0
    for i in range(len(texts) - 1):
        acc += lens[i]
        f = acc / total_txt
        k = int(np.searchsorted(cum, f))
        best, bestscore = None, -1e9
        for j in range(max(1, k - 3), min(len(words), k + 4)):
            gap = words[j][0] - words[j - 1][1]
            score = gap * 4 - abs(cum[j] - f) * 20
            if score > bestscore:
                best, bestscore = j, score
        j = best or min(max(1, k), len(words) - 1)
        bounds.append((words[j - 1][1] + words[j][0]) / 2)
    bounds.append(vend)
    print("minutage des scènes :", [round(b, 2) for b in bounds])
    segs = [(bounds[i], bounds[i + 1]) for i in range(len(texts))]
    return voice, segs, reperes(texts, segs)


def build(ep_path, outdir):
    ep = load_episode(ep_path)
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, "tmp"); os.makedirs(tmp, exist_ok=True)
    if ep.META.get("reprise"):
        return refaire_image(ep, ep_path, outdir, tmp)
    scenes = [S() for S in ep.SCENES]
    assert len(scenes) == len(ep.NARRATION), "une narration par scène"
    voice, segs, mots = narrate(ep, tmp)
    # scene lengths follow the voice, never shorter than the animation needs
    starts, cur, plan = [], 0.0, []
    for i, (sc, (a, b)) in enumerate(zip(scenes, segs)):
        lead = 0.8 if i == 0 else 0.35
        tail = 1.6 if i == len(scenes) - 1 else 0.3
        d = max(sc.dur, lead + (b - a) + tail + getattr(sc, "apres", 0.0))      # apres : silence gardé après la voix
        d = round(d * FPS) / FPS
        sc.dur = d
        plan.append((cur, lead, a, b))
        cur += d
    total = cur
    # audio track
    track = np.zeros(int(total * SR) + SR, np.float32)
    for (st, lead, a, b) in plan:
        seg = voice[int(a * SR):int(b * SR)]
        if len(seg):
            fade = min(len(seg), int(0.02 * SR))
            seg = seg.copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
            p = int((st + lead) * SR)
            track[p:p + len(seg)] += seg
    vwav = os.path.join(tmp, "voice.wav")
    write_wav(vwav, track[:int(total * SR)])
    if getattr(ep, "FORMAT", "") == "v3":
        voix = [{"texte": n, "t": [round(float(x) - a + lead, 3) for x in tl]} for (n, tl), (_, lead, a, _b) in zip(mots, plan)]
        return build_v3(ep, scenes, track[:int(total * SR)], total, outdir, tmp, voix)
    # video, one file per scene
    files = []
    for i, sc in enumerate(scenes):
        f = os.path.join(tmp, f"s{i}.mp4"); part = f + ".part.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{W * SCALE}x{H * SCALE}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                              "-preset", "veryfast", "-crf", "16", "-tune", "animation", "-pix_fmt", "yuv420p", "-an", part],
                             stdin=subprocess.PIPE)
        for k in range(int(round(sc.dur * FPS))):
            p.stdin.write(upscale(sc.frame(k / FPS)).tobytes())
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError(f"rendu scène {i} échoué")
        os.replace(part, f)
        files.append(f)
        print(f"scène {i + 1}/{len(scenes)} : {sc.dur:.2f} s")
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    silent = os.path.join(tmp, "video.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
    name = ep.META.get("file", "DrPixel.mp4")
    out = os.path.join(outdir, name)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", vwav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest",
         "-movflags", "+faststart", out])
    # 6 preview stills at scene midpoints
    t0 = 0.0
    for i, sc in enumerate(scenes):
        mid = t0 + sc.dur * 0.6
        if i < 6:
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{mid:.2f}", "-i", out, "-frames:v", "1",
                 "-vf", "scale=540:960", "-q:v", "3", os.path.join(outdir, f"apercu_{i + 1}.jpg")])
        t0 += sc.dur
    open(os.path.join(outdir, "caption.txt"), "w", encoding="utf-8").write(ep.META["caption"])
    json.dump({"total": total, "scenes": [s.dur for s in scenes]}, open(os.path.join(outdir, "timing.json"), "w"))
    print(f"vidéo : {out} ({total:.1f} s)")
    return out


def rendre_scene(ep_path, i, tmp):
    """Dessine et encode une seule scène (lancée dans son propre processus par build_v3) ; note ses bruitages."""
    import fx
    plan = json.load(open(os.path.join(tmp, "plan.json")))
    ep = load_episode(ep_path)
    scenes = {i: ep.SCENES[i]()}
    if i + 1 < len(plan["durs"]):
        scenes[i + 1] = ep.SCENES[i + 1]()
    for k, s in scenes.items():
        s.dur = plan["durs"][k]
    trans, surf = plan["trans"], plan["surf"]
    fx.reset()
    fx.VOIX[:] = plan["voix"]

    def frame(k, t):
        fx.set_now(k, t, surf[k] if k < len(surf) else "tile")
        return fx.compose(scenes[k].frame(t))

    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W * SCALE}x{H * SCALE}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-maxrate", "16M", "-bufsize", "32M", "-g", "60", "-tune", "animation", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                          "-video_track_timescale", "15360", "-an", os.path.join(tmp, f"v{i:02d}.mp4")], stdin=subprocess.PIPE)
    sc, suivante = scenes[i], None
    for k in range(int(round(sc.dur * FPS))):
        t = k / FPS
        fr = frame(i, t)
        if i + 1 in scenes:                               # fin de scène : transition vers la suivante
            typ, T = trans[i]
            half = T / 2 if typ in fx.TCOL else T
            if t > sc.dur - half:
                if typ not in fx.TCOL and suivante is None:
                    suivante = frame(i + 1, 0.0)
                fr = fx.transition(fr, suivante, typ, (t - (sc.dur - half)) / half)
        if i > 0:                                         # début de scène : on sort de la couleur
            typ, T = trans[i - 1]
            if typ in fx.TCOL and t < T / 2:
                fr = fx.transition(fr, None, typ, 1 - t / (T / 2))
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("encodage échoué")
    json.dump(sorted(set(fx.EVENTS), key=str), open(os.path.join(tmp, f"v{i:02d}.json"), "w"))


def filmer(ep, scenes, tmp, voix=()):
    """Dessine toutes les scènes (une par coeur) et les met bout à bout ; rend le chemin de la vidéo muette."""
    import fx
    fx.reset()
    trans = list(getattr(ep, "TRANSITIONS", []))
    trans += [("cross", 0.6)] * (len(scenes) - 1 - len(trans))
    fx.VOIX[:] = voix
    json.dump({"durs": [s.dur for s in scenes], "trans": trans, "surf": list(ep.SOUND.get("surface", [])), "voix": list(voix)}, open(os.path.join(tmp, "plan.json"), "w"))
    ici = os.path.abspath(__file__)

    def lancer(i):
        r = subprocess.run([sys.executable, ici, "--scene", os.path.abspath(ep.__file__), str(i), os.path.abspath(tmp)], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"rendu de la scène {i + 1} échoué :\n{r.stdout[-1500:]}\n{r.stderr[-4000:]}")
        print(f"scène {i + 1}/{len(scenes)} : {scenes[i].dur:.2f} s", flush=True)
    with ThreadPoolExecutor(max_workers=max(1, os.cpu_count() or 2)) as pool:         # une scène par coeur, les plus longues d'abord
        list(pool.map(lancer, sorted(range(len(scenes)), key=lambda i: -scenes[i].dur)))
    for i in range(len(scenes)):
        fx.EVENTS.extend(tuple(e) for e in json.load(open(os.path.join(tmp, f"v{i:02d}.json"))))
    lst = os.path.join(tmp, "liste.txt")
    open(lst, "w").write("".join(f"file 'v{i:02d}.mp4'\n" for i in range(len(scenes))))
    silent = os.path.join(tmp, "video.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
    return silent


def finir(ep, scenes, out, total, outdir, tmp, note):
    """Aperçus, légende, minutage : tout ce qui accompagne la vidéo dans la release."""
    import fx
    t0 = 0.0
    for i, sc in enumerate(scenes):
        if i < 6:
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t0 + sc.dur * 0.6:.2f}", "-i", out, "-frames:v", "1",
                 "-vf", "scale=540:960", "-q:v", "3", os.path.join(outdir, f"apercu_{i + 1}.jpg")])
        t0 += sc.dur
    open(os.path.join(outdir, "caption.txt"), "w", encoding="utf-8").write(ep.META["caption"])
    json.dump({"total": total, "scenes": [s.dur for s in scenes], "events": len(fx.EVENTS)},
              open(os.path.join(outdir, "timing.json"), "w"))
    os.replace(os.path.join(tmp, "plan.json"), os.path.join(outdir, "plan.json"))         # publié : permet de refaire l'image plus tard
    print(f"vidéo : {out} ({total:.1f} s, {note})")
    return out


def build_v3(ep, scenes, voice, total, outdir, tmp, voix=()):
    """Format « horreur rétro » : caméra HD, calque de textes, post-traitement, transitions, bande-son."""
    import fx, musique
    starts = list(np.cumsum([0.0] + [s.dur for s in scenes])[:-1])
    silent = filmer(ep, scenes, tmp, voix)
    # soundtrack: voice (levelled) + music, ambience and effects recorded while drawing
    rms = float(np.sqrt(np.mean(voice ** 2))) if len(voice) else 0.0
    if rms > 1e-5:
        voice = voice * (0.158 / rms)
    son = dict(ep.SOUND)
    son["music"] = [(s, t if isinstance(t, (int, float)) else fx.quand(*t, scene=s), st) for s, t, st in son.get("music", [])]
    # musique de fond : un thème accordé au SCP (SOUND["theme"], voir musique.py), qui suit l'arc de SOUND["music"]
    arc = [(starts[s] + t, st) for s, t, st in son["music"]]
    graine = int(re.sub(r"\D", "", ep.META.get("file", "28").split("-SCP")[0]) or 28)
    theme = musique.composer(son.get("theme"), total, arc, int(son.get("root", 0)), graine)
    son["music"] = [m for m in son["music"] if m[2] == "cut"]             # l'ancienne musique est remplacée, la coupe finale reste
    bed, dry = fx.soundtrack(son, starts, [s.dur for s in scenes], sorted(set(
        (a, b, c, d) for a, b, c, d in fx.EVENTS)), total)
    mixw = os.path.join(tmp, "mix.wav")
    musique.ecrire(mixw, musique.sous_la_voix(fx.mix_with_voice(voice, bed, dry), voice, theme))
    out = os.path.join(outdir, ep.META.get("file", "DrPixel.mp4"))
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", mixw, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest",
         "-movflags", "+faststart", out])
    return finir(ep, scenes, out, total, outdir, tmp, f"format v3, {len(fx.EVENTS)} bruitages")


def refaire_image(ep, ep_path, outdir, tmp):
    """Redessine un épisode déjà publié en gardant sa bande-son telle quelle (voix, bruitages, musique) et son minutage exact.
    META["reprise"] = version d'origine ; le plan.json de cette version est rangé à côté de l'épisode (epNNN.plan.json).
    REPRISE_SON = chemin d'une vidéo locale, pour ne pas télécharger celle d'origine."""
    plan = json.load(open(os.path.splitext(ep_path)[0] + ".plan.json"))
    scenes = [S() for S in ep.SCENES]
    assert len(scenes) == len(plan["durs"]), "le minutage gardé ne correspond pas aux scènes"
    for s, d in zip(scenes, plan["durs"]):
        s.dur = d
    name, total = ep.META.get("file", "DrPixel.mp4"), sum(plan["durs"])
    son = os.environ.get("REPRISE_SON")
    if not son:
        son = os.path.join(tmp, "origine.mp4")
        depot = os.environ.get("GITHUB_REPOSITORY", "alexandrebeaudin56530-ai/scp-pixel-tiktok")
        run(["curl", "-sSfL", "--retry", "4", "-o", son, f"https://github.com/{depot}/releases/download/{ep.META['reprise']}/{name}"])
    silent = filmer(ep, scenes, tmp, plan["voix"])
    out = os.path.join(outdir, name)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", son, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", out])
    return finir(ep, scenes, out, total, outdir, tmp, f"image refaite, bande-son de {ep.META['reprise']}")


if __name__ == "__main__":
    if sys.argv[1] == "--scene":
        rendre_scene(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else:
        build(sys.argv[1], sys.argv[2])
