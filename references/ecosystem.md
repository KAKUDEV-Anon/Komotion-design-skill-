# The ecosystem — Hyperframes, pixelfx, video-shotcraft

Three open-source projects shaped this skill. Use them as references and, when the environment
allows, as tools. Details below reflect their public docs as of December 2026 — check the repo
README for the current version.

## Hyperframes — HTML → video

**What it is.** An Apache-2.0 framework and CLI for turning HTML compositions into deterministic
MP4. You author a scene as a self-contained HTML page; the renderer seeks each frame in headless
Chrome and encodes with FFmpeg. No React required.

- Repo: `github.com/heygen-com/hyperframes` · docs: `hyperframes.heygen.com`
- npm: `hyperframes` (CLI), `@hyperframes/core`, `@hyperframes/engine`, `@hyperframes/producer`,
  `@hyperframes/studio`, `@hyperframes/player`, `@hyperframes/shader-transitions`
- Requirements: **Node.js ≥ 22.19** and FFmpeg

```bash
npx hyperframes init my-video
cd my-video
npx hyperframes preview
npx hyperframes render -o output.mp4
```

**Its composition contract** — worth knowing even if you never install it:

```html
<div id="stage" data-composition-id="launch" data-start="0" data-width="1920" data-height="1080">
  <h1 id="title" class="clip" data-start="1" data-duration="4" data-track-index="1">Launch day</h1>
  <audio data-start="0" data-duration="6" data-track-index="2" data-volume="0.5" src="music.wav"></audio>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script>
  const tl = gsap.timeline({ paused: true });
  tl.from('#title', { opacity: 0, y: 40, duration: 0.8 }, 1);
  window.__timelines = window.__timelines || {};
  window.__timelines.launch = tl;
</script>
```

**When to use it.** If the environment has Node ≥ 22.19, `npx hyperframes` is the fastest route:
its CLI handles preview, linting, variables, audio mix and encoding. It also ships 150+ prebuilt
catalog blocks (lower thirds, social cards, shader transitions, device mockups).

**When not to.** On Node 20 (this sandbox's version) the CLI will not run. The bundled
`assets/engine.js` + `scripts/render.mjs` is a dependency-free stand-in that implements the same
idea: a paused, seekable timeline plus headless-Chrome frame capture and FFmpeg encoding.

## pixelfx — pixel-art effects as code

**What it is.** 244 pixel-art effects in 21 categories (fire, explosions, weather, UI, pickups,
transitions, critters, …), each a single dependency-free JS file in `src/fx/<category>/<name>.js`.
Effects draw into two buffers: **color** (pixels) and **light** (additive glow). Everything is
seeded, so frame N is identical on every run.

- Repo: `github.com/patch-gg/pixelfx` · install: `npm i github:patch-gg/pixelfx`
- Also ships a sprite-sheet exporter: `node tools/render.mjs ice/frost-nova --sheet`

```js
import { createFrame, clearFrame, createFx, composite } from "pixelfx";
import * as frostNova from "pixelfx/fx/ice/frost-nova";

const frame = createFrame(320, 180);
const img = new ImageData(320, 180);
const fx = createFx(frostNova, { x: 160, y: 140, seed: 7 });

function tick(dt) {
  fx.update(dt);
  clearFrame(frame);
  fx.draw(frame, "back");
  fx.draw(frame, "front");
  composite(frame, img.data, "#0b0b0f");
  ctx.putImageData(img, 0, 0);   // scale up with image-rendering: pixelated
}
```

**When to use it.** Any piece with a pixel-art or retro-game look: a game-style reel, a chiptune
promo, a "power-up" logo reveal, a pixel transition. Draw the effect into a `<canvas>` inside the
composition and call `fx.update(1/fps)` + redraw inside `window.__seek(t)` — since the effect is
seeded, it is deterministic and seeks correctly if you step it from `t = 0` each time (or better:
pre-render the effect to a sprite sheet and drive the frame index from `t`).

**Caveat.** Effects are simulated at 120 Hz with seeded randomness; to seek backwards you must
step from t=0. For a video composition, the clean route is: export the effect to a sprite sheet
(`tools/render.mjs <id> --sheet`), then pick `sheet[Math.floor(t * fps)]` inside `seek(t)`.

## video-shotcraft — the production method

**What it is.** An Apache-2.0 agent skill for cinematic product promos, built on Remotion.
It ships 124 shot recipe cards (150 shots) in 10 categories, a workflow
(capture → storyboard → animate → beat sync → sound design → frame QA → MP4), and a
browser-based "Motion Workbench" editor.

- Repo: `github.com/Vincentwei1021/video-shotcraft` · gallery: `vincentwei1021.github.io/video-shotcraft`
- Requirements: Node + npm, ffmpeg/ffprobe; Remotion downloads its own headless Chrome
- Remotion licence: free for individuals and companies up to 3 people; larger companies need a
  paid licence — check before shipping commercially.

**What to borrow from it (this is the valuable part):**

1. **The shot card format** — a named recipe with timing, easing and a build note. `shot-recipes.md`
   in this skill is written in that shape.
2. **The workflow order** — capture the real assets first, storyboard with named shots, animate,
   then beat-sync and sound-design, then QA every frame. Never animate before storyboarding.
3. **Beat sync as a step, not an afterthought** — `scripts/beats.py` is the lightweight version.
4. **Headless Linux notes** (they apply to any Chromium renderer):
   - low-core machines: `--concurrency=1`
   - use `chrome-headless-shell` rather than full Chrome for rendering
   - if the CDN is blocked, pass `--browser-executable=<path>`
5. **The "not a video generator" stance** — every frame is drawn by code from your own copy and
   assets, so the result is sharp, on-brand and editable.

**When not to use it.** It requires Remotion and a Node toolchain; on this sandbox (Node 20,
no Remotion licence) use the bundled pipeline instead and borrow only the method.

## Choosing between them

| Need | Use |
|---|---|
| Fastest route, Node ≥ 22 available | `npx hyperframes` |
| No Node toolchain, deterministic, fully local | `assets/engine.js` + `scripts/render.mjs` |
| Pixel-art / retro look | pixelfx effects or sprite sheets inside a composition |
| A product promo with a proven shot grammar | video-shotcraft's cards and workflow, re-implemented in this skill's pipeline |
