# Paper-cut reel

The example [examples/paper-cut/scenes.json](../../examples/paper-cut/scenes.json) tells a short story in cut paper: a boy, his phone at night, and an old alarm clock. Everything is drawn by the studio. No pictures are needed.

## 1. See it as pictures

```
python studio.py make examples/paper-cut/scenes.json --stills
```

`projects/paper-cut-make/stills.jpg` shows twelve scenes: a jointed paper boy, a phone, a clock at night with phones falling, a cutting mat with labelled things, two cards with a cross and a tick.

![The twelve scenes of the example](paper-cut.jpg)

## 2. How a scene is built

```json
{"say": "Subah alarm chillaya, aur aap phir late.",
 "bg": "bg-paper-hills",
 "show": [{"fx": "paper-things", "opts": {"items": "bell", "y": ".26", "size": "1"}},
          {"fx": "paper-people", "on": "aur aap", "opts": {"cast": "boy::walk::worried"}}]}
```

The bell is there from the start. The boy walks in when "aur aap" is said. `cast` is who, pose and mood. All people, poses, moods and things:

```
python studio.py describe paper-people
python studio.py describe paper-things
```

Other paper effects: `paper-title`, `paper-number`, `paper-list`, `paper-versus`, `paper-bubble`, `paper-chart`, `paper-drive`, `paper-rain`.

## 3. Check

- Does a person cover a label? Move the thing up with `"y": ".22"` or take the label out.
- Do falling things hide the title? Lower `count`, or let them start later with `on`.
- Are the captions over a face? Move them for the whole reel: `"captions": ["cap-paper", {"y": "0.76"}]`.

## 4. Draw it

```
python studio.py make projects/paper-cut-make
```

Paper moves at 12 poses a second on purpose, like stop motion. That is the look and not a fault.

For real cards, shadows and torn scene changes, see [film paper](6-film-paper.md).

## Your own story

```
python studio.py make script.txt --look paper --hero woman --stills
```

`--hero` chooses the person who appears most when the script is turned into scenes.
