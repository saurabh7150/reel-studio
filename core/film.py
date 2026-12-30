"""From plan.json to a finished, checked film. Used by every tool that draws something.

  film.py render PROJECT [--draft] [--anyway]     check the plan, cut out the person where needed, draw, mix, check
  film.py stills PROJECT [--at 1.2,3.4]           pictures only, in one sheet
  film.py validate PROJECT|plan.json              find mistakes and say how to fix them
  film.py sound PROJECT                           mix the sound only
  film.py confirm PROJECT "10 lakh" ...           a person has listened, and these numbers are right
  film.py finish PROJECT                          cover picture, small copy for WhatsApp, caption draft

PROJECT is a folder with plan.json in it.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [
    p
    for p in (str(ROOT), str(ROOT / 'editor'), str(ROOT / 'fx'), str(ROOT / 'paperfilm'))
    if p not in sys.path
]
from common import ff, loudness, norm, probe, run  # noqa: E402
from hinglish import romanise  # noqa: E402

from core import plan as plans  # noqa: E402
from core import report  # noqa: E402
from core.report import Stop  # noqa: E402
from core.steps import Steps, stamp  # noqa: E402

RENDER = ROOT / 'fx/render.mjs'
# apps cover the top of the frame with their header and the bottom with the caption and buttons
TOP_EDGE, BOTTOM_EDGE = 0.06, 0.86
CLEAR = 6  # decibels the voice must stay above music and effects, in the band where words live


def save(plan_file, plan):
    """Write the plan. What the studio itself changes must not look like an edit by hand later."""
    plan_file = Path(plan_file)
    steps = Steps(plan_file.parent)
    ours = plan_file.exists() and steps.note('plan', 'made') == stamp(plan_file)
    plan_file.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding='utf-8')
    if ours:
        steps.known['plan']['made'] = stamp(plan_file)
        steps.file.write_text(json.dumps(steps.known, ensure_ascii=False, indent=1), encoding='utf-8')


def words_of(plan_file, plan):
    w = plan.get('words') or []
    if isinstance(w, str):
        f = Path(plan_file).parent / w
        w = json.loads(f.read_text(encoding='utf-8')) if f.exists() else []
    return w


def place_cues(plan_file):
    """An effect with "on": "some spoken words" starts when they are said. Fills in start and end."""
    plan_file, plan = plans.load(plan_file)
    entries = plan.get('effects') if isinstance(plan, dict) else None
    cued = [e for e in entries or [] if isinstance(e, dict) and e.get('on')]
    if not cued:
        return plan
    words = words_of(plan_file, plan)
    heard = [norm(romanise(w['w'].replace('*', ''))) for w in words]
    missing = []
    for e in cued:
        want = [norm(romanise(w)) for w in str(e['on']).split()]
        hits = [i for i in range(len(heard) - len(want) + 1) if heard[i : i + len(want)] == want]
        k = int(e.get('time', 1)) - 1  # "time": 2 is the second time it is said
        if not hits or k >= len(hits):
            near = plans.nearest(
                ' '.join(want), {' '.join(heard[i : i + len(want)]) for i in range(len(heard))}
            )
            missing.append(
                dict(
                    where=f"effect {e.get('fx')}",
                    problem=f"\"{e['on']}\" is not said" + (f" {k + 1} times" if hits else ''),
                    fix=f"closest: {', '.join(near)}" if near else 'use words from words.json',
                )
            )
            continue
        e['start'] = round(max(0, words[hits[k]]['s'] - 0.12), 3)
        e['end'] = round(min(plan.get('duration', 1e9), e['start'] + float(e.get('for', 2.4))), 3)
    if missing:
        raise Stop('Some cues were not found in the spoken words', problems=missing)
    save(plan_file, plan)
    return plan


def layout(plan_file):
    """Words that leave the frame, cover the face or sit under the app's buttons, as warnings."""
    answer = subprocess.run(
        ['node', str(RENDER), str(plan_file), '--layout'], stdout=subprocess.PIPE, encoding='utf-8'
    )
    if answer.returncode:
        raise Stop('The plan could not be drawn; the reason is above')
    facts = json.loads((ROOT / 'fx/facts.json').read_text(encoding='utf-8'))
    known = plans.effects()
    out = []

    def add(e, code, problem, fix):
        out.append(
            dict(
                level='warning',
                code=code,
                where=f"effects[{e['index']}] {e['fx']} at {e['t']:.1f} s",
                problem=problem,
                fix=fix,
            )
        )

    for e in json.loads(answer.stdout):
        boxes = [
            b
            for b in e['boxes']
            if not b['clipped']
            and not b['behind']
            and b['y1'] > 0
            and b['y0'] < 1
            and b['x1'] > 0
            and b['x0'] < 1
        ]
        if known.get(e['fx'], {}).get('kind') == 'backdrop':
            continue
        off = [b for b in boxes if b['x0'] < -0.015 or b['x1'] > 1.015]
        if off and e['fx'] not in facts['bleeds']:
            add(e, 'off-screen', f"\"{off[0]['text']}\" runs out of the frame", 'use fewer or shorter words')
        low = [b for b in boxes if b['y1'] > BOTTOM_EDGE and b['y1'] - b['y0'] < 0.5]
        if low:
            add(
                e,
                'under-buttons',
                f"\"{low[0]['text']}\" sits where the app shows its caption and buttons",
                'use fewer lines, or another effect',
            )
        high = [b for b in boxes if b['y0'] < TOP_EDGE and b['y1'] - b['y0'] < 0.5]
        if high:
            add(e, 'under-header', f"\"{high[0]['text']}\" sits under the app's header", 'use another effect')
        if e['face'] and e['fx'] not in facts['covers_face']:
            x0, y0, x1, y1 = e['face']
            area = (x1 - x0) * (y1 - y0)
            for b in boxes:
                w = min(x1, b['x1']) - max(x0, b['x0'])
                h = min(y1, b['y1']) - max(y0, b['y0'])
                if w > 0 and h > 0 and w * h > 0.15 * area:
                    add(
                        e,
                        'covers-face',
                        f"\"{b['text']}\" covers the face",
                        'use fewer lines, or another effect',
                    )
                    break
    return out


