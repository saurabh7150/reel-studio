"""Your own paper characters, so that the same faces come back in every reel.

people.json, kept outside the studio because it is yours:
  {"ravi": {"like": "man", "style": "curly", "wear": "hoodie", "top": "gold", "bottom": "blue"},
   "sana": {"like": "girlfriend", "top": "teal", "glasses": true}}
A name works everywhere a paper person does: in "cast", "hero" and "friend".
"""

import json
import re
from pathlib import Path

from core.plan import COLOUR, nearest
from core.report import Stop

LIKE = 'man uncle boss friend woman girlfriend lady grandma boy girl'.split()
PAPER = 'purple dark gold cream white red coral teal mint sky blue green leaf orange pink grey silver brown lilac kraft road black note night'.split()  # fmt: skip
SKIN = 'light fair brown tan dark deep'.split()
ONE_OF = dict(like=LIKE, style=['', 'curly', 'bald'], wear=['shirt', 'hoodie', 'jacket', 'tshirt'])
KEYS = {
    'like': 'the paper person it starts from: ' + ', '.join(LIKE),
    'skin': 'one of ' + ', '.join(SKIN) + ', or a colour',
    'hair': 'colour of the hair',
    'style': 'curly or bald; left out, the hair of "like"',
    'beard': 'true or false',
    'moustache': 'true or false',
    'glasses': 'true, false or a colour',
    'wear': 'shirt, hoodie, jacket (open, over a shirt) or tshirt; for men',
    'top': 'colour of the clothes above',
    'under': 'colour under an open jacket',
    'bottom': 'colour of the trousers or scarf',
    'tie': 'colour of a tie, with a shirt',
    'head': 'size of the head, 0.8 to 1.5; 1.25 shows feelings better on a phone',
}


def problems_in(people, where='people'):
    out = []
    add = lambda name, problem, fix: out.append(dict(where=f'{where}, {name}', problem=problem, fix=fix))
    if not isinstance(people, dict):
        return [dict(where=where, problem='must be an object with a name for each character', fix='{"ravi": {"like": "man"}}')]  # fmt: skip
    for name, look in people.items():
        if not re.fullmatch(r'[^\s:|]+', name):
            add(name, 'a name has no spaces, ":" or "|"', name.split()[0] if name.split() else '')
        if name in LIKE:
            add(name, 'this name belongs to a person of the studio', 'choose another name')
        if not isinstance(look, dict):
            add(name, 'needs an object with its looks', '{"like": "man", "top": "gold"}')
            continue
        for k, v in look.items():
            if k not in KEYS:
                near = nearest(k, KEYS)
                add(name, f'no setting "{k}"', f'did you mean {near[0]}?' if near else 'it has: ' + ', '.join(KEYS))  # fmt: skip
            elif k in ONE_OF and v not in ONE_OF[k]:
                add(name, f'"{k}" is {v!r}', 'use one of: ' + ', '.join(x for x in ONE_OF[k] if x))
            elif k == 'head' and not (isinstance(v, (int, float)) and 0.8 <= v <= 1.5):
                add(name, f'"head" is {v!r}', 'use 0.8 to 1.5')
            elif k in ('beard', 'moustache') and not isinstance(v, bool):
                add(name, f'"{k}" is {v!r}', 'use true or false')
            elif k in ('skin', 'hair', 'top', 'under', 'bottom', 'tie', 'glasses') and not isinstance(
                v, bool
            ):
                if v not in PAPER and v not in SKIN and not COLOUR.match(str(v)):
                    add(name, f'"{k}" is {v!r}', 'use a colour such as gold or #F5B72E')
    return out


def load(value, folder):
    """ "people" of scenes.json: the characters themselves, or a file with them. -> dict"""
    if not value:
        return {}
    where = 'people'
    if isinstance(value, str):
        file = Path(folder) / value
        if not file.is_file():
            raise Stop(f'No file with characters at {file}', next='see docs/characters.md')
        try:
            value, where = json.loads(file.read_text(encoding='utf-8-sig')), file.name
        except ValueError as e:
            raise Stop(f'{file.name} is not valid JSON: {e}') from None
    problems = problems_in(value, where)
    if problems:
        raise Stop('The characters have mistakes', problems=problems, next='see docs/characters.md')
    return value


def strangers(cast, people):
    """Names in a "cast" that nobody knows."""
    names = [x.split('::')[0].strip() for x in str(cast).split('|') if x.strip()]
    return [n for n in names if n not in LIKE and n not in (people or {})]
