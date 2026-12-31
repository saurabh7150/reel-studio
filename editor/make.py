#!/usr/bin/env python3
"""A reel with no presenter, from a script.

  make.py script.txt -o PROJECT [--look bold] [--voice voice.mp3 | --voice elevenlabs:VOICE_ID] [--music desi]
  make.py PROJECT                 build it again after editing PROJECT/scenes.json
  make.py --looks                 list the looks

script.txt     what is said, one scene on each line
scenes.json    the same with what is seen in each scene; made for you the first time, then yours to edit
               (docs/scenes-format.md)

Steps, each kept so a second run is quick:
  1 scenes   pictures and background for each line -> scenes.json
  2 voice    your recording, ElevenLabs, or none; the script's spelling and numbers win
  3 cuts     each cut sits in the pause between two scenes, on a beat of the music
  4 film     plan.json, stills.jpg, check, draw, mix, check again
"""

import argparse
import difflib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parent / 'fx'), str(HERE.parent / 'sound')]
import brands  # noqa: E402
import scenes as drafts  # noqa: E402
import voice as speech  # noqa: E402
from common import ff, norm, pcm, probe  # noqa: E402
from hinglish import romanise  # noqa: E402

from core import film, report  # noqa: E402
from core import plan as plans  # noqa: E402
from core import people as characters  # noqa: E402
from core.amounts import find  # noqa: E402
from core.lock import clean, lock  # noqa: E402
from core.report import Stop  # noqa: E402
from core.steps import Steps, stamp  # noqa: E402

LOOKS = json.loads((HERE / 'looks.json').read_text(encoding='utf-8'))
TOP = {
    'look': 'name of the look',
    'voice': 'recording, "elevenlabs:VOICE_ID", or "none"',
    'voice_words': 'word times of the recording, if you have them, such as those from ElevenLabs; then nothing has to be heard',
    'music': 'style from `studio.py sounds`, a music file, or "none"',
    'lang': 'language of the voice, such as hi or en',
    'hero': 'paper person who appears most',
    'friend': 'second paper person',
    'place': 'one take through street, night, road or home, used when a script is turned into scenes',
    'captions': 'false for no captions, or [caption style, {options}]',
    'cuts': 'scene changes to take in turn',
    'sfx_level': 'loudness of the sound effects, 0 to 1',
    'music_level': 'loudness of the music, 0 to 1',
    'confirmed': 'numbers a person has checked',
    'assumed': 'numbers shown as an example that nobody says, such as ["10%"]; "example" must stand beside them',
    'opening': 'false lets the first scene build up slowly; left out, it is complete in the first frame',
    'people': 'your own paper characters, or a file with them; their names then work in "cast", "hero" and "friend"',
    'brand': 'brand.json with your logo, web address and small print; adds a tag and an end card',
    'scenes': 'the scenes',
    'note': 'anything you want to remember',
}
SCENE = {
    'say': 'words spoken in this scene',
    'speak': 'the same for the voice maker, if it needs other letters or [directions]',
    'bg': 'background effect',
    'bg_opts': 'options of the background',
    'show': 'effects in front of it',
    'cut': 'change into this scene, or "none" for a plain cut',
    'captions': 'false hides the captions in this scene',
    'drop': 'true: the music opens up here',
    'brand': 'true: the logo tag comes back in this scene',
    'note': 'anything you want to remember',
}
SHOW = {
    'fx': 'effect name',
    'on': 'spoken words of this scene that start it',
    'for': 'seconds it stays',
    'start': 'seconds from the start of the scene',
    'end': 'seconds from the start of the scene',
    'opts': 'options of the effect',
    'images': 'picture or folder',
    'sfx': 'sound effect name, or "" for none',
    'seed': 'number that changes the random details',
    'ready': 'seconds it is already along when it appears; 1.2 skips its entrance',
    'hold': 'true keeps it from fading out at the end',
    'note': 'anything you want to remember',
}
AHEAD = 1.2  # seconds after which entrances of effects are over
CUT_LENGTH = {'cut-flash': 0.4}  # the others take 0.7 s; the picture changes in their middle


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')


