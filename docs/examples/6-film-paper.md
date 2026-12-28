# Film paper

`film-paper` is an optional look for reels without a presenter. It shows the same people, things and backgrounds as `paper`, but every piece is a real card in Blender: it has thickness, it lies on other cards and it throws a shadow. Between scenes the last picture becomes a sheet that is ripped, cut with scissors, pulled into strips, crushed, peeled off, torn open from the middle, or covered with coloured sheets.

![The paper-cut example in the look film-paper](film-paper.jpg)

## When to use it

- Use it for a story that deserves the finish, when 30 to 50 minutes of drawing is fine.
- Use `paper` for the same story in a few minutes, and `bold`, `neon`, `class` or `luxe` when the topic is not a paper story. Not every reel should be paper.

## 1. Set it up once

```
python studio.py setup --film
```

This fetches Blender, about 430 MB. For some Python versions there is no package. The command then says how to install the Blender app, and the studio finds that by itself. If it is in an unusual place, set `BLENDER` to its full path.

## 2. Get the story right in the quick look

```
python studio.py make script.txt --look paper --stills -o projects/story
```

Edit `projects/story/scenes.json` as in [the paper-cut example](3-paper-cut.md). Both looks read the same file.

## 3. Switch, and look

```
python studio.py make projects/story --look film-paper --stills
```

`stills.jpg` now comes from Blender, half size, in a minute or two. To judge timing, `make projects/story --draft` draws the quick paper look, with the same timing.

## 4. Draw it

```
python studio.py make projects/story
```

It prints how many minutes are left. You can stop it: pictures that are finished are kept in `film/shots`, and the next run takes only those that are missing or changed.

## Good to know

- Backgrounds must be `bg-paper-...`. Other backgrounds would hide the scene, so they stop the render.
- Captions, and effects that are not paper, are drawn on top as usual.
- `cuts` chooses the scene changes: `paper-rip`, `paper-scissors`, `paper-strips`, `paper-crumple`, `paper-peel`, `paper-iris`, `paper-sheets`. `"cut": "none"` gives a plain cut. In the quick look they are simple coloured sheets.
- A new paper effect or thing in `fx/web/fx/k_paper.js`, `people.js` or `props.js` works in both looks. There is nothing to build twice.
- A graphics card is used when Blender finds one. `STUDIO_FILM_CPU=1` turns that off.
