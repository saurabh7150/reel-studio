"""The first seconds: openings that are complete in frame one, the check that measures them, the brand and the mix."""

import json
import subprocess
import sys

import cv2
import numpy as np
import pytest
from conftest import ROOT, chrome, say, write_sound

import brands
import hookcheck
import make
import mix
import openings
import voice
from core import film
from core.lock import lock
from core.report import Stop

LOOKS = make.LOOKS
SCRIPT = 'My coffee was cold. Again?\nA cup loses 20 degrees in 10 minutes.\nWarm the cup first. That is all.'


def names(line, look='bold'):
    return [o['name'] for o in openings.options(line, LOOKS[look])]


def build(tmp_path, monkeypatch, text=SCRIPT, look='bold', **settings):
    monkeypatch.setattr(film, 'stills', lambda *a: 'stills.jpg')
    (tmp_path / 's.txt').write_text(text, encoding='utf-8')
    file = make.build(tmp_path / 's.txt', tmp_path / 'p', look, True, music='none', **settings)[0]
    return file.parent, json.loads(file.read_text(encoding='utf-8'))


# ---- which openings fit a line ----
@pytest.mark.parametrize(
    'line, name',
    [
        ('A cup loses 20 percent of its heat', 'number'),
        ('Zero down payment! Wah, free? Arre nahi, ruk!', 'chat'),
        ('Drink 8 glasses a day. Not true.', 'crossed out'),
        ('Buy it or rent it?', 'two sides'),
        ('My coffee was cold', 'one thing'),
    ],
)
def test_a_line_gets_the_openings_that_fit(line, name):
    assert name in names(line)


def test_a_time_of_day_is_no_big_number():
    assert 'number' not in names('Wake up at 9 am every day')


def test_a_headline_is_short_and_marks_its_punch():
    assert openings.headline('My coffee was cold. Again?') == 'My coffee was cold. *Again?*'
    long = openings.headline('Yesterday I walked all the way to the market because the price of rice went up')
    assert len(long.split()) <= 9 and '*' in long
    assert openings.headline('Keep *my* stars') == 'Keep *my* stars'


@pytest.mark.parametrize('look', [k for k, v in LOOKS.items() if not v.get('film')])
def test_the_first_scene_is_there_in_frame_one(tmp_path, monkeypatch, look):
    folder, plan = build(tmp_path, monkeypatch, look=look)
    first = [e for e in plan['effects'] if e['start'] == 0]
    assert any(e['fx'].startswith('open-') for e in first)
    assert all(e.get('ready') for e in first if not e['fx'].startswith(('open-', 'cap-')))
    assert not film.validate(folder / 'plan.json')


def test_opening_false_builds_up_slowly(tmp_path, monkeypatch):
    folder, _ = build(tmp_path, monkeypatch)
    data = json.loads((folder / 'scenes.json').read_text(encoding='utf-8'))
    data['opening'] = False
    (folder / 'scenes.json').write_text(json.dumps(data), encoding='utf-8')
    plan = json.loads(make.build(folder, folder, stop_at_plan=True)[0].read_text(encoding='utf-8'))
    assert not any('ready' in e for e in plan['effects'])


def test_picking_an_opening_changes_only_the_picture():
    scene = dict(say='My coffee was cold. Again?', speak='x', bg='bg-sunset', show=[dict(fx='tight-type')])
    for option in openings.options(scene['say'], LOOKS['bold']):
        new = openings.first_scene(scene, option)
        assert (new['say'], new['speak'], new['show']) == (scene['say'], 'x', option['show'])


def test_the_chat_waits_for_the_voice():
    said = 'Zero down payment! Wah, free? Arre nahi!'.split()
    words = [dict(w=w, s=10 + k * 0.5, e=10.4 + k * 0.5) for k, w in enumerate(said)]
    show = dict(fx='open-chat', opts=dict(items='them::Zero down payment!|me::Wah, free?|them::Arre nahi!'))
    assert make.with_speech(show, words, 10)['times'] == '0.00|1.40|2.40'
    other = dict(fx='open-chat', opts=dict(items='them::Something else|me::Never said'))
    assert 'times' not in make.with_speech(other, words, 10)


