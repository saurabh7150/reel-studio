#!/usr/bin/env python3
"""Turn a how-to video into a skill that Claude (or a person, or another agent) can follow.

  yt2skill.py draft SOURCE -o out     SOURCE: a YouTube link, .srt, .vtt, .txt, .json word times, or a video/audio file
  yt2skill.py build out               write every file from out/skill.json, then score it
  yt2skill.py score out               score only
  yt2skill.py install out [DIR]       copy the finished skill to DIR (default .claude/skills)

draft writes transcript.md and a first skill.json made by rules. It is rough on purpose. Claude then reads
transcript.md, rewrites skill.json properly (see .claude/skills/video-to-skill) and runs build.
"""

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from core import report  # noqa: E402
from core.report import Stop  # noqa: E402

VERBS = set(
    '''open click go select choose pick create make build write add paste copy upload download install run set type
enter press start stop save export import connect sign log search find check test review send share publish record cut
trim drag drop change edit remove delete turn enable disable use take put get ask tell give define name list plan read
watch call schedule measure compare repeat scroll hit grab keep leave wait draw design film shoot post reply
tap swipe tick fill unzip rename convert resize attach sort print order book buy pay mix pour boil cook clean wash fold'''.split()
)
HINDI_VERBS = set(
    '''karo kariye kijiye karna banao banaiye likho likhiye kholo kholiye dabao dabaiye daalo daaliye chuno
chuniye jao jaiye lagao lagaiye bhejo bhejiye dekho dekhiye rakho rakhiye hatao hataiye jodo jodiye nikalo nikaliye'''.split()
)
LEAD = re.compile(
    r"^(so|and|then|now|okay|ok|alright|next|first|second|third|finally|after that|basically|just|also|you (want to|need to|have to|can|should|will|must|could)|"
    r"we (want to|need to|have to|can|should|will|are going to)|you.re going to|we.re going to|i.m going to|let.s|go ahead and|please|"
    r"phir|ab|toh|sabse pehle|uske baad|aapko|pehle)[\s,]+",
    re.I,
)
WARN = re.compile(
    r"\b(don.t|do not|never|avoid|careful|make sure|mistake|important|remember|warning|mat|dhyan|galti|zaroor)\b",
    re.I,
)
MONEY = re.compile(
    r"\b(pay|payment|buy|purchase|subscribe|billing|card|invoice|refund|transfer|ad spend|budget|checkout|upi|bank)\b",
    re.I,
)
OUTWARD = re.compile(
    r"\b(send|publish|post|email|message|dm|call|submit|deploy|go live|reply|launch|share)\b", re.I
)
DESTROY = re.compile(r"\b(delete|remove|wipe|erase|overwrite|cancel|drop|uninstall|reset)\b", re.I)
SECRET = re.compile(r"\b(password|api key|secret|token|otp|login|log in|sign in|credential)\b", re.I)
AUTO = re.compile(
    r"\b(run|install|download|export|import|convert|rename|resize|schedule|script|command|upload|copy|sync|backup)\b",
    re.I,
)
JUDGE = re.compile(
    r"\b(film|shoot|record|decide|choose|approve|pick|meet|sign|interview|taste|call|visit|negotiate|cable|plug|pour|cook|bake|wash|drill|paint|sew)\b",
    re.I,
)
VAGUE = re.compile(
    r"\b(something|stuff|things?|somehow|etc|whatever|kind of|sort of|maybe|properly|nicely|some)\b", re.I
)


# ---------- transcript ----------
def times(t):
    return sum(float(v) * 60**i for i, v in enumerate(reversed(t.replace(',', '.').split(':'))))


# YouTube copies the time a second time in words: "1 minute, 5 seconds"
SPOKEN_TIME = re.compile(r'^\d+ (?:hours?|minutes?|seconds?)(?:, \d+ (?:minutes?|seconds?))*\s*')


def from_subs(text):
    out = []
    for a, b, body in re.findall(
        r'(\d[\d:.,]+)\s*-->\s*(\d[\d:.,]+)[^\n]*\n(.*?)(?=\n\s*\n|\Z)', text.replace('\r', ''), re.S
    ):
        for line in body.split('\n'):
            line = re.sub(r'<[^>]+>', '', line).strip()
            if line and (not out or out[-1][1] != line):  # automatic captions repeat every line
                out.append((times(a), line))
    return out


