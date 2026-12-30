#!/usr/bin/env python3
"""Lint a composition against the locked motion rules.

    python3 lint_motion.py composition.html --sfx sfx.json
    python3 lint_motion.py composition.html --sfx sfx.json \
        --captions captions.json --voice voice.json --keywords keywords.json

Errors (must fix before rendering):
  * `ease: 'linear'` on an entrance / exit / move (linear is only allowed on loops, marquees,
    drift and camera push — put the word loop/marquee/drift/camera on the same line)
  * a `fromTo` / `to` / `keyframes` call with no `ease:`
  * no named speed graph used anywhere
  * no idle motion (no `k-anim-` class) — something must be moving while everything rests
  * no SFX cues
  * (with --captions --keywords) a caption line with no keyword action
  * (with --captions) a gap of more than 2.5 s between caption lines — the 2.5 s rule
  * (with --voice) a caption that starts more than 0.4 s before its words are spoken

Warnings: slow durations (> 1.2 s), no blur, more than one overshoot graph, a cue that is not
within 0.4 s of a caption line.

Exit code 1 if there is at least one error.
"""
import argparse
import json
import os
import re
import sys

EASE_CALL = re.compile(r"\b(fromTo|to|keyframes)\s*\(")
EASE_KEY = re.compile(r"ease\s*:\s*['\"]([a-zA-Z0-9]+)['\"]")
DUR_KEY = re.compile(r"\bdur\s*:\s*([0-9.]+)")
LOOP_WORDS = re.compile(r"loop|marquee|drift|camera|rotate|spin", re.I)
GOOD_GRAPH = re.compile(r"swift|snappy|smooth|heavy|settle|spring|outExpo|outQuart|outCubic|"
                        r"inExpo|inCubic|outBack|outElastic|outBounce|inOutCubic|inOutQuart")
WORD = re.compile(r"[a-z0-9']+")


def load(path):
    try:
        return json.load(open(path))
    except Exception as e:
        print(f"ERROR could not read {path}: {e}")
        return None


def keyword_index(keywords):
    idx = {}
    for rule in keywords.get("rules", []):
        for k in rule.get("k", []):
            idx[k.lower()] = rule["a"]
    return idx


def actions_for_text(text, idx):
    """Find actions for a line of text: single words and two-word phrases."""
    words = WORD.findall(text.lower())
    out = []
    for i, w in enumerate(words):
        if w in idx and idx[w] not in out:
            out.append(idx[w])
        if i + 1 < len(words):
            two = w + " " + words[i + 1]
            if two in idx and idx[two] not in out:
                out.append(idx[two])
    return out


