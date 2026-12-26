# Talking video to finished reel

You have a clip of someone speaking, here called `talk.mp4`, and a text file with what should be said, `script.txt`. The script is optional, but it is the best protection against a wrong number on screen.

## 1. Choose a look

```
python studio.py styles
```

Match the look to the topic. `glass` is calm, `tight-type` is loud, `clean` fits anything.

## 2. Plan it and look at pictures

```
python studio.py reel talk.mp4 --style glass --script script.txt --lang en --stills
```

The studio listens to the words, takes out pauses and repeated tries, frames the clip to 9:16 and chooses effects. It ends with the files it made and the next command. The project is `projects/talk-reel`:

- `stills.jpg`: one picture of every effect
- `plan.json`: what happens when
- `words.json`: every word with its time
- `brief.json`: each sentence with its key word, useful when an AI writes the plan

## 3. Check

Open `stills.jpg`.

- Is the face free?
- Is each word right, above all names and numbers?
- Is the word on screen the one that matters in that sentence? The first plan is made by rules and often picks a dull part, such as "the soil with one finger first". Write a better one.

Change `text`, `start` or `end` in `plan.json`, choose another effect, or delete one. See [plan-format.md](../plan-format.md). Then:

```
python studio.py validate projects/talk-reel
python studio.py stills projects/talk-reel
```

## 4. When a number does not match

Suppose the script says "Wait 5 days" and the plan shows "Wait 7 days". `validate` and `render` stop with this:

```
effects[6] glass-object at 10.2 s: the number "7" is not in the script, the script says "5". fix the text, or the script if the script is wrong
```

Fix the text. If you gave no script, every number on screen must be confirmed by a person who has listened:

```
python studio.py confirm projects/talk-reel "200"
```

## 5. Draw it

```
python studio.py render projects/talk-reel --draft
python studio.py render projects/talk-reel
```

The draft is half size and quick, to judge timing. The real one is `reel.mp4`. It ends with five checks: size, length, loudness, peak and black frames. All must say `ok`.

## 6. Finish

```
python studio.py finish projects/talk-reel
```

This writes `cover.jpg`, `reel-whatsapp.mp4` (under 16 MB) and `caption.txt`. The caption is a draft with gaps in square brackets. Fill them in yourself.

## Useful options

- `--music bed.mp3` plays music under the voice.
- `--captions off` leaves out captions. If the footage already has captions in the picture, ours are left out by themselves.
- `--words subs.srt` uses subtitles you already have and skips listening.
- `--no-cut` keeps the pauses. `--fit` shows a whole wide picture over a blurred copy.
