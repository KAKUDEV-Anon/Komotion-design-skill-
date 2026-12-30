# Asset catalogue

Visual index: `assets/showcase.html` (panels 1–10), `assets/showcase2.html` (11–13: anim,
loaders, 3D type, captions, boxed text), `assets/showcase3.html` (14–23: lighting, glow, palettes,
card motion, glass, stripes, loaders 2, anim 2, media, wires) — 23 panels in total.

## moves.js + moves.css — one line per move

```js
Moves.add(tl, '#card', 'stamp', { at: 1.2 });        // entrance
Moves.exit(tl, '#card', 'blur-out', { at: 4.6 });    // exit
Moves.transition(tl, 'color-zoom', { at: 2.6, color: 'var(--accent)' });
```

| Group | Names |
|---|---|
| Entrances | `stamp` `move-stamp` `slide-left` `slide-right` `slide-up` `slide-down` `squeeze` `pop` `rise` `drop` `flip` `tilt` `squash` `zoom-in` `zoom-out` `blur-in` `spin-in` `wipe-in` `glitch` |
| Exits | `blur-out` `slide-out-left` `slide-out-right` `scale-out` `drop-out` |
| Transitions | `color-zoom` `move-left` `move-right` `wipe` `iris` |

`moves.css` also carries: the invisible stripes (accent at 5%, 1 px, 56 px), boxed text
(`.k-box-text` `.k-box-outline` `.k-box-pill`), the premium palette set, the accent-tinted glows
and `.k-glow-halo`.

## type3d.css + type3d.js — 3D text

```js
Type3D.mount('#title', { text: 'MOTION', size: 170, depth: 30, look: 'accent', glow: true });
Type3D.attach(tl);
```

| Option | Meaning |
|---|---|
| `text` | the string |
| `size` | px number or CSS length |
| `depth` | extrusion depth in px (20–40 hero, 8–14 labels) |
| `look` | `solid` `accent` `neon` `warm` `chrome` `dark` `outline` `glass` |
| `hover` | true (default) — floating tilt driven by the timeline |
| `hoverAmp` | vertical float in px (default 14) |
| `tiltX` / `tiltY` | base tilt (default 12 / −14) |
| `glow` | accent glow behind the front face |
| `phase` | offset for the hover loop (stagger several titles) |

The outer `.k-t3d-wrap` takes the entrance; the inner `.k-t3d` takes the hover.

## kit.css — foundations

| Group | Classes |
|---|---|
| Palettes | `.k-pal-ink` `.k-pal-cream` `.k-pal-mint` `.k-pal-sun` `.k-pal-blood` `.k-pal-ocean` |
| Textures (overlay layers) | `.k-grain` `.k-scanlines` `.k-halftone` `.k-dots` `.k-grid` `.k-vignette` `.k-sheen` `.k-spotlight` |
| Backgrounds | `.k-bg-mesh` `.k-bg-aurora` `.k-bg-spot` `.k-bg-conic` `.k-bg-linear` |
| Layout | `.k-layer` `.k-center` `.k-stack` `.k-row` `.k-safe` `.k-shadow` |

## kit.css — type

| Group | Classes |
|---|---|
| Scale | `.k-h1` `.k-h2` `.k-h3` `.k-body` `.k-caption` `.k-number` `.k-mono` `.k-serif` |
| Fills & effects | `.k-text-grad` `.k-text-grad-hot` `.k-text-outline` `.k-text-shadow` `.k-text-glow` |
| Tracking | `.k-text-upper` `.k-text-tight` `.k-text-wide` `.k-highlight` `.k-squiggle` |
| 3D text | `.k-text-3d` `.k-text-3d-accent` `.k-text-3d-warm` `.k-text-3d-deep` `.k-text-3d-tilt` |
| Animated gradients | `.k-grad-anim` `.k-grad-soft` `.k-grad-border` `.k-grad-halo` `.k-grad-conic` `.k-grad-conic-text` |

## kit.css — blocks & parts

