#!/usr/bin/env python3
"""Long video in, scored vertical clips out.

  clips.py talk.mp4 -o out                     find the best parts, write out/candidates.md, export the top 3
  clips.py talk.mp4 -o out --list              only find and score, export nothing
  clips.py talk.mp4 -o out --pick 2,5          export the ones you chose
  clips.py talk.mp4 -o out --range 63.2-101.5  export a part you chose yourself
Options: --n 3  --min 18 --max 60  --style podcast|clean|...|none  --lang hi  --words times.json|subs.srt  --music bed.mp3

Each score is out of 100 and has four parts: hook (does the first line stop you), flow (does it start and end
cleanly), value (numbers, steps, reasons), energy (pace and voice). The scores are rules, not a promise of views.
Read candidates.md and transcript.txt and choose with your own judgement: --range takes any part you like better.
A video over 4 minutes is heard quickly first, then each chosen part is heard again carefully.
"""

import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from common import SR, ff, load_words, norm, pcm, transcribe, with_picture  # noqa: E402
from hinglish import romanise  # noqa: E402

from core import report  # noqa: E402
from core.report import Stop  # noqa: E402
from core.steps import Steps  # noqa: E402

# what the first few seconds say
HOOK = {
    'question': (
        16,
        r"\?|^(why|how|what|did you know|have you|do you|are you|can you)\b|\b(kya|kyun|kyu|kaise|kitna|kitne|kab|kaun)\b",
    ),
    'number': (14, r'\d|\b(lakh|crore|hazaar|percent|million|thousand|hundred|sau)\b'),
    'you': (8, r'\b(you|your|aap|aapka|aapki|aapke|aapko|tum|tumhara)\b(?! know\b)'),
    'warning': (
        16,
        r"\b(never|stop|mistake|wrong|worst|scam|warning|secret|nobody|no one|ruin\w*|careful|you (cannot|can.t|will not|won.t)|don.t (ever|do|buy|use|make|let|start|wait|try|be)|mat|kabhi|galti|galat|dhokha|sach|raaz)\b",
    ),
    'turn': (8, r'\b(but|actually|instead|truth|problem|yet|lekin|magar|asal|asli)\b'),
    'story': (
        16,
        r'^(i (know|knew|met|remember|was|had|saw)|when i|one day|once|last (year|week|month|night)|my (wife|husband|father|mother|boss|friend)|ek baar|ek din|jab main)\b',
    ),
    'big claim': (
        8,
        r'\b(biggest|best|greatest|hardest|easiest|fastest|only|most (people|of us|men|women)|everyone|everybody|always|reason|sabse|har koi)\b',
    ),
}
VALUE = {
    'numbers': (5, r'\d|\b(lakh|crore|percent|hazaar|thousand|million)\b'),
    'steps': (
        6,
        r'\b(first|second|third|step|finally|pehla|pehle|doosra|dusra|teesra|phir|uske baad)\b',
    ),
    'reasons': (
        5,
        r'\b(because|so that|which means|that.s why|therefore|kyunki|isliye|matlab|iska matlab)\b',
    ),
    'examples': (
        5,
        r'\b(for example|for instance|like when|imagine|say you|jaise|maan lo|maan lijiye|misaal)\b',
    ),
}
# a clip that opens on one of these leans on something said earlier
LEANS = re.compile(
    r"^(and|so|but|because|also|actually|anyway|besides|thus|therefore|however|yet|instead|otherwise|similar|like|same|which|that|that.s|this|these|those|it|its|it.s|he|she|they|his|her|their|him|them|then|or|second|secondly|third|thirdly|another|in other words|on the other hand|aur|toh|to|tab|yaani|lekin|kyunki|isliye|phir|woh|wo|ye|yeh|usne|uska|unhone|iska)\b",
    re.I,
)
# talk around the talk: nobody stops scrolling for it
CHAT = re.compile(
    r"^((so|and|but|now|well),? )?(thank you|thanks|hello|hi|hey|welcome|good (morning|evening|afternoon)|ok|okay|alright|all right|sorry|excuse me|um+|uh+|absolutely|yes|yeah|no,|let me repeat|(our|the) next question|we.re going to|i.m going to|now all|i.d like to (introduce|get|thank)|as i said|i don.t know if|namaste|namaskar|shukriya|dhanyavaad)\b",
    re.I,
)
LANDS = re.compile(
    r"\b(that.s (it|why|how|the)|so remember|in the end|the point is|bas|yaad rakh\w*|isliye|toh aaj|try it|start today)\b",
    re.I,
)
STOPS = re.compile(r'(?<!\.\.)(?<!…)[.!?।]["”’\']?$')


