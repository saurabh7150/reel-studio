"""A reel from a script: scenes, voice, cuts and the plan. No Chrome and no speech model are needed here."""

import json
import subprocess
import sys

import numpy as np
import pytest
from conftest import SR, say, tones, write_sound

import make
import scenes
import voice
from common import pcm, probe
from core import film
from core import plan as plans
from core.report import Stop

LOOKS = make.LOOKS
SCRIPT = """Subah ki chai roz ek jaisi kyun lagti hai?
Chai mein pehle adrak daalo, phir patti.
Doodh sirf 3 minute ubaalo, zyada nahi!
Kal subah try karo, farak dikhega!"""


# ---- scenes from a script ----
def test_one_line_is_one_scene():
    assert scenes.split_script(SCRIPT) == SCRIPT.split('\n')


def test_a_block_is_split_at_sentence_ends_and_long_lines_at_a_comma():
    assert scenes.split_script('Ruko zara dost! Yeh suno abhi. Phir batao mujhe.') == [
        'Ruko zara dost!',
        'Yeh suno abhi.',
        'Phir batao mujhe.',
    ]
    long = 'Pehle paani garam karo dheere dheere, phir usme patti aur cheeni daalo aur ruko zara'
    parts = scenes.split_script(f'Ek do shabd.\nDusri line yahan.\n{long}')
    assert parts[2].endswith('dheere,') and ' '.join(parts[2:]) == long


def test_labels_and_directions_are_never_shown():
    text = (
        'Scene 1: Ruko! [excited] Yeh suno.\nVO: Chai mein (music) adrak daalo.\n3. Bas ho gaya.\n...\n# note'
    )
    made = scenes.from_text(text, LOOKS['paper'])
    assert [s['say'] for s in made] == ['Ruko! Yeh suno.', 'Chai mein adrak daalo.', 'Bas ho gaya.']
    assert made[0]['speak'] == 'Ruko! [excited] Yeh suno.' and 'speak' not in made[1]
    assert 'EXCITED' not in json.dumps(made[0]['show'])


@pytest.mark.parametrize(
    'line, kind',
    [
        ('Doodh sirf 3 minute ubaalo', 'number'),
        ('Photo, script aur time', 'list'),
        ('Yeh kaise hota hai?', 'question'),
        ('Alarm mat lagao', 'neg'),
        ('Phir patti daalo dheere', 'key'),
    ],
)
def test_the_kind_of_a_scene(line, kind):
    assert scenes.kind_of(line, 2, 5)[0] == kind


def test_a_long_question_fits_its_bubble():
    assert scenes.asked('Paani garam hai, aur chai ki patti kahan hai?') == 'Chai ki patti kahan hai?'
    long = scenes.asked('Kya aap jaante hain ki chai mein sabse pehle kaunsi cheez daalni chahiye?')
    assert len(long) <= 43 and long.endswith('daalni chahiye?')


@pytest.mark.parametrize('name', LOOKS)
def test_every_look_makes_a_clean_plan(tmp_path, monkeypatch, name):
    monkeypatch.setattr(film, 'stills', lambda *a: 'stills.jpg')
    text = SCRIPT + '\nTeen cheezein: adrak, elaichi, patti.\nGarmi mein mat piyo.\nBas itna hi.'
    (tmp_path / 's.txt').write_text(text, encoding='utf-8')
    plan_file, _ = make.build(tmp_path / 's.txt', tmp_path / 'p', name, True, music='none')
    assert plans.split(plans.check(plan_file))[0] == []


# ---- the scene file ----
def test_neat_keeps_everything():
    data = dict(look='bold', music='none', scenes=scenes.from_text(SCRIPT, LOOKS['bold']))
    data['scenes'][0].update(note='नोट', cut='none', drop=True, bg_opts=dict(color='#fff'))
    assert json.loads(make.neat(data)) == data


