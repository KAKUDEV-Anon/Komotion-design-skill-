# SFX — cue sheet

**LOCKED: every popup, cut and transition gets a sound — no skips, and nothing else.** Not one
popup without its cue, and no cue without an event: a cue must land on a timeline start or a
caption start (the lint fails a cue with nothing happening), two cues closer than 0.3 s are a
bug, and a piece carries at most `duration / 0.8` cues. Pick the effect that fits the moment (pop
for a popup, whoosh for a cut, tick for a counter, ding for a success, glitch for a glitch,
typing for type-on). Write the cues to `sfx.json` (`[[time, name, volume], ...]`) and mix with
`scripts/sfx_mix.py`.

16 sounds, all **CC0 1.0** (public domain, no attribution needed), from Openverse →
Freesound previews. Trimmed to ≤ 3 s, −16 LUFS, 192 kbps MP3. The audio files are not stored in
this skill (skill files are text only) — fetch them into your project:

```bash
python3 <skill>/scripts/sfx_fetch.py --out ./sfx          # downloads all 16
python3 <skill>/scripts/sfx_mix.py --in video.mp4 --out final.mp4 --sfx-dir ./sfx \
  --cue "0.8 pop-blip" --cue "1.5 whoosh-air" --cue "3.0 impact-boom"
```

| File | Length | Use it for | Volume |
|---|---|---|---|
| `whoosh-deep.mp3` | 3.0 s | scene change, big transition, reveal | 0.7 |
| `whoosh-air.mp3` | 0.5 s | quick cut, swipe, slide-in | 0.6 |
| `pop-blip.mp3` | 0.24 s | popup, badge, list point landing | 0.8 |
| `pop-bubble.mp3` | 0.22 s | popup, tooltip, small card | 0.7 |
| `pop-tight.mp3` | 0.19 s | quick popup, chip, tick | 0.7 |
| `pop-soft.mp3` | 0.50 s | soft popup, a gentle reveal | 0.6 |
| `click-ui.mp3` | 0.6 s | button press, toggle, tab switch | 0.7 |
| `click-button.mp3` | 0.2 s | confirm, tick, checkbox | 0.7 |
| `notify-chime.mp3` | 0.7 s | toast, notification, message | 0.7 |
| `notify-bell.mp3` | 0.3 s | success, correct, check | 0.8 |
| `impact-hit.mp3` | 2.5 s | beat drop, punch-in, hook hit | 0.8 |
| `impact-boom.mp3` | 2.0 s | big hit, payoff, hard cut | 0.9 |
| `riser-sweep.mp3` | 3.0 s | build into a reveal | 0.6 |
| `riser-dark.mp3` | 3.0 s | tension before a reveal | 0.6 |
| `glitch-digital.mp3` | 0.5 s | glitch cut, tech moment | 0.7 |
| `glitch-static.mp3` | 0.5 s | error, warning, static | 0.7 |

## Rules

1. **One cue per cut, per popup, per state change.** No silent popups.
2. **Cue on the frame, not near it.** A popup's cue starts on the popup's `start` time.
3. **Match the sound to the moment** — the table above is the mapping, don't use a whoosh for a
   popup or a bell for an error.
4. **Volume 0.6–0.9**, never above 1.0. The mix is mastered to −14 LUFS by `sfx_mix.py`.
5. **Risers lead the reveal** — start a 3 s riser 3 s before the payoff, not on it.
6. **Don't stack more than two cues in 0.2 s.**
7. **Music bed** at `--bed-level 0.35`; it must not swallow the voice.

## Mixing

```bash
# cues only
python3 scripts/sfx_mix.py --in video.mp4 --out final.mp4 --sfx-dir ./sfx \
  --cue "0.8 pop-blip" --cue "1.4 whoosh-air" --cue "2.6 impact-boom"

# from a cue file
python3 scripts/sfx_mix.py --in video.mp4 --out final.mp4 --sfx-dir ./sfx --cues sfx.json

# with a music bed under the hits
python3 scripts/sfx_mix.py --in video.mp4 --out final.mp4 --sfx-dir ./sfx \
  --bed track.mp3 --bed-level 0.35 --cues sfx.json
```

`sfx.json` is a list: `[[seconds, name, volume?], ...]` — e.g.
`[[0.05,"impact-boom",0.9],[0.45,"whoosh-air",0.7],[1.2,"pop-blip",0.8]]`.

`sfx_mix.py` copies the picture (no re-encode), rebuilds the audio as AAC 192k, loudnorms to
−14 LUFS with a −1.5 dBTP ceiling, then measures with `ebur128` and prints the result.

## Licence

All 14 are CC0 1.0 — public domain, no attribution required, safe to use in commercial reels.
Credits and sources are in `CREDITS.md`.
