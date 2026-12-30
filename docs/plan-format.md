# plan.json

A plan is one JSON object that says what happens on screen and when. `reel`, `clips` and `make` write one for you. You can also write one by hand, for a single effect or a whole film.

`python studio.py describe plan` prints the same settings in short. `python studio.py validate PROJECT` checks a plan and says how to fix each mistake.

For a reel made with `make`, edit `scenes.json` instead ([scenes-format.md](scenes-format.md)): `make` writes `plan.json` new every time.

## A complete small example

This is [examples/small-plan](../examples/small-plan). It needs no video.

```json
{
 "duration": 8,
 "script": "script.txt",
 "words": [
  {"w": "Your", "s": 0.2, "e": 0.4}, {"w": "plants", "s": 0.4, "e": 0.8}, {"w": "are", "s": 0.8, "e": 0.9},
  {"w": "not", "s": 0.9, "e": 1.2}, {"w": "*thirsty.*", "s": 1.2, "e": 1.8},
  {"w": "Check", "s": 2.4, "e": 2.7}, {"w": "the", "s": 2.7, "e": 2.8}, {"w": "*soil*", "s": 2.8, "e": 3.2},
  {"w": "with", "s": 3.2, "e": 3.4}, {"w": "one", "s": 3.4, "e": 3.6}, {"w": "finger.", "s": 3.6, "e": 4.1},
  {"w": "Then", "s": 4.8, "e": 5.0}, {"w": "give", "s": 5.0, "e": 5.2}, {"w": "200", "s": 5.2, "e": 5.8},
  {"w": "millilitres", "s": 5.8, "e": 6.5}, {"w": "and", "s": 6.5, "e": 6.6}, {"w": "stop.", "s": 6.6, "e": 7.1}
 ],
 "effects": [
  {"fx": "bg-gradient", "start": 0, "end": 8, "opts": {"color": "#0b3f5c", "color2": "#1f8a84", "color3": "#f5b72e"}},
  {"fx": "tight-type", "start": 0, "end": 2.2, "opts": {"text": "PLANTS ARE|NOT THIRSTY", "pick": "2", "hl": "#f5b72e"}},
  {"fx": "cap-clean-pop", "start": 2.2, "end": 8, "opts": {"y": "0.68", "hl": "#f5b72e"}},
  {"fx": "payoff-tag", "on": "200 millilitres", "for": 2.6, "opts": {"text": "200 ml", "label": "then stop"}, "sfx": "ding"}
 ]
}
```

Copy the folder to `projects/small-plan`, because the studio writes into the folder it works on. Then:

```
python studio.py validate projects/small-plan
python studio.py stills projects/small-plan
python studio.py render projects/small-plan --draft
```

`validate` answers `ok plan: 0 errors, 0 warnings`. It also fills in `start` and `end` where you wrote `on`.

## Settings of the whole plan

All paths are relative to the folder of `plan.json`. All times are seconds from the start of the film.

| Setting | What it is |
|---|---|
| `effects` | The list of what is on screen. The only setting every plan needs. |
| `duration` | Length of the film. Left out, it is the length of the clip, or the end of the last effect. |
| `work` | Folder with the frames of a filmed clip. `reel` and `clips` make it. Leave it out when there is no footage. |
| `words` | The spoken words: a file such as `words.json`, or the list itself. Captions and `on` need it. |
| `script` | Text file with what should be said. Every number on screen must be in it. |
| `people` | Your own paper characters, see [characters.md](characters.md). |
| `assumed` | Numbers shown as an example; the word "example" must stand beside them. |
| `confirmed` | Numbers a person has checked by ear, such as `["10 lakh"]`. `python studio.py confirm` writes it. |
| `voice` | Voice recording, for a film with no clip. |
| `film` | `true`: paper scenes are built and lit in Blender, as in the look `film-paper`. Backgrounds must be `bg-paper-...`. |
| `music` | Music file. It gets quieter while someone speaks. |
| `music_level` | Loudness of the music, 0 to 1. Left out: 0.34 under a voice, 0.8 alone. |
| `sfx_level` | Loudness of the sound effects, 0 to 1. Left out: 0.5. |
| `audio` | A finished sound file. `mix.wav`, or nothing, means the studio mixes voice, music and sound effects. |
| `style` | Name of the look the plan was made with. A note only. |
| `beats` | Times of the music beats. Written by `make`. |
| `scenes` | Start and end of each scene. Written by `make`; `stills` then takes one picture for each scene. |
| `fps` | Frames a second. Leave it out: 30. |
| `note` | Anything you want to remember. |