def from_youtube(url):
    vid = re.search(r'(?:v=|youtu\.be/|shorts/|embed/|live/)([\w-]{11})', url)
    if not vid:
        raise Stop(
            'That does not look like a link to one YouTube video',
            next='copy the link from the Share button, such as https://youtu.be/XXXXXXXXXXX',
        )
    try:
        from youtube_transcript_api import YouTubeTranscriptApi

        there = YouTubeTranscriptApi().list(vid.group(1))
        try:
            captions = there.find_transcript(['en', 'hi', 'en-IN', 'en-GB', 'en-US'])
        except Exception:  # another language is better than nothing
            captions = next(iter(there))
        return [(s.start, s.text.replace('\n', ' ')) for s in captions.fetch()]
    except ImportError:
        raise Stop(
            'The part that reads YouTube captions is not installed on this computer',
            next='python studio.py setup',
        )
    except Exception as e:
        kind = type(e).__name__
    why = {
        'TranscriptsDisabled': 'this video has no captions',
        'NoTranscriptFound': 'this video has no captions',
        'StopIteration': 'this video has no captions',
        'VideoUnavailable': 'this video is private, removed or does not exist',
        'InvalidVideoId': 'this video does not exist',
        'AgeRestricted': 'this video has an age limit',
        'RequestBlocked': 'YouTube is refusing automatic requests from this internet connection',
        'IpBlocked': 'YouTube is refusing automatic requests from this internet connection',
        'ProxyError': 'the network here does not allow YouTube',
        'SSLError': 'the network here does not allow YouTube',
        'ConnectionError': 'YouTube could not be reached; is the internet on?',
        'ConnectTimeout': 'YouTube did not answer; is the internet on?',
    }.get(kind, f'YouTube gave an unexpected answer ({kind})')
    raise Stop(
        f'Could not read the captions: {why}',
        next='open the video on YouTube, press "...more", then "Show transcript", copy all of it into a file such as '
        'talk.txt, and use: python studio.py skill draft talk.txt. An .srt file or the video itself works too',
    )


def read(source):
    p = Path(source)
    if re.match(r'https?://', source):
        return from_youtube(source)
    if not p.exists():
        raise Stop(f'No such file: {source}')
    ext = p.suffix.lower()
    if ext in ('.srt', '.vtt'):
        return from_subs(p.read_text(encoding='utf-8-sig'))
    if ext in ('.txt', '.md'):
        lines, out, t = p.read_text(encoding='utf-8-sig').splitlines(), [], None
        for ln in lines:  # a pasted YouTube transcript has "1:05" on its own line or in front
            m = re.match(r'^\s*\(?(\d{1,2}(?::\d{2}){1,2})\)?\s*(.*)$', ln)
            ours = re.match(r'^\[([\d.]+)-[\d.]+\]\s*(.*)$', ln)  # transcript.txt from the clips tool
            if m:
                t, ln = times(m.group(1)), SPOKEN_TIME.sub('', m.group(2))
            elif ours:
                t, ln = float(ours.group(1)), ours.group(2)
            if ln.strip():
                out.append((t, ln.strip()))
        return out
    sys.path.insert(0, str(HERE.parent / 'editor'))
    from common import load_words, transcribe

    words = load_words(p) if ext == '.json' else transcribe(p)['words']
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        if re.search(r'[.!?।]$', w['w']) or i == len(words) - 1 or words[i + 1]['s'] - w['e'] > 0.8:
            out.append((cur[0]['s'], ' '.join(x['w'] for x in cur)))
            cur = []
    return out


CUE = set(
    'first firstly second secondly third next now then finally lastly step thanks thank pehle phir ab'.split()
)
OPEN_END = set(
    'a an the and or but to of in on at for with from into your my our their this that you i we he she it they is are '
    'can will should must do not do go aur ki ka ke ko se mein par'.split()
)


def without_stops(parts):
    """Automatic captions have no full stops and break anywhere: start a new piece where a new step seems to begin."""
    words = [(t, w, k == 0) for t, line in parts for k, w in enumerate(line.split())]
    out, start = [], 0
    for i in range(1, len(words) + 1):
        long = i - start
        if i < len(words):
            word, before = [re.sub(r'[^\w\']', '', w[1].lower()) for w in (words[i], words[i - 1])]
            warns = (
                word in ('never', "don't") or word == 'do' and words[min(i + 1, len(words) - 1)][1] == 'not'
            )
            new_line = words[i][2] and (word in VERBS or long > 25)
            if long < 4 or before in OPEN_END or not (word in CUE or warns or new_line or long > 40):
                continue
        out.append((words[start][0], ' '.join(w for _, w, _ in words[start:i])))
        start = i
    return out


