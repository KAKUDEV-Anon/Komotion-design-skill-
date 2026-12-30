# Lighting, glow and shaders

Flat colour is the fastest way to look cheap. Every piece needs a light source, a glow on the
thing that matters, and contrast that survives a phone screen.

## 1. The lighting stack (put these on the stage, back to front)

| Layer | Class | What it does |
|---|---|---|
| Background | `.k-bg-mesh` / `.k-bg-aurora` / `.k-bg-spot` | the ambient colour field |
| Key light | `.k-light-key` | soft white light from the top edge |
| Rim light | `.k-light-rim` | colour kicker from the bottom corners |
| Cone | `.k-light-cone` | a hard light shaft (one per piece) |
| Bloom | `.k-bloom` | screen-blended glow behind the focal point |
| Caustic | `.k-caustic` | slow moving colour wash (shader-ish) |
| Texture | `.k-grain` / `.k-halftone` | keeps gradients from banding |
| Vignette | `.k-vignette` | pushes the eye to the centre |

```html
<div class="k-bg-mesh" style="position:absolute;inset:0"></div>
<div class="k-light-key"></div>
<div class="k-bloom"></div>
<div class="k-grain"></div>
```

Rules:
- **One key, one rim, one glow.** Two light sources in the same direction = flat again.
- Key light comes from the top (or top-left) — never from the bottom unless it is deliberate.
- Bloom goes **behind** the focal element (z-order), never over the text.
- Keep the background **clean**: a flat colour or `.k-stripes` (white/black with coloured
  horizontal + vertical stripes). No grain, no dots, no noise unless the user asks for it.
- If you use a cone, it must point at the focal element.

## 2. Glow that actually looks good

Bad glow: a single `box-shadow: 0 0 20px` — it reads as a fuzzy outline.
Good glow: **three radii, one colour, additive**.

```css
.k-glow-sm  /* 24px */
.k-glow-md  /* 48 + 90px */
.k-glow-lg  /* 80 + 160 + 240px */
.k-glow-accent /* follows --accent */
```

- Layer 3 shadows: `0 0 40px`, `0 0 100px`, `0 0 220px` at 70% / 35% / 15% alpha.
- Glow colour = the accent, or a slightly desaturated version of it. Never white.
- Text glow: `.k-text-glow` (accent shadows) — or `.k-iridescent` for a moving gradient fill.
- A glowing object also casts a glow **on its surface** — use `inset` shadows for that.
- Animate glow with **opacity**, not with radius (radius changes re-rasterise every frame).

```js
tl.fromTo('#btn', { opacity: 0.4 }, { opacity: 1 }, { start: 0.6, dur: 0.4, ease: 'outCubic' });
```

## 3. Shader-like layers without WebGL

| Effect | How |
|---|---|
| Bloom | `.k-bloom` — `mix-blend-mode: screen` radial gradient |
| Caustic wash | `.k-caustic` — blurred conic gradient, rotate `--angle` slowly |
| Iridescence | `.k-iridescent` — 5-stop gradient clipped to text, animate `backgroundPosition` |
| Fresnel edge | `.k-edge-light` — inset top highlight + inset bottom shade |
| Glass | `.k-glass` / `.k-panel-3d` — blur + 6% fill + hairline border |
| Noise | `.k-grain` at 30%, or `.k-noise-card` |
| Light sweep | `.k-sheen` — one diagonal highlight, `x: -120% → 120%` over 0.6 s |
| Chromatic edge | duplicate text, `color: #00f0ff` / `#ff0040`, `mix-blend-mode: screen`, offset ±4 px |
| Depth of field | `blur` on the background layer only (2–6 px) |

Real shaders: Three.js `ShaderMaterial` inside a `three-starter.html` composition — see
`references/3d.md`. Keep one shader per piece; they are the slowest thing you can render here.

## 4. Contrast — pick a palette that survives a phone

Use the high-contrast set (accent ≥ 4.5:1 on the background):

| Class | Background | Accent |
|---|---|---|
| `.k-pal-noir` | `#05060a` | `#00f0ff` |
| `.k-pal-royal` | `#07051a` | `#ffd400` |
| `.k-pal-moss` | `#050f0a` | `#00e676` |
| `.k-pal-ember` | `#0a0604` | `#ff7a1a` |
| `.k-pal-crimson` | `#0b0407` | `#ff2d55` |
| `.k-pal-paper` | `#f4f1ea` (light) | `#ff3b00` |

- Body text on `--ink` is `--paper` — never a mid-grey. `--muted` is for captions only.
- Never put two mid-tones on top of each other. Background dark → text light → accent brighter.
- A glow must not reduce contrast: keep glow behind the element, not on the glyph fill.
- Check the still at 25% zoom — if the small text disappears, it fails.

## 5. Lighting checklist

- [ ] A key light (top) and a rim light (bottom/side) exist
- [ ] One bloom, behind the focal point
- [ ] Glows are 3-layer, accent-coloured, opacity-animated
- [ ] Palette is from the high-contrast set; accent is used once
- [ ] Grain at 25–35% so gradients don't band
- [ ] Nothing mid-grey on mid-grey
- [ ] The still still reads at 25% zoom
