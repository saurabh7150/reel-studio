# Long video to clips

You have a podcast, a webinar or an interview, here called `podcast.mp4`.

## 1. Find the good parts

```
python studio.py clips podcast.mp4 --list
```

Add `--lang hi` or `--lang en` when you know the language, and `--words subs.srt` when you have subtitles. The folder `projects/podcast-clips` gets:

- `candidates.md`: the best parts with a score, the times, the reasons and the text
- `transcript.txt`: everything that was said, with times

## 2. Choose

Read both files. The score comes from fixed rules about words and voice. It sorts the list and does not predict views. A good clip starts on a strong line, makes sense to a stranger and ends on a finished thought.

In our one-minute test talk the best part of the list began in the middle of an answer. The transcript showed a better one: from the question at 8.4 seconds to the end of the answer at 28.4.

## 3. Export

```
python studio.py clips podcast.mp4 --pick 1,2
python studio.py clips podcast.mp4 --range 8.3-28.5
```

`--pick` takes numbers from `candidates.md`, `--range` any part you choose. `--style none` gives a plain vertical cut without effects. The usual style is `podcast`.

If you used `-o FOLDER` with `--list`, use it here too. Otherwise the studio listens again.

## 4. When it stops at a number

A clip has no script, so a number on screen has only been heard by the computer. The studio draws the other clips, then stops and names the ones that wait:

```
STOPPED: Not drawn yet: part-8.3-28.5. Drawn: none
```

Listen to that moment. If the number is right, confirm it and draw the clip:

```
python studio.py confirm projects/podcast-clips/part-8.3-28.5 "200"
python studio.py stills projects/podcast-clips/part-8.3-28.5
python studio.py render projects/podcast-clips/part-8.3-28.5
```

If it is wrong, fix `words.json` and the text in `plan.json`.

## 5. Check

Each clip is a normal project with its own `plan.json`. Look at its stills, watch the film, then run `finish`. When two people talk, check that the frame follows the one who is speaking.