@pytest.mark.parametrize(
    'data, words',
    [
        (dict(musik='desi', scenes=[dict(say='Chai')]), 'did you mean music'),
        (dict(scenes=[dict(say='Chai', shw=[])]), 'did you mean show'),
        (dict(scenes=[dict(say='Chai', show=[dict(fx='tight-type', opt={})])]), 'did you mean opts'),
        (dict(scenes=[dict(say='Chai', show=[dict(opts={})])]), 'needs "fx"'),
        (dict(scenes=[dict(bg='bg-sunset')]), 'needs "say"'),
        (dict(scenes=[]), 'no scenes'),
    ],
)
def test_mistakes_in_the_scene_file(tmp_path, data, words):
    f = tmp_path / 'scenes.json'
    f.write_text(json.dumps(data), encoding='utf-8')
    with pytest.raises(Stop) as stop:
        make.read_scenes(f, None, {})
    assert words in ' '.join(f"{p['problem']} {p['fix']}" for p in stop.value.problems)


def test_an_unknown_effect_or_look_is_named(tmp_path):
    f = tmp_path / 'scenes.json'
    f.write_text(json.dumps(dict(music='none', scenes=[dict(say='Chai piyo', show=['tigt-type'])])))
    with pytest.raises(Stop, match='tigt-type') as stop:
        make.build(f, tmp_path, stop_at_plan=True)
    assert 'tight-type' in stop.value.next
    with pytest.raises(Stop, match='nope'):
        make.build(f, tmp_path, 'nope', stop_at_plan=True)


# ---- words, scenes and cuts ----
def timed(text, gap=0.4):
    return [dict(w=w, s=round(i * gap, 2), e=round(i * gap + 0.3, 2)) for i, w in enumerate(text.split())]


def test_each_word_finds_its_scene():
    parts = [dict(say='Chai banao abhi.'), dict(say='Phir chai piyo!')]
    assert make.scene_of_words(timed('chai banao abhi phir chai piyo'), parts) == [0, 0, 0, 1, 1, 1]
    # "phir" is said once more than written; it must not pull the next words into the wrong scene
    assert make.scene_of_words(timed('chai phir banao abhi phir chai piyo'), parts) == [0, 0, 0, 0, 1, 1, 1]


def test_a_scene_that_is_not_said_stops():
    parts = [dict(say='Chai banao abhi.'), dict(say='Doodh ubaalo.')]
    with pytest.raises(Stop) as stop:
        make.scene_of_words(timed('chai banao abhi'), parts)
    assert stop.value.problems[0]['where'] == 'scene 2'


def test_cuts_take_a_beat_that_is_close_and_stay_in_the_pause():
    gaps = [(2.0, 2.4), (5.0, 5.4)]
    assert make.place_cuts(gaps, []) == [2.3, 5.3]
    assert make.place_cuts(gaps, [2.1, 4.9, 5.8]) == [2.1, 4.9]
    assert make.place_cuts(gaps, [2.1, 4.9, 5.8], early=0.03) == [2.1, 5.3]


def test_an_effect_starts_with_its_words():
    words = timed('chai mein adrak daalo', 0.5)
    start = lambda on, end=4: make.start_of(dict(fx='x', on=on), words, 0, end, 'scene 1')
    assert start('adrak daalo') == pytest.approx(0.85)
    assert start('chai') == 0.02
    assert start('daalo', 0.5) == 0.02  # a scene too short for it still starts inside the scene
    with pytest.raises(Stop, match='elaichi'):
        start('elaichi')


# ---- the voice ----
def test_letters_become_words_and_directions_are_not_spoken():
    x, alignment = say('Haan! [laughs] Chai 10 rupaye - bas.')
    assert [w['w'] for w in voice.words_from_letters(alignment)] == ['Haan!', 'Chai', '10', 'rupaye', 'bas.']


def loud_seconds(x):
    return voice.loud(voice.level(x)).sum() / 100


