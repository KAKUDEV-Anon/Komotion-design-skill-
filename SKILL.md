---
name: kaku-motion-design
description: God-level motion design in code — turns a brief, script or storyboard into a finished MP4 video or reel (kinetic typography, logo/brand animation, beat-synced social reel montage) by authoring HTML/CSS/JS scenes and rendering them frame by frame through headless Chromium and FFmpeg. Use when the user mentions Komotion-design-skill, or asks for a motion design piece, animated video, kinetic type, logo sting, promo or reel.
---

# Kaku Motion Design

Motion design, built in code. You design the piece as an HTML composition, render it deterministically frame by frame, and hand back an MP4.

## When this skill runs

Trigger when the user **names `Komotion-design-skill`**, or asks for a motion piece: kinetic typography, logo/brand animation, social reel montage, animated promo, title sequence, logo sting, "make me a reel".

## LOCKED RULES — not optional, not a preference

These are gates. The render is not delivered until every one passes.

1. **A speed graph on every move.** Every `fromTo` / `to` / `keyframes` call carries an `ease:`.
   Use the named graphs — `swift`, `snappy`, `smooth`, `heavy`, `settle`, `spring` (or `outExpo`,
   `inExpo`, `outBack`). **`linear` is banned** on entrances, exits and moves; it is only allowed
   on loops, marquees, drift and camera push.
2. **Durations stay tight.** Entrance 0.25–0.6 s · exit 0.2–0.35 s · travel 0.3–0.6 s ·
   stagger 20–40 ms · snap zoom 0.12–0.2 s. Anything over ~0.8 s reads slow and flat.
3. **Nothing sits still.** Every element that is on screen at rest carries a `.k-anim-*` class
   (float, breathe, shimmer, drift).
4. **Blur on fast moves.** 2–6 px whenever something travels more than ~200 px in under 0.4 s.
5. **Every popup, cut and transition has a sound — no skips, and nothing else.** One cue per
   event: a cue that has no timeline start or caption at that moment is a bug (the lint fails
   it), two cues closer than 0.3 s are a bug, and the piece may carry at most `duration / 0.8`
   cues. Pick the right effect for the moment (pop for a popup, whoosh for a cut, tick for a
   counter, ding for a success). Write `sfx.json` and mix with `scripts/sfx_mix.py`; cue sheet in
   `sfx/cue-sheet.md`.
6. **60 fps** when the piece is motion-heavy (spins, fast moves, long camera pushes).
7. **Run the lint before you render:**

   ```bash
   python3 scripts/lint_motion.py composition.html --sfx sfx.json \
     --captions captions.json --voice voice.json --keywords keywords.json
   ```

   It must print `0 errors`. Fix and re-run — do not render past a failing lint.
8. **Everything reacts to the voice.** Every spoken noun/verb fires a visual action from
   `assets/keywords.json` (1,289 rules / 72 actions) via `assets/reactivity.js`; the caption
   describes what the visual does. Lists build point by point, "install" opens a terminal,
   "send" moves a file.
9. **No 2.5 s window without a change** (long form). Something new, a state flip, a camera move
   or a caption swap in every 2.5 s — see `references/longform.md`.
10. **The design pass is a gate.** No composition is written until two things are in chat:
    **(a) 3 concepts** with different mechanisms and a pick, **(b) an asset manifest** — one row
    per shot saying what happens, which assets from `references/assets.md` it uses, and which
    speed graph. `lint_motion.py` fails a composition that uses fewer than 8 distinct `k-*`
    assets. See Step 2.5.
11. **Assets are used, not admired.** Every piece carries, at minimum: **≥ 3 different animation
    kinds**, **≥ 3 popup boxes** (`.k-card`, `.k-toast`, `.k-badge`, `.k-callout`), **≥ 2 pieces of
    text inside a box** (`.k-box-text` filled, `.k-box-outline`, `.k-box-pill` — words on a
    colour block, not floating on the background), **≥ 1 loader** (`.k-loader-*`), **≥ 1 chart or
    graph** (`.k-bars` / `.k-donut` / `.k-progress-ring` / counter), **≥ 1 3D element** (Type3D,
    `.k-cube`, `.k-scene`), and **≥ 2 lighting layers** (`.k-light-key`, `.k-bloom`, `.k-glow-*`).
    On a white or light background every popup box gets a shadow (`.k-shadow-soft` /
    `.k-shadow-deep`). `lint_motion.py` checks the categories.
12. **Never one motion type — and never the same one twice.** Use `Moves.add(tl, el, name)`:
    entrances `stamp · move-stamp · slide-left/right/up/down · squeeze · pop · rise · drop · flip ·
    tilt · squash · zoom-in · zoom-out · blur-in · spin-in · wipe-in · glitch`, exits `blur-out ·
    slide-out-left/right · scale-out · drop-out`, transitions `color-zoom · move-left · move-right ·
    wipe · iris`. A piece uses **≥ 4 different kinds** and two shots in a row never share one.
    **Card-tilt is not the default** — reach for stamp, squeeze, glitch and slide instead.
    Exits leave with **blur** (`blur-out`), not a plain fade.
13. **One caption system at a time.** If hero (3D centre) captions are on, no bottom 2D captions
    are added — unless the user asks for both.
