# Motion craft — the notes that separate "animated" from "designed"

## Timing bible — locked to the fast defaults

| What | Duration | Note |
|---|---|---|
| Entrance | 0.25–0.6 s | `swift` / `outExpo` |
| Exit | 0.2–0.35 s | `heavy` / `inCubic` — exits are faster than entrances |
| Travel (A→B) | 0.3–0.6 s | `smooth` / `inOutCubic` |
| Stagger between siblings | 20–40 ms | never a block move |
| Snap zoom | 0.12–0.2 s | `inExpo` in, `outExpo` out |
| Anticipation (reverse move) | 10–15% of the main move | tiny, always |
| Overshoot / follow-through | 5–12% | `settle` / `spring` |
| Shot length | 0.4–1.6 s | one idea per shot |
| Hold on a logo lockup | 1.5 s min | |
| Hold on a final frame | 0.4 s min | |
| Full reel | 8–30 s | hook in the first 1.5 s |

Anything over ~0.8 s for a single entrance reads slow and flat. If a move feels slow, cut the
duration and steepen the graph before you touch anything else.

## Which ease, when

| Situation | Ease |
|---|---|
| Element arrives | `outExpo`, `outQuart`, `outCubic` |
| Element leaves | `inCubic`, `inExpo` |
| Element moves between two states | `inOutCubic`, `inOutQuart` |
| Element lands with a little weight | `outBack` |
| Element springs (playful brand only) | `outElastic` |
| Loop, drift, slow camera push | `linear` |
| Custom curve | `cubicBezier(.16, 1, .3, 1)` — the "expo" feel |

**Never**: linear on an entrance, bounce on body text, elastic on a logo, two different eases on one gesture.

## The principles, applied

1. **Squash & stretch** — scale x/y slightly on impact (1.08 / 0.94 for 2 frames).
2. **Anticipation** — a 10–15% move the wrong way before the big move.
3. **Staging** — one focal point. Dim or blur what is not the idea.
4. **Pose to pose** — write keyframes, not physics. `tl.keyframes` over `requestAnimationFrame`.
5. **Follow through & overlapping** — children lag their parent by 1–3 frames.
6. **Slow in, slow out** — the default; every `fromTo` takes an ease.
7. **Arcs** — move x and y with different durations to curve the path.
8. **Secondary action** — a shadow, a highlight, a counter that settles a beat later.
9. **Timing** — the table above. Rhythm is more important than polish.
10. **Exaggeration** — scale the motion 1.2× beyond what feels "correct"; it will look right at 30 fps.
11. **Solid drawing** — no half-pixel alignment; use whole px for hard edges.
12. **Appeal** — one memorable gesture per piece; repeat it once.

## Kinetic typography

- Per-letter stagger 30–60 ms; the word should be readable before the last letter lands.
- Big type: use a **mask or clip wipe** (scaleY from 1.1 with `clip-path`, or a parent `overflow:hidden` + child translateY) instead of opacity.
- Lock baselines; tracking −2…−4% on display sizes; line-height 0.9–1.0 on display, 1.3–1.5 on body.
- One typeface family, two weights max. Weight contrast beats size contrast.
- Never animate more than two properties per glyph (position + opacity, or scale + blur).
- A word group that is read as one unit moves as one unit — only individual letters get stagger.
- Captions on 9:16: 40–48 px at 1080 wide, bottom-third, inside the safe area.

## Logo / brand animation

Three beats: **arrive → resolve → hold**.

- Arrive: the mark enters from outside the frame or assembles from parts (0.5–0.9 s).
- Resolve: parts lock into the final lockup, wordmark types or wipes on (0.4–0.8 s).
- Hold: the exact final lockup, still, 1.5 s. This is the frame a thumbnail uses.
- Do not spin, bounce or 3D-rotate a logo. Mask reveal, draw-on, or assemble.
- The last frame must equal the brand's real lockup, pixel for pixel.

## Reel montage

- Hook in the first 1.5 s — a question, a number, a bold claim, or a striking image.
- 4–8 shots per 10 s. Cut on the beat, not on a round second.
- Punch-in 1.06–1.12 on the beat, hold 4–8 frames, release.
- Captions carry the reel: keep them in the bottom third, safe area respected.
- Sound: hit on every cut, whoosh on every transition, riser into the payoff, bed at −18 LUFS, mix at −14 LUFS.
- End card: logo + one line + hold.

## Colour and contrast

- Three values: background, foreground, one accent. That's it.
- Avoid pure `#000` and `#fff` — `#0b0b0f` and `#f2f2f4` read richer.
- Contrast ≥ 4.5:1 for anything readable. Check a still at thumb size.
- One accent colour used sparingly draws the eye faster than any animation.

## Sound design

- Cut points → transient (click, thud, whoosh).
- Transitions → whoosh, 200–400 ms, peaking on the cut frame.
- Build → riser over the last 0.5–1 s before the payoff.
- Music bed: low-pass under speech, −18 LUFS; final mix −14 LUFS for social.
- Silence is a tool — drop the bed for one beat before the payoff.

## Failure modes (check every render)

| Symptom | Cause | Fix |
|---|---|---|
| Everything fades in | default `opacity` on every track | masks, wipes, movement |
| Feels cheap | linear easing | use the ease table |
| Busy | 4+ things moving at once | one idea per shot |
| Unreadable on a phone | type under 3% of frame height | enlarge, shorten copy |
| Dead frames | long holds with nothing | cut the shot shorter |
| Mechanical | no stagger, no overshoot | 40 ms stagger, 8% overshoot |
| Jitter | non-integer positions, wrong fps | whole pixels, check `--fps` |
| Different on every render | `Math.random`, `Date.now`, late font | determinism rules in SKILL.md |
| Cut feels wrong | cut on a round number | cut on the beat (`beats.py`) |

