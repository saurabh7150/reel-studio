#!/usr/bin/env python3
"""Talking video in, finished reel out.

  reel.py clip.mp4 -o PROJECT --style glass [--script script.txt] [--lang hi] [--music bed.mp3] [--stills]
  reel.py --render PROJECT        draw again after editing PROJECT/plan.json
  reel.py --styles                list the looks

Steps, each kept so a second run is quick:
  1 words    listen, or use --words; line them up with --script, whose spelling and numbers win
  2 cut      drop pauses, "um" and repeated lines; make it 9:16 on the speaker
  3 frames   pictures and face positions
  4 plan     effects on the spoken words -> plan.json, stills.jpg, brief.json
  5 film     check, cut out the person where needed, draw, mix, check again
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parent / 'fx')]
import planner  # noqa: E402
from common import cut, keep_ranges, load_words, pcm, remap, transcribe, with_picture  # noqa: E402
from hinglish import romanise  # noqa: E402

from core import film, report  # noqa: E402
from core import plan as plans  # noqa: E402
from core.lock import lock  # noqa: E402
from core.report import Stop  # noqa: E402
from core.steps import Steps, stamp  # noqa: E402

LOOKS = json.loads((HERE / 'styles.json').read_text(encoding='utf-8'))


def write(path, data, indent=None):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=indent), encoding='utf-8')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def look_named(name):
    """A look from styles.json, or from a style.json made by reference.py."""
    if str(name).endswith('.json'):
        if not Path(name).exists():
            raise Stop(f'No style file at {name}')
        return read(Path(name))
    if name not in LOOKS:
        raise Stop(f'No look called "{name}"', next='choose one: ' + ', '.join(LOOKS))
    return LOOKS[name]


def listen(steps, source, project, lang, words_file):
    """The spoken words with times, from a file, from last time, or by listening."""
    if words_file:
        return load_words(words_file)
    raw = project / 'words-raw.json'
    if steps.needed('words', [source, lang], [raw]):
        raw.unlink(missing_ok=True)
        transcribe(source, lang, cache=raw)
        steps.finished('words')
    return read(raw)['words']


def build(
    video,
    project,
    style='clean',
    lang=None,
    words=None,
    script=None,
    music=None,
    roman=True,
    tight=True,
    stop_at_plan=False,
    make_stills=True,
    framing='auto',
    captions='auto',
    replan=False,
    ready_words=None,
):
    """Make the project. Returns (path, checks): the plan with stop_at_plan, else the film."""
    source = Path(video).resolve()
    if not source.exists():
        raise Stop(f'No video at {video}')
    project = Path(project).resolve()
    project.mkdir(parents=True, exist_ok=True)
    look = look_named(style)
    steps = Steps(project)
    info = with_picture(source)
    sound = pcm(source)

    # 1 words
    heard = ready_words if ready_words is not None else listen(steps, source, project, lang, words)
    if not heard:
        raise Stop('No speech found', next='for a reel with no talking: python studio.py make --help')
    notes = []
    if script:
        script_file = project / 'script.txt'
        if Path(script).resolve() != script_file:
            shutil.copyfile(script, script_file)
        heard, notes = lock(heard, script_file.read_text(encoding='utf-8-sig'))
        write(project / 'script-check.json', notes, 1)
        for n in notes:
            report.warn(report.line(n))

    # 2 cut
    whole = [[0, round(info['dur'] * 30) / 30]]
    keep, dropped = keep_ranges(heard, sound, info['dur']) if tight else (whole, [])
    timed, cuts, seconds = remap(heard, keep, set(dropped))
    clip = project / 'cut.mp4'
    if steps.needed('cut', [source, keep, framing], [clip]):
        from burnt import find as find_captions
        from reframe import reframe, upright

        print(
            f"{info['dur']:.1f} s -> {seconds:.1f} s in {len(keep)} parts, {len(dropped)} words dropped",
            flush=True,
        )
        if upright(info):  # nothing to follow, so the picture is written only once
            cut(source, keep, clip, 'scale=1080:1920,setsar=1')
            print('framing: already vertical', flush=True)
        else:
            cut(source, keep, project / 'tight.mp4')
            print('framing:', reframe(project / 'tight.mp4', clip, 0, None, framing), flush=True)
            (project / 'tight.mp4').unlink()
        steps.finished('cut', burnt=find_captions(clip))
    burnt = steps.note('cut', 'burnt')
    if burnt and captions == 'auto':
        report.warn(
            'the footage already has captions, so ours are left out (use --captions on to add them anyway)'
        )

    # 3 frames
    if roman:
        timed = [dict(w, w=romanise(w['w'])) for w in timed]
    write(project / 'words.json', timed)
    work = project / 'work'
    if steps.needed('frames', [clip], [work / 'clip.json']):
        import prep

        prep.frames(clip, work)
        steps.finished('frames')
    seconds = min(seconds, read(work / 'clip.json')['n'] / 30)

    # 4 plan
    plan_file = project / 'plan.json'
    with_captions = captions == 'on' or (captions == 'auto' and not burnt)
    plan = dict(
        work='work',
        words='words.json',
        duration=round(seconds, 3),
        audio='mix.wav',
        style=str(style),
        sfx_level=look['sfx'],
        effects=planner.plan(timed, cuts, seconds, look, with_captions),
    )
    if script:
        plan['script'] = 'script.txt'
    if music:
        shutil.copyfile(music, project / ('music' + Path(music).suffix))
        plan['music'] = 'music' + Path(music).suffix
    if steps.needed('plan', [timed, plan], [plan_file]):
        edited = plan_file.exists() and steps.note('plan', 'made') != stamp(plan_file)
        if edited and not replan:
            report.warn('plan.json was edited by hand, so it is kept; use --replan to start a new one')
        else:
            if edited:
                shutil.copyfile(plan_file, project / 'plan-before.json')
            elif plan_file.exists():
                plan['confirmed'] = read(plan_file).get('confirmed', [])
            write(plan_file, plan, 1)
            write(project / 'brief.json', planner.brief(timed, look, seconds), 1)
        steps.finished('plan', made=stamp(plan_file))
    if make_stills or stop_at_plan:
        film.place_cues(plan_file)
        print('look at:', film.stills(plan_file), flush=True)

    # a voice that gives another number than the script is never drawn without someone listening
    sure = read(plan_file).get('confirmed') or []
    doubt = plans.doubts(notes, sure)
    if doubt and not stop_at_plan:
        raise Stop(
            'The voice and the script seem to give different numbers',
            problems=doubt,
            next=f'listen to those moments. If the voice is right, fix script.txt; if the script is right: '
            f'python studio.py confirm "{project}" "{doubt[0]["script"] or doubt[0]["heard"]}"',
            files=dict(plan=str(plan_file), stills=str(project / 'stills.jpg')),
        )
    if stop_at_plan:
        return plan_file, []

    # 5 film
    return film.render(project)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('video', nargs='?')
    p.add_argument('-o', '--out', default='reel-out', help='project folder')
    p.add_argument(
        '--style', default='clean', help='a name from --styles, or a style.json from `studio.py style`'
    )
    p.add_argument('--script', help='text file with what should be said; numbers on screen must be in it')
    p.add_argument('--lang', help='language of the voice, such as hi or en; helps short clips')
    p.add_argument('--words', help='word times you already have: .json, .srt or .vtt')
    p.add_argument('--music', help='music to play under the voice')
    p.add_argument('--captions', choices=['auto', 'on', 'off'], default='auto')
    p.add_argument('--hindi-letters', action='store_true', help='keep Hindi in its own letters')
    p.add_argument('--no-cut', action='store_true', help='keep pauses and repeats')
    p.add_argument('--fit', action='store_true', help='show the whole wide picture over a blurred copy')
    p.add_argument('--stills', action='store_true', help='stop after the plan and the pictures')
    p.add_argument('--replan', action='store_true', help='write a new plan even if plan.json was edited')
    p.add_argument('--render', metavar='PROJECT', help='draw a project again')
    p.add_argument('--styles', action='store_true', help='list the looks')
    a = p.parse_args()
    if a.styles:
        for name, look in LOOKS.items():
            print(f"{name:11} {look['for']}")
        report.done(looks={k: v['for'] for k, v in LOOKS.items()})
        return 0
    if a.render:
        made, checks = film.render(a.render)
        project = Path(a.render)
    elif a.video:
        project = Path(a.out)
        made, checks = build(
            a.video,
            project,
            a.style,
            a.lang,
            a.words,
            a.script,
            a.music,
            roman=not a.hindi_letters,
            tight=not a.no_cut,
            stop_at_plan=a.stills,
            framing='fit' if a.fit else 'auto',
            captions=a.captions,
            replan=a.replan,
        )
    else:
        p.print_help()
        return 0
    if made.suffix == '.json':
        problems = film.validate(made)
        for q in problems:
            report.warn(report.line(q))
        report.done(
            files=dict(
                plan=made,
                stills=project / 'stills.jpg',
                brief=project / 'brief.json',
                words=project / 'words.json',
            ),
            problems=problems,
            next=f'look at stills.jpg, edit plan.json if needed, then: python studio.py render "{project}"',
        )
        return 0
    ok = report.done(
        files=dict(film=made), checks=checks, next=f'watch it, then: python studio.py finish "{project}"'
    )
    return 0 if ok else 1


if __name__ == '__main__':
    report.run(main)
