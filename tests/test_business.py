"""Website maker and AI search audit."""

import datetime
import importlib.util
import json
import os

import pytest

from conftest import ROOT
from core.report import Stop


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


site = load('site-kit/site.py', 'site_kit')
audit = load('ai-visibility/audit.py', 'audit')


@pytest.mark.parametrize(
    'text, spans',
    [
        ('10 am - 7:30 pm', [('10:00', '19:30')]),
        ('10:00-19:30', [('10:00', '19:30')]),
        ('10 am - 1 pm, 5 pm - 9 pm', [('10:00', '13:00'), ('17:00', '21:00')]),
        ('12 pm - 12 am', [('12:00', '00:00')]),
        ('6 am - 2 am', [('06:00', '02:00')]),
        ('9.30 am to 6 pm', [('09:30', '18:00')]),
        ('closed', []),
    ],
)
def test_hours(text, spans):
    assert site.hours_24(text) == spans


def form(**more):
    return dict(name='Test Cafe', type='cafe', **more)


def test_a_good_form_has_no_mistakes():
    assert site.mistakes(form(phone='+91 98765 43210', hours=dict(Mon='9 am - 6 pm', Sun=''))) == []
    for name in ('business', 'cafe'):
        raw = json.loads((ROOT / f'site-kit/example/{name}.json').read_text(encoding='utf-8'))
        assert site.mistakes(raw) == []


@pytest.mark.parametrize(
    'more, where, words',
    [
        (dict(phon='1'), 'business.json', 'phone'),
        (dict(look='clam'), 'look', 'calm'),
        (dict(layout='wide'), 'layout', 'split'),
        (dict(language='fr'), 'language', 'en, hi'),
        (dict(color='teal'), 'color', '#1f6f5c'),
        (dict(phone='12345'), 'phone', 'country code'),
        (dict(whatsapp='98765 43210'), 'whatsapp', '+91'),
        (dict(url='cafe.example'), 'url', 'https://'),
        (dict(hours=dict(Mon='morning')), 'hours.Mon', '10 am'),
        (dict(hours=dict(Mon='25 - 26')), 'hours.Mon', '10 am'),
        (dict(hours=dict(Monday='9 am - 5 pm')), 'hours', 'Mon'),
        (dict(services=['Chai']), 'services', 'price'),
        (dict(services=[dict(nam='Chai')]), 'services[0]', 'name'),
        (dict(hindi=dict(look='calm')), 'hindi', 'it has'),
    ],
)
def test_each_mistake_is_found(more, where, words):
    found = site.mistakes(form(**more))
    assert [f['where'] for f in found] == [where]
    assert words in found[0]['fix']


def test_name_and_type_are_needed():
    assert [f['where'] for f in site.mistakes({})] == ['name', 'type']


def build(tmp_path, data):
    f = tmp_path / 'b.json'
    f.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    return site.build(f, tmp_path / 'out')


def test_the_hindi_side(tmp_path):
    data = form(
        url='https://cafe.example',
        tagline='Fresh tea',
        address=dict(city='Jaipur'),
        services=[dict(name='Tea', price='₹30')],
        faq=[dict(q='Do you deliver?', a='Yes.')],
        pages=[dict(question='How is tea made?', answer='With milk.')],
        hindi=dict(
            name='टेस्ट कैफ़े',
            type='चाय की दुकान',
            tagline='ताज़ी चाय',
            address=dict(city='जयपुर'),
            services=[dict(name='चाय', price='₹30')],
            pages=[dict(question='चाय कैसे बनती है?', answer='दूध के साथ।')],
        ),
    )
    files, _ = build(tmp_path, data)
    english = (tmp_path / 'out/index.html').read_text(encoding='utf-8')
    hindi = (tmp_path / 'out/hi/index.html').read_text(encoding='utf-8')
    assert '<html lang="en">' in english and '<html lang="hi">' in hindi
    assert 'href="hi/index.html"' in english and 'href="../index.html"' in hindi
    for text in (english, hindi):
        assert 'hreflang="hi" href="https://cafe.example/hi/"' in text
    assert 'चाय' in hindi and 'जयपुर' in hindi and 'Fresh tea' not in hindi
    assert 'Do you deliver' not in hindi  # no Hindi answer was given, so no English one is shown
    assert len(files) == 4 and all((tmp_path / 'out' / f).exists() for f in files if f.endswith('.html'))
    sitemap = (tmp_path / 'out/sitemap.xml').read_text(encoding='utf-8')
    assert sitemap.count('<loc>') == 4


def test_a_form_with_mistakes_writes_nothing(tmp_path):
    with pytest.raises(Stop):
        build(tmp_path, form(look='clam'))
    assert not (tmp_path / 'out').exists()


# ---- audit: one month next to another ----
def answers(folder, day=None, text='Try Test Cafe.'):
    (folder / 'answers').mkdir(exist_ok=True)
    f = folder / 'answers/chatgpt.md'
    f.write_text(f'## Q1. Best cafe?\n\n{text}\n\n## Q2. Cheap cafe?\n\n\n', encoding='utf-8')
    if day:
        t = datetime.datetime.combine(day, datetime.time(12)).timestamp()
        os.utime(f, (t, t))
    return f


def test_old_answers_move_to_history(tmp_path):
    f = answers(tmp_path, datetime.date(2026, 11, 5))
    audit.put_away(tmp_path)
    assert not f.exists() and (tmp_path / 'history/2026-11-05/chatgpt.md').exists()


def test_answers_from_today_and_empty_files_stay(tmp_path):
    f = answers(tmp_path)
    audit.put_away(tmp_path)
    assert f.exists()
    answers(tmp_path, datetime.date(2026, 11, 5), text='')
    audit.put_away(tmp_path)
    assert f.exists() and not (tmp_path / 'history').exists()


def test_earlier_results_come_oldest_first_without_today(tmp_path):
    (tmp_path / 'history').mkdir()
    for day in ('2026-11-05', '2026-09-01', '2026-12-26'):
        (tmp_path / f'history/{day}.json').write_text(json.dumps(dict(day=day, total=5)))
    assert [r['day'] for r in audit.earlier(tmp_path, '2026-12-26')] == ['2026-09-01', '2026-11-05']
    assert audit.earlier(tmp_path / 'new', '2026-12-26') == []