## Words

```json
{"w": "word", "s": 0.4, "e": 0.7}
```

`w` is the word with its comma or full stop, `s` and `e` its start and end. Stars mark a key word, which captions show in the second colour: `"*soil*"`. `"last": true` ends a caption line after this word. Words must be in order.

Fix a wrongly heard word here. The plan may show the same word as an effect text, so change it there too.

## Settings of one effect

| Setting | What it is |
|---|---|
| `fx` | Name of the effect. Find one with `python studio.py effects WORD`. |
| `start`, `end` | When it is on screen. |
| `on` | Spoken words that start it, such as `"200 millilitres"`. Then `start` and `end` are filled in for you, 0.12 seconds before the words. |
| `for` | Seconds it stays, together with `on`. Left out: 2.4. |
| `time` | `2` means the second time those words are said. Together with `on`. |
| `opts` | Options of the effect. `python studio.py describe NAME` lists them with their limits. |
| `images` | A picture, or a folder of pictures, for effects that show photos or screenshots. |
| `sfx` | Name of a sound effect from `python studio.py sounds`, or `""` for silence. Left out: the usual sound of that effect. |
| `words` | Its own timed words, counted from its own start. Rarely needed. |
| `seed` | A number that changes the random details. |
| `hold` | `true` keeps it from fading out at the end. |
| `ready` | Seconds the effect is already along when it appears. `1.2` skips its entrance, so it is complete in its first frame. |
| `said` | What is said there. For reading only. |
| `note` | Anything you want to remember. |

Later effects in the list are drawn over earlier ones of the same kind. Put a background (`bg-...`) first.

### Options

- Write values as text: `"pick": "2"`. Numbers without quotes also work.
- Text in most stacked effects: `|` starts a new line. In lists `|` splits the entries, and `::` splits an entry from its label. The description of each option says which one applies.
- `*stars*` colour a word in effects that have a "marked" word, such as `basic-headline`.
- Colours: `#ff5a3c`. A list of colours: `#ff5a3c|#ffd400`.
- An option that shows words must be written, or set to `""`. Otherwise the sample words would be on screen, and that is an error.

## What `validate` looks for

| Level | Code | Meaning |
|---|---|---|
| error | `unknown-key`, `unknown-effect`, `unknown-option` | A name is wrong. The message suggests the closest one. |
| error | `option-value` | A value is outside its limits or not in its list. |
| error | `sample-text` | An example text would be shown. |
| error | `number` | A number is not in the script, was only heard by the computer, or sounded different in the voice. |
| error | `time`, `duration` | Start, end or length can't work. |
| error | `missing-file`, `needs-footage`, `work` | A file or a filmed clip is missing. |
| warning | `too-fast` | Too many words for the time on screen. |
| warning | `overlap` | Two effects, or two caption styles, at once. |
| warning | `covers-face`, `under-buttons`, `under-header`, `off-screen` | The words sit in a bad place. |

Errors stop `render`. Warnings don't, but look at that moment in the stills. The checker does not see a caption under an effect: move captions with `"y": "0.68"` or end them sooner.

## The steps the studio remembers

`.steps.json` in a project keeps what was already done, such as listening and framing. A step is done again only when its input changed. The film is drawn in parts of two seconds, and only changed parts are drawn again. If you edited `plan.json` by hand, `reel` keeps your version; `--replan` starts a new one and saves yours as `plan-before.json`.