## Smooth like butter — the non-negotiable motion feel

Every piece must feel continuous, weighted and inevitable. This is what separates "animated" from
"smooth". Check every one of these before you render.

**1. Easing is the whole game.** No linear entrance, ever. Entrances `outExpo`/`outQuart`/`outCubic`,
exits `inCubic`/`inExpo`, travel `inOutCubic`/`inOutQuart`. Pick one ease family per gesture and
stay in it — mixing `outBack` with `outExpo` on siblings reads as a mistake.

**2. Stay in the duration band.** Entrance 0.4–0.8 s, exit 0.25–0.5 s, travel 0.4–0.9 s, stagger
30–60 ms. A 1.5 s entrance feels broken; a 0.1 s entrance is a jump cut.

**3. Animate transform and opacity only.** `x, y, scale, rotate, opacity, blur` are composited.
`width`, `height`, `top`, `left`, `margin` re-layout every frame and produce jitter — use `scaleX`
for a line, `clip-path` for a wipe.

**4. Overlap the moves.** Start the next element 10–20% before the previous one finishes. A hard
sequence of "one then the other" reads as mechanical; overlap reads as choreography.

**5. Keep velocity continuous across cuts.** If shot A exits moving right, shot B should enter
moving right. The eye should never see a change of direction at a cut.

**6. Never let anything teleport.** If an element has to jump, cut the shot instead. If it stays
on screen across a cut, keep its position.

**7. Add motion blur to fast moves.** A 2–6 px `blur` on anything travelling more than ~200 px in
under 0.4 s sells the speed. Pair it with the move, not as a separate beat.

**8. Overshoot, then settle.** 5–12% with `outBack`, settling inside one beat. One overshoot per
element. Never overshoot twice.

**9. Camera moves are slow and linear.** A push is `scale 1 → 1.06` across the whole shot, `linear`
— the camera does not ease, it drifts. A camera that stops and starts reads as a zoom glitch.

**10. Two things, one direction.** If two elements move in opposite directions they must be a
deliberate swap (in/out of the same slot). Otherwise everything drifts the same way.

**11. Frame rate.** 30 fps for type, 60 fps for fast motion, spins and long camera pushes. Higher
fps is the cheapest smoothness there is — use `--fps 60` when the piece is motion-heavy.

**12. Sub-pixel alignment.** Whole-pixel positions for hard edges, but let motion land on any
pixel — snapping an animated element to integers causes stepping.

**13. Ease the last 10%.** The last few frames of a move matter most: `outExpo` decelerates hard,
which is why it reads as "expensive". `outQuad` feels floaty — avoid it for entrances.

**Butter checklist**

- [ ] No element enters or exits linearly
- [ ] Every sibling group is staggered 30–60 ms
- [ ] All motion is transform / opacity / blur (no layout properties)
- [ ] Moves overlap by 10–20%
- [ ] Velocity direction is continuous across every cut
- [ ] Fast moves have 2–6 px of blur
- [ ] One ease family per gesture
- [ ] Camera drift is linear and continuous
- [ ] Rendered twice → identical md5 (no jitter, no random)

## Speed graphs — the curves that give motion a life

A speed graph is the easing curve: it is the *velocity* of the move over time. Flat animation
means linear interpolation — constant speed, no acceleration, no weight. Every move gets a graph.

Named graphs live in `engine.js` (`ease: 'snappy'` …), and any cubic-bezier can be built with
`cubicBezier(x1, y1, x2, y2)`.

| Graph | cubic-bezier | Feel | Use for |
|---|---|---|---|
| `swift` | `0.16, 1, 0.3, 1` | expo-out: fast, then a long glide | entrances, reveals, type landing |
| `snappy` | `0.2, 0.9, 0.25, 1` | quick, tight, decisive | UI, popups, buttons, cuts |
| `smooth` | `0.4, 0, 0.2, 1` | material-style ease | anything moving A → B, camera drift |
| `heavy` | `0.7, 0, 0.84, 0` | slow start, hard stop | exits, drops, things falling |
| `settle` | `0.22, 1.2, 0.36, 1` | overshoots a touch, then rests | cards landing, squash release |
| `spring` | `0.34, 1.56, 0.64, 1` | visible overshoot | playful elements, bounces, releases |
| `outBack` | built-in | strong overshoot | badges, stickers, pops |
| `outElastic` | built-in | wobble | rare — one element, one moment |
| `inExpo` | built-in | slow then whip | snap-zoom in, zoom-through |
| `linear` | — | constant | loops, marquees, camera drift only |

How to read a graph: the steeper the start, the more "instant" the move feels; the longer the
tail, the softer the landing. `swift` = almost vertical start + long tail. `heavy` = flat start,
vertical end. `spring` = goes past the target and comes back.

Rules:
- **Never linear** for an entrance, exit or move — linear is for loops and drift only.
- One graph per gesture; siblings share it (staggered), never mix `spring` with `heavy`.
- Overshoot graphs (`settle`, `spring`, `outBack`) go on **one** element per shot.
- Fast move → add blur (2–6 px); the graph alone does not sell speed.
- If a move feels "flat", the fix is almost always a steeper curve, not a longer duration.

