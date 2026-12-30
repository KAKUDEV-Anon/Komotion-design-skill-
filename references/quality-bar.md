# The quality bar (non-negotiable)

Read this before you render. It is the taste half of the skill; the locked rules in SKILL.md are
the gates. Each line has a reference file if you want the detail.

1. **Ease everything.** Entrances `outExpo`/`outCubic`, exits `inCubic`, travel `inOutCubic`. Linear only for loops and drifts.
2. **Anticipation → action → follow-through.** A 10–15% reverse move before the main move, a 5–12% overshoot after it.
3. **One idea per shot.** If two things compete for attention, cut the shot in two.
4. **Stagger.** 30–60 ms between sibling elements, never a block move.
5. **Type is the design.** Tighten display tracking to −2…−4%, lock baselines, one typeface family (two max), weight contrast over size contrast.
6. **Masks beat fades.** Wipe, clip, and push before you dissolve.
7. **Hold the last frame** at least 0.4 s; hold a logo lockup 1.5 s.
8. **Cut on the beat**, not on a round number.
9. **Palette of three**: background, foreground, one accent. Contrast ≥ 4.5:1.
10. **No dead frames.** Every frame should look like a poster if paused.
11. **Blur is a depth cue, not a fade.** Use `blur` to bring type into focus or send it away — paired with opacity or scale, never alone.
12. **Zoom has intent.** Every shot either pushes, pulls, or holds still. A camera that does nothing is a still.
13. **Popups come from somewhere.** A badge, card or toast enters from an edge, a cursor, a beat — not from nowhere.
14. **3D only where it earns its render time.** A tilted glass card in CSS beats a WebGL scene that costs 40 seconds and adds nothing.
15. **Never the same piece twice.** Every new piece uses at least two techniques the last one did not. Spin the technique wheel in `references/brainstorm.md`; ban "everything fades in".
16. **Smooth like butter.** No linear entrances, transform/opacity only, 30–60 ms stagger, moves overlap 10–20%, velocity continuous across cuts, 2–6 px blur on fast moves, one ease family per gesture. The full butter checklist is in `references/motion-craft.md` — run it before every render.
17. **No slop.** Three colours, one accent, one radius scale, one alignment, one focal point, spacing on an 8 px grid. Run the slop detector in `references/design-system.md` against the stills before you deliver.
18. **Light it.** A key light from the top, a rim from the side, one bloom behind the focal point, three-layer accent glows, and a high-contrast palette (`.k-pal-noir` / `-royal` / `-moss` / `-ember` / `-crimson` / `-paper`). Never mid-grey on mid-grey. Backgrounds stay **clean**: flat or `.k-stripes` — no grain, no dots, no noise unless the user asks for it. See `references/lighting.md`.
19. **Captions are design, not subtitles.** Word-timed to the voice, big when they are the message (`.k-caps-hero`), clean pills when they are support (`.k-caps-bottom`), and styled with the same type system as the piece — 3D, gradient, glow. Ask the user which style. See `references/voice.md`.
20. **The hook comes first.** The first 3 seconds carry visual + on-screen text + voice + sound; the gap opens in the first three words; the body pays the promise off; one CTA at the end. Run the hook researcher (Step 0.2) and score 8–12 candidates with `hook_score.py`. See `references/hooks.md`.
21. **Colour discipline.** One hue family per piece: base + accent + the glow of that accent (red on white with a red glow; purple on black with a purple glow; orange on white with an orange glow). No random colours scattered around — the accent appears once per shot.
22. **Speed graphs and no still frames.** Every move uses an easing graph (`swift`, `snappy`, `smooth`, `heavy`, `settle`, `spring`) — never linear. Nothing sits still for more than ~1 s; blur on fast moves; something new on screen every few seconds. Card tilt, card squash and text-select are the signature moves; the popup flow is zoom in → type → zoom out to the result. Animation type (2D / 3D / balanced) applies to every element. See `references/animation-styles.md`.
23. **The script is complete.** If the user only gives key details, write the whole script — hook, body, CTA — correct, complete, no placeholders.
24. **React to the voice.** Every spoken noun/verb fires a visual action (`keywords.json` + `reactivity.js`); captions describe what the visual does; lists appear point by point. In long videos no 2.5 s window may pass without a change. See `references/reactivity.md` and `references/longform.md`.

Craft notes: `references/motion-craft.md` · taste: `references/design-system.md` ·
lighting: `references/lighting.md` · voice & captions: `references/voice.md` ·
type and blur: `references/typography.md` · 3D: `references/3d.md` ·
ideation: `references/brainstorm.md` · asset index: `references/assets.md`.
