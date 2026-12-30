# Credits and licences

Everything this skill ships is either original or under a licence that allows reuse. This file
records what came from where.

## In this skill (original work)

- `SKILL.md`, `references/*`, `scripts/*`, `assets/engine.js`, `assets/kit.css`, `assets/anim.css`,
  `assets/anim.js`, `assets/type3d.*`, `assets/devices.*`, `assets/wires.js`, `assets/captions.js`,
  `assets/reactivity.js`, `assets/keywords.json`, `assets/golden-reel.*`, `assets/showcase*.html`,
  `assets/starter.html`, `assets/demo-wires.html`, `assets/three-starter.html`, `sfx/cue-sheet.md`
  — written for this skill. Use them freely in your own work.

## Third-party, referenced or fetched at runtime

| Thing | Where | Licence |
|---|---|---|
| **Inter**, **Instrument Serif**, **JetBrains Mono** (font stacks) | system fonts or `@fontsource` via jsdelivr | SIL Open Font License 1.1 |
| **SFX pack** (16 effects) | Openverse → Freesound previews — `scripts/sfx_fetch.py` downloads them | **CC0 1.0** (public domain, no attribution, no redistribution clause) |
| **three.js** (optional 3D) | `three.module.min.js` from jsdelivr | MIT |
| **Hyperframes** (reference only, `references/ecosystem.md`) | github.com/heygen-com/hyperframes | Apache-2.0 |
| **pixelfx** (reference only) | github.com/patch-gg/pixelfx | see repo |
| **video-shotcraft** (method reference only) | github.com/Vincentwei1021/video-shotcraft | Apache-2.0 |
| **edge-tts** (voice) | pip package, Microsoft Edge read-aloud service | LGPL-3.0 (library) — service terms apply to the audio |
| **faster-whisper / whisper** (captions from audio) | pip packages | MIT |
| **Chromium** + **FFmpeg** (render) | sandbox binaries | BSD-style / LGPL-2.1+ |

## Research cited in `references/hooks.md`

The hook statistics come from published studies and data reports (OSF preprint on 46,605 TikTok
hooks; KCL SocInfo micro-video study; Ames Create 1,239-video analysis; The Content Labs 14,424
video study; an 80-video TikTok motivational study; a 53-participant Indian Reels experiment).
Each is named with its sample size in the text; treat them as directional evidence, not law.

## Attribution in output

No attribution is required for a video made with this skill — the SFX are CC0. Keep this file
with the project anyway so the sources travel with the audio.
