#!/usr/bin/env python3
"""Several openings for one reel, side by side, so the best first three seconds can be chosen.

  openings.py PROJECT              draws every opening that fits the first line -> openings.jpg
  openings.py PROJECT --pick 3     puts number 3 into scenes.json

PROJECT was made by `make`. The words that are spoken stay the same; only the picture of scene 1 changes.
The best hook is often a sharper line, so also try another first line in scenes.json.
"""

import argparse
import copy
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from hinglish import romanise  # noqa: E402
from planner import EVERYDAY, NEGATIVE, moment, phrase, plain, tidy  # noqa: E402

from core import report  # noqa: E402
from core.amounts import find  # noqa: E402
from core.lock import clean  # noqa: E402
from core.report import Stop  # noqa: E402

SEEN = (0.0, 0.1, 0.5, 1.0, 1.6, 2.4)  # the moments shown on the sheet
DEFAULT = dict(color='#ffffff', hl='#ffd400')
SORRY = set('problem tension mushkil loss nuksaan worry dar mehenga expensive late galti mistake band wrong broken lost never cry crying hurt hurts sting stings pain dard'.split())  # fmt: skip
ANGRY = set('nahi nahin mat galat wrong stop lie jhooth fake'.split())


def spoken(line):
    """The words of a line, with the key word found by the same rules as everywhere else."""
    timed = [dict(w=w, s=k * 0.3, e=k * 0.3 + 0.25) for k, w in enumerate(line.split())]
    return moment(timed)


def headline(line, most=7):
    """The hook as few words as possible, with its key words in *stars*: whole sentences first, else a phrase."""
    if '*' in line and len(line.split()) <= most + 3:
        return line
    said = parts(line)
    text = said[0]
    many = 1
    for s in said[1:]:
        if len((text + ' ' + s).split()) > most:
            break
        text, many = text + ' ' + s, many + 1
    kind, i, j, words = spoken(text)
    if len(words) > most + 2:
        a, b = phrase(words, i, j, most)
        words, i, j = words[a:b], i - a, j - a
    if many > 1:  # the last short sentence is the punch: "My coffee was cold? *Again?*"
        last = len(said[many - 1].split())
        i, j = len(words) - (last if last < 3 else 1), len(words)
    out = ' '.join(f"*{w['text']}*" if i <= k < j else w['text'] for k, w in enumerate(words))
    return (out[:1].upper() + out[1:]).replace('* *', ' ')


def parts(line):
    """The sentences of a line."""
    return [s.strip() for s in re.split(r'(?<=[.!?।])\s+', line.replace('*', '')) if s.strip()]


def faces(line, hero='man', friend='woman'):
    """Two people whose poses fit the line."""
    words = {plain(romanise(w)) for w in line.split()}
    if words & SORRY:
        first, second = f'{hero}::worry::shock', f'{friend}::point::angry'
    elif '?' in line:
        first, second = f'{hero}::shrug::shock', f'{friend}::talk::angry'
    elif words & ANGRY:
        first, second = f'{hero}::show::happy', f'{friend}::stop::angry'
    else:
        first, second = f'{hero}::cheer::happy', f'{friend}::shrug::shock'
    return first, second


def thing_in(line):
    from scenes import THING_OF

    return next((THING_OF[w] for w in (plain(romanise(x.replace('*', ''))) for x in line.split()) if w in THING_OF), None)  # fmt: skip


MONTHS = r'(?:months?|mahin[ae]|mahino|years?|saal)\b'
# what is left of the first amount, not another thing with its own price
LEFT = set('aaye aaya aayi aye mile mila mili bache bacha bachi haath sirf only left got get gets received remain remains arrived'.split())  # fmt: skip
RUPEES = r'₹|\brs\b|rupay|rupees|lakh|crore|karod|hazaa?r|\d,\d\d,\d{3}'