def test_tighten_shortens_pauses_and_keeps_every_word(tmp_path):
    x, alignment = say('Pehla shabd yahan. Dusra shabd wahan. Teesra bhi.', pause=1.6)
    raw = write_sound(tmp_path / 'raw.wav', x)
    words = voice.words_from_letters(alignment)
    words[3]['s'] -= 0.9  # listening often puts the start of a word far into the pause before it
    out = voice.tighten(raw, words, tmp_path / 'out.wav')
    y = pcm(tmp_path / 'out.wav')
    assert [w['w'] for w in out] == [w['w'] for w in words]
    assert loud_seconds(y) == pytest.approx(loud_seconds(x), abs=0.06)
    pauses = voice.quiet_parts(voice.loud(voice.level(y)), 0, len(y) / SR, 0.16)
    assert pauses and all(b - a <= 0.5 for a, b in pauses)
    assert any(abs(out[3]['s'] - b) < 0.05 for a, b in pauses)  # and the word now starts where it is heard


def test_tighten_drops_a_false_start_but_not_a_repeat_from_the_script(tmp_path):
    text = 'chai mein adrak um chai mein adrak daalo'.split()
    words = [dict(w=w, s=0.5 * i + 0.1, e=0.5 * i + 0.4) for i, w in enumerate(text)]
    raw = write_sound(tmp_path / 'raw.wav', tones(words, 4.4))
    kept = lambda script: ' '.join(
        w['w'] for w in voice.tighten(raw, words, tmp_path / 'o.wav', script=script)
    )
    assert kept('Chai mein adrak daalo') == 'chai mein adrak daalo'
    assert kept('Chai mein adrak, chai mein adrak daalo') == 'chai mein adrak chai mein adrak daalo'


def test_the_pause_is_found_even_with_music_under_the_voice():
    words = [dict(w='ek', s=0.0, e=1.0), dict(w='do', s=1.0, e=2.0)]
    t = np.arange(2 * SR) / SR
    x = 0.3 * np.sin(1200 * t) * ((t < 0.93) | (t > 1.08)) + 0.08 * np.sin(2500 * t)
    a, b = voice.pause_between(voice.level(x), *words)
    assert 0.9 < a < b < 1.1


def project(tmp_path, monkeypatch, text=SCRIPT, **settings):
    monkeypatch.setattr(film, 'stills', lambda *a: 'stills.jpg')
    (tmp_path / 's.txt').write_text(text, encoding='utf-8')
    return make.build(tmp_path / 's.txt', tmp_path / 'p', 'bold', True, **settings)[0]


def read(f):
    return json.loads(f.read_text(encoding='utf-8'))


def test_a_reel_with_elevenlabs(tmp_path, monkeypatch, service):
    text = SCRIPT.replace('Doodh', '[softly] Doodh')
    plan_file = project(tmp_path, monkeypatch, text, voice='elevenlabs:abc', lang='hi', music='none')
    asked = service.asked[0]
    assert asked['key'] == 'test-key' and asked['language_code'] == 'hi' and '[softly] Doodh' in asked['text']
    plan = read(plan_file)
    assert plan['voice'] == 'voice.wav' and 'softly' not in plan_file.read_text(encoding='utf-8')
    is_loud = voice.loud(voice.level(pcm(plan_file.parent / 'voice.wav')))
    for s in plan['scenes'][1:]:  # no cut inside a word
        assert not is_loud[int((s['start'] - 0.02) * 100) : int(s['start'] * 100)].any()
    make.build(plan_file.parent, plan_file.parent, stop_at_plan=True)
    assert len(service.asked) == 1  # a second run does not pay again


@pytest.mark.parametrize(
    'name, problem, fix',
    [
        ('wrong-key', 'does not accept the key', 'ELEVENLABS_API_KEY'),
        ('no-credits', 'too few credits', 'add credits'),
        ('no-voice', 'no such voice', 'voice id'),
        ('odd-field', 'error 422', '--voice voice.mp3'),
        ('broken', 'fault on its side', 'wait'),
        ('no-sound', 'without sound', 'again'),
        ('', 'Which ElevenLabs voice', 'VOICE_ID'),
    ],
)
def test_elevenlabs_says_no(tmp_path, service, name, problem, fix):
    with pytest.raises(Stop, match=problem) as stop:
        voice.elevenlabs('Chai', name, tmp_path)
    assert fix in stop.value.next and '{' not in str(stop.value)


