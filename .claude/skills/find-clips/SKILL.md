---
name: find-clips
description: Find the best moments in a long video, podcast, interview or webinar, score them, and export vertical clips that follow the speaker. Use for "make clips from this", "find the viral parts", OpusClip-style jobs.
---

# Long video to clips

1. `python studio.py clips VIDEO --list -o projects/NAME` (add `--lang hi`, `--min 20 --max 60`, or `--words subs.srt`).
   Listening takes about 1.5 to 3 times the length of the video on a machine with no graphics card. Subtitles skip that step.
2. Read all of `candidates.md`. The scores are rules about words and voice, not a promise of views. Choose the clips that make sense to a stranger, start on a strong line and end on a finished thought. If the best part is not in the list, use its times yourself.
3. Export: `--pick 2,5`, or `--range 63.2-101.5` for your own part. `--style podcast` is the default, `--style none` gives a plain vertical cut.
4. Each clip gets its own folder with `plan.json`. From here follow steps 4 to 7 of the make-reel skill for every clip.
5. Give the person the clips with one line each: what it says and why it was chosen.
