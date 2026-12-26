"""The number reader and the script lock: wrong numbers must never reach the screen."""

import pytest

from core.amounts import compare, find
from core.lock import clean, lock, unknown_numbers


@pytest.mark.parametrize(
    'text, values',
    [
        ('10 lakh tak, 8.5% se shuru', [1000000, 8.5]),
        ('दस लाख तक', [1000000]),
        ('8 se 14 lakh tak', [800000, 1400000]),
        ('₹12.5L ya 672K', [1250000, 672000]),
        ('dhai lakh', [250000]),
        ('saadhe teen lakh', [350000]),
        ('sava lakh', [125000]),
        ('paune do lakh', [175000]),
        ('एक लाख बीस हज़ार', [120000]),
        ('do sau pachas rupaye', [250]),
        ('one thousand two hundred', [1200]),
        ('one hundred and five', [105]),
        ('twenty five percent', [25]),
        ('पचहत्तर प्रतिशत', [75]),
        ('das minute mein', [10]),
        ('saath hazaar', [60000]),
        ('3 to 5 working days', [3, 5]),
        ('अड़तालीस घंटे', [48]),
        ('chaubees ghante, pachchees rupaye', [24, 25]),
        ('sau percent', [100]),
        ('hazaar rupaye', [1000]),
        ('twenty-five percent', [25]),
        ('20-25 minute', [20, 25]),
        ('10,00,00,000', [100000000]),
        ('10 lakh, 5% byaaj', [1000000, 5]),
        ('10 lakh 5 saal', [1000000, 5]),
        ('10 lakh do saal', [1000000, 2]),
        # everyday words are not numbers
        ('ek baar do it now', []),
        ('hamare saath aao, tera bhai', []),
        ('one more thing', []),
        ('hazaar baar kaha', []),
        ('kai lakh', []),
    ],
)
def test_find(text, values):
    assert [n.value for n in find(text)] == values


@pytest.mark.parametrize(
    'shown, script, wrong',
    [
        ('₹10,00,00,000', 'aapko 10 lakh milega', ['10,00,00,000']),
        ('10 LAKH', 'aapko das lakh milega', []),
        ('₹10,00,000', 'aapko 10 lakh milega', []),
        ('9%', '9 lakh at 8%', ['9%']),
        ('48 HOURS', 'अड़तालीस घंटे', []),
        ('24 HOURS', '48 ghante', ['24']),
        ('100% FREE', 'bilkul free hai', ['100%']),
        ('100%', 'sau pratishat', []),
        ('1 MINUTE', 'sirf ek minute', []),
        ('1 MINUTE', 'sirf 2 minute', ['1']),
        ('8 se 14 lakh', '8 se 14 lakh tak', []),
        ('8 se 15 lakh', '8 se 14 lakh tak', ['15 lakh']),
    ],
)
def test_compare(shown, script, wrong):
    assert [n.text for n, _ in compare(shown, script)] == wrong


def words(text, gap=0.4):
    return [dict(w=w, s=round(i * gap, 2), e=round(i * gap + 0.3, 2)) for i, w in enumerate(text.split())]


def test_lock_uses_the_scripts_spelling_and_the_heard_times():
    out, notes = lock(words('hello ek jarurat hai'), 'Hello, ek zaroorat hai!')
    assert [w['w'] for w in out] == ['Hello,', 'ek', 'zaroorat', 'hai!']
    assert [w['s'] for w in out] == [0, 0.4, 0.8, 1.2]
    assert notes == []


def test_lock_reports_a_different_number():
    out, notes = lock(words('aapko milega 10,00,00,000 rupaye'), 'Aapko milega 10 lakh rupaye.')
    assert '10' in [w['w'] for w in out] and 'lakh' in [w['w'] for w in out]
    assert [n['kind'] for n in notes] == ['number']


def test_lock_accepts_the_same_number_written_another_way():
    _, notes = lock(words('aapko milega 1000000 rupaye'), 'Aapko milega 10 lakh rupaye.')
    assert notes == []


def test_lock_reports_a_number_missing_from_the_script():
    _, notes = lock(words('sirf 24 ghante mein paisa'), 'sirf mein paisa')
    assert [n['kind'] for n in notes] == ['number']


def test_clean_drops_directions():
    assert clean('Scene 1: Ruko! [pause]\n# Title\n- VO: chalo (music)') == 'Ruko! Title chalo'


def test_unknown_numbers_gives_the_nearest():
    assert unknown_numbers('₹15 lakh', '10 lakh, 5%') == [dict(number='15 lakh', near='10 lakh')]