def neat(data):
    """The scene file as text that is easy to read and edit: one line for each effect."""
    one = lambda v: json.dumps(v, ensure_ascii=False)
    rows = [f'{one(k)}: {one(v)}' for k, v in data.items() if k != 'scenes']
    scenes = []
    for s in data['scenes']:
        parts = [f'{one(k)}: {one(v)}' for k, v in s.items() if k not in ('show', 'bg_opts', 'bg')]
        if s.get('bg'):
            parts.insert(
                1, f'"bg": {one(s["bg"])}' + (f', "bg_opts": {one(s["bg_opts"])}' if s.get('bg_opts') else '')
            )
        parts.append('"show": [' + ',\n            '.join(one(x) for x in s.get('show', [])) + ']')
        scenes.append('  {' + ',\n   '.join(parts) + '}')
    return '{\n ' + ',\n '.join(rows + ['"scenes": [\n' + ',\n'.join(scenes) + '\n ]']) + '\n}\n'


def look_named(name):
    if name not in LOOKS:
        raise Stop(f'No look called "{name}"', next='choose one: ' + ', '.join(LOOKS))
    return LOOKS[name]


# ---- 1 scenes ------------------------------------------------------------------------------------------------------
def read_scenes(source, look_name, settings):
    """The scene file as a dict, from scenes.json or made from a plain script."""
    text = Path(source).read_text(encoding='utf-8-sig')
    if Path(source).suffix.lower() == '.json':
        try:
            data = json.loads(text)
        except ValueError as e:
            raise Stop(f'{Path(source).name} is not valid JSON: {e}') from None
        if not isinstance(data, dict):
            data = dict(scenes=data)
    else:
        if not look_name:
            report.warn(
                f'no look was chosen, so this is bold; the others: {", ".join(k for k in LOOKS if k != "bold")}'
            )
        data = dict(look=look_name or 'bold')
        data.update({k: v for k, v in settings.items() if v is not None})
        look = look_named(data['look'])
        if data.get('place') and look.get('film'):
            raise Stop('The look film-paper has no travelling camera yet', next='choose --look paper')
        found = drafts.from_text(text, look, data.get('hero') or 'man', data.get('friend') or 'woman', data.get('place'))  # fmt: skip
        data['scenes'] = found
    if look_name:
        data['look'] = look_name
    data.setdefault('look', 'paper')
    data.update({k: v for k, v in settings.items() if v is not None})
    problems = []

    def known(where, keys, allowed):
        for k in keys:
            if k not in allowed:
                near = plans.nearest(k, allowed)
                problems.append(dict(where=where, problem=f'no setting "{k}"', fix=f'did you mean {near[0]}?' if near else 'it has: ' + ', '.join(allowed)))  # fmt: skip

    known(Path(source).name, data, TOP)
    if not data.get('scenes'):
        problems.append(
            dict(where=Path(source).name, problem='there are no scenes', fix='write at least one line')
        )
    for i, s in enumerate(data.get('scenes') or []):
        where = f'scene {i + 1}'
        if not isinstance(s, dict) or not str(s.get('say', '')).strip():
            problems.append(dict(where=where, problem='needs "say", the words spoken in it', fix=''))
            continue
        known(where, s, SCENE)
        show = s.get('show') or []
        s['show'] = [
            dict(fx=x) if isinstance(x, str) else x for x in (show if isinstance(show, list) else [show])
        ]
        for x in s['show']:
            if not isinstance(x, dict) or not x.get('fx'):
                problems.append(dict(where=where, problem='an entry of "show" needs "fx", the name of an effect', fix='{"fx": "tight-type", "opts": {"text": "..."}}'))  # fmt: skip
            else:
                known(f'{where}, {x["fx"]}', x, SHOW)
    if problems:
        raise Stop('The scene file has mistakes', problems=problems, next='see docs/scenes-format.md')
    return data