# most Hindi sentences end on one of these; useful where the transcript has no full stops
HINDI_END = re.compile(
    r'^(hai|hain|tha|thi|hoon|hoga|hogi|honge|(kar|kah|kij|dij|lij|jaa|dekh|bata|bana)(iye|iyega)|kijiye|karo|gaya|gayi|milega|milegi)$',
    re.I,
)


def ends_well(word):
    return bool(STOPS.search(word) or HINDI_END.match(romanise(word)))


def sentences(words):
    """Split on full stops and long pauses. `opens` and `full` say whether a clip may start or end there."""
    marks = [bool(STOPS.search(w['w'])) for w in words]
    written = sum(marks) > len(words) / 60  # else the words came without full stops, and pauses must do
    out, first = [], 0
    for i, w in enumerate(words):
        gap = words[i + 1]['s'] - w['e'] if i + 1 < len(words) else 9
        if marks[i] or gap > 0.8:
            out += [words[first : i + 1]]
            first = i + 1
    parts = []
    while (
        out
    ):  # nobody hears 45 words as one sentence: break where a Hindi sentence ends, or at the longest breath
        run = out.pop(0)
        if len(run) <= 45:
            parts.append(run)
            continue
        k = next((n for n in range(5, len(run) - 4) if ends_well(run[n - 1]['w'])), None)
        k = k or max(range(8, len(run) - 8), key=lambda n: run[n]['s'] - run[n - 1]['e'])
        out[:0] = [run[:k], run[k:]]
    S = []
    for run, after in zip(parts, parts[1:] + [None]):
        gap = after[0]['s'] - run[-1]['e'] if after else 9
        capital = not run[0]['w'][:1].islower()
        S.append(
            dict(
                s=run[0]['s'],
                e=run[-1]['e'],
                words=run,
                text=' '.join(romanise(x['w']) for x in run),
                opens=not S or (S[-1]['full'] and (capital or not written)),
                full=not after or (ends_well(run[-1]['w']) or not written and gap > 0.45),
            )
        )
    return S


def hits(table, text):
    return {k: (pts, len(re.findall(rx, text, re.I))) for k, (pts, rx) in table.items()}


def score(group, stats, before=None, after=None):
    """before and after are the sentences around the group, if any."""
    text = ' '.join(s['text'] for s in group)
    dur = group[-1]['e'] - group[0]['s']
    first, last = group[0]['text'], group[-1]['text']
    opening = [w['w'] for s in group for w in s['words'] if w['s'] - group[0]['s'] < 5]
    opening = romanise(' '.join(opening))
    why, against = [], []

    h = hits(HOOK, opening)
    hook = 30 + sum(pts for pts, n in h.values() if n)
    why += ['talks to "you"' if k == 'you' else 'opens with a ' + k for k, (_, n) in h.items() if n]
    if 4 <= len(first.split()) <= 14:
        hook += 10
    elif len(first.split()) > 28:
        hook -= 10
        against.append('the first sentence is long')
    leans = LEANS.search(first)
    if leans:
        hook -= 25
        against.append(f'starts on "{leans[0]}", which leans on what came before')
    if CHAT.search(first):
        hook -= 30
        against.append('starts with small talk')

    flow = 60
    if not group[0]['opens']:
        flow -= 40
        hook -= 20
        against.append('starts in the middle of a sentence')
    if not group[-1]['full']:
        flow -= 40
        against.append('ends in the middle of a sentence')
    if not before or group[0]['s'] - before['e'] > 0.5:
        flow += 8
    if after and LEANS.search(after['text']):
        flow -= 12
        against.append(
            f'the next sentence goes on with "{after["text"].split()[0]}", so the thought may not be finished'
        )
    elif not after or after['s'] - group[-1]['e'] > 0.5:
        flow += 8
    broken = sum(s['text'].endswith(('...', '…', '-')) for s in group)
    if broken:
        flow -= 8 * broken
        against.append('breaks off and starts again inside')
    if LANDS.search(' '.join(s['text'] for s in group[-2:])):
        flow += 15
        why.append('ends on a conclusion')
    if last.rstrip('"”').endswith('?'):
        flow -= 15
        against.append('ends on a question without its answer')
    if CHAT.search(last) or len(last.split()) < 3:
        flow -= 30
        against.append(f'ends on "{last}"' if len(last.split()) < 9 else 'ends on small talk')
    if leans:
        flow -= 20
    gaps = [b['s'] - a['e'] for a, b in zip(group, group[1:])]
    if gaps and max(gaps) > 2.5:
        flow -= 12
        against.append(f'has a {max(gaps):.1f} s pause inside')
    flow += 10 if 22 <= dur <= 45 else 0

    v = hits(VALUE, text)
    value = 25 + sum(min(n, 4) * pts for pts, n in v.values())
    why += [f'{n} {k}' if n > 1 else f'1 {k[:-1]}' for k, (_, n) in v.items() if n]
    distinct = {norm(w) for w in text.split() if len(w) > 4}
    value += min(20, len(distinct) / max(dur, 1) * 18)

    pace = sum(len(s['words']) for s in group) / max(dur, 1)
    loud, swing = stats['level'](group[0]['s'], group[-1]['e'])
    energy = 50 + (pace / stats['pace'] - 1) * 60 + (loud - 1) * 40 + (swing - 1) * 30
    if pace > stats['pace'] * 1.12:
        why.append('faster than the rest of the talk')

    part = {
        k: int(max(0, min(100, x))) for k, x in dict(hook=hook, flow=flow, value=value, energy=energy).items()
    }
    total = round(part['hook'] * 0.35 + part['flow'] * 0.25 + part['value'] * 0.25 + part['energy'] * 0.15)
    return total, part, why[:6], against


