---
name: make-reel
description: Turn a video of someone talking into a finished vertical reel with captions, effects, sound and one of 14 looks. Use when the person gives a clip of a speaker and wants a reel, a short or an edit, in Hindi, Hinglish, English or another language. Not for a script without a video (make-from-script) or a long podcast (find-clips).
---

# Talking video to reel

1. `python studio.py check`. If something is missing: `python studio.py setup`.
2. Ask for the script, or for the exact numbers and names. Choose a look with `python studio.py styles`, by topic.
   For a reel the person likes: `python studio.py style liked.mp4`, look at its `frames.jpg`, then use `--style` with the `style.json` it made.
3. Plan it: `python studio.py reel VIDEO --style NAME --script script.txt --lang hi --stills -o projects/NAME`
   Other options: `--words subs.srt`, `--music bed.mp3`, `--captions off`, `--no-cut`, `--fit`.
4. Compare `words.json` with what was said, above all numbers and names. Fix wrong words there and in `plan.json`.
5. Open `stills.jpg` and look. The first plan is made by rules: read `brief.json` and choose better words and effects yourself. Find effects with `python studio.py effects WORD` and `python studio.py describe NAME`. Settings: `docs/plan-format.md`.
6. `python studio.py validate projects/NAME`, fix every error, then `python studio.py stills projects/NAME` and look again.
7. `python studio.py render projects/NAME`. All checks must say ok. Fix what it warns about in the first 3 seconds: the hook in large words from the first frame, for example `open-headline` at 0 s or `"ready": 1.2` on the first effect. Look at frames of the film.
8. `python studio.py finish projects/NAME`, then fill the gaps in `caption.txt` with the person's facts.

A number stops the render: fix the text, or ask the person to listen and then run `python studio.py confirm projects/NAME "10 lakh"`. Never confirm by yourself.

Worked example: `docs/examples/1-talking-video.md`.