def test_no_key_and_no_connection(tmp_path, monkeypatch, service):
    monkeypatch.setattr(voice, 'API', 'http://127.0.0.1:1')
    with pytest.raises(Stop, match='could not be reached'):
        voice.elevenlabs('Chai', 'abc', tmp_path)
    monkeypatch.delenv('ELEVENLABS_API_KEY')
    monkeypatch.setattr(voice, 'ROOT', tmp_path)
    with pytest.raises(Stop, match='No ElevenLabs key') as stop:
        voice.elevenlabs('Chai', 'abc', tmp_path)
    assert '.env' in stop.value.next and '--voice' in stop.value.next
    (tmp_path / '.env').write_text('ELEVENLABS_API_KEY = "abc"\n')
    assert voice.secret('ELEVENLABS_API_KEY') == 'abc'


def test_a_recording_uses_the_scripts_spelling(tmp_path, monkeypatch):
    heard = SCRIPT.replace('zyada', 'jyada').replace('Chai mein', 'chay me').replace('farak', 'farq')
    x, alignment = say(heard)
    write_sound(tmp_path / 'me.wav', x)
    words = voice.words_from_letters(alignment)
    monkeypatch.setattr(voice, 'transcribe', lambda *a, **k: dict(words=words))
    plan_file = project(tmp_path, monkeypatch, voice=str(tmp_path / 'me.wav'), music='none')
    shown = [w['w'] for w in read(plan_file.parent / 'words.json')]
    assert ' '.join(shown) == ' '.join(SCRIPT.split())


@pytest.mark.parametrize('name', ['voice', 'music'])
def test_wrong_files_are_named(tmp_path, monkeypatch, name):
    with pytest.raises(Stop, match='nowhere.mp3'):
        project(tmp_path, monkeypatch, **{'music': 'none', name: 'nowhere.mp3'})
    (tmp_path / 'text.mp3').write_text('no sound here')
    with pytest.raises((Stop, SystemExit), match='text.mp3 cannot be opened'):
        project(tmp_path, monkeypatch, **{'music': 'none', name: str(tmp_path / 'text.mp3')})


def test_short_music_is_repeated_and_cuts_land_on_it(tmp_path, monkeypatch):
    t = np.arange(8 * SR) / SR
    clicks = np.sin(2 * np.pi * 90 * t) * np.exp(-(t % 0.5) * 18)  # 120 beats a minute, 8 seconds
    write_sound(tmp_path / 'bed.wav', clicks)
    plan_file = project(tmp_path, monkeypatch, music=str(tmp_path / 'bed.wav'))
    plan = read(plan_file)
    assert plan['duration'] > 9
    assert probe(plan_file.parent / 'music.wav')['dur'] == pytest.approx(plan['duration'], abs=0.05)
    on_beat = [min(abs(s['start'] - b) for b in plan['beats']) < 0.01 for s in plan['scenes'][1:]]
    assert sum(on_beat) >= 2


# ---- edits by hand, and numbers ----
def test_a_plan_edited_by_hand_is_kept(tmp_path, monkeypatch, capsys):
    plan_file = project(tmp_path, monkeypatch, music='none')
    folder = plan_file.parent
    again = lambda: make.build(folder, folder, stop_at_plan=True)
    again()
    assert not (folder / 'plan-edited.json').exists()
    film.confirm(folder, ['4 minute'])  # what the studio itself writes is not an edit
    again()
    assert not (folder / 'plan-edited.json').exists()
    assert read(plan_file)['confirmed'] == ['4 minute']
    plan_file.write_text(json.dumps(dict(read(plan_file), note='mine')), encoding='utf-8')
    capsys.readouterr()
    again()
    assert read(folder / 'plan-edited.json')['note'] == 'mine'
    assert 'changed by hand' in capsys.readouterr().err


def drawn(monkeypatch):
    """Notes what would be drawn, without drawing it."""
    calls = []
    monkeypatch.setattr(film, 'layout', lambda f: [])
    monkeypatch.setattr(film, 'sound', lambda f: calls.append('sound'))
    monkeypatch.setattr(film, 'run', lambda *a: calls.append('film'))
    monkeypatch.setattr(film, 'check_film', lambda *a, **k: [])
    return calls