def find(words, audio, lo=18, hi=60):
    S = sentences(words)
    hop = SR // 10
    rms = np.sqrt(np.add.reduceat(audio**2, np.arange(0, len(audio), hop)) / hop + 1e-12)
    talk = rms[rms > max(np.percentile(rms, 20) * 1.5, rms.max() * 0.03)]
    base, base_sw = (talk.mean(), talk.std() + 1e-6) if len(talk) else (1, 1)

    def level(a, b):
        r = rms[int(a * 10) : int(b * 10)]
        r = r[r > base * 0.2]
        return (r.mean() / base, r.std() / base_sw) if len(r) else (0, 0)

    stats = dict(level=level, pace=len(words) / max(1, sum(s['e'] - s['s'] for s in S)))
    C = []
    for i in range(len(S)):
        for j in range(i, len(S)):
            d = S[j]['e'] - S[i]['s']
            if d > hi:
                break
            if d < lo:
                continue
            t, part, why, against = score(
                S[i : j + 1], stats, S[i - 1] if i else None, S[j + 1] if j + 1 < len(S) else None
            )
            C.append(
                dict(
                    start=round(S[i]['s'], 2),
                    end=round(S[j]['e'], 2),
                    score=t,
                    parts=part,
                    why=why,
                    against=against,
                    title=' '.join(S[i]['text'].split()[:9]).strip(' ,.'),
                    text=' '.join(s['text'] for s in S[i : j + 1]),
                )
            )
    if not C and S and lo > 0:  # a short video: offer the whole thing
        return find(words, audio, 0, hi) if S[-1]['e'] - S[0]['s'] <= lo else []
    # a part cut out of a sentence is offered only when there is nothing whole
    whole = [c for c in C if not any('middle of a sentence' in a for a in c['against'])]
    C = sorted(whole or C, key=lambda c: -c['score'])
    out = []
    for c in C:  # no two clips share more than a fifth of their time
        if all(
            min(c['end'], o['end']) - max(c['start'], o['start'])
            < 0.2 * min(c['end'] - c['start'], o['end'] - o['start'])
            for o in out
        ):
            out.append(c)
        if len(out) == 12:
            break
    return out


def clock(t):
    return (
        f'{int(t // 3600)}:{int(t % 3600 // 60):02}:{t % 60:04.1f}'
        if t >= 3600
        else f'{int(t // 60)}:{t % 60:04.1f}'
    )


def write_list(C, video, path):
    L = [
        f'# Clips found in {Path(video).name}',
        '',
        'Scores come from fixed rules about the words and the voice. They sort the list, they do not predict views. Read the text before choosing.',
        '',
        '| # | Score | Hook | Flow | Value | Energy | From | To | Length | Opens with |',
        '|---|---|---|---|---|---|---|---|---|---|',
    ]
    for i, c in enumerate(C, 1):
        p = c['parts']
        L.append(
            f"| {i} | **{c['score']}** | {p['hook']} | {p['flow']} | {p['value']} | {p['energy']} | {clock(c['start'])} | {clock(c['end'])} | {c['end'] - c['start']:.0f} s | {c['title'].replace('|', '/')} |"
        )
    for i, c in enumerate(C, 1):
        L += [
            '',
            f"## {i}. {c['title']}",
            '',
            f"Score {c['score']}. Good: {', '.join(c['why']) or 'nothing special'}."
            + (f" Watch out: {'; '.join(c['against'])}." if c['against'] else ''),
            '',
            '> ' + c['text'],
        ]
    path.write_text('\n'.join(L) + '\n', encoding='utf-8')


