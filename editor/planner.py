"""Chooses effects by rule, from the spoken words and a look in styles.json.

  plan(words, cuts, seconds, look)  ->  list of effects for plan.json

How it thinks: split the words into sentences; in each, find the one part worth showing (a number, a warning, or the
most solid word); every few seconds show it with one of the look's effects, at the moment it is said. Captions run
in between. A person or an AI can replace any of it: see docs/plan-format.md.
"""

import re

EVERYDAY = set(
    'the a an and or but so to of in on at for is are was were be it its this that these you your we our i my me he '
    'she they them with as if not no do does did can will just very from by have has had about into then than there '
    'here what which who how why when hai hain ka ki ke ko se mein me main ne par aur ya to toh bhi hi ye yeh wo woh '
    'vo kya kyun kaise jo jab tab ab ek ho hota hoti hote tha thi the kar karo karte karna raha rahi rahe liye gaya '
    'gayi aap hum tum mera meri aapka aapki aapke aapko apna apni apne kuch koi bahut sab le lo de do sakta sakti '
    'matlab wah arre are oye achha accha haan sakte sake saka saki gaye baje wali wala wale abhi phir shuru dekho karke jaata rakho bolo yaad har'.split()
)
NEGATIVE = set(
    "no not never dont don't stop without mat nahi nahin kabhi bina galat wrong mistake cancel".split()
)
UNIT = set(
    'lakh lakhs crore crores hazaar hazar thousand percent % din days ghante hours hour saal years year months month '
    'mahine rupaye rupees rs k million minute minutes min second seconds ghanta hafte week weeks guna times kg km '
    'steps kaam log people'.split()
)
NUMBER_WORD = set(
    'do teen char chaar paanch panch chhe saat aath nau das bees pachaas sau chaudah two three four five six seven '
    'eight nine ten fourteen hundred'.split()
)
ICONS = [
    ('lock', 'safe secure lock security suraksh bharosa trust'),
    ('cal', 'day days month din mahine time date kal aaj week'),
    ('bell', 'call alert remind yaad'),
    ('doc', 'paper papers document rc statement form file'),
    ('heart', 'love family ghar home parivar'),
    ('comment', 'question sawaal ask pooch comment dm message'),
    ('up', 'grow more zyada badh increase top'),
    ('star', 'best lakh crore money paisa cash value'),
]
# effects that leave room for captions; all others already show the words
KEEPS_CAPTIONS = set(
    'comet-words backdrop-swap cloud-slam sky-reveal doodle-halo echo-trail dream-room punch-zoom film-burn vertigo '
    'flower-bloom zoom-hold grade headline-wall-sky riso-print ascii-me pixel-me engraving orbit-cards'.split()
)
WEAK_START = set('to toh aur and so but lekin kyunki because ye yeh'.split())
WEAK_END = r'(\s+|^)(ka|ki|ke|ko|se|mein|me|par|ne|of|the|a|an|to|in|on|for|and|aur)$'
STOPS = r'[,.!?।]$'


def plain(word):
    return re.sub(r"[^\w%₹'’]", '', word.lower())


def tidy(text):
    return re.sub(r'^[\s,.!?:;]+|[\s,.!?:;।]+$', '', text)


def sentences(words):
    """Groups of words that belong together: full stop, a pause over half a second, or getting long."""
    groups = []
    now = []
    for i, w in enumerate(words):
        now.append(w)
        after = words[i + 1] if i + 1 < len(words) else None
        if (
            not after
            or re.search(r'[.!?।]$', w['w'])
            or after['s'] - w['e'] > 0.55
            or (len(now) > 9 and w['w'].endswith(','))
            or len(now) > 16
        ):
            groups.append(now)
            now = []
    return groups


def moment(sentence):
    """The part worth showing: (kind, first word, word after it, words). Kind is number, neg or key.
    A word written *like this* always wins over the rules."""
    words = []
    for w in sentence:
        text = w['w'].replace('*', '')
        words.append(dict(w, text=text, plain=plain(text)))
    for i, w in enumerate(words):
        n = w['plain']
        counted = n in NUMBER_WORD and i + 1 < len(words) and words[i + 1]['plain'] in UNIT
        if (re.search(r'\d', n) or counted) and n not in ('1', '2'):
            j = i + 1
            while j < min(len(words), i + 4):
                n = words[j]['plain']
                if n not in UNIT and n not in ('se', 'to', 'tak') and not re.search(r'\d', n):
                    break
                j += 1
            return 'number', i, j, words
    pick = next((i for i, w in enumerate(sentence) if '*' in w['w']), None)
    if pick is None:  # the longest solid word, later ones first
        solid = [
            (len(w['plain']) + (2 if i > len(words) * 0.4 else 0), i)
            for i, w in enumerate(words)
            if w['plain'] not in EVERYDAY and len(w['plain']) > 3
        ]
        pick = max(solid)[1] if solid else len(words) - 1
    negative = any(w['plain'] in NEGATIVE for w in words[max(0, pick - 2) : pick + 2])
    return ('neg' if negative else 'key'), pick, pick + 1, words


def phrase(words, i, j, most=6):
    """The words around the key part that make sense alone: comma to comma, cut to six words."""
    a = next((k + 1 for k in range(i - 1, -1, -1) if re.search(STOPS, words[k]['text'])), 0)
    b = next((k + 1 for k in range(j - 1, len(words)) if re.search(STOPS, words[k]['text'])), len(words))
    if b - a > most:
        b = min(b, max(j, i + 5))
        a = max(a, min(i, b - most))
    while b - a > 3 and words[a]['plain'] in WEAK_START:
        a += 1
    return a, b


