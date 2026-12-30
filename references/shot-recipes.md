# Shot recipes

Named shots, adapted from the motion vocabulary of modern product films. Each one is a
buildable pattern in HTML/CSS with the timeline engine. Timings assume 30 fps.

## Opening & brand

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **text-as-mask** | The image or video shows through the letters of the title | 0.8–1.4 s | `background-clip: text` on a huge heading, image behind; animate the mask scale 1.15 → 1 |
| **assemble-then-type-flyin** | Textless shells fly in from all directions, then characters arrive from 3D space | 1.2–1.8 s | containers: `rotate` + `translate3d` from off-frame, `outExpo`; then per-char `rotateY` 90 → 0, 20 ms stagger |
| **card-flock-tumble** | A flock of cards becomes the headline | 0.9–1.4 s | 6–10 cards, each `rotate` ±40°, `y` ±200 px, `outBack`; on the last 0.3 s the cards collapse to a line |
| **logo-mask-reveal** | The mark is revealed by a moving mask | 0.6–1.0 s | parent `overflow:hidden`, child `y: 100% → 0`, `outExpo` |
| **draw-on** | A line/wordmark draws itself | 0.8–1.2 s | SVG `stroke-dasharray` + `stroke-dashoffset` animated by the timeline |
| **blur-in-focus** | Element resolves out of blur | 0.5–0.8 s | `blur: 24 → 0`, `opacity: 0 → 1`, `scale: 1.06 → 1` |
| **split-flap** | Split-flap board resolves letters | 0.9–1.5 s | per-letter `rotateX` flip, 25 ms stagger |
| **counter-roll** | A number rolls up to its final value | 0.6–1.2 s | compute the number from `t` inside the timeline (or a keyframe on a CSS var) |

## Typography

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **flying-words** | A tunnel of words resolves into the motto | 0.8–1.2 s | 6–10 words at `scale` 4 → 1, `blur` 20 → 0, staggered, last one holds |
| **line-by-line-rise** | Lines rise from behind a mask, one after another | 0.5–0.9 s | each line in an `overflow:hidden` wrapper, `y: 110% → 0`, 60 ms stagger |
| **highlight-wipe** | An accent block wipes behind a word | 0.3–0.5 s | pseudo-element `scaleX: 0 → 1`, `outQuart`, then the text recolours |
| **type-on** | Characters appear one by one | 0.6–1.2 s | per-char `opacity` 0 → 1, 30 ms stagger, `steps`-like feel |
| **tracking-close** | A wide word tightens into place | 0.5–0.8 s | `letterSpacing` from `0.4em` → `-0.03em`, `outExpo` |
| **outline-to-fill** | Hollow type fills in | 0.4–0.7 s | `-webkit-text-stroke` + a clipped colour layer wiping in |
| **word-swap-roll** | One word is replaced by another in a slot | 0.3 s per swap | a vertical strip of words, `y` jumps per swap, `inOutCubic` |

## UI, cards, data

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **card-stack** | A fan of cards deals into place | 0.8–1.2 s | 5–8 cards, each `rotate` ±12° → 0, `x` ±300 → 0, 50 ms stagger |
| **card-lift** | A card lifts, scales and shadows | 0.3–0.5 s | `scale` 1 → 1.04, `y` −12, `box-shadow` via `filter: drop-shadow` (or `box-shadow` numeric interpolation) |
| **exploded-view** | The UI tilts and comes apart into layers | 1.0–1.6 s | parent `perspective: 1200px`, children `translateZ` 0 → 120 px + `rotateX` 12° |
| **axis-rescale-shock** | A spike breaks the chart's axis | 0.8–1.2 s | bar `scaleY` 0 → 1.15 with a 2-frame overshoot, then settle to 1 |
| **spotlight-sweep** | A stage light finds the title | 0.9–1.4 s | a radial-gradient overlay with `--x` animated, or `mask-image` moving |
| **punch-in** | The whole shot jumps 6–12% on the beat | 4–8 frames | `#stage` `scale` 1 → 1.08 → 1, `outExpo` / `inOutQuad` |

