"""Checks a plan before anything is drawn, and says how to fix each problem.

  check(plan_file)  ->  list of problems, each {level, code, where, problem, fix}
     level "error"   the film would be wrong or fail; rendering stops
     level "warning" worth a look; rendering goes on

A plan (plan.json) is one object:
  work       folder made by `prep`, left out when there is no filmed clip
  words      words.json: [{"w": "word", "s": 0.4, "e": 0.7}], times in seconds
  duration   length in seconds
  audio      sound file; left out keeps the sound of the clip
  script     script.txt; every number on screen must be in it
  confirmed  numbers a person has checked by ear when there is no script, such as ["10 lakh"]
  effects    [{"fx": name, "start": seconds, "end": seconds, "opts": {...}, "images": folder}]
"""

import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [p for p in (str(ROOT), str(ROOT / 'editor')) if p not in sys.path]
from hinglish import romanise  # noqa: E402

from core.amounts import find  # noqa: E402
from core.lock import unknown_numbers  # noqa: E402

TOP = {
    'work': 'folder made by prep',
    'words': 'file or list of timed words',
    'duration': 'seconds',
    'audio': 'sound file',
    'fps': 'frames a second',
    'effects': 'what happens on screen',
    'voice': 'voice recording, for a reel with no clip',
    'script': 'script file; numbers on screen must be in it',
    'confirmed': 'numbers checked by a person',
    'assumed': 'numbers shown as an example, which nobody says; the word "example" must stand beside them',
    'style': 'look used by the planner',
    'sfx_level': 'loudness of the sound effects, 0 to 1',
    'music': 'music file',
    'music_level': 'loudness of the music, 0 to 1',
    'beats': 'times of the music beats',
    'scenes': 'scene list of a reel with no presenter',
    'people': 'your own paper characters, see docs/characters.md',
    'film': 'true: paper scenes are built and lit in Blender (the look film-paper)',
    'note': 'anything you want to remember',
}
PART = {
    'fx': 'effect name',
    'start': 'seconds',
    'end': 'seconds',
    'opts': 'options of the effect',
    'images': 'picture or folder',
    'on': 'spoken words that start it, instead of start',
    'for': 'seconds it stays, with "on"',
    'time': 'which time the words are said, with "on"',
    'words': 'own timed words',
    'said': 'what is said there, for reading only',
    'sfx': 'sound effect name, or "" for none',
    'seed': 'number that changes the random details',
    'hold': 'true keeps it from fading out at the end',
    'ready': 'seconds it is already along when it appears; 1.2 skips its entrance',
    'note': 'anything you want to remember',
}
# words that tell a viewer that a number is only an example
EXAMPLE = re.compile(
    r'\b(example|indicative|illustration|illustrative|assume[ds]?|assuming|suppose|maan\s?lo|udaharan|e\.g\.)|उदाहरण|मान लो',
    re.I,
)
COLOUR = re.compile(r'^(#[0-9a-f]{3,8}|(rgb|hsl)a?\([^)]*\)|[a-z]+)$', re.I)


def effects():
    """Every effect by name, from fx/effects.json."""
    data = json.loads((ROOT / 'fx/effects.json').read_text(encoding='utf-8'))
    return {e['id']: e for e in data}


def nearest(word, options, many=3):
    """Names that look like this one, for "did you mean"."""
    word = str(word).lower()
    hits = difflib.get_close_matches(word, list(options), many, 0.6)
    parts = [o for o in options if word and (word in o or set(word.split('-')) & set(o.split('-')))]
    return list(dict.fromkeys(hits + parts))[:many]


def _mean(word, options):
    near = nearest(word, options)
    return f"did you mean {' or '.join(repr(n) for n in near)}?" if near else ''


def shown_text(entry, known):
    """The words this effect puts on screen: {option: text}."""
    opts = entry.get('opts') or {}
    if entry.get('fx') == 'open-place' and opts.get('items'):  # people and things are no words
        words = '|'.join(s.split('::')[0] for s in str(opts['items']).split('|'))
        opts = {**opts, 'items': words}
    return {
        k: str(opts.get(k, o['default']))
        for k, o in known['options'].items()
        if o.get('shown') and str(opts.get(k, o['default'])).strip()
    }


def doubts(notes, confirmed=()):
    """Places where voice and script give different numbers (from core/lock.py) and nobody has listened yet."""
    sure = {n.key for text in confirmed or [] for n in find(text)}
    out = []
    for n in notes:
        heard, script = ({x.key for x in find(n[k])} for k in ('heard', 'script'))
        # the film shows the script's number, so that is the one a person must have confirmed
        open_ones = (script - heard) or (heard - script) or script
        if n['kind'] == 'number' and not (open_ones and open_ones <= sure):
            out.append(n)
    return out


