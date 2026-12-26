---
name: video-effects
description: Add one or more motion effects or animated captions to a clip, or make motion graphics with no footage: words behind the head, glass cards, charts, counters, stamps, maps, chat boxes, paper looks. Use when the person asks for an effect, a title, a caption style or a graphic for a video.
---

# Effects and captions

1. Find it: `python studio.py effects WORD`, or read `docs/EFFECTS.md` (181 in total). To compare by eye: `python studio.py sheet - out.jpg id1,id2,id3`.
2. With a person in the clip: `python studio.py prep clip.mp4 projects/NAME/work`. With no footage, skip this.
3. Write `projects/NAME/plan.json` as shown in `fx/README.md`.
4. Stills first: `python studio.py render projects/NAME/plan.json projects/NAME/stills --still 1.2,3.4`. Look at them.
5. Render: `python studio.py render projects/NAME/plan.json projects/NAME/out.mp4`.

Replace every sample text: the renderer names what is left. Keep the face clear. 1.5 to 4 seconds for each effect.
