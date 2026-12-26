# Reel without a presenter

The example [examples/bold/scenes.json](../../examples/bold/scenes.json) is a 30 second reel made of type and graphics, in Hinglish. It has thirteen scenes and no voice.

## 1. See it as pictures

```
python studio.py make examples/bold/scenes.json --stills
```

The project is `projects/bold-make`. `stills.jpg` shows one picture for each of the thirteen scenes: huge black and red type on comic yellow, a rubber stamp over "Namaste", a spinning word, an alarm clock, a phone that shows a reel.

![The thirteen scenes of the example](bold.jpg)

## 2. Check

- Can you follow the story from the pictures alone?
- Is any caption hard to read on its background?
- Is every word on screen spelled right?

## 3. Change something

Open `projects/bold-make/scenes.json`, not the one in `examples`. Change a `say` or a `text`, then:

```
python studio.py make projects/bold-make --stills
```

A name that is wrong is found at once, for example `no setting "caption"` with `did you mean captions?`.

## 4. Draw it

```
python studio.py make projects/bold-make --draft
python studio.py make projects/bold-make
python studio.py finish projects/bold-make
```

## Start from your own words

Write `script.txt` with one scene on each line. No scene numbers and no camera notes are needed.

```
python studio.py make script.txt --look neon --stills
```

The studio chooses pictures by rules. Treat that as a first draft: open `scenes.json` and choose better ones, scene by scene. All settings are in [scenes-format.md](../scenes-format.md).

## Add a voice

```
python studio.py make projects/bold-make --voice voice.mp3 --lang hi --stills
```

Read the script aloud in one take, scene by scene, and record it. All scenes move to fit the recording. If the recording gives another number than the script, the render stops.
