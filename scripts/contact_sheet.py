#!/usr/bin/env python3
"""Contact sheet — sample a rendered video and tile the frames into one image.

    python3 contact_sheet.py --in video.mp4 --every 3 --cols 4 --out sheet.png
    python3 contact_sheet.py --in video.mp4 --every 3 --safe-area --out sheet.png
    python3 contact_sheet.py --in video.mp4 --cuts-from composition.html --out cuts.png

--safe-area draws the strictest platform safe area (top 288, bottom 672, left 96, right 192 on a
1080x1920 frame) as a red dashed box on every tile — clipped titles and captions show up instantly.
--cuts-from reads every `start:` time out of the composition and samples the frames either side
of each cut (the frames where text clips).

Requires: ffmpeg, Pillow.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

# strictest safe area across TikTok / Reels / Shorts, as a fraction of the frame
SAFE = {"top": 288 / 1920, "bottom": 672 / 1920, "left": 96 / 1080, "right": 192 / 1080}


def duration(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.?\d*)", r.stderr)
    if not m:
        return 0.0
    h, mnt, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return h * 3600 + mnt * 60 + s


def grab(path, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path,
                    "-frames:v", "1", "-q:v", "2", out], check=True)
    return out


def cut_times_from(html):
    src = open(html).read()
    ts = sorted({round(float(x), 3) for x in re.findall(r"start\s*:\s*([0-9.]+)", src)})
    return ts


def safe_box(draw, x, y, w, h):
    x0 = x + w * SAFE["left"]
    x1 = x + w * (1 - SAFE["right"])
    y0 = y + h * SAFE["top"]
    y1 = y + h * (1 - SAFE["bottom"])
    for xx in range(int(x0), int(x1), 14):
        draw.line([(xx, y0), (min(xx + 7, x1), y0)], fill="#ff2d55", width=2)
        draw.line([(xx, y1), (min(xx + 7, x1), y1)], fill="#ff2d55", width=2)
    for yy in range(int(y0), int(y1), 14):
        draw.line([(x0, yy), (x0, min(yy + 7, y1))], fill="#ff2d55", width=2)
        draw.line([(x1, yy), (x1, min(yy + 7, y1))], fill="#ff2d55", width=2)


def main():
    ap = argparse.ArgumentParser(description="Tile sampled frames into a contact sheet")
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", default="contact_sheet.png")
    ap.add_argument("--every", type=float, default=3.0, help="seconds between samples (default 3)")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--thumb", type=int, default=360, help="thumbnail width in px (default 360)")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--safe-area", action="store_true", help="draw the platform safe area in red")
    ap.add_argument("--cuts-from", default=None, help="composition html — sample around every start:")
    ap.add_argument("--cut-pad", type=float, default=0.08, help="seconds either side of a cut")
    a = ap.parse_args()

    dur = duration(a.inp)
    if dur <= 0:
        sys.exit(f"could not read duration of {a.inp}")

    if a.cuts_from:
        times = []
        for c in cut_times_from(a.cuts_from):
            for t in (c - a.cut_pad, c + a.cut_pad):
                if 0 <= t < dur:
                    times.append(round(t, 3))
        times = sorted(set(times)) or [0.0]
    else:
        times = []
        t = a.start
        while t < dur - 0.05:
            times.append(round(t, 3))
            t += a.every
        if not times:
            times = [0.0]

    with tempfile.TemporaryDirectory() as td:
        thumbs = []
        for i, t in enumerate(times):
            p = os.path.join(td, f"f{i}.jpg")
            grab(a.inp, t, p)
            im = Image.open(p).convert("RGB")
            h = int(im.height * a.thumb / im.width)
            thumbs.append((t, im.resize((a.thumb, h))))

        cols = max(1, a.cols)
        rows = (len(thumbs) + cols - 1) // cols
        cw, ch = a.thumb, thumbs[0][1].height
        pad, label_h = 8, 26
        sheet = Image.new("RGB", (cols * (cw + pad) + pad, rows * (ch + label_h + pad) + pad), "#0b0b0f")
        d = ImageDraw.Draw(sheet)
        for i, (t, im) in enumerate(thumbs):
            x = pad + (i % cols) * (cw + pad)
            y = pad + (i // cols) * (ch + label_h + pad)
            sheet.paste(im, (x, y))
            if a.safe_area:
                safe_box(d, x, y, cw, ch)
            d.text((x + 4, y + ch + 6), f"{t:.1f}s", fill="#f2f2f4")
        sheet.save(a.out)
        print(f"{len(thumbs)} frames -> {a.out} ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()
