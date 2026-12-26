"""What this studio can do, as text for people and as JSON for an AI.

describe.py                 commands, looks, effect groups and rules in one answer
describe.py NAME            one command, look or effect in full, with every option and its limits
describe.py plan            every setting of plan.json
describe.py scenes          every setting of scenes.json
describe.py effects [word]  search the effects, backgrounds, caption styles and transitions
"""

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from core import plan as plans  # noqa: E402
from core import report  # noqa: E402
from core.commands import COMMANDS  # noqa: E402
from core.report import Stop  # noqa: E402

RULES = [
    'Numbers shown must be numbers that are in the script. A mismatch stops the render; fix the text, or confirm after '
    'a person has listened.',
    'Never invent facts, names, prices, reviews or follower counts. Replace every sample text.',
    'Look at stills.jpg before drawing the film, and watch the film before calling it finished.',
    'One idea on screen at a time, at most seven words outside the captions.',
    'Keep words out of the top 6% and the bottom 14% of the frame, where the apps put their own text.',
    'Work in projects/. Edit plan.json, scenes.json, script.txt and words.json; every other file there is made by a tool.',
    'Never post, send or publish for the person.',
]


def look_files():
    """{which command uses it: {name: the whole look}}"""
    return {
        command: json.loads((ROOT / 'editor' / file).read_text(encoding='utf-8'))
        for command, file in (('reel', 'styles.json'), ('make', 'looks.json'))
    }


def looks(command='reel'):
    return {k: v['for'] for k, v in look_files()[command].items()}


def formats():
    """The settings of plan.json and scenes.json, read from the code that checks them.

    make.py is read, not imported, because importing it needs packages that setup installs."""
    found = {}
    for node in ast.parse((ROOT / 'editor/make.py').read_text(encoding='utf-8')).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') in ('TOP', 'SCENE', 'SHOW'):
            found[node.targets[0].id] = ast.literal_eval(node.value)
    return dict(
        plan=dict(guide='docs/plan-format.md', settings=plans.TOP, each_effect=plans.PART),
        scenes=dict(
            guide='docs/scenes-format.md',
            settings=found.get('TOP', {}),
            each_scene=found.get('SCENE', {}),
            each_show=found.get('SHOW', {}),
        ),
    )


def search(word=''):
    """Effects that match every word, best match first."""
    want = word.lower().split()
    found = []
    for e in plans.effects().values():
        fields = [
            (8, e['id'].replace('-', ' ')),
            (4, e['say']),
            (3, e['group']),
            (3, e['kind']),
            (2, e['does']),
            (1, ' '.join(f"{k} {o.get('help', '')}" for k, o in e['options'].items())),
        ]
        points = [max([p for p, text in fields if w in text.lower()] or [0]) for w in want]
        if all(points):
            found.append((-sum(points), e['id'], e))
    return [e for _, _, e in sorted(found, key=lambda x: x[:2])]


def option_text(name, o):
    limits = ''
    if o.get('choices'):
        limits = 'one of ' + ', '.join(map(str, o['choices']))
    elif 'min' in o or 'max' in o:
        limits = f"{o.get('min', '')} to {o.get('max', '')}"
    return (
        f"  {name:10} {o['kind']:9} {o.get('help', '')}"
        + (f' ({limits})' if limits else '')
        + (f"  default: {json.dumps(o['default'], ensure_ascii=False)}")
    )


def one(name):
    known = plans.effects()
    if name in known:
        e = known[name]
        example = dict(fx=name, start=1.0, end=3.4, opts={k: o['default'] for k, o in e['options'].items()})
        print(f"{name}  [{e['group']}, {e['kind']}]\n{e['does']}")
        if e['say']:
            print(f"ask for it as: {e['say']}")
        if e['needs_footage']:
            print('needs a filmed clip')
        if e['uses_cutout']:
            print('uses the person cut out of the background')
        print('\n'.join(option_text(k, o) for k, o in e['options'].items()))
        print('in plan.json: ' + json.dumps(example, ensure_ascii=False))
        return report.done(effect=e, example=example)
    if name in formats():
        shape = formats()[name]
        print(f"{name}.json, explained in {shape['guide']}")
        for part, settings in shape.items():
            if part != 'guide':
                print(f"\n{part.replace('_', ' ')}")
                print('\n'.join(f'  {k:12} {v}' for k, v in settings.items()))
        return report.done(format=shape)
    # "paper" is a look of both kinds, so every match is shown
    found = {command: data[name] for command, data in look_files().items() if name in data}
    if found:
        for command, look in found.items():
            option = '--style' if command == 'reel' else '--look'
            print(f"{name}: a look for `{command}` ({option} {name}). {look['for']}")
            print(json.dumps(look, ensure_ascii=False, indent=1))
        return report.done(looks=found)
    if name in COMMANDS:
        c = COMMANDS[name]
        print(f"{name}: {c['does']}\nexample: python studio.py {c['example']}")
        print(f'all options: python studio.py {name} --help')
        return report.done(about=dict(name=name, does=c['does'], example='python studio.py ' + c['example']))
    near = plans.nearest(name, [*known, *COMMANDS, *looks('reel'), *looks('make'), *formats()])
    raise Stop(
        f'Nothing here is called "{name}"',
        next=f"did you mean: {', '.join(near)}?" if near else 'python studio.py effects WORD',
    )


def main():
    args = sys.argv[1:]
    if args and args[0] in ('-h', '--help'):
        print(__doc__)
        return
    if args and args[0] == 'effects':
        word = ' '.join(args[1:])
        hits = search(word)
        for e in hits:
            print(f"{e['id']:20} [{e['group']}] {e['does']}")
        if not hits:
            raise Stop(
                f'No effect matches "{word}"', next='try one simple word: money, list, phone, paper, number'
            )
        print(f'\n{len(hits)} found. One in full: python studio.py describe {hits[0]["id"]}')
        report.done(
            count=len(hits), effects=[dict(id=e['id'], group=e['group'], does=e['does']) for e in hits]
        )
        return
    if args:
        one(args[0])
        return
    groups = {}
    for e in plans.effects().values():
        groups.setdefault(e['group'], []).append(e['id'])
    print('COMMANDS')
    for k, c in COMMANDS.items():
        print(f"  {k:10} {c['does']}")
    print('\nLOOKS for talking videos')
    for k, v in looks('reel').items():
        print(f'  {k:12} {v}')
    print('\nLOOKS for reels without a presenter')
    for k, v in looks('make').items():
        print(f'  {k:12} {v}')
    print('\nEFFECT GROUPS')
    for g, ids in groups.items():
        print(f'  {g:12} {len(ids):3}  {", ".join(ids[:6])}{" ..." if len(ids) > 6 else ""}')
    print('\nRULES')
    for r in RULES:
        print('  - ' + r)
    report.done(
        commands={
            k: dict(does=c['does'], example='python studio.py ' + c['example']) for k, c in COMMANDS.items()
        },
        looks=dict(reel=looks('reel'), make=looks('make')),
        effect_groups=groups,
        rules=RULES,
        guide='AGENTS.md',
        formats={k: v['guide'] for k, v in formats().items()},
        next='python studio.py describe NAME, for one command, look or effect; or: describe plan, describe scenes',
    )


if __name__ == '__main__':
    report.run(main)
