"""Turns a plain script into scenes: what is said, what is seen, on which background.

  from_text(text, look)  ->  list of scenes for scenes.json

One line of the script is one scene; a script written as one block is split at full stops. Each scene gets a kind
(open, number, list, question, neg, key, end) from its words, and each kind has pictures that suit it.
The result is a first draft to improve: a person or an AI edits scenes.json. See docs/scenes-format.md.
"""

import re
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent)]
import openings  # noqa: E402
import planner  # noqa: E402
from hinglish import romanise  # noqa: E402
from planner import EVERYDAY, NEGATIVE, moment, plain, tidy  # noqa: E402

from core.lock import clean  # noqa: E402

# words that name a paper thing, in English and Hinglish
THINGS = {
    'car': 'car cars gaadi gadi gaadiyan',
    'bike': 'bike scooter scooty',
    'house': 'house home ghar makaan property flat',
    'shop': 'shop store dukaan dukan business showroom market',
    'phone': 'phone mobile app whatsapp instagram reel reels video online',
    'laptop': 'laptop computer website software',
    'note': 'paisa paise money cash rupaye rupees payment budget kharcha',
    'coin': 'coin coins',
    'piggy': 'save saving savings bachat bachao',
    'bag': 'loan emi salary',
    'clock': 'time samay ghante ghanta hours hour minute minutes jaldi late der',
    'calendar': 'din day days mahina mahine month months week hafte date saal year',
    'letter': 'paper papers document documents form letter email kagaz',
    'lock': 'lock safe secure security suraksha password',
    'key': 'key chaabi',
    'magnifier': 'search check dekho find khoj',
    'bulb': 'idea ideas light bijli tip tips trick',
    'heart': 'love dil pyaar health sehat',
    'star': 'best star rating review reviews',
    'trophy': 'win winner jeet top number-one',
    'chart': 'growth grow sales profit badhta result results',
    'target': 'target goal lakshya aim',
    'rocket': 'fast start launch tezi',
    'plane': 'travel trip flight ghoomne holiday',
    'gift': 'gift free muft offer',
    'book': 'book learn padhai study course seekho kitaab',
    'cup': 'chai tea coffee cafe',
    'bell': 'alert notification reminder yaad subscribe follow',
    'megaphone': 'marketing ad ads announce promotion',
    'camera': 'camera photo shoot film',
    'fire': 'fire viral trending hot',
    'plant': 'plant ped nature khet farm',
    'umbrella': 'insurance baarish rain',
    'food': 'food khana restaurant pizza sabzi vegetables',
    'cloud': 'gas smoke dhuaan badal cloud clouds',
    'sun': 'sun morning subah garmi summer',
    'moon': 'night raat',
}
THING_OF = {w: k for k, ws in THINGS.items() for w in ws.split()}
SAD = set('problem tension mushkil loss nuksaan worry dar mehenga expensive late galti mistake band'.split())
QUESTION = set('kya kaise kyun kyon kitna kitne kitni kaun kab what how why when who which'.split())


def unlabelled(line):
    """A line without "Scene 1:", "VO:", list marks and (notes); [directions] for the voice maker stay."""
    return (
        clean(line.replace('[', '\ue000').replace(']', '\ue001'))
        .replace('\ue000', '[')
        .replace('\ue001', ']')
    )


def split_script(text):
    """Lines of the script as scenes; one long block is cut at sentence ends; long lines are cut at a comma."""
    lines = [x.strip() for x in re.split(r'\n+', text) if x.strip() and not x.strip().startswith('#')]
    lines = [x for x in map(unlabelled, lines) if re.search(r'\w', clean(x))]
    if len(lines) < 3:
        lines = [x.strip() for x in re.split(r'(?<=[.!?।])\s+', ' '.join(lines)) if x.strip()]
    out = []
    for line in lines:
        while len(line.split()) > 13:  # over about 4.5 seconds one picture gets dull
            words = line.split()
            stops = [i + 1 for i, w in enumerate(words[:-3]) if re.search(r'[,;:.!?।]$', w) and i >= 2]
            if not stops:
                break
            k = min(stops, key=lambda i: abs(i - min(9, len(words) / 2)))
            out.append(' '.join(words[:k]))
            line = ' '.join(words[k:])
        if out and len(line.split()) < 3 and len(out[-1].split()) < 8 and not re.search(r'[.!?।]$', out[-1]):
            out[-1] += ' ' + line
        else:
            out.append(line)
    return out


