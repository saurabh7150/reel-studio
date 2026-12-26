# Reel Studio

A studio for making vertical videos on your own computer, with Claude as the editor. You give it a talking clip, a long podcast or just an idea. It gives back a finished 1080 x 1920 reel with captions, effects and sound.

There is no subscription and your videos are never uploaded: listening, cutting out the person, drawing the effects and rendering all run on your machine, without a graphics card.

## What you can use it for

![Some of the effects, drawn without any footage](docs/effects.jpg)

| You have | You want | Tool |
|---|---|---|
| A clip of someone talking | A finished reel in one of 14 looks | `reel` |
| A podcast, webinar or interview | The best moments as vertical clips, scored | `clips` |
| A wide video with one or more people | 9:16 that follows whoever is speaking | `reframe` |
| One sentence that needs a punch | 135 effects and 46 caption styles | `effects`, `render` |
| No footage at all | Titles, charts, counters, maps and cards as video | `render` |
| A reel you like | Its pace and colours as your own style | `style` |
| A YouTube tutorial | A Claude skill, a written procedure and a prompt | `skill` |
| A business | A score for how often AI recommends it, and who it names instead | `audit` |
| A local shop or clinic | A fast website that people and AI can read | `site`, `sitecheck` |
| Any other job | 39 open tools, with advice on which to pick | `toolbox` |

So it is a reel studio first. The last four are for the work around the reels: learning a method from a video, getting a client found, and giving the reel a page to send people to. Together they cover what a small content agency does for a client.

## Start

You need [Python](https://www.python.org) 3.10 or newer, [Node.js](https://nodejs.org) 20 or newer, [ffmpeg](https://ffmpeg.org) and Google Chrome.

```bash
git clone https://github.com/sayantann11/reel-studio.git
cd reel-studio
python studio.py setup      # installs the rest, about 2 GB with the speech model
python studio.py check      # says what is missing and how to get it
```

On Mac and Linux the command may be `python3`.

### The easy way: ask Claude

Open the folder in Claude Code and say what you want. Seven skills in `.claude/skills` tell Claude how to run each tool.

> Make a reel from talk.mp4. It is in Hindi, about loans, calm and trustworthy.

> Find the 3 best clips in podcast.mp4 and export them.

> Turn this tutorial transcript into a skill.

> Does ChatGPT recommend my clinic in Pune?

### By hand

```bash
python studio.py styles                                      # the 14 looks
python studio.py reel talk.mp4 --style glass --stills        # plan it and look at pictures
python studio.py reel --render projects/talk-reel            # render it
```

## The studio, room by room

```
studio.py          the front door: every command starts here
fx/                effects engine: 135 effects, 46 caption styles
editor/            reel maker, clip finder, speaker framing, style copier
sound/             18 sound effects, made from code
yt-to-skill/       video to skill
ai-visibility/     AI search audit
site-kit/          business website and AI readiness check
toolbox/           guide to 39 open tools and a downloader
docs/EFFECTS.md    every effect with its options
projects/          your work, never sent to GitHub
.claude/skills/    how Claude uses each tool
```

## How a reel is made

1. **Listen.** Every word gets a time. Hindi works, and is written as Hinglish on screen unless you add `--hindi-letters`.
2. **Tighten.** Silence, "um" and repeated first tries are cut.
3. **Frame.** Wide video becomes 9:16 on the speaker.
4. **Cut out.** The person is separated from the room, so words can go behind the head.
5. **Plan.** For each sentence, the number, the "no" or the key word gets an effect from the chosen look. It is all in `plan.json`, which you can edit.
6. **Look.** Still pictures come first.
7. **Render and check.** Size, length, loudness, peaks and black frames are tested.

A 10 second clip takes about 3 to 4 minutes on a 4 core machine with no graphics card. A one minute reel takes about 15 to 20.

## The 14 looks

| Look | For |
|---|---|
| `clean` | Any talking clip |
| `dreamscape` | Hopes, stories, imagine if |
| `spotlight` | Secrets, one big claim |
| `tight-type` | Strong opinions, warnings |
| `echo` | Rhythm, repeated points |
| `backdrop` | List of topics, one colour per point |
| `glass` | Finance, apps, calm trust |
| `glow-trail` | Night look, tech, premium |
| `flower` | Festival, thanks, happy news |
| `collage` | Stories, about me, culture |
| `paper` | Explainers, news, money lessons |
| `podcast` | Clips from long talks, two people |
| `editorial` | Premium brands, calm voice |
| `data` | Numbers, loans, savings |

Copy one in `editor/styles.json` to make your own.

## Know before you publish

- **Check numbers and names.** Automatic listening makes mistakes. In a test, a spoken "10 lakh" was written as "10,00,00,000". The tool lists every number it heard so you can check.
- **Replace sample text.** The effects come with example words. The renderer names any that are still there.
- **Scores are rules.** Clip scores sort the list. They do not predict views.
- **AI answers change.** Treat an audit as a snapshot, and repeat it monthly.
- **Effects use what you give them.** Never show reviews, results or follower counts that are not real.
- Tested on Linux. It is written to run on Windows and Mac too, but has not been tried there yet.

## Where it comes from

The tools here were written from scratch to do the jobs of products that are closed, paid or for Mac only. They share no code or artwork with them. Fonts, models and libraries by others are listed in [CREDITS.md](CREDITS.md).
