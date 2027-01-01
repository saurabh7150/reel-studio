#!/usr/bin/env python3
"""Finds things that pass in front of a face or of words while they move. Stills miss these.

  crossing.py film.mp4        any vertical film
  crossing.py PROJECT         reel.mp4 or draft.mp4 of a project

It looks at 15 pictures a second. Words or a face that are clear, then partly hidden, then clear again had
something in front of them. Words that lie on the eyes or the mouth of a face are reported too. Drawn faces count
as faces. With --pictures it also saves crossing.jpg: the worst moment of each, marked.
What it can't see: a hand that hides a face from the first picture of a scene to the last, things over a label in
the first moments after a cut, and what happens while the camera travels. Look at those yourself.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from common import FX, probe  # noqa: E402

from core import report  # noqa: E402

SIZE = (360, 640)
FPS = 15
KEY = 5  # words are looked for in every 5th picture; the pictures between are compared with these
SPANS = (1, 2, 3, 4)  # how many of those steps a crossing may take
NEAR = 26  # colour steps that count as another colour


def grey(im):
    import cv2

    return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)


def lines(g):
    """(strength, direction) of the edges. Dark on light and light on dark have the same direction."""
    import cv2

    g = cv2.GaussianBlur(g, (3, 3), 0).astype(np.float32)
    x, y = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    return np.hypot(x, y), np.arctan2(y, x) % np.pi


def cut_out(im, box, pad=0):
    x0, y0, x1, y1 = box
    h, w = im.shape[:2]
    return im[max(0, y0 - pad) : min(h, y1 + pad), max(0, x0 - pad) : min(w, x1 + pad)]


def placed(box, part, im):
    """The box at the size of `part`, moved into the picture."""
    (ph, pw), (h, w) = part.shape[:2], im.shape[:2]
    x, y = min(max(box[0], 0), w - pw), min(max(box[1], 0), h - ph)
    return x, y, x + pw, y + ph


def little(frames):
    import cv2

    return [cv2.resize(grey(im), (36, 64), interpolation=cv2.INTER_AREA).astype(np.int16) for im in frames]


def everywhere(small, i, *others):
    """True when much of the picture is different: a cut, a travelling camera or a flash, not one thing passing."""
    return min((np.abs(small[i] - small[k]) > 24).mean() for k in others) > 0.35


def find(part, im, box, reach):
    """Where `part` is in `im`, near `box`: (likeness 0 to 1, box)."""
    import cv2

    ph, pw = part.shape[:2]
    x0, y0, x1, y1 = placed(box, part, im)
    left, top = max(0, x0 - reach), max(0, y0 - reach)
    area = im[top : y1 + reach, left : x1 + reach]
    score = cv2.matchTemplate(area, part, cv2.TM_CCOEFF_NORMED)
    _, best, _, (x, y) = cv2.minMaxLoc(score)
    return float(best), (left + x, top + y, left + x + pw, top + y + ph)


def other(a, b, step=NEAR):
    """Where two pictures have clearly another colour, forgiving a shift of one pixel."""
    import cv2

    k = np.ones((3, 3), np.uint8)
    far = np.maximum(cv2.subtract(a, cv2.dilate(b, k)), cv2.subtract(cv2.erode(b, k), a))
    return far.max(-1) > step


def lost(piece, now, x, y, reach):
    """True when a piece of the picture is nowhere near its place any more, moved by a few pixels or not."""
    import cv2

    h, w = piece.shape
    area = now[max(0, y - reach) : y + h + reach, max(0, x - reach) : x + w + reach]
    if min(area.shape) < 4 or area.shape[0] < h or area.shape[1] < w:
        return False
    # a highlight can turn light letters dark, so the opposite counts as found too
    return float(np.abs(cv2.matchTemplate(area, piece, cv2.TM_CCOEFF_NORMED)).max()) < 0.6


def hidden_words(clear, now):
    """Share of the letters in `clear` that are hidden in `now`, and the share still in place."""
    import cv2

    before, after = grey(clear), grey(now)
    (ga, da), (gc, dc) = lines(before), lines(after)
    strong = ga > max(60.0, 0.35 * np.percentile(ga, 97))
    kept = np.zeros_like(strong)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            g, d = np.roll(gc, (dy, dx), (0, 1)), np.roll(dc, (dy, dx), (0, 1))
            turn = np.abs(d - da)
            kept |= (np.minimum(turn, np.pi - turn) < 0.45) & (g > 0.3 * ga)
    changed = other(clear, now)
    ground = ~cv2.dilate(strong.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    h, w = strong.shape
    cell = max(9, round(h * 0.5))
    total = hidden = fine = 0
    for y in range(0, h - cell // 2, cell):
        for x in range(0, w - cell // 2, cell):
            at = np.s_[y : y + cell, x : x + cell]
            ink = strong[at].sum()
            if ink < 0.12 * strong[at].size:
                continue
            total += 1
            stays = kept[at][strong[at]].mean()
            # letters that are only gone leave the ground as it was; something in front changes that too
            under = changed[at][ground[at]].mean() if ground[at].sum() > 4 else changed[at].mean()
            gone = stays < 0.45 and under > 0.5 and changed[at].mean() > 0.4
            hidden += bool(gone and lost(before[at], after, x, y, max(5, h // 4)))
            fine += stays > 0.75
    return (hidden / total, fine / total, total) if total >= 3 else (0.0, 0.0, 0)


def hidden_face(now, pairs):
    """(share of a face under something new: its largest piece, does that piece reach the edge).

    pairs: the same face a while before and the same while after. Something is new where the picture differs from
    both while they agree with each other, in most of the pairs: a mouth that opens and closes is not that.
    """
    import cv2

    votes = sum((other(now, a, 34) & other(now, b, 34) & ~other(a, b, 34)).astype(np.uint8) for a, b in pairs)
    new = (votes * 2 > len(pairs)).astype(np.uint8)
    n, piece, stats, _ = cv2.connectedComponentsWithStats(new)
    if n < 2:
        return 0.0, False
    x, y, w, h, area = stats[1 + stats[1:, cv2.CC_STAT_AREA].argmax()]
    edge = x <= 1 or y <= 1 or x + w >= new.shape[1] - 1 or y + h >= new.shape[0] - 1
    return float(area / new.size), bool(edge)


def inside(a, b):
    """Share of box a that lies in box b."""
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return max(0, w) * max(0, h) / max(1, (a[2] - a[0]) * (a[3] - a[1]))


def near(box, boxes):
    """The box of about the same size whose middle is closest, if it is close."""
    mid = lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    wide = box[2] - box[0]
    far = lambda b: np.hypot(mid(b)[0] - mid(box)[0], mid(b)[1] - mid(box)[1])
    fit = [b for b in boxes if far(b) < 0.6 * wide and 0.75 < (b[2] - b[0]) / wide < 1.33]
    return min(fit, key=far) if fit else None


def look(frames):
    """Words in every KEY-th picture and faces in every picture, as boxes in pixels; faces with eyes and mouth."""
    import cv2
    import onnxruntime as ort
    from burnt import text_boxes

    h, w = frames.shape[1:3]
    clip = lambda x0, y0, x1, y1: (max(0, int(x0)), max(0, int(y0)), min(w, int(x1)), min(h, int(y1)))
    reader = ort.InferenceSession(str(FX / 'models/text.onnx'), providers=['CPUExecutionProvider'])
    finder = cv2.FaceDetectorYN.create(str(FX / 'models/yunet.onnx'), '', (w, h), 0.6, 0.3, 50)
    faces = []
    for im in frames:
        found = finder.detect(im)[1]
        found = [] if found is None else found
        faces.append([(clip(f[0], f[1], f[0] + f[2], f[1] + f[3]), f[4:14].reshape(5, 2)) for f in found if f[2] > 0.08 * w])  # fmt: skip
    words = {}
    for k in range(0, len(frames), KEY):
        boxes = [
            clip(a * w - 2, b * h - 2, c * w + 2, d * h + 2) for a, b, c, d in text_boxes(reader, frames[k])
        ]
        # teeth and eyebrows can look like letters
        words[k] = [
            b
            for b in boxes
            if b[3] - b[1] >= 13 and b[2] - b[0] >= 24 and all(inside(b, f) < 0.6 for f, _ in faces[k])
        ]
    return words, faces


def steady(frames, part, box, i):
    """True when the letters keep their places among each other: letters that fall or swing hide themselves."""
    if not 0 <= i < len(frames):
        return True
    _, spot = find(part, frames[i], box, 12)
    return hidden_words(part, cut_out(frames[i], spot))[1] >= 0.75


def tracks(faces, gap=12):
    """The same face from picture to picture: [{picture: box}]. A covered face may be missing for a while."""
    out = []
    for i, found in enumerate(faces):
        left = [box for box, _ in found]
        for t in out:
            last = max(t)
            box = near(t[last], left) if i - last <= gap else None
            if box:
                t[i] = box
                left.remove(box)
        out += [{i: box} for box in left]
    return [t for t in out if len(t) >= 6]


def crossed_faces(frames, faces):
    hits, small = [], little(frames)
    for track in tracks(faces):
        seen = sorted(track)
        for i in range(seen[0] + 1, seen[-1]):
            a = max(k for k in seen if k <= i)
            b = min(k for k in seen if k >= i)
            at = (i - a) / (b - a) if b > a else 0
            box = tuple(round(p + (q - p) * at) for p, q in zip(track[a], track[b]))
            if (
                b > a
            ):  # not found in this picture: a head that only moved is somewhere near, else it is covered
                like, place = find(cut_out(frames[a], track[a]), frames[i], box, (box[2] - box[0]) // 2)
                box = place if like > 0.5 else placed(box, cut_out(frames[a], track[a]), frames[i])
            now = cut_out(frames[i], box)
            pairs = []
            for step in (4, 8, 12):
                pair = []
                for k in (i - step, i + step):
                    if k in track:
                        # the middle of the boxes first, then the best place for the picture itself
                        dx, dy = [(track[k][n] + track[k][n + 2] - box[n] - box[n + 2]) // 2 for n in (0, 1)]
                        there = (box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy)
                        pair.append(cut_out(frames[k], find(now, frames[k], there, 6)[1]))
                if len(pair) == 2 and not everywhere(small, i, i - step, i + step):
                    pairs.append(pair)
            if len(pairs) >= 2:
                share, edge = hidden_face(now, pairs)
                if share >= 0.04:
                    hits.append(('face', i, share, box, edge))
    return hits


def crossed_words(frames, words):
    """Words that are clear, then partly hidden, then clear again."""
    hits, small = [], little(frames)
    for k in words:
        for box in words[k]:
            part = cut_out(frames[k], box)
            for m in range(k + KEY, min(len(frames), k + KEY * SPANS[-1] + 1), KEY):
                like, goal = find(part, frames[m], box, 10)
                last = cut_out(frames[m], goal)
                (gone, same, _), back = hidden_words(part, last), hidden_words(last, part)
                if like < 0.6 or gone or back[0] or min(same, back[1]) < 0.75:  # another line of words
                    continue
                if not (steady(frames, part, box, k - 2) and steady(frames, last, goal, m + 2)):
                    break
                if any(everywhere(small, i, k, m) for i in range(k + 1, m)):
                    break
                covered = []
                for i in range(k + 1, m):
                    at = (i - k) / (m - k)
                    spot = tuple(round(p + (q - p) * at) for p, q in zip(box, goal))
                    _, spot = find(part, frames[i], spot, 8)
                    share, fine, cells = hidden_words(part, cut_out(frames[i], spot))
                    if share:  # three pieces of half a line's height are about one letter
                        covered.append((fine, ('words', i, share, spot, share * cells > 2.5)))
                # words that go out and come back all at once had nothing in front of them
                if max((fine for fine, _ in covered), default=0) > 0.15:
                    hits += [hit for _, hit in covered]
                break
    return hits


def words_on_faces(frames, words, faces):
    """Words over the eyes or the mouth of a face, for more than half a second."""
    hits, small = [], little(frames)
    for k in words:
        # a face with covered eyes is not found any more, so the last second counts too
        seen = {}
        for i in range(k, max(-1, k - 16), -1):
            if i == k or not everywhere(small, k, i):
                for box, points in faces[i]:
                    if not near(box, list(seen)):
                        seen[box] = points
        for box, points in seen.items():
            for b in words[k]:
                if any(b[0] < x < b[2] and b[1] < y < b[3] for x, y in points) and inside(b, box) < 0.9:
                    hits.append(('on face', k, inside(box, b), b, True))
    return hits


def events(hits):
    """One entry for each crossing: {kind, start, end, share, at, box}, in order of time."""
    out = []
    for kind, i, share, box, edge in sorted(hits, key=lambda h: h[1]):
        for e in out:
            if (
                e['kind'] == kind
                and i - e['last'] <= (KEY if kind == 'on face' else 3)
                and max(inside(box, e['box']), inside(e['box'], box)) > 0.3
            ):
                e['last'] = i
                e['edge'] |= edge
                e['seen'].add(i)
                if share > e['share']:
                    e.update(share=share, at=i, box=box)
                break
        else:
            out.append(dict(kind=kind, first=i, last=i, seen={i}, share=share, at=i, box=box, edge=edge))
    # nobody sees a fifteenth of a second
    return [
        e
        for e in out
        if len(e['seen']) > (2 if e['kind'] == 'on face' else 1)
        and e['edge']
        and (e['kind'] == 'words' or e['share'] >= 0.07)
    ]


WHAT = {
    'face': 'something passes in front of a face',
    'words': 'something passes in front of words',
    'on face': 'words lie on the eyes or the mouth of a face',
}


def watch(frames):
    """Every crossing in the pictures of a film, FPS a second."""
    words, faces = look(frames)
    out = events(
        crossed_words(frames, words) + crossed_faces(frames, faces) + words_on_faces(frames, words, faces)
    )
    return sorted(out, key=lambda e: e['first'])


def place(box):
    """Where in the picture, in words."""
    x, y = (box[0] + box[2]) / 2 / SIZE[0], (box[1] + box[3]) / 2 / SIZE[1]
    side = 'left' if x < 0.38 else 'right' if x > 0.62 else 'middle'
    return f"{'top' if y < 0.33 else 'bottom' if y > 0.67 else 'centre'} {side}".replace(
        'centre middle', 'centre'
    )


def check(film):
    """(pictures, crossings) of a film."""
    from hookcheck import pictures

    frames = pictures(film, probe(film)['dur'], FPS, size=SIZE)
    return frames, watch(frames)


def row(found):
    """The line for a list of checks."""
    said = [f"{WHAT[e['kind']]} at {e['at'] / FPS:.1f} s, {place(e['box'])}" for e in found[:3]]
    more = f'; and {len(found) - 3} more' if len(found) > 3 else ''
    return dict(
        name='nothing in the way',
        ok=not found,
        value='; '.join(said) + more if found else 'faces and words stay clear',
        fix='' if not found else 'move its path, put it behind, or let it pass before the words land',
    )


def sheet(frames, found, file):
    """The worst picture of each crossing, marked, side by side."""
    import cv2

    tiles = []
    for e in found[:12]:
        im = frames[e['at']].copy()
        x0, y0, x1, y1 = e['box']
        cv2.rectangle(im, (x0 - 3, y0 - 3), (x1 + 3, y1 + 3), (255, 255, 255), 4)
        cv2.rectangle(im, (x0 - 3, y0 - 3), (x1 + 3, y1 + 3), (60, 40, 240), 2)
        cv2.rectangle(im, (0, SIZE[1] - 30), (76, SIZE[1]), (0, 0, 0), -1)
        cv2.putText(im, f"{e['at'] / FPS:.1f} s", (6, SIZE[1] - 9), 0, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
        tiles.append(im)
    cols = min(4, len(tiles))
    tiles += [np.zeros_like(frames[0])] * (-len(tiles) % cols)
    cv2.imwrite(str(file), np.vstack([np.hstack(tiles[i : i + cols]) for i in range(0, len(tiles), cols)]))


def main():
    from hookcheck import film_of

    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('film', help='a film or a project folder')
    p.add_argument('--pictures', metavar='FILE', nargs='?', const='', help='save the marked pictures (crossing.jpg beside the film, or FILE)')  # fmt: skip
    a = p.parse_args()
    film = film_of(a.film)
    frames, found = check(film)
    print(
        f'{film.name}: '
        + ('nothing in the way of faces and words' if not found else f'{len(found)} to look at')
    )
    for e in found:
        print(f"  {e['first'] / FPS:.1f} to {e['last'] / FPS:.1f} s, {place(e['box'])}: {WHAT[e['kind']]} ({e['share']:.0%} of it)")  # fmt: skip
    files = {}
    if found and a.pictures is not None:
        files['pictures'] = Path(a.pictures) if a.pictures else film.parent / 'crossing.jpg'
        sheet(frames, found, files['pictures'])
    report.done(
        files=files,
        checks=[row(found)],
        next=(
            'look at frames around these times, then change the path of what crosses'
            if found
            else 'look at the film once yourself: a hand that stays over a face is not found'
        ),
    )
    return 1 if found else 0


if __name__ == '__main__':
    report.run(main)
