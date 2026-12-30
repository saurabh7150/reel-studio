# Your own characters

The same faces in every reel make people recognise you. Describe a character once and use the name wherever a paper person can stand: in `cast`, in `open-talk`, and as `hero` or `friend` of a script. It works in every look.

`people.json`, kept outside the studio folder:

```json
{
 "golu": {"like": "man", "moustache": false, "style": "curly", "wear": "hoodie", "top": "gold", "bottom": "blue", "head": 1.25},
 "babu": {"like": "friend", "glasses": "gold", "wear": "jacket", "top": "teal", "bottom": "dark", "head": 1.2}
}
```

```
python studio.py make script.txt --look bold --people people.json --hero golu --friend babu --stills
```

In `scenes.json` the setting is `"people": "people.json"`, or the characters themselves.

| Setting | What it is |
|---|---|
| `like` | The person of the studio it starts from: man, uncle, boss, friend, woman, girlfriend, lady, grandma, boy, girl. |
| `skin` | light, fair, brown, tan, dark, deep, or a colour. |
| `hair`, `style` | Colour of the hair; `curly` or `bald`. |
| `beard`, `moustache` | `true` or `false`. |
| `glasses` | `true`, `false` or a colour. |
| `wear` | For men: `shirt`, `hoodie`, `jacket` or `tshirt`. |
| `top`, `under`, `bottom`, `tie` | Colours of the clothes. |
| `head` | Size of the head, 0.8 to 1.5. 1.25 shows feelings better on a phone. |

Don't make a character look like a real person who has not agreed.

## Two of them talk

```json
{"say": "Take it today? Wait. One question.",
 "show": [{"fx": "open-talk", "opts": {
   "items": "golu::Take it *today?*::cheer::happy|babu::Wait. One question.::stop::calm::worried"}}]}
```

Each line is `who::words::pose::mood`. A fifth part is the mood or the pose of the one who listens. When the words are the same as in `say`, each bubble comes when the voice says it and the mouth moves with it.

## A phone that rings, then a chat

```json
{"say": "9:14 PM. Unknown number.",
 "show": [{"fx": "open-call", "opts": {"time": "9:14 PM", "name": "Unknown number", "note": "Incoming call", "pick": "no", "label": "Not now."}}]},
{"say": "Did it wake you too?",
 "show": [{"fx": "open-chat", "opts": {"name": "Babu", "items": "note::Missed call|them::Did it wake you too?"}}]},
{"say": "Yes! Who calls so late?",
 "show": [{"fx": "open-chat", "opts": {"name": "Babu", "items": "me::Yes!|me::Who calls so late?"}}]}
```

Scenes in a row with a chat of the same `name` become one chat that goes on, so give each scene only its new messages. This also works without a voice: with `"voice": "none"` the words of `say` give the time to read.

## A number that is only an example

Numbers on screen must be spoken. For a rate or a term that is only an example, add `"assumed": ["10%", "60 months"]` at the top of `scenes.json`. The text on screen must then say so too, with a word such as "Example" or "indicative", or the studio stops.
