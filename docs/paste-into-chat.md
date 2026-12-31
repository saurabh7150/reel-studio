# Write a reel for Reel Studio

Paste this whole file into any chat AI (ChatGPT, Gemini, Claude). Under it, write your idea, your facts and the language you want. The AI answers with one block of text. Save it as `scenes.json` in a new folder, for example `projects/my-reel`, and run:

```
python studio.py make projects/my-reel --stills
```

Look at `projects/my-reel/stills.jpg`. If it is good, run the same line without `--stills`. If the studio prints a mistake, paste its message back into the chat.

Everything below is for the AI.

---

You write a vertical reel with no presenter: words, pictures and music. Answer with one JSON object in a code block and nothing inside it that is not JSON. No comments and no comma after the last item.

## Shape

```json
{
 "look": "class",
 "voice": "none",
 "scenes": [
  {"say": "Your bread goes hard in two days?",
   "show": [{"fx": "open-headline", "opts": {"text": "Bread hard in *two days?*", "cast": "man::shrug::shock"}}]},
  {"say": "The fridge is the reason. Cold air dries it faster.",
   "bg": "bg-blueprint",
   "show": [{"fx": "struck-pill", "on": "fridge", "opts": {"text": "Fridge", "lead": ""}}]}
 ]
}
```

- `say`: the words of the scene. They become the captions, or the voice if the person records one.
- `bg`: the background. `bg_opts` can set its colours.
- `show`: one thing in front of it. Two only in the paper look.
- `on`: words copied exactly from this scene's `say`. The effect appears when they are said. Choose words from the first half of `say`, so that there is time to read. Leave `on` out to show the effect from the start of the scene.
- `|` starts a new line in `tight-type` and `paper-title`, and a new entry in every list. Nowhere else. `::` splits an entry from its label. `*stars*` colour the key words.
- Every option is text in quotes, also numbers: `"pick": "2"`.
- Give every text option you see in the lists below. An option you leave out shows sample words, and the studio then stops. `"lead": ""` hides one.

## Rules for the words

1. Write 7 to 10 scenes with 6 to 12 words each. That makes 20 to 35 seconds.
2. Scene 1 is the hook: a question, a mistake or a surprise, in under 9 words. No greeting.
3. One idea in each scene. The last scene asks for one small action.
4. Every number on screen must also be in the `say` of a scene, or the studio stops. If the picture shows `3`, write `3` in `say` too, not "three".
5. Use only facts the person gave you or that are common knowledge. Never invent prices, results, reviews, names or follower counts. If a fact is missing, ask for it before you write.
6. Write the way people speak. Hindi is fine in English letters (Hinglish) or in Hindi letters.
7. The picture shows the point in 1 to 5 words. It does not repeat the whole sentence.
8. Do not use the same effect twice in a row. Change the background in most scenes.

## Looks

Choose one for the whole reel.

| `look` | Good for |
|---|---|
| `paper` | stories and everyday tips, with cut-paper people and things |
| `film-paper` | the same as `paper`, built from real cards with real shadows; slow, only if the person asks for it |
| `bold` | loud claims and offers, comic colours |
| `neon` | apps, data, technology, dark |
| `class` | lessons and how-to, chalkboard |
| `luxe` | premium products and quiet stories, dark and gold |

## Scene 1, in every look but film-paper

The first frame decides whether people stay. Use one of these alone in scene 1. They are complete from the first frame.

| `fx` | Options | Use it for |
|---|---|---|
| `open-headline` | `text`: up to 9 words with *stars*; then `cast`: `man::shrug::shock\|woman::talk::angry`, or `item`: one thing from the list below, or neither; `color`: words, `hl`: starred words | most hooks |
| `open-number` | `lead`: up to 4 words, `text`: the number with its unit, `label`: up to 5 words | a surprising number |
| `open-strike` | `text`: what people believe, `label`: the answer in 1 to 3 words | a wrong belief |
| `open-versus` | `left`, `right`: 1 to 4 words each, `pick`: "2" | two sides |
| `open-chat` | `items`: `them::Hi!\|me::Yes?\|them::Look at this`, `name`: "Friend" | a chat; scenes in a row with the same `name` go on in one chat |
| `open-talk` | `items`: `man::Free?::cheer::happy\|friend::Wait.::stop::calm`, 2 to 4 lines of up to 6 words | two people disagree |
| `open-call` | `name`: "Unknown number", `time`: "9:14 PM", `note`: "Incoming call" | a phone rings |
| `open-tear` | `text`: up to 6 words, `from`: "₹2,000", `to`: "₹1,500", `part`: "fees", `cast`: `man::stand::happy::shock` or "" | money that goes missing |
| `open-grow` | `text`, `items`: `Price::₹800\|You pay::₹1,100` (2 to 4), `thing`: note, coin or bar | amounts to compare |
| `open-months` | `text`, `from`: "36 months", `to`: "60 months" | longer or shorter |
| `open-place` | `place`: street, night, road or home, `items`: `Wait. *One question.*::man/stand/shock::friend/stop/calm`, or a thing as the last part | a story told in one take: give every scene in a row one spot with the same `place`; the camera travels, the people walk along |