# ---- the check ----
def moving(empty_until=0.0, still=False, seconds=3.2):
    """A picture with a headline and a block that moves; it may start empty."""
    out = []
    for k in range(int(seconds * 10) + 1):
        t = k / 10
        im = np.full((480, 270, 3), 200, np.uint8)
        if t >= empty_until:
            x = 0 if still else k * 9 % 200
            for y in range(230, 470, 16):
                cv2.rectangle(im, (x, y), (x + 120, y + 8), (30, 60, 160), -1)
            if t >= 1.5 and not still:
                cv2.rectangle(im, (0, 150), (270, 215), (20, 20, 20), -1)
            for j, word in enumerate(('COLD', 'COFFEE')):
                cv2.putText(im, word, (20, 60 + j * 50), cv2.FONT_HERSHEY_DUPLEX, 1.6, (10, 10, 10), 4)
        out.append(im)
    return np.stack(out)


def weak(frames, sound=None):
    return {r['name'] for r in hookcheck.judge(frames, sound) if not r['ok']}


def test_a_good_opening_passes():
    assert weak(moving()) == set()


def test_a_late_opening_is_named():
    assert {'words are there in time', 'full first picture'} <= weak(moving(empty_until=0.8))


def test_a_still_picture_is_named():
    assert {'moves at once', 'keeps moving', 'something new'} <= weak(moving(still=True))


def test_late_sound_is_named():
    t = np.arange(48000) / 16000
    tone = (0.3 * np.sin(2 * np.pi * 300 * t)).astype(np.float32)
    assert 'sound at once' not in weak(moving(), tone)
    assert 'sound at once' in weak(moving(), np.where(t < 0.9, 0, tone))
    assert 'sound at once' in weak(moving(), tone * 0)


def test_empty_and_still_stretches_are_found():
    full, bare = moving()[:10], np.full((10, 480, 270, 3), 40, np.uint8)
    at, length, usual = hookcheck.empty_part(np.concatenate([full, bare, full]))
    assert (at, length) == (2.0, 2.0) and usual > 0.2
    at, length = hookcheck.longest_still(np.concatenate([full, bare, full]))
    assert at == 2.0 and length == pytest.approx(1.8)


# ---- the brand ----
def brand(folder, **more):
    data = dict(name='Corner Cafe', link='cornercafe.com', **more)
    (folder / 'brand.json').write_text(json.dumps(data), encoding='utf-8')
    return str(folder / 'brand.json')


def test_a_brand_adds_a_tag_and_an_end_card(tmp_path, monkeypatch):
    cv2.imwrite(str(tmp_path / 'logo.png'), np.full((40, 90, 3), 255, np.uint8))
    file = brand(tmp_path, logo='logo.png', seconds=2)
    folder, plan = build(tmp_path, monkeypatch, brand=file)
    tag, card = (next(e for e in plan['effects'] if e['fx'] == k) for k in ('brand-tag', 'brand-card'))
    assert tag['start'] == 0 and tag['ready'] and tag['images'] == 'brand-logo.png'
    assert card['end'] == plan['duration'] and card['opts']['cta'] == 'cornercafe.com'
    assert card['end'] - card['start'] >= 1.8 and (folder / 'brand-logo.png').exists()
    assert not film.validate(folder / 'plan.json')


def test_mistakes_in_a_brand_file_are_all_named(tmp_path):
    file = tmp_path / 'brand.json'
    file.write_text('{"name": "A", "colour": "#fff", "seconds": 9, "logo": "no.png"}', encoding='utf-8')
    with pytest.raises(Stop) as stop:
        brands.load(str(file), tmp_path)
    said = ' '.join(p['problem'] + p['fix'] for p in stop.value.problems)
    assert all(x in said for x in ('did you mean color', 'needs "link"', '"seconds"', 'no logo'))
    with pytest.raises(Stop, match='No brand file'):
        brands.load('nothing.json', tmp_path)


# ---- word times that came with a recording ----
def test_given_word_times_are_used_and_nothing_is_heard(tmp_path, monkeypatch):
    x, letters = say(SCRIPT)
    write_sound(tmp_path / 'me.wav', x)
    (tmp_path / 'times.json').write_text(json.dumps(dict(alignment=letters)), encoding='utf-8')
    monkeypatch.setitem(sys.modules, 'faster_whisper', None)  # listening would stop here
    folder, _ = build(tmp_path, monkeypatch, voice=str(tmp_path / 'me.wav'), voice_words=str(tmp_path / 'times.json'))  # fmt: skip
    shown = json.loads((folder / 'words.json').read_text(encoding='utf-8'))
    assert ' '.join(w['w'] for w in shown) == ' '.join(SCRIPT.split())


