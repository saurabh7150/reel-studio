"""The plan checker: every mistake is found, and the message says how to fix it."""

import json

import pytest

import planner
from core import plan as plans
from core.report import Stop
from core.steps import Steps


def problems(tmp_path, plan):
    f = tmp_path / 'plan.json'
    f.write_text(json.dumps(plan), encoding='utf-8')
    return plans.check(f)


def codes(tmp_path, *effects, **plan):
    return [p['code'] for p in problems(tmp_path, dict(duration=6, effects=list(effects), **plan))]


GOOD = dict(fx='glass-pill', start=0, end=3, opts=dict(text='Same day answer', icon='star', color='#ffffff'))


def good(**changes):
    e = json.loads(json.dumps(GOOD))
    opts = changes.pop('opts', {})
    e.update(changes)
    e['opts'].update(opts)
    known = plans.effects()['glass-pill']['options']
    e['opts'] = {k: v for k, v in e['opts'].items() if k in known or k in opts}
    return e


def test_a_good_plan_has_no_problems(tmp_path):
    assert problems(tmp_path, dict(duration=6, effects=[good()])) == []


@pytest.mark.parametrize(
    'change, code',
    [
        (dict(fx='glas-pill'), 'unknown-effect'),
        (dict(opts=dict(txt='Hello')), 'unknown-option'),
        (dict(opts=dict(icon='rocket')), 'option-value'),
        (dict(strat=1), 'unknown-key'),
        (dict(end=-1), 'time'),
        (dict(start='two'), 'time'),
        (dict(start=9, end=10), 'time'),
        (dict(images='nowhere'), 'missing-file'),
        (dict(opts=dict(text='one two three four five six seven eight nine ten eleven'), end=1), 'too-fast'),
        (dict(opts=dict(text='Only 24 hours')), 'number'),
    ],
)
def test_each_mistake_is_found(tmp_path, change, code):
    assert code in codes(tmp_path, good(**change))


def test_sample_text_is_an_error(tmp_path):
    assert 'sample-text' in codes(tmp_path, dict(fx='golden-slam', start=0, end=2))


def test_suggestions(tmp_path):
    fixes = [p['fix'] for p in problems(tmp_path, dict(duration=6, effects=[good(fx='glas-pill')]))]
    assert 'glass-pill' in fixes[0]


def test_numbers_must_be_in_the_script(tmp_path):
    (tmp_path / 'script.txt').write_text('Paisa sirf 48 ghante mein', encoding='utf-8')
    right = good(opts=dict(text='48 hours'))
    wrong = good(opts=dict(text='24 hours'))
    assert codes(tmp_path, right, script='script.txt') == []
    assert codes(tmp_path, wrong, script='script.txt') == ['number']
    assert codes(tmp_path, wrong, confirmed=['24 hours']) == []


def test_numbers_in_captions_are_checked_too(tmp_path):
    words = [dict(w='sirf', s=0, e=0.3), dict(w='24', s=0.3, e=0.6), dict(w='ghante', s=0.6, e=1)]
    caption = dict(fx='cap-basic', start=0, end=3, opts={})
    assert codes(tmp_path, caption, words=words) == ['number']
    assert codes(tmp_path, caption, words=words, confirmed=['24']) == []


def test_only_the_number_in_question_settles_a_doubt():
    note = dict(kind='number', heard='30 minute aur 10 lakh', script='40 minute aur 10 lakh')
    assert plans.doubts([note]) == [note]
    assert plans.doubts([note], ['10 lakh']) == [note]  # confirmed for another place
    assert plans.doubts([note], ['30']) == [note]  # the script, and so the screen, still says 40
    assert plans.doubts([note], ['40 minute']) == []
    extra = dict(kind='number', heard='24 ghante', script='')
    assert plans.doubts([extra], ['24']) == [] and plans.doubts([dict(note, kind='word')]) == []


def test_two_effects_at_once_is_a_warning(tmp_path):
    found = problems(tmp_path, dict(duration=6, effects=[good(), good(start=1, end=4)]))
    assert [(p['level'], p['code']) for p in found] == [('warning', 'overlap')]


def test_broken_json_names_the_line(tmp_path):
    (tmp_path / 'plan.json').write_text('{"duration": 3,\n "effects": [}', encoding='utf-8')
    with pytest.raises(Stop, match='line 2'):
        plans.check(tmp_path)


def talk():
    text = 'Ruko! Gaadi mat becho. Aapko 10 lakh tak milega, sirf 48 ghante mein. Yeh offer har mahine nahin aata, dost.'
    return [dict(w=w, s=round(i * 0.4, 2), e=round(i * 0.4 + 0.35, 2)) for i, w in enumerate(text.split())]


@pytest.mark.parametrize('name', json.loads((plans.ROOT / 'editor/styles.json').read_text(encoding='utf-8')))
def test_every_look_makes_a_clean_plan(tmp_path, name):
    look = json.loads((plans.ROOT / 'editor/styles.json').read_text(encoding='utf-8'))[name]
    words = talk()
    (tmp_path / 'script.txt').write_text(' '.join(w['w'] for w in words), encoding='utf-8')
    made = planner.plan(words, [3.2, 5.6], 8.2, look)
    # footage is checked elsewhere; here the plan alone is looked at
    found = [
        p
        for p in problems(tmp_path, dict(duration=8.2, words=words, script='script.txt', effects=made))
        if p['code'] != 'needs-footage' and p['level'] == 'error'
    ]
    assert found == []


def test_the_planner_picks_the_number():
    kind, i, j, words = planner.moment(talk()[4:9])
    assert kind == 'number' and [w['plain'] for w in words[i:j]] == ['10', 'lakh', 'tak']


def test_steps_are_kept_until_something_changes(tmp_path):
    f = tmp_path / 'made.txt'
    steps = Steps(tmp_path)
    assert steps.needed('a', [1], [f])
    f.write_text('x')
    steps.finished('a', size=3)
    again = Steps(tmp_path)
    assert not again.needed('a', [1], [f]) and again.note('a', 'size') == 3
    assert again.needed('a', [2], [f])
    f.unlink()
    assert again.needed('a', [1], [f])
