"""One real film, two seconds at half size, through the same path as every reel."""

import json

import numpy as np
import pytest
from conftest import chrome

from common import pcm, probe
from core import film

pytestmark = [
    pytest.mark.slow,
    pytest.mark.skipif(not chrome(), reason='Chrome or fx/node_modules is missing'),
]


def test_a_short_film(tmp_path):
    plan = dict(
        duration=2,
        effects=[
            dict(fx='bg-sunset', start=0, end=2, opts={}),
            dict(fx='glass-pill', start=0.5, end=2, opts=dict(text='It works')),
        ],
    )
    (tmp_path / 'plan.json').write_text(json.dumps(plan), encoding='utf-8')
    made, checks = film.render(tmp_path, draft=True)
    assert [c for c in checks if not c['ok']] == []
    facts = probe(made)
    assert (facts['w'], facts['h']) == (540, 960)
    assert facts['dur'] == pytest.approx(2, abs=0.06)
    x = np.abs(pcm(made))
    assert x[: int(0.4 * 16000)].max() < 0.01  # silent until the pill lands
    assert x[int(0.45 * 16000) :].max() > 0.05
