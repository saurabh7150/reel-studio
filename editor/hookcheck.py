#!/usr/bin/env python3
"""Measures the first three seconds of a film: is everything there in the first frame, and does it move?

  hookcheck.py film.mp4        any vertical film
  hookcheck.py PROJECT         reel.mp4 or draft.mp4 of a project

Instagram counts everyone who leaves before three seconds. The checks are the plain faults that openings share:
an empty or pale first frame, words that fade in late, a picture that stands still, silence. A film that passes
has no such fault. That is not a promise: whether the words are interesting, only the audience can tell.
The rule for words was set on 19 published reels of one account: all 8 whose large words came 0.6 s or later lost
at least 75% of the viewers before three seconds (middle 80%). The other 11 lost 52 to 78% (middle 67%), and the best
of them had no large words at all but real people. That is a link in a few reels, not a proof.
In the whole film it finds the longest stretch that is nearly empty, the longest that stands still, and anything
that passes in front of a face or of words (`crossing` shows those as pictures).
"""

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from common import FX, pcm, probe  # noqa: E402

from core import report  # noqa: E402
from core.report import Stop  # noqa: E402

SIZE = (270, 480)
STEP = 0.1  # seconds between two pictures
WINDOW = 3.0  # seconds that count as the opening
BARE = 0.15  # share of the picture with something in it; below this it looks empty
STILL = 3.0  # a picture that stands still longer than this loses people


