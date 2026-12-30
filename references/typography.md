# Typography, blur and surface

Everything here is CSS. The `k-` classes live in `assets/kit.css` — link it and use them.

## 1. Fonts

**Stacks that ship with the system** (no download, no waiting):

| Role | Stack |
|---|---|
| Display / UI | `"Inter", "Helvetica Neue", Arial, sans-serif` |
| Mono | `"JetBrains Mono", ui-monospace, "SF Mono", Menlo, monospace` |
| Editorial | `"Instrument Serif", Georgia, "Times New Roman", serif` |

**Adding a real font.** Two routes, both work in the renderer:

```bash
# A. local file (best: no network at render time)
curl -sL -o inter-var.woff2 "https://cdn.jsdelivr.net/npm/@fontsource-variable/inter@5.0.0/files/inter-latin-wght-normal.woff2"
```
```css
@font-face {
  font-family: "Inter";
  src: url("./inter-var.woff2") format("woff2");
  font-weight: 100 900;
  font-display: block;        /* block, not swap: a swap mid-render = wrong frames */
}
```

```html
<!-- B. CDN stylesheet (Chromium here can reach jsdelivr) -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/inter@5.0.0/index.css">
```

Always `await document.fonts.ready` in `window.__ready` — see SKILL.md.

**Font rules.** One family, two weights max. Display tracking −2…−4%. Never set body copy in a
display weight. Cap height of a headline ≥ 12% of frame height on 9:16.

## 2. Text blur in motion

Blur is a *depth* cue: it says "this is arriving from far away" or "this is leaving fast".
`blur` is a timeline key (px) — it interpolates like any number.

| Recipe | What it does | Code |
|---|---|---|
| **blur-in-focus** | text resolves out of blur | `tl.fromTo('#t', { opacity: 0, blur: 28, scale: 1.08 }, { opacity: 1, blur: 0, scale: 1 }, { start: 0.2, dur: 0.9, ease: 'outExpo' })` |
| **blur-out-exit** | text defocuses away | `tl.fromTo('#t', { opacity: 1, blur: 0 }, { opacity: 0, blur: 22, scale: 0.96 }, { start: 2.0, dur: 0.4, ease: 'inCubic' })` |
| **streak** | motion blur on a horizontal move | `tl.fromTo('#t', { x: -260, blur: 18 }, { x: 0, blur: 0 }, { start: 0, dur: 0.55, ease: 'outQuart' })` |
| **rack-focus** | A sharpens while B defocuses (depth swap) | two tracks, opposite blur, same start/dur |
| **blur-mask-reveal** | a word slides out from behind blur | mask wrapper `overflow:hidden` + `blur: 16 → 0` on the child, `y: 100% → 0` |
| **blur-impact** | 2-frame blur on the hit | `tl.keyframes('#t', [{ t: 1.0, blur: 0 }, { t: 1.04, blur: 14 }, { t: 1.16, blur: 0, ease: 'outCubic' }])` |
| **focus-pull-caption** | caption snaps sharp on the beat | `blur: 10 → 0` with `outExpo`, 0.25 s |

Rules: keep blur ≤ 30 px on type (more turns to mush); pair blur with `opacity` or `scale`,
never blur alone; blur on the way *out* should be faster than on the way *in*.

## 3. Text gradients

```css
.k-text-grad {                     /* already in kit.css */
  background: linear-gradient(100deg, #fff 0%, var(--accent) 45%, #00e5a0 100%);
  -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent;
}
```

**Animate a gradient.** `background-position` interpolates as a length — use a wide gradient
and slide it:

```css
#t { background: linear-gradient(100deg, #fff, #7c5cff, #00e5a0, #fff); background-size: 300% 100%; }
```
```js
tl.fromTo('#t', { backgroundPosition: '0% 50%' }, { backgroundPosition: '100% 50%' },
  { start: 0.2, dur: 2.4, ease: 'inOutCubic' });
```

**Image inside text** (text-as-mask): put the image on the element, clip to the glyphs —
```css
#t { background-image: url('./photo.jpg'); background-size: cover;
     -webkit-background-clip: text; color: transparent; }
```

**Sweep highlight:** a duplicate layer of the same text with a white gradient, clipped by a
moving mask (`clip-path: inset(0 100% 0 0)` → `inset(0 0 0 0)`).

## 4. Textures on type