# ---- 2 voice -------------------------------------------------------------------------------------------------------
def scene_of_words(words, scenes):
    """Which scene each timed word belongs to. Words were already lined up with the script."""
    script = [(norm(w), i) for i, s in enumerate(scenes) for w in clean(s['say']).split() if norm(w)]
    said = [norm(w['w'].replace('*', '')) for w in words]
    found = {}
    for a, b, size in difflib.SequenceMatcher(
        None, said, [n for n, _ in script], False
    ).get_matching_blocks():
        found.update({a + k: script[b + k][1] for k in range(size)})
    missing = sorted(set(range(len(scenes))) - set(found.values()))
    out = []
    for k in range(len(words)):  # said, but not in the script: it stays with the scene before it
        out.append(found.get(k, out[-1] if out else 0))
    if missing:
        raise Stop(
            'Some scenes were not heard in the voice',
            problems=[dict(where=f'scene {i + 1}', problem=f"\"{scenes[i]['say']}\"", fix='say it, or take the scene out') for i in missing],
        )  # fmt: skip
    return out


def get_voice(data, project, steps):
    """-> (voice.wav or None, words with the script's spelling, notes)"""
    scenes = data['scenes']
    script = '\n'.join(s['say'] for s in scenes)
    (project / 'script.txt').write_text(script + '\n', encoding='utf-8')
    source = data.get('voice') or 'none'
    if source == 'none':
        return None, speech.silent([clean(s['say']) for s in scenes]), []
    out, heard = project / 'voice.wav', project / 'words-voice.json'
    file = None if source.startswith('elevenlabs') else (project / source).resolve()
    spoken = '\n\n'.join(s.get('speak') or s['say'] for s in scenes) if file is None else file
    asked = [source, spoken, data.get('lang'), data.get('voice_words')]
    raw, raw_words = file or project / 'voice-raw.mp3', project / 'words-raw.json'
    # speech from ElevenLabs costs credits, so it is kept as soon as it is there
    if file is None and steps.needed('speech', asked, [raw, raw_words]):
        raw_words.unlink(missing_ok=True)
        _, words = speech.elevenlabs(spoken, source.partition(':')[2], project, lang=data.get('lang'))
        if words:
            write(raw_words, dict(words=words))
        else:
            speech.recorded(raw, data.get('lang'), project)
        steps.finished('speech')
    said = clean(script)
    if steps.needed('voice', [*asked, raw, speech.says_twice(said)], [out, heard]):
        if file:
            raw_words.unlink(missing_ok=True)
            if data.get('voice_words'):
                write(raw_words, dict(words=speech.given(project / data['voice_words'])))
        words = speech.recorded(raw, data.get('lang'), project)
        write(heard, speech.tighten(raw, words, out, script=said))
        steps.finished('voice')
    words, notes = lock(json.loads(heard.read_text(encoding='utf-8')), script)
    write(project / 'script-check.json', notes)
    unclear = plans.doubts(notes, data.get('confirmed'))
    for n in notes:
        if n['kind'] != 'number' or n in unclear:
            report.warn(report.line(n))
    return out, words, notes


# ---- 3 cuts --------------------------------------------------------------------------------------------------------
def rough_cuts(words, owner, count, level=None):
    """(latest moment before, earliest moment after) for each change of scene. level: how loud the voice is."""
    gaps = []
    for i in range(1, count):
        k = owner.index(i)
        last, first = words[k - 1], words[k]
        gap = (last['e'], first['s'])
        if level is not None:
            gap = speech.pause_between(level, last, first)
        gaps.append(gap)
    return gaps


def place_cuts(gaps, beats, early=0.14):
    """A cut goes just before the first word of its scene, or on a beat when one is close by.

    early: seconds a beat may come before the pause; with a voice almost none, so no word is cut in two.
    """
    out = []
    for before, after in gaps:
        cut = max(min(after - 0.06, (before + after) / 2 + 0.1), before - 0.04)
        near = [b for b in beats if before - early <= b <= after + min(early, 0.05)]
        out.append(round(min(near, key=lambda b: abs(b - cut)) if near else cut, 3))
    return out