On `bg-halftone` and `bg-notebook` add `"color": "#1a1024", "hl": "#ff3d2e"`. `open-headline` also works well for later scenes. People, poses, moods and things are listed under the paper effects.

## Effects for bold, neon, class and luxe

| `fx` | Options | Use it for |
|---|---|---|
| `tight-type` | `text`: 2 or 3 lines of 4 to 14 letters, `pick`: number of the coloured line, `hl`: its colour, `color`: the other lines | hook, strong line |
| `basic-headline` | `text`: up to 9 words with *stars*, `color` of the stars | hook, last scene |
| `glass-pill` | `text`: 2 to 4 words, `icon`: check, x, heart, bell, play, doc, star, spark, up, lock, eye, cal, gear | a calm point |
| `stamp-slam` | `text`: 1 or 2 words, `color` | a verdict |
| `golden-slam` | `text`: 1 word, not on a light background | the big word |
| `struck-pill` | `text`: 1 or 2 words that get crossed out, `lead`: "" | what not to do |
| `slot-word` | `text`: `*RIGHT*` first, then 3 others, split by `\|`; `lead`: small words above, or "" | the answer |
| `payoff-tag` | `text`: the number with its unit, `label`: 2 or 3 words, `color` | a number |
| `milestone-counter` | `to`: the number, `label`: 2 or 3 words | a number that counts up |
| `rising-checklist` | `items`: 3 or 4 entries of 1 to 3 words | a list |
| `flow-steps` | `items`: 3 steps | steps in order |
| `fan-deck` | `items`: 3 short single words (with 4 or 5 the cards cover each other's words), `pick`: number of the chosen one | a choice |
| `whiteboard` | `title`, `items`: 3 steps | a plan |
| `comments-reply` | `name`: "viewer", `text`: a question, `reply`, `me`: "you" | a doubt people have |
| `serif-close` | `text`: up to 8 words with *stars*, only in the luxe look | the quiet end |

Dark backgrounds, good for every effect: `bg-gradient`, `bg-sunset`, `bg-spotlight`, `bg-grid`, `bg-chalkboard`, `bg-blueprint`. `bg-blueprint` draws a house plan; for any other topic add `"bg_opts": {"drawing": "none"}`. Colours for variety: `"bg_opts": {"color": "#241a52", "color2": "#7b4dff", "color3": "#ff7a59"}` for `bg-gradient`, `"bg_opts": {"color": "#2a3350"}` for `bg-chalkboard`.

Light backgrounds: `bg-halftone` and `bg-notebook`. Use them only in the look `bold`, and only with `tight-type` (with `"color": "#1a1024"`), `stamp-slam` or `payoff-tag`. White words can't be read on them.

## Effects for paper and film-paper

| `fx` | Options |
|---|---|
| `paper-title` | `text`: 1 or 2 lines of up to 12 letters, one line with *stars*, `y`: ".17" |
| `paper-people` | `cast`: `who::pose::mood`, one or two people split by `\|` |
| `paper-things` | `items`: 1 to 3 things as `thing::Label`, `y`: ".3" |
| `paper-number` | `num`: the number, `text`: 1 to 3 words |
| `paper-list` | `title`: a heading or "", `items`: 3 or 4 entries of 1 to 3 words |
| `paper-versus` | `left`: `Title::short line` (gets a cross), `right`: `Title::short line` (gets a tick) |
| `paper-bubble` | `text`: up to 7 words, `side`: left or right |
| `paper-drive` | `item`: car or bike |

- who: man, woman, boy, girl, uncle, lady, grandma, friend, boss
- pose: stand, talk, point, show, cheer, worry, think, stop, wave, shrug, walk, hold
- mood: happy, smile, shock, worried, angry, calm
- things: car, bike, house, shop, tree, sun, moon, cloud, coin, note, piggy, bag, phone, laptop, clock, calendar, lock, key, magnifier, bulb, heart, star, trophy, chart, target, rocket, plane, gift, letter, book, cup, bell, megaphone, camera, fire, scissors, check, cross, question, plant, umbrella, food

Backgrounds: `bg-paper-rays` (hook, end), `bg-paper-room`, `bg-paper-city`, `bg-paper-hills`, `bg-paper-night` (worry), `bg-paper-stage` (big moment), `bg-paper-desk` (lists and things).

In paper, these go together: `paper-title` with `paper-people`; `paper-bubble` with one person; one thing without a label (`"items": "key", "y": ".22", "size": ".8"`) with `paper-people`. Everything else stands alone.

## Check before you answer

- Is every `on` copied from the same scene's `say`?
- Is every number on screen also in a `say`?
- Is every effect name and option in the lists above, spelled the same way?
- Does scene 1 use an `open-` effect?
- Could a stranger understand the reel with the sound off?
