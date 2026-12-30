# Pipeline — commands, multi-shot, troubleshooting

## Quick start

```bash
# from a working directory
cp <skill>/assets/engine.js   ./engine.js
cp <skill>/assets/starter.html ./composition.html
# edit composition.html, then:
node <skill>/scripts/render.mjs composition.html -o /scratch/output/reel.mp4
```

## Render command

```
node render.mjs <composition.html> -o <out.mp4> [options]

  -o, --out <file>        output mp4 (default out.mp4)
      --fps <n>           default: stage data-fps, else 30
      --width <px>        default: stage data-width, else 1080
      --height <px>       default: stage data-height, else 1920
      --duration <sec>    default: stage data-duration, else 10
      --from <sec>        start time (default 0)
      --audio <file>      mux an audio track (AAC 192k, -shortest)
      --crf <n>           x264 quality, default 16 (lower = better)
      --preset <name>     x264 preset, default medium
      --stills <t,t,t>    write PNG stills at these times
      --stills-dir <dir>  default ./qa
      --frames-dir <dir>  write the PNG sequence and skip encoding
      --chrome <path>     Chromium binary (default CHROME_PATH or system)
      --quiet
```

The renderer:
1. loads the page, reads `#stage` `data-width/height/fps/duration`;
2. sets the viewport to that size and reloads so layout matches;
3. if `--width/--height` differ from the stage size, scales the whole stage to fit
   (`document.documentElement.style.zoom`) — this is how a half-size draft renders without touching CSS;
4. awaits `window.__ready`, `document.fonts.ready`, and all `<img>` loads;
5. calls `window.__seek(t)` per frame, screenshots to PNG, pipes into FFmpeg.

## Draft → final workflow

```bash
# fast draft: half size, half fps, 4x faster
node render.mjs composition.html -o draft.mp4 --width 540 --height 960 --fps 15

# final
node render.mjs composition.html -o /scratch/output/reel-9x16.mp4 --fps 30 --crf 16
```

Keep the aspect ratio: the stage is scaled to fit, so 1080×1920 rendered at
`--width 540 --height 960` is exactly half size. A different ratio scales to fit and warns.

## Premade assets and 3D

`assets/kit.css` is the premade asset pack — link it and use the classes:

```html
<link rel="stylesheet" href="./kit.css">
```
```bash
# browse every block once, as a still
node render.mjs kit.html --stills 0 --stills-only --stills-dir qa --quiet
```

**3D with three.js.** Vendor the module next to the composition, then import it:

```bash
curl -sL https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.min.js -o three.module.min.js
node render.mjs three-starter.html -o three.mp4 --width 540 --height 960 --fps 15
```

The renderer launches Chromium with `--allow-file-access-from-files`, which is what lets an ES
module import from `file://`. If you render with your own browser, add that flag or serve the
folder over HTTP. WebGL is software-rendered here: draft at half size and keep geometry light
(see `references/3d.md`).

**Fonts.** Download the woff2 into the project folder (or link an `@fontsource` stylesheet from
jsdelivr — Chromium here can reach it) and await `document.fonts.ready` in `window.__ready`.

## Devices, video and SFX

```bash
# device mockups: copy both files next to the composition
# <div class="k-device k-device-phone"><div class="k-screen" id="phone"></div></div>
```
```js
Devices.html('#phone', '<h1>Your topic</h1>');
Devices.video('#laptop', './clip.mp4', { start: 0 });
Devices.attach(tl);        // sets video.currentTime = start + t on every seek
```

The renderer detects `<video>` elements and, before each screenshot, waits for the `seeked` event
plus one animation frame — without that every frame shows the previous frame's video. That costs a
little time per frame, so keep videos short and draft at half size.

```bash
# SFX: fetch the 14-effect pack once, then mix cues onto the finished film
python3 scripts/sfx_fetch.py --out ./sfx
python3 scripts/sfx_mix.py --in video.mp4 --out final.mp4 \
  --cue "0.8 pop-blip" --cue "1.4 whoosh-air" --cue "2.6 impact-boom" --cue "3.2 notify-chime"
```

Cue placement rules (transient on the cut, whooshes leading the cut) are in `sfx/cue-sheet.md`.

## Voice and captions

