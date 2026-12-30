#!/usr/bin/env python3
"""Make N variants of one composition — different palette, different hook line.

    python3 variants.py --composition reel.html --out-dir variants \
        --palettes "k-pal-royal,k-pal-noir,k-pal-moss" \
        --replace "First, watch the motion build=Three things nobody tells you" \
        --render

For each variant it copies the composition, swaps the palette class on #stage, applies the
--replace pairs (old=new), and optionally renders it with render.mjs.

    --replace "old text=new text"     can be repeated
    --render                          also run render.mjs for each variant
    --suffix a,b,c                    filename suffixes (default a, b, c …)
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

PALETTE_RE = re.compile(r"k-pal-[a-z]+")


def main():
    ap = argparse.ArgumentParser(description="Make N variants of one composition")
    ap.add_argument("--composition", required=True)
    ap.add_argument("--out-dir", default="variants")
    ap.add_argument("--palettes", default="k-pal-royal,k-pal-noir,k-pal-moss")
    ap.add_argument("--replace", action="append", default=[], help='"old=new" pair, repeatable')
    ap.add_argument("--suffix", default="a,b,c,d,e")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--fps", default="30")
    ap.add_argument("--width", default="1080")
    ap.add_argument("--height", default="1920")
    a = ap.parse_args()

    src = open(a.composition).read()
    pals = [p.strip() for p in a.palettes.split(",") if p.strip()]
    sufs = [s.strip() for s in a.suffix.split(",") if s.strip()]
    pairs = []
    for r in a.replace:
        if "=" not in r:
            sys.exit(f'bad --replace "{r}" — expected "old=new"')
        old, new = r.split("=", 1)
        pairs.append((old, new))

    os.makedirs(a.out_dir, exist_ok=True)
    made = []
    for i, pal in enumerate(pals):
        html = src
        html = PALETTE_RE.sub(pal, html, count=1)
        for old, new in pairs:
            html = html.replace(old, new)
        suffix = sufs[i] if i < len(sufs) else str(i + 1)
        out_html = os.path.join(a.out_dir, f"variant-{suffix}.html")
        open(out_html, "w").write(html)
        made.append(out_html)
        print(f"wrote {out_html}  ({pal})")

    if a.render:
        render = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render.mjs")
        for html in made:
            out = html.replace(".html", ".mp4")
            cmd = ["node", render, html, "-o", out, "--fps", a.fps,
                   "--width", a.width, "--height", a.height, "--quiet"]
            print(" ".join(cmd))
            r = subprocess.run(cmd)
            if r.returncode != 0:
                sys.exit(f"render failed for {html}")


if __name__ == "__main__":
    main()