def to_sentences(parts):
    """join caption lines, then split into sentences that keep a time"""
    text, marks = '', []
    for t, s in parts:
        marks.append((len(text), t))
        text += s + ' '
    out, pos = [], 0
    pieces = re.split(r'(?<=[.!?।])\s+', text)
    if len(pieces) < len(text.split()) / 30 or len(pieces) == 1:
        return without_stops(parts)
    for s in pieces:
        t = next((m for a, m in reversed(marks) if a <= pos), None)
        if s.strip():
            out.append((t, s.strip()))
        pos += len(s) + 1
    return out


def clock(t):
    return '' if t is None else f'{int(t // 60)}:{int(t % 60):02}'


# ---------- first draft by rules ----------
def who(text):
    if JUDGE.search(text):
        return 'human'
    return 'automation' if AUTO.search(text) else 'ai'


def flags(text):
    f = []
    if MONEY.search(text):
        f.append('money')
    if OUTWARD.search(text):
        f.append('goes outside')
    if DESTROY.search(text):
        f.append('cannot be undone')
    if SECRET.search(text):
        f.append('login or key')
    return f


def draft(source, out):
    S = to_sentences(read(source))
    if not S:
        raise Stop('No words found in that file, so there is nothing to make a skill from')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'transcript.md').write_text(
        '# Transcript\n\nSource: '
        + source
        + '\n\n'
        + '\n\n'.join((f'**{clock(t)}** ' if t is not None else '') + s for t, s in S)
        + '\n',
        encoding='utf-8',
    )
    steps, warn = [], []
    for t, s in S:
        core = s
        for _ in range(4):
            core = LEAD.sub('', core)
        first = re.sub(r'\W', '', core.split()[0].lower()) if core.split() else ''
        tail = {re.sub(r'\W', '', w.lower()) for w in s.split()[-3:]}
        if (first in VERBS or tail & HINDI_VERBS) and 3 <= len(core.split()) <= 45:
            steps.append(
                dict(
                    do=core[0].upper() + core[1:], who=who(core), done_when='', at=clock(t), flags=flags(core)
                )
            )
        elif WARN.search(s) and len(s.split()) < 40:
            warn.append(s)
    about = re.search(r'\bhow to (.+)', ' '.join(s for _, s in S[:4]), re.I)  # "...show you how to X"
    title = ' '.join(re.sub(r'[^\w\s]', '', about.group(1) if about else S[0][1]).split()[:7]) or 'New skill'
    while title.split()[-1].lower() in OPEN_END and ' ' in title:
        title = title.rsplit(' ', 1)[0]
    title = title[0].upper() + title[1:]
    data = dict(
        name=re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:50] or 'new-skill',
        title=title,
        use_when='',
        goal='',
        source=source if '://' in source else Path(source).name,
        inputs=[],
        tools=[],
        steps=steps,
        rules=warn[:12],
        check=[],
        not_covered=[],
        drafted_by='rules',
    )
    (out / 'skill.json').write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    report.done(
        files=dict(transcript=out / 'transcript.md', draft=out / 'skill.json'),
        sentences=len(S),
        steps=len(steps),
        rules=len(warn),
        next=f'read transcript.md, rewrite skill.json from it, then: python studio.py skill build "{out}"',
    )


# ---------- finished files ----------
WHO = dict(ai='AI', automation='Automation', human='Human')


def load(out):
    file = out / 'skill.json'
    if not file.exists():
        raise Stop(
            f'There is no skill.json in {out}', next='python studio.py skill draft SOURCE -o ' + str(out)
        )
    try:
        data = json.loads(file.read_text(encoding='utf-8'))
    except ValueError as e:
        raise Stop(f'skill.json is not valid JSON: {e}')
    missing = [k for k in ('name', 'title', 'steps') if not data.get(k)]
    if missing:
        raise Stop(f'skill.json has no {" and no ".join(missing)}', next='fill it in from transcript.md')
    bad = [i for i, s in enumerate(data['steps'], 1) if not isinstance(s, dict) or not s.get('do')]
    if bad:
        raise Stop(f'Steps {bad} in skill.json have no "do" text')
    return data


def approvals(s):
    return [f for f in s.get('flags', []) if f in ('money', 'goes outside', 'cannot be undone')]


def bullets(items):
    return '\n'.join(f'- {x}' for x in items)