def test_word_times_in_other_shapes(tmp_path):
    file = tmp_path / 'w.json'
    rows = [('[very', 0, 0.1), ('calm]', 0.1, 0.2), ('Hello', 0.4, 0.7), ('.', 0.7, 0.7), ('you', 0.8, 1)]
    file.write_text(json.dumps([dict(text=a, start=b, end=c) for a, b, c in rows]))
    assert voice.given(file) == [dict(w='Hello', s=0.4, e=0.7), dict(w='you', s=0.8, e=1.0)]
    file.write_text('[]')
    with pytest.raises(Stop, match='No word times in'):
        voice.given(file)


# ---- the mix ----
def test_music_steps_back_under_the_voice_but_the_bass_stays():
    t = np.arange(mix.SR * 2) / mix.SR
    talking = (t < 1).astype(float)
    kept = {}
    for hz in (70, 1000):
        x = np.repeat(np.sin(2 * np.pi * hz * t)[:, None], 2, 1)
        y = mix.under(x, talking, 15, 1, 5)
        part = lambda a, b: mix.decibel(y[int(a * mix.SR) : int(b * mix.SR)])
        kept[hz] = part(0.2, 0.8) - part(1.2, 1.8)
    assert kept[1000] < -13 and kept[70] > -3


def test_clarity_finds_the_line_that_drowns():
    t = np.arange(mix.SR * 4) / mix.SR
    v = 0.2 * np.sin(2 * np.pi * 900 * t)
    music = np.repeat((np.where(t < 2, 0.01, 0.2) * np.sin(2 * np.pi * 1300 * t))[:, None], 2, 1)
    words = [dict(w='clear', s=0.5, e=1.5), dict(w='drowned', s=2.5, e=3.5)]
    good, bad = mix.clarity(v, music, words, [dict(end=2), dict(end=4)])
    assert good[0] == 'clear' and good[1] > 20
    assert bad[0] == 'drowned' and abs(bad[1]) < 3


# ---- numbers that speech recognition writes in its own way ----
@pytest.mark.parametrize('heard, wrong', [('दो लाख', False), ('दो लाग', False), ('तीन लाख', True)])
def test_lakh_as_it_is_heard(heard, wrong):
    said = f'Usne pehle {heard} diye'.split()
    words = [dict(w=w, s=k, e=k + 0.5) for k, w in enumerate(said)]
    notes = lock(words, 'Usne pehle 2 lakh diye')[1]
    assert any(n['kind'] == 'number' for n in notes) == wrong


# ---- an effect looks the same whatever else is in the film ----
@pytest.mark.slow
@pytest.mark.skipif(not chrome(), reason='Chrome or fx/node_modules is missing')
def test_paper_does_not_depend_on_its_neighbours(tmp_path):
    shots = []
    for k, before in enumerate(([], ['paper-people'])):
        effects = [dict(fx=x, start=0, end=3) for x in before] + [dict(fx='paper-iris', start=3, end=6)]
        folder = tmp_path / str(k)
        folder.mkdir()
        (folder / 'plan.json').write_text(json.dumps(dict(duration=6, effects=effects)))
        args = [folder / 'plan.json', folder, '--still', '4.4', '--scale', '.25', '--loop']
        subprocess.run(['node', ROOT / 'fx/render.mjs', *args], check=True, stderr=subprocess.DEVNULL)
        shots.append(cv2.imread(str(folder / 't4.40.jpg')).astype(int))
    assert np.abs(shots[0] - shots[1]).max() <= 2


# ---- the scenes after the opening ----
@pytest.mark.parametrize('look', ['bold', 'neon', 'class', 'luxe'])
def test_every_scene_shows_the_line_large(look):
    text = 'Crying again?\nThat gas reaches your eyes and stings.\nSo chill the onion first.\nSend this to a friend.'
    made = make.drafts.from_text(text, LOOKS[look])
    assert [s['show'][0]['fx'] for s in made] == ['open-headline'] * 4
    assert all(s['bg'] != 'bg-sunset' for s in made[1:])
    shown = made[1]['show'][0]['opts']['text'].replace('*', '')
    assert shown == made[1]['say']


# ---- your own characters ----
GOLU = dict(golu=dict(like='man', style='curly', wear='hoodie', top='gold', head=1.25))


def scenes_file(tmp_path, scenes, **top):
    file = tmp_path / 'scenes.json'
    file.write_text(json.dumps(dict(look='neon', music='none', scenes=scenes, **top)), encoding='utf-8')
    return file