def grouped(value):
    """190500 -> 1,90,500"""
    text = f'{value:.0f}'
    head, tail = text[:-3], text[-3:]
    return ','.join([*re.findall(r'\d{1,2}(?=(?:\d\d)*$)', head), tail]) if head else tail


def two_amounts(line):
    """(effect, options) when the line sets two amounts or two lengths of time against each other, else None."""
    line = line.replace('*', '')
    found = find(line)
    if len(found) != 2 or any(n.percent for n in found):
        return None
    a, b = found
    digits = lambda n: re.search(r'\d', n.text)
    unit = [re.match(r'\s*(' + MONTHS + ')', line[n.end :], re.I) for n in found]
    if unit[1]:
        names = [(u or unit[1]).group(1) for u in unit]
        # both the same kind, or one in months and one in years, as the script has it
        if a.value != b.value or names[0] != names[1]:
            long = [n.value * (12 if re.match('y|s', w, re.I) else 1) for n, w in zip(found, names)]
            if max(long) <= 360 and long[0] != long[1] and all(digits(n) for n in found):
                return 'open-months', {'from': f'{a.text} {names[0]}', 'to': f'{b.text} {names[1]}'}
        return None
    year = lambda n: re.fullmatch(r'(19|20)\d\d', n.text) and '₹' not in line
    if min(a.value, b.value) < 100 or year(a) or year(b) or a.value == b.value:
        return None
    sign = '$' if '$' in line else '₹' if re.search(RUPEES, line, re.I) else ''
    show = lambda n: sign + (n.text if digits(n) else grouped(n.value)).strip('₹$,. ')
    gap = line[a.end : b.start]
    after = {plain(w) for w in (gap + ' ' + line[b.end :]).split()}
    if 0.05 < b.value / a.value < 1 and (after & LEFT or plain(gap) in ('to', 'se')):
        return 'open-tear', {'from': show(a), 'to': show(b), 'part': ''}
    more = max(a.value, b.value) / min(a.value, b.value)
    if not 1.08 < more < 12:
        return None  # nobody would see the difference, or the small pile

    def name(text):
        words = re.split(r'[.!?,;:]', re.sub(r'[₹$]', ' ', text).strip(' .,!?;:'))[-1].split()[-2:]
        while words and plain(words[0]) in ('and', 'aur', 'but', 'lekin', 'or', 'ya', 'the', 'a'):
            words = words[1:]
        text = tidy(' '.join(words))
        return text[:1].upper() + text[1:]

    first, second = name(line[: a.start]), name(gap)
    if plain(gap) in ('to', 'se'):
        first, second = 'Before', 'After'
    if not first or not second:
        return None
    return 'open-grow', dict(items=f'{first}::{show(a)}|{second}::{show(b)}')


