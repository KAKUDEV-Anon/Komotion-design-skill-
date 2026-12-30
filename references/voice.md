# Voice and captions

A reel is usually a voiceover with the picture on top. This is the whole chain:
script → edge-tts → word timings → captions → render → mix.

```
script.txt  ──tts.py──▶  voice.mp3 + voice.json
                              │
                    captions.py│
                              ▼
                        captions.json  ──Captions.js──▶  composition
```

## 1. Voice with edge-tts

**House rules:** voice `en-IN-PrabhatNeural`, **energetic delivery** — brisk rate (+10%) and a
lifted pitch (+4 Hz); **no long pauses** — 0.15–0.25 s between lines, never more than 0.3 s;
naturalness comes from the writing (short sentences, commas, full stops, one idea per line).

**Hinglish scripts — write it the way it is spoken.** Hindi words in Devanagari, English words in
Latin, in the same line: `ये setup सिर्फ 2 minutes में हो जाता है — just run npm install.`
Never transliterate Hindi into Latin letters (`ye setup sirf 2 minutes me ho jata hai`) — the
TTS reads that wrong. If the user writes romanised Hinglish, convert it to Devanagari before
synthesising.

**If edge-tts breaks** (it is an unofficial endpoint): record or synthesise the voice any other
way, then get timings with `python3 scripts/captions.py --audio voice.mp3 --whisper --out
captions.json` (needs `pip install faster-whisper`). Everything downstream reads `voice.json`
shaped `{lines:[{start,end,text,words:[…]}]}` — write that file yourself and the rest of the
pipeline is unchanged.

**One caption system at a time.** If hero (3D centre) captions are used, no bottom 2D captions
are added unless the user asks for both.

**Wrapping (bottom pills).** Balance the lines — never leave a line with a single short chip (an
orphan). If line 3 is one word, re-wrap into two even lines. Caption glyphs stay ≥ 3% of the frame
height (58 px at 1920); never shrink them to make a line fit — rebalance instead.

**Never disagree with the card.** If an on-screen card says `§66D · 3 साल` and the caption says
`66D: तीन साल।`, that is a bug: same section label in both (with or without the §), same numeral
form (3 or तीन, not both), and no danda inside a pill.

```bash
pip install edge-tts
python3 scripts/tts.py script.txt --out voice.mp3 --json voice.json \
  --voice en-IN-PrabhatNeural --emotion energetic --gap 0.2
```

`script.txt` — one line per beat, `[emotion]` optional:

```
[excited] This changes everything.
[calm] Here is how it works.
[serious] Three steps. No fluff.
[hype] Let's go.
```

### What `[emotion]` really does (read this before promising anything)

edge-tts **cannot send custom SSML** — Microsoft's endpoint only accepts the SSML Edge itself
generates, so `[emotion]` tags are *not* sent to the service. `tts.py` maps each tag to the four
parameters the service does accept:

| tag | rate | pitch | volume |
|---|---|---|---|
| **energetic** (default) | +10% | +4Hz | +0% |
| neutral | +0% | +0Hz | +0% |
| calm | −5% | −2Hz | +0% |
| warm | +2% | +1Hz | +0% |
| serious | −3% | −3Hz | +0% |
| dramatic | −9% | −6Hz | +0% |
| whisper | −12% | −8Hz | −10% |
| excited | +12% | +6Hz | +0% |
| hype | +18% | +8Hz | +0% |
| happy | +8% | +4Hz | +0% |
| sad | −10% | −5Hz | −5% |

So the emotion comes from **three places**:

1. **The writing** — short sentences, commas, full stops, line breaks. This is 80% of it.
2. **The voice** — pick one that already has the energy. `en-US-AvaNeural` (bright, female),
   `en-US-AndrewNeural` (warm, male), `en-IN-NeerjaNeural` / `en-IN-PrabhatNeural` for Indian
   English, `en-GB-SoniaNeural` (measured).
3. **Rate / pitch** — a preset above, or `--rate=+10% --pitch=+4Hz` by hand.

If a project needs true acted emotion (laughing, whispering, shouting), edge-tts is the wrong
tool — say so and suggest recording, or a paid TTS with style support.

**Voices to try:** `edge-tts --list-voices | grep en-IN` lists the Indian English ones.

### Timing you get for free

