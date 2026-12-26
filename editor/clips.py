#!/usr/bin/env python3
"""Long video in, scored vertical clips out.

  clips.py talk.mp4 -o out                     find the best parts, write out/candidates.md, export the top 3
  clips.py talk.mp4 -o out --list              only find and score, export nothing
  clips.py talk.mp4 -o out --pick 2,5          export the ones you chose
  clips.py talk.mp4 -o out --range 63.2-101.5  export a part you chose yourself
Options: --n 3  --min 18 --max 60  --style podcast|clean|...|none  --lang hi  --words times.json|subs.srt  --music bed.mp3

Each score is out of 100 and has four parts: hook (does the first line stop you), flow (does it start and end
cleanly), value (numbers, steps, reasons), energy (pace and voice). The scores are rules, not a promise of views.
Read candidates.md and choose with your own judgement: it gives the full text of every clip.
"""
import argparse

from common import *

HOOK = {
    'question': (16, r'\?|\b(kya|kyun|kyu|kaise|kitna|kitne|kab|kaun|why|how|what|when|who|did you know|have you)\b'),
    'number': (14, r'\d|\b(lakh|crore|hazaar|percent|million|thousand|sau)\b'),
    'you': (8, r'\b(you|your|aap|aapka|aapki|aapke|aapko|tum|tumhara)\b'),
    'warning': (16, r'\b(never|stop|don.?t|mistake|wrong|worst|scam|warning|secret|nobody|mat|kabhi|galti|galat|dhokha|sach|raaz)\b'),
    'turn': (8, r'\b(but|actually|instead|truth|problem|lekin|magar|asal|asli|problem yeh)\b'),
}
VALUE = {
    'numbers': (5, r'\d|\b(lakh|crore|percent|hazaar)\b'),
    'steps': (6, r'\b(first|second|third|step|then|next|finally|pehla|pehle|doosra|dusra|teesra|phir|uske baad)\b'),
    'reasons': (5, r'\b(because|so that|which means|that.s why|kyunki|isliye|matlab|iska matlab)\b'),
    'examples': (5, r'\b(for example|for instance|like when|imagine|say you|jaise|maan lo|maan lijiye|misaal)\b'),
}
# a clip that opens on one of these leans on something said earlier
LEANS = re.compile(r"^(and|so|but|because|also|which|that|this|it|he|she|they|then|or|aur|toh|to|lekin|kyunki|isliye|phir|woh|wo|ye|yeh|usne|uska|unhone|iska)\b", re.I)
LANDS = re.compile(r"\b(that.s (it|why|how|the)|so remember|in the end|the point is|bas|yaad rakh\w*|isliye|toh aaj|try it|start today)\b", re.I)


def sentences(words):
    """split on full stops and on real pauses"""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        ends = re.search(r'[.!?।]["”]?$', w['w'])
        if nxt is None or ends or nxt['s'] - w['e'] > .8 or len(cur) > 45:
            out.append(dict(s=cur[0]['s'], e=cur[-1]['e'], words=cur, full=bool(ends) or nxt is None or nxt['s'] - w['e'] > .8,
                            text=' '.join(romanise(x['w']) for x in cur)))
            cur = []
    return out


def hits(table, text):
    return {k: (pts, len(re.findall(rx, text, re.I))) for k, (pts, rx) in table.items()}


def score(group, stats, prev_gap):
    text = ' '.join(s['text'] for s in group)
    dur = group[-1]['e'] - group[0]['s']
    first, opening = group[0]['text'], ' '.join(w['w'] for s in group for w in s['words'] if w['s'] - group[0]['s'] < 4)
    opening = romanise(opening)
    why, against = [], []

    h = hits(HOOK, opening)
    hook = 30 + sum(pts for pts, n in h.values() if n)
    why += ['opens with a ' + k if k != 'you' else 'talks to "you"' for k, (_, n) in h.items() if n]
    if len(first.split()) <= 12:
        hook += 10
    if LEANS.search(first):
        hook -= 25
        against.append(f'starts on "{first.split()[0]}", which leans on what came before')

    flow = 55
    if group[-1]['full']:
        flow += 15
    else:
        flow -= 25
        against.append('ends in the middle of a thought')
    if prev_gap > .5:
        flow += 10
    if LANDS.search(' '.join(s['text'] for s in group[-2:])):
        flow += 15
        why.append('ends on a conclusion')
    if LEANS.search(first):
        flow -= 20
    gaps = [b['s'] - a['e'] for a, b in zip(group, group[1:])]
    if gaps and max(gaps) > 2.5:
        flow -= 12
        against.append(f'has a {max(gaps):.1f} s pause inside')
    flow += 5 if 22 <= dur <= 45 else 0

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

    part = {k: int(max(0, min(100, x))) for k, x in dict(hook=hook, flow=flow, value=value, energy=energy).items()}
    total = round(part['hook'] * .35 + part['flow'] * .25 + part['value'] * .25 + part['energy'] * .15)
    return total, part, why[:6], against


