---
name: find-clips
description: Find the best moments in a long video, podcast, interview or webinar, score them, and export vertical clips that follow the speaker. Use for "make clips from this" or "find the best parts". Not for a short single clip (make-reel).
---

# Long video to clips

1. `python studio.py clips VIDEO --list -o projects/NAME` (add `--lang hi`, `--min 20 --max 60`, or `--words subs.srt`, which skips listening).
2. Read all of `candidates.md` and `transcript.txt`. The scores are rules about words and voice, not a promise of views. Choose clips that make sense to a stranger, start on a strong line and end on a finished thought. If the best part is not in the list, take its times from the transcript.
3. Export with the same `-o`: `--pick 2,5`, or `--range 63.2-101.5` for your own part. The usual style is `podcast`; `--style none` gives a plain vertical cut.
4. If it stops at a number, someone has to listen. Then `python studio.py confirm CLIPFOLDER "200"`, or fix `words.json` and `plan.json`.
5. Each clip is a project of its own. Follow steps 4 to 8 of the make-reel skill for each: words, stills, validate, render, finish. With two speakers, check that the frame follows the right one.
6. Give the person the clips with one line each: what it says and why it was chosen.

Worked example: `docs/examples/4-long-video-to-clips.md`.