def listed(line):
    """The items of a spoken list: "photo, script aur time" -> [photo, script, time]"""
    body = re.split(r'[:–]\s', line)[-1]
    parts = [tidy(p) for p in re.split(r',(?!\d)\s*|\s+(?:aur|and|or|ya)\s+', body)]
    parts = [re.sub(r'^(aur|and|or|ya|bas|sirf|just)\s+', '', p, flags=re.I) for p in parts if p]
    if len(parts) >= 3 and all(len(p.split()) <= 4 for p in parts):
        return [p[:1].upper() + p[1:] for p in parts[:5]]
    return []


def kind_of(line, i, n):
    words = [plain(w.replace('*', '')) for w in line.split()]
    timed = [dict(w=w, s=k * 0.3, e=k * 0.3 + 0.25) for k, w in enumerate(line.split())]
    if listed(line):
        return 'list', timed
    kind = moment(timed)[0]
    if kind == 'number':
        return 'number', timed
    if i == 0:
        return 'open', timed
    if i == n - 1:
        return 'end', timed
    if line.rstrip().endswith('?') or words[0] in QUESTION:
        return 'question', timed
    if kind == 'neg' or set(words) & NEGATIVE:
        return 'neg', timed
    return 'key', timed


def pieces(line, timed, colour):
    """The words of a scene in the shapes the effects need."""
    kind, i, j, words = moment(timed)
    names = '$NUM $REST $LINE $Line $KEY $key $STACK $TWO $ICON $COLOR $ITEMS'.split()
    p = planner.fill({n: n for n in names}, i, j, words, colour)
    a, b = (0, len(words)) if len(words) < 10 else planner.phrase(words, i, j, 8)
    marked = ['*' + tidy(w['text']) + '*' if a + k == i else w['text'] for k, w in enumerate(words[a:b])]
    p['$MARKED'] = ' '.join(marked)[:1].upper() + ' '.join(marked)[1:]
    p['$TITLE'] = title_of(words, i)
    p['$NOT'] = tidy(refused(words) or words[i]['text'])
    p['$NOTUP'] = p['$NOT'].upper()
    p['$LIST'] = '|'.join(listed(line))
    p['$BEFORE'] = ' '.join(w['text'] for w in words[max(0, i - 3) : i])
    solid = [tidy(w['text']).upper() for w in words if plain(w['text']) not in EVERYDAY and w['plain']]
    p['$SPIN'] = '|'.join(dict.fromkeys([p['$KEY']] + solid)) + ('|' + p['$KEY'] if len(solid) < 2 else '')
    return p


def in_lines(words, wide=13):
    lines = ['']
    for w in words:
        if lines[-1] and len((lines[-1] + ' ' + w).replace('*', '')) > wide:
            lines.append('')
        lines[-1] = (lines[-1] + ' ' + w).strip()
    return lines


def title_of(words, key):
    """A headline in two short lines: the whole sentence if it fits, else only its solid words."""
    marked = [('*' + tidy(w['text']) + '*' if k == key else w['text']).upper() for k, w in enumerate(words)]
    lines = in_lines(marked)
    if len(lines) > 2:
        solid = [m for m, w in zip(marked, words) if w['plain'] not in EVERYDAY or w['plain'] in NEGATIVE]
        lines = in_lines([re.sub(r'[,;:.]', '', m) for m in solid])
        while len(lines) > 2 and not any('*' in x for x in lines[:2]):
            lines.pop(0)
        lines = lines[:2]
    if not any('*' in x for x in lines):
        lines[-1] = '*' + lines[-1] + '*'
    return '|'.join(re.sub(r'[,;:.]$', '', x) for x in lines)


def refused(words):
    """What a sentence says no to: "alarm nahi hai" and "no alarm" both give alarm."""
    for k, w in enumerate(words):
        if w['plain'] not in NEGATIVE:
            continue
        english = w['plain'] in ('no', 'not', 'never', 'dont', "don't", 'stop', 'without')
        side = words[k + 1 :] if english else words[:k][::-1]
        for x in side[:3]:
            if x['plain'] and x['plain'] not in EVERYDAY:
                return x['text']
    return ''


def asked(line, most=42):
    """A question short enough for a speech bubble: its last part when all of it is too long."""
    text = tidy(line.replace('*', ''))
    parts = re.split(r'(?<=[,;:.!?।])\s+', text)
    while len(text) > most and len(parts) > 1:
        parts.pop(0)
        text = re.sub(r'^(aur|and|toh|to|so|but|lekin|phir|then)\s+', '', ' '.join(parts), flags=re.I)
    words = text.split()
    while len(' '.join(words)) > most and len(words) > 2:
        words.pop(0)
    text = ' '.join(words)
    return text[:1].upper() + text[1:] + '?'