def export(video, clip, words, out, style, lang, music, name, roman=True):
    """Cut the part out with a little air around it, then follow the speaker and style it. Returns (file, checks)."""
    folder = out / name
    folder.mkdir(parents=True, exist_ok=True)
    first, last = clip['start'], clip['end']
    before = max((w['e'] for w in words if w['e'] <= first + 0.02), default=0)
    after = min((w['s'] for w in words if w['s'] >= last - 0.02), default=1e9)
    a = max(0, first - 0.15, min(before, first - 0.03))
    b = min(last + 0.35, max(after, last + 0.03))
    raw = folder / 'part.mp4'
    steps = Steps(folder)
    if steps.needed('part', [Path(video).resolve(), a, b], [raw]):
        ff(
            *('-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', video),
            *('-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-c:a', 'aac', '-b:a', '256k', raw),
        )
        steps.finished('part')
    inside = [
        dict(w, s=round(w['s'] - a, 3), e=round(w['e'] - a, 3))
        for w in words
        if w['s'] >= clip['start'] - 0.02 and w['e'] <= clip['end'] + 0.02
    ]
    if style == 'none':
        from reframe import reframe

        film = folder / 'reel.mp4'
        print('framing:', reframe(raw, film))
        return film, []
    from reel import build

    return build(raw, folder, style, lang, music=music, roman=roman, make_stills=False, ready_words=inside)


def chosen(a, found, length):
    """The parts to export, as [(folder name, clip)]."""
    if a.range:
        try:
            start, end = map(float, a.range.split('-'))
        except ValueError:
            raise Stop('--range needs two times in seconds', next='--range 63.2-101.5')
        if not 0 <= start < end <= length + 0.5:
            raise Stop(
                f'--range {a.range} is not inside the video, which is {length:.1f} s long',
                next='take the times from transcript.txt: --range START-END',
            )
        return [(f'part-{start:g}-{end:g}', dict(start=start, end=end))]
    try:
        ids = [int(x) for x in a.pick.split(',')] if a.pick else range(1, min(a.n, len(found)) + 1)
    except ValueError:
        raise Stop('--pick needs numbers from candidates.md', next='--pick 2,5')
    wrong = [i for i in ids if not 1 <= i <= len(found)]
    if wrong:
        raise Stop(f'There is no candidate {wrong[0]}; the list has {len(found)}')
    return [(f'clip-{i}', found[i - 1]) for i in ids]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('video')
    p.add_argument('-o', '--out', default='clips-out')
    p.add_argument('--n', type=int, default=3, help='how many of the best to export')
    p.add_argument('--min', type=float, default=18, help='shortest clip in seconds')
    p.add_argument('--max', type=float, default=60, help='longest clip in seconds')
    p.add_argument('--style', default='podcast', help='a look from `studio.py styles`, or none')
    p.add_argument('--lang', help='language of the voice, such as hi or en')
    p.add_argument('--words', help='word times you already have: .json, .srt or .vtt')
    p.add_argument('--music')
    p.add_argument(
        '--careful', action='store_true', help='listen carefully to the whole video from the start'
    )
    p.add_argument('--list', action='store_true', help='find and score only')
    p.add_argument('--pick', help='numbers from candidates.md, such as 2,5')
    p.add_argument('--range', help='a part you chose yourself, in seconds: 63.2-101.5')
    p.add_argument('--hindi-letters', action='store_true')
    a = p.parse_args()
    if not Path(a.video).exists():
        raise Stop(f'No video at {a.video}')
    if not a.list:  # --list also works on a sound file
        with_picture(a.video)
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    sound = pcm(a.video)
    steps = Steps(out)
    # a long video is first heard quickly, only to find the good parts; each chosen part is then heard carefully
    quick = not a.words and not a.careful and len(sound) / SR > 240
    raw = out / ('words-quick.json' if quick else 'words-raw.json')
    if a.words:
        words = load_words(a.words)
    else:
        if steps.needed('words', [Path(a.video).resolve(), a.lang, quick], [raw]):
            raw.unlink(missing_ok=True)
            transcribe(a.video, a.lang, cache=raw, quick=quick)
            steps.finished('words')
        words = json.loads(raw.read_text(encoding='utf-8'))['words']
    if not words:
        raise Stop('No speech found, so there is nothing to score')
    found = find(words, sound, a.min, a.max)
    (out / 'candidates.json').write_text(json.dumps(found, ensure_ascii=False, indent=1), encoding='utf-8')
    (out / 'transcript.txt').write_text(transcript(words), encoding='utf-8')
    write_list(found, a.video, out / 'candidates.md')
    print((out / 'candidates.md').read_text(encoding='utf-8').split('\n## ')[0])
    files = dict(
        candidates=out / 'candidates.md',
        candidates_data=out / 'candidates.json',
        transcript=out / 'transcript.txt',
    )
    if a.list:
        report.done(
            files=files,
            candidates=[
                {k: c[k] for k in ('start', 'end', 'score', 'title', 'why', 'against')} for c in found
            ],
            next=f'read candidates.md, then: python studio.py clips "{a.video}" -o "{out}" --pick 1,2 or --range START-END',
        )
        return 0
    if not found and not a.range:
        raise Stop(
            f'No part between {a.min:g} and {a.max:g} seconds stands on its own',
            next='read transcript.txt and use --range START-END, or change --min and --max',
        )
    checks, waiting = [], []
    for name, clip in chosen(a, found, len(sound) / SR):
        print(f"\n{name}: {clock(clip['start'])} to {clock(clip['end'])}", flush=True)
        heard = words
        if quick:
            heard, clip = careful(a.video, clip, a.lang, out / name, words)
        try:
            film, seen = export(
                a.video, clip, heard, out, a.style, a.lang, a.music, name, not a.hindi_letters
            )
        except Stop as e:  # one clip that needs a person does not hold up the others
            waiting.append((name, e))
            print(f'{name} is not drawn yet: {e}', flush=True)
            continue
        files[name] = film
        checks += [dict(c, name=f"{name} {c['name']}") for c in seen]
    if waiting:
        drawn = [k for k in files if k not in ('candidates', 'candidates_data', 'transcript')]
        name, e = waiting[0]
        raise Stop(
            f"Not drawn yet: {', '.join(n for n, _ in waiting)}. Drawn: {', '.join(drawn) or 'none'}",
            problems=[
                dict(p, where=f"{n} {p['where']}") if isinstance(p, dict) else f'{n}: {p}'
                for n, e in waiting
                for p in e.problems or [str(e)]
            ],
            next=(e.next or f'python studio.py validate "{out / name}"')
            + f'. Then: python studio.py render "{out / name}"',
            files={k: str(v) for k, v in files.items()},
            checks=checks,
        )
    ok = report.done(
        files=files, checks=checks, next='watch the clips; edit plan.json in a clip folder and use `render`'
    )
    return 0 if ok else 1


