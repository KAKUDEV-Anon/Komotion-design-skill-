# Reactivity — everything reacts to the voice and the captions

A reel that talks while a picture sits still is a podcast with a screen. In this skill the
**picture reacts to every sentence**: when the voice names a thing, that thing appears; when it
lists, the list builds; when it says "send", a file moves.

## 1. The three laws

1. **Captions say what the visuals do.** The caption text is not only a transcript — it describes
   the action on screen ("Opening the terminal…", "Sending the file…"). The voice says the line,
   the caption mirrors it, the visual performs it.
2. **Every spoken noun and verb has a visual response.** Match the word to an action from
   `assets/keywords.json` (1000+ keyword → action rules, 75 action categories) and fire it at the
   word's timestamp.
3. **Nothing sits still for more than 2.5 s.** In a long video this is the difference between a
   film and a slideshow. Every 2.5 s window must contain a new element, a move, a cut or a
   change of state.

## 2. The six canonical reactions

| Voice says | Screen does |
|---|---|
| "First… second… third…" (a list) | the screen clears to the essentials, points appear **one at a time as each is spoken** — numbered badge + label, 30 ms stagger, the current point highlighted |
| "Install the package" | a terminal window with the command typing on and a **download / loader bar** filling |
| "His net worth grew to $2.4B" | an **animated chart** (2D bars or a 3D column chart) climbing, a counter rolling to the number |
| "Create a file called index.html" | a file card appears in the tree, its name types on |
| "Open the code editor" | a code-editor window opens, the file loads, the cursor blinks |
| "Send the file" | the file card **flies to a destination**, a progress ring fills, a tick lands |

Plus: a list whose items have icons → **icon + name rows**, not plain bullets.

## 3. How the keyword system works

`assets/keywords.json` ships with the skill: **1,289 keyword rules across 72 actions**.
`scripts/gen_keywords.py` rebuilds it after you add a keyword or a category:

```bash
python3 scripts/gen_keywords.py --out keywords.json
```

```json
{ "actions": { "terminal-install": { "visual": "terminal window, command typing on, progress bar filling",
                                     "build": "k-terminal + k-loader-bar, type-on the command" } },
  "rules":   [ { "a": "terminal-install", "k": ["install", "installing", "npm install", "pip install", ...] } ] }
```

`assets/reactivity.js` watches the word timeline and fires the action:

```html
<script src="./reactivity.js"></script>
<script>
  const rx = new Reactive();
  rx.set(keywordsJson);                       // assets/keywords.json
  rx.on('terminal-install', (e) => {
    // build the terminal scene once, show it between e.start and e.end
    termEl.style.opacity = '1';
  });
  rx.attach(tl, voiceJson.words);             // [{w, start, end}] from voice.json
</script>
```

`rx.actionsAt(t)` returns the actions for the word being spoken — use it inside your own
`tl.onSeek` if you want to drive the DOM yourself. `rx.onAny(fn)` fires for every action.

**Action categories** (72): terminal-install · open-editor · create-file · file-send · download ·
list-points · chart-growth · chart-compare · counter · timeline · map · code · api · warning ·
success · idea · question · money · time · process · before-after · ai · security · network ·
device · app-ui · social · start · end · build · fix · test · deploy · docs · learn · search ·
chat · growth-hack · emotion · size · direction · quantity · move · speak · compare · scale-up ·
clock · space · nature · food · sport · health · money-flow · tip · number-word · progress ·
settings · notify · copy · delete · save · open · close · connect · disconnect · fast · slow ·
compare-price · file-type · ui-state · user · company.

Add a keyword: add it to a category in `gen_keywords.py` and re-run. Add a category: add an entry
to `CATS` (action, visual, build hint, keywords) and re-run.

## 4. Building a reactive scene

A scene = a container that is hidden, built once, and shown for the word's window:

```js
const rx = new Reactive();
rx.set(keywordsJson);

const list = document.createElement('div');
list.className = 'k-stack';
list.style.opacity = '0';
stage.appendChild(list);

rx.on('list-points', (e) => {
  // the caption that lists → the screen keeps only the important thing and the points
  headline.style.opacity = '0.25';
  list.style.opacity = '1';
  points.forEach((p, i) => {
    p.style.opacity = t >= p.start ? '1' : '0';   // each point appears when it is spoken
  });
});

rx.attach(tl, words);
```

Rules for a reactive scene:
- the scene is **built once** and toggled by opacity/transform — never rebuilt every frame;
- it is visible only while its words are spoken (start → end), plus a 0.2 s tail;
- the element that is *not* being talked about dims (opacity 0.25) or leaves;
- every appearance uses a speed graph (`swift` / `snappy` / `settle`) and a 20–40 ms stagger;
- it is one idea per beat — the list, the chart, the terminal, the file.

## 5. The 2.5-second rule

For anything longer than ~20 s, **no frame window of 2.5 s may pass without a change**:

- a new element appears, or an element leaves;
- a state changes (loading → done, off → on);
- the camera moves (push, snap, drift);
- a caption swaps, or the highlight moves;
- a chart grows, a counter rolls, a loader spins.

If a window has none of these, add an idle motion (`.k-anim-float`, `.k-anim-breathe`,
`.k-anim-shimmer`) to the main element and a small secondary action — a line drawing, a dot
blinking, a chip sliding.

## 6. Checklist

- [ ] Every spoken noun/verb has a visual response (keyword → action)
- [ ] Captions describe the visuals, not only the voice
- [ ] Lists appear point by point, synced to the voice
- [ ] Terminal / file / chart / editor scenes are built for their actions
- [ ] No 2.5 s window without a change (long form)
- [ ] Scene elements are built once and toggled — never rebuilt per frame
- [ ] Each appearance uses a speed graph, not linear