edge-tts streams **WordBoundary** events — the exact start and duration of every word. `tts.py`
accumulates them into absolute seconds and writes `voice.json`:

```json
{ "voice": "en-US-AvaNeural", "duration": 4.09,
  "lines": [ { "text": "This changes everything.", "emotion": "excited",
               "start": 0.0, "end": 1.6,
               "words": [ {"w": "This", "start": 0.1, "end": 0.368}, ... ] } ],
  "words": [ ... ] }
```

That is better than transcription: no model, no guessing, word-accurate.

## 2. Whisper — when you don't have edge-tts timings

Use whisper when the audio already exists (recorded, or from another TTS):

```bash
pip install faster-whisper            # preferred: fast, CPU-friendly
python3 scripts/captions.py --audio voice.mp3 --whisper --model small --out captions.json
```

- `--model tiny|base|small|medium` — `small` is the sweet spot; `tiny` is fine for clean TTS audio.
- faster-whisper is used if installed, otherwise openai-whisper.
- Whisper is also useful to **verify** the script you got from edge-tts, or to caption footage.

## 3. Captions from the word timings

```bash
python3 scripts/captions.py --voice voice.json --out captions.json --html captions.html --style hero
```

Chunking rules (built in, and they matter):

- max 4 words / 26 characters per caption, split at punctuation
- **start = the first word's start** — a caption appears the moment the voice does
- minimum on-screen time 0.55 s (so it is readable), maximum 2.6 s
- no caption overlaps the next one
- the active word is highlighted (`.is-on`) while it is being spoken

## 4. Showing them — `assets/captions.js`

```html
<script src="./captions.js"></script>
<script>
  const caps = new Captions({ style: 'hero', className: 'k-text-3d' });
  caps.set(captionsJson);        // or caps.load('./captions.json')
  caps.attach(tl);               // exact: visible only between start and end
</script>
```

Three styles, all word-timed:

| style | where | size | look |
|---|---|---|---|
| `bottom` | lower third, inside the safe area | 46 px word pills | the normal captions — done properly |
| `hero` | centre of the frame | 118 px | the big "read it" caption |
| `word` | centre, one word at a time | 168 px | karaoke |

**Any text treatment works on captions** — pass `className`:

```js
new Captions({ style: 'hero', className: 'k-text-3d' });        // 3D extruded captions
new Captions({ style: 'hero', className: 'k-text-grad' });      // gradient captions
new Captions({ style: 'bottom', className: 'k-text-3d-accent' }); // 3D pills at the bottom
```

### Caption design rules

- **Choose the style with the user.** Ask: bottom captions, big centre captions, or one word at
  a time? Default to `hero` for short reels (≤ 12 s) and `bottom` for anything longer.
- Hero captions own the centre — keep the title and the subject out of the middle band while they
  are on, or drop the hero caption to `bottom` for those beats.
- Never show a caption for less than 0.5 s; never more than 2 lines.
- Hero captions: 3–5 words, one idea, no punctuation clutter.
- Bottom captions stay inside the safe area (`bottom: 250px` on 9:16).
- Keep the highlight: the spoken word in the accent colour is what makes captions feel synced.
- If the voice is in another language, captions are in that language — do not translate.

## 5. Putting it together

```bash
python3 scripts/tts.py script.txt --out voice.mp3 --json voice.json
python3 scripts/captions.py --voice voice.json --out captions.json --style hero
node scripts/render.mjs composition.html -o video.mp4 --audio voice.mp3 --fps 30
python3 scripts/sfx_mix.py --in video.mp4 --out final.mp4 --cue "0.8 pop-dry"
```

The composition reads `captions.json` (paste it in, or `caps.load('./captions.json')` — the
renderer allows file access). `--audio voice.mp3` muxes the voice at render time; SFX go on last
with `sfx_mix.py` so a re-render never loses them.

## 6. Checklist

- [ ] Voice exists and is the right voice for the audience (en-IN for Indian English)
- [ ] Emotion tags map to rate/pitch — the script itself carries the acting
- [ ] `voice.json` has word timings; captions start on the first word
- [ ] Caption style chosen by the user (bottom / hero / word)
- [ ] Captions use the same type system as the piece (3D, gradient, whatever)
- [ ] No caption shorter than 0.55 s, none overlapping
- [ ] Voice level −16 LUFS, final mix −14 LUFS
