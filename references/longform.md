# Long form — 1 to 10 minutes without going lazy

Short-form instincts do not scale. On a 10-minute video the failure mode is: one title, one
static text block, long holds, nothing reacting to the voice. This file is the long-form rule
set — it is not optional.

## 1. What changes with length

| | Short (≤ 30 s) | Long (1–10 min) |
|---|---|---|
| Shot length | 0.4–1.6 s | 1.5–4 s, never a still |
| Re-hook | every 3–5 s | every 20–40 s, plus a chapter card |
| Structure | hook → body → CTA | hook → chapters → recap → CTA |
| Visual density | one idea per shot | one idea per **sentence** (reactivity) |
| Captions | hero or bottom | bottom in the body, hero on key lines |
| Render | one pass | chapter by chapter, then concat |
| QA | one contact sheet | one contact sheet per chapter |

## 2. Structure of a long video

| Part | Time | What it does |
|---|---|---|
| **Hook** | 0–15 s | the promise: what they get by the end. Visual + voice + caption at once |
| **Roadmap** | 15–25 s | 3–5 chapter chips appear; the viewer knows what is coming |
| **Chapters** | rest | each chapter: a title card → 2–5 beats → a mini payoff → a re-hook |
| **Recap** | last 30–45 s | the points return as a list, one by one |
| **CTA** | last 10–15 s | one action, one line, designed end card |

A chapter is 60–120 s. Every chapter opens with a card (chapter number + title) and closes with
a re-hook line that leads into the next one.

## 3. The 2.5-second rule (hard)

**No 2.5 s window may pass without a change.** A change is any of:

- a new element appears, or an element leaves;
- a state flips (loading → done, off → on, before → after);
- the camera moves (push, snap, drift, tilt);
- the caption swaps, or the highlight moves;
- a chart grows, a counter rolls, a loader spins, a line draws.

If a window has none, add an idle motion (`.k-anim-float`, `.k-anim-breathe`, `.k-anim-shimmer`)
to the main element and a small secondary action — a dot blinking, a chip sliding, a wire drawing.

## 4. Every sentence gets a visual (reactivity)

Use the keyword system in `references/reactivity.md`: `keywords.json` maps 1000+ keywords to 75
visual actions. When the voice says "install", the terminal appears; when it says "first", the
list builds; when it says "send", the file flies.

**The caption is the script for the picture.** Write captions that describe what the visual does:

| Instead of | Write |
|---|---|
| "So you install it" | "Installing the package — watch the terminal" |
| "There are three reasons" | "Three reasons — one, two, three" |
| "His net worth exploded" | "Net worth, 2019 to 2025 — watch it climb" |
| "You create the file" | "Creating index.html" |
| "You send it over" | "Sending the file" |

## 5. Build order

1. **Script** — hook, chapters (each with a title and 2–5 beats), recap, CTA.
2. **Voice** — `tts.py` with the energetic preset; short pauses only.
3. **Word timings** — `voice.json` gives every word a start and an end.
4. **Keyword pass** — run the words through `keywords.json`; list the action per sentence.
5. **Shot list per chapter** — one row per sentence: time, action, element, animation.
6. **Build scenes** — one composition per chapter (or per 60–90 s block).
7. **Lint + render each chapter**, concat with ffmpeg (`references/pipeline.md`).
8. **QA** — contact sheet every 3 s per chapter, then the whole film.

## 6. Rendering a long video

Render in chapters (60–90 s each) — one bad chapter is cheap to re-render, and memory stays sane.

```bash
# per chapter
python3 scripts/lint_motion.py chapter-03.html --sfx sfx-03.json
node scripts/render.mjs chapter-03.html -o shots/c03.mp4 --fps 30 --audio voice-03.mp3

# join
printf "file 'shots/c01.mp4'\nfile 'shots/c02.mp4'\nfile 'shots/c03.mp4'\n" > shots/list.txt
ffmpeg -y -f concat -safe 0 -i shots/list.txt -c copy body.mp4
```

Keep the frame size, fps and codec identical across chapters or `-c copy` fails.

## 7. Reuse, don't repeat

Build a small library of scene components once — terminal, list, chart, file card, code editor,
counter, map — and feed each one different content per chapter. The layout stays the same, the
data changes. That is how a 10-minute video gets built without going flat, and without writing
10 minutes of one-off markup.

## 8. Long-form checklist

- [ ] Hook (0–15 s), roadmap, chapters, recap, CTA
- [ ] Chapter cards with number + title
- [ ] Re-hook every 20–40 s
- [ ] No 2.5 s window without a change
- [ ] Every sentence has a visual response (keyword → action)
- [ ] Captions describe the visuals
- [ ] Scenes built once, reused across chapters
- [ ] Rendered chapter by chapter, concatenated, QA'd per chapter
- [ ] Lint passes on every chapter