def validate(plan_file, look=True):
    """All problems of a plan. look=True also draws it once to see where the words sit."""
    place_cues(plan_file)
    problems = plans.check(plan_file)
    plan = plans.load(plan_file)[1]
    if isinstance(plan, dict) and plan.get('film'):
        import camera

        problems += camera.problems(plan)
    errors, _ = plans.split(problems)
    if look and not errors:
        problems += layout(plans.load(plan_file)[0])
    return problems


def stop_on_errors(problems, project):
    errors, warnings = plans.split(problems)
    for w in warnings:
        report.warn(report.line(w))
    if errors:
        only_numbers = all(e['code'] == 'number' for e in errors)
        source = f'plan.json, then: python studio.py validate "{project}"'
        folder = Path(project)
        by_hand = Steps(folder).note('plan', 'made') != stamp(folder / 'plan.json')
        if (folder / 'scenes.json').exists() and not by_hand:
            source = f'scenes.json, then: python studio.py make "{project}"'
        raise Stop(
            f"{len(errors)} {'number' if only_numbers else 'problem'}{'s' if len(errors) > 1 else ''} to fix before drawing",
            problems=errors,
            next=(
                f'listen, then: python studio.py confirm "{project}" "NUMBER", or fix {source}'
                if only_numbers
                else f'fix {source}'
            ),
        )


def scene_moment(scene, words_file):
    """When a scene shows everything: its last caption is written out, and the change to the next has not begun."""
    a, b = scene['start'], scene['end']
    words = json.loads(words_file.read_text(encoding='utf-8')) if words_file.is_file() else []
    said = [w['e'] for w in words if a <= (w['s'] + w['e']) / 2 < b]
    return round(min(b - 0.4, max([a + (b - a) * 0.75, *said])), 2) if b - a > 0.8 else round((a + b) / 2, 2)


def stills(plan_file, at=None):
    """One sheet with a picture of every effect at its fullest."""
    plan_file, plan = plans.load(plan_file)
    known = plans.effects()
    times = at or [
        round(e['start'] + (e['end'] - e['start']) * 0.62, 2)
        for e in plan['effects']
        if known[e['fx']]['kind'] in ('graphic', 'caption', 'backdrop') or e['fx'] == 'punch-zoom'
    ]
    times = sorted(set(times))
    if not at:  # one picture where several effects are up together
        times = [t for i, t in enumerate(times) if i == 0 or t - times[i - 1] > 0.35 or i == len(times) - 1]
        if plan.get('scenes'):
            times = [scene_moment(s, plan_file.parent / str(plan.get('words'))) for s in plan['scenes']]
    times = times[:30]
    if not times:
        times = [plan['duration'] / 2]
    import prep

    drawn = plan_file
    if plan.get('film'):
        import camera

        if camera.blender():
            drawn = camera.footage(plan_file, times)
        else:
            report.warn(
                f'Blender is not installed, so these pictures show the quick paper look; get it with: {camera.ALONE}'
            )
    else:
        prep.cut_for(plan_file)
    folder = plan_file.parent / 'stills'
    if folder.exists():
        shutil.rmtree(folder)
    run('node', RENDER, drawn, folder, '--still', ','.join(map(str, times)), '--scale', '.4')
    sheet = plan_file.parent / 'stills.jpg'
    contact_sheet([folder / f't{t:.2f}.jpg' for t in times], sheet)
    return sheet