def plan_of(tmp_path, monkeypatch, scenes, **top):
    monkeypatch.setattr(film, 'stills', lambda *a: 'stills.jpg')
    file = make.build(scenes_file(tmp_path, scenes, **top), tmp_path / 'p', None, True)[0]
    return file, json.loads(file.read_text(encoding='utf-8'))


def test_own_characters_reach_the_plan_and_strangers_are_named(tmp_path, monkeypatch):
    (tmp_path / 'people.json').write_text(json.dumps(GOLU))
    show = lambda who: [dict(fx='open-headline', opts=dict(text='Hello there', cast=f'{who}::talk::happy'))]
    file, plan = plan_of(tmp_path, monkeypatch, [dict(say='Hello there', show=show('golu'))], people='people.json')  # fmt: skip
    assert plan['people'] == GOLU and not film.validate(file)
    file, _ = plan_of(tmp_path, monkeypatch, [dict(say='Hello there', show=show('gollu'))], people=GOLU)
    assert any('gollu' in p['problem'] and 'golu' in p['fix'] for p in film.validate(file))


def test_mistakes_in_characters_are_all_named(tmp_path):
    from core import people

    bad = {'man': {}, 'a b': {}, 'x': dict(wear='cape', topp='red', head=3, top='nocolour1')}
    said = ' '.join(p['problem'] + p['fix'] for p in people.problems_in(bad))
    assert all(x in said for x in ('belongs to', 'no spaces', 'cape', 'did you mean top', '0.8 to 1.5', 'nocolour1'))  # fmt: skip


def chat(items, name='Babu'):
    return [dict(fx='open-chat', opts=dict(name=name, items=items))]


def test_chats_in_a_row_are_one_chat(tmp_path, monkeypatch):
    scenes = [
        dict(say='Are you awake?', show=chat('note::Missed call|them::Are you awake?')),
        dict(say='Yes! Who called?', bg='bg-sunset', show=chat('me::Yes!|me::Who called?')),
        dict(say='Nobody knows.', show=chat('them::Nobody knows.', 'Golu')),
    ]
    _, plan = plan_of(tmp_path, monkeypatch, scenes)
    talks = [e for e in plan['effects'] if e['fx'] == 'open-chat']
    assert len(talks) == 2 and 'said' not in talks[0]
    assert talks[0]['opts']['items'].count('|') == 3 and talks[0]['end'] == plan['scenes'][1]['end']
    times = [float(t) for t in talks[0]['opts']['times'].split('|')]
    assert times == sorted(times) and len(times) == 4
    assert plan['scenes'][1]['start'] - 0.2 <= times[2] < plan['scenes'][1]['end']
    assert not any(
        e['fx'].startswith('cut-') and e['end'] < plan['scenes'][1]['end'] for e in plan['effects']
    )


def test_nothing_is_blank_where_a_scene_starts_without_a_cut(tmp_path, monkeypatch):
    call = [dict(fx='open-call', opts=dict(name='Unknown', time='', note='Incoming call'))]
    _, plan = plan_of(tmp_path, monkeypatch, [dict(say='The phone rings', show=call), dict(say='Are you awake?', show=chat('them::Are you awake?'))])  # fmt: skip
    talk = next(e for e in plan['effects'] if e['fx'] == 'open-chat')
    assert talk['start'] == plan['scenes'][0]['end']


def test_a_phone_rings_until_it_is_taken():
    call = dict(fx='open-call', start=0, end=8, opts=dict(pick='yes', at='5'))
    assert mix.more_sounds(call) == [(2.0, 'ring'), (4.0, 'ring'), (5.0, 'click')]
    assert all(np.isfinite(mix.make('ring', k)).all() for k in range(2))


@pytest.mark.parametrize('text, fine', [('Example: 10% a year', True), ('10% a year', False)])
def test_a_number_nobody_says_needs_the_word_example(tmp_path, monkeypatch, text, fine):
    show = [dict(fx='open-headline', opts=dict(text=text))]
    file, _ = plan_of(tmp_path, monkeypatch, [dict(say='What does it cost?', show=show)], assumed=['10%'])
    errors = [p for p in film.validate(file) if p['level'] == 'error']
    assert (not errors) == fine


def test_words_after_the_first_moment_are_late_but_no_words_are_fine():
    plain = moving()
    for im in plain:
        im[:215] = 200
    assert 'words are there in time' not in weak(plain)


