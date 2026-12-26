# Effects engine

181 effects and caption styles, written as web pages that are drawn frame by frame. The same second always gives the same picture, so what you see in a still is what you get in the video.

The person in the clip is cut out first. That is how words can sit behind a head and rooms can change behind a person.

## Three steps

```bash
python studio.py prep clip.mp4 work           # frames, cut-out, face position (about 90 s for 8 s of video)
node fx/render.mjs plan.json stills --still 1.2,3.4      # look first
node fx/render.mjs plan.json out.mp4                     # then render
```

Leave `work` out of the plan to make graphics with no footage.

## The plan

```json
{
  "work": "work",
  "words": "words.json",
  "duration": 8.0,
  "audio": "voice.wav",
  "effects": [
    {"fx": "grade", "start": 0, "end": 8, "opts": {"look": "clean"}},
    {"fx": "tight-type", "start": 0.4, "end": 2.6, "opts": {"text": "DON'T|SELL|THE CAR", "pick": "2"}},
    {"fx": "cap-clean-pop", "start": 2.6, "end": 8, "opts": {"hl": "#ffe23f"}}
  ]
}
```

- Times are seconds. Paths are relative to the plan.
- `words.json` is `[{"w": "word", "s": 0.4, "e": 0.7}]`. Captions follow it. Put stars around a key word: `*cash*`.
- `images`: a folder or a picture for effects that show screenshots, posts or photos.
- No `audio`: the sound of the clip is kept.
- Options: `--scale 0.5` draft size, `--jobs 4` pages at once, `--still 1,2` pictures only, `--crf 17` quality.

## Find an effect

`python studio.py effects money` searches by word. The full list with every option is in [docs/EFFECTS.md](../docs/EFFECTS.md).

## Rules that keep it looking good

1. Replace every sample text. The renderer prints `SAMPLE TEXT STILL IN USE` when something is left.
2. One or two effects for each idea, 1.5 to 4 seconds each. Captions step aside when an effect shows the same words.
3. Look at stills before every full render. Check the face is clear and the text is spelled right.
4. `NEEDS A CLIP` means the effect is empty without footage.

## Add your own

Add a file in `web/fx/`, or add to one that is there:

```js
import {def} from '../engine.js';
import * as K from '../kit.js';
def('my-title', {cat: 'statement', cue: 'when to use it', desc: 'What it does', opts: {text: 'Hello'}}, c => {
  const box = K.el(c.front, K.abs(60, c.y(200), 960) + `font:800 120px/1 ${K.F.mont};color:#fff`, K.esc(c.o.text));
  return t => K.put(box, {y: K.lerp(80, 0, K.pr(t, 0, .3, 'back')), o: K.pr(t, 0, .1)});
});
```

`c.front` is over the person, `c.behind` is between person and room, `c.y(h)` is a safe height below the chin, `c.person({s, x, y})` moves the cut-out. Never use the clock or plain `Math.random()`: use `t` and `c.r()`, or frames will not match.
