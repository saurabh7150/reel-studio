# scenes.json

The file behind a reel without a presenter. `python studio.py make script.txt` writes the first version from your script. You, or an AI, then make it better and run `make` again. You can also write it yourself from the start.

`python studio.py describe scenes` prints the same settings in short.

## A complete small example

This is [examples/small-scenes/scenes.json](../examples/small-scenes/scenes.json).

```json
{
 "look": "bold",
 "voice": "none",
 "music": "upbeat",
 "scenes": [
  {"say": "Your plants are *not* thirsty.",
   "bg": "bg-halftone",
   "show": [{"fx": "tight-type", "opts": {"text": "PLANTS ARE|NOT THIRSTY", "pick": "2", "hl": "#ff3d2e", "color": "#1a1024"}}]},
  {"say": "Before you water, check the soil with one finger.",
   "bg": "bg-gradient", "bg_opts": {"color": "#0b3f5c", "color2": "#1f8a84", "color3": "#f5b72e"},
   "show": [{"fx": "glass-pill", "on": "check the soil", "opts": {"text": "Check the soil", "icon": "eye"}}]},
  {"say": "Dry? Give 200 millilitres and stop.",
   "bg": "bg-sunset", "cut": "cut-flash", "drop": true,
   "show": [{"fx": "payoff-tag", "on": "200 millilitres", "opts": {"text": "200 ml", "label": "then stop"}, "sfx": "ding"}]},
  {"say": "Save this for your next watering day.",
   "bg": "bg-gradient", "bg_opts": {"color": "#0b3f5c", "color2": "#1f8a84", "color3": "#f5b72e"},
   "show": [{"fx": "basic-headline", "opts": {"text": "Save this for *watering day*", "color": "#f5b72e"}}]}
 ]
}
```

```
python studio.py make examples/small-scenes/scenes.json --stills
```

This makes the project `projects/small-scenes-make` with `stills.jpg`. After a change in `projects/small-scenes-make/scenes.json`, run `python studio.py make projects/small-scenes-make --stills`. Without `--stills` it draws the film.

Name the file, not the folder, when you start from an example. With a folder, `make` works inside that folder.

## Settings of the whole reel

| Setting | What it is |
|---|---|
| `look` | `paper`, `film-paper`, `bold`, `neon`, `class` or `luxe`. It sets captions, cuts, music and the first choice of effects. |
| `voice` | A recording such as `"voice.mp3"`, `"elevenlabs:VOICE_ID"`, or `"none"`. |
| `voice_words` | Word times that came with the recording, such as the JSON from ElevenLabs or `[{"w": "hello", "s": 0.4, "e": 0.7}]`. Then the studio does not have to listen, which saves about a minute. |
| `lang` | Language of the voice, such as `"hi"` or `"en"`. |
| `music` | A style from `python studio.py sounds` (`desi`, `upbeat`, `calm`, `tense`, `bold`), a music file, or `"none"`. |
| `music_level`, `sfx_level` | Loudness of the music and the sound effects, 0 to 1. |
| `captions` | `false` for none, or a style with its options: `["cap-paper", {"y": "0.76"}]`. Left out: the style of the look. |
| `cuts` | Scene changes to take in turn, such as `["cut-bars", "cut-flash"]`. Left out: those of the look. |
| `brand` | Your `brand.json`: a logo tag in the opening and an end card. See [brand.md](brand.md). |
| `opening` | `false` lets the first scene build up slowly. Left out, everything in it is complete in the very first frame. |
| `hero`, `friend` | The paper people used when a script is turned into scenes. They change nothing later. |
| `place` | One take through `street`, `night`, `road` or `home`, used when a script is turned into scenes. |
| `people` | Your own paper characters, or a file with them. See [characters.md](characters.md). |
| `assumed` | Numbers shown as an example that nobody says. The word "example" must stand beside them. |
| `confirmed` | Numbers a person has checked by ear. `python studio.py confirm` writes it. |
| `scenes` | The scenes, in order. |
| `note` | Anything you want to remember. |

Files are named from the folder of `scenes.json`.

## Settings of one scene

| Setting | What it is |
|---|---|
| `say` | The words of this scene. Required. They are the script: captions use this spelling, and numbers on screen must be in some `say`. |
| `speak` | The same words for ElevenLabs only, when it needs other letters or a direction such as `[whispers]`. |
| `bg`, `bg_opts` | The background and its options. |
| `show` | What is in front: a list of effects. |
| `cut` | How this scene starts: a transition, or `"none"` for a plain cut. |
| `captions` | `false` hides the captions in this scene. |
| `drop` | `true`: the music opens up here. Mark one scene at most. Without a mark the studio chooses one near the middle. |
| `brand` | `true`: the logo tag comes back in this scene. |
| `note` | Anything you want to remember. |

Transitions: `paper-rip`, `paper-sheets`, `paper-strips`, `paper-scissors`, `paper-peel`, `paper-crumple`, `paper-iris`, `cut-bars`, `cut-iris`, `cut-flash`. When two scenes in a row have the same background and options, the place goes on and there is no transition unless you set `cut`.

## The first scene