# ---- amounts people can see ----
@pytest.mark.parametrize(
    'line, fx, opts',
    [
        ('Bill 2 lakh. Aaye 1,90,500?', 'open-tear', {'from': '₹2 lakh', 'to': '₹1,90,500'}),
        ('Do lakh maange, ek lakh nabbe hazaar mile', 'open-tear', {'from': '₹2,00,000', 'to': '₹1,90,000'}),
        ('Price 8 lakh, you pay 9.6 lakh', 'open-grow', {'items': 'Price::₹8 lakh|You pay::₹9.6 lakh'}),
        ('Salary 50,000, rent 20,000', 'open-grow', {'items': 'Salary::50,000|Rent::20,000'}),
        ('I paid $200 and saved $300', 'open-grow', {'items': 'I paid::$200|Saved::$300'}),
        ('36 se 60 mahine', 'open-months', {'from': '36 mahine', 'to': '60 mahine'}),
    ],
)
def test_two_amounts_become_things(line, fx, opts):
    made = openings.two_amounts(line)
    assert made[0] == fx and opts.items() <= made[1].items()
    assert openings.options(line, LOOKS['bold'])[0]['name'] == 'two amounts'


@pytest.mark.parametrize(
    'line',
    ['From 2026 to 2027 nothing changed', '10% se 16%', 'Fare 2,100 to 2,150', 'Only 500 left', 'It took 10 minutes, not 20'],
)  # fmt: skip
def test_other_numbers_stay_words(line):
    assert openings.two_amounts(line) is None


@pytest.mark.parametrize('look', ['bold', 'neon', 'class', 'luxe', 'paper', 'film-paper'])
def test_amounts_are_drawn_in_every_look_but_film_paper(tmp_path, monkeypatch, look):
    text = 'Bill 2 lakh. Haath mein aaye 1,90,500!\nPrice 8 lakh, total bhara 9.6 lakh.\n36 se 60 mahine ho gaye.\nSend this to a friend.'  # fmt: skip
    folder, plan = build(tmp_path, monkeypatch, text, look)
    used = {e['fx'] for e in plan['effects']}
    want = {'open-tear', 'open-grow', 'open-months'}
    assert used & want == (set() if look == 'film-paper' else want)
    assert not [p for p in film.validate(folder / 'plan.json') if p['level'] == 'error']


def test_amounts_wait_for_the_voice_however_they_are_said():
    said = 'Bill do lakh ka, mile ek lakh nabbe hazaar paanch sau'.split()
    words = [dict(w=w, s=10 + k * 0.5, e=10.4 + k * 0.5) for k, w in enumerate(said)]
    tear = dict(fx='open-tear', opts={'from': '₹2,00,000', 'to': '₹1,90,500'})
    assert make.with_speech(tear, words, 10)['at'] == '2.15'  # "ek" is heard at 2.5
    grow = dict(fx='open-grow', opts=dict(items='Bill::₹2 lakh|Mile::₹1,90,500'))
    assert make.with_speech(grow, words, 10)['times'] == '0.00|2.20'
    never = dict(fx='open-tear', opts={'from': '₹2,00,000', 'to': '₹1,20,000'})
    assert 'at' not in make.with_speech(never, words, 10)


def test_amounts_are_heard_when_they_change():
    tear = dict(fx='open-tear', start=0, end=4, opts=dict(at='2.0'))
    assert mix.more_sounds(tear)[0] == (2.0, 'rip')
    grow = dict(fx='open-grow', start=0, end=4, opts=dict(items='a::1|b::2|c::3', times='0|1.1|2.2', thing='coin'))
    assert mix.more_sounds(grow) == [(1.1, 'coins'), (2.2, 'coins')]


@pytest.mark.slow
@pytest.mark.skipif(not chrome(), reason='Chrome or fx/node_modules is missing')
def test_the_sizes_are_true(tmp_path):
    """A quarter less is a bar that is a quarter lower, and lengths that make no picture are named."""

    def draw(name, at, **e):
        plan = dict(duration=4, effects=[e])
        folder = tmp_path / name
        folder.mkdir()
        (folder / 'plan.json').write_text(json.dumps(plan))
        args = [folder / 'plan.json', folder, '--still', str(at)]
        done = subprocess.run(['node', ROOT / 'fx/render.mjs', *args], capture_output=True, text=True)
        return done, cv2.imread(str(folder / f't{at:.2f}.jpg'))

    def green(im):
        b, g, r = (im[..., k].astype(int) for k in range(3))
        return (g > r + 25) & (g > b + 25)

    bars = dict(text='Hi', items='a::₹400|b::₹300', thing='bar', hl='#ffffff')
    done, im = draw('bars', 3, fx='open-grow', start=0, end=4, opts=bars)
    high = [green(im)[:, x].sum() for x in (290, 790)]
    assert abs(high[1] / high[0] - 0.75) < 0.02
    months = dict(text='Hi', **{'from': '2 years', 'to': '2 years'})
    done, _ = draw('months', 1, fx='open-months', start=0, end=4, opts=months)
    assert done.returncode and 'two different lengths' in done.stderr + done.stdout


