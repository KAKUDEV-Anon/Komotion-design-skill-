# Design system — the taste rules (no slop)

This is the "does it look designed" checklist. Read it before you pick colours, spacing or
type. The kit gives you parts; these rules keep the result from looking like a template.

## 1. The grid

- 1080×1920 frame → **12 columns**, 24 px gutter, 90 px outer margin. Content lives in columns.
- Vertical rhythm: 8 px base — spacing is 8 / 16 / 24 / 32 / 48 / 64 / 96, never 13 or 27.
- One alignment per shot: left-aligned block, or centre stack. Never mix left and centre in the
  same group.
- Safe area on 9:16: 250 px top and bottom, 90 px sides (`.k-safe`).
- Leave one deliberate empty region — the eye needs somewhere to rest.

## 2. Colour

- **Three values**: background, foreground, one accent. Plus one muted grey for secondary text.
- **High contrast, never dull.** Pick one of the 22 presets — `.k-pal-ink` `-cream` `-mint` `-sun`
  `-blood` `-ocean` `-noir` `-royal` `-moss` `-ember` `-crimson` `-paper` `-ice` `-lime` `-magenta`
  `-teal` `-sand` `-cobalt` `-rose` `-forest` `-amber` `-slate`. No muddy mid-tones, no grey on
  grey, no rainbow scatter.
- **One hue family, and it comes from the palette.** The class on `#stage` (`.k-pal-*`) sets
  `--accent`, `--ink`, `--paper`. Every glow, bloom, rim, text-shadow and shadow uses
  `var(--accent)` — never a hard-coded hex or `rgb()`. A violet bloom on a green palette is that
  bug; the lint fails any saturated colour literal in a composition.
- **Premium colours only.** The curated set is `gold` `copper` `midnight` `plum` `jade` `ivory`
  `graphite` `sunset` `noir` `royal` `ember` `crimson` `cobalt` `ice` `paper`. Deep near-black
  base, one refined accent. The neon presets were re-tuned in `moves.css` (acid lime → muted
  gold, moss/forest → deep jade, teal → dark teal, magenta → muted plum) — if you want a green
  reel, use `jade` or `gold`, not neon.
- **A glow is a halo, never a box.** `box-shadow` on a card reads as a blurred rectangle — that
  is the "glowing square" bug. Use `.k-glow-halo` (a radial halo behind the element) or
  `drop-shadow` (`.k-glow-sm/md/lg` now use it). A glow sits **behind content**; a bloom in an
  empty band is slop.
- **Stripes: invisible.** `moves.css` draws them from the accent at 5%, 1 px wide, 56 px apart.
  Never write `--stripe` yourself and never pass the accent to it — a stripe you can see is a
  failed piece. Pure white lines on pure black shimmer and look cheap.
- **On a white / light background, every popup box gets a shadow** — `.k-shadow-soft` for small
  chips, `.k-shadow-deep` for cards. A white card on a white ground with no shadow reads as a
  layout bug.
- Take them from a palette class (`.k-pal-ink`, `-cream`, `-mint`, `-sun`, `-blood`, `-ocean`) —
  do not invent a seventh purple.
- Prefer the **high-contrast set** for anything with text: `.k-pal-noir` (cyan on near-black),
  `.k-pal-royal` (yellow on deep navy), `.k-pal-moss` (green on black-green), `.k-pal-ember`
  (orange on black-brown), `.k-pal-crimson` (red on black-red), `.k-pal-paper` (orange on cream).
  In these, the accent is ≥ 4.5:1 on the background and the paper is near-white or near-black —
  never a mid-tone.
- Accent is used **once per shot** (one word, one line, one button). Repeating it everywhere
  makes it background.
- Text contrast ≥ 4.5:1. Muted text is for captions, never for anything that must be read.
- Gradients: one gradient per piece, two stops plus a third for depth. A rainbow on every element
  is the fastest way to look cheap.

## 3. Type

- One family, two weights. Display = 800/700, body = 400/500.
- Size steps: 168 / 96 / 56 / 34 / 26 (`.k-h1` … `.k-caption`). Don't invent in-between sizes.
- Display tracking −3…−4%, caption tracking +20%, body 0.
- Line height: display 0.92, body 1.4.
- Max 2 lines of display text per shot. If it needs 3, the copy is too long.
- Numbers: `font-variant-numeric: tabular-nums` (`.k-number`), so counters don't jitter.

## 4. Shape & surface

- Radius scale: 12 (chips) / 20 (inputs) / 30 (cards) / 999 (pills). Don't mix 18 and 22.
- Elevation: at most two shadows on screen. A card either floats (shadow) or is flat (border).
- Borders: 1 px at 8–12% white. Never a 3 px black outline.
- Glass = blur + 6% white fill + hairline. Use it over imagery, not over flat black.
- Texture (grain, scanlines, halftone) — one per piece, low opacity (≤ 35%).

## 5. Composition

- One focal point per frame. Everything else is 40% smaller or 60% dimmer.
- Leave 12% of the frame empty at the edges. Content touching the edge reads as a mistake.
- Group in 2s and 3s — never a row of 4 equal cards with equal weight.
- Repeat a spacing value at least twice: the same gap between all siblings.
- Scale contrast beats size contrast: a 4× size jump reads better than a 1.2× one.

## 6. The slop detector — check the still

If any of these is true, fix it before rendering:

- [ ] More than one accent colour, or a rainbow gradient on a default element
- [ ] Three different corner radii in one shot
- [ ] Everything centred, everything the same size
- [ ] A drop shadow on every element
- [ ] Emoji used as icons, or clip-art shapes
- [ ] Text below 3% of frame height on a phone-readable element
- [ ] A list of 4+ equal cards in a row
- [ ] Content touching the frame edge / inside the reel UI zone
- [ ] Low-contrast grey text on a dark panel
- [ ] Two competing focal points
- [ ] Decoration that does not move, or motion with no purpose
- [ ] The same layout as the last piece

## 7. Consistency inside a series

If the user asks for "a few of these": lock the palette, the type scale and the grid, and vary
only the concept and the motion. Series = same system, different idea.

## 8. Where the parts live

| Need | File |
|---|---|
| palettes, textures, type, blocks, 3D, 50 extra parts | `assets/kit.css` |
| device mockups (phone / tablet / laptop / monitor / watch / browser) | `assets/devices.css` |
| connector lines | `assets/wires.js` |
| every asset on one page | `assets/showcase.html` |
| full class list | `references/assets.md` |
