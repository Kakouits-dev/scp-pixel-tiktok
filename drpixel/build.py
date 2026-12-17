"""Fabrique un épisode Dr Pixel : images pixel art + voix Gemini « Charon » calée scène par scène.

Usage : python3 drpixel/build.py drpixel/episodes/ep003.py out/dp-003
Sans GEMINI_API_KEY (ou avec DRY_RUN=1) : voix remplacée par du silence de durée estimée (test local).
"""
import importlib.util, json, os, re, subprocess, sys, unicodedata, wave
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


def narrate(ep, tmp):
    """Returns (voice samples @SR, list of (start,end) per scene in seconds of that audio)."""
    texts = [n.get("say", n["text"]) for n in ep.NARRATION]
    if os.environ.get("DRY_RUN") or not os.environ.get("GEMINI_API_KEY"):
        segs, t = [], 0.0
        for tx in texts:
            d = max(1.5, len(tx) / 15.5)
            segs.append((t, t + d)); t += d + 0.25
        return np.zeros(int(t * SR), np.float32), segs
    from gemini_tts import synth
    gw = os.path.join(tmp, "gemini.wav"); nar = os.path.join(tmp, "nar.wav"); n16 = os.path.join(tmp, "nar16.wav")
    synth(" ".join(texts), ep.META.get("voice", "Charon"), gw, style=ep.META.get("style", STYLE))
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", gw, "-af", VOICE_FX, "-ar", str(SR), "-ac", "1", nar])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", nar, "-ar", "16000", "-ac", "1", n16])
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    s16, _ = wm.transcribe(read_wav(n16), language="fr", word_timestamps=True, vad_filter=False)
    words = [(w.start, w.end, norm(w.word)) for s in s16 for w in s.words if norm(w.word)]
    voice = read_wav(nar)
    vend = len(voice) / SR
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
    return voice, [(bounds[i], bounds[i + 1]) for i in range(len(texts))]


def build(ep_path, outdir):
    ep = load_episode(ep_path)
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, "tmp"); os.makedirs(tmp, exist_ok=True)
    scenes = [S() for S in ep.SCENES]
    assert len(scenes) == len(ep.NARRATION), "une narration par scène"
    voice, segs = narrate(ep, tmp)
    # scene lengths follow the voice, never shorter than the animation needs
    starts, cur, plan = [], 0.0, []
    for i, (sc, (a, b)) in enumerate(zip(scenes, segs)):
        lead = 0.8 if i == 0 else 0.35
        tail = 1.6 if i == len(scenes) - 1 else 0.3
        d = max(sc.dur, lead + (b - a) + tail)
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
        return build_v3(ep, scenes, track[:int(total * SR)], total, outdir, tmp)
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


def build_v3(ep, scenes, voice, total, outdir, tmp):
    """Format « horreur rétro » : caméra HD, calque de textes, post-traitement, transitions, bande-son."""
    import fx
    fx.reset()
    surf = ep.SOUND.get("surface", [])
    trans = list(getattr(ep, "TRANSITIONS", []))
    trans += [("cross", 0.6)] * (len(scenes) - 1 - len(trans))
    starts = list(np.cumsum([0.0] + [s.dur for s in scenes])[:-1])

    def frame(i, t):
        fx.set_now(i, t, surf[i] if i < len(surf) else "tile")
        return fx.compose(scenes[i].frame(t))

    silent = os.path.join(tmp, "video.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W * SCALE}x{H * SCALE}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-preset", "veryfast", "-crf", "17", "-tune", "animation", "-pix_fmt", "yuv420p", "-an", silent],
                         stdin=subprocess.PIPE)
    first = {}
    for i, sc in enumerate(scenes):
        for k in range(int(round(sc.dur * FPS))):
            t = k / FPS
            fr = frame(i, t)
            if i < len(scenes) - 1:                       # end of the scene: transition to the next one
                typ, T = trans[i]
                half = T / 2 if typ in fx.TCOL else T
                if t > sc.dur - half:
                    if typ not in fx.TCOL and i + 1 not in first:
                        first[i + 1] = frame(i + 1, 0.0)
                    fr = fx.transition(fr, first.get(i + 1), typ, (t - (sc.dur - half)) / half)
            if i > 0:                                     # start of the scene: fade in from the colour
                typ, T = trans[i - 1]
                if typ in fx.TCOL and t < T / 2:
                    fr = fx.transition(fr, None, typ, 1 - t / (T / 2))
            p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
        print(f"scène {i + 1}/{len(scenes)} : {sc.dur:.2f} s")
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("rendu vidéo échoué")
    # soundtrack: voice (levelled) + music, ambience and effects recorded while drawing
    rms = float(np.sqrt(np.mean(voice ** 2))) if len(voice) else 0.0
    if rms > 1e-5:
        voice = voice * (0.158 / rms)
    bed, dry = fx.soundtrack(ep.SOUND, starts, [s.dur for s in scenes], sorted(set(
        (a, b, c, d) for a, b, c, d in fx.EVENTS)), total)
    mixw = os.path.join(tmp, "mix.wav")
    write_wav(mixw, fx.mix_with_voice(voice, bed, dry))
    name = ep.META.get("file", "DrPixel.mp4")
    out = os.path.join(outdir, name)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", mixw, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest",
         "-movflags", "+faststart", out])
    t0 = 0.0
    for i, sc in enumerate(scenes):
        if i < 6:
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t0 + sc.dur * 0.6:.2f}", "-i", out, "-frames:v", "1",
                 "-vf", "scale=540:960", "-q:v", "3", os.path.join(outdir, f"apercu_{i + 1}.jpg")])
        t0 += sc.dur
    open(os.path.join(outdir, "caption.txt"), "w", encoding="utf-8").write(ep.META["caption"])
    json.dump({"total": total, "scenes": [s.dur for s in scenes], "events": len(fx.EVENTS)},
              open(os.path.join(outdir, "timing.json"), "w"))
    print(f"vidéo : {out} ({total:.1f} s, format v3, {len(fx.EVENTS)} bruitages)")
    return out


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
