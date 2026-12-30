#!/usr/bin/env python3
"""Voiceover with edge-tts — per-line emotion presets + word-level timings.

    python3 tts.py script.txt --out voice.mp3 --json voice.json

script.txt is one line per beat, optionally tagged with an emotion:

    [excited] This changes everything.
    [calm] Here is how it works.
    [hype] Let's go.
    Plain lines use --emotion (default neutral).

IMPORTANT — what edge-tts can and cannot do:
    Custom SSML is gone. Microsoft's endpoint only accepts the SSML Edge itself generates,
    so `[emotion]` tags here are NOT sent to the service. They are mapped to the four
    parameters the service does accept: voice, rate, pitch, volume. Real prosody comes from
    the writing: short sentences, commas, full stops, and the voice you pick.

Outputs:
    voice.mp3   the joined narration
    voice.json  {"voice", "duration", "lines":[{text, emotion, start, end, words:[{w,t,d}]}],
                 "words":[{w, start, end}]}   <- absolute seconds, ready for captions.py

Requires: pip install edge-tts ; ffmpeg on PATH.
"""
import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
import tempfile
import wave
from array import array

try:
    import edge_tts
except ImportError:
    sys.exit("edge-tts is not installed:  pip install edge-tts")

# emotion -> (rate, pitch, volume). These are the only knobs the service exposes.
EMOTIONS = {
    "energetic": ("+10%", "+4Hz",  "+0%"),
    "neutral":   ("+0%",  "+0Hz",  "+0%"),
    "calm":      ("-5%",  "-2Hz",  "+0%"),
    "warm":      ("+2%",  "+1Hz",  "+0%"),
    "serious":   ("-3%",  "-3Hz",  "+0%"),
    "dramatic":  ("-9%",  "-6Hz",  "+0%"),
    "whisper":   ("-12%", "-8Hz",  "-10%"),
    "excited":   ("+12%", "+6Hz",  "+0%"),
    "hype":      ("+18%", "+8Hz",  "+0%"),
    "happy":     ("+8%",  "+4Hz",  "+0%"),
    "sad":       ("-10%", "-5Hz",  "-5%"),
}

DEFAULT_VOICE = "en-IN-PrabhatNeural"


def parse_script(text):
    """Return [(emotion, line), ...] — `[tag] text` or plain text."""
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^\[([a-zA-Z_-]+)\]\s*(.*)$", line)
        if m and m.group(1).lower() in EMOTIONS:
            out.append((m.group(1).lower(), m.group(2).strip()))
        elif m:
            print(f"note: unknown emotion [{m.group(1)}] — using neutral", file=sys.stderr)
            out.append(("neutral", m.group(2).strip()))
        else:
            out.append((None, line))
    return out


async def synth(text, voice, rate, pitch, volume, proxy=None):
    """Return (mp3_bytes, words) where words are [{w, t, d}] relative to this line."""
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume,
                                boundary="WordBoundary", proxy=proxy)
    audio = bytearray()
    words = []
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
        elif chunk["type"] == "WordBoundary":
            words.append({"w": chunk["text"],
                          "t": round(chunk["offset"] / 1e7, 3),
                          "d": round(chunk["duration"] / 1e7, 3)})
    return bytes(audio), words


def mp3_to_pcm(path):
    """Decode to 24 kHz mono 16-bit PCM; returns (array('h'), sample_rate)."""
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "x.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", "24000", wav],
                       check=True)
        with wave.open(wav, "rb") as w:
            sr = w.getframerate()
            data = w.readframes(w.getnframes())
    return array("h", data), sr