def paper_scene(line, kind, timed, k, look, hero, friend):
    """Background and pictures for one scene in cut paper."""
    colour = look['colors'][k % len(look['colors'])]
    p = pieces(line, timed, colour)
    words = [plain(romanise(w.replace('*', ''))) for w in line.split()]
    things = list(dict.fromkeys(THING_OF[w] for w in words if w in THING_OF))
    label = {}
    for w in line.split():
        t = THING_OF.get(plain(romanise(w)))
        if t:
            label.setdefault(t, tidy(w.replace('*', '')).capitalize())
    sad = kind == 'neg' or bool(set(words) & SAD)
    title = p['$TITLE']
    person = lambda who, pose, mood, **o: dict(
        fx='paper-people', opts=dict(cast=f'{who}::{pose}::{mood}', **o)
    )
    if kind == 'open':
        return 'bg-paper-rays', dict(color=colour if colour != '#F5B72E' else '#533D76'), [
            dict(fx='paper-title', opts=dict(text=title, y='.17')),
            person(hero, 'talk', 'shock' if sad or '!' in line else 'smile'),
        ]  # fmt: skip
    two = not look.get('film') and two_amounts(line, kind, look.get('opening', {}), hero, friend)
    if two:
        return 'bg-paper-rays', dict(color='#533D76' if k % 2 else '#1F8A84'), two
    if kind == 'number':
        return ['bg-paper-stage', 'bg-paper-hills', 'bg-paper-rays'][k % 3], {}, [
            dict(fx='paper-number', on=p['$key'].split()[0], opts=dict(num=p['$NUM'], text=p['$REST'], color=colour)),
        ]  # fmt: skip
    if kind == 'list':
        return 'bg-paper-desk', {}, [dict(fx='paper-list', opts=dict(title='', items=p['$LIST']))]
    if kind == 'question':
        return 'bg-paper-room', {}, [
            person(hero, 'think', 'worried' if sad else 'smile'),
            dict(fx='paper-bubble', opts=dict(text=asked(line), side='left')),
        ]  # fmt: skip
    if kind == 'end':
        return 'bg-paper-rays', dict(color='#1F8A84'), [
            dict(fx='paper-title', opts=dict(text=title, y='.17')),
            dict(fx='paper-people', opts=dict(cast=f'{hero}::cheer::happy|{friend}::wave::happy')),
        ]  # fmt: skip
    if things:
        if things[0] in ('car', 'bike') and len(things) == 1:
            back = 'bg-paper-hills' if k % 2 else 'bg-paper-city'
            return back, {}, [
                dict(fx='paper-title', opts=dict(text=title, y='.2')),
                dict(fx='paper-drive', opts=dict(item=things[0])),
            ]  # fmt: skip
        dark = sad and things != ['moon']
        if dark:  # that place has a moon already
            things = [x for x in things if x != 'moon']
        items = '|'.join(f'{x}::{label[x]}' for x in things[:3])
        return (
            ('bg-paper-night' if dark else ['bg-paper-stage', 'bg-paper-city', 'bg-paper-room'][k % 3]),
            {},
            [dict(fx='paper-things', opts=dict(items=items))],
        )
    if sad:
        return 'bg-paper-night', {}, [
            dict(fx='paper-title', opts=dict(text=title, y='.17', hl='#E2412E')),
            person(hero, 'stop', 'worried'),
        ]  # fmt: skip
    back = ['bg-paper-city', 'bg-paper-hills', 'bg-paper-room'][k % 3]
    return back, {}, [
        dict(fx='paper-title', opts=dict(text=title, y='.17')),
        person(friend if k % 2 else hero, ['point', 'show', 'talk'][k % 3], 'happy'),
    ]  # fmt: skip


AMOUNTS = ('open-tear', 'open-grow', 'open-months')


def two_amounts(line, kind, ink, hero, friend):
    """Two amounts set against each other are drawn as things: a torn note, piles, months. None when there aren't two."""
    if kind == 'list':
        return None
    first = openings.options(line, {'opening': ink}, hero, friend)[0]
    if first['name'] != 'two amounts':
        return None
    show = first['show'][0]
    return [dict(fx=show['fx'], opts={**show['opts'], 'text': openings.headline(line, 13)})]


LIGHT = {'bg-halftone', 'bg-notebook'}  # white words can't be read on these