def find(words, audio, lo=18, hi=60):
    S = sentences(words)
    hop = SR // 10
    rms = np.sqrt(np.add.reduceat(audio ** 2, np.arange(0, len(audio), hop)) / hop + 1e-12)
    talk = rms[rms > max(np.percentile(rms, 20) * 1.5, rms.max() * .03)]
    base, base_sw = (talk.mean(), talk.std() + 1e-6) if len(talk) else (1, 1)

    def level(a, b):
        r = rms[int(a * 10):int(b * 10)]
        r = r[r > base * .2]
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
            t, part, why, against = score(S[i:j + 1], stats, S[i]['s'] - S[i - 1]['e'] if i else 9)
            C.append(dict(start=round(S[i]['s'], 2), end=round(S[j]['e'], 2), score=t, parts=part, why=why, against=against,
                          title=' '.join(S[i]['text'].split()[:9]).strip(' ,.'), text=' '.join(s['text'] for s in S[i:j + 1])))
    if not C and S and lo > 0:   # a short video: offer the whole thing
        return find(words, audio, 0, hi) if S[-1]['e'] - S[0]['s'] <= lo else []
    C.sort(key=lambda c: -c['score'])
    out = []
    for c in C:                  # no two clips share more than a fifth of their time
        if all(min(c['end'], o['end']) - max(c['start'], o['start']) < .2 * min(c['end'] - c['start'], o['end'] - o['start']) for o in out):
            out.append(c)
        if len(out) == 12:
            break
    return out


def clock(t):
    return f'{int(t // 3600)}:{int(t % 3600 // 60):02}:{t % 60:04.1f}' if t >= 3600 else f'{int(t // 60)}:{t % 60:04.1f}'


def report(C, video, path):
    L = [f'# Clips found in {Path(video).name}', '',
         'Scores come from fixed rules about the words and the voice. They sort the list, they do not predict views. Read the text before choosing.', '',
         '| # | Score | Hook | Flow | Value | Energy | From | To | Length | Opens with |', '|---|---|---|---|---|---|---|---|---|---|']
    for i, c in enumerate(C, 1):
        p = c['parts']
        L.append(f"| {i} | **{c['score']}** | {p['hook']} | {p['flow']} | {p['value']} | {p['energy']} | {clock(c['start'])} | {clock(c['end'])} | {c['end'] - c['start']:.0f} s | {c['title'].replace('|', '/')} |")
    for i, c in enumerate(C, 1):
        L += ['', f"## {i}. {c['title']}", '', f"Score {c['score']}. Good: {', '.join(c['why']) or 'nothing special'}." + (f" Watch out: {'; '.join(c['against'])}." if c['against'] else ''), '', '> ' + c['text']]
    path.write_text('\n'.join(L) + '\n', encoding='utf-8')


def export(video, c, words, out, style, lang, music, name, roman=True):
    """cut the part out (with a little air), then follow the speaker and style it"""
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    a, b = max(0, c['start'] - .15), c['end'] + .35
    raw = d / 'part.mp4'
    ff('-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', video, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-c:a', 'aac', '-b:a', '256k', raw)
    W = [dict(w, s=round(w['s'] - a, 3), e=round(w['e'] - a, 3)) for w in words if w['s'] >= c['start'] - .02 and w['e'] <= c['end'] + .02]
    if style == 'none':
        from reframe import reframe
        f = d / 'reel.mp4'
        print('framing:', reframe(raw, f))
    else:
        from reel import build
        f = build(raw, d, style, lang, music=music, pre=W, roman=roman, do_stills=False)
    raw.unlink()
    return f


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('video'); a.add_argument('-o', '--out', default='clips-out'); a.add_argument('--n', type=int, default=3)
    a.add_argument('--min', type=float, default=18); a.add_argument('--max', type=float, default=60)
    a.add_argument('--style', default='podcast'); a.add_argument('--lang'); a.add_argument('--words'); a.add_argument('--music')
    a.add_argument('--list', action='store_true'); a.add_argument('--pick'); a.add_argument('--range'); a.add_argument('--hindi-letters', action='store_true')
    z = a.parse_args()
    out = Path(z.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    sound = pcm(z.video)
    W = load_words(z.words) if z.words else transcribe(z.video, z.lang, cache=out / 'words-raw.json')['words']
    if not W:
        raise SystemExit('No speech found, so there is nothing to score.')
    C = find(W, sound, z.min, z.max)
    (out / 'candidates.json').write_text(json.dumps(C, ensure_ascii=False, indent=1))
    report(C, z.video, out / 'candidates.md')
    print((out / 'candidates.md').read_text().split('\n## ')[0])
    if z.list:
        raise SystemExit(0)
    if z.range:
        s, e = map(float, z.range.split('-')); todo = [('part', dict(start=s, end=e))]
    else:
        ids = [int(x) for x in z.pick.split(',')] if z.pick else range(1, min(z.n, len(C)) + 1)
        todo = [(f'clip-{i}', C[i - 1]) for i in ids]
    for name, c in todo:
        print(f"\n{name}: {clock(c['start'])} to {clock(c['end'])}")
        print(export(z.video, c, W, out, z.style, z.lang, z.music, name, not z.hindi_letters))