def build(out):
    d = load(out)
    d['name'] = re.sub(r'[^a-z0-9]+', '-', d['name'].lower()).strip('-')[:64]
    for s in d['steps']:  # a missed risk is worse than an extra stop
        s['flags'] = sorted(set(s.get('flags', [])) | set(flags(s['do'])))
        s.setdefault('who', who(s['do']))
    (out / 'skill.json').write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    one = lambda x: ' '.join(str(x).split())
    credit = f"Learned from: {d['source']}" if d.get('source') else ''

    def step_md(i, s):
        t = f"{i}. **[{WHO.get(s['who'], s['who'])}]** {one(s['do'])}"
        if approvals(s):
            t += f"\n   - STOP: ask the person first ({', '.join(approvals(s))})."
        if 'login or key' in s['flags']:
            t += '\n   - Uses a login or key: the person signs in. Never write the secret into a file.'
        if s.get('done_when'):
            t += f"\n   - Done when: {one(s['done_when'])}"
        return t

    steps = '\n'.join(step_md(i, s) for i, s in enumerate(d['steps'], 1))
    part = lambda h, items: f'\n## {h}\n\n{bullets(items)}\n' if items else ''
    description = (
        one(
            f"{(d.get('goal') or d['title']).rstrip(' .')}. Use when {d.get('use_when') or 'asked for: ' + d['title']}"
        )[:1000]
        .replace('<', '')
        .replace('>', '')
    )
    F = {}
    F['SKILL.md'] = (
        f"---\nname: {d['name']}\ndescription: {json.dumps(description, ensure_ascii=False)}\n---\n\n# {d['title']}\n\n{d.get('goal', '')}\n"
        + part('What you need first', d.get('inputs'))
        + part('Tools', d.get('tools'))
        + f'\n## Steps\n\n{steps}\n'
        + part('Rules', d.get('rules'))
        + part('Check before you say it is done', d.get('check'))
        + part('Not covered', d.get('not_covered'))
        + f'\n{credit}\n'
    )
    rows = '\n'.join(
        f"| {i} | {one(s['do']).replace('|', '/')} | {WHO.get(s['who'], s['who'])} | {one(s.get('done_when') or '-').replace('|', '/')} | {'Yes: ' + ', '.join(approvals(s)) if approvals(s) else 'No'} | {s.get('at', '')} |"
        for i, s in enumerate(d['steps'], 1)
    )
    F['SOP.md'] = (
        f"# {d['title']}: standard procedure\n\n**Goal:** {d.get('goal') or '-'}\n\n**Use when:** {d.get('use_when') or '-'}\n"
        + part('Before you start', d.get('inputs'))
        + f'\n## Steps\n\n| # | Do this | Who | Done when | Needs a yes first | In the video |\n|---|---|---|---|---|---|\n{rows}\n'
        + part('Rules', d.get('rules'))
        + part('Final check', d.get('check'))
        + f'\n{credit}\n'
    )
    F['prompt.txt'] = (
        f"You are helping me with this job: {d['title']}.\nGoal: {d.get('goal', '')}\n\nFirst ask me for anything missing from this list:\n{bullets(d.get('inputs', [])) or '- nothing'}\n\n"
        f"Then follow these steps in order. Steps marked [Human] are mine: tell me what to do and wait.\n{steps.replace('**', '')}\n\nRules:\n{bullets(d.get('rules', [])) or '- none'}\n\nBefore you say it is done, check:\n{bullets(d.get('check', [])) or '- every step above is finished'}\n"
    )
    F['agent.json'] = json.dumps(
        dict(
            name=d['name'],
            title=d['title'],
            goal=d.get('goal', ''),
            use_when=d.get('use_when', ''),
            inputs=d.get('inputs', []),
            tools=d.get('tools', []),
            steps=[
                dict(
                    id=i,
                    action=one(s['do']),
                    actor=s['who'],
                    done_when=s.get('done_when', ''),
                    approval_required=bool(approvals(s)),
                    risk=s['flags'],
                )
                for i, s in enumerate(d['steps'], 1)
            ],
            rules=d.get('rules', []),
            checks=d.get('check', []),
            source=d.get('source', ''),
        ),
        ensure_ascii=False,
        indent=2,
    )
    for n, t in F.items():
        (out / n).write_text(re.sub(r'\n{3,}', '\n\n', t), encoding='utf-8')
    return score(out, F)