def lint(path, sfx_path=None, captions=None, voice=None, keywords=None, min_assets=8):
    src = open(path).read()
    errors, warnings = [], []

    for i, line in enumerate(src.splitlines(), 1):
        if re.search(r"ease\s*:\s*['\"]linear['\"]", line):
            if LOOP_WORDS.search(line):
                warnings.append(f"{i}: linear on a loop/drift — fine if it really is one")
            else:
                errors.append(f"{i}: linear easing on a move — use swift / snappy / settle")
        for m in DUR_KEY.finditer(line):
            d = float(m.group(1))
            if d > 1.2 and "dur" in line:
                warnings.append(f"{i}: dur {d}s is slow — keep entrances 0.25–0.6 s")

    calls = len(EASE_CALL.findall(src))
    eases = len(EASE_KEY.findall(src))
    if calls and eases == 0:
        errors.append("no `ease:` anywhere — every move needs a speed graph")
    elif calls > eases:
        errors.append(f"{calls - eases} of {calls} timeline calls have no `ease:`")

    named = set(EASE_KEY.findall(src))
    if not (named & {"swift", "snappy", "smooth", "heavy", "settle", "spring"}) and not GOOD_GRAPH.search(src):
        errors.append("no named speed graph used (swift / snappy / smooth / heavy / settle / spring)")

    if "k-anim-" not in src:
        errors.append("no idle motion — add a .k-anim-* class so nothing sits still")

    if "blur" not in src:
        warnings.append("no blur anywhere — fast moves need 2–6 px")

    # ---- asset use ---------------------------------------------------------
    used = set(re.findall(r"\bk-[a-z0-9-]+", src))
    used = {u for u in used if not u.startswith(("k-pal", "k-anim")) or True}
    if len(used) < min_assets:
        errors.append(f"only {len(used)} kit assets used (min {min_assets}) — pick more from references/assets.md")

    # ---- asset categories (locked rule 11) ---------------------------------
    if "k-loader" not in src:
        errors.append("no loader used — add a .k-loader-* (rule 11)")
    if not re.search(r"k-bars|k-donut|k-progress-ring|k-number|k-sparkline", src):
        errors.append("no chart/graph used — add .k-bars, .k-donut or .k-progress-ring (rule 11)")
    boxes = len(re.findall(r"k-card|k-toast|k-badge|k-callout|k-pill|k-sticker|k-float-chip|k-tag", src))
    if boxes < 2:
        errors.append(f"only {boxes} popup box(es) — rule 11 wants at least 2")
    if not re.search(r"Type3D|k-t3d|k-cube|k-scene|k-panel-3d|three", src):
        errors.append("no 3D element used — add Type3D, .k-cube or .k-scene (rule 11)")
    lights = len(re.findall(r"k-light-|k-bloom|k-glow-", src))
    if lights < 2:
        errors.append(f"only {lights} lighting layer(s) — rule 11 wants at least 2")
    anims = set(re.findall(r"k-anim-[a-z0-9-]+", src))
    moves = set(re.findall(r"Moves\.(?:add|exit)\([^)]*['\"]([a-z-]+)['\"]", src))
    kinds = len(anims) + len(moves)
    if kinds < 3:
        errors.append(f"only {kinds} animation kind(s) — rule 11 wants at least 3 (k-anim-* or Moves.*)")
    if len(moves) < 2:
        errors.append(f"only {len(moves)} Moves.* call(s) — rule 12 wants at least 2 different named moves")
    if not re.search(r"k-box-(text|outline|pill)", src):
        errors.append("no text inside a box — add .k-box-text / .k-box-outline / .k-box-pill (rule 11)")
    if re.search(r"k-anim-(shake|jitter)", src):
        errors.append("k-anim-shake / k-anim-jitter are retired — use Moves.add(tl, el, 'glitch')")

    overshoots = [e for e in named if e in ("spring", "outBack", "outElastic", "settle")]
    if len(set(overshoots)) > 1:
        warnings.append("more than one overshoot graph in the file — keep it to one per shot")

    # ---- SFX cues ---------------------------------------------------------
    if sfx_path is None:
        guess = os.path.join(os.path.dirname(os.path.abspath(path)), "sfx.json")
        if os.path.exists(guess):
            sfx_path = guess
    cues = []
    if sfx_path and os.path.exists(sfx_path):
        cues = load(sfx_path)
        if cues is None:
            errors.append("sfx.json is not valid JSON")
            cues = []
        elif not cues:
            errors.append("sfx.json has no cues — every cut needs a sound")
    else:
        errors.append("no SFX cues — write sfx.json ([[time, name, volume], ...]) and mix with sfx_mix.py")

    # ---- captions / reactivity / 2.5 s rule --------------------------------
    cap_doc = load(captions) if captions else None
    if cap_doc:
        lines = cap_doc.get("lines", [])
        if not lines:
            errors.append("captions.json has no lines")
        idx = None
        if keywords:
            kw = load(keywords)
            if kw:
                idx = keyword_index(kw)
        for n, ln in enumerate(lines, 1):
            if idx is not None:
                text = ln.get("text", "")
                if not actions_for_text(text, idx):
                    errors.append(f'caption {n} "{text[:40]}" has no keyword action — the visual would not react')
            if n < len(lines):
                gap = lines[n].get("start", 0) - ln.get("end", 0)
                if gap > 2.5:
                    errors.append(f"gap of {gap:.1f}s after caption {n} — the 2.5 s rule (something must change)")
            if len((ln.get("text") or "").split()) == 1:
                errors.append(f'caption {n} is a single word ("{ln.get("text")}") — an orphan chip; rebalance the wrap')

    if voice:
        v = load(voice)
        if v and cap_doc:
            words = v.get("words", [])
            if words:
                first = words[0]["start"]
                last = words[-1]["end"]
                for n, ln in enumerate(cap_doc.get("lines", []), 1):
                    if ln.get("start", 0) < first - 0.4:
                        errors.append(f"caption {n} starts before the voice does")
                    if ln.get("end", 0) > last + 0.6:
                        errors.append(f"caption {n} runs past the end of the voice")

    # ---- every cue must land on something that actually happens ------------
    if cues:
        beats = [ln.get("start", 0) for ln in (cap_doc or {}).get("lines", [])]
        beats += [float(x) for x in re.findall(r"start\s*:\s*([0-9.]+)", src)]
        beats += [float(x) for x in re.findall(r"\bat\s*:\s*([0-9.]+)", src)]   # Moves.add(..., { at: })
        times = sorted((c[0] if isinstance(c, (list, tuple)) else c.get("t", 0)) for c in cues)
        if beats:
            for t in times:
                if all(abs(t - b) > 0.25 for b in beats):
                    errors.append(f"cue at {t}s has nothing happening — no timeline start or caption at that time "
                                  f"(rule: SFX only when something moves)")
        for i in range(1, len(times)):
            if times[i] - times[i - 1] < 0.3:
                errors.append(f"two cues {times[i] - times[i - 1]:.2f}s apart at {times[i - 1]}s — one sound per event")
        m = re.search(r'data-duration="([0-9.]+)"', src)
        if m:
            dur = float(m.group(1))
            cap = max(1, int(dur / 0.8 + 0.999))
            if len(times) > cap:
                errors.append(f"{len(times)} cues in {dur:g}s (max {cap}) — too many sounds for the events")

    # ---- nothing tiny, no orphan caption line ------------------------------
    for m in re.finditer(r"font-size\s*:\s*([0-9.]+)px", src):
        if float(m.group(1)) < 40:
            errors.append(f"font-size {m.group(1)}px is below the 40 px floor — it will not read at thumb size")
            break

    # ---- one palette, no hard-coded colours --------------------------------
    if not re.search(r"\bk-pal-[a-z]+", src):
        errors.append("no palette class — add a .k-pal-* to #stage (rule 14)")
    hard = []
    for h in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", src):
        v = h[1:]
        if len(v) == 3:
            v = "".join(c * 2 for c in v)
        r, g, b = int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)
        if max(r, g, b) - min(r, g, b) > 40:
            hard.append(h)
    for r, g, b in re.findall(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", src):
        r, g, b = int(r), int(g), int(b)
        if max(r, g, b) - min(r, g, b) > 40:
            hard.append(f"rgb({r},{g},{b})")
    if hard:
        errors.append("hard-coded colour(s) " + ", ".join(sorted(set(hard))[:4]) +
                      " — use var(--accent) / var(--paper) / var(--ink); a purple glow on a green palette is this bug")

    # ---- stripes must be invisible ----------------------------------------
    for m in re.finditer(r"--stripe\s*:\s*([^;\"']+)", src):
        v = m.group(1).strip()
        bad = "var(--accent)" in v or "var(--paper)" in v
        am = re.search(r"rgba\([^)]*,\s*([0-9.]+)\s*\)", v)
        if am and float(am.group(1)) > 0.12:
            bad = True
        if re.search(r"#[0-9a-f]{3,6}", v, re.I) and not am:
            bad = True
        if bad:
            errors.append(f"--stripe: {v[:40]} is visible — stripes are 6% accent, set by moves.css, not by hand")
            break

    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description="Lint a composition against the locked motion rules")
    ap.add_argument("composition")
    ap.add_argument("--sfx", default=None, help="sfx cue JSON (default: sibling sfx.json)")
    ap.add_argument("--captions", default=None, help="captions.json — enables reactivity + 2.5 s checks")
    ap.add_argument("--voice", default=None, help="voice.json — checks caption timing against the voice")
    ap.add_argument("--keywords", default=None, help="keywords.json — checks every caption has an action")
    ap.add_argument("--min-assets", type=int, default=8, help="minimum distinct k-* asset classes (default 8)")
    a = ap.parse_args()

    if not os.path.exists(a.composition):
        sys.exit(f"no such file: {a.composition}")

    errors, warnings = lint(a.composition, a.sfx, a.captions, a.voice, a.keywords, a.min_assets)
    for w in warnings:
        print("warn  " + w)
    for e in errors:
        print("ERROR " + e)
    print(f"\n{len(errors)} errors · {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