## Transitions

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **whip-pan-cut** | Camera whips and the next shot lands | 0.25–0.4 s | shot A `x: 0 → -120%`, shot B `x: 120% → 0`, `inOutQuart` |
| **mask-wipe** | An accent shape wipes across to reveal | 0.3–0.5 s | full-bleed block `scaleX` 0 → 1 then the next scene under it |
| **match-cut-zoom** | A shape in A becomes the same shape in B | 0.4–0.6 s | both scale the same element to fill the frame |
| **paparazzi-flash** | Three flashes, three crops, one number | 0.6–0.9 s | white overlay `opacity` 0 → 1 → 0 at 0.06 s each, crop changes under it |
| **glitch-cut** | A 2–3 frame RGB split glitch | 3–5 frames | duplicate element, `translateX` ±8 px, `mix-blend-mode: screen`, `#ff0040` / `#00f0ff` |
| **iris** | Circular mask closes then opens | 0.4–0.6 s | `clip-path: circle(r% at 50% 50%)`, `r` 150 → 0 → 150 |

## Rhythm

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **beat-caption** | Captions punch in on each beat | per beat | caption `scale` 0.9 → 1 with `outBack` on each beat frame |
| **digit-roll** | Numbers roll on a beat | 0.2–0.4 s per beat | keyframe the number value per beat |
| **strobe-type** | Three words, one per beat, hard cut | 0.3 s each | `at()` toggles `opacity` 1/0, no easing |

## Blur & focus

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **blur-in-focus** | A word resolves out of blur | 0.6–1.0 s | `from { opacity: 0, blur: 28, scale: 1.08 } → { opacity: 1, blur: 0, scale: 1 }`, `outExpo` |
| **blur-out-exit** | Defocuses away on the way out | 0.3–0.5 s | `to { opacity: 0, blur: 22, scale: 0.96 }`, `inCubic` |
| **streak** | Motion blur on a fast horizontal move | 0.4–0.6 s | `from { x: -260, blur: 18 } → { x: 0, blur: 0 }`, `outQuart` |
| **rack-focus** | A sharpens while B defocuses | 0.6–0.9 s | two tracks, opposite `blur`, same start and dur |
| **blur-mask-reveal** | Text slides out of a mask, blurring in | 0.5–0.8 s | `overflow:hidden` wrapper, child `y: 100% → 0` + `blur: 16 → 0` |
| **blur-impact** | Two-frame blur on the hit | 3–5 frames | keyframes: `blur 0 → 14 → 0` across the beat |
| **focus-pull-caption** | Caption snaps sharp on the beat | 0.2–0.3 s | `blur: 10 → 0`, `outExpo`, start on the beat frame |

Blur ≤ 30 px on type. Always pair blur with opacity or scale — never blur alone.

## Zoom

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **push-in** | Slow camera push | whole shot | `#stage` or the scene wrapper `scale: 1 → 1.06`, `linear` |
| **pull-out** | Start tight, reveal the whole thing | 0.8–1.4 s | `scale: 1.4 → 1`, `outExpo` |
| **crash-zoom** | Hard fast push with blur | 0.2–0.3 s | `scale: 1 → 1.9`, `inExpo`, `blur: 0 → 18` on the way |
| **zoom-through** | Push through an element into the next shot | 0.3–0.5 s | element `scale: 1 → 4`, `opacity → 0` at the end, cut on the peak |
| **dolly-zoom** | Subject holds, background breathes | 0.6–1.0 s | subject `scale` one way, background the other (or `perspective` change) |
| **scale-pop** | Element pops in with overshoot | 0.3–0.5 s | `scale: 0.6 → 1`, `outBack`, with `opacity 0 → 1` in the first 30% |
| **punch-in** | 6–12% jolt on the beat | 4–8 frames | `scale: 1 → 1.1 → 1`, `outExpo` then `inOutQuad` |
| **parallax-zoom** | Layers scale at different rates | whole shot | 3 layers, `scale` 1.0 / 1.08 / 1.18 over the same duration |

Zoom from the centre unless there is a subject — then set `transform-origin` on it.

## Popup blocks

