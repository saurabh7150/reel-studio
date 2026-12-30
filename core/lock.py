"""The script lock: what was heard is lined up with what was written, and the written version wins.

lock(words, script) returns the timed words with the script's spelling, and a list of places where the
voice seems to say something else. A different number is a problem that stops the film; a different word
is only reported, because listening often mishears names.
"""

import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'editor'))
from hinglish import romanise  # noqa: E402

from core.amounts import compare, find  # noqa: E402

_SPLIT = re.compile(r'\s+')


def clean(script):
    """Script text without stage directions: [pause], (music), "Scene 2:", "VO:" and markdown marks."""
    text = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', str(script))
    lines = []
    for line in text.splitlines():
        line = re.sub(r'^\s*(#+|[-•]|\d+[.)])\s+', '', line)
        line = re.sub(r'^\s*(scene|shot|hook|vo|voice|voiceover|cta)\s*\d*\s*[:–-]\s*', '', line, flags=re.I)
        lines.append(line.strip())
    text = re.sub(r'\s+', ' ', ' '.join(lines)).strip()
    # captions look at one word at a time, so *two words* becomes *two* *words*
    return re.sub(r'\*([^*\s][^*]*\s[^*]*)\*', lambda m: ' '.join(f'*{w}*' for w in m[1].split()), text)


def sound(word):
    """A rough sound of a word, so "zaroorat", "jarurat" and "ज़रूरत" meet."""
    w = romanise(word) if re.search('[\u0900-\u097f]', word) else word
    w = re.sub(r"[^a-z0-9%]", '', w.lower())
    if re.fullmatch(r'[\d%]+', w):
        return w
    for a, b in (
        ('ph', 'f'),
        ('z', 'j'),
        ('w', 'v'),
        ('ee', 'i'),
        ('oo', 'u'),
        ('aa', 'a'),
        ('ck', 'k'),
        ('q', 'k'),
        ('x', 'ks'),
        ('sh', 's'),
        ('th', 't'),
        ('dh', 'd'),
        ('bh', 'b'),
        ('kh', 'k'),
        ('gh', 'g'),
        ('chh', 'c'),
        ('ch', 'c'),
    ):
        w = w.replace(a, b)
    w = re.sub(r'(.)\1+', r'\1', w)
    return w[:1] + re.sub(r'[aeiouhy]', '', w[1:]) if len(w) > 2 else w


def lock(words, script):
    """-> (words with the script's spelling and the heard times, notes). Notes: {kind, at, heard, script, problem, fix}"""
    written = [w for w in _SPLIT.split(clean(script)) if re.search(r'[\w%₹]', w)]
    if not written:
        return words, []
    a = [sound(w['w']) for w in words]
    b = [sound(w) for w in written]
    out = []
    notes = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal':
            for i, j in zip(range(i1, i2), range(j1, j2)):
                out.append(dict(words[i], w=_mark(words[i]['w'], written[j])))
            continue
        heard = ' '.join(w['w'] for w in words[i1:i2])
        said = ' '.join(written[j1:j2])
        at = words[i1]['s'] if i1 < len(words) else (words[-1]['e'] if words else 0)
        if op == 'delete':  # heard, but not in the script
            out += [dict(w) for w in words[i1:i2]]
            if find(heard):
                notes.append(_note('number', at, heard, '', 'a number is said that the script does not have'))
            elif i2 - i1 > 2:
                notes.append(_note('extra', at, heard, '', 'said, but not in the script'))
            continue
        if op == 'insert':  # in the script, but not heard
            if j2 - j1 > 2 or find(said):
                kind = 'number' if find(said) else 'missing'
                notes.append(_note(kind, at, '', said, 'in the script, but not heard'))
            continue
        out += _spread(words[i1:i2], written[j1:j2])
        ours, theirs = [n.key for n in find(heard)], [n.key for n in find(said)]
        if sorted(ours) != sorted(theirs):  # "do" alone may be "give"; together with "lakh" it is a number
            around = lambda items, i, j: ' '.join(items[max(0, i - 1) : j + 1])
            ours = [n.key for n in find(around([w['w'] for w in words], i1, i2))]
            theirs = [n.key for n in find(around(written, j1, j2))]
        if sorted(ours) != sorted(theirs):
            notes.append(
                _note('number', at, heard, said, 'the voice and the script seem to give different numbers')
            )
        elif (
            not theirs
            and difflib.SequenceMatcher(None, ' '.join(a[i1:i2]), ' '.join(b[j1:j2])).ratio() < 0.45
        ):
            notes.append(_note('word', at, heard, said, 'heard differently; the script version is used'))
    return out, notes


def _mark(heard, written):
    return '*' + written.strip('*') + '*' if heard.startswith('*') else written


def _spread(heard, written):
    """Give the written words the time of the heard ones, shared out by length."""
    if not heard or not written:
        return []
    if len(heard) == len(written):
        return [dict(h, w=w) for h, w in zip(heard, written)]
    s, e = heard[0]['s'], heard[-1]['e']
    size = sum(len(w) + 1 for w in written)
    out = []
    k = 0
    for w in written:
        out.append(
            dict(w=w, s=round(s + (e - s) * k / size, 3), e=round(s + (e - s) * (k + len(w)) / size, 3))
        )
        k += len(w) + 1
    return out


def _note(kind, at, heard, script, problem):
    return dict(
        kind=kind,
        at=round(at, 2),
        heard=heard,
        script=script,
        where=f'voice at {at:.1f} s',
        problem=f'{problem}: heard "{heard}", script "{script}"',
        fix='listen to that moment' if kind == 'number' else '',
    )


def unknown_numbers(text, script):
    """Numbers in on-screen text that the script lacks, as problems."""
    return [dict(number=n.text, near=near.text if near else None) for n, near in compare(text, clean(script))]