# ---- one take through one place ----
WALK = 'New shoes, half price! Let us go!\nWait. One question.\nDo they fit in the evening?\nSend this to a friend.'


@pytest.mark.parametrize('look', ['paper', 'bold', 'neon', 'class', 'luxe'])
def test_a_script_becomes_one_take(tmp_path, monkeypatch, look):
    folder, plan = build(tmp_path, monkeypatch, WALK, look, place='street')
    takes = [e for e in plan['effects'] if e['fx'] == 'open-place']
    assert len(takes) == 1 and takes[0]['opts']['items'].count('|') == 3
    leaves = [float(t) for t in takes[0]['opts']['times'].split('|')]
    assert leaves == [round(s['start'], 2) for s in plan['scenes']]  # the camera leaves where a cut would be
    assert not [e for e in plan['effects'] if e['fx'].startswith(('cut-', 'cap-')) or '-rip' in e['fx']]
    assert [name for _, name in mix.more_sounds(takes[0])] == ['whoosh'] * 3
    assert not film.validate(folder / 'plan.json')


def test_an_amount_between_two_walks_is_a_cut(tmp_path, monkeypatch):
    text = 'New shoes, half price!\nThe price was 4,000, and I paid 2,400.\nSend this to a friend.\nSee you there.'
    folder, plan = build(tmp_path, monkeypatch, text, 'paper', place='road')
    kinds = [e['fx'] for e in plan['effects'] if e['fx'].startswith('open-')]
    assert kinds == ['open-place', 'open-grow', 'open-place']
    assert not film.validate(folder / 'plan.json')


def test_strangers_in_a_place_are_named(tmp_path, monkeypatch):
    show = dict(fx='open-place', opts=dict(place='home', items='Hi::gollu/wave/happy'))
    file = scenes_file(tmp_path, [dict(say='Hi', show=[show])], people=GOLU)
    monkeypatch.setattr(film, 'stills', lambda *a: 'stills.jpg')
    made = make.build(file, tmp_path / 'p', 'paper', True, music='none')[0]
    found = [p for p in film.validate(made) if p['code'] == 'people']
    assert found and 'gollu' in found[0]['problem'] and 'golu' in found[0]['fix']


def test_film_paper_says_that_it_cannot_travel(tmp_path, monkeypatch):
    with pytest.raises(Stop, match='travelling camera'):
        build(tmp_path, monkeypatch, WALK, 'film-paper', place='street')


def test_a_comma_inside_a_number_is_no_list():
    assert make.drafts.listed('The price was 4,000, and I paid 2,400') == []
    assert make.drafts.listed('Photo, script aur time') == ['Photo', 'Script', 'Time']


@pytest.mark.slow
@pytest.mark.skipif(not chrome(), reason='Chrome or fx/node_modules is missing')
@pytest.mark.parametrize('place', ['street', 'night', 'road', 'home'])
def test_the_place_fills_the_frame_while_the_camera_travels(tmp_path, place):
    opts = dict(place=place, times='0|1|2', items='One::man/walk/happy|Two::man/stand/smile::car|Three::friend/wave/happy')
    (tmp_path / 'plan.json').write_text(json.dumps(dict(duration=3, effects=[dict(fx='open-place', start=0, end=3, opts=opts)])))  # fmt: skip
    args = [tmp_path / 'plan.json', tmp_path, '--still', '0,1.2,1.3,2.2,2.9', '--scale', '.25']
    subprocess.run(['node', ROOT / 'fx/render.mjs', *args], check=True, capture_output=True)
    shots = [cv2.imread(str(f)).astype(int) for f in sorted(tmp_path.glob('t*.jpg'))]
    assert len(shots) == 5
    for im in shots:  # no edge of the scenery comes into the picture
        edges = np.concatenate([im[:, :3], im[:, -3:]], 1).sum(-1)
        assert (edges < 40).mean() < 0.01  # a car tyre is dark too, a gap is a whole stretch
    assert np.abs(shots[1] - shots[2]).mean() > 8  # it travels
