#!/usr/bin/env python3
"""Beat / onset detection for beat-synced motion pieces.

    python3 beats.py track.mp3 --out beats.json --fps 30

Writes JSON:
    {"duration": 12.3, "bpm": 120.4, "beats": [0.5, 1.0, ...], "frames": [15, 30, ...]}

"frames" are beat times snapped to the composition fps — use them directly as
cut `start` times in the timeline. "beats" are the raw times in seconds.

Requires: ffmpeg on PATH, numpy.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np


def decode(path, sr=22050):
    """Decode any audio file to mono float32 with ffmpeg."""
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "a.wav")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "wav", wav],
            check=True,
        )
        with wave.open(wav, "rb") as w:
            sr = w.getframerate()
            raw = w.readframes(w.getnframes())
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return x, sr


def onset_envelope(x, sr, n_fft=1024, hop=256):
    """Spectral-flux onset strength, one value per hop."""
    if len(x) < n_fft:
        x = np.pad(x, (0, n_fft - len(x)))
    frames = 1 + (len(x) - n_fft) // hop
    win = np.hanning(n_fft).astype(np.float32)
    idx = np.arange(n_fft)[None, :] + hop * np.arange(frames)[:, None]
    mag = np.abs(np.fft.rfft(x[idx] * win, axis=1))
    mag = np.log1p(10.0 * mag)
    flux = np.maximum(0.0, np.diff(mag, axis=0)).sum(axis=1)
    flux = np.concatenate([[0.0], flux])
    peak = float(flux.max())
    if peak > 0:
        flux = flux / peak
    return flux, hop


def pick_beats(flux, sr, hop, min_gap=0.22, k=1.2, n_fft=1024):
    """Adaptive-threshold peak picking with a minimum spacing.

    The time of a beat is the end of the analysis window that first sees it,
    which lands on the transient rather than one window-length early.
    """
    fps = sr / hop
    w = max(3, int(round(fps * 1.0)))
    mean = np.convolve(flux, np.ones(w) / w, mode="same")
    var = np.convolve(flux ** 2, np.ones(w) / w, mode="same") - mean ** 2
    thr = mean + k * np.sqrt(np.maximum(var, 0.0))

    cand = [i for i in range(1, len(flux) - 1)
            if flux[i] > thr[i] and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]]

    gap = max(1, int(round(min_gap * fps)))
    picked = []
    for i in sorted(cand, key=lambda i: -flux[i]):
        if all(abs(i - j) >= gap for j in picked):
            picked.append(i)
    picked.sort()
    return [round((i * hop + n_fft) / sr, 3) for i in picked]


def estimate_bpm(beats):
    if len(beats) < 3:
        return None
    d = np.diff(beats)
    d = d[(d > 0.2) & (d < 2.0)]
    if not len(d):
        return None
    bpm = 60.0 / float(np.median(d))
    while bpm < 70:
        bpm *= 2
    while bpm > 180:
        bpm /= 2
    return round(bpm, 1)


def main():
    ap = argparse.ArgumentParser(description="Beat detection for beat-synced reels")
    ap.add_argument("audio", help="audio file (mp3, wav, m4a, ...)")
    ap.add_argument("--out", default="beats.json", help="output JSON path")
    ap.add_argument("--fps", type=float, default=30.0, help="composition fps for frame snapping")
    ap.add_argument("--min-gap", type=float, default=0.22, help="minimum seconds between beats")
    ap.add_argument("--k", type=float, default=1.2, help="threshold sensitivity (higher = fewer beats)")
    ap.add_argument("--list", action="store_true", help="also print beat times")
    a = ap.parse_args()

    if not os.path.exists(a.audio):
        sys.exit(f"no such audio file: {a.audio}")

    x, sr = decode(a.audio)
    flux, hop = onset_envelope(x, sr)
    beats = pick_beats(flux, sr, hop, a.min_gap, a.k)

    result = {
        "source": os.path.abspath(a.audio),
        "duration": round(len(x) / sr, 3),
        "bpm": estimate_bpm(beats),
        "beats": beats,
        "frames": sorted({int(round(b * a.fps)) for b in beats}),
    }
    with open(a.out, "w") as f:
        json.dump(result, f, indent=2)

    print(f"{len(beats)} beats · bpm {result['bpm']} · duration {result['duration']}s -> {a.out}")
    if a.list:
        print("beats:", beats)
        print("frames:", result["frames"])


if __name__ == "__main__":
    main()