def careful(video, clip, lang, folder, words):
    """Listen again, slowly, to one part only. Returns its words, and the clip with edges moved to match them."""
    folder.mkdir(parents=True, exist_ok=True)
    a, b = max(0, clip['start'] - 0.6), clip['end'] + 0.8
    cache = folder / f'words-{a:.2f}-{b:.2f}.json'
    if not cache.exists():
        sound = folder / 'listen.wav'
        ff('-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', video, '-ac', '1', '-ar', str(SR), sound)
        transcribe(sound, lang, cache=cache)
        sound.unlink()
    heard = json.loads(cache.read_text(encoding='utf-8'))['words']
    heard = [dict(w, s=round(w['s'] + a, 3), e=round(w['e'] + a, 3)) for w in heard]
    if not heard:
        return words, clip
    # the two passes place words a little differently, so the first and last word are found by what was said
    inside = [w for w in words if w['s'] >= clip['start'] - 0.02 and w['e'] <= clip['end'] + 0.02]
    same = SequenceMatcher(None, [norm(w['w']) for w in inside], [norm(w['w']) for w in heard], False)
    pairs = [(m.a + k, m.b + k) for m in same.get_matching_blocks() for k in range(m.size)]
    if not pairs:
        return heard, clip
    start = max(0, pairs[0][1] - pairs[0][0])
    end = min(len(heard) - 1, pairs[-1][1] + len(inside) - 1 - pairs[-1][0])
    return heard, dict(clip, start=heard[start]['s'], end=heard[end]['e'])


def transcript(words):
    """The whole talk with times, for an AI or a person to choose from."""
    return '\n'.join(f"[{s['s']:.1f}-{s['e']:.1f}] {s['text']}" for s in sentences(words)) + '\n'


if __name__ == '__main__':
    report.run(main)
