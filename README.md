# Komotion-design-skill

A motion-design skill for AI coding agents. You describe the piece — a brief, a script or a
storyboard — and the agent builds it as a single HTML composition and renders a finished MP4
frame by frame through headless Chromium and FFmpeg.

Kinetic typography · logo and brand animation · beat-synced social reels.

No framework, no install beyond a browser and FFmpeg: the whole look is HTML, CSS and a small
timeline engine.

## Previews

Two reels made with this skill:

| Preview | Length | Format | File |
|---|---|---|---|
| [![Spoxu reel](previews/spoxu-reel-9s.jpg)](previews/spoxu-reel-9s.mp4) **Spoxu reel** — 9 s, 1080×1920, 30 fps, word-timed captions | 9 s | 9:16 | [`previews/spoxu-reel-9s.mp4`](previews/spoxu-reel-9s.mp4) |
| [![Legal hacking](previews/legal-hacking-60s.jpg)](previews/legal-hacking-60s.mp4) **Legal hacking** — 60 s, 720×1280, 30 fps, Hinglish voiceover | 60 s | 9:16 | [`previews/legal-hacking-60s.mp4`](previews/legal-hacking-60s.mp4) |

## What's in the box

| | |
|---|---|
| **Timeline engine** | `assets/engine.js` — zero dependencies, named speed graphs (`swift` `snappy` `smooth` `heavy` `settle` `spring`), `tl.seek(t)` |
| **Asset kit** | `assets/kit.css` — 30 palettes, 3D type, cards, popups, charts, devices, lighting, textures |
| **Moves API** | `assets/moves.js` — `Moves.add(tl, '#card', 'stamp')` — 19 entrances, 5 exits, 5 transitions, one line each |
| **3D type** | `assets/type3d.*` — layered extrusion, 8 looks |
| **Motion extras** | `assets/anim.css` — 50 animation utilities, 50 loaders, liquid glass, 3D buttons, page transitions |
| **Captions** | `assets/captions.js` — word-timed from the voice, three styles |
| **Reactivity** | `assets/keywords.json` — 1,289 keyword → action rules; every spoken word fires a visual |
| **Scripts** | `scripts/` — TTS, captions, shot plan, renderer, linters, contact sheet, SFX mix, variants, batch |
| **Guides** | `references/` — 17 references: motion craft, design system, typography, lighting, hooks, long-form, pipeline, shot recipes… |
| **Reference reel** | `assets/golden-reel.html` — the lint-clean example of every rule |

## Quickstart

Requirements: Python 3.10+, Node 20+ with `puppeteer-core`, Chromium, FFmpeg.

```bash
# 1 — copy the kit into your project
cp <skill>/assets/engine.js  ./engine.js
cp <skill>/assets/kit.css    ./kit.css
cp <skill>/assets/anim.css   ./anim.css
cp <skill>/assets/anim.js    ./anim.js
cp <skill>/assets/moves.js   ./moves.js
cp <skill>/assets/moves.css  ./moves.css
cp <skill>/assets/type3d.css ./type3d.css
cp <skill>/assets/type3d.js  ./type3d.js
cp <skill>/assets/starter.html ./composition.html

# 2 — edit composition.html, then

# 3 — lint, render, QA
python3 <skill>/scripts/lint_motion.py composition.html --sfx sfx.json
node    <skill>/scripts/lint_runtime.mjs composition.html
node    <skill>/scripts/render.mjs composition.html -o reel.mp4 --fps 30 --width 1080 --height 1920 --duration 8
python3 <skill>/scripts/contact_sheet.py --in reel.mp4 --every 3 --safe-area --out sheet.png
```

With a voiceover:

```bash
python3 scripts/tts.py script.txt --out voice.mp3 --json voice.json --voice en-IN-PrabhatNeural
python3 scripts/captions.py --voice voice.json --out captions.json --style hero
python3 scripts/plan.py --voice voice.json --keywords keywords.json --out plan.json \
  --timeline timeline.json --skeleton composition.html
python3 scripts/sfx_fetch.py --out ./sfx        # 16 CC0 sound effects
python3 scripts/sfx_mix.py --in reel.mp4 --out final.mp4 --sfx-dir ./sfx --cues sfx.json
```

`tts.py` needs `pip install edge-tts`; `captions.py --whisper` needs `pip install faster-whisper`;
`contact_sheet.py` needs Pillow.

## The rules it enforces

The skill is opinionated on purpose — it ships two linters and a reference reel, and refuses to
render past them:

- **A speed graph on every move** — `linear` is banned on entrances, exits and travel.
- **Tight durations** — entrance 0.25–0.6 s, exit 0.2–0.35 s, stagger 20–40 ms.
- **Nothing sits still** — every resting element carries a `.k-anim-*` class.
- **One transform owner per element** — the timeline, or a CSS animation on a wrapper, never both.
- **Colour comes from the palette class** — 30 presets, no hard-coded hex; glows use `var(--accent)`.
- **Assets are used** — ≥ 3 animation kinds, ≥ 3 popups, ≥ 2 text-in-a-box, a loader, a chart, a 3D element, ≥ 2 lighting layers.
- **Every popup, cut and transition has a sound** — and no cue without an event.
- **Safe area, 40 px type floor, no orphan caption line** — checked in the real DOM by `lint_runtime.mjs`.

`scripts/lint_motion.py` checks the composition source; `scripts/lint_runtime.mjs` loads the page
and checks the rendered geometry (out of frame, safe area, fit, contrast, animation conflicts).

## Layout

```
SKILL.md                 the agent-facing instructions and locked rules
CREDITS.md               third-party licences and sources
assets/                  engine, kit, moves, type3d, devices, wires, captions, reactivity, keywords, showcase, golden reel
scripts/                 tts, captions, plan, batch, render, lint_motion, lint_runtime, contact_sheet, estimate, analyse_ref, variants, beats, sfx_fetch, sfx_mix, hook_score, gen_keywords
references/              16 guides: motion-craft, design-system, typography, lighting, 3d, voice, hooks, brainstorm, reactivity, longform, shot-recipes, pipeline, workflow, quality-bar, assets, ecosystem
sfx/                     cue sheet for the 16 CC0 sound effects (audio is fetched, not stored)
previews/                two reels made with the skill, with poster frames
```

## Licence

MIT — see [LICENSE](LICENSE). Third-party components (fonts, the CC0 sound pack, three.js,
referenced projects) are listed in [CREDITS.md](CREDITS.md).
