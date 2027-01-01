"""Things that pass in front of a face or of words."""

import json
import subprocess

import crossing
import cv2
import numpy as np
import pytest
from conftest import ROOT, chrome

W, H = crossing.SIZE


def page(n=40):
    """Words that stand still over a pattern, in n pictures."""
    im = np.full((H, W, 3), (205, 225, 235), np.uint8)
    for x in range(0, W, 40):
        cv2.line(im, (x, 400), (x + 60, H), (170, 190, 200), 3)
    cv2.putText(im, 'COLD COFFEE', (40, 200), cv2.FONT_HERSHEY_DUPLEX, 1.4, (30, 20, 20), 3, cv2.LINE_AA)
    return np.stack([im] * n)


def throw(frames, y, size=26, speed=18, middle=20, x=W // 2):
    """A ball that flies through the picture from left to right, in the middle at picture `middle`."""
    frames = frames.copy()
    for i, im in enumerate(frames):
        cv2.circle(im, (x + (i - middle) * speed, y), size, (60, 90, 230), -1)
    return frames


def kinds(frames):
    return [e['kind'] for e in crossing.watch(frames)]


def test_a_ball_over_the_words_is_found_where_it_is():
    found = crossing.watch(throw(page(), 188))
    assert found and {e['kind'] for e in found} == {'words'}
    assert any(abs(e['at'] - 20) <= 9 for e in found)
    row = crossing.row(found)
    assert not row['ok'] and 'top' in row['value'] and row['fix']


def test_a_ball_beside_the_words_is_fine():
    assert kinds(throw(page(), 320)) == []
    assert crossing.row([])['ok']


def test_words_that_change_colour_or_go_are_fine():
    lit = page()
    for i in range(15, 24):  # a highlight that runs along: a yellow ground under one word
        box = lit[i][165:210, 40:165]
        box[(box > 150).all(-1)] = (60, 210, 250)
    assert kinds(lit) == []
    gone = page()
    gone[15:22, 160:215] = page(1)[0][300, 0]
    assert kinds(gone) == []


def test_a_cut_away_and_back_is_fine():
    film = page()
    film[15:23] = (90, 40, 30)
    assert kinds(film) == []


@pytest.fixture(scope='module')
def people(tmp_path_factory):
    """One picture with two drawn people."""
    folder = tmp_path_factory.mktemp('people')
    opts = dict(text='Cold *coffee?*', cast='man::stand::happy|woman::stand::happy')
    plan = dict(duration=2, effects=[dict(fx='bg-gradient', start=0, end=2), dict(fx='open-headline', start=0, end=2, opts=opts)])  # fmt: skip
    (folder / 'plan.json').write_text(json.dumps(plan))
    args = [folder / 'plan.json', folder, '--still', '1.5', '--scale', '.5']
    subprocess.run(['node', ROOT / 'fx/render.mjs', *args], check=True, capture_output=True)
    im = cv2.resize(cv2.imread(str(next(folder.glob('t*.jpg')))), (W, H), interpolation=cv2.INTER_AREA)
    faces = crossing.look(im[None])[1][0]
    assert len(faces) == 2  # drawn faces are found
    return im, min(faces, key=lambda f: f[0][0])


@pytest.mark.slow
@pytest.mark.skipif(not chrome(), reason='Chrome or fx/node_modules is missing')
def test_a_ball_over_a_drawn_face_is_found(people):
    im, ((x0, y0, x1, y1), points) = people
    film = np.stack([im] * 40)
    assert kinds(film) == []
    found = crossing.watch(throw(film, (y0 + y1) // 2, size=(x1 - x0) // 3, x=(x0 + x1) // 2))
    assert 'face' in {e['kind'] for e in found}
    assert 'face' not in kinds(throw(film, H - 30, size=14))


@pytest.mark.slow
@pytest.mark.skipif(not chrome(), reason='Chrome or fx/node_modules is missing')
def test_words_over_the_eyes_are_found(people, tmp_path):
    im, ((x0, y0, x1, y1), points) = people
    clear, im = im, im.copy()
    y = int(points[:2, 1].mean())
    cv2.rectangle(im, (x0 - 30, y - 16), (x1 + 50, y + 16), (255, 255, 255), -1)
    cv2.putText(im, 'COLD COFFEE', (x0 - 24, y + 9), cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 0, 0), 2, cv2.LINE_AA)
    film = np.stack([clear] * 12 + [im] * 20)
    found = crossing.watch(film)
    assert 'on face' in {e['kind'] for e in found}
    crossing.sheet(film, found, tmp_path / 'crossing.jpg')
    assert cv2.imread(str(tmp_path / 'crossing.jpg')).shape[0] == H
