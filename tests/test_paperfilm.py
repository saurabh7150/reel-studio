"""The film look: cards to outlines, stacking, scene changes and the plan. Blender is needed only for the last test."""

import json

import camera
import numpy as np
import pytest
from conftest import chrome
from test_make import SCRIPT

import make
from core import film
from core import plan as plans

SQUARE = [[-1, -1], [1, -1], [1, 1], [-1, 1]]


def card(points=SQUARE, thick=0.028, lift=1):
    return camera.cut_out(dict(shape=[dict(how='add', p=points)], colour=[200, 60, 40], thick=thick, lift=lift))


def build(tmp_path, look='film-paper'):
    script = tmp_path / 'script.txt'
    script.write_text(SCRIPT, encoding='utf-8')
    data = make.read_scenes(script, look, {})
    words = make.speech.silent([s['say'] for s in data['scenes']])
    owner = make.scene_of_words(words, data['scenes'])
    cuts = make.place_cuts(make.rough_cuts(words, owner, len(data['scenes'])), [])
    return make.make_plan(data, words, owner, cuts, words[-1]['e'] + 0.9, None, {}, None)


def test_only_the_film_look_uses_blender(tmp_path):
    assert build(tmp_path)['film'] is True
    assert 'film' not in build(tmp_path, 'paper')
    assert [name for name, look in make.LOOKS.items() if look.get('film')] == ['film-paper']
    assert next(iter(make.LOOKS)) != 'film-paper'


def test_every_scene_change_of_the_look_exists_and_can_be_torn():
    import tears

    assert set(make.LOOKS['film-paper']['cuts']) == set(tears.CHANGES)
    assert set(tears.CHANGES) <= set(plans.effects())


def test_steps_of_a_shape_become_one_outline():
    hole = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]]
    add, cut = dict(how='add', p=SQUARE), dict(how='cut', p=hole)
    assert camera.outline([add, cut]).area == pytest.approx(3)
    assert camera.outline([add, dict(how='keep', p=hole)]).area == pytest.approx(1)
    assert camera.outline([dict(add, grow=0.5)]).area == pytest.approx(4 + 4 + np.pi / 4, abs=0.02)
    assert len(camera.cut_out(dict(shape=[add, cut], colour=[0, 0, 0], thick=0, lift=0))['rings']) == 2


def test_a_card_lies_on_what_it_covers_and_keeps_its_place_in_the_picture():
    cards = dict(a=card(), b=card(), far=card())
    items = [('a', 1, 0, 0, 1, 0, 0, 0, 1), ('b', 1, 0, 0, 1, 0.5, 0, 0, 1), ('far', 1, 0, 0, 1, 3.2, 0, 0, 1)]
    a, b, far = camera.stack(items, cards)
    assert b[7] - a[7] > cards['a']['thick'] and far[7] == a[7]
    assert b[5] / (camera.FAR - b[7]) == pytest.approx(0.5 / camera.FAR, abs=1e-5)


def test_other_backgrounds_are_refused(tmp_path):
    plan = build(tmp_path)
    assert camera.problems(plan) == []
    plan['effects'][0]['fx'] = 'bg-grid'
    assert [p['code'] for p in camera.problems(plan)] == ['film']


def test_a_change_starts_with_the_new_scene(tmp_path):
    plan = build(tmp_path)
    found = camera.changes(plan)
    assert len(found) == len(plan['scenes']) - 1
    for (_, first, _), scene in zip(found, plan['scenes'][1:]):
        assert abs(first / camera.POSES - scene['start']) <= 0.5 / camera.POSES + 1e-6


@pytest.mark.parametrize('name', list(make.LOOKS['film-paper']['cuts']))
def test_a_change_goes_from_the_old_picture_to_the_new_one(name):
    import tears

    old, new = np.full((1920, 1080, 3), (200, 40, 40), np.uint8), np.full((1920, 1080, 3), (30, 90, 200), np.uint8)
    share = [(np.abs(tears.change(name, old, new, k).astype(int) - new).sum(2) < 60).mean() for k in (0, 4)]
    assert share[0] < 0.5 and share[1] > 0.7


@pytest.mark.slow
@pytest.mark.skipif(not chrome() or not camera.blender(), reason='Chrome or Blender is missing')
def test_a_picture_from_blender_and_the_second_run_is_kept(tmp_path, capfd):
    plan = dict(
        film=True,
        duration=2,
        effects=[
            dict(fx='bg-paper-rays', start=0, end=1, opts=dict(color='#1F8A84')),
            dict(fx='bg-paper-rays', start=1, end=2, opts=dict(color='#E2412E')),
            dict(fx='paper-rip', start=0.65, end=1.35),
            dict(fx='paper-title', start=0, end=2, hold=True, opts=dict(text='REAL|*CARD*', y='.4')),
        ],
    )
    file = tmp_path / 'plan.json'
    file.write_text(json.dumps(plan), encoding='utf-8')
    film.stills(file, [0.5, 1.05])  # the second one is in the middle of the rip
    assert '3 pictures to take' in capfd.readouterr().out
    before, during = (camera.picture_of(f) for f in sorted((tmp_path / 'film/look/f').glob('*.jpg')))
    b, g, r = before[1500:1700, 100:300].reshape(-1, 3).mean(0)
    assert before.shape == (1920, 1080, 3) and g > r + 20  # teal rays
    assert before[600:900, 200:880].max() > 200  # light letters
    red = (during[..., 2].astype(int) - during[..., 1] > 60).mean()
    assert 0.02 < red < 0.8  # the red scene shows between the halves of the teal one
    film.stills(file, [0.5, 1.05])
    assert 'to take' not in capfd.readouterr().out
