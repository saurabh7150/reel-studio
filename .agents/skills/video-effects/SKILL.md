---
name: video-effects
description: Add one or more motion effects or animated captions to a clip, or make motion graphics with no footage, such as words behind the head, glass cards, charts, counters, stamps, maps, chat boxes and paper looks. Use when the person asks for one effect, a title, a caption style or a graphic. For a whole reel use make-reel or make-from-script.
---

# Effects and captions

1. Find it: `python studio.py effects WORD`, then `python studio.py describe NAME` for its options and limits. To compare by eye: `python studio.py sheet - out.jpg id1,id2,id3` and look at the picture.
2. With a filmed clip: `python studio.py reel CLIP --no-cut --stills -o projects/NAME`, then put your own effects in its `plan.json` and delete the ones you don't want.
   With no footage: write `projects/NAME/plan.json` yourself. Start from `examples/small-plan`, and put a `bg-...` effect first so that the frame is not black.
3. `python studio.py validate projects/NAME` and fix every error.
4. `python studio.py stills projects/NAME` and look at `stills.jpg`.
5. `python studio.py render projects/NAME`.

Settings: `docs/plan-format.md`. Write your own text for every option that shows words. Keep the face clear. 1.5 to 4 seconds for each effect. To build a new effect, read `fx/README.md`.
