# Effects engine

230 effects, backgrounds, transitions and caption styles, written as web pages that are drawn frame by frame. The same second always gives the same picture, so a still shows exactly what the film will show.

When a filmed clip is used, the person can be cut out of the background. That is how words sit behind a head. The studio cuts out only the frames where an effect needs it, because this is slow work.

Most people don't need this folder. Use `python studio.py render`, which checks the plan, makes missing cut-outs, draws, mixes the sound and checks the film.

## Files

| File | What it does |
|---|---|
| `prep.py` | turns a clip into frames and face positions, and cuts out the person where a plan needs it |
| `render.mjs` | draws a plan as a film or as pictures |
| `film.mjs` | notes where every paper card is, for the look film-paper |
| `sheet.mjs`, `gallery.mjs` | pictures of effects, to choose by eye |
| `preview.mjs`, `preview/` | the preview page in the browser |
| `catalog.mjs` | writes `effects.json` and `docs/EFFECTS.md` from the effects |
| `web/engine.js`, `web/kit.js` | the engine and the shared drawing helpers |
| `web/fx/*.js` | the effects themselves |
| `effects.json` | every effect with its options and limits; made by `catalog.mjs`, don't edit it |
| `models/` | cut-out, face and text finder models |

## Use the parts alone

```bash
python fx/prep.py clip.mp4 projects/mine/work                          # frames and face positions
python fx/prep.py --cut projects/mine/work --plan projects/mine/plan.json   # cut-outs this plan needs
node fx/render.mjs projects/mine/plan.json pictures --still 1.2,3.4
node fx/render.mjs projects/mine/plan.json out.mp4
```

Use the Python that setup made: `.venv/bin/python`, or `.venv\Scripts\python.exe` on Windows. The plan is explained in [docs/plan-format.md](../docs/plan-format.md). Options of `render.mjs`: `--scale 0.5` for a small picture, `--jobs 4` for the number of pages at once, `--crf 17` for quality, `--gpu on|off`, `--fresh` to draw every part again.

## Find an effect

`python studio.py effects money` searches by word. `python studio.py describe NAME` shows one with its options. `python studio.py sheet - out.jpg tight-type,glass-pill` draws them side by side. The full list is in [docs/EFFECTS.md](../docs/EFFECTS.md).

## Add your own

Add a file in `web/fx/`, or add to one that is there:

```js
import { def } from '../engine.js';
import * as K from '../kit.js';
def('my-title', { cat: 'statement', cue: 'when to use it', desc: 'What it does', opts: { text: 'Hello' } }, (c) => {
  const box = K.el(c.front, K.abs(60, c.y(200), 960) + `font:800 120px/1 ${K.F.mont};color:#fff`, K.esc(c.o.text));
  return (t) => K.put(box, { y: K.lerp(80, 0, K.pr(t, 0, 0.3, 'back')), o: K.pr(t, 0, 0.1) });
});
```

- `c.front` is over the person, `c.behind` is between the person and the room.
- `c.y(200)` is the top of a 200 pixel high box at a safe height below the chin.
- `c.person({ s, x, y })` moves the cut-out.
- Never use the clock or plain `Math.random()`. Use `t` and `c.r()`, or the frames will not match.

Then write the lists again, and look at your effect:

```bash
node fx/catalog.mjs --write
python studio.py describe my-title
python studio.py sheet - my-title.jpg my-title
```
