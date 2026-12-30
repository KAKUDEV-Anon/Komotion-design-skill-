#!/usr/bin/env python3
"""Analyse a reference video into a profile the design pass can use.

    python3 analyse_ref.py --in ref.mp4 --out ref_profile.json [--transcript]

It measures the reference, it does not copy it:
  * cuts        — ffmpeg scene detection
  * shot lengths, average, pacing verdict
  * per-shot brightness, dominant accent colour and motion energy (how much moves)
  * transcript  — optional (needs faster-whisper / whisper); gives the spoken words,
                  words-per-second and a 3-line excerpt
  * notes       — the concrete things to match

Output JSON:
  {"duration": 31.2, "cuts": [...], "shots": [{"start","end","dur","brightness","hue","motion"}],
   "avg_shot": 1.1, "pacing": "fast", "brightness": 0.12, "palette_hint": "dark + yellow",
   "transcript": "...", "words_per_sec": 2.4, "notes": [...]}
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops


def duration(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.?\d*)", r.stderr)
    if not m:
        return 0.0
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def cuts(path, threshold):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-filter:v",
         f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"],
        capture_output=True, text=True)
    return sorted({round(float(t), 3) for t in re.findall(r"pts_time:([0-9.]+)", r.stderr)})


def frame(path, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path,
                    "-frames:v", "1", "-q:v", "3", out], check=True)
    return Image.open(out).convert("RGB")


def summarise(img):
    """Return (brightness 0..1, dominant hue word)."""
    small = img.resize((64, 64))
    px = list(small.getdata())
    lum = sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px) / len(px) / 255
    sat = [(r, g, b) for r, g, b in px if max(r, g, b) - min(r, g, b) > 40]
    if not sat:
        return lum, "mono"
    r = sum(p[0] for p in sat) / len(sat)
    g = sum(p[1] for p in sat) / len(sat)
    b = sum(p[2] for p in sat) / len(sat)
    if max(r, g, b) < 70:
        return lum, "muted"
    if r >= g and r >= b:
        return lum, "red-orange" if g > b + 30 else "pink-red"
    if g >= r and g >= b:
        return lum, "yellow" if r > b + 30 else "green"
    return lum, "cyan" if g > r else "blue-violet"


def motion(a, b):
    """0..1 — how much changed between two frames of the same shot."""
    d = ImageChops.difference(a.resize((64, 64)).convert("L"), b.resize((64, 64)).convert("L"))
    px = list(d.getdata())
    return round(sum(px) / len(px) / 255, 3)


def transcript(path, model="base"):
    """Optional. Returns (text, words) or (None, 0) when no whisper is installed."""
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except Exception:
        return None, 0
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(path)
    text = " ".join(s.text.strip() for s in segs).strip()
    return text or None, len(text.split())


def main():
    ap = argparse.ArgumentParser(description="Analyse a reference video into a profile")
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", default="ref_profile.json")
    ap.add_argument("--scene", type=float, default=0.3, help="scene-change threshold (default 0.3)")
    ap.add_argument("--max-shots", type=int, default=40)
    ap.add_argument("--transcript", action="store_true", help="also transcribe (needs faster-whisper)")
    ap.add_argument("--model", default="base", help="whisper model size (default base)")
    a = ap.parse_args()

    dur = duration(a.inp)
    if dur <= 0:
        sys.exit(f"could not read duration of {a.inp}")

    c = [x for x in cuts(a.inp, a.scene) if 0.05 < x < dur - 0.05]
    edges = [0.0] + c + [round(dur, 3)]
    shots = [{"start": edges[i], "end": edges[i + 1], "dur": round(edges[i + 1] - edges[i], 3)}
             for i in range(len(edges) - 1)]
    avg = round(sum(s["dur"] for s in shots) / len(shots), 2) if shots else dur

    brightness, hues, motions = [], {}, []
    with tempfile.TemporaryDirectory() as td:
        for i, s in enumerate(shots[: a.max_shots]):
            f1 = frame(a.inp, s["start"] + s["dur"] * 0.25, os.path.join(td, f"a{i}.jpg"))
            f2 = frame(a.inp, s["start"] + s["dur"] * 0.75, os.path.join(td, f"b{i}.jpg"))
            b, h = summarise(f1)
            s["brightness"], s["hue"] = round(b, 2), h
            s["motion"] = motion(f1, f2)
            brightness.append(b)
            motions.append(s["motion"])
            hues[h] = hues.get(h, 0) + 1

    mean_b = round(sum(brightness) / len(brightness), 2) if brightness else 0.0
    mean_m = round(sum(motions) / len(motions), 2) if motions else 0.0
    hue = max(hues, key=hues.get) if hues else "mono"
    pacing = "fast" if avg < 1.2 else ("medium" if avg < 2.5 else "slow")

    text, words = (None, 0)
    if a.transcript:
        text, words = transcript(a.inp, a.model)

    wps = round(words / dur, 2) if words else None
    notes = [
        f"{len(shots)} shots in {dur:.1f} s — cut every {avg} s",
        f"pacing: {pacing}",
        f"background: {'dark' if mean_b < 0.35 else 'light'} (mean brightness {mean_b})",
        f"dominant accent: {hue}",
        f"motion energy: {mean_m} ({'static frames' if mean_m < 0.05 else 'busy frames'})",
    ]
    if wps:
        notes.append(f"speech: {words} words, {wps} words/s — match this delivery rate")
    notes.append("match the cut rate, contrast and energy, not the content")

    profile = {"duration": round(dur, 2), "cuts": c, "shots": shots, "avg_shot": avg,
               "pacing": pacing, "brightness": mean_b, "motion_energy": mean_m,
               "palette_hint": ("dark + " if mean_b < 0.35 else "light + ") + hue,
               "transcript": text, "words_per_sec": wps, "notes": notes}
    with open(a.out, "w") as f:
        json.dump(profile, f, indent=1)
    print("\n".join(notes))
    if a.transcript and not text:
        print("transcript: skipped — pip install faster-whisper to enable")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
