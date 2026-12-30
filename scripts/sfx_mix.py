#!/usr/bin/env python3
"""Mix the SFX pack onto a rendered video and master the audio.

    python3 sfx_mix.py --in video.mp4 --out final.mp4 \
        --cue "0.8 pop-dry" --cue "1.4 whoosh-fast" --cue "2.6 impact-big"

    # with a music bed under the hits
    python3 sfx_mix.py --in video.mp4 --out final.mp4 --bed track.mp3 --bed-level 0.35 \
        --cue "0.8 pop-dry" --cue "3.0 impact-big"

Each --cue is "<seconds> <name> [volume]". Names are the files in sfx/ without the .mp3.
The picture is copied (no re-encode); only the audio is rebuilt as AAC.

Mastering is on by default: loudnorm to -14 LUFS integrated with a -1.5 dBTP ceiling (the feed
target), then a verification pass that prints the measured loudness and fails outside the window.
"""
import argparse
import os
import re
import subprocess
import sys

DEFAULT_LEVEL = 0.8
TARGET_LUFS = -14.0
CEIL_DBTP = -1.5


def measure(path):
    """Return (integrated LUFS, true peak dBFS) from ffmpeg's ebur128 meter."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
                        "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr
    i = re.findall(r"I:\s*(-?[0-9.]+)\s*LUFS", txt)
    p = re.findall(r"Peak:\s*(-?[0-9.]+)\s*dBFS", txt)
    return (float(i[-1]) if i else None, float(p[-1]) if p else None)


def main():
    ap = argparse.ArgumentParser(description="Mix SFX cues onto a video")
    ap.add_argument("--in", dest="inp", required=True, help="input video (or audio) file")
    ap.add_argument("--out", dest="out", required=True, help="output mp4")
    ap.add_argument("--sfx-dir", default="./sfx", help="folder holding the mp3s (default ./sfx)")
    ap.add_argument("--cue", action="append", default=[], help='e.g. "0.8 pop-dry" or "0.8 pop-dry 0.6"')
    ap.add_argument("--bed", default=None, help="music bed file")
    ap.add_argument("--bed-level", type=float, default=0.35)
    ap.add_argument("--duck-with", default=None,
                    help="duck the bed under this file (the voice track) — sidechain compression")
    ap.add_argument("--cues", default=None, help="JSON file: [[seconds, name, volume?], ...]")
    ap.add_argument("--loudness", type=float, default=TARGET_LUFS, help="integrated target (default -14)")
    ap.add_argument("--no-loudness", action="store_true", help="skip the loudnorm pass")
    ap.add_argument("--dry-run", action="store_true", help="print the ffmpeg command only")
    a = ap.parse_args()

    cues = []
    for c in a.cue:
        parts = c.split()
        if len(parts) < 2:
            sys.exit(f'bad cue "{c}" — expected "<seconds> <name> [volume]"')
        cues.append((float(parts[0]), parts[1], float(parts[2]) if len(parts) > 2 else DEFAULT_LEVEL))
    if a.cues:
        import json
        for row in json.load(open(a.cues)):
            cues.append((float(row[0]), row[1], float(row[2]) if len(row) > 2 else DEFAULT_LEVEL))
    if not cues and not a.bed:
        sys.exit("nothing to mix — pass --cue and/or --bed")

    inputs = ["-i", a.inp]
    filters = []
    labels = []
    idx = 1

    if a.bed:
        inputs += ["-i", a.bed]
        bed_label = "[bed]"
        if a.duck_with:
            inputs += ["-i", a.duck_with]
            sc = idx + 1
            filters.append(f"[{idx}:a]volume={a.bed_level}[bedraw]")
            filters.append(
                f"[bedraw][{sc}:a]sidechaincompress=threshold=0.05:ratio=8:attack=5:release=250[bed]")
            idx += 2
        else:
            filters.append(f"[{idx}:a]volume={a.bed_level}[bed]")
            idx += 1
        labels.append(bed_label)

    for i, (at, name, vol) in enumerate(sorted(cues, key=lambda x: x[0])):
        path = os.path.join(a.sfx_dir, name if name.endswith(".mp3") else name + ".mp3")
        if not os.path.exists(path):
            sys.exit(f"missing sound: {path}  (run sfx_fetch.py first)")
        inputs += ["-i", path]
        ms = int(round(at * 1000))
        filters.append(f"[{idx}:a]adelay={ms}|{ms},volume={vol}[c{i}]")
        labels.append(f"[c{i}]")
        idx += 1

    if len(labels) > 1:
        mix = "".join(labels) + f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0[mix]"
    else:
        mix = labels[0] + "anull[mix]"
    filters.append(mix)

    if a.no_loudness:
        filters.append("[mix]anull[out]")
    else:
        filters.append(f"[mix]loudnorm=I={a.loudness}:TP={CEIL_DBTP}:LRA=7[out]")

    cmd = ["ffmpeg", "-y"]
    cmd += inputs
    cmd += ["-filter_complex", ";".join(filters)]
    cmd += ["-map", "0:v:0", "-map", "[out]"] if not a.inp.endswith((".wav", ".mp3")) else ["-map", "[out]"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out]

    if a.dry_run:
        print(" ".join(f'"{c}"' if " " in c else c for c in cmd))
        return
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(f"ffmpeg failed ({r.returncode})")
    print(f"wrote {a.out}")

    if not a.no_loudness:
        lufs, peak = measure(a.out)
        # one-pass loudnorm lands within ~2 LUFS — trim the last bit with a linear gain
        if lufs is not None and abs(lufs - a.loudness) > 0.8:
            delta = a.loudness - lufs
            tmp = a.out + ".tmp.mp4"
            r2 = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.out, "-c:v", "copy",
                                 "-af", f"volume={delta:.2f}dB", "-c:a", "aac", "-b:a", "192k", tmp])
            if r2.returncode == 0:
                os.replace(tmp, a.out)
                lufs, peak = measure(a.out)
        if lufs is not None:
            pk = f"{peak:.1f} dBFS" if peak is not None else "peak n/a"
            print(f"measured: {lufs:.1f} LUFS · {pk} (target {a.loudness:.0f} LUFS, ceiling {CEIL_DBTP} dBTP)")
            if peak is not None and peak > -0.5:
                print("warning: peak above -0.5 dBFS — lower the bed or the cue volumes")
            if abs(lufs - a.loudness) > 1.5:
                sys.exit(f"loudness {lufs:.1f} LUFS is off target {a.loudness:.0f} — check the mix")


if __name__ == "__main__":
    main()