Blocks that appear — the "UI pops up" vocabulary. Each is a `div` from `kit.css`.

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **badge-pop** | A badge punches in and settles | 0.35–0.5 s | `.k-badge`, `scale: 0.2 → 1`, `rotate: -20 → 0`, `outBack`; `opacity` on the first 20% |
| **card-pop** | A card pops up from below with a tilt | 0.45–0.6 s | `.k-card`, `y: 120 → 0`, `rotateX: 14 → 0`, `scale: 0.94 → 1`, `outExpo` |
| **toast-slide** | Toast slides in from the side, holds, leaves | 0.4 in / 0.3 out | `.k-toast`, `x: 120% → 0` `outExpo`; exit `x: 0 → 120%` `inCubic` |
| **callout-point** | Callout box + arrow points at a detail | 0.4–0.6 s | `.k-callout`, `scale: 0.8 → 1`, `y: 20 → 0`, `outBack`; arrow draws on after |
| **sticker-slap** | A sticker slaps on and squashes | 0.3–0.4 s | `.k-sticker`, `scale: 1.6 → 1`, `rotate: 12 → -4`, `outBack`, then 2-frame squash |
| **pill-tag** | A pill tag wipes in beside a word | 0.3–0.5 s | `.k-pill`, `clip-path: inset(0 100% 0 0)` → `inset(0 0 0 0)`, `outQuart` |
| **notification-stack** | Toasts stack up one after another | 0.25 s each | 3–5 `.k-toast`, 80 ms stagger, each `x: 120% → 0` |
| **tooltip-rise** | Tooltip rises from a cursor | 0.25–0.4 s | `.k-callout`, `y: 16 → 0`, `scale: 0.9 → 1`, `outBack`, `opacity` |
| **stat-count** | A `.k-stat` block counts and lands | 0.8–1.2 s | block `y: 30 → 0`, `outExpo`; number keyframed per beat |

A popup that arrives from nowhere is noise. Give it a source: a cursor, a card, a beat, an edge.

## 3D

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **cube-turn** | A CSS cube turns to show a face | 0.5–0.8 s | `.k-cube` inside `.k-scene`, `rotateY: 0 → 90`, `inOutCubic` |
| **flip-card** | Card flips to its back | 0.4–0.6 s | `rotateY: 0 → 180`, `inOutQuart`, `backface-visibility: hidden` on both faces |
| **exploded-layers** | The UI tilts and separates | 1.0–1.6 s | parent `rotateX: 0 → 14`; children `z: 0 → 40 / 80 / 120`, stagger 60 ms |
| **tilt-float** | A card floats in 3D space | whole shot | `rotateX: 6 → -6`, `rotateY: -8 → 8`, `linear` loop |
| **orbit-object** | A Three.js object turns under a fixed light | whole shot | `mesh.rotation.y = t * 0.9` inside `seek(t)` — see `references/3d.md` |
| **camera-push-3d** | Real camera move in WebGL | 1–2 s | `camera.position.z = 6 - t * 0.8` inside `seek(t)` |

## Text treatments

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **gradient-sweep** | A gradient slides across the glyphs | 0.8–1.5 s | `.k-text-grad` + wide `background-size`, animate `backgroundPosition` |
| **highlight-sweep** | A light band crosses the headline | 0.4–0.6 s | duplicate layer with a white gradient, clipped by a moving `clip-path` |
| **outline-to-fill** | Hollow type floods with colour | 0.4–0.7 s | `.k-text-outline` + a filled copy clipped by `inset(0 0 0 0)` wipe |
| **weight-morph** | Hairline → black as it lands | 0.4–0.6 s | variable font, animate `font-variation-settings: 'wght' 200 → 800` |
| **tracking-close** | Wide word tightens into place | 0.5–0.8 s | `letterSpacing: '0.4em' → '-0.03em'`, `outExpo` |
| **word-swap-roll** | One word replaced by another in a slot | 0.3 s per swap | vertical word strip, `y` jumps per swap, `inOutCubic` |

Details and CSS for all of these: `references/typography.md`.

## Lines

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **rule-draw** | a hairline rule draws left → right | 0.4–0.7 s | `.k-line.k-line-h`, `scaleX: 0 → 1`, `outQuart` |
| **rule-draw-v** | a vertical rule draws downward | 0.4–0.7 s | `.k-line.k-line-v`, `scaleY: 0 → 1`, `outQuart` |
| **underline-sweep** | underline grows under a word on the beat | 0.25–0.4 s | `.k-line-h`, `scaleX: 0 → 1`, `outExpo`, origin left |
| **divider-wipe** | full-width divider between two blocks | 0.5–0.8 s | `.k-line-rule`, `scaleX: 0 → 1` |
| **line-pop** | a bar slams in and settles | 0.2–0.3 s | `scaleX: 1.4 → 1`, `opacity: 0 → 1`, `outBack` |
| **progress-bar** | a line fills to a value | 0.6–1.2 s | `scaleX: 0 → 0.72`, `inOutCubic`; label lands after |
| **marching-line** | dashed line marches along | whole shot | repeating-linear-gradient on the line, animate `backgroundPosition` `linear` |
| **beam** | a glowing line shoots across | 0.3–0.5 s | `.k-line-glow`, `scaleX: 0 → 1`, `outExpo` |