def test_a_wrong_number_on_screen_stops_the_film(tmp_path, monkeypatch):
    plan_file = project(tmp_path, monkeypatch, music='none')
    calls = drawn(monkeypatch)
    plan = read(plan_file)
    entry = next(e for e in plan['effects'] if '3' in str(e['opts'].get('text')))
    entry['opts']['text'] = '8 minute'
    plan_file.write_text(json.dumps(plan), encoding='utf-8')
    with pytest.raises(Stop, match='number') as stop:
        film.render(plan_file.parent)
    assert '"8"' in stop.value.problems[0]['problem'] and calls == []
    film.confirm(plan_file.parent, ['8 minute'])
    film.render(plan_file.parent)
    assert calls == ['sound', 'film']


def test_a_voice_with_another_number_stops_the_film(tmp_path, monkeypatch):
    x, alignment = say(SCRIPT.replace('3 minute', '5 minute'))
    write_sound(tmp_path / 'me.wav', x)
    words = voice.words_from_letters(alignment)
    monkeypatch.setattr(voice, 'transcribe', lambda *a, **k: dict(words=words))
    plan_file = project(tmp_path, monkeypatch, voice=str(tmp_path / 'me.wav'), music='none')
    calls = drawn(monkeypatch)
    folder = plan_file.parent
    with pytest.raises(Stop, match='number'):
        film.render(folder)
    with pytest.raises(Stop, match='different numbers'):
        make.build(folder, folder)
    assert calls == []
    film.confirm(folder, ['3 minute'])
    make.build(folder, folder)
    assert calls == ['sound', 'film']


def test_the_silent_stand_in_has_a_rest_between_scenes():
    words = voice.silent(['ek do teen', 'chaar paanch'])
    assert all(a['e'] <= b['s'] for a, b in zip(words, words[1:]))
    assert words[3]['s'] - words[2]['e'] > 0.28


def test_a_broken_command_line_is_one_sentence(tmp_path):
    r = subprocess.run(
        [sys.executable, str(make.HERE.parent / 'studio.py'), 'make', 'nothing.txt', '--json'],
        cwd=tmp_path,
        capture_output=True,
        encoding='utf-8',
    )
    answer = json.loads(r.stdout)
    assert not answer['ok'] and 'No script at' in answer['error'] and r.returncode == 2


def test_no_caption_runs_over_a_cut(tmp_path):
    """Each scene has its own caption entry, so the last words of a scene go away with it."""
    script = tmp_path / 's.txt'
    script.write_text('The kettle is *old*.\nIt still works every day.\nKeep the good things.\n')
    plan_file, _ = make.build(script, tmp_path / 'p', 'paper', stop_at_plan=True, music='none')
    plan = json.loads(plan_file.read_text())
    captions = [e for e in plan['effects'] if e['fx'].startswith('cap-')]
    edges = {s['start'] for s in plan['scenes']} | {plan['scenes'][-1]['end']}
    assert captions and all(e['start'] in edges and e['end'] in edges for e in captions)
    assert all(sum(s['start'] < e['end'] and s['end'] > e['start'] for s in plan['scenes']) == 1 for e in captions)


def test_skills_copy_is_current():
    from core import skills

    assert skills.sync(check=True) == []


def test_stars_around_two_words_mark_both():
    from core.lock import clean

    assert clean('It comes from *all sides*. *Now* look') == 'It comes from *all* *sides*. *Now* look'
    assert clean('*one* and *two*') == '*one* and *two*'


def test_stars_in_the_script_stay_in_the_captions(tmp_path, monkeypatch):
    monkeypatch.setattr(film, 'stills', lambda *a: 'stills.jpg')
    (tmp_path / 's.txt').write_text(
        'Why is it blue?\nLight comes from *all sides* here.\nTell a friend today.', encoding='utf-8'
    )
    make.build(tmp_path / 's.txt', tmp_path / 'p', 'class', True, music='none')
    words = (tmp_path / 'p' / 'words.json').read_text(encoding='utf-8')
    assert '"*all*"' in words and '"*sides*"' in words