def pictures(film, seconds, fps=1 / STEP, start=0.0, size=SIZE):
    """Small pictures of a film, `fps` a second, as (n, height, width, 3)."""
    w, h = size
    raw = subprocess.run(
        ['ffmpeg', '-v', 'error', '-ss', str(start), '-t', f'{seconds:.3f}', '-i', str(film)]
        + ['-vf', f'fps={fps:.4f}:round=down:start_time=0,scale={w}:{h}:force_original_aspect_ratio=increase:flags=area,crop={w}:{h}']  # fmt: skip
        + ['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def moved(a, b):
    """Share of the picture that is clearly different, 0 to 1."""
    grey = lambda im: im.astype(np.float32).mean(-1)
    return float((np.abs(grey(a) - grey(b)) > 16).mean())


def detail(im):
    """Share of the picture with something in it: a flat wall gives 0, a full scene over 0.5."""
    g = im.astype(np.float32).mean(-1)
    h, w = g.shape[0] // 30 * 30, g.shape[1] // 30 * 30
    cells = g[:h, :w].reshape(h // 30, 30, w // 30, 30).std((1, 3))
    return float((cells > 11).mean())


_reader = None


def lettering(im):
    """(share of the frame covered by words, height of the largest word) in 0 to 1."""
    global _reader
    if _reader is None:
        import onnxruntime as ort

        _reader = ort.InferenceSession(str(FX / 'models/text.onnx'), providers=['CPUExecutionProvider'])
    from burnt import text_boxes

    boxes = text_boxes(_reader, im)
    return (
        sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1 in boxes),
        max((y1 - y0 for _, y0, _, y1 in boxes), default=0.0),
    )


def judge(frames, sound=None):
    """frames: pictures every STEP seconds from the very first. sound: samples at 16 kHz, or None.

    -> list of {name, ok, value, fix}
    """
    n = min(len(frames), round(WINDOW / STEP) + 1)
    if n < 8:
        raise Stop('The film is under a second long')
    frames = frames[:n]
    first = frames[0]
    out = []

    def add(name, ok, value, fix):
        out.append(dict(name=name, ok=bool(ok), value=value, fix='' if ok else fix))

    # 1 words: large ones, and as many in the first frame as a moment later
    read = {i: lettering(frames[i]) for i in (0, 3, 6, 10, 15, 20, 25) if i < n}
    area, tall = read[0]
    later = max(a for a, _ in read.values())
    ready = next((i for i, (a, h) in read.items() if h >= 0.022 and a >= 0.45 * later), None)
    if later < 0.012:
        value = 'no large words; the picture has to do it alone, best with a person'
    elif ready == 0:
        value = f'{area:.0%} of the frame, letters {tall:.1%} high'
    else:
        value = f'missing in frame one; ready after {ready * STEP:.1f} s' if ready else 'too small to read'
    in_time = later < 0.012 or (ready is not None and ready <= 3)
    add('words are there in time', in_time, value, 'show the whole hook from the first frame, without a fade: use an "open-" effect, or "ready": 1.2 on the first ones')  # fmt: skip

    # 2 the first frame is a full picture
    now, best = detail(first), max(detail(f) for f in frames[3:])
    light = float(first.mean())
    full = now >= 0.16 and now >= 0.55 * best and 14 < light < 236
    why = (
        'almost white'
        if light >= 236
        else 'almost black' if light <= 14 else f'{now:.0%} filled, later {best:.0%}'
    )
    add('full first picture', full, why, 'put a person or one large object in the first frame; no empty background, no logo alone')  # fmt: skip

    # 3 it moves at once
    start = max(moved(first, frames[1]), moved(first, frames[2]))
    add('moves at once', start >= 0.03, f'{start:.0%} of the picture changes in 0.2 s', 'let something move from the first frame: a camera push, a person, a word that lands')  # fmt: skip

    # 4 and goes on moving
    steps = [moved(frames[i], frames[i + 2]) for i in range(0, n - 2, 2)]
    alive = sum(s >= 0.006 for s in steps) / len(steps)
    add('keeps moving', alive >= 0.6, f'{alive:.0%} of the first 3 s', 'the picture stands still; add slow movement under the words')  # fmt: skip

    # 5 something new happens before three seconds are over
    news, last = 0, -9
    for i in range(3, n - 2):
        if moved(frames[i], frames[i + 2]) >= 0.07 and i - last >= 5:
            news, last = news + 1, i
    add('something new', news >= 1, f'{news} clear change{"s" if news != 1 else ""} after the start', 'change the picture once or twice before 3 s: a cut, a strike, an answer that lands')  # fmt: skip

    # 6 sound from the start
    if sound is not None and len(sound):
        loud = lambda x: 20 * np.log10(np.sqrt((x.astype(np.float32) ** 2).mean()) + 1e-9)
        blocks = [loud(sound[k : k + 1600]) for k in range(0, min(len(sound), 48000) - 1600, 1600)]
        peak = max(blocks)
        begins = next((k for k, v in enumerate(blocks) if v > max(peak - 22, -45)), None)
        ok = peak > -45 and begins is not None and begins <= 2
        add('sound at once', ok, 'silent' if peak <= -45 else f'after {begins * 0.1:.1f} s', 'start voice, music or a hit in the first tenths of a second')  # fmt: skip
    return out


def empty_part(frames, fps=5):
    """(start, length) of the longest stretch with hardly anything in the picture, and how full the usual one is."""
    best, since = (0.0, 0.0), None
    full = [detail(im) for im in frames]
    for i, much in enumerate([*full, None]):
        if much is not None and much < BARE:
            since = i if since is None else since
        elif since is not None:
            if (i - since) / fps > best[1]:
                best = (since / fps, (i - since) / fps)
            since = None
    return *best, float(np.median(full))


def longest_still(frames, fps=5):
    """(start, length) of the longest stretch in which nothing clearly changes."""
    best, since = (0.0, 0.0), 0
    for i in range(1, len(frames)):
        # against the picture at the start of the stretch: a slow zoom adds up, a trembling line does not
        if moved(frames[since], frames[i]) >= 0.06:
            since = i
        elif (i - since) / fps > best[1]:
            best = (since / fps, (i - since) / fps)
    return best


def film_of(path):
    path = Path(path)
    if path.is_dir():
        path = next((path / f for f in ('reel.mp4', 'draft.mp4') if (path / f).exists()), path / 'reel.mp4')
    if not path.exists():
        raise Stop(f'No film at {path}', next='give a film, or a project that has reel.mp4')
    return path


def check(path, whole=True):
    """All checks of a film."""
    film = film_of(path)
    info = probe(film)
    sound = pcm(film) if info['audio'] else None
    if sound is not None:
        sound = sound[: 16000 * 4]
    rows = judge(pictures(film, WINDOW + 2 * STEP), sound)
    if whole:
        frames = pictures(film, info['dur'], 5)
        at, length, usual = empty_part(frames)
        full = length <= 1.5 and usual >= 0.35
        rows.append(
            dict(
                name='no empty pictures',
                ok=full,
                value=f'usually {usual:.0%} filled; longest empty part {length:.1f} s'
                + (f', from {at:.1f} s' if length else ''),
                fix=(
                    ''
                    if full
                    else 'show a person, a thing or a large word there; a background with small captions looks like nothing'
                ),
            )
        )
        at, length = longest_still(frames)
        rows.append(
            dict(
                name='never stands still',
                ok=length <= STILL,
                value=f'longest: {length:.1f} s, from {at:.1f} s',
                fix='' if length <= STILL else 'cut sooner there, or add movement',
            )
        )
        import crossing

        rows.append(crossing.row(crossing.check(film)[1]))
    return film, rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('film', help='a film or a project folder')
    a = p.parse_args()
    film, rows = check(a.film)
    bad = [r for r in rows if not r['ok']]
    print(f'{film.name}: {len(rows) - len(bad)} of {len(rows)} good')
    for r in bad:
        print(f"  change {r['name']}: {r['fix']}")
    report.done(
        checks=rows,
        next=f'fix: {bad[0]["fix"]}' if bad else 'watch it once without sound: is it clear what it is about?',
    )
    return 1 if bad else 0


if __name__ == '__main__':
    report.run(main)
