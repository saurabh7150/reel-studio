---
name: make-from-script
description: Make a vertical reel with nobody on screen, from an idea or a script, as cut-paper scenes, comic type, neon, chalkboard or a gold premium look, with music and an optional voice. Use for "make a reel about...", faceless reels, explainers and paper-cut stories. Not for a video of someone talking (make-reel).
---

# Script to reel, no presenter

1. Get the facts from the person. Write 7 to 10 short lines, one scene on each: a hook in under 9 words, one idea in each line, one small action at the end. Never invent numbers, prices, reviews or results. Show the script to the person if it holds claims.
2. Choose a look with `python studio.py looks`: `paper`, `film-paper`, `bold`, `neon`, `class` or `luxe`. Pick what suits the topic; paper is one theme, not the default. `film-paper` is `paper` built from real cards in Blender: 30 to 50 minutes, so only when the person wants that finish.
3. `python studio.py make script.txt --look NAME --stills -o projects/NAME`. This writes `scenes.json`, a first draft made by rules.
4. `python studio.py openings projects/NAME`, open `openings.jpg`, and take the strongest first scene with `--pick N`. Try a sharper first line too: most people who leave do so before 3 seconds.
5. Rewrite the pictures in `projects/NAME/scenes.json` scene by scene. A short list of effects that work well is in `docs/paste-into-chat.md`, all settings in `docs/scenes-format.md`, exact options in `python studio.py describe EFFECT`. Time effects with `on` and words from the same scene.
6. `python studio.py make projects/NAME --stills`. Fix every problem it prints. Open `stills.jpg`: is the text easy to read on its background, does anything overlap, does the story work without sound?
7. Characters who come back, a dialogue, a ringing phone or a chat story: `docs/characters.md`.
8. Logo and web address, if wanted: `--brand brand.json` (`docs/brand.md`).
9. Voice, if wanted: `--voice voice.mp3 --lang hi` (add `--voice-words times.json` when word times came with it), or `--voice elevenlabs:VOICE_ID` (uses the person's paid account, so ask first). Without a voice the captions carry the reel.
10. `python studio.py make projects/NAME`. All checks must say ok. Then `python studio.py hookcheck projects/NAME`: fix what it names. When it says something is in the way, `python studio.py crossing projects/NAME --pictures` and open `crossing.jpg`. Look at frames of the film.
11. `python studio.py finish projects/NAME`.

`make` writes `plan.json` new each time, so change `scenes.json`, not `plan.json`.

For `film-paper`: `python studio.py setup --film` once, get the scenes right in `paper`, then add `--look film-paper`. Read `docs/examples/6-film-paper.md`.

Worked examples: `docs/examples/2-no-presenter.md`, `docs/examples/3-paper-cut.md`, `docs/examples/6-film-paper.md`.