| Group | Classes |
|---|---|
| Cards | `.k-card` `.k-card-solid` `.k-glass` `.k-noise-card` `.k-grid-card` `.k-spot-card` `.k-stat-card` `.k-feature-card` `.k-price-card` `.k-testimonial` |
| Popups | `.k-pill` `.k-pill-accent` `.k-badge` `.k-sticker` `.k-toast` `.k-callout` `.k-float-chip` `.k-button` `.k-stat` `.k-quote` |
| Shapes | `.k-blob` `.k-orb` `.k-ring` `.k-starburst` `.k-arrow-right` `.k-tape` `.k-corner-ribbon` `.k-tag` `.k-ticket` `.k-receipt` |
| UI parts | `.k-cursor` `.k-keycap` `.k-toggle` (+ `.k-thumb`, `.k-toggle-on`) `.k-slider` (+ `.k-fill`, `.k-thumb`) `.k-check` `.k-progress-ring` `.k-stars` `.k-avatar-stack` `.k-notif-dot` `.k-marquee` `.k-steps` `.k-timeline` `.k-bars` `.k-donut` `.k-waveform` `.k-logo-tile` |
| Media | `.k-code` `.k-terminal` `.k-quote-mark` `.k-polaroid` `.k-thumb` `.k-play` |
| Lines | `.k-line` `.k-line-h` `.k-line-v` `.k-line-rule` `.k-line-grad` `.k-line-glow` |
| 3D & light | `.k-scene` `.k-cube` (+ `.k-face-*`) `.k-card-3d` `.k-panel-3d` `.k-window` `.k-floor` `.k-glow-ring` |

## devices.css — device mockups

| Class | Screen | Notes |
|---|---|---|
| `.k-device-phone` | `.k-screen` | 360×740, island, 46 px top inset for content |
| `.k-device-tablet` | `.k-screen` | 640×840 |
| `.k-device-laptop` | `.k-lid > .k-screen` + `.k-base` | 900 wide, 16:10 screen |
| `.k-device-monitor` | `.k-panel > .k-screen` + `.k-neck` + `.k-foot` | 1000 wide, 16:9 |
| `.k-device-watch` | `.k-band-top` + `.k-case > .k-screen` + `.k-band-bottom` | 280 wide |
| `.k-browser` | `.k-bar` + `.k-screen` | window chrome with URL bar |
| `.k-window` | `.k-bar` + `.k-body` | app window (in kit.css) |
| helpers | `.k-device-glow` `.k-device-shadow` | glow behind / drop shadow |

Fill a screen with `devices.js`:

```js
Devices.html('#phone', '<h1>Your topic</h1>');
Devices.image('#tablet', './screenshot.png', { fit: 'cover' });
Devices.video('#laptop', './clip.mp4', { start: 2.0, speed: 1 });   // seeked by the timeline
Devices.attach(tl);
```

## wires.js — connector lines

```js
const wires = new WireLayer();
wires.link('#a', '#b', { style: 'elbow', arrow: true, dots: true, draw: [0.9, 0.4] });
wires.attach(tl);
```

Options: `style` (`elbow` `elbow-v` `straight` `curve`), `fromSide` / `toSide`, `gap`, `bend`,
`radius`, `draw` `[start, dur]`, `ease`, `arrow`, `arrowSize`, `dots`, `dash`, `color`, `width`,
`className`. Endpoints: selector, element, `{x, y}` or `{x: () => …, y: () => …}`.

## kit.css — captions, lighting, contrast

| Group | Classes |
|---|---|
| Captions | `.k-caps` `.k-caps-bottom` `.k-caps-hero` `.k-caps-word` `.k-cap` `.k-cap-w` (+ `.is-on`) |
| Lighting | `.k-light-key` `.k-light-rim` `.k-light-cone` `.k-bloom` `.k-caustic` `.k-iridescent` |
| Glow & shadow | `.k-glow-sm` `.k-glow-md` `.k-glow-lg` `.k-glow-accent` `.k-glow-halo` `.k-shadow-soft` `.k-shadow-deep` `.k-edge-light` |
| Palettes | 30 presets — premium set: `.k-pal-gold` `-copper` `-midnight` `-plum` `-jade` `-ivory` `-graphite` `-sunset`; also `-ink` `-cream` `-mint` `-sun` `-blood` `-ocean` `-noir` `-royal` `-moss` `-ember` `-crimson` `-paper` `-ice` `-lime` `-magenta` `-teal` `-sand` `-cobalt` `-rose` `-forest` `-amber` `-slate` |

