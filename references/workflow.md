# Workflow reference — the detail moved out of SKILL.md

SKILL.md holds the gates. This file holds the defaults, the full-effort contract and the
command recipes that go with them. Read it once at the start of a piece.

## The three things this skill makes

| Type | What it is | Typical length |
|---|---|---|
| Kinetic typography | Words are the design: staggered letters, masks, wipes, type-on | 3–10 s |
| Logo / brand animation | Mark + wordmark + tagline resolve into a lockup | 2–6 s |
| Social reel montage | 4–10 shots cut on the beat, captions, punch-ins, sound | 8–30 s |

## Defaults — the "better animation" preset

When the user gives no value, use these. They are tuned for the best-looking result, not the
fastest one.

| Setting | Default |
|---|---|
| Frame rate | 30 fps — **60 fps** when the piece is motion-heavy |
| Animation style | **2D + 3D massively used** — 3D on every hero object, 2D for type and layout |
| 3D type & styles | `Type3D` at depth 26–40, looks `accent` / `chrome` / `neon` / `gradient` + glow, hover on |
| Easing | named speed graphs only (`swift`, `snappy`, `settle`, `spring`) — never linear |
| Blur | 2–6 px on fast moves, 16–28 px on blur-in/out |
| Idle motion | every resting element floats / breathes / shimmers (`.k-anim-*`) |
| Reactivity | every sentence gets a visual (`keywords.json`); nothing static > 2.5 s |
| SFX | every popup, cut and transition gets a sound — no skips |
| Assets | ≥ 3 animation kinds, ≥ 2 popup boxes, ≥ 1 loader, ≥ 1 chart, ≥ 1 3D element, ≥ 2 lighting layers |
| No lead ball | retired — the eye is carried by a chip, a wire, a card or a snap zoom |
| Palette | high-contrast set, one hue family, accent once per shot |
| Captions | hero under 12 s, bottom above — word-timed, accent highlight |
| Voice | en-IN-PrabhatNeural, energetic (+10% / +4 Hz), pauses 0.15–0.25 s |
| QA | contact sheet every 3 s, stills at the hook and every cut, runtime lint |

## The full-effort contract

You are not finished until the reel is **complete, rendered, QA'd and delivered** — in one go,
without stopping to ask "shall I continue?".

1. **Every shot is built.** No placeholders, no `TODO`, no "shot 3 — same as shot 2". If the shot
   list has 7 shots, the timeline has 7 shots.
2. **The design pass happened.** Three concepts, a pick, and an asset manifest — in chat, before
   the composition. A reel built without it is a draft, not a delivery.
3. **Iterate until it passes.** Render → contact sheet → fix → re-render. Never deliver a draft
   you know is weak.
4. **Use the best option, not the fastest one.** `Type3D` presets for 3D type, speed graphs for
   every move, blur on fast moves, idle motion on everything, lighting stack on every shot.
5. **Ask everything first, then decide.** Run the full questionnaire. If the user does not answer
   a question, pick the default and say so — do not stop and wait twice.
6. **Check the checklist before you speak.** The QA list, the butter checklist, the slop detector
   and the hook score are gates, not suggestions.
7. **Deliver the file.** The finished MP4 goes to `/scratch/output/`, then one short summary.

If something cannot be done (a missing asset, a blocked network), say so in one line and build the
best version that does work — never silently drop it.

## Commands worth remembering

```bash
# what will this cost in time?
python3 scripts/estimate.py composition.html

# what is the reference doing? (cuts, pacing, palette)
python3 scripts/analyse_ref.py --in ref.mp4 --out ref_profile.json

# plan + timeline skeleton straight from the voice
python3 scripts/plan.py --voice voice.json --keywords keywords.json \
  --out plan.json --timeline timeline.json --skeleton composition.html

# the two lints — regex first, then the real DOM
python3 scripts/lint_motion.py composition.html --sfx sfx.json \
  --captions captions.json --voice voice.json --keywords keywords.json
node scripts/lint_runtime.mjs composition.html

# QA frames: every 3 s with the safe area drawn, then the frames around every cut
python3 scripts/contact_sheet.py --in out.mp4 --every 3 --safe-area --out sheet.png
python3 scripts/contact_sheet.py --in out.mp4 --cuts-from composition.html --out cuts.png

# master the audio: −14 LUFS, −1.5 dBTP ceiling, measured and verified
python3 scripts/sfx_mix.py --in out.mp4 --out final.mp4 --sfx-dir ./sfx --cues sfx.json

# three variants from one composition (palette + hook swap)
python3 scripts/variants.py --composition reel.html --out-dir variants \
  --palettes "k-pal-royal,k-pal-noir,k-pal-moss" --replace "old hook=new hook" --render

# several scripts through the mechanical half of the pipeline at once
python3 scripts/batch.py --scripts hook-a.txt hook-b.txt --out-dir shorts

# duck the music bed under the voice while mixing
python3 scripts/sfx_mix.py --in out.mp4 --out final.mp4 --sfx-dir ./sfx --cues sfx.json \
  --bed track.mp3 --bed-level 0.35 --duck-with voice.mp3
```

## Text that has to fit

```html
<script src="./fit.js"></script>
<h1 data-fit data-max-lines="2" style="width:900px">Your headline</h1>
```
```js
Fit.run();          // binary-searches the largest font size that still fits
Fit.check();        // lists the ones that could not fit at the minimum — fix those
```

`Fit` marks an element `data-fits="false"` when it cannot fit even at the minimum size; the
runtime lint fails on that, so an unreadable 28 px title never ships.