def get_music(data, project, seconds, gaps, drop):
    """Make or trim the music. -> (file name or None, facts about it)"""
    import music as beds

    want = data.get('music') or look_named(data['look'])['music']
    if want == 'none':
        return None, {}
    rough = [max(a - 0.04, b - 0.08) for a, b in gaps]
    out = project / 'music.wav'
    if want in beds.STYLES:
        return out.name, beds.write(out, want, seconds, rough, rough[drop - 1] if drop else None)
    file = (project / want).resolve()
    if not file.exists():
        raise Stop(f'No music called "{want}"', next='use a file, or one of: ' + ', '.join(beds.STYLES))
    from beats import beats

    length = probe(file)['dur']
    if 1 < length < seconds + 0.5:  # too short: play it again and again, and count the beats of the whole
        report.warn(f'{file.name} is only {length:.0f} s long, so it is repeated')
        whole = project / 'music-long.wav'
        ff('-stream_loop', '-1', '-i', file, '-t', f'{seconds + 2.5:.3f}', '-ar', '48000', whole)
        file, length = whole, seconds + 2.5
    found = beats(file)
    # start the music a little later, so that its beats meet the cuts
    import numpy as np

    b, c = np.array(found['beats']), np.array(rough or [0.0])
    best = (9, 0.0)
    for skip in np.arange(0, min(2.4, max(0, length - seconds) + 0.01), 0.01) if len(b) > 4 else [0.0]:
        off = np.abs((b - skip)[None] - c[:, None]).min(1)
        best = min(best, (float(np.minimum(off, 0.15).mean()), float(skip)))
    skip = best[1]
    ff('-ss', f'{skip:.3f}', '-i', file, '-t', f'{seconds:.3f}', '-ar', '48000', out)
    return out.name, dict(bpm=found['bpm'], beats=[round(float(t - skip), 3) for t in b if t >= skip])


def drop_scene(scenes, owner, words):
    """The scene where the music opens up: the one marked, else the first number in the middle part."""
    marked = [i for i, s in enumerate(scenes) if s.get('drop')]
    if marked:
        return marked[0]
    n = len(scenes)
    if n < 4:
        return 0
    middle = [i for i in range(1, n) if 0.25 < i / n < 0.75]
    big = [i for i in middle if any('number' in x['fx'] or x['fx'] in ('payoff-tag', 'milestone-counter', 'golden-slam', 'graph-peak') for x in scenes[i]['show'])]  # fmt: skip
    return (big or middle)[0]


# ---- 4 plan --------------------------------------------------------------------------------------------------------
def start_of(entry, words, begin, end, where):
    """An effect with "on" starts with those words, if they are said in this scene."""
    want = [norm(romanise(w)) for w in str(entry['on']).split() if norm(w)]
    heard = [norm(romanise(w['w'].replace('*', ''))) for w in words]
    for i in range(len(heard) - len(want) + 1):
        if want and heard[i : i + len(want)] == want:
            return max(begin + 0.02, min(words[i]['s'] - 0.15, end - 0.8))
    raise Stop(
        f'{where}: "{entry["on"]}" is not said in this scene',
        next='use words from its "say", or take "on" out',
    )


def amount_at(said, shown, after=0):
    """The place in the spoken words where this amount begins, however it is written: "₹1,90,500" is also
    heard in "1 lakh 90 hazaar 500"."""
    want = next(iter(find(shown)), None)
    if not want:
        return None
    text, starts = '', []
    for w in said:
        starts.append(len(text))
        text += w['w'].replace('*', '') + ' '
    for n in find(text):
        i = max(k for k, s in enumerate(starts) if s <= n.start)
        if i >= after and n.key == want.key:
            return i
    return None