def contact_sheet(pictures, out, across=6, size=(432, 768), gap=8):
    import cv2
    import numpy as np

    across = min(across, len(pictures))
    down = -(-len(pictures) // across)
    w, h = size
    sheet = np.full((down * (h + gap) - gap, across * (w + gap) - gap, 3), 255, np.uint8)
    for i, f in enumerate(pictures):
        im = cv2.imdecode(np.fromfile(str(f), np.uint8), 1)
        x, y = i % across * (w + gap), i // across * (h + gap)
        sheet[y : y + h, x : x + w] = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
    cv2.imencode('.jpg', sheet, [1, 88])[1].tofile(str(out))


def check_film(film, seconds, only_hits=False):
    """The finished file against what every reel must have. only_hits: sound effects alone, with silence between."""
    p = probe(film)
    level, peak = loudness(film) if p['audio'] else (-99, -99)
    black = subprocess.run(
        [
            'ffmpeg',
            '-hide_banner',
            '-i',
            str(film),
            '-vf',
            'blackdetect=d=.1:pix_th=.03',
            '-an',
            '-f',
            'null',
            '-',
        ],
        capture_output=True,
        encoding='utf-8',
        errors='replace',
    ).stderr.count('black_start')
    checks = [
        ('size', p['w'] == 1080 and p['h'] == 1920, f"{p['w']}x{p['h']}"),
        ('length', abs(p['dur'] - seconds) < 0.12, f"{p['dur']:.2f} s"),
        ('black frames', black == 0, str(black)),
    ]
    if p['audio']:
        checks[2:2] = [
            ('loudness', (-24 if only_hits else -15.2) < level < -12.8, f'{level:.1f} LUFS'),
            ('peak', peak < -0.5, f'{peak:.1f} dBTP'),
        ]
    else:
        report.warn('the film has no sound')
    return [dict(name=n, ok=bool(ok), value=v) for n, ok, v in checks]


def sound(plan_file):
    """Mix voice, music and sound effects to mix.wav. Returns the voice file, if there is one."""
    from mix import mix

    plan_file, plan = plans.load(plan_file)
    folder = plan_file.parent
    voice = folder / plan['voice'] if plan.get('voice') else folder / 'cut.mp4'
    voice = voice if voice.exists() else None
    # a plan with its own sound file, or a bare clip, keeps that sound
    if plan.get('audio', 'mix.wav') == 'mix.wav' and (voice or not plan.get('work')):
        mix(folder, plan, voice)
        if plan.get('audio') != 'mix.wav':
            plan['audio'] = 'mix.wav'
            save(plan_file, plan)
    return voice


def first_seconds(film):
    """Warn about plain faults in the opening, where most viewers leave."""
    from hookcheck import check

    try:
        rows = check(film)[1]
    except Stop:  # too short to judge
        return
    for r in rows:
        if not r['ok']:
            report.warn(f"{r['name']}: {r['value']}. {r['fix'][:1].upper() + r['fix'][1:]}")


def render(project, draft=False, anyway=False, name=None):
    """Draw a project. Returns (film, checks)."""
    plan_file, plan = plans.load(project)
    folder = plan_file.parent
    if plan.get('film') and not draft:
        import camera

        camera.need_blender()  # better now than after the sound is mixed
    problems = validate(plan_file)
    if anyway:
        for p in problems:
            report.warn(report.line(p))
    else:
        stop_on_errors(problems, folder)
    voice = sound(plan_file)
    _, plan = plans.load(plan_file)
    drawn = plan_file
    if plan.get('film') and not draft:  # a draft is for timing, and the quick look has the same timing
        drawn = camera.footage(plan_file)
    else:
        import prep

        prep.cut_for(plan_file)
    film = folder / (name or ('draft.mp4' if draft else 'reel.mp4'))
    small = ['--scale', '0.5', '--crf', '23', '--preset', 'veryfast'] if draft else []
    run('node', RENDER, drawn, film, *small)
    length = plan.get('duration') or probe(film)['dur']
    checks = check_film(film, length, only_hits=not voice and not plan.get('music'))
    heard = folder / 'voice-check.json'
    if voice and heard.exists():
        rows = json.loads(heard.read_text(encoding='utf-8'))
        weak = min(rows, key=lambda r: r['above'], default=None)
        if weak:
            checks.append(
                dict(
                    name='voice over the music',
                    ok=weak['above'] >= CLEAR,
                    value=f"{weak['above']:.0f} dB at least"
                    + (
                        ''
                        if weak['above'] >= CLEAR
                        else f", too little at \"{weak['said'][:50]}\": lower music_level or sfx_level"
                    ),
                )
            )
    first_seconds(film)
    if draft:
        checks = [c for c in checks if c['name'] != 'size']
    return film, checks


def finish(project, cover_at=None):
    """Cover picture, a copy under 16 MB for WhatsApp, and a caption draft made only from the script."""
    plan_file, plan = plans.load(project)
    folder = plan_file.parent
    film = folder / 'reel.mp4'
    if not film.exists():
        raise Stop('There is no reel.mp4 yet', next=f'python studio.py render "{folder}"')
    seconds = plan['duration']
    known = plans.effects()
    first = next((e for e in plan['effects'] if known[e['fx']]['kind'] == 'graphic'), None)
    at = (
        cover_at
        if cover_at is not None
        else (min(first['start'] + 1.2, first['end'] - 0.25) if first else 0.5)
    )
    ff('-ss', f'{at:.2f}', '-i', film, '-frames:v', '1', '-q:v', '2', folder / 'cover.jpg')
    rate = min(3500, int(15.2 * 8192 / seconds) - 128)
    ff(
        *('-i', film, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-preset', 'slow', '-crf', '24'),
        *(
            '-maxrate',
            f'{rate}k',
            '-bufsize',
            f'{2 * rate}k',
            '-pix_fmt',
            'yuv420p',
            '-c:a',
            'aac',
            '-b:a',
            '112k',
        ),
        *('-movflags', '+faststart', folder / 'reel-whatsapp.mp4'),
    )
    files = dict(cover=folder / 'cover.jpg', whatsapp=folder / 'reel-whatsapp.mp4')
    caption = folder / 'caption.txt'
    if not caption.exists():
        said = ' '.join(w['w'].replace('*', '') for w in words_of(plan_file, plan))
        if said:
            hook = re.split(r'(?<=[.!?।])\s', said)[0][:120].rstrip('.')
            caption.write_text(
                f'{romanise(hook)}\n\n[one line on what the viewer gets]\n\n[what to do next]\n\n[3 to 5 hashtags]\n',
                encoding='utf-8',
            )
    if caption.exists():
        files['caption_draft'] = caption
    return files


def confirm(project, numbers):
    """Remember that a person checked these numbers by ear."""
    from core.amounts import find

    plan_file, plan = plans.load(project)
    bad = [n for n in numbers if not find(n)]
    if bad:
        raise Stop(f'No number in: {", ".join(bad)}')
    plan['confirmed'] = list(dict.fromkeys((plan.get('confirmed') or []) + list(numbers)))
    save(plan_file, plan)
    scenes = plan_file.parent / 'scenes.json'
    if scenes.exists():  # a reel from a script is made again from this file, so it must remember too
        from make import neat

        data = json.loads(scenes.read_text(encoding='utf-8-sig'))
        if isinstance(data, dict):
            data['confirmed'] = plan['confirmed']
            scenes.write_text(neat(data), encoding='utf-8')
    return plan['confirmed']


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('job', choices=['render', 'stills', 'validate', 'sound', 'confirm', 'finish'])
    p.add_argument('project')
    p.add_argument('numbers', nargs='*')
    p.add_argument('--draft', action='store_true', help='half size and quick, to judge timing')
    p.add_argument(
        '--anyway', action='store_true', help='draw even with problems; never for a film people will see'
    )
    p.add_argument('--at', help='seconds for stills or the cover: 1.2,3.4')
    a = p.parse_args()
    at = [float(x) for x in a.at.split(',')] if a.at else None
    if a.job == 'validate':
        problems = validate(a.project)
        errors, warnings = plans.split(problems)
        for q in problems:
            print(('ERROR    ' if q['level'] == 'error' else 'warning  ') + report.line(q))
        report.done(
            checks=[
                dict(name='plan', ok=not errors, value=f'{len(errors)} errors, {len(warnings)} warnings')
            ],
            problems=problems,
            next='fix the errors and validate again' if errors else f'python studio.py stills "{a.project}"',
        )
        return 1 if errors else 0
    if a.job == 'confirm':
        done = confirm(a.project, a.numbers)
        report.done(confirmed=done, next=f'python studio.py render "{a.project}"')
        print('confirmed: ' + ', '.join(done))
    elif a.job == 'stills':
        place_cues(a.project)
        sheet = stills(a.project, at)
        report.done(files=dict(stills=sheet), next=f'look at it, then: python studio.py render "{a.project}"')
    elif a.job == 'sound':
        sound(a.project)
        report.done(files=dict(sound=plans.load(a.project)[0].parent / 'mix.wav'))
    elif a.job == 'finish':
        report.done(files=finish(a.project, at[0] if at else None))
    else:
        film, checks = render(a.project, a.draft, a.anyway)
        ok = report.done(
            files=dict(film=film),
            checks=checks,
            next=None if a.draft else f'watch it, then: python studio.py finish "{a.project}"',
        )
        return 0 if ok else 1


if __name__ == '__main__':
    report.run(main)
