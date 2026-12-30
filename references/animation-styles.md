# Animation styles, defaults and the motion rules

## 1. The five animation types (ask the user, default #5)

Every card, block, text and object in the piece follows one of these. The type applies to
**everything** — 2D popups, boxes, 2D graphs, 2D buttons, 2D text, 3D text, 3D boxes, 3D pipes,
3D graphs, 3D buttons, 3D billboards.

| # | Type | What it means |
|---|---|---|
| 1 | **2D only** | flat motion only — translate, scale, rotate, skew, blur. No perspective, no depth. |
| 2 | **3D massive use** | most elements use depth: `rotateX/Y`, `translateZ`, tilt, parallax, real 3D |
| 3 | **2D + 3D both used massively** | 2D layout, but heavy 3D on the hero objects |
| 4 | **3D only** | everything is in a 3D space — perspective on the stage, depth on every element |
| 5 | **2D + 3D both maintained** | a steady mix: 2D for type and layout, 3D for objects and reveals |
| ★ | **2D + 3D both balanced** | the same as 5 — the default when the user has no preference |

**Default: #3 — 2D + 3D both used massively**, with 3D type at max styles. Say the type in one
line before you build.

## 2. Defaults when the user says nothing

1. Animation style: **2D + 3D both used massively** — 3D type at max styles
2. Captions: **normal (bottom) captions — but better** (word pills, accent highlight, safe area)
3. Colour theme: **pick one that fits and follow the colour-wheel rules** — be creative, one
   hue family, accent once per shot
4. **Better animation enabled**: speed graphs, blur, never a still frame

## 3. The card — the base shape of every animation

Treat every block as a card with four corners: 1 top-left, 2 top-right, 3 bottom-right,
4 bottom-left.

```
1 - - - - - - 2
|             |
|             |
4 - - - - - - 3
```

Three signature moves, all from this card:

| Move | What happens | How |
|---|---|---|
| **card tilt** | corner 3 lifts a little, corner 1 drops a little — the card leans like a held card | `skewY(-5deg) rotate(-2deg)` → back, `settle` graph |
| **card squash** | stretch it wide and flat (height low, breadth high), release, it springs back | `scaleX: 1.22, scaleY: 0.72` → `scaleX: 1, scaleY: 1` with `spring` / `outElastic` |
| **text select** | the text looks *selected*: dashed box + four round handles; handles 2 and 3 stretch to reveal the long form | `.k-select` + handles; scale `.k-select-box` and unmask the long text |

The select move, exactly:

```
Before:  [ HTML ]                    (dashed box, 4 handles)
After:   [ HyperText Markup Language is HTML ]
```

`.k-select` (the dashed frame with `.k-handle` corners), `.k-select-box` (a scalable frame),
`.k-select-mask` (long text that unmasks). Stretch handles 2 and 3 = scale the box on X from the
left edge, while the long text's `clip-path` opens from `inset(0 100% 0 0)` to `inset(0 0 0 0)`.

All of this applies to 2D and 3D alike: a 3D box tilts on X/Y/Z, a 3D pipe squashes on its long
axis, a 3D billboard can be selected and stretched.

## 4. 3D versions — same moves on X, Y, Z

| 2D move | 3D version |
|---|---|
| `skewY` tilt | `rotateX` + `rotateY` (tilt toward the camera) |
| squash (`scaleX/scaleY`) | `scale` on the axis facing the camera, `translateZ` on release |
| select + stretch | the frame is in 3D space — handles stay on the plane, the box grows on X and `Z` |

## 5. Motion rules (non-negotiable)

- **Smooth like butter** — no broken, slow or laggy motion. Speed graphs everywhere, never linear.
- **Use blur** — 2–8 px on fast moves, 16–28 px on blur-in / blur-out. Blur is the cheapest depth.
- **Nothing sits still.** No element may stay static for more than ~1 s while it is on screen —
  give it a float, a drift, a breathe, a shimmer, a light sweep.
- **Something new every few seconds.** A new object, a new line, a new cut — the viewer must
  always be about to see something they have not seen.
- **Popup flow:** when text is being written into a popup — **zoom in** on the popup, let the text
  type on, **zoom out** to show the result of what was typed. Zoom in again only if the user wants.
- **Make the reel better, not a flop.** Every choice is judged by "would this make someone stop".

## Animation V2 — the Moves API (one line per move)