def graphic_scene(line, kind, timed, k, look, used, hero='man', friend='woman'):
    """The same for the looks made of type and graphics: the line in large words, with a person or a thing under it."""
    backs = look.get('backs_for', {}).get(kind) or look['backs']
    back, back_opts = backs[k % len(backs)]
    if back == 'bg-sunset':  # its yellow sun swallows the coloured words
        back, back_opts = 'bg-gradient', dict(color='#5a1030', color2='#c2375a', color3='#f08a4b')
    style = look.get('opening', {})
    if back in LIGHT or style.get('color', '#ffffff') == '#ffffff':
        ink = {x: style[x] for x in ('color', 'hl') if x in style}
    else:
        ink = dict(color='#ffffff', hl='#ffd400')
    two = two_amounts(line, kind, dict(ink), hero, friend)
    if two:
        return back, back_opts, two
    if kind == 'number':
        big = next((o for o in openings.options(line, look, hero, friend) if o['name'] == 'number'), None)
        if big:
            opts = {**big['show'][0]['opts'], **ink}
            return back, back_opts, [dict(fx='open-number', opts=opts, sfx='slam')]
    elif kind != 'list' and len(timed) <= 13:
        used['picture'] = turn = used.get('picture', -1) + 1
        opts = dict(text=openings.headline(line, 13), **ink)
        if style.get('font'):
            opts['font'] = style['font']
        thing = openings.thing_in(line)
        first, second = openings.faces(line, hero, friend)
        if first.endswith('cheer::happy'):  # nothing wrong and nothing asked: somebody shows how it is done
            first, second = f'{hero}::point::smile', f'{friend}::show::happy'
        if kind == 'end':
            opts['cast'] = f'{hero}::cheer::happy|{friend}::wave::happy'
        elif thing and thing != used.get('thing'):
            opts['item'] = used['thing'] = thing
        elif turn % 3 < 2:  # now and then the words stand alone, so that not every scene is built the same
            opts['cast'] = second if turn % 3 else first
        return back, back_opts, [dict(fx='open-headline', opts=opts, sfx='thud' if turn % 2 else 'pop')]
    cues = look['cues']
    kind = kind if kind in cues else 'key'
    choices = cues[kind]
    fx, opts = choices[used.get(kind, 0) % len(choices)]
    used[kind] = used.get(kind, 0) + 1
    p = pieces(line, timed, look['colors'][k % len(look['colors'])])
    show = dict(fx=fx, opts={a: p.get(b, b) for a, b in opts.items()})
    if kind == 'number':
        show['on'] = p['$key'].split()[0]
    return back, back_opts, [show]


def spot(line, kind, k, last, hero, friend):
    """One spot of a place the camera travels through, see open-place: words::who/pose/mood::thing"""
    slash = lambda who: who.replace('::', '/')
    first, second = openings.faces(line, hero, friend)
    thing = openings.thing_in(line)
    if last:
        who = [f'{hero}/cheer/happy', f'{friend}/wave/happy']
    elif thing and k % 2 == 0:
        who = [slash(first), thing]
    elif k % 3 == 2:  # now and then the hero is alone, so that not every spot is built the same
        who = [f'{hero}/point/smile' if first.endswith('cheer::happy') else slash(first)]
    elif {plain(w) for w in line.split()} & {'wait', 'ruk', 'ruko', 'rukiye', 'stop'}:
        who = [f'{hero}/stand/shock', f'{friend}/stop/calm']
    elif k and first.endswith('cheer::happy'):  # nothing wrong and nothing asked: they take turns explaining
        who = (
            [f'{hero}/think/calm', f'{friend}/talk/smile']
            if k % 2
            else [f'{hero}/show/happy', f'{friend}/stand/smile']
        )
    else:
        who = [slash(first), slash(second)]
    return '::'.join([openings.headline(line, 9), *who])


def from_text(text, look, hero='man', friend='woman', place=None):
    lines = split_script(text)
    out, used = [], {}
    for k, spoken in enumerate(lines):
        line = clean(spoken)
        kind, timed = kind_of(line, k, len(lines))
        if look.get('paper'):
            back, opts, show = paper_scene(line, kind, timed, k, look, hero, friend)
        else:
            back, opts, show = graphic_scene(line, kind, timed, k, look, used, hero, friend)
        if k == 0 and not look.get('film'):  # the first scene decides whether anybody sees the second
            chosen = openings.options(line, look, hero, friend)[0]
            back, opts, show = chosen.get('bg', back), chosen.get('bg_opts', opts), chosen['show']
        if place and show[0]['fx'] not in AMOUNTS and kind != 'list':
            item = spot(line, kind, k, k == len(lines) - 1, hero, friend)
            back, opts, show = 'bg-gradient', {}, [dict(fx='open-place', opts=dict(items=item, place=place))]
        scene = dict(say=line, bg=back, show=show)  # the stars stay: captions colour those words
        if '[' in spoken:
            scene['speak'] = spoken.replace('*', '')
        if opts:
            scene['bg_opts'] = opts
        shown = ' '.join(str(v) for x in show for v in x['opts'].values())
        if len(timed) < 9 and all(
            plain(w['w']) in {plain(x) for x in re.split(r'[\s|]+', shown)} | {'and', 'aur', 'or', 'ya'}
            for w in timed
        ):
            scene['captions'] = False  # the picture already says all of it
        out.append(scene)
    return out
