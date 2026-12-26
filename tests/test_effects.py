"""Every effect still looks the way it did: a thumbnail of each one is compared with tests/effects.npz.

After a change that is meant to be seen, look at the pictures (python studio.py sheet) and store new thumbnails:
  STUDIO_UPDATE_EFFECTS=1 python -m pytest tests/test_effects.py
Set STUDIO_EFFECT_PICTURES=folder to keep the full pictures.
"""

import json
import os
import subprocess
from pathlib import Path

import cv2
import numpy as np
import pytest
from conftest import ROOT, chrome

pytestmark = [
    pytest.mark.slow,
    pytest.mark.skipif(not chrome(), reason='Chrome or fx/node_modules is missing'),
]
STORED = Path(__file__).with_name('effects.npz')
IDS = [e['id'] for e in json.loads((ROOT / 'fx/effects.json').read_text(encoding='utf-8'))]
SLOT, MOMENT = 3, 1.4  # each effect gets three seconds; the picture is taken in the middle
SIZE = (18, 32)
JOBS = 2
# Another Chrome or another fallback font moves a few edges. A missing word or a wrong colour changes much more.
MOST = 0.22  # share of what the effect has in its picture; 1 means it is gone


def draw(ids, folder):
    """Starts one program that draws these effects, without footage."""
    said = 'Aapka phone roz ek *reel* bana sakta hai, bina crew ke. Bas *20* minute, aur *idea* aapka'.split()
    words = [dict(w=w, s=round(0.05 + i * 0.16, 2), e=round(0.2 + i * 0.16, 2)) for i, w in enumerate(said)]
    entries = [dict(fx=x, start=i * SLOT, end=(i + 1) * SLOT, words=words) for i, x in enumerate(ids)]
    folder.mkdir(parents=True, exist_ok=True)
    plan = folder / 'plan.json'
    plan.write_text(json.dumps(dict(duration=len(ids) * SLOT, effects=entries)), encoding='utf-8')
    times = [f'{i * SLOT + MOMENT:.2f}' for i in range(len(ids))]
    job = subprocess.Popen(
        ['node', str(ROOT / 'fx/render.mjs'), str(plan), str(folder), '--still', ','.join(times)]
        + ['--scale', '.25', '--loop'],
        stderr=subprocess.PIPE,
        encoding='utf-8',
    )
    return job, {x: folder / f't{t}.jpg' for x, t in zip(ids, times)}


def signature(picture):
    im = cv2.imdecode(np.fromfile(str(picture), np.uint8), cv2.IMREAD_COLOR)
    return cv2.resize(im, SIZE, interpolation=cv2.INTER_AREA)


@pytest.fixture(scope='module')
def drawn(tmp_path_factory):
    folder = Path(os.environ.get('STUDIO_EFFECT_PICTURES') or tmp_path_factory.mktemp('effects'))
    jobs = [draw(IDS[k::JOBS], folder / str(k)) for k in range(JOBS)]
    out = {}
    for job, pictures in jobs:
        errors = job.communicate(timeout=600)[1]
        assert job.returncode == 0, errors
        assert 'PAGE' not in errors, errors
        out.update({x: signature(f) for x, f in pictures.items()})
    if os.environ.get('STUDIO_UPDATE_EFFECTS'):
        np.savez_compressed(STORED, **{x: out[x] for x in sorted(out)})
    return out


def difference(now, stored):
    """How much changed, compared with how much the stored picture has in it. 0 is the same."""
    soft = lambda im: cv2.GaussianBlur(im.astype(np.float32), (3, 3), 0)
    now, stored = soft(now), soft(stored)
    content = np.abs(stored - np.median(stored, (0, 1))).mean()
    return float(np.abs(now - stored).mean() / (content + 0.15))


@pytest.mark.parametrize('name', IDS)
def test_looks_the_same(drawn, name):
    stored = np.load(STORED) if STORED.exists() else {}
    assert name in stored, 'new effect: store its thumbnail with STUDIO_UPDATE_EFFECTS=1'
    changed = difference(drawn[name], stored[name])
    assert changed < MOST, f'{name} looks different: {changed:.0%} of it changed'


def test_no_thumbnail_of_a_removed_effect():
    assert not STORED.exists() or set(np.load(STORED).files) <= set(IDS)