def with_speech(x, said, begin):
    """Openings that answer themselves do so when the voice does."""
    opts = dict(x.get('opts') or {})
    heard = [norm(romanise(w['w'].replace('*', ''))) for w in said]

    def when(text, after=0):
        want = [norm(romanise(w)) for w in text.split() if norm(w)]
        for i in range(after, len(heard) - len(want) + 1):
            if want and heard[i : i + len(want)] == want:
                return i
        return None

    if x['fx'] == 'open-strike' and not opts.get('at'):
        i = when(str(opts.get('label', '')))
        if i:
            opts['at'] = f"{max(0.3, said[i]['s'] - begin - 0.4):.2f}"
    if x['fx'] in ('open-tear', 'open-months') and not opts.get('at'):
        i = amount_at(said, opts.get('to', ''))
        if i is not None:  # the picture changes just before the new amount is heard
            opts['at'] = f"{max(0.3, said[i]['s'] - begin - 0.35):.2f}"
    if x['fx'] == 'open-grow' and not opts.get('times'):
        found, i = [0.0], -1
        for item in str(opts.get('items', '')).split('|')[1:]:
            i = amount_at(said, item.split('::')[-1], i + 1)
            if i is None:
                return opts
            found.append(max(0.3, said[i]['s'] - begin - 0.3))
        opts['times'] = '|'.join(f'{t:.2f}' for t in found)
    if x['fx'] in ('open-chat', 'open-talk') and not opts.get('times'):
        found, i = [], -1
        items = [item.split('::') for item in str(opts.get('items', '')).split('|')]
        for item in items:
            text = item[1] if len(item) > 1 else item[0]
            at = when(text.replace('*', '').strip(), i + 1)
            if at is None and not (x['fx'] == 'open-chat' and item[0].strip() == 'note'):
                return opts
            i = i if at is None else at
            found.append(None if at is None else max(0, said[at]['s'] - begin - 0.1))
        if any(t is not None for t in found):
            for k in range(
                len(found) - 1, -1, -1
            ):  # a note that nobody says comes just before the next message
                if found[k] is None:
                    found[k] = max(0, found[k + 1] - 0.5) if k + 1 < len(found) else found[k - 1] + 0.5
            opts['times'] = '|'.join(f'{t:.2f}' for t in found)
    return opts


def chat_of(scene):
    """The chat, or the place, of a scene that shows nothing else, or None."""
    show = scene['show']
    alone = (
        len(show) == 1
        and show[0]['fx'] in ('open-chat', 'open-place')
        and not {'start', 'end', 'on', 'for'} & set(show[0])
    )
    return show[0] if alone else None


def go_on(entry, x, said, a, b):
    """The chat of the scene before goes on with the messages of this one, or the camera travels on to its spots."""

    def times(opts, start, end, said):
        many = len(str(opts['items']).split('|'))
        if entry['fx'] == 'open-place':  # the camera leaves where a cut would have been
            return [(end - start) * k / many for k in range(many)]
        told = with_speech(dict(fx='open-chat', opts={**opts, 'times': ''}), said, start).get('times')
        if told:
            return [float(t) for t in told.split('|')]
        return [0.15 + (end - start - 0.6) * k / many for k in range(many)]  # not said: shared out

    opts, start = entry['opts'], entry['start']
    if not opts.get('times'):
        opts['times'] = '|'.join(f'{t:.2f}' for t in times(opts, start, entry['end'], entry['said']))
    more = [t + a - start for t in times(x['opts'], a, b, said)]
    opts['times'] += '|' + '|'.join(f'{t:.2f}' for t in more)
    opts['items'] += '|' + str(x['opts']['items'])
    entry['end'] = round(b, 3)