def options(line, look, hero='man', friend='woman'):
    """Every opening that suits this line, the safest first. -> [{name, why, show, bg?, bg_opts?}]"""
    line = clean(line)
    style = {**DEFAULT, **look.get('opening', {})}
    ink = {k: style[k] for k in ('color', 'hl')}
    text = headline(line)
    said = parts(line)
    first, second = faces(line, hero or 'man', friend or 'woman')
    letters = dict(font=style['font']) if style.get('font') else {}
    out = []

    def add(name, why, fx, opts):
        out.append(dict(name=name, why=why, show=[dict(fx=fx, opts=opts)]))

    add('two people', 'a face and a feeling in the first frame', 'open-headline', dict(text=text, cast=f'{first}|{second}', **ink, **letters))  # fmt: skip
    thing = thing_in(line)
    if thing:
        add('one thing', f'the {thing} everybody knows, moving', 'open-headline', dict(text=text, item=thing, **ink, **letters))  # fmt: skip
    kind, i, j, words = spoken(line)
    number = next(iter(find(line.replace('*', ''))), None)
    if kind == 'number' and number:
        amount = tidy(' '.join(w['text'] for w in words[i:j]))
        before = tidy(' '.join(w['text'] for w in words[max(0, i - 4) : i]))
        after = tidy(' '.join(w['text'] for w in words[j : j + 5]))
        clock = plain(after.split(' ')[0]) in ('am', 'pm', 'baje') if after else False
        if 2 <= len(amount) <= 12 and not clock:
            add('number', 'the number is the surprise', 'open-number', dict(text=amount, lead=before, label=after, **ink))  # fmt: skip
    pair = two_amounts(line)
    if pair:
        why = dict(tear='what is missing gets torn off', grow='the difference is a pile you can see', months='every month is a page')  # fmt: skip
        watch = dict(cast=f'{hero or "man"}::stand::happy::shock') if pair[0] == 'open-tear' else {}
        add('two amounts', why[pair[0][5:]], pair[0], dict(text=text, **pair[1], **watch, **ink))
        out.insert(0, out.pop())  # a change you can see says more than any words
    if (
        len(said) >= 2
        and len(said[-1].split()) <= 4
        and {plain(w) for w in said[-1].split()} & (ANGRY | set(NEGATIVE))
    ):
        add('crossed out', 'a belief, then the answer', 'open-strike', dict(text=' '.join(said[:-1]), label=said[-1], color=ink['color'], hl='#e8341f'))  # fmt: skip
    if 2 <= len(said) <= 6 and all(len(s) <= 60 for s in said):
        items = '|'.join(f"{'them' if k % 2 == 0 else 'me'}::{s}" for k, s in enumerate(said))
        add('chat', 'two people talk, the next message is on its way', 'open-chat', dict(items=items, name=style.get('name', 'Friend')))  # fmt: skip
    sides = re.split(r'\s+(?:vs\.?|versus|or|ya)\s+', line.replace('*', '').rstrip('?.! '), flags=re.I)
    if len(sides) != 2 and len(said) == 2:
        sides = said
    if len(sides) == 2 and all(1 <= len(s.split()) <= 4 for s in sides):
        a, b = (style.get('sides') or ['#ff3d2e', '#241a52'])[:2]
        add('two sides', 'two claims push each other', 'open-versus', dict(left=tidy(sides[0]) + ('?' if sides[0].endswith('?') else ''), right=tidy(sides[1]) + ('?' if sides[1].endswith('?') else ''), color=a, color2=b, pick='2'))  # fmt: skip
    add('words alone', 'the line fills the frame', 'open-headline', dict(text=text, **ink, **letters))
    for o in out:
        if style.get('bg'):
            o['bg'], o['bg_opts'] = style['bg'][0], style['bg'][1]
    return out


def first_scene(scene, option):
    """Scene 1 with another opening. The words stay."""
    new = {k: v for k, v in scene.items() if k in ('say', 'speak', 'note', 'drop', 'brand')}
    new['show'] = copy.deepcopy(option['show'])
    if option.get('bg') or scene.get('bg'):
        new['bg'] = option.get('bg') or scene['bg']
        opts = option.get('bg_opts') if option.get('bg') else scene.get('bg_opts')
        if opts:
            new['bg_opts'] = opts
    return new