class Checker:
    def __init__(self, plan, folder):
        self.plan = plan
        self.folder = Path(folder)
        self.known = effects()
        self.problems = []

    def add(self, level, code, where, problem, fix=''):
        self.problems.append(dict(level=level, code=code, where=where, problem=problem, fix=fix))

    def path(self, value):
        return (self.folder / value).resolve()

    # ---- the whole plan -------------------------------------------------------------------------------------------
    def run(self):
        plan = self.plan
        if not isinstance(plan, dict):
            self.add('error', 'shape', 'plan', 'the plan must be one JSON object', 'see docs/plan-format.md')
            return self.problems
        for key in plan:
            if key not in TOP:
                self.add('error', 'unknown-key', 'plan', f'no setting "{key}"', _mean(key, TOP))
        for key in ('work', 'words', 'audio', 'script', 'music', 'voice'):
            value = plan.get(key)
            if isinstance(value, str) and not self.path(value).exists():
                fix = {
                    'work': 'run: python fx/prep.py CLIP WORK',
                    'audio': 'leave "audio" out to keep the sound of the clip',
                }.get(key, 'paths are relative to the plan file')
                if key == 'audio' and value == 'mix.wav':  # made just before drawing
                    continue
                self.add('error', 'missing-file', key, f'"{value}" does not exist', fix)
        self.total = self.length()
        entries = plan.get('effects')
        if not isinstance(entries, list) or not entries:
            self.add(
                'error', 'no-effects', 'effects', 'the plan has no effects', 'add at least a caption style'
            )
            return self.problems
        self.words = self.timed_words()
        good = [(i, e) for i, e in enumerate(entries) if self.entry(i, e)]
        self.together(good)
        self.people(good)
        self.numbers(good)
        return self.problems

    def length(self):
        d = self.plan.get('duration')
        if d is not None and (not isinstance(d, (int, float)) or isinstance(d, bool) or d <= 0):
            self.add(
                'error',
                'duration',
                'duration',
                f'{d!r} is not a length in seconds',
                'use a number, such as 12.5',
            )
            d = None
        work = self.plan.get('work')
        clip = self.path(work) / 'clip.json' if isinstance(work, str) else None
        if clip and clip.parent.exists():
            if not clip.exists():
                self.add(
                    'error',
                    'work',
                    'work',
                    'the folder has no clip.json',
                    'run: python fx/prep.py CLIP WORK',
                )
                return d
            info = json.loads(clip.read_text(encoding='utf-8'))
            seconds = info['n'] / info['fps']
            if d and d > seconds + 0.05:
                self.add(
                    'warning',
                    'duration',
                    'duration',
                    f'{d} s is longer than the clip ({seconds:.2f} s); its last frame will freeze',
                )
            return d or seconds
        return d

    def timed_words(self):
        words = self.plan.get('words') or []
        if isinstance(words, str):
            f = self.path(words)
            if not f.exists():
                return []
            try:
                words = json.loads(f.read_text(encoding='utf-8'))
            except ValueError as e:
                self.add('error', 'json', 'words', f'{f.name} is not valid JSON: {e}')
                return []
        last = 0
        for i, w in enumerate(words):
            if not isinstance(w, dict) or not {'w', 's', 'e'} <= w.keys():
                self.add(
                    'error',
                    'words',
                    f'words[{i}]',
                    'each word needs "w", "s" and "e"',
                    '{"w": "hello", "s": 0.4, "e": 0.7}',
                )
                return []
            if w['e'] < w['s'] or w['s'] < last - 0.35:
                self.add(
                    'warning', 'words', f"word \"{w['w']}\"", f"its time {w['s']} to {w['e']} is out of order"
                )
            last = w['s']
        return words

    # ---- one effect -----------------------------------------------------------------------------------------------
    def entry(self, i, e):
        where = f'effects[{i}]'
        if not isinstance(e, dict) or 'fx' not in e:
            self.add('error', 'shape', where, 'needs "fx", "start" and "end"')
            return False
        where += f" {e['fx']}"
        for key in e:
            if key not in PART:
                near = _mean(key, PART) or (
                    'put it inside "opts"'
                    if e['fx'] in self.known and key in self.known[e['fx']]['options']
                    else ''
                )
                self.add('error', 'unknown-key', where, f'no setting "{key}"', near)
        known = self.known.get(e['fx'])
        if not known:
            fix = _mean(e['fx'], self.known) or 'search: python studio.py effects WORD'
            self.add('error', 'unknown-effect', where, f"no effect called \"{e['fx']}\"", fix)
            return False
        start, end = e.get('start', 0), e.get('end', self.total or 0)
        if any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in (start, end)):
            self.add('error', 'time', where, 'start and end must be numbers of seconds')
            return False
        where += f' at {start:.1f} s'
        if end <= start:
            self.add('error', 'time', where, f'ends at {end}, before it starts at {start}')
            return False
        if self.total and start >= self.total - 0.05:
            self.add(
                'error',
                'time',
                where,
                f'starts after the film ends ({self.total:.2f} s)',
                'move or delete it',
            )
        elif self.total and end > self.total + 0.1:
            self.add('warning', 'time', where, f'runs to {end} s but the film ends at {self.total:.2f} s')
        if known['needs_footage'] and not self.plan.get('work') and not e.get('images'):
            self.add(
                'error',
                'needs-footage',
                where,
                'is empty without a filmed clip',
                'choose an effect that needs no footage',
            )
        if e.get('images') and not self.path(e['images']).exists():
            self.add(
                'error',
                'missing-file',
                where,
                f"\"{e['images']}\" does not exist",
                'paths are relative to the plan file',
            )
        self.options(where, e, known)
        self.reading(where, e, known, end - start)
        return True

    def options(self, where, e, known):
        opts = e.get('opts') or {}
        if not isinstance(opts, dict):
            self.add('error', 'options', where, '"opts" must be an object')
            return
        for key, value in opts.items():
            o = known['options'].get(key)
            if not o:
                names = ', '.join(known['options']) or 'none'
                self.add(
                    'error',
                    'unknown-option',
                    where,
                    f'no option "{key}"',
                    _mean(key, known['options']) or f'it has: {names}',
                )
                continue
            text = str(value).strip()
            if text == '' and (o['kind'] != 'color' or o['default'] == ''):
                continue
            if o['kind'] == 'color' and not COLOUR.match(text):
                self.add(
                    'error', 'option-value', where, f'"{key}" is {value!r}', 'use a colour such as #ff5a3c'
                )
            elif o['kind'] == 'colors' and not all(COLOUR.match(c.strip()) for c in text.split('|')):
                self.add('error', 'option-value', where, f'"{key}" is {value!r}', 'use colours split by |')
            elif o['kind'] == 'choice' and text not in o['choices']:
                self.add(
                    'error',
                    'option-value',
                    where,
                    f'"{key}" is {value!r}',
                    'choose: ' + ', '.join(o['choices']),
                )
            elif o['kind'] == 'number':
                try:
                    n = float(text)
                except ValueError:
                    self.add(
                        'error',
                        'option-value',
                        where,
                        f'"{key}" is {value!r}',
                        f"use a number from {o['min']} to {o['max']}",
                    )
                    continue
                if not o['min'] <= n <= o['max']:
                    self.add(
                        'error',
                        'option-value',
                        where,
                        f'"{key}" is {value}',
                        f"use a number from {o['min']} to {o['max']}",
                    )
        for key, o in known['options'].items():
            if o.get('shown') and key not in opts and o['default'].strip():
                self.add(
                    'error',
                    'sample-text',
                    where,
                    f"\"{key}\" still shows the sample \"{o['default'][:40]}\"",
                    f'write your own, or "{key}": "" to hide it',
                )

    def reading(self, where, e, known, seconds):
        """Is there time to read it? About 0.25 s to notice and 0.22 s a word."""
        if known['kind'] in ('caption', 'camera', 'backdrop'):
            return
        words = sum(len(re.split(r'[\s|:]+', t.strip())) for t in shown_text(e, known).values())
        need = 0.25 + 0.22 * words
        if words > 2 and seconds < need:
            self.add(
                'warning',
                'too-fast',
                where,
                f'{words} words in {seconds:.1f} s',
                f'give it {need:.1f} s or use fewer words',
            )

    # ---- effects against each other -------------------------------------------------------------------------------
    def together(self, good):
        def of(kind):
            return [(i, e) for i, e in good if self.known[e['fx']]['kind'] == kind]

        def span(e):
            return e.get('start', 0), e.get('end', self.total or 0)

        def meet(a, b):
            (s1, e1), (s2, e2) = span(a), span(b)
            return min(e1, e2) - max(s1, s2)

        for kind, name in (('graphic', 'effects'), ('caption', 'caption styles')):
            entries = sorted(of(kind), key=lambda x: span(x[1])[0])
            for (i, a), (j, b) in zip(entries, entries[1:]):
                if meet(a, b) > 0.25 and not self.plan.get('scenes'):
                    at = max(span(a)[0], span(b)[0])
                    self.add(
                        'warning',
                        'overlap',
                        f"effects[{i}] {a['fx']} and effects[{j}] {b['fx']}",
                        f'two {name} at once from {at:.1f} s for {meet(a, b):.1f} s',
                        'end the first one sooner',
                    )

    def voice_doubts(self):
        """Numbers that sounded different from the script when the voice was heard, from script-check.json."""
        f = self.folder / 'script-check.json'
        if not self.plan.get('script') or not f.exists():
            return []
        try:
            return doubts(json.loads(f.read_text(encoding='utf-8')), self.plan.get('confirmed'))
        except (ValueError, KeyError, TypeError):
            self.add('error', 'json', f.name, 'is damaged', 'make the plan again')
            return []

    # ---- numbers --------------------------------------------------------------------------------------------------
    def people(self, good):
        """Every paper person must exist, and your own characters must be complete."""
        from core.people import LIKE, problems_in, strangers

        own = self.plan.get('people') or {}
        for p in problems_in(own):
            self.add('error', 'people', p['where'], p['problem'], p['fix'])
        for i, e in good:
            opts = e.get('opts') or {}
            casts = [opts.get('cast')] + ([opts.get('items')] if e['fx'] == 'open-talk' else [])
            if e['fx'] == 'open-place':  # words::who/pose/mood::thing
                parts = [q for s in str(opts.get('items')).split('|') for q in s.split('::')[1:] if '/' in q]
                casts.append('|'.join(q.split('/')[0] for q in parts))
            for name in dict.fromkeys(n for c in casts if c for n in strangers(c, own)):
                fix = _mean(name, [*LIKE, *own]) or 'there are: ' + ', '.join([*LIKE, *own])
                self.add(
                    'error', 'people', f"effects[{i}] {e['fx']}", f'no paper person called "{name}"', fix
                )

    def numbers(self, good):
        """Every number a viewer sees must be in the script, or be confirmed by a person."""
        script = self.plan.get('script')
        source = ''
        if script and self.path(script).exists():
            source = self.path(script).read_text(encoding='utf-8-sig')
        source += ' ; ' + ' ; '.join(map(str, self.plan.get('confirmed') or []))
        how = (
            'fix the text, or the script if the script is wrong'
            if script
            else 'listen to it, then: python studio.py confirm PROJECT "THE NUMBER", or give the script with --script'
        )
        for n in self.voice_doubts():
            self.add(
                'error',
                'number',
                n['where'],
                n['problem'],
                'listen to it. If the voice is right, fix the script and make the plan again; if the script is right: '
                f'python studio.py confirm PROJECT "{n["script"] or n["heard"]}"',
            )
        seen = set()
        assumed = ' ; '.join(map(str, self.plan.get('assumed') or []))

        def look(where, text):
            for n in unknown_numbers(text, source):
                if assumed and not unknown_numbers(n['number'], assumed):
                    if not EXAMPLE.search(text):
                        self.add('error', 'number', where, f"\"{n['number']}\" is an assumption, but the picture does not say so", 'add a word such as "Example" or "indicative" to the same text')  # fmt: skip
                    continue
                key = (n['number'].lower(), where.split(' ')[0] == 'caption')
                if key in seen:
                    continue
                seen.add(key)
                near = f", the script says \"{n['near']}\"" if n['near'] and script else ''
                level = 'error'
                what = (
                    'is not in the script'
                    if script
                    else 'was only heard by the computer, and nobody has confirmed it'
                )
                self.add(level, 'number', where, f"the number \"{n['number']}\" {what}{near}", how)

        for i, e in good:
            known = self.known[e['fx']]
            if known['kind'] == 'caption':
                continue
            for key, text in shown_text(e, known).items():
                if re.search(r'[0-9०-९]', text) or find(text):
                    look(f"effects[{i}] {e['fx']} at {e.get('start', 0):.1f} s", text.replace('|', ' '))
        # captions show the spoken words themselves
        caption = [e for _, e in good if self.known[e['fx']]['kind'] == 'caption']
        if caption and self.words:
            text = ' '.join(romanise(w['w']) for w in self.words)
            first = {n.text: n.start for n in find(text)}
            for n in unknown_numbers(text, source):
                at = first.get(n['number'], 0)
                k = text[:at].count(' ')
                t = self.words[min(k, len(self.words) - 1)]['s']
                look(f"caption at {t:.1f} s", n['number'])


def load(plan_file):
    """Read a plan; a JSON mistake is reported with its line."""
    from core.report import Stop

    f = Path(plan_file)
    if f.is_dir():
        f = f / 'plan.json'
    if not f.exists():
        raise Stop(f'No plan at {f}', next='make one with: python studio.py reel CLIP --stills')
    try:
        return f.resolve(), json.loads(f.read_text(encoding='utf-8-sig'))
    except ValueError as e:
        raise Stop(f'{f.name} is not valid JSON: {e}', next='fix that line and run validate again') from None


def check(plan_file):
    f, plan = load(plan_file)
    return Checker(plan, f.parent).run()


def split(problems):
    return [p for p in problems if p['level'] == 'error'], [p for p in problems if p['level'] == 'warning']