The V1 problem: every shot used the same card tilt. `moves.js` gives each motion a name so the
shot list can *choose* one:

```js
Moves.add(tl, '#card', 'stamp', { at: 1.2 });                 // entrance
Moves.add(tl, '#title', 'slide-left', { at: 0, dur: .5 });
Moves.add(tl, '#badge', 'glitch', { at: 3.4 });
Moves.add(tl, '#card', 'squeeze', { at: 2.0 });
Moves.exit(tl, '#card', 'blur-out', { at: 4.6 });             // exit
Moves.transition(tl, 'color-zoom', { at: 2.6, color: 'var(--accent)' });
```

| Group | Names |
|---|---|
| Entrances | `stamp` · `move-stamp` · `slide-left` · `slide-right` · `slide-up` · `slide-down` · `squeeze` · `pop` · `rise` · `drop` · `flip` · `tilt` · `squash` · `zoom-in` · `zoom-out` · `blur-in` · `spin-in` · `wipe-in` · `glitch` |
| Exits | `blur-out` · `slide-out-left` · `slide-out-right` · `scale-out` · `drop-out` |
| Transitions | `color-zoom` · `move-left` · `move-right` · `wipe` · `iris` |

- **stamp** — the box, card or word comes down like a rubber stamp: 2.6× scale, −6° rotation,
  lands with a squash and a spring.
- **move-stamp** — the same, arriving from a direction (`dir: 'left' | 'right' | 'up' | 'down'`).
- **squeeze** — wide and flat, then releases into place.
- **glitch** — 5 frames of x-jitter, skew and opacity flicker.
- **color-zoom transition** — the scene's colour zooms in as a circle, the next scene shows, then
  the colour disappears through a **star that grows from the centre**.
- **move transition** — everything travels left (or right) and the next shot comes in behind it.

Rules: ≥ 4 different move names per piece, never the same one twice in a row, exits use
`blur-out` (not a plain fade), and `card-tilt` is no longer the default.

## Voice rules

- Use **edge-tts**, voice **`en-IN-PrabhatNeural`**.
- **Energetic delivery** — brisk rate (+10%), lifted pitch (+4 Hz): the voice should sound
  switched on, not neutral or sleepy.
- **One transform owner per element.** The timeline writes `transform` inline; a `.k-anim-*` /
  `.k-loader-*` class that animates transform overrides it → the element jitters between the two.
  Put the animation class on a wrapper and animate the wrapper with the timeline:
  `<div id="wrap"><div class="k-loader k-loader-ring"></div></div>` then `tl.fromTo('#wrap', …)`.
- **`KakuAnim.attach(tl)` is mandatory** before you render — it pauses every CSS animation and
  sets its delay to `-t`, so a frame is a pure function of `t`. Without it the animations run in
  real time and every frame differs.
- **No CSS `transform` on an element the timeline moves** — the timeline owns that property.

- **No long pauses.** 0.15–0.25 s between lines, never more than 0.3 s. Long pauses kill the pace.
- **Hinglish is written as spoken**: Hindi words in Devanagari, English words in Latin, in the
  same line — never Hindi transliterated into Latin letters.
- Naturalness comes from the writing: short sentences, commas, full stops, one idea per line.
- Everything balanced: energetic, not clipped and not shouting.

```bash
python3 scripts/tts.py script.txt --out voice.mp3 --json voice.json \
  --voice en-IN-PrabhatNeural --emotion energetic --gap 0.2
```

## 7. Script rules

If the user only gives the key details, **write the whole script yourself** so it can go viral —
but it must be complete, correct and understandable:

- **hook** (0–3 s) — the line that stops the thumb
- **body** — the explanation in beats, each one a shot, re-hooked every 3–5 s
- **CTA** — one action, last 2–3 s

No half-scripts, no placeholders, no "insert value here".

## 8. Checklist

- [ ] Animation type chosen (default 5 — 2D + 3D balanced) and stated
- [ ] Speed graphs used (no linear), blur used on fast moves
- [ ] No element sits still for more than ~1 s
- [ ] Card tilt / squash / select used where they fit
- [ ] Popup writing flow: zoom in → type → zoom out to the result
- [ ] Voice: en-IN-PrabhatNeural, neutral rate and pitch, short pauses
- [ ] Script: hook → body → CTA, complete, no placeholders