Captions are driven by `assets/captions.js` (`new Captions({style, className})`); the lighting
layers are plain elements you animate with the timeline. There is no lead ball — the eye is
carried by a chip, a wire, a card move or a snap zoom.

## anim.css — animations, loaders, glass, buttons

| Group | Classes |
|---|---|
| 50 animation utilities | `.k-anim-float` `-float-x` `-pulse` `-breathe` `-spin` `-spin-rev` `-wobble` `-swing` `-bounce` `-hop` `-drift` `-drift-y` `-shimmer` `-glow` `-glow-text` `-blink` `-flicker` `-scan` `-slide-x` `-slide-y` `-tilt` `-tumble` `-squeeze` `-stretch` `-skew` `-roll` `-flip-x` `-flip-y` `-zoom-io` `-heartbeat` `-sway` `-bob` `-rotate3d` `-pop` `-tick` `-marquee` `-marquee-r` `-gradient` `-fade` `-blur-pulse` `-grow` `-shrink` `-drop` `-rise` `-levitate` `-sway-x` `-roll-y` `-spin-slow` `-bounce-x` (`.k-anim-shake` / `-jitter` are retired) |
| 50 loaders | `.k-loader-ring` (×5) `-arc` (×4) `-dot` `-dot-2` `-dots` `-typing` `-bar` (×3) `-bars` `-wave` `-wave-dots` `-flip` (×2) `-cube` `-pulse` (×2) `-ripple` (×2) `-orbit` (×2) `-skeleton` (×2) `-shimmer` (×2) `-radar` (×2) `-comet` (×2) `-dash` (×2) `-pie` (×2) `-ellipsis` `-chevron` (×2) `-arrow` `-triangle` `-hex` `-squares` `-grid` `-circles` `-clock` `-hourglass` `-line` (×2) `-glow` (×2) `-pixel` (×2) `-cursor` `-coin` `-spin-text` `-rainbow` `-brainrot` (×3) `-bars-2` `-dot-ring` `-spinner` |
| Liquid glass | `.k-liquid` `.k-liquid-pill` `.k-liquid-btn` |
| 3D buttons | `.k-btn3d` `.k-btn3d-press` `.k-btn3d-dark` |
| Hand cursor | `.k-hand` `.k-hand-tap` |
| Stripes backgrounds | `.k-stripes` `.k-stripes-h` `.k-stripes-v` `.k-stripes-light` `.k-stripes-dark` `.k-stripes-fine` `.k-stripes-wide` |
| Page transitions | `.k-fold` `.k-fold-back` `.k-takeover` `.k-takeover-circle` |

`anim.js` pauses every `k-anim-*` / `k-loader*` element on load and `KakuAnim.attach(tl)` seeks
them with `animation-delay: -t`, so they stay deterministic. Give a loader children where the
markup expects them (e.g. `.k-loader-dots` needs three `<i>`). One transform owner per element:
a transform-based `.k-anim-*` class goes on a **wrapper**, never on the element the timeline
moves — `lint_runtime.mjs` fails `anim-transform-conflict` and `animation-running`.

## The 50 additions in one list

blob · orb · ring · starburst · arrow-right · squiggle · highlight · tape · corner-ribbon · tag ·
ticket · receipt · cursor · keycap · toggle · slider · check · progress-ring · stars · avatar-stack ·
notif-dot · marquee · steps · timeline · bars · donut · code · terminal · quote-mark · polaroid ·
thumb · play · waveform · logo-tile · glass · noise-card · grid-card · spot-card · stat-card ·
feature-card · price-card · testimonial · window · card-3d · panel-3d · float-chip · floor ·
glow-ring · sheen · spotlight