## Connectors — lines that join boxes, popups, 3D boxes and 3D popups

`assets/wires.js` draws SVG connectors between live elements. It re-routes on every seek, so a
wire stays attached while its boxes move, scale or flip.

```html
<script src="./wires.js"></script>
```
```js
const wires = new WireLayer();                       // creates <svg class="k-wires"> in #stage
wires.link('#cardA', '#cardB', { style: 'elbow', arrow: true, dots: true, draw: [0.9, 0.45] });
wires.link('#cardB', '#popupC', { style: 'curve', bend: 0.2, draw: [1.35, 0.4] });
wires.link('#cardA', { x: () => 520, y: () => 900 }, { style: 'straight', dash: '10 10' });
wires.attach(tl);                                    // re-route after every seek
```

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **wire-straight** | line from box A to box B | 0.3–0.5 s | `style: 'straight'`, `arrow: true` |
| **wire-elbow** | orthogonal connector, rounded corners | 0.4–0.6 s | `style: 'elbow'` (default) or `'elbow-v'` |
| **wire-curve** | curved connector | 0.4–0.6 s | `style: 'curve'`, `bend: 0.25` |
| **wire-dotted** | dashed connector | 0.3–0.5 s | `dash: '10 10'` |
| **wire-to-3d** | line to a 3D object or 3D popup | 0.4–0.6 s | endpoint `{ x: () => …, y: () => … }` — from `obj.getWorldPosition().project(camera)` for WebGL, or a selector for a CSS-3D element |
| **wire-chain** | A → B → C chained | stagger 80 ms | three links with staggered `draw` |
| **wire-label** | wire with a pill riding its midpoint | 0.4–0.6 s | a `.k-pill` positioned by `{ x: () => (a.x + b.x) / 2, … }` |
| **wire-grow** | wire draws while its boxes scale in | 0.5–0.8 s | start the `draw` 0.1 s after the boxes' entrance |

Anchors: `fromSide` / `toSide` = `'top' | 'right' | 'bottom' | 'left'`; auto-picked from the
relative position when omitted. `gap` pushes the endpoints off the box edge.

## Gradient animation

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **gradient-slide** | linear gradient slides across a box | 1.0–2.0 s | `.k-grad-anim`, `backgroundPosition: '0% 50%' → '100% 50%'` |
| **gradient-text-slide** | same, on the glyphs | 1.0–2.0 s | `.k-text-grad` + `background-size: 300% 100%`, animate `backgroundPosition` |
| **gradient-rotate** | conic gradient spins | whole shot | `.k-grad-conic`, `'--angle': '0deg' → '360deg'`, `linear` |
| **gradient-border-run** | gradient travels around a card border | 1.0–2.0 s | `.k-grad-border` + `backgroundPosition` |
| **gradient-halo-pulse** | halo breathes behind a card | 0.8–1.4 s | `.k-grad-halo`, `opacity: .45 → .9`, `scale: 1 → 1.06` |
| **gradient-fill-sweep** | a box floods with a gradient wipe | 0.5–0.8 s | overlay `.k-grad-anim`, `clip-path: inset(0 100% 0 0) → inset(0 0 0 0)` |
| **gradient-popup** | popup card with a live gradient border | 0.4–0.6 s | `.k-grad-border` wrapping `.k-card` |

`backgroundPosition` interpolates as a length string, so `fromTo(el, { backgroundPosition: '0% 50%' }, { backgroundPosition: '100% 50%' }, …)` works. `--angle` is a custom property — the engine writes it with `setProperty`.

## 3D text

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **text-extrude-in** | extruded type rises into place | 0.6–0.9 s | `.k-text-3d`, `y: 90 → 0`, `scale: 0.92 → 1`, `outExpo` |
| **text-3d-turn** | 3D type turns toward the camera | 0.6–1.0 s | `rotateY: -40 → 0`, `rotateX: 12 → 0`, `outExpo` |
| **text-3d-press** | 3D type flattens on the hit | 0.3–0.5 s | `rotateY: 0`, `rotateX: 0` from a tilted start |
| **text-3d-tilt** | static tilted extrusion | whole shot | `.k-text-3d-tilt` inside `.k-scene` |
| **text-3d-accent** | accent-coloured extrusion | — | `.k-text-3d.k-text-3d-accent` |
| **text-3d-webgl** | real extruded geometry in Three.js | whole shot | `TextGeometry` + `ExtrudeGeometry`, see `references/3d.md` |

## Device mockups (phone · tablet · laptop · monitor · watch · browser)