def make_plan(data, words, owner, cuts, seconds, music, facts, voice, card=None, people=None):
    """card: (brand, when the end card starts), or None. people: your own characters"""
    look = look_named(data['look'])
    scenes = data['scenes']
    changes = data.get('cuts') or look['cuts']
    edges = [0.0] + cuts + [card[1] if card else seconds]
    ready = data.get('opening', True) is not False
    known = plans.effects()
    effects, over, hidden, info = [], [], [], []
    talk = None  # the chat that is open: (its entry, its options before the messages)
    for i, s in enumerate(scenes):
        a, b = edges[i], edges[i + 1]
        said = [w for w, o in zip(words, owner) if o == i]
        info.append(dict(say=s['say'], start=a, end=b))
        chat = chat_of(s)
        same = lambda x: {k: v for k, v in (x.get('opts') or {}).items() if k not in ('items', 'times')}
        if talk and chat and (chat['fx'], same(chat)) == talk[1] and s.get('cut') in (None, 'none'):
            go_on(talk[0], chat, said, a, b)
            next(e for e in reversed(effects) if e['fx'].startswith('bg-'))['end'] = b
            hidden.append((a, b))
            continue
        talk = None
        back = dict(fx=s.get('bg') or look.get('backs', [['bg-paper-rays', {}]])[0][0], start=a, end=b, opts=s.get('bg_opts') or {})  # fmt: skip
        if ready and not i:
            back['ready'] = AHEAD  # no curtain that still has to open in the first frame
        last = next((e for e in reversed(effects) if e['fx'].startswith('bg-')), None)
        if last and (last['fx'], last['opts']) == (back['fx'], back['opts']):
            last['end'] = b  # the same place goes on
        else:
            effects.append(back)
        cut = None
        if i:
            cut = s.get('cut') or (changes[(i - 1) % len(changes)] if last and last['end'] == a else None)
            if cut and cut != 'none':
                half = CUT_LENGTH.get(cut, 0.7) / 2
                colour = look['colors'][(i - 1) % len(look['colors'])]
                over.append(dict(fx=cut, start=round(a - half, 3), end=round(min(seconds, a + half), 3), opts=dict(color='#ffffff' if cut == 'cut-flash' else colour)))  # fmt: skip
        whole = any(x['fx'].startswith('open-') for x in s['show'])  # there at once, so nothing blank shows
        t = a + (0.1 if cut and cut != 'none' and not whole else 0.0)
        for k, x in enumerate(s['show']):
            x = dict(x)
            if voice or x['fx'] == 'open-talk':
                x['opts'] = with_speech(x, said, a)
            start = start_of(x, said, a, b, f'scene {i + 1}, {x["fx"]}') if x.get('on') else t
            if isinstance(x.get('start'), (int, float)):
                start = a + x['start']  # inside a scene file, times count from the start of the scene
            end = min(b, start + float(x['for'])) if x.get('for') else b
            if isinstance(x.get('end'), (int, float)):
                end = min(b, a + x['end'])
            entry = dict(fx=x['fx'], start=round(start, 3), end=round(end, 3), opts=x.get('opts') or {})
            entry.update(
                {key: x[key] for key in ('images', 'sfx', 'seed', 'hold', 'ready', 'note') if key in x}
            )
            if ready and start < 0.05 and not x['fx'].startswith('open-'):
                entry.setdefault('ready', AHEAD)
            if end >= b - 0.01:
                entry.setdefault('hold', True)  # stay until the cut covers it
            if k and 'sfx' not in entry and abs(start - t) < 0.3:
                entry['sfx'] = ''  # two things landing together make one sound
            effects.append(entry)
            if chat:
                entry['opts'] = dict(entry['opts'])
                entry['said'] = said
                talk = (entry, (chat['fx'], same(chat)))
            t = max(t, start) + 0.15
        if s.get('captions') is False or any(
            x['fx'] in look.get('own_words', []) or x['fx'].startswith('open-') for x in s['show']
        ):
            hidden.append((a, b))
    for e in effects:
        e.pop('said', None)
    style = data.get('captions', look['caption'])
    if style:
        style = look['caption'] if style is True else [style, {}] if isinstance(style, str) else style
        for a, b in zip(edges, edges[1:]):  # one for each scene, so no caption stays over the cut
            if (a, b) not in hidden:
                effects.append(dict(fx=style[0], start=round(a, 3), end=round(b, 3), opts=style[1]))
    if card:
        sender, at = card
        change = changes[(len(scenes) - 1) % len(changes)]
        half = CUT_LENGTH.get(change, 0.7) / 2
        effects += brands.effects(sender, scenes, edges, at, seconds)
        over.append(dict(fx=change, start=round(at - half, 3), end=round(at + half, 3), opts=dict(color='#ffffff' if change == 'cut-flash' else look['colors'][0])))  # fmt: skip
        info.append(dict(say='', start=at, end=seconds))
    plan = dict(
        words='words.json',
        duration=seconds,
        audio='mix.wav',
        style=data['look'],
        script='script.txt',
        sfx_level=data.get('sfx_level', look['sfx']),
        scenes=info,
        effects=effects + over,
    )
    if voice:
        plan['voice'] = voice.name
    if music:
        plan.update(music=music, beats=facts.get('beats', []))
        if data.get('music_level') is not None:
            plan['music_level'] = data['music_level']
    if look.get('film'):
        plan['film'] = True
    if people:
        plan['people'] = people
    for key in ('confirmed', 'assumed'):
        if data.get(key):
            plan[key] = data[key]
    unknown = [e['fx'] for e in plan['effects'] if e['fx'] not in known]
    if unknown:
        raise Stop(
            f'No effect called "{unknown[0]}"',
            next=f"closest: {', '.join(plans.nearest(unknown[0], known))}; search with: python studio.py effects WORD",
        )
    return plan


