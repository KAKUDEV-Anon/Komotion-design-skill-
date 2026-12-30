#!/usr/bin/env python3
"""Captions from the voice — word-timed, ready for the composition.

    # from tts.py output (exact word timings, no model needed)
    python3 captions.py --voice voice.json --out captions.json --html captions.html

    # from any audio file (needs faster-whisper or openai-whisper)
    python3 captions.py --audio voice.mp3 --whisper --out captions.json --html captions.html

What it does
  * groups words into caption chunks: max 4 words, max 26 chars, split at punctuation
  * snaps every chunk to the first word's start (captions appear when the voice appears)
  * gives each chunk a minimum on-screen time (0.55 s) and a max (2.6 s)
  * writes captions.json: {style, lines:[{start, end, text, words:[{w, start, end}]}]}
  * optionally writes an HTML snippet using kit.css caption classes, or an .srt

Requires: nothing for --voice; pip install faster-whisper (or openai-whisper) for --audio.
"""
import argparse
import json
import os
import re
import sys

MAX_WORDS = 5
MAX_CHARS = 30
MIN_SHOW = 0.55
MAX_SHOW = 2.6
PUNCT = re.compile(r"[.!?,;:]$")


def chunk(words, max_words=MAX_WORDS, max_chars=MAX_CHARS):
    """Group [{w, start, end}] into caption chunks."""
    out, cur = [], []
    for w in words:
        trial = cur + [w]
        text = " ".join(x["w"] for x in trial)
        if cur and (len(trial) > max_words or len(text) > max_chars):
            out.append(cur)
            cur = [w]
        else:
            cur = trial
        if PUNCT.search(w["w"]):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)

    lines = []
    for group in out:
        start = group[0]["start"]
        end = max(group[-1]["end"], start + MIN_SHOW)
        end = min(end, start + MAX_SHOW)
        lines.append({"start": round(start, 3), "end": round(end, 3),
                      "text": " ".join(x["w"] for x in group),
                      "words": [{"w": x["w"], "start": x["start"], "end": x["end"]} for x in group]})
    # never let a caption overlap the next one
    for i in range(len(lines) - 1):
        lines[i]["end"] = min(lines[i]["end"], lines[i + 1]["start"])
    return lines


def from_voice_json(path):
    doc = json.load(open(path))
    words = doc.get("words") or [w for ln in doc.get("lines", []) for w in ln.get("words", [])]
    if not words:
        sys.exit("voice.json has no word timings")
    return words


def from_whisper(audio_path, model_size="small"):
    """Word timestamps via faster-whisper (preferred) or openai-whisper."""
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        segments, _ = model.transcribe(audio_path, word_timestamps=True)
        words = []
        for seg in segments:
            for w in (seg.words or []):
                words.append({"w": w.word.strip(), "start": float(w.start), "end": float(w.end)})
        return words
    except ImportError:
        pass
    try:
        import whisper
        model = whisper.load_model(model_size)
        res = model.transcribe(audio_path, word_timestamps=True)
        words = []
        for seg in res["segments"]:
            for w in seg.get("words", []):
                words.append({"w": w["word"].strip(), "start": float(w["start"]), "end": float(w["end"])})
        return words
    except ImportError:
        sys.exit("no whisper installed:  pip install faster-whisper   (or openai-whisper)")


def to_html(lines, style, path, title_class=""):
    cls = {"bottom": "k-cap k-cap-bottom", "hero": "k-cap k-cap-hero", "word": "k-cap k-cap-word"}[style]
    extra = f" {title_class}" if title_class else ""
    out = ['<div class="k-caps" data-caption-style="%s">' % style]
    for ln in lines:
        spans = "".join(
            f'<span class="k-cap-w" data-s="{w["start"]}" data-e="{w["end"]}">{w["w"]}</span> '
            for w in ln["words"])
        out.append(f'  <div class="{cls}{extra}" data-start="{ln["start"]}" data-end="{ln["end"]}">'
                   f'{spans.strip()}</div>')
    out.append("</div>")
    open(path, "w").write("\n".join(out) + "\n")
    print(f"wrote {path}")


def to_srt(lines, path):
    def ts(t):
        h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
        return f"{h:02d}:{m:02d}:{int(s):02d},{int((s - int(s)) * 1000):03d}"
    with open(path, "w") as f:
        for i, ln in enumerate(lines, 1):
            f.write(f"{i}\n{ts(ln['start'])} --> {ts(ln['end'])}\n{ln['text']}\n\n")


def main():
    ap = argparse.ArgumentParser(description="Build word-timed captions")
    ap.add_argument("--voice", help="voice.json from tts.py")
    ap.add_argument("--audio", help="audio file to transcribe with whisper")
    ap.add_argument("--whisper", action="store_true", help="force whisper (with --audio)")
    ap.add_argument("--model", default="small", help="whisper model size (default small)")
    ap.add_argument("--out", default="captions.json")
    ap.add_argument("--html", default=None, help="write a kit.css caption snippet")
    ap.add_argument("--style", default="bottom", choices=["bottom", "hero", "word"])
    ap.add_argument("--title-class", default="", help="extra classes for the snippet, e.g. 'k-text-3d'")
    ap.add_argument("--srt", default=None)
    a = ap.parse_args()

    if a.voice:
        words = from_voice_json(a.voice)
    elif a.audio:
        words = from_whisper(a.audio, a.model)
    else:
        sys.exit("pass --voice voice.json or --audio voice.mp3")

    lines = chunk(words)
    doc = {"style": a.style, "lines": lines,
           "words": [w for ln in lines for w in ln["words"]]}
    with open(a.out, "w") as f:
        json.dump(doc, f, indent=2)
    print(f"{len(lines)} captions · {len(words)} words -> {a.out}")
    if a.html:
        to_html(lines, a.style, a.html, a.title_class)
    if a.srt:
        to_srt(lines, a.srt)
    for ln in lines[:5]:
        print(f"  {ln['start']:6.2f}–{ln['end']:6.2f}  {ln['text']}")


if __name__ == "__main__":
    main()