def fill(options, i, j, words, colour):
    """Put the spoken words into an effect's options: $KEY, $NUM, $LINE and the others in styles.json."""

    def text(a, b):
        return tidy(' '.join(w['text'] for w in words[max(0, a) : b]))

    key = text(i, j)
    a, b = phrase(words, i, j)
    line = text(a, b)
    near = [tidy(w['text']) for w in words[a:b]]
    solid = [w for w in near if plain(w) not in EVERYDAY] or near
    stack = [text(max(a, i - 3), i), key, re.sub(WEAK_END, '', text(j, min(b, j + 3)), flags=re.I)]
    stack = [s for s in stack if s]
    if len(' '.join(stack)) > 34:
        stack = stack[: stack.index(key) + 1]
    before = [w for w in near[: i - a] if plain(w) not in EVERYDAY][-1:]
    after = [w for w in near[j - a :] if plain(w) not in EVERYDAY][:1]
    if j - i > 1:
        two = [text(i, i + 1), text(i + 1, j)]
    else:
        two = before + [key] if before else [key] + after
    icon = next((name for name, hints in ICONS if any(w['plain'] in hints.split() for w in words)), 'spark')
    values = {
        '$NUM': key.upper(),
        '$REST': text(j, j + 3) or text(i - 3, i),
        '$LINE': line,
        '$Line': line[:1].upper() + line[1:],
        '$KEY': key.upper(),
        '$key': key,
        '$STACK': '|'.join(stack).upper(),
        '$TWO': '|'.join(two).upper(),
        '$ICON': icon,
        '$COLOR': colour,
        '$ITEMS': '|'.join(dict.fromkeys(solid[:4])),
    }
    return {k: values.get(v, v) for k, v in options.items()}


def shots(cuts, seconds, zooms, push=0.03):
    """A new framing at each cut, so jump cuts look meant."""
    edges = [0]
    for t in [c for c in cuts if 0.8 < c < seconds - 0.5] + [seconds]:
        if t - edges[-1] >= 1.4 or t == seconds:
            edges.append(t)
    return [
        dict(fx='zoom-hold', start=a, end=b, opts=dict(zoom=str(zooms[k % len(zooms)]), push=str(push)))
        for k, (a, b) in enumerate(zip(edges, edges[1:]))
    ]


def plan(words, cuts, seconds, look, captions=True):
    """The list of effects. captions=False when the footage already has captions burnt in."""
    colours = look.get('colors', ['#4a7dff'])
    cues = look['cues']
    out = [dict(fx='grade', start=0, end=seconds, opts=look['grade'])] + shots(
        cuts, seconds, look["punch"], look.get("push", 0.03)
    )
    used = {}  # how many times each kind of moment was shown, to take turns between effects
    busy = []  # times when an effect shows the words itself
    shown = 0
    last = -9.0
    for q, sentence in enumerate(sentences(words)):
        opening = q == 0 and 'open' in cues
        said = ' '.join(w['w'] for w in sentence)
        if opening:  # shows only words said while it is up
            sentence = [w for w in sentence if w['s'] < 2.4] or sentence
        kind, i, j, detail = moment(sentence)
        choices = cues['open'] if opening else cues.get(kind) or cues.get('key')
        start = 0.0 if opening else max(0, sentence[i]['s'] - 0.12)
        if not choices or (not opening and start - last < look['every']):
            continue
        fx, options = choices[used.get(kind, 0) % len(choices)]
        used[kind] = used.get(kind, 0) + 1
        # stay to the end of the sentence, but not over 3.6 s, and leave before the next thought
        close = sentence[-1]['e']
        end = min(seconds, max(start + 1.7, close + 0.25 if close < start + 3.6 else start + 2.7))
        following = next((w['s'] for w in words if w['s'] > end - 0.3), seconds)
        end = min(seconds, max(start + 1.5, min(end, following + 0.2)))
        if end - start < 1.2:
            continue
        out.append(
            dict(
                fx=fx,
                start=round(start, 3),
                end=round(end, 3),
                opts=fill(options, i, j, detail, colours[shown % len(colours)]),
                said=said,
            )
        )
        shown += 1
        last = start
        if fx not in KEEPS_CAPTIONS:
            busy.append((start, end))
        if look.get('cut') and q and shown % 2 == 0 and start > 1:
            burn = look['cut'] == 'film-burn'
            out.append(
                dict(
                    fx='film-burn' if burn else 'zoom-hold',
                    start=round(max(0, start - 0.28), 3),
                    end=round(start + 0.28, 3),
                    opts={} if burn else dict(zoom='1.06'),
                )
            )
    if captions:
        fx, options = look['caption']
        t = 0
        for a, b in sorted(busy) + [
            (seconds, seconds)
        ]:  # captions step aside while an effect shows the words
            if a - t > 0.25:
                out.append(dict(fx=fx, start=round(t, 3), end=round(a, 3), opts=options))
            t = max(t, b)
    return out


def brief(words, look, seconds):
    """What an AI needs to write its own plan: each sentence with its times and the part the rules would show."""
    rows = []
    for s in sentences(words):
        kind, i, j, detail = moment(s)
        rows.append(
            dict(
                start=s[0]['s'],
                end=s[-1]['e'],
                text=' '.join(w['w'] for w in s),
                key=' '.join(w['text'] for w in detail[i:j]),
                kind=kind,
            )
        )
    good = {k: [fx for fx, _ in v] for k, v in look['cues'].items()}
    return dict(seconds=seconds, sentences=rows, effects_of_this_look=good, caption_style=look['caption'][0])