```bash
python3 scripts/tts.py script.txt --out voice.mp3 --json voice.json --voice en-IN-PrabhatNeural
python3 scripts/captions.py --voice voice.json --out captions.json --html captions.html --style hero
node render.mjs composition.html -o video.mp4 --audio voice.mp3 --fps 30
```

`tts.py` needs `pip install edge-tts` and an internet connection (it honours `$HTTPS_PROXY`).
`captions.py --voice voice.json` needs nothing else; `captions.py --audio file.mp3 --whisper`
needs `pip install faster-whisper` and downloads a model on first run.

In the composition: `const caps = new Captions({ style: 'hero' }); caps.set(json); caps.attach(tl);`
— the blocks are visible only between their `start` and `end`, so captions appear with the voice.
Full guide: `references/voice.md`.

## Multi-shot: one composition per shot, then concat

Render each shot to its own file, then join without re-encoding:

```bash
node render.mjs shot-01.html -o shots/s01.mp4 --fps 30
node render.mjs shot-02.html -o shots/s02.mp4 --fps 30
node render.mjs shot-03.html -o shots/s03.mp4 --fps 30

printf "file 'shots/s01.mp4'\nfile 'shots/s02.mp4'\nfile 'shots/s03.mp4'\n" > shots/list.txt
ffmpeg -y -f concat -safe 0 -i shots/list.txt -c copy shots/body.mp4

# add music to the joined body
ffmpeg -y -i shots/body.mp4 -i track.mp3 -c:v copy -c:a aac -b:a 192k -shortest final.mp4
```

All shots must share width, height and fps for `-c copy` to work.

## Beat-synced cuts

```bash
python3 scripts/beats.py track.mp3 --out beats.json --fps 30 --list
# -> {"bpm": 120.4, "beats": [0.5, 1.0, ...], "frames": [15, 30, ...]}
```

Use `frames` as cut points: `cutFrames = [0, 15, 30, 48, 72]` → shot starts = `frame / fps`.
Snap every shot boundary to the nearest beat frame so the cut lands on the transient.

## Audio

- Trim to the video length: `ffmpeg -y -i track.mp3 -t 8 -c copy trimmed.mp3`
- Loudness for social: `ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 out.wav`
- Add sound effects on cuts by layering a second audio file at the cut time, or mix in FFmpeg with `adelay` + `amix`.
- No audio in the composition itself is fine — pass `--audio` at render time.

## QA

```bash
ffmpeg -hide_banner -i out.mp4 2>&1 | grep -E "Stream|Duration"   # works everywhere

# if ffprobe is installed
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,codec_name,pix_fmt,nb_frames \
  -show_entries format=duration,size -of json out.mp4

# determinism check
node render.mjs composition.html -o a.mp4 --quiet && node render.mjs composition.html -o b.mp4 --quiet
md5sum a.mp4 b.mp4     # must match

# contact sheet of the whole piece
node render.mjs composition.html --stills 0,0.5,1,2,3,4,5,5.8 --stills-only --stills-dir qa
```

Then view the stills with the image viewer and run the checklist in SKILL.md.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `puppeteer-core not found` | not installed / not resolvable | `npm install puppeteer-core` in the working dir, or use the system global |
| `No Chromium found` | binary not at a standard path | `--chrome /usr/local/bin/chromium` or set `CHROME_PATH` |
| `Composition has no window.__seek` | engine.js not loaded or no Timeline created | include `engine.js`, call `new Timeline(...)` |
| Frames differ between runs | `Math.random`, `Date.now`, CSS animation, late font | determinism rules in SKILL.md |
| Layout wrong / clipped | viewport smaller than `#stage` | set `--width/--height` to match `data-width/height`, or vice versa |
| Render very slow | big frames × many frames, low memory | draft at half size / 15 fps; keep shots under 3 s; close other pages |
| Out of memory | many tabs, huge PNGs | one page, `--frames-dir` off, shorter duration |
| Text renders in the wrong font | web font not loaded before frame 0 | local `@font-face`, await `document.fonts.ready` in `window.__ready` |
| Audio cut short | `-shortest` trimmed at video length | expected — trim the track to match |
| Black or blank frames | element opacity 0 at t=0 and never animated | check the first shot list row |
| Video won't play on phones | missing `yuv420p` / `+faststart` | defaults already set — don't override `-pix_fmt` |
