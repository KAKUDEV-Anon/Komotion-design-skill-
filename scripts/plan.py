#!/usr/bin/env python3
"""Build the shot plan from the voice + the keyword map.

    python3 plan.py --voice voice.json --keywords keywords.json --out plan.json
    python3 plan.py --voice voice.json --keywords keywords.json --captions captions.json

For every caption line (or every voice line when there are no captions) it prints:
  start – end   text   actions   visual   build

That is the long-form shot list: one row per sentence, each row already has the visual action
from the 1,289-rule keyword map. Rows with no action are flagged — give them a visual anyway.

Requires: nothing but the two JSON files (captions.py / voice.json from tts.py).
"""
import argparse
import json
import re
import sys

WORD = re.compile(r"[a-z0-9']+")


def index(keywords):
    idx = {}
    for rule in keywords.get("rules", []):
        for k in rule.get("k", []):
            idx[k.lower()] = rule["a"]
    return idx


def actions_for(text, idx):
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


def main():
    ap = argparse.ArgumentParser(description="Shot plan from voice + keyword map")
    ap.add_argument("--voice", required=True, help="voice.json from tts.py")
    ap.add_argument("--keywords", default="keywords.json", help="keywords.json")
    ap.add_argument("--captions", default=None, help="captions.json (uses caption lines instead of voice lines)")
    ap.add_argument("--out", default="plan.json")
    ap.add_argument("--max-gap", type=float, default=2.5, help="warn on gaps longer than this (default 2.5 s)")
    ap.add_argument("--timeline", default=None, help="write a timeline.json (start/end/action per shot)")
    ap.add_argument("--skeleton", default=None, help="write a composition skeleton with one <section> per shot")
    a = ap.parse_args()

    voice = json.load(open(a.voice))
    kw = json.load(open(a.keywords))
    idx = index(kw)
    acts = kw.get("actions", {})

    if a.captions:
        src = json.load(open(a.captions))
        rows = [{"start": ln["start"], "end": ln["end"], "text": ln["text"]} for ln in src.get("lines", [])]
    else:
        rows = [{"start": ln["start"], "end": ln["end"], "text": ln["text"]} for ln in voice.get("lines", [])]

    plan, missing, gaps = [], [], []
    for i, row in enumerate(rows):
        found = actions_for(row["text"], idx)
        entries = []
        for act in found:
            meta = acts.get(act, {})
            entries.append({"action": act, "visual": meta.get("visual", ""), "build": meta.get("build", "")})
        if not entries:
            missing.append(row["text"])
        if i + 1 < len(rows):
            gap = rows[i + 1]["start"] - row["end"]
            if gap > a.max_gap:
                gaps.append((round(row["end"], 2), round(rows[i + 1]["start"], 2), round(gap, 2)))
        plan.append({**row, "actions": entries})

    with open(a.out, "w") as f:
        json.dump({"voice": a.voice, "rows": plan}, f, indent=1)

    if a.timeline:
        tl = [{"shot": i + 1, "start": r["start"], "end": r["end"],
               "actions": [x["action"] for x in r["actions"]], "text": r["text"]}
              for i, r in enumerate(plan)]
        json.dump({"duration": round(max(r["end"] for r in plan), 2), "shots": tl},
                  open(a.timeline, "w"), indent=1)
        print(f"wrote {a.timeline} ({len(tl)} shots)")

    if a.skeleton:
        dur = round(max(r["end"] for r in plan), 2)
        secs = []
        for i, r in enumerate(plan, 1):
            acts = ", ".join(x["action"] for x in r["actions"]) or "NO ACTION"
            secs.append(f'  <!-- shot {i} · {r["start"]:.2f}–{r["end"]:.2f} · {acts} -->\n'
                        f'  <section class="shot" id="s{i}" style="position:absolute;inset:0"></section>')
        lines = []
        for i, r in enumerate(plan, 1):
            shot_len = max(0.2, r["end"] - r["start"])
            ent = round(min(0.55, max(0.25, shot_len * 0.55)), 2)
            lines.append(f'  // shot {i} · {r["text"][:48]}  ({shot_len:.2f}s — entrance {ent}s)\n'
                         f'  // Moves.add(tl, "#s{i}", "stamp", {{ at: {r["start"]:.2f}, dur: {ent} }});')
        html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="stylesheet" href="./kit.css">
<link rel="stylesheet" href="./anim.css">
<link rel="stylesheet" href="./type3d.css">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ background: #05060a; }}
  #stage {{ position: relative; width: 1080px; height: 1920px; overflow: hidden;
           background: var(--ink); color: var(--paper); font-family: var(--font-display); }}
</style>
</head>
<body>
<div id="stage" data-composition-id="reel" data-width="1080" data-height="1920"
     data-fps="30" data-duration="{dur}" class="k-pal-royal">
{chr(10).join(secs)}
</div>
<script src="./engine.js"></script>
<script>
  const tl = new Timeline({{ duration: {dur} }});
{chr(10).join(lines)}
  tl.seek(0);
  window.__ready = Promise.resolve(true);
</script>
</body>
</html>
"""
        open(a.skeleton, "w").write(html)
        print(f"wrote {a.skeleton} ({len(plan)} shots, {dur}s)")

    print(f"{'start':>6} {'end':>6}  {'actions':<34} text")
    print("-" * 96)
    for r in plan:
        a_str = ", ".join(x["action"] for x in r["actions"]) or "— NO ACTION —"
        print(f"{r['start']:>6.2f} {r['end']:>6.2f}  {a_str[:34]:<34} {r['text'][:44]}")
    print("-" * 96)
    print(f"{len(plan)} rows · {len(missing)} without an action · {len(gaps)} gaps over {a.max_gap}s")
    for g in gaps:
        print(f"  gap {g[2]}s between {g[0]} and {g[1]} — something must change in that window")
    if missing:
        print("\nrows with no keyword action — build a visual for them by hand:")
        for m in missing:
            print("  -", m[:70])
    print(f"\nwrote {a.out}")


if __name__ == "__main__":
    main()