def plan_again(data, project, timing):
    """The plan for changed scenes with the voice, cuts and music that are already there."""
    words = json.loads((Path(project) / 'words.json').read_text(encoding='utf-8'))
    voice = Path(project) / 'voice.wav' if timing['voice'] else None
    sender = brands.load(data.get('brand'), project)
    return make_plan(data, words, timing['owner'], timing['cuts'], timing['seconds'], timing['music'], dict(beats=timing['beats']), voice, (sender, timing['card']) if sender else None, characters.load(data.get('people'), project))  # fmt: skip


def build(source, project, look=None, stop_at_plan=False, draft=False, **settings):
    """Make the project. Returns (path, checks): the plan with stop_at_plan, else the film."""
    source, project = Path(source), Path(project).resolve()
    if source.is_dir():
        source = source / 'scenes.json'
    if not source.exists():
        raise Stop(f'No script at {source}')
    project.mkdir(parents=True, exist_ok=True)
    keep = project / 'scenes.json'
    if source.suffix.lower() != '.json' and keep.exists():
        old = project / 'scenes-before.json'
        shutil.copyfile(keep, old)
        report.warn(f'a new scenes.json was made from the script; the old one is {old.name}')
    for name in (
        'voice',
        'voice_words',
        'music',
        'brand',
        'people',
    ):  # files are named from where the person is, or from the scene file
        value = settings.get(name)
        if value and Path(value).is_file():
            settings[name] = str(Path(value).resolve())
    data = read_scenes(source, look, settings)
    if source.resolve().parent != project:
        for name in ('voice', 'voice_words', 'music', 'brand', 'people'):
            near = source.resolve().parent / str(data.get(name))
            if data.get(name) and near.is_file():
                data[name] = str(near)
    look_named(data['look'])
    named = data.get('voice') or 'none'
    if named != 'none' and not named.startswith('elevenlabs') and not (project / named).is_file():
        raise Stop(f'No voice file at {named}', next='give a recording, elevenlabs:VOICE_ID, or none')
    keep.write_text(neat(data), encoding='utf-8')
    steps = Steps(project)
    voice, words, notes = get_voice(data, project, steps)
    scenes = data['scenes']
    owner = scene_of_words(words, scenes)
    end = speech.ends_at(voice, words) if voice else words[-1]['e']
    gaps = rough_cuts(words, owner, len(scenes), speech.level(pcm(voice)) if voice else None)
    sender = brands.load(data.get('brand'), project)
    people = characters.load(data.get('people'), project)
    if sender:  # the end card follows as one more scene
        gaps.append((end, end + 0.5))
        seconds = round((end + 0.35 + sender['seconds']) * 30) / 30
    else:
        seconds = round((end + (0.75 if voice else 0.9)) * 30) / 30
    music, facts = get_music(data, project, seconds, gaps, drop_scene(scenes, owner, words))
    cuts = place_cuts(gaps, facts.get('beats', []), 0.03 if voice else 0.14)
    card = cuts.pop() if sender else None
    words = [dict(w, w=romanise(w['w'])) for w in words]
    for i in range(len(words)):  # captions never run from one scene into the next
        if i + 1 == len(words) or owner[i + 1] != owner[i]:
            words[i]['last'] = True
    write(project / 'words.json', words)
    plan = make_plan(
        data, words, owner, cuts, seconds, music, facts, voice, (sender, card) if sender else None, people
    )
    write(project / 'timing.json', dict(owner=owner, cuts=cuts, seconds=seconds, card=card, music=music, beats=facts.get('beats', []), voice=bool(voice)))  # fmt: skip
    plan_file = project / 'plan.json'
    by_hand = plan_file.exists() and steps.note('plan', 'made') not in (None, stamp(plan_file))
    if by_hand and plan_file.read_text(encoding='utf-8') != json.dumps(plan, ensure_ascii=False, indent=1):
        shutil.copyfile(plan_file, project / 'plan-edited.json')
        report.warn(
            'plan.json was changed by hand or in the preview, and is now made again from scenes.json; '
            f'your version is kept (draw it with: python studio.py render "{project / "plan-edited.json"}")'
        )
    write(plan_file, plan)
    steps.finished('plan', made=stamp(plan_file))
    on_beat = sum(any(abs(c - b) < 0.02 for b in facts.get('beats', [])) for c in cuts)
    print(f"{len(scenes)} scenes, {seconds:.1f} s, {on_beat} of {len(cuts)} cuts on a beat", flush=True)
    short = [i for i, (a, b) in enumerate(zip([0.0] + cuts, cuts + [card or seconds])) if b - a < 0.9]
    for i in short:
        report.warn(f'scene {i + 1} is under a second long; join it with its neighbour')
    print('look at:', film.stills(plan_file), flush=True)
    doubt = plans.doubts(notes, data.get('confirmed'))
    if doubt and not stop_at_plan:
        raise Stop(
            'The voice and the script seem to give different numbers',
            problems=doubt,
            next='listen to those moments. If the voice is right, change "say" in scenes.json; if the script is right: '
            f'python studio.py confirm "{project}" "{doubt[0]["script"] or doubt[0]["heard"]}"',
            files=dict(scenes=str(keep), stills=str(project / 'stills.jpg')),
        )
    if stop_at_plan:
        return plan_file, []
    return film.render(project, draft=draft)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('script', nargs='?', help='script.txt, scenes.json, or a project folder')
    p.add_argument('-o', '--out', help='project folder')
    p.add_argument('--look', help='a name from --looks')
    p.add_argument('--voice', help='a recording, elevenlabs:VOICE_ID, or none')
    p.add_argument(
        '--voice-words',
        help='word times of the recording, if you have them (JSON from ElevenLabs or [{w, s, e}])',
    )
    p.add_argument('--lang', help='language of the voice, such as hi or en')
    p.add_argument('--music', help='a style from `studio.py sounds`, a file, or none')
    p.add_argument('--brand', help='brand.json: logo, web address and small print, see docs/brand.md')
    p.add_argument(
        '--hero',
        help='paper person who appears most: man, woman, boy, girl, uncle, lady ... or one of your own',
    )
    p.add_argument('--friend', help='the second person')
    p.add_argument('--people', help='people.json: your own characters, see docs/characters.md')
    p.add_argument('--place', choices=['street', 'night', 'road', 'home'], help='one take: the camera travels through this place, the people walk along')  # fmt: skip
    p.add_argument('--stills', action='store_true', help='stop after the plan and the pictures')
    p.add_argument('--draft', action='store_true', help='half size and quick, to judge timing')
    p.add_argument('--looks', action='store_true', help='list the looks')
    a = p.parse_args()
    if a.looks:
        for name, look in LOOKS.items():
            print(f"{name:8} {look['for']}")
        report.done(looks={k: v['for'] for k, v in LOOKS.items()})
        return 0
    if not a.script:
        p.print_help()
        return 0
    source = Path(a.script)
    if a.out:
        project = Path(a.out)
    elif source.is_dir() or source.name == 'scenes.json':  # a project that is built again stays where it is
        project = source if source.is_dir() else source.parent
    else:
        project = Path('make-out')
    made, checks = build(source, project, a.look, a.stills, a.draft, voice=a.voice, voice_words=a.voice_words, lang=a.lang, music=a.music, hero=a.hero, friend=a.friend, brand=a.brand, people=a.people, place=a.place)  # fmt: skip
    files = dict(scenes=project / 'scenes.json', plan=project / 'plan.json', stills=project / 'stills.jpg')
    if a.stills:
        problems = film.validate(made)
        for q in problems:
            report.warn(report.line(q))
        report.done(
            files=files,
            problems=problems,
            next=f'look at stills.jpg, edit scenes.json if needed, then: python studio.py make "{project}"',
        )
        return 0
    ok = report.done(
        files=dict(film=made, **files),
        checks=checks,
        next=(
            f'watch it, then the full film: python studio.py make "{project}"'
            if a.draft
            else f'watch it, then: python studio.py finish "{project}"'
        ),
    )
    return 0 if ok else 1


if __name__ == '__main__':
    report.run(main)