def sheet(project, data, found, seconds):
    """Draws each opening with the real film around it. -> (picture, what was measured for each)"""
    import cv2
    import make
    import numpy as np
    from hookcheck import STEP, judge

    timing = json.loads((project / 'timing.json').read_text(encoding='utf-8'))
    until = min(3.2, timing['seconds'] - 0.1)
    times = [round(i * STEP, 2) for i in range(int(until / STEP) + 1)]
    folder = project / 'openings'
    shutil.rmtree(folder, ignore_errors=True)
    rows, results = [], []
    for k, option in enumerate(found):
        mine = copy.deepcopy(data)
        if option.get('show'):
            mine['scenes'][0] = first_scene(data['scenes'][0], option)
        plan = make.plan_again(mine, project, timing)
        plan['effects'] = [e for e in plan['effects'] if e['start'] < until]
        file = project / f'plan-opening-{k + 1}.json'
        file.write_text(json.dumps(plan, ensure_ascii=False), encoding='utf-8')
        out = folder / str(k + 1)
        run = subprocess.run(['node', str(HERE.parent / 'fx/render.mjs'), str(file), str(out), '--still', ','.join(map(str, times)), '--scale', '.25'], stderr=subprocess.PIPE, encoding='utf-8')  # fmt: skip
        file.unlink()
        if run.returncode:
            raise Stop(f'Opening {k + 1} could not be drawn: {run.stderr.strip().splitlines()[-1]}')
        frames = np.stack([cv2.imdecode(np.fromfile(str(out / f't{t:.2f}.jpg'), np.uint8), 1) for t in times])
        results.append(judge(frames))
        show = [frames[min(len(frames) - 1, round(t / STEP))] for t in SEEN]
        rows.append(label(np.hstack([cv2.copyMakeBorder(f, 0, 0, 0, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for f in show]), k + 1))  # fmt: skip
    picture = project / 'openings.jpg'
    cv2.imencode('.jpg', np.vstack(rows), [1, 88])[1].tofile(str(picture))
    shutil.rmtree(folder, ignore_errors=True)
    return picture, results


def label(row, number):
    """The row with its number in front and the seconds are always those of SEEN."""
    import cv2
    import numpy as np

    side = np.full((row.shape[0] + 10, 90, 3), 255, np.uint8)
    cv2.putText(side, str(number), (22, 260), cv2.FONT_HERSHEY_DUPLEX, 2, (30, 30, 30), 3, cv2.LINE_AA)
    return np.hstack([side, cv2.copyMakeBorder(row, 0, 10, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))])


def main():
    import make

    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('project')
    p.add_argument('--pick', type=int, help='number of the opening to use')
    a = p.parse_args()
    project = Path(a.project)
    file = project / 'scenes.json'
    if not file.exists():
        raise Stop(
            f'No scenes.json in {project}', next='make it first: python studio.py make script.txt --stills'
        )
    data = make.read_scenes(file, None, {})
    look = make.look_named(data['look'])
    if look.get('film'):
        raise Stop(
            'The look film-paper keeps its own opening',
            next='try openings in the look paper: they are the same scenes',
        )
    found = options(data['scenes'][0]['say'], look, data.get('hero'), data.get('friend'))
    if a.pick is not None:
        if not 1 <= a.pick <= len(found):
            raise Stop(f'There is no opening {a.pick}', next=f'choose 1 to {len(found)}')
        shutil.copyfile(file, project / 'scenes-before.json')
        data['scenes'][0] = first_scene(data['scenes'][0], found[a.pick - 1])
        file.write_text(make.neat(data), encoding='utf-8')
        report.done(
            files=dict(scenes=file),
            picked=found[a.pick - 1]['name'],
            next=f'python studio.py make "{project}" --stills',
        )
        return 0
    if not (project / 'timing.json').exists():
        raise Stop(
            'The timing of this reel is not known yet', next=f'python studio.py make "{project}" --stills'
        )
    picture, results = sheet(project, data, found, 3)
    rows = []
    for k, (o, r) in enumerate(zip(found, results)):
        bad = [x['name'] for x in r if not x['ok']]
        rows.append(
            dict(number=k + 1, name=o['name'], why=o['why'], good=len(r) - len(bad), of=len(r), weak=bad)
        )
        print(f"{k + 1}  {o['name']:13} {len(r) - len(bad)} of {len(r)}  {o['why']}" + (f"; weak: {', '.join(bad)}" if bad else ''))  # fmt: skip
    print('columns: ' + ', '.join(f'{t:g} s' for t in SEEN))
    report.done(
        files=dict(openings=picture),
        openings=rows,
        next=f'look at openings.jpg, then: python studio.py openings "{project}" --pick NUMBER',
    )
    return 0


if __name__ == '__main__':
    report.run(main)