# ---------- score ----------
def score(out, made=()):
    d = load(out)
    S = d['steps']
    n = max(1, len(S))
    fix = []

    def need(ok, pts, msg):
        if not ok:
            fix.append(msg)
        return pts if ok else 0

    first = lambda s: re.sub(r'\W', '', (s['do'].split() or [''])[0].lower())
    long = [i for i, s in enumerate(S, 1) if len(s['do'].split()) > 32]
    clear = (
        need(d.get('goal'), 20, 'Write the goal in one sentence.')
        + need(
            len((d.get('use_when') or '').split()) >= 6,
            20,
            'Say when to use it (use_when), in the words a person would type.',
        )
        + need(
            3 <= len(S) <= 15,
            25,
            f'{len(S)} steps. Aim for 3 to 15: merge small ones, drop talk that is not a step.',
        )
        + need(not long, 20, f'Shorten steps {long}.')
        + need(
            d.get('drafted_by') != 'rules',
            15,
            'This is still the rough draft made by rules. Rewrite it from the transcript, then remove "drafted_by".',
        )
    )
    vague = [i for i, s in enumerate(S, 1) if VAGUE.search(s['do'])]
    exact = [
        s
        for s in S
        if re.search(r'\d|["“`/]|[A-Z][a-z]+ [A-Z]|\.\w{2,4}\b', s['do'][1:]) or len(s['do'].split()) >= 9
    ]
    specific = (
        round(45 * len(exact) / n)
        + need(not vague, 25, f'Vague words in steps {vague}: say exactly what.')
        + need(d.get('inputs'), 15, 'List what is needed before starting (inputs).')
        + need(d.get('tools'), 15, 'Name the tools or apps used.')
    )
    if len(exact) < n * 0.7:
        fix.append('Add exact names, numbers or settings to more steps.')
    missed = [i for i, s in enumerate(S, 1) if set(flags(s['do'])) - set(s.get('flags', []))]
    raw = json.dumps(d)
    leak = re.search(r'(sk-[A-Za-z0-9_-]{16,}|AIza[\w-]{20,}|ghp_\w{20,}|AKIA[A-Z0-9]{12,})', raw)
    safe = (
        need(not leak, 40, 'A real key seems to be inside the file. Take it out now.')
        + need(
            not missed,
            25,
            f'Steps {missed} spend money, send, delete or sign in, but are not flagged (build adds the flags).',
        )
        + need(d.get('rules'), 20, 'Add at least one rule: what must never happen.')
        + need(d.get('not_covered'), 15, 'Say what the video does not cover (not_covered).')
    )
    done = [s for s in S if len((s.get('done_when') or '').split()) >= 3]
    test = round(60 * len(done) / n) + need(
        len(d.get('check') or []) >= 2, 40, 'Add two or more final checks someone can answer yes or no.'
    )
    if len(done) < n:
        fix.append(f'{n - len(done)} steps have no "done_when".')
    R = dict(clarity=clear, specificity=specific, safety=safe, testability=test)
    total = round(sum(R.values()) / 4)
    (out / 'quality.json').write_text(json.dumps(dict(total=total, **R, fix=fix), indent=1))
    print(f'Quality {total}/100: ' + ', '.join(f'{k} {v}' for k, v in R.items()))
    for f in fix:
        print('  FIX', f)
    report.done(
        files={n: out / n for n in made},
        quality=total,
        parts=R,
        fix=fix,
        next=(
            f'python studio.py skill install "{out}"'
            if total >= 80 and not fix
            else f'fix these in skill.json, then: python studio.py skill build "{out}"'
        ),
    )


def install(src, dest):
    d = load(src)
    dst = dest / re.sub(r'[^a-z0-9]+', '-', d['name'].lower()).strip('-')
    dst.mkdir(parents=True, exist_ok=True)
    for f in ('SKILL.md', 'SOP.md'):
        if not (src / f).exists():
            raise Stop(f'{f} is not there yet', next=f'python studio.py skill build "{src}"')
        shutil.copy(src / f, dst / f)
    if d.get('drafted_by') == 'rules':
        report.warn(
            'this is still the rough draft made by rules; rewrite skill.json before anyone relies on it'
        )
    if dest.resolve() == HERE.parent / '.claude/skills':
        from core import skills

        skills.sync()
    report.done(files=dict(skill=dst / 'SKILL.md'))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('cmd', choices=['draft', 'build', 'score', 'install'])
    a.add_argument('source')
    a.add_argument('dest', nargs='?', default='.claude/skills')
    a.add_argument('-o', '--out', default='skill-out')
    z = a.parse_args()
    if z.cmd == 'draft':
        draft(z.source, Path(z.out))
    elif z.cmd == 'build':
        build(Path(z.source))
    elif z.cmd == 'score':
        score(Path(z.source))
    else:
        install(Path(z.source), Path(z.dest))
    return 0


if __name__ == '__main__':
    report.run(main)
