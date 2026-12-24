"""Fabrique chaque épisode Dr Pixel (drpixel/episodes/epNNN.py avec NARRATION) qui n'a pas encore de release.

Lien public : https://github.com/<owner>/<repo>/releases/download/dp-NNN[-rX]/<fichier>.mp4
"""
import glob, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import build, load_episode  # noqa: E402

only = os.environ.get("EPISODE", "").strip()
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episodes", "ep*.py"))):
    num = re.sub(r"\D", "", os.path.basename(f))
    if only and only != num:
        continue
    ep = load_episode(f)
    if not hasattr(ep, "NARRATION"):
        print("pas de narration, ignoré :", f); continue
    tag = f"dp-{num}" + (f"-r{ep.META['rev']}" if ep.META.get("rev") else "")
    exists = subprocess.run(["gh", "release", "view", tag], capture_output=True).returncode == 0
    if exists and not os.environ.get("FORCE"):
        print("déjà rendu :", tag); continue
    out = f"out/{tag}"
    video = build(f, out)
    if exists:
        subprocess.run(["gh", "release", "delete", tag, "--yes", "--cleanup-tag"], check=True)
    previews = sorted(glob.glob(os.path.join(out, "apercu_*.jpg"))) + glob.glob(os.path.join(out, "plan.json"))
    subprocess.run(["gh", "release", "create", tag, video, *previews, "--title", ep.META["title"],
                    "--notes-file", os.path.join(out, "caption.txt")], check=True)
    print("publié :", tag)
