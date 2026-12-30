#!/usr/bin/env python3
"""Batch the mechanical half of the pipeline for several scripts at once.

    python3 batch.py --scripts hook-a.txt hook-b.txt --out-dir shorts
    python3 batch.py --scripts *.txt --out-dir shorts --voice en-IN-PrabhatNeural --render

For every script it runs, in its own folder:
    tts.py      -> voice.mp3 + voice.json
    captions.py -> captions.json
    plan.py     -> plan.json + timeline.json + skeleton.html
    estimate.py -> printed render time
and, with --render, renders skeleton.html to a draft mp4.

What it does NOT do: design the shots. The skeleton is a timed shell — the AI (or you) fills the
sections. That is the part that needs judgement, so it stays per piece.
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd, quiet=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("  FAILED:", " ".join(cmd[:3]))
        print((r.stderr or r.stdout).strip()[:400])
        return False
    if not quiet:
        out = (r.stdout or "").strip().splitlines()
        if out:
            print("  " + out[-1])
    return True


def main():
    ap = argparse.ArgumentParser(description="Batch tts -> captions -> plan -> skeleton")
    ap.add_argument("--scripts", nargs="+", required=True, help="script text files (one line per beat)")
    ap.add_argument("--out-dir", default="shorts")
    ap.add_argument("--voice", default="en-IN-PrabhatNeural")
    ap.add_argument("--emotion", default="energetic")
    ap.add_argument("--keywords", default=os.path.join(HERE, "..", "assets", "keywords.json"))
    ap.add_argument("--style", default="hero", help="caption style (default hero)")
    ap.add_argument("--render", action="store_true", help="also render each skeleton to a draft mp4")
    a = ap.parse_args()

    ok = 0
    for script in a.scripts:
        name = os.path.splitext(os.path.basename(script))[0]
        d = os.path.join(a.out_dir, name)
        os.makedirs(d, exist_ok=True)
        print(f"\n== {name}  ->  {d}")
        v = os.path.join(d, "voice.mp3")
        vj = os.path.join(d, "voice.json")
        if not run([sys.executable, os.path.join(HERE, "tts.py"), script, "--out", v, "--json", vj,
                    "--voice", a.voice, "--emotion", a.emotion]):
            continue
        run([sys.executable, os.path.join(HERE, "captions.py"), "--voice", vj,
             "--out", os.path.join(d, "captions.json"), "--style", a.style])
        run([sys.executable, os.path.join(HERE, "plan.py"), "--voice", vj, "--keywords", a.keywords,
             "--out", os.path.join(d, "plan.json"), "--timeline", os.path.join(d, "timeline.json"),
             "--skeleton", os.path.join(d, "skeleton.html")])
        run([sys.executable, os.path.join(HERE, "estimate.py"), os.path.join(d, "skeleton.html")])
        if a.render:
            run(["node", os.path.join(HERE, "render.mjs"), os.path.join(d, "skeleton.html"),
                 "-o", os.path.join(d, "draft.mp4"), "--width", "540", "--height", "960",
                 "--fps", "15", "--quiet"])
        ok += 1

    print(f"\n{ok}/{len(a.scripts)} scripts batched into {a.out_dir}/")
    if not a.render:
        print("next: fill each skeleton.html with the design, then lint + render")


if __name__ == "__main__":
    main()