| Effect | How |
|---|---|
| Grain | `.k-grain` overlay on top of the text layer (mix-blend-mode: overlay) |
| Outline | `.k-text-outline` — `-webkit-text-stroke: 2px` + transparent fill |
| Hard shadow | `.k-text-shadow` — two offset shadows, no blur |
| Glow | `.k-text-glow` — accent-coloured shadows at two radii |
| Halftone | `.k-halftone` overlay inside a `mask-image` of the text |
| Cut-out | text with `background-clip: text` over a `.k-bg-mesh` layer |
| Emboss | `text-shadow: 0 1px 0 #fff, 0 -1px 0 #000` (subtle, use once) |

Keep one texture per piece. Two textures on type reads as a mistake.

## 5. Type sizes on a 1080×1920 frame

| Role | Size | Class |
|---|---|---|
| Hero word | 160–220 px | `.k-h1` |
| Section head | 90–110 px | `.k-h2` |
| Sub head | 52–60 px | `.k-h3` |
| Body | 32–36 px | `.k-body` |
| Caption / kicker | 24–28 px, +0.2em tracking | `.k-caption` |
| Big number | 200–260 px, tabular-nums | `.k-number` |

Minimum readable size on a phone: **3% of frame height** (≈ 58 px on 9:16 for anything the
viewer must read). Captions 40–48 px at 1080 wide.

## 6. Layout rules

- Safe area on 9:16: **250 px top and bottom, 90 px sides** (`.k-safe`).
- Max 2 alignments per shot (left + centre, or centre only). Don't mix.
- Line length 18–28 characters for display, 45–60 for body.
- One accent word per headline — colour it, don't bold it.
- Baseline-lock multi-line headlines: `line-height: .92` on display, `1.4` on body.

## 7. Animated gradients

Three ways to move a gradient, all seekable:

**Slide** — a wide gradient moves across the element:
```css
#t { background-image: linear-gradient(100deg, #7c5cff, #00e5a0, #ffb800, #7c5cff);
     background-size: 300% 100%; }
```
```js
tl.fromTo('#t', { backgroundPosition: '0% 50%' }, { backgroundPosition: '100% 50%' },
  { start: 0.2, dur: 1.6, ease: 'inOutCubic' });
```

**Rotate** — a conic gradient spins through a custom property:
```css
#ring { background: conic-gradient(from var(--angle, 0deg), #7c5cff, #00e5a0, #ffb800, #7c5cff); }
```
```js
tl.fromTo('#ring', { '--angle': '0deg' }, { '--angle': '360deg' }, { start: 0, dur: 2.4, ease: 'linear' });
```

**Wipe** — a gradient-filled layer floods the box:
```js
tl.fromTo('#fill', { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' },
  { start: 0.4, dur: 0.6, ease: 'outQuart' });
```

Kit classes: `.k-grad-anim` (sliding fill), `.k-grad-soft` (subtle), `.k-grad-border` (gradient
ring — put a card inside), `.k-grad-halo` (blurred glow behind a card), `.k-grad-conic`,
`.k-grad-conic-text` (conic gradient inside the glyphs).

## 8. 3D text

**CSS extrusion** — no dependencies, renders in one pass:

```html
<div class="k-h1 k-text-3d">MOTION</div>
```
`.k-text-3d` stacks 12 text-shadows to fake an extrusion; variants: `.k-text-3d-accent`
(accent fill), `.k-text-3d-warm`, `.k-text-3d-deep`, `.k-text-3d-tilt` (rotateX/rotateY).

```js
// rises into place
tl.fromTo('#t', { y: 90, scale: 0.92, opacity: 0 }, { y: 0, scale: 1, opacity: 1 },
  { start: 0.2, dur: 0.8, ease: 'outExpo' });
// or turns toward the camera (needs a .k-scene parent for perspective)
tl.fromTo('#t', { rotateY: -40, rotateX: 12 }, { rotateY: 0, rotateX: 0 },
  { start: 0.2, dur: 0.9, ease: 'outExpo' });
```

**Gradient on 3D text** — combine `.k-text-3d` with a gradient fill:
```css
#t { background-image: linear-gradient(100deg, #fff, #7c5cff 55%, #00e5a0);
     -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
     background-size: 300% 100%; }
```
The extrusion (text-shadow) still draws behind the transparent glyphs — animate
`backgroundPosition` for a moving gradient on 3D type.

**Real geometry** — Three.js `TextGeometry` (see `references/3d.md`).

Rules: extrusion ≤ 12 px on a 1080-wide frame; keep one colour for the extrusion; don't rotate 3D
type more than ~35° or the glyphs start to shear.
