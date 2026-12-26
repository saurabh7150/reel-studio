---
name: make-reel
description: Turn a talking video into a finished vertical reel with captions, effects, sound and one of 14 looks. Use when the person gives a clip of someone speaking and wants a reel, short, or edit, in Hindi, Hinglish, English or another language.
---

# Talking video to reel

1. Run `python studio.py check`. If something is missing, run `python studio.py setup`.
2. Choose a look: `python studio.py styles`. Match it to the topic, not to taste. If the person shows a reel they like, run `python studio.py style liked.mp4`, look at `frames.jpg`, edit `style.json` and use that file as the style.
3. Plan and look, no render yet:
   `python studio.py reel VIDEO --style NAME --lang hi --stills -o projects/NAME`
   (`--lang` helps short clips. `--words subs.srt` uses word times you already have. `--music bed.mp3` adds music under the voice.)
4. **Check the words.** Open `words.json` and compare with what was said. Automatic listening gets names and numbers wrong: in a test "10 lakh" came back as "10,00,00,000". Every number is printed under CHECK THESE NUMBERS. Fix `words.json` and the same text in `plan.json`.
5. Open `stills.jpg`. Face clear? Text spelled right and easy to read? The word on screen is the word that matters in that sentence? Change `plan.json`: `text`, `start`, `end`, another `fx` from `docs/EFFECTS.md`, or delete an effect. The planner picks by rules, you pick by sense.
6. `python studio.py reel --render projects/NAME`. All five checks must say ok.
7. Look at frames across the finished film once more, then give the person `reel.mp4`.

Rules: no invented numbers, reviews or follower counts. One idea on screen at a time. Never post anywhere without being asked.
