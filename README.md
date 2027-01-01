# Reel Studio

Reel Studio makes vertical videos on your own computer. Give it a video of someone talking, a long podcast, or only a script. It gives back a finished 1080 x 1920 reel with captions, effects, music and sound.

You can run it yourself, or open the folder in an AI app such as Claude Code, Codex, Cursor, Copilot or Gemini CLI and say what you want. There is no subscription. Listening, cutting out the person, drawing and mixing all happen on your computer, and your videos are not uploaded.

![Twelve scenes of a paper-cut reel made from a script](docs/examples/paper-cut.jpg)

## Set it up

You need about 2 GB of free space for the first setup.

**Windows.** Download this project (green Code button, then Download ZIP), unpack it, and double-click `Setup Windows.bat`.

**Mac.** Download and unpack it the same way, then double-click `Setup Mac.command`.

The setup file looks for Python, Node.js, ffmpeg and Chrome, and asks before it installs a missing one. Then it installs the studio's own parts and tests every part. Your computer may warn you about a file from the internet, so read the file first if you like: it is plain text.

**Linux, or by hand.** Install [Python](https://www.python.org) 3.10 or newer, [Node.js](https://nodejs.org) 20 or newer, [ffmpeg](https://ffmpeg.org) and Google Chrome. Then run `python studio.py setup` in the folder.

> Windows and Mac setup are new. The Windows version has been tried only through Wine, a program that imitates Windows, and not yet on a real Windows PC. The Mac version has not been tried on a real Mac. If something fails, `selftest-report.txt` says what. Your name and folder names are taken out of that report.

## Quick start

Open a terminal in the folder. On Mac and Linux the command may be `python3`. On Windows you can type `.\studio` instead of `python studio.py`.

```bash
python studio.py check                                        # is everything there?
python studio.py make examples/bold/scenes.json --stills      # plan a sample reel, see it as pictures
python studio.py preview projects/bold-make                   # play it in the browser, change words and timing
python studio.py make projects/bold-make                      # draw the film
python studio.py finish projects/bold-make                    # cover, WhatsApp copy, caption draft
```

With your own video:

```bash
python studio.py reel talk.mp4 --style glass --script script.txt --stills
python studio.py render projects/talk-reel
```

## Or ask an AI

Open the folder in your AI app and say, for example:

> Make a reel from talk.mp4. It is in Hindi. The script is in script.txt. Calm look.

> Make a paper-cut reel about why plants die on balconies. No presenter.

> Find the 3 best clips in podcast.mp4.

The AI reads [AGENTS.md](AGENTS.md) by itself, and finds eight short job guides. If your AI is only a chat page and can't run programs, paste [docs/paste-into-chat.md](docs/paste-into-chat.md) into it with your idea. It writes one file, and you run `make` on it.

## What each tool does

| Command | You have | You get |
|---|---|---|
| `reel` | a video of someone talking | a finished reel in one of 14 looks |
| `make` | a script or an idea | a reel with nobody on screen, in one of 6 looks: paper-cut, film paper, comic, neon, chalkboard, gold |
| `openings` | a reel from `make` | several versions of its first 3 seconds, side by side, to pick from |
| `hookcheck` | any finished reel | what makes people leave early: a slow or empty start, a picture that stands still |
| `crossing` | any finished reel | the moments when something passes in front of a face or of words, as marked pictures |
| `clips` | a long video | its best parts as vertical clips, with a score and reasons |
| `reframe` | a wide video | 9:16 that follows the person who speaks |
| `style` | a reel you like | its rhythm, colours and caption place as a look of your own |
| `preview` | a project | a page in your browser to play it and change words, colours and timing |
| `validate`, `stills`, `render` | a plan | mistakes with fixes, pictures, the film |
| `finish` | a finished film | cover picture, small copy for WhatsApp, caption draft |
| `effects`, `describe` | a word such as "money" | effects that fit, with all their options |
| `sounds`, `beats` | | sound effects and music beds as files, the beat of a song |
| `skill` | a tutorial video or its transcript | step-by-step instructions an AI can follow |
| `audit` | a business | how often AI assistants recommend it, and who they name instead |
| `site`, `sitecheck` | facts about a local business | a fast website, and a check whether AI assistants can read it |
| `toolbox` | any other job | 39 open tools by other people, with advice |

`python studio.py COMMAND --help` shows every option. `make` can add [your logo and web address](docs/brand.md). [Your own characters](docs/characters.md) can come back in every reel. There are 154 effects, 47 caption styles, 15 backgrounds and 10 transitions: [see the list](docs/EFFECTS.md).

![Some of the effects, with their sample words](docs/effects.jpg)

## Film paper, an optional look

`film-paper` takes the same scenes as `paper` and builds them from real cards in [Blender](https://www.blender.org), with real light and shadows. Between scenes the last picture is ripped, cut, peeled or crushed. It is slow, so it is a choice for special reels and not the normal way. Set it up once with `python studio.py setup --film`, then:

```bash
python studio.py make examples/paper-cut/scenes.json --look film-paper --stills
```

![The paper-cut example in the look film-paper](docs/examples/film-paper.jpg)

More: [film paper](docs/examples/6-film-paper.md).

## How a reel is made

1. **Listen.** Every word gets a time. Hindi works, and is written in English letters unless you add `--hindi-letters`.
2. **Tighten.** Long pauses, "um" and repeated first tries are cut.
3. **Frame.** Wide video becomes 9:16 on the speaker.
4. **Plan.** Rules choose effects for each sentence. You or an AI improve the plan.
5. **Look.** Still pictures come first.
6. **Draw and check.** Size, length, loudness, peaks and black frames are tested.

Automatic listening makes mistakes: in one test a spoken "10 lakh" was written as "10,00,00,000". So numbers are locked. A number on screen that is not in your script stops the render. Without a script, a person has to listen and confirm it.

## The preview page

`python studio.py preview projects/NAME` opens the project in your browser. It is drawn by the same engine as the film. You can play it with sound, move through it, change effects and words, check for mistakes, save, and draw the film. Only your computer can open the page. Stop it with Ctrl+C.

## How long it takes

Measured on a computer with 4 cores and no graphics card:

| Job | Time |
|---|---|
| 8 second talking clip, look `clean`, from video to finished reel | 55 seconds |
| The same clip again in the look `echo`, which needs the person cut out | 1 minute 33 seconds |
| 30 second reel without a presenter, look `bold` | 1 minute 44 seconds |
| Pictures only of that 30 second reel | 8 seconds |
| 32 second reel in the look `film-paper` | 45 minutes |

`python studio.py speed` finds the fastest way to draw on your computer. A second run is quicker, because finished steps and unchanged parts of the film are kept.

## Honest limits

- The first plan is a draft by fixed rules. Someone with judgement, a person or an AI, has to improve it.
- Names are often heard wrongly. A script fixes that.
- Following the right speaker is a guess from faces and moving mouths. Check it when two people talk.
- Clip scores sort a list. They do not predict views.
- AI answers about a business change from day to day. Repeat an audit every month.
- ElevenLabs voices need your own account. Speech made on its free plan may not be used commercially.
- The studio never posts anything. That step is yours.
- The look `film-paper` was tested on Linux without a graphics card, with Blender 5.3 as a Python package. It should use a graphics card, or the Blender app, when it finds one, but that has not been tried.
- Tested on Linux. See the note about Windows and Mac above.

## Find your way

```
AGENTS.md          guide for any AI
studio.py          every command starts here
docs/              worked examples, file formats, list of effects
examples/          small projects you can run
projects/          your work, never sent to GitHub
core/              plan checker, number lock, reports
editor/            reel maker, script to reel, clip finder, framing
fx/                effects engine
paperfilm/         film paper: paper scenes built in Blender
sound/             sound effects and music
yt-to-skill/  ai-visibility/  site-kit/  toolbox/     the other tools
.claude/skills/    one short guide for each job
```

Worked examples: [talking video](docs/examples/1-talking-video.md), [no presenter](docs/examples/2-no-presenter.md), [paper-cut](docs/examples/3-paper-cut.md), [film paper](docs/examples/6-film-paper.md), [long video to clips](docs/examples/4-long-video-to-clips.md), [website](docs/examples/5-website-from-a-form.md). File formats: [plan.json](docs/plan-format.md), [scenes.json](docs/scenes-format.md).

The code here was written from scratch. Fonts, models, sounds and libraries by other people are listed in [CREDITS.md](CREDITS.md).