14. **Colour: high contrast, never dull.** Pick from the 22 presets (`.k-pal-*`) — **the palette
    class on `#stage` is the only place a colour comes from**. Every glow, bloom, rim, text glow
    and shadow uses `var(--accent)`; a hard-coded hex or `rgb()` in a composition is a bug and
    the lint fails it (that is how a violet bloom ended up on a green palette). No muddy
    mid-tones, no grey-on-grey, no rainbow scatter. **Stripes are invisible** — `moves.css`
    computes them from the accent at 5%, 1 px wide, 56 px apart. **Never write `--stripe`
    yourself**: a stripe you can see is a failed piece.
    **Premium only:** pick from the premium set — `gold`, `copper`, `midnight`, `plum`, `jade`,
    `ivory`, `graphite`, `sunset`, `noir`, `royal`, `ember`, `crimson`, `cobalt`, `ice`, `paper`.
    The neon presets were re-tuned (`lime`, `moss`, `forest`, `teal`, `magenta` are now quiet).
    **A glow is a halo, never a box:** use `.k-glow-halo` (a radial halo behind the element) or
    `drop-shadow` (`.k-glow-md` follows the element's shape) — never a `box-shadow` halo on a
    card, and never a glow floating in empty space: it sits **behind content**.
15. **Voice: no long pauses, and Hinglish is written the way it is spoken.** Pauses 0.15–0.25 s,
    never over 0.3 s. In a Hinglish script write the Hindi words in Devanagari (देवनागरी) and the
    English words in Latin — मिक्सिंग in one line, never Hindi transliterated into Latin letters.
16. **One transform owner per element.** The timeline writes `transform`; a `.k-anim-*` /
    `.k-loader-*` CSS animation that also animates transform wins over it and the element
    jitters. Put the animation class on a **wrapper** (`<div id="wrap"><div class="k-loader …">`)
    and animate the wrapper. `KakuAnim.attach(tl)` is mandatory before any render — it freezes
    every CSS animation so a frame is only ever what `seek(t)` says. `lint_runtime.mjs` fails on
    `animation-running` and `anim-transform-conflict`.
17. **Every keyword gets its own animation.** The AI finds the keywords in the script itself
    (nouns, numbers, verbs — `assets/keywords.json` has 1,289 of them). Each one is treated on
    screen: **inside a filled box** (`.k-box-text`), outlined (`.k-box-outline`), underlined,
    struck through, highlighted, or glitched — a different treatment per keyword, never the same
    one twice in a row.
18. **No meaningless assets.** Every element on screen must carry one fact from the script: a
    number, a name, a step, a contrast. If you cannot say in one line *what this element means*,
    delete it. Do not fill space with random icons, badges, chips, shapes or loaders that nothing
    refers to — a loader only when something is loading, a chart only when the words mention the
    number, a badge only when it labels a point. The asset manifest gets a **why** column and
    every row must fill it.
19. **The visuals speak — the text does not explain.** Show the idea (a chart grows, a box opens,
    a wire connects, a number counts) instead of writing it. On-screen words are the hook, a
    label or the CTA — **≤ 6 words per text block**, never a paragraph; the caption line is the
    only place a full sentence is allowed.

## What this skill makes

Kinetic typography (3–10 s) · logo/brand animation (2–6 s) · social reel montage (8–30 s).
Details and the full defaults table: `references/workflow.md`.

## Step 0 — ask the full questionnaire

**Ask every question below in ONE message, as a numbered list.** Do not ask two and guess the
rest. Mark the default in brackets so the user can just say "defaults". If the user already
answered some, skip those and say so.

1. **Format** — 9:16 reel (1080×1920) · 16:9 · 1:1 · other? [9:16]
2. **Length** — seconds? [8 s reel]
3. **Language** — which language for the voice and the captions? [the user's language]
4. **Script** — do you have a script/storyboard, or should I write it (hook → body → CTA)? [I write it]
5. **Animation style** — 2D only · 3D massive · 2D+3D massive · 3D only · 2D+3D maintained ·
   balanced [**2D+3D massive**]
6. **3D type & styles** — how far should the type go: plain · 3D extruded · **3D + max styles**
   (gradients, glow, chrome, neon, card tilt/squash/select) [3D + max styles]
7. **Visual density** — calm · normal · **maximally reactive** (every sentence gets a visual)
   [maximally reactive]
8. **Lead ball** — should a glowing ball lead the reel through the shots? [yes]
9. **Voiceover** — do you want a voice? Which voice/accent/gender? [yes — en-IN-PrabhatNeural, energetic]
10. **Captions** — bottom pills · big centre (hero) · one word at a time · none? [hero under 12 s, bottom above]
11. **Music / SFX** — music bed, SFX on the cuts, both, or silent? [SFX on, light bed]
12. **Colour / brand** — palette, brand colours, or my choice following the colour-wheel rules? [my choice]
13. **Call to action** — what should the viewer do at the end? [follow + one line]
14. **Platform** — Instagram Reels · YouTube Shorts · TikTok · other? [Reels/Shorts]
15. **Mood / reference** — 2–3 adjectives, a reference film, a font, or "surprise me". [surprise me]
16. **Must-haves** — anything that must appear (logo, price, number, link, handle)? [none]
17. **Icons / illustrations** — icon rows, photo, 3D objects, or my choice? [my choice]
18. **Pacing** — fast cuts or explainer pace? [fast for shorts, explainer for long]
19. **Anything to avoid** — colours, styles, words you do not want? [none]
20. **Footage** — do you want real footage/photos (upload them) or everything drawn in the kit? [drawn]

If the user answers nothing, use the defaults and state them in one line before you start:
**9:16 · 1080×1920 · 30 fps · 8 s · own concept · 2D+3D massive · 3D type + max styles · maximally
reactive · lead ball on · voice en-IN-PrabhatNeural (energetic) · hero captions · SFX on · my
palette (colour-wheel rules) · CTA follow**.

## Defaults

**When the user mentions nothing, go to the maximum** — maximum density, maximum motion, maximum
style, and a palette matched to the topic (a money reel gets royal/amber, a tech reel
noir/cobalt). When a value is not given, use the "better animation" preset — the full table is in
`references/workflow.md`. Headline defaults: **2D+3D massive · 3D type at max styles · named
speed graphs only · blur on fast moves · idle motion on everything · SFX on every popup · ≥ 8
distinct assets · high-contrast palette · hero captions under 12 s · voice en-IN-PrabhatNeural,
energetic, pauses 0.15–0.25 s**.

Never start rendering before the script and shot list exist — a wrong render costs minutes.

## Step 0.2 — the Hook Researcher (always runs first)

Before any concept, run the hook research. The hook is the first 3 seconds; if it fails, nothing
else in the piece is seen. Full evidence, archetypes and formulas: `references/hooks.md`.

**What the researcher does (5 minutes):**

1. **Search the niche's real openings** — `"<niche> hooks"`, `"<niche> viral reels opening"`.
   Read the top 10 openings, not the advice posts.
2. **Classify them** into the twelve archetypes (curiosity gap, pattern interrupt, bold claim,
   relatable callout, high stakes, pain point, shock, number, middle of the action, visual
   spectacle, open loop, before/after) and note the typical length for this niche.
3. **Write 8–12 candidate hooks** for this piece — using the 60 formulas in `hooks.md`.
4. **Score them** and keep the top three:

   ```bash
   python3 scripts/hook_score.py --file hooks.txt --top 3
   ```

5. **Pick one** and state it in one line: the hook, the archetype, and the visual that carries it.
6. **Check the promise.** The body must pay the hook off — a hook that over-promises is the
   fastest way to lose the viewer at the reveal.

**What the research says, in one line each:**

- The first 2–3 seconds predict engagement almost as well as the whole video.
- Curiosity gap is the most common opening in top videos (28%); pattern interrupt 18%; bold
  claim 17%; relatable callout 12%; high stakes 10%.
- Visual spectacle is rare (2%) but runs furthest when used (+33% vs the creator's own average) —
  that is the hook type motion design owns.
- A literal question mark is rare (1%) and underperforms; a real open loop is what earns the
  +43% that question-shaped hooks sometimes show.
- Hook length depends on the niche — about 9 words for news, far longer for entertainment.

## Step 0.5 — brainstorm the idea

If the user gave a script or storyboard, skip this. If they gave a one-line brief or a topic,
**invent the idea before writing any code.** `references/brainstorm.md` has the method, 60 concept
seeds and the technique wheel.

- Write **3 concepts, one line each** — each with a different mechanism (type-led / object-led /
  camera-led).
- Pick one, say the pick and one reason out loud, then continue.
- If the user says "surprise me", pick freely; if they asked for a specific style, keep the style
  and change the technique.

## Step 1 — write the script

Every piece is **hook → body → CTA**. One line per beat.

| Part | Time | What it does |
|---|---|---|
| **Hook** | 0–3 s | stops the thumb: visual + on-screen text + voice + sound all at once |
| **Re-hook** | every 3–5 s | a fresh mini-gap so the viewer cannot leave — a cut, a new object, a new question |
| **Body** | 3 s → ~80% | delivers the promise in beats, each one its own shot |
| **Payoff** | ~80% | the thing the hook promised — the biggest visual moment |
| **CTA** | last 2–3 s | one action, one line, designed end card (logo + follow) |

Rules: the hook's promise must be paid off in the body; one CTA only; never reuse the hook line
as the CTA; the last frame is the thumbnail.

## Step 2 — write the shot list

A small table, shown to the user before building:

| # | In | Out | Dur | Recipe | What moves | Ease | Beat |
|---|---|---|---|---|---|---|---|
| 1 | 0.0 | 0.9 | 0.9 | text-as-mask | word wiped by a mask | outExpo | — |
| 2 | 0.9 | 1.8 | 0.9 | card-flock-tumble | 6 cards tumble in | outCubic | beat 1 |

Rules: cut on the beat; shots 0.4–1.6 s; frame 0 is already designed (never black); last frame holds ≥ 0.4 s. Recipe vocabulary lives in `references/shot-recipes.md` — entrances, blur & focus, zoom, popup blocks, 3D, transitions, rhythm.

## Long videos (1–10 min) — read `references/longform.md`

Length changes the rules. For anything over ~60 s:

- **Structure**: hook (0–15 s) → roadmap → chapters (60–120 s each, with a chapter card) → recap
  → CTA.
- **The 2.5-second rule (locked)**: no 2.5 s window without a change — a new element, a state
  flip, a camera move, a caption swap, a chart growing, a loader spinning.
- **Everything reacts to the voice** (`references/reactivity.md`): the keyword map
  (`assets/keywords.json`, 1000+ rules) turns the spoken words into visuals — a list builds point
  by point, "install" shows a terminal with a loader, "net worth" draws a chart, "send" moves a
  file. The caption describes what the visual does.
- **Re-hook every 20–40 s**; a chapter card at every chapter start.
- **Render chapter by chapter** (60–90 s each), then concat; QA each chapter with a contact sheet.

## Step 2.5 — the design pass (this is where the reel gets good)

The AI's default failure is to jump from the brief straight to the first idea that fits, using
three assets it already remembers. That produces a flat reel. **Do not skip this.**

Output this block in chat before writing any composition:

```
### Concepts (3 — different mechanisms)
1. type-led   — <the hook as 3D type that does X>
2. object-led — <the story told by an object moving: ball / device / card>
3. camera-led — <the story told by the camera: snap zooms, push-through, wires>

Pick: #2 — <one line on why it is the strongest>

### Asset manifest
| # | time | what happens | assets | why (the fact it carries) | motion |
|---|------|--------------|--------|---------------------------|--------|
| 1 | 0.0–0.9 | 3D title rises, glow behind | Type3D accent, k-bloom, k-light-key | the hook line | rise, hover |
| 2 | 0.9–1.8 | the number counts up | k-stat, k-bars | "12,000 users" | stamp, swift |
| 3 | 1.8–2.6 | three points, one by one | k-badge ×3, k-box-text ×3 | the 3 steps | slide-up, 40 ms stagger |
...
```

Every row must fill **why** — if it cannot, the element is filler and does not go in.

Rules for the manifest:
- **≥ 8 distinct assets** across the piece (the lint enforces it) — reach into the catalogue:
  Type3D, wires, devices, captions, loaders, glass, 3D buttons, lighting layers, palettes,
  card moves, selection, transitions.
- **At least one 3D element** (Type3D or a 3D box/device) and **one motion device** (ball, wire,
  snap zoom, blur) per shot.
- Every row names a **speed graph** — if a row has no graph, the move will look flat.
- Every row has an **SFX cue**.
- If the pick feels obvious, say what the non-obvious version would cost — and then choose.

If the user gave a script or storyboard, the concepts step shrinks to one line ("using the
supplied script — design pass: …") but the manifest is still required.

## Step 3 — build the composition

Copy the starter and edit it — do not write an HTML page from scratch:

```
cp <skill>/assets/engine.js        ./engine.js
cp <skill>/assets/kit.css          ./kit.css
cp <skill>/assets/devices.css      ./devices.css
cp <skill>/assets/wires.js         ./wires.js
cp <skill>/assets/devices.js       ./devices.js
cp <skill>/assets/captions.js      ./captions.js
cp <skill>/assets/anim.css         ./anim.css
cp <skill>/assets/anim.js          ./anim.js
cp <skill>/assets/type3d.css       ./type3d.css
cp <skill>/assets/type3d.js        ./type3d.js
cp <skill>/assets/moves.js         ./moves.js     # Moves.add(tl, '#el', 'stamp') — one line per move
cp <skill>/assets/moves.css        ./moves.css    # thin stripes + boxed text + retire the shake
cp <skill>/assets/reactivity.js    ./reactivity.js
cp <skill>/assets/keywords.json    ./keywords.json   # 1,289 keyword → action rules, 72 actions
# optional: rebuild the keyword map after editing scripts/gen_keywords.py
# python3 <skill>/scripts/gen_keywords.py --out keywords.json
cp <skill>/assets/starter.html     ./composition.html
cp <skill>/assets/golden-reel.html ./golden-reel.html   # the reference reel — copy its patterns
```

Then link the kit in the `<head>`: `<link rel="stylesheet" href="./kit.css">`. It ships palettes
(`.k-pal-*`), textures (`.k-grain`, `.k-scanlines`, `.k-halftone`), backgrounds (`.k-bg-mesh`,
`.k-bg-aurora`, `.k-bg-conic`), type treatments (`.k-text-grad`, `.k-text-outline`, `.k-text-glow`),
3D type (`.k-text-3d`), lines (`.k-line`, `.k-line-h`, `.k-line-v`), animated gradients
(`.k-grad-anim`, `.k-grad-border`, `.k-grad-halo`, `.k-grad-conic`), blocks (`.k-card`, `.k-badge`,
`.k-pill`, `.k-sticker`, `.k-toast`, `.k-callout`, `.k-stat`) and a CSS cube (`.k-cube`).
Full gallery: `assets/kit.html` — render one still of it to see everything.

`wires.js` draws connector lines between anything on the stage — boxes, popups, 3D boxes, 3D
popups. `const wires = new WireLayer(); wires.link('#a', '#b', { arrow: true, draw: [0.9, 0.4] });
wires.attach(tl);` It re-routes on every seek, so wires stay attached while elements move.

`devices.css` + `devices.js` give you phone / tablet / laptop / monitor / watch / browser mockups
whose screen is a live slot: `Devices.html('#phone', '<h1>Your topic</h1>')`,
`Devices.image('#tablet', './shot.png')`, `Devices.video('#laptop', './clip.mp4')`, then
`Devices.attach(tl)`. They pop up with the same `scale` / `y` / `rotateX` tracks as any block.

All 50 extra parts (blob, orb, ticket, cursor, keycap, progress ring, bars, donut, timeline,
waveform, polaroid, price card, floor, glow ring …) are catalogued in `references/assets.md`.

`anim.css` + `anim.js` add **50 animation utilities** (`.k-anim-float`, `-spin`, `-pulse`, `-wobble`,
`-shake`, `-bounce`, `-flip-y`, `-tilt` …), **50 loaders** (`.k-loader-ring`, `-dots`, `-bars`,
`-orbit`, `-skeleton`, `-brainrot` …), liquid glass (`.k-liquid`), 3D buttons (`.k-btn3d`), a 2D
hand cursor (`.k-hand`) and clean stripes backgrounds (`.k-stripes`). Every one is driven by the
timeline, not by CSS running on its own — `KakuAnim.attach(tl)` makes them seekable.
(`.k-anim-shake` and `.k-anim-jitter` are retired — they read as a glitch.)

**`moves.js` + `moves.css` — one line per animation asset.** Instead of hand-writing keyframes,
call the move by name:

```html
<script src="./moves.js"></script>
<link rel="stylesheet" href="./moves.css">   <!-- after kit.css + anim.css -->
```
```js
Moves.add(tl, '#card', 'stamp', { at: 1.2 });              // stamp press-in
Moves.add(tl, '#title', 'slide-left', { at: 0, dur: .5 }); // slide from the left
Moves.add(tl, '#badge', 'glitch', { at: 3.4 });            // glitch
Moves.add(tl, '#card', 'squeeze', { at: 2.0 });            // squeeze
Moves.exit(tl, '#card', 'blur-out', { at: 4.6 });          // exit with blur
Moves.transition(tl, 'color-zoom', { at: 2.6, color: 'var(--accent)' });
Moves.transition(tl, 'move-left', { at: 4.0, from: '#s1', to: '#s2' });
```

- entrances: `stamp · move-stamp · slide-left · slide-right · slide-up · slide-down · squeeze ·
  pop · rise · drop · flip · tilt · squash · zoom-in · zoom-out · blur-in · spin-in · wipe-in ·
  glitch`
- exits: `blur-out · slide-out-left · slide-out-right · scale-out · drop-out`
- transitions: `color-zoom` (colour zooms in as a circle, then leaves through a star growing
  from the centre) · `move-left` / `move-right` (everything travels, next shot comes in) ·
  `wipe` · `iris`

`moves.css` also gives you **text inside a box** — `.k-box-text` (filled), `.k-box-outline`,
`.k-box-pill` — and the thin, low-contrast stripe override.

**3D text — always `Type3D`, never hand-rolled.** Massive 3D type is where hand-written CSS
breaks (layers fighting, clipped depth, transforms overwritten). Use the component:

```js
Type3D.mount('#title', { text: 'MOTION', size: 170, depth: 30, look: 'accent', glow: true });
Type3D.attach(tl);   // hover / float — the entrance goes on the wrapper (#title)
```

Looks: `solid` `accent` `neon` `warm` `chrome` `dark` `outline` `glass`. Depth 20–40 for hero
type, 8–14 for labels. The wrapper takes the entrance (`x/y/scale/opacity`), the inner box takes
the hover — that is what keeps the two transforms from fighting.

For 3D, start from `assets/three-starter.html` instead (needs `three.module.min.js` next to it —
`references/3d.md` has the one-line download and the WebGL rules).

Composition contract (all four items are required):

1. `#stage` with `data-width`, `data-height`, `data-fps`, `data-duration`.
2. `engine.js` drives every value: `tl.fromTo / tl.to / tl.at / tl.keyframes`, then `tl.seek(t)`.
3. `window.__seek(t)` exists (the engine installs it) and is a **pure function of t**.
4. `window.__ready` resolves when fonts and images are loaded.

Determinism rules — a violation shows up as flicker or a different render every run:

- No `Math.random()` — use a seeded PRNG (`mulberry32`).
- No `Date.now()` / `performance.now()` inside animation code — time comes only from `t`.
- No CSS `@keyframes` or `transition` on anything the timeline drives: they cannot be seeked. Animate through the timeline instead.
- `<video>`/`<audio>` are paused and seeked by `currentTime` inside `seek(t)`.
- Web fonts: `@font-face` with a local file, or a CDN font whose load is awaited in `window.__ready` (`document.fonts.ready`). A font that loads late = a wrong render.

Multiple shots: one composition per shot, each rendered to its own MP4, then joined with FFmpeg concat (see `references/pipeline.md`). Keep one shot per file — it is far easier to fix.

## Step 3.5 — voice and captions (when the piece has a voice)

If the reel is narrated, build the voice **before** the shot list — the words set the timing.

```bash
python3 scripts/tts.py script.txt --out voice.mp3 --json voice.json --voice en-IN-PrabhatNeural
python3 scripts/captions.py --voice voice.json --out captions.json --style hero
python3 scripts/plan.py --voice voice.json --keywords keywords.json --out plan.json
```

- `script.txt` is one line per beat, optional `[excited]` / `[calm]` tag. edge-tts has no real
  SSML, so tags map to voice + rate + pitch + volume; the acting comes from the writing.
- `voice.json` carries word-accurate timings (edge-tts WordBoundary) — no whisper needed. Use
  `captions.py --audio voice.mp3 --whisper` only when you have audio without timings.
- Captions appear the moment the voice does: `Captions` shows a line only between its start and
  end and highlights the word being spoken.

```js
const caps = new Captions({ style: 'hero', className: 'k-text-3d' });   // or 'bottom' | 'word'
caps.set(captionsJson);      // or caps.load('./captions.json')
caps.attach(tl);
```

**Ask the user which caption style they want** — `hero` (big, centre of the frame), `bottom`
(word pills in the lower third), or `word` (one word at a time). Default: `hero` for reels under
12 s, `bottom` for longer ones. Any text treatment works on captions (`.k-text-3d`,
`.k-text-grad`, `.k-text-glow`). Full guide: `references/voice.md`.

## The three layers (always, in this order)

1. **Voice and script** — the words and their timings (`tts.py` → `voice.json` → `captions.json`).
   Nothing is designed before the words exist.
2. **Full code, then the video** — the whole composition written, then rendered. No half-built
   shot lists, no placeholder sections.
3. **Verify** — one frame every 3 s (`contact_sheet.py --every 3 --safe-area`), the frames around
   every cut (`--cuts-from`), the runtime lint, the checklist. Look for: wrong words, overlap,
   clipping, colour, motion quality, TTS.

## Step 4 — lint, then render

```bash
python3 scripts/estimate.py composition.html                        # say the render time out loud
python3 scripts/lint_motion.py composition.html --sfx sfx.json \
  --captions captions.json --voice voice.json --keywords keywords.json   # must print 0 errors
node scripts/lint_runtime.mjs composition.html                      # real-DOM geometry check
node scripts/render.mjs composition.html -o /scratch/output/reel.mp4 \
  --fps 30 --width 1080 --height 1920 --duration 8 --audio voice.mp3 --crf 16
python3 scripts/sfx_mix.py --in reel.mp4 --out final.mp4 --sfx-dir ./sfx --cues sfx.json
```

`scripts/lint_runtime.mjs` loads the page, seeks it 12 times and checks the real DOM: nothing
outside the frame, **every text block inside the platform safe area** (top 288, bottom 672,
left 96, right 192 on 1080×1920), every `[data-fit]` element fits, and a contrast warning under
3:1. Opt an element out with `data-safe="off"` / `data-contrast="off"` (a decorative full-bleed
word, or 3D gradient type).

`scripts/render.mjs` drives headless Chromium frame by frame and pipes PNGs into FFmpeg (H.264, `yuv420p`, `+faststart`, AAC 192k). Add `--stills 0.4,1.5,3.0,5.5` to dump QA frames, `--frames-dir dir` to keep the PNG sequence.

Beat-synced pieces: run `python3 scripts/beats.py track.mp3 --out beats.json` first, then use the returned `frames` list as cut points.

## Step 5 — QA in code, then look

Run these, in one bash call:

```
ffmpeg -hide_banner -i out.mp4 2>&1 | grep -E "Stream|Duration"   # works everywhere
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name,pix_fmt -of json out.mp4   # if ffprobe exists
ls -lh out.mp4
md5sum out.mp4
```

**Frame QA — every 3 seconds, plus the edges.** Sample the render and tile it:

```bash
python3 scripts/contact_sheet.py --in out.mp4 --every 3 --cols 4 --safe-area --out sheet.png
python3 scripts/contact_sheet.py --in out.mp4 --cuts-from composition.html --out cuts.png
```

The `--safe-area` sheet draws the strictest platform safe area in red on every tile; the
`--cuts-from` sheet samples the frames either side of every cut — that is where text clips.

View that sheet first (it catches dead frames, clipped text and layout jumps in one look), then
spot-check single frames at the hook (0.0, 0.3, 0.8 s) and at every cut with `--stills`. Fix
anything that is dead, clipped or off-grid before you deliver.

Then run the checklist:

- [ ] Frame 0 is designed; last frame holds ≥ 0.4 s.
- [ ] Every element enters and exits with an ease — no linear entrances.
- [ ] One focal point per shot; nothing overlaps illegibly.
- [ ] Type is readable at thumb size (≥ 3% of frame height for captions on 9:16).
- [ ] Text sits inside the safe area (≈ 250 px top/bottom on 1080×1920) — and **near the centre of
      it**, not hugging its edge. Icons, boxes, cards and type are **large**: labels ≥ 40 px,
      headlines ≥ 96 px, cards ≥ 320 px wide.
- [ ] No dead frame, no flash frame, no clipped edge.
- [ ] Cuts land on beats; audio is not clipping.
- [ ] Blur is used on one or two elements per shot, always paired with opacity or scale.
- [ ] Popups have a source (edge, cursor, beat) — nothing appears from nowhere.
- [ ] If 3D is used: `preserveDrawingBuffer: true`, no `requestAnimationFrame`, one canvas.
- [ ] At least two techniques here that the last piece did not use.
- [ ] Butter: no linear entrance, staggered siblings, moves overlap, velocity continuous at cuts.
- [ ] `lint_motion.py` printed 0 errors (speed graphs, durations, idle motion, SFX cues).
- [ ] Long form: no 2.5 s window without a change; every sentence has a visual reaction.
- [ ] No slop: three colours, one radius scale, one alignment, nothing touching the frame edge.
- [ ] Lighting: key + rim + one bloom, 3-layer accent glow, high-contrast palette, grain on.
- [ ] Captions: appear on the first word, ≥ 0.55 s each, style picked by the user, same type system.
- [ ] Same input, same output: render twice, `md5sum` both, they match.

## Output contract

| Item | Default |
|---|---|
| Container | MP4 (H.264 `yuv420p`, `+faststart`) |
| Resolution | 1080×1920 (9:16) · 1920×1080 (16:9) · 1080×1080 (1:1) |
| FPS | 30 (60 for fast motion / logo spins) |
| Duration | 8 s reel · 4 s logo · 5–10 s kinetic type |
| Audio | AAC 192 kbps, −14 LUFS for social |
| Filename | ASCII, descriptive: `launch-reel-9x16.mp4` |
| Location | `/scratch/output/` |

## The quality bar (non-negotiable)

24 rules, full text in `references/quality-bar.md` — read it before you render. The short form:

1. **Ease everything** — `outExpo`/`outCubic` in, `inCubic` out, `inOutCubic` travel; linear only on loops.
2. **Anticipation → action → follow-through** — a small reverse before, a small overshoot after.
3. **One idea per shot** · **stagger 30–60 ms** · **masks beat fades** · **hold the last frame ≥ 0.4 s** · **cut on the beat**.
4. **Type is the design** — tight tracking, one family, weight contrast over size contrast; palette of three, contrast ≥ 4.5:1.
5. **Blur is a depth cue**, always paired with opacity or scale; **zoom has intent**; **popups come from somewhere**.
6. **Never the same piece twice** — two new techniques per piece; **no slop** (three colours, one radius, one alignment, 8 px grid).
7. **Light it** — key + rim + bloom + accent glow, clean background, high-contrast palette.
8. **Captions are design**, the hook comes first, colour stays in one hue family, every move has a speed graph, and the script is always complete.
9. **React to the voice** — every spoken noun/verb fires a visual; nothing static past 2.5 s in long form.

## The full-effort contract

Complete, rendered, QA'd and delivered — in one go, without asking "shall I continue?". The
seven points (every shot built · the design pass happened · iterate until it passes · best option
not fastest · ask everything first then decide · check the checklist · deliver the file) are in
`references/workflow.md`.

## Files in this skill

| File | Use it for |
|---|---|
| `assets/engine.js` | Zero-dependency timeline: easings, interpolation, `tl.seek(t)`, `tl.onSeek(fn)` |
| `assets/kit.css` | Premade assets: palettes, textures, gradients, type, lines, 3D text, blocks, 50 extra parts |
| `assets/devices.css` | Phone · tablet · laptop · monitor · watch · browser mockups with a live screen slot |
| `assets/devices.js` | `Devices.html / .image / .video` — fill a screen, drive video from the timeline |
| `assets/wires.js` | Connector lines between boxes, popups and 3D objects (auto re-routed per frame) |
| `assets/captions.js` | Word-timed captions — `bottom` / `hero` / `word` styles, any text treatment |
| `assets/anim.css` | 50 animation utilities, 50 loaders, liquid glass, 3D buttons, stripes, transitions |
| `assets/anim.js` | `KakuAnim.attach(tl)` — makes every CSS animation seekable |
| `assets/moves.js` | `Moves.add(tl, el, 'stamp')` — 19 entrances, 5 exits, 5 transitions, one line each |
| `assets/moves.css` | Thin low-contrast stripes · boxed text (`.k-box-text` / `-outline` / `-pill`) · shake retired |
| `assets/type3d.css` | Layered 3D text — real Z-depth extrusion, 8 looks |
| `assets/type3d.js` | `Type3D.mount(...)` + `Type3D.attach(tl)` — safe 3D type, no hand-rolled CSS |
| `assets/reactivity.js` | Keyword → action runtime: fires a visual when its word is spoken |
| `assets/keywords.json` | **1,289 keyword → action rules across 72 actions** — shipped, ready to load |
| `scripts/gen_keywords.py` | Rebuilds `keywords.json` after you add keywords |
| `assets/showcase.html` | Every kit + devices asset on one page — renders as the 10 showcase images (anim/type3d/reactivity are not in it yet) |
| `assets/kit.html` | Older gallery of the first kit blocks |
| `assets/starter.html` | Working 6 s 9:16 starter — copy and edit |
| `assets/golden-reel.html` | **The reference reel** — 3D type, lead ball, hero captions, speed graphs, SFX cues; lint-clean |
| `assets/golden-reel.sfx.json` | Its SFX cues (7 cues on the cuts and pops) |
| `assets/golden-reel.captions.json` | Its caption lines (word-timed) |
| `assets/showcase2.html` | Showcase part 2 (images 11–13): animation utilities, loaders, 3D type looks, captions, ball |
| `assets/showcase3.html` | Showcase part 3 (images 14–23): lighting, glow, palettes, card motion, glass, stripes, loaders 2, anim 2, media, wires |
| `assets/demo-wires.html` | Wires + gradient + 3D text demo — the reference for connectors |
| `assets/three-starter.html` | WebGL 3D starter with the deterministic `seek` contract |
| `scripts/render.mjs` | Headless Chromium → FFmpeg renderer, stills, frame dump, video seeking |
| `scripts/beats.py` | Beat/onset detection → cut points snapped to fps |
| `scripts/sfx_fetch.py` | Download the 14-effect SFX pack (CC0) into a project |
| `scripts/sfx_mix.py` | Mix SFX cues (and a music bed) onto a rendered video |
| `scripts/tts.py` | edge-tts voiceover with emotion presets → mp3 + word timings |
| `scripts/captions.py` | Word-timed captions (from voice.json, or whisper for any audio) |
| `scripts/hook_score.py` | Score hook lines out of 10 against the hook rubric |
| `scripts/plan.py` | Shot plan: voice + keywords → one row per sentence with its action |
| `scripts/batch.py` | Batch the mechanical half (tts → captions → plan → skeleton) for several scripts |
| `CREDITS.md` | Licences and sources (fonts, SFX, three.js, research) |
| `README.md` · `LICENSE` · `.gitignore` | Repo front page, MIT licence, ignore rules |
| `scripts/lint_motion.py` | Gate: fails on linear eases, slow durations, no idle motion, no SFX, missing asset categories |
| `scripts/lint_runtime.mjs` | Gate: loads the page and checks real geometry — nothing out of frame, nothing that does not fit |
| `scripts/contact_sheet.py` | Tile a render every N seconds · `--safe-area` · `--cuts-from` |
| `scripts/estimate.py` | Render-time estimate from the composition metadata |
| `scripts/analyse_ref.py` | Reference video → pacing profile (cuts, shot lengths, brightness, palette) |
| `scripts/variants.py` | N variants of one composition (palette + hook swap), optionally rendered |
| `assets/fit.js` | `Fit.run()` — largest font that still fits, marks `data-fits="false"` when it cannot |
| `sfx/cue-sheet.md` | Which sound for which moment + mixing recipes |
| `references/lighting.md` | Lighting stack, glow that looks good, shader-like layers, contrast |
| `references/hooks.md` | Hook research: evidence, 12 archetypes, 60 formulas, rubric, protocol |
| `references/brainstorm.md` | Ideation method, 60 concept seeds, technique wheel, variety rules |
| `references/motion-craft.md` | Timing, easing, **speed graphs**, principles, **smooth-like-butter**, failure modes |
| `references/animation-styles.md` | The 5 animation types, defaults, card moves, motion & voice rules |
| `references/design-system.md` | Grid, colour, type, shape rules + the **slop detector** |
| `references/typography.md` | Fonts, text blur in motion, text gradients, textures, type scale |
| `references/3d.md` | CSS 3D, Three.js in a composition, models, WebGL checklist |
| `references/assets.md` | Full asset catalogue (every class in kit.css, devices.css, wires.js) |
| `references/voice.md` | edge-tts, whisper, caption styles and timing rules |
| `references/reactivity.md` | Everything reacts to the voice: keyword → action, the six canonical scenes |
| `references/workflow.md` | Moved detail: defaults table, full-effort contract, command recipes, fit.js |
| `references/quality-bar.md` | The 24 quality rules in full (SKILL.md carries the short form) |
| `references/longform.md` | 1–10 min videos: chapters, 2.5 s rule, per-chapter render |
| `references/shot-recipes.md` | ~75 named shots: entrances, blur, zoom, popups, devices, 3D, transitions |
| `references/pipeline.md` | Full command reference, multi-shot concat, troubleshooting |
| `references/ecosystem.md` | When to use Hyperframes, pixelfx, video-shotcraft |

## Pitfalls

- **Non-deterministic frames** — `Math.random`, `Date.now`, CSS animations, late fonts. Fix before rendering twice.
- **Rendering before the shot list** — you will re-render three times.
- **Too long** — a 30 s reel rendered at 1080×1920 takes minutes. Prefer 8–12 s, or lower fps for drafts (`--fps 15 --width 540 --height 960`).
- **Text off the safe area** — reels crop the bottom ~250 px under the caption UI.
- **Audio longer than video** — pass `--audio` and let `-shortest` trim it, or trim the track first.
- **Animated every property** — pick one or two per element (position + opacity, or scale + blur).
- **Blur on everything** — blur is a depth cue; if everything is soft, nothing reads.
- **WebGL blank frames** — `preserveDrawingBuffer: true` is missing, or `window.__seek` got
  overwritten by the `Timeline` constructor (name the 3D seek, then wrap it — `references/3d.md`).
- **Font falls back mid-render** — the web font was not awaited in `window.__ready`; use
  `font-display: block` and a local file.
- **Same look every time** — spin the technique wheel in `references/brainstorm.md`; two new
  techniques per piece.
- **Device screen looks empty** — the `.k-screen` slot has no content; fill it with
  `Devices.html()` / `.image()` / `.video()`.
- **Video inside a device lags a frame** — the renderer already waits for the `seeked` event;
  with your own capture, wait for `seeked` + one `requestAnimationFrame` before the screenshot.
- **SFX files missing** — run `python3 scripts/sfx_fetch.py --out ./sfx` (the audio is not stored
  in the skill; skill files are text only).