A device is a `.k-device` with a `.k-screen` slot inside — put any HTML, image or video in the
slot (see `assets/devices.css` + `devices.js`). They animate like any other block.

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **device-pop** | the device pops up into frame | 0.5–0.8 s | `scale: .6 → 1`, `y: 200 → 0`, `opacity: 0 → 1`, `outExpo` |
| **device-rise** | rises from below with a tilt | 0.6–0.9 s | `y: 300 → 0`, `rotateX: 18 → 0`, `outExpo` |
| **device-float** | floats in 3D space | whole shot | `rotateX: 6 → -6`, `rotateY: -8 → 8`, `linear` |
| **device-zoom-in** | push into the screen | 0.6–1.0 s | `scale: 1 → 1.8`, `transform-origin` on the screen centre, `inOutCubic` |
| **device-screen-swap** | the display changes on the beat | per beat | two stacked `.k-screen`s, cross-fade `opacity` on the beat |
| **device-video** | the topic plays inside the screen | whole shot | `Devices.video('#laptop', './clip.mp4')` + `Devices.attach(tl)` |
| **device-stack** | phone + tablet + laptop fan in | 0.8–1.2 s | three devices, 80 ms stagger, `outExpo` |
| **device-wire** | a wire points at the device screen | 0.4–0.6 s | `wires.link('#card', '#phone .k-screen', { arrow: true })` |
| **device-sheen** | a light sweep across the glass | 0.5–0.8 s | `.k-sheen` overlay inside the device, `x: -120% → 120%` |

```js
Devices.html('#phone', '<h1>Your topic</h1>');
Devices.video('#laptop', './clip.mp4', { start: 0, speed: 1 });
Devices.attach(tl);
tl.fromTo('#phone', { scale: .6, y: 200, opacity: 0 }, { scale: 1, y: 0, opacity: 1 },
  { start: .2, dur: .8, ease: 'outExpo' });
```

## 3D text — animated

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **text-3d-spin** | 3D type turns on Y | 0.8–1.4 s | `rotateY: -90 → 0`, `outExpo` |
| **text-3d-press** | 3D type flattens on the hit | 0.3–0.5 s | `rotateX: 24 → 0`, `outExpo` |
| **text-3d-wave** | per-letter 3D wave | whole shot | per-letter `rotateX` from `Math.sin(t * 3 + i * 0.5) * 12` in an `onSeek` hook |
| **text-3d-type-on** | letters land one by one in 3D | 0.6–1.2 s | per-letter `rotateX: 90 → 0`, `y: 40 → 0`, 40 ms stagger |
| **text-3d-track** | letters tighten in depth | 0.5–0.8 s | `letterSpacing: '0.3em' → '-0.03em'`, `outExpo` |
| **text-3d-depth** | extrusion grows | 0.5–0.8 s | animate `scale` 0.94 → 1 with a `y` drift, or Three.js `height` |

```js
// per-letter 3D wave, deterministic
const letters = [...document.querySelectorAll('#t span')];
tl.onSeek((t) => letters.forEach((el, i) => {
  el.style.transform = `rotateX(${Math.sin(t * 3 + i * 0.5) * 12}deg)`;
}));
```

## Hover and float — 3D text that is alive

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **text-3d-hover** | 3D type floats in place | whole shot | `onSeek`: `y = sin(t*2.2)*14`, `rotateX = sin(t*1.7)*6`, `rotateY = cos(t*1.3)*6` |
| **text-3d-orbit** | slow yaw around the vertical | whole shot | `rotateY = sin(t*1.1)*16`, `rotateX: 8` fixed |
| **text-3d-breathe** | scale + glow pulse | 2.4 s loop | `scale: 1 → 1.03 → 1`, glow `opacity: .6 → 1` |
| **text-3d-float-in** | hovers in from below | 0.8–1.1 s | `y: 120 → 0` `outExpo`, then the hover hook takes over |
| **text-3d-shadow-follow** | extrusion tracks the hover | whole shot | same sine on a second copy offset by 10 px |

```js
// hover — deterministic, no rAF, no random
tl.onSeek((t) => {
  el.style.transform =
    `translateY(${Math.sin(t * 2.2) * 14}px) rotateX(${Math.sin(t * 1.7) * 6}deg) rotateY(${Math.cos(t * 1.3) * 6}deg)`;
});
```

Keep the amplitude small: 10–16 px and 4–8°. Bigger reads as wobble.