Most people who leave do so before three seconds, so scene 1 is complete and moving in its first frame. These effects are made for it: `open-headline` (words with people or a thing), `open-number`, `open-strike` (a belief, then the answer), `open-versus` (two claims), `open-chat` (messages), `open-talk` (two people talk), `open-call` (a ringing phone), and for amounts `open-tear`, `open-grow` and `open-months`. They work in later scenes too. With a voice, the messages, the strike and the amounts wait for the words.

`python studio.py openings PROJECT` draws every opening that fits your first line, side by side. `--pick 2` puts number 2 into `scenes.json`. `python studio.py hookcheck PROJECT` measures the finished film. `python studio.py crossing PROJECT --pictures` saves marked pictures of the moments when something passes in front of a face or of words; stills miss those.

## One take through one place

`python studio.py make script.txt --look paper --place street` tells the whole script in one place. There are no cuts: the camera travels from one spot to the next on the beat, and whoever is in both spots walks along. Places: `street`, `night`, `road`, `home` (every spot is another room). It suits a story with two characters, see [characters.md](characters.md). It works in every look but `film-paper`.

Each scene then holds one spot of `open-place`, written as `words::who/pose/mood::who/pose/mood`, or `words::who/pose/mood::thing`:

```
{"say": "Wait. One question first.",
 "show": [{"fx": "open-place", "opts": {"place": "street", "items": "Wait. *One question.*::man/stand/shock::friend/stop/calm"}}]}
```

Scenes in a row with the same `place` and colours become one take. A scene with another effect between them, such as an amount, is a normal cut. Set `cut` in a scene when you want a cut there too. With the pose `talk` the mouth moves with the voice.

## Amounts people can see

A line with two amounts or two lengths of time gets one of these by itself. The sizes are true, so give the real amounts.

| Effect | Shows | Example |
|---|---|---|
| `open-tear` | A note loses its true share. What is left is written on it. | `"from": "₹2,000", "to": "₹1,500", "part": "fees", "cast": "man::stand::happy::shock"` |
| `open-grow` | 2 to 4 piles as high as their amounts. With two, the extra part gets its own colour, and a missing part is a dashed gap. | `"items": "Price::₹800\|You pay::₹1,100", "thing": "coin"` (or `note`, `bar`) |
| `open-months` | Every month is a page. Extra months drop in, saved months fall off. | `"from": "36 months", "to": "60 months"` |

`cast` is one person who watches: `who::pose::mood::mood afterwards`. The change comes when the voice says the second amount; `at` (or `times` for the piles) sets it by hand. Write amounts in figures: `₹1,90,500`, `8.5 lakh`, `$200`. Under 8% difference two piles look alike, so use `open-tear` there.

Some effects already show the whole sentence, for example `open-headline`, and `tight-type` in the look `bold`. The captions hide themselves in those scenes.

## Settings of one effect in `show`

| Setting | What it is |
|---|---|
| `fx` | Name of the effect. Search with `python studio.py effects WORD`. |
| `opts` | Its options. `python studio.py describe NAME` lists them. |
| `on` | Words from this scene's `say`. The effect starts just before they are said. |
| `for` | Seconds it stays. Left out: until the end of the scene. |
| `start`, `end` | Seconds **from the start of the scene**, not of the film. `start` wins over `on`, and `end` over `for`. |
| `sfx` | Name of a sound from `python studio.py sounds`, or `""` for silence. |
| `ready` | Seconds the effect is already along when it appears. `1.2` skips its entrance. The first scene gets this by itself. |
| `images` | A picture or folder, named from the project folder. Put it there yourself. |
| `seed`, `hold`, `note` | As in [plan-format.md](plan-format.md). |

Prefer `on` to `start`. With `on` the picture still fits after the voice changes.

## Marks inside the words

- `*word*` marks a key word, `*two words*` marks both. In `say`, captions show it in the second colour. In `basic-headline` and `serif-close` it gets the colour. In `paper-title` the line with stars gets the second paper colour.
- `|` starts a new line in stacked titles such as `tight-type` and `paper-title`. In lists it splits the entries. In `basic-headline` it would be printed, so leave it out there.
- `::` splits an entry from its label: `"items": "clock::Late|bell::Alarm"`.

## Voice and timing

- `"none"`: the words get about 2.7 words a second and the captions carry the reel.
- A recording: the studio listens to it, takes out pauses over half a second, and moves every scene to fit. Each scene must be said. If the voice seems to say another number than `say`, the render stops until you fix `say` or confirm the number.
- `elevenlabs:VOICE_ID`: needs `ELEVENLABS_API_KEY=...` in a file called `.env` in the studio folder. It uses credits of that account. Speech made on the free plan may not be used commercially.
- Scene changes sit in the pause between two scenes, on a beat of the music when one is close.

## Things that go well

- 6 to 12 words in a scene, 20 to 35 seconds in all. A scene under a second gets a warning.
- Words for `on` in the first half of the sentence, so there is time to read.
- White captions and glass effects need a dark background. `bg-halftone` and `bg-notebook` are light: use dark letters there.
- In `paper`, a person stands in the middle. Put a title at `"y": ".17"` above. Next to a person use one thing without a label.
