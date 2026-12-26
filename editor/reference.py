#!/usr/bin/env python3
"""Copy the feel of a reel you like, not its content.

  reference.py liked.mp4 -o REF       writes REF/style.json, REF/measures.json and REF/frames.jpg
  then:  studio.py reel mine.mp4 --style REF/style.json

Measured: how often it cuts and whether the cuts land on the beat, how much the shots move in, brightness, colour
strength, main colours, caption height and size. Which effects it uses cannot be measured: look at frames.jpg and
change "cues" in style.json. Names for that: studio.py effects WORD
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parent / 'sound')]
from burnt import find as find_captions  # noqa: E402
from common import loudness, with_picture  # noqa: E402

from core import plan as plans  # noqa: E402
from core import report  # noqa: E402
from core.film import contact_sheet  # noqa: E402
from core.report import Stop  # noqa: E402

FPS = 15


def small_frames(video, info):
    w, h = 180, round(info['h'] * 180 / info['w'] / 2) * 2
    raw = subprocess.run(
        [
            *('ffmpeg', '-v', 'error', '-i', str(video), '-vf', f'fps={FPS},scale={w}:{h}'),
            *('-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'),
        ],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    return np.frombuffer(raw, np.uint8)[: len(raw) // (w * h * 3) * w * h * 3].reshape(-1, h, w, 3)


def find_cuts(frames):
    """Times where the whole picture changes at once. Slow fades and moving text do not count."""
    import cv2

    def colours(f):
        return cv2.normalize(cv2.calcHist([f], [0, 1, 2], None, [6] * 3, [0, 256] * 3), None).ravel()

    grey = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), (24, 42)).astype(np.float32) for f in frames]
    hist = [colours(f) for f in frames]
    change = np.array([0] + [np.abs(a - b).mean() for a, b in zip(grey, grey[1:])])
    cuts = []
    for i in range(1, len(frames)):
        around = np.r_[change[max(0, i - 5) : i], change[i + 1 : i + 6]]
        usual = np.median(around) if len(around) else 0
        same = cv2.compareHist(hist[i - 1], hist[i], cv2.HISTCMP_CORREL)
        if change[i] > 9 and change[i] > 3 * usual + 3 and (same < 0.86 or change[i] > 32):
            if i / FPS > 0.4 and (not cuts or i / FPS - cuts[-1] > 0.25):
                cuts.append(i / FPS)
    return one_each(cuts)


def one_each(cuts, near=0.65):
    """A paper tear or a wipe changes the picture twice, as it covers and as it opens: that is one cut in between.
    Four or more quick changes in a row are real cuts."""
    out, i = [], 0
    while i < len(cuts):
        k = i
        while k + 1 < len(cuts) and cuts[k + 1] - cuts[k] < near:
            k += 1
        run = cuts[i : k + 1]
        out += [sum(run[:2]) / 2, *run[2:]] if len(run) in (2, 3) else run
        i = k + 1
    return out


def push_in(frames, cuts):
    """How much a shot grows while it is held: 1.1 means it moves in by a tenth."""
    import cv2

    edges = [0, *[int(c * FPS) for c in cuts], len(frames)]
    grown = []
    for a, b in zip(edges, edges[1:]):
        a, b = a + 1, b - 2
        if b - a < FPS * 0.8:
            continue
        one, two = [cv2.cvtColor(frames[i], cv2.COLOR_RGB2GRAY) for i in (a, b)]
        pts = cv2.goodFeaturesToTrack(one, 200, 0.01, 5)
        if pts is None or len(pts) < 12:
            continue
        moved, ok, _ = cv2.calcOpticalFlowPyrLK(one, two, pts, None, winSize=(25, 25), maxLevel=4)
        ok = ok.ravel() == 1
        if ok.sum() < 12:
            continue
        fit, inside = cv2.estimateAffinePartial2D(pts[ok], moved[ok], ransacReprojThreshold=1.5)
        if fit is not None and inside.mean() > 0.4:
            grown.append(float(np.hypot(fit[0, 0], fit[1, 0])))
    return round(float(np.median(grown)), 3) if grown else None


def off_beat(cuts, beats):
    """How far each cut is from the nearest beat, on the even grid that fits the beats heard best."""
    beats = np.array(beats)
    count = np.r_[0, np.cumsum(np.round(np.diff(beats) / np.median(np.diff(beats))))]
    step, first = np.polyfit(count, beats, 1)
    place = (np.array(cuts) - first) / step
    return np.abs(place - np.round(place)) * step


def main_colours(frames, count=8):
    """The colours that fill the picture, biggest first, as ['#rrggbb'], and the share of the picture of each."""
    import cv2

    px = frames.reshape(-1, 3)[::37]
    lab = cv2.cvtColor(px[None].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)[0]
    cv2.setRNGSeed(1)
    _, label, _ = cv2.kmeans(lab, count, None, (3, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    label = label.ravel()
    order = np.bincount(label, minlength=count).argsort()[::-1]
    # the middle value keeps a colour as strong as it was; an average of many shades turns to mud
    mids = [np.median(px[label == k], 0).astype(int) for k in order]
    return ['#%02x%02x%02x' % tuple(m) for m in mids], [round(float((label == k).mean()), 2) for k in order]


def measure(video, out):
    import cv2

    out.mkdir(parents=True, exist_ok=True)
    info = with_picture(video)
    frames = small_frames(video, info)
    if len(frames) < FPS:
        raise Stop('That video is shorter than a second')
    cuts = find_cuts(frames)
    some = frames[:: max(1, len(frames) // 40)]
    hsv = np.stack([cv2.cvtColor(f, cv2.COLOR_RGB2HSV) for f in some])
    colours, shares = main_colours(some)
    warmth = some[..., 0].mean() - some[..., 2].mean()
    captions = find_captions(video)
    m = dict(
        length=round(info['dur'], 1),
        cuts_per_minute=round(len(cuts) / info['dur'] * 60, 1),
        first_cut=round(cuts[0], 2) if cuts else None,
        seconds_per_shot=round(info['dur'] / (len(cuts) + 1), 2),
        shot_grows=push_in(frames, cuts),
        brightness=round(float(hsv[..., 2].mean()) / 255, 2),
        colour_strength=round(float(hsv[..., 1].mean()) / 255, 2),
        warmth=round(float(warmth) / 255, 2),
        colours=colours,
        colour_shares=shares,
        caption_height=captions['height'] if captions else None,
        loudness=None,
        bpm=None,
        cuts_on_beat=None,
    )
    if info['audio']:
        from beats import beats

        m['loudness'] = loudness(video)[0]
        try:
            music = beats(video)
        except Stop:
            music = None
        if music and music['sure'] >= 0.12:
            m['bpm'] = music['bpm']
            if len(cuts) >= 4:
                near = off_beat(cuts, music['beats'])
                m['cuts_on_beat'] = round(float(np.mean([d < 0.1 for d in near])), 2)
    pictures = []
    for i in range(15):
        f = frames[int(len(frames) * (i + 0.5) / 15)]
        p = out / f'.frame{i}.jpg'
        cv2.imencode('.jpg', cv2.cvtColor(f, cv2.COLOR_RGB2BGR), [1, 92])[1].tofile(str(p))
        pictures.append(p)
    h, w = frames.shape[1:3]
    contact_sheet(pictures, out / 'frames.jpg', 5, (w, h), 6)
    for p in pictures:
        p.unlink()
    return m


def closest_look(m):
    """The studio look to start from."""
    if m['brightness'] < 0.38:
        return 'glow-trail'
    if m['colour_strength'] > 0.45:
        return 'collage' if m['warmth'] > 0.08 else 'tight-type'
    if m['colour_strength'] > 0.25:
        return 'glass'
    return 'editorial' if m['cuts_per_minute'] < 12 else 'clean'


def style(m):
    looks = json.loads((HERE / 'styles.json').read_text(encoding='utf-8'))
    name = closest_look(m)
    look = looks[name]
    spread = [
        (max(rgb) - min(rgb), c)
        for c, share in zip(m['colours'], m['colour_shares'])
        for rgb in [[int(c[i : i + 2], 16) for i in (1, 3, 5)]]
        if share >= 0.02
    ]
    vivid = [c for s, c in sorted(spread, reverse=True) if s > 70][:4]
    look.update(
        {
            'for': f'copied feel, started from "{name}"; edit me',
            'every': round(max(2.4, min(7, m['seconds_per_shot'] * 1.6)), 1),
            'push': round(min(0.12, max(0, (m.get('shot_grows') or 1.03) - 1)), 3),
            'punch': [1.0, 1.2 if m['cuts_per_minute'] > 30 else 1.12 if m['cuts_per_minute'] > 12 else 1.06],
        }
    )
    if vivid:
        look['colors'] = vivid
        # words are marked in the brightest of them, so they stay readable on the picture
        bright = max(
            vivid, key=lambda c: sum(int(c[i : i + 2], 16) * k for i, k in ((1, 0.3), (3, 0.6), (5, 0.1)))
        )
        known = plans.effects()
        shown = [
            look['caption'],
            *(cue for kind, cues in look['cues'].items() if kind != 'neg' for cue in cues),
        ]
        for fx, options in shown:
            if 'hl' in known[fx]['options']:
                options['hl'] = bright
    if m['caption_height']:
        # lower than this, a second line would sit under the app's buttons
        look['caption'][1]['y'] = min(0.72, m['caption_height'])
        if m['caption_height'] > 0.72:
            report.warn(
                'its captions sit where the app shows its buttons, so the style puts them a little higher'
            )
    return look


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('video')
    p.add_argument('-o', '--out', default='ref')
    a = p.parse_args()
    if not Path(a.video).exists():
        raise Stop(f'No video at {a.video}')
    out = Path(a.out)
    m = measure(a.video, out)
    (out / 'measures.json').write_text(json.dumps(m, indent=1), encoding='utf-8')
    (out / 'style.json').write_text(json.dumps(style(m), indent=1, ensure_ascii=False), encoding='utf-8')
    for k, v in m.items():
        print(
            f"{k.replace('_', ' '):18} {', '.join(map(str, v)) if isinstance(v, list) else 'none found' if v is None else v}"
        )
    report.done(
        files=dict(style=out / 'style.json', frames=out / 'frames.jpg', measures=out / 'measures.json'),
        measures=m,
        next=f'look at frames.jpg, change style.json, then: python studio.py reel mine.mp4 --style "{out / "style.json"}"',
    )


if __name__ == '__main__':
    report.run(main)