def pcm_to_mp3(samples, sr, out_path):
    tmp_wav = out_path + ".tmp.wav"
    with wave.open(tmp_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(samples.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp_wav,
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-c:a", "libmp3lame", "-b:a", "192k", out_path], check=True)
    os.remove(tmp_wav)


def to_srt(lines, path):
    def ts(t):
        h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
        return f"{h:02d}:{m:02d}:{int(s):02d},{int((s - int(s)) * 1000):03d}"
    with open(path, "w") as f:
        for i, ln in enumerate(lines, 1):
            f.write(f"{i}\n{ts(ln['start'])} --> {ts(ln['end'])}\n{ln['text']}\n\n")


async def run(a):
    script = open(a.script).read() if a.script and os.path.exists(a.script) else (a.text or "")
    lines = parse_script(script)
    if not lines:
        sys.exit("empty script")

    proxy = a.proxy or os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    gap = a.gap

    out_lines = []
    pcm_parts = []
    sr = 24000
    cursor = 0.0
    with tempfile.TemporaryDirectory() as td:
        for i, (emotion, text) in enumerate(lines):
            em = emotion or a.emotion
            rate, pitch, volume = EMOTIONS.get(em, EMOTIONS["neutral"])
            rate = a.rate or rate
            pitch = a.pitch or pitch
            volume = a.volume or volume
            mp3, words = await synth(text, a.voice, rate, pitch, volume, proxy)
            p = os.path.join(td, f"l{i}.mp3")
            open(p, "wb").write(mp3)
            samples, sr = mp3_to_pcm(p)
            dur = len(samples) / sr

            abs_words = [{"w": w["w"],
                          "start": round(cursor + w["t"], 3),
                          "end": round(cursor + w["t"] + w["d"], 3)} for w in words]
            out_lines.append({"text": text, "emotion": em, "voice": a.voice,
                              "rate": rate, "pitch": pitch,
                              "start": round(cursor, 3), "end": round(cursor + dur, 3),
                              "words": abs_words})
            pcm_parts.append(samples)
            cursor += dur

            if i < len(lines) - 1 and gap > 0:
                pcm_parts.append(array("h", bytes(2 * int(gap * sr))))
                cursor += gap
            print(f"  [{em}] {text[:48]!r}  {dur:.2f}s", file=sys.stderr)

    joined = array("h")
    for part in pcm_parts:
        joined.extend(part)

    pcm_to_mp3(joined, sr, a.out)
    doc = {"voice": a.voice, "duration": round(cursor, 3), "lines": out_lines,
           "words": [w for ln in out_lines for w in ln["words"]]}
    with open(a.json, "w") as f:
        json.dump(doc, f, indent=2)
    if a.srt:
        to_srt(out_lines, a.srt)
    print(f"wrote {a.out} ({cursor:.2f}s, {len(out_lines)} lines) and {a.json}")


def main():
    ap = argparse.ArgumentParser(description="edge-tts voiceover with emotion presets")
    ap.add_argument("script", nargs="?", help="script file, one line per beat ([emotion] text)")
    ap.add_argument("--text", help="inline text instead of a file")
    ap.add_argument("--voice", default=DEFAULT_VOICE,
                    help=f"edge-tts voice (default {DEFAULT_VOICE}; en-IN-NeerjaNeural, en-IN-PrabhatNeural for Indian English)")
    ap.add_argument("--emotion", default="energetic", help="default emotion for untagged lines")
    ap.add_argument("--rate", default=None, help="override rate, e.g. +10%%")
    ap.add_argument("--pitch", default=None, help="override pitch, e.g. +4Hz")
    ap.add_argument("--volume", default=None, help="override volume, e.g. +0%%")
    ap.add_argument("--gap", type=float, default=0.2, help="silence between lines in seconds (0.15–0.25; never > 0.3)")
    ap.add_argument("--out", default="voice.mp3")
    ap.add_argument("--json", default="voice.json")
    ap.add_argument("--srt", default=None, help="also write an .srt")
    ap.add_argument("--proxy", default=None, help="HTTPS proxy (defaults to $HTTPS_PROXY)")
    ap.add_argument("--list-emotions", action="store_true")
    a = ap.parse_args()

    if a.list_emotions:
        for k, v in EMOTIONS.items():
            print(f"{k:10s} rate {v[0]:>5s}  pitch {v[1]:>5s}  volume {v[2]}")
        return
    if not a.script and not a.text:
        sys.exit("pass a script file or --text")

    asyncio.run(run(a))


if __name__ == "__main__":
    main()
