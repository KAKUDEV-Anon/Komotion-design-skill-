#!/usr/bin/env python3
"""Estimate the render time of a composition before you render it.

    python3 estimate.py composition.html

Reads data-width / data-height / data-fps / data-duration from #stage and applies the measured
throughput of this pipeline (about 0.10 s per frame at 1080x1920 on the sandbox CPU, scaling with
pixel count). Use it at the start of the design pass to say "this will take ~40 s" instead of
guessing.
"""
import argparse
import re
import sys

BASE_PIXELS = 1080 * 1920
BASE_SECONDS_PER_FRAME = 0.10


def attr(src, name, default):
    m = re.search(rf'data-{name}="([0-9.]+)"', src)
    return float(m.group(1)) if m else default


def main():
    ap = argparse.ArgumentParser(description="Estimate render time from the composition")
    ap.add_argument("composition")
    a = ap.parse_args()

    src = open(a.composition).read()
    w, h = attr(src, "width", 1080), attr(src, "height", 1920)
    fps, dur = attr(src, "fps", 30), attr(src, "duration", 8)
    frames = int(round(fps * dur))
    scale = (w * h) / BASE_PIXELS
    secs = frames * BASE_SECONDS_PER_FRAME * scale

    print(f"{int(w)}x{int(h)} · {int(fps)} fps · {dur:g} s · {frames} frames")
    print(f"render ≈ {secs:.0f} s ({secs / 60:.1f} min)")
    print(f"with QA (stills + contact sheet + lint) ≈ {secs * 1.6:.0f} s")
    if dur > 60:
        print("long form — render chapter by chapter (60–90 s each) and concat")


if __name__ == "__main__":
    main()