## Snap zoom — sudden, subject-led

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **snap-in** | hard zoom into the subject | 0.12–0.2 s | `scale: 1 → 1.35`, `inExpo`, then hold |
| **snap-out** | hard zoom out to reveal | 0.14–0.22 s | `scale: 1.35 → 1`, `outExpo` |
| **snap-pulse** | punch on the beat | 4–6 frames | `scale: 1 → 1.14 → 1` |
| **snap-focus** | zoom to a detail and back | 0.3 s + 0.3 s | two keys, `transform-origin` on the detail |
| **snap-through** | zoom past 2.5× into the next shot | 0.18 s | `scale: 1 → 3`, `blur: 0 → 14`, cut on the peak |
| **snap-whip** | zoom + travel | 0.2 s | `scale: 1 → 1.2`, `x: 0 → -40%` |

Rules: a snap zoom is **0.12–0.22 s** with `inExpo`/`outExpo`, its `transform-origin` is on the
subject (never the frame centre unless the subject is centred), and there is at most one per
1.5 s. Pair it with `pop-blip` or `impact-hit` from the SFX pack.

```js
tl.keyframes('#zoom', [
  { t: 2.28, scale: 1 },
  { t: 2.36, scale: 1.35, ease: 'outExpo' },
  { t: 2.70, scale: 1, ease: 'inOutCubic' }
]);
```

## ~~Ball~~ — retired, do not use

The lead ball is retired and `.k-ball*` no longer exists in `kit.css`. To carry the eye across
shots, use a **chip** (`.k-pill` / `.k-float-chip`), a **wire** (`wires.js`), a **card move**, or a
**snap zoom** — they read as design instead of decoration.

## Card moves — tilt, squash, select (2D and 3D)

The card is the base shape: corner 1 top-left, 2 top-right, 3 bottom-right, 4 bottom-left.
See `references/animation-styles.md` for the full system.

| Recipe | What it is | Timing | How |
|---|---|---|---|
| **card-tilt** | corner 3 lifts, corner 1 drops | 0.4–0.7 s | `skewY: -5 → 0`, `rotate: -2 → 0`, `settle` (`.k-card-tilt`) |
| **card-tilt-3d** | the same lean in 3D | 0.5–0.8 s | `rotateX: 8 → 0`, `rotateY: -10 → 0`, `settle` |
| **card-squash** | wide + flat, release, spring back | 0.5–0.8 s | keyframes below, `spring` on the release |
| **card-drop** | falls, squashes on contact, springs up | 0.6–0.9 s | `y: -60 → 0` `heavy`, then squash, then `spring` |
| **text-select** | dashed box + four handles appear on a word | 0.3–0.5 s | `.k-select`, `scale: .9 → 1`, handles pop in 30 ms apart |
| **select-expand** | handles 2 & 3 stretch to reveal the long form | 0.5–0.9 s | `.k-select-box` `scaleX: 1 → N`, long text `clip-path` opens |
| **shine** | light sweep across a card | 0.5–0.8 s | `.k-sheen` child, `x: -120% → 120%`, `smooth` |
| **popup-zoom-flow** | zoom in → type → zoom out to the result | 0.4 s in, 0.5 s out | stage `scale: 1 → 1.6` (origin on the popup), type-on, `scale → 1` |
| **idle-float** | nothing sits still | whole shot | `.k-anim-float` / `.k-anim-breathe` on the resting elements |

```js
// squash and spring back
tl.keyframes('#card', [
  { t: 1.00, scaleX: 1,    scaleY: 1 },
  { t: 1.12, scaleX: 1.22, scaleY: 0.72, ease: 'inQuad' },
  { t: 1.62, scaleX: 1,    scaleY: 1,    ease: 'spring' }
]);
```

```html
<!-- text select: short form, then stretch to the long form -->
<div class="k-select" id="sel">
  HTML
  <span class="k-handle k-h-tl"></span><span class="k-handle k-h-tr"></span>
  <span class="k-handle k-h-br"></span><span class="k-handle k-h-bl"></span>
</div>
<div class="k-select-mask" id="long">HyperText Markup Language is HTML</div>
```
```js
tl.fromTo('#long', { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' },
  { start: 1.2, dur: .6, ease: 'snappy' });
```

## How to use a recipe

1. Copy the recipe's pattern into the composition (a `div` + a `fromTo`/`keyframes` call).
2. Pick the ease from the timing table in `motion-craft.md`.
3. Keep the recipe's timing as given, then adjust ±20% to the track.
4. One recipe per shot. Two recipes in a shot means two shots.
