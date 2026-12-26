#!/usr/bin/env python3
"""Turn any video into 9:16 that follows the person speaking.

  reframe.py in.mp4 out.mp4 [--start S --end E] [--mode auto|fit]

auto: finds faces, picks the one whose mouth moves while there is sound, holds the shot steady, cuts between speakers.
fit: whole picture kept, over a blurred copy.
"""

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from common import FX, SR, ff, pcm, probe, with_picture  # noqa: E402

import cv2  # noqa: E402 - after common, which makes it quiet

from core import report  # noqa: E402
from core.report import Stop  # noqa: E402

SWITCH = 0.5  # seconds of clear speech it takes to cut to another person


def patch(grey, x, y, w, h):
    """A piece of the picture around x, y; None when it leaves the frame."""
    x0, y0, x1, y1 = int(x - w / 2), int(y - h / 2), int(x + w / 2), int(y + h / 2)
    if x0 < 0 or y0 < 0 or x1 > grey.shape[1] or y1 > grey.shape[0] or x1 - x0 < 6 or y1 - y0 < 4:
        return None
    return grey[y0:y1, x0:x1]


def changed(now, before, x, y, w, h):
    """How much a part of the face changed since the last picture, after following the movement of the head."""
    one, around = patch(now, x, y, w, h), patch(before, x, y, w * 1.7, h * 1.9)
    if one is None or around is None:
        return None
    off = cv2.matchTemplate(around, one, cv2.TM_SQDIFF).min() / one.size
    return float(np.sqrt(max(0, off)) / (one.std() + 8))


def analyse(video, start, dur, info, fps=10):
    """Per picture, ten a second: the faces [(x, y, width, mouth movement)], in 0 to 1. Then the cuts in seconds."""
    w = min(1280, info['w'] // 2 * 2)
    h = round(info['h'] * w / info['w'] / 2) * 2
    small = (640, round(h * 640 / w))
    p = subprocess.Popen(
        [
            *('ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(dur), '-i', str(video)),
            *('-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'),
        ],
        stdout=subprocess.PIPE,
    )
    det = cv2.FaceDetectorYN.create(str(FX / 'models/yunet.onnx'), '', small, 0.6)
    before = colours = None
    out, cuts = [], []
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            break
        im = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        grey = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        little = cv2.resize(im, small, interpolation=cv2.INTER_AREA)
        hist = cv2.normalize(cv2.calcHist([little], [0, 1, 2], None, [6] * 3, [0, 256] * 3), None).ravel()
        if colours is not None and cv2.compareHist(colours, hist, cv2.HISTCMP_CORREL) < 0.72:
            t = len(out) / fps
            if cuts and t - cuts[-1] < 0.5:  # a flash or a fast fade is one cut
                cuts.pop()
            cuts.append(t)
        colours = hist
        found = det.detect(little)[1]
        faces = []
        for f in [] if found is None else found * (w / 640):
            x, y, fw, fh = f[:4]
            talk = 0.0
            if before is not None:
                mouth = (f[10] + f[12]) / 2, (f[11] + f[13]) / 2, fw * 0.5, fw * 0.36
                eyes = (f[4] + f[6]) / 2, (f[5] + f[7]) / 2, fw * 0.6, fw * 0.3
                lips, rest = [changed(grey, before, *part) for part in (mouth, eyes)]
                if lips is not None:
                    talk = lips - 0.6 * (rest or 0)  # turning the head changes both
            faces.append(((x + fw / 2) / w, (y + fh / 2) / h, fw / w, talk))
        out.append(faces)
        before = grey
    p.wait()
    return out, cuts, fps


def path(F, cuts, fps, x, info, dur):
    """The camera: a list of held positions [(first sample, x, y, face size)], or None when nobody is seen.

    x, y and size have one value per sample. A new position starts at a cut in the footage or when the speaker changes.
    """
    n = len(F)
    if not n:
        return None
    hop = SR / fps
    snd = np.array([np.sqrt(np.mean(np.r_[x[int(i * hop) : int((i + 1) * hop)], 0] ** 2)) for i in range(n)])
    loud = snd > max(snd.max() * 0.06, 1e-4)
    edges = sorted({0, n, *(min(n, round(c * fps)) for c in cuts)})
    tracks = []  # the same face over time, never across a cut
    for a, b in zip(edges, edges[1:]):
        fresh = []
        for i in range(a, b):
            for f in F[i]:
                near = [t for t in fresh if i - t['last'] < fps * 1.5 and abs(t['x'] - f[0]) < 0.13]
                t = min(near, key=lambda t: abs(t['x'] - f[0]), default=None)
                if t is None:
                    t = dict(d={}, shot=a)
                    fresh.append(t)
                t.update(x=f[0], last=i)
                t['d'][i] = f
        tracks += [t for t in fresh if len(t['d']) > max(3, (b - a) * 0.1)]
    if not tracks:
        return None
    out = []
    for a, b in zip(edges, edges[1:]):
        here = [t['d'] for t in tracks if t['shot'] == a]
        if not here:  # nobody in this shot: show its middle
            out.append((a, np.full(b - a, 0.5), np.full(b - a, 0.5), None))
            continue
        # who speaks: the mouth moves while there is sound; a bigger face wins a tie
        S = np.full((len(here), b - a), 0.0)
        for s, d in zip(S, here):
            for i, f in d.items():
                s[i - a] = (min(1, max(0, f[3])) * loud[i] + 0.04) * f[2] ** 0.35
        S /= S.max(0).mean() + 1e-9
        for s, d in zip(S, here):
            for i in range(b - a):
                if not any(j in d for j in range(a + i - 3, a + i + 4)):
                    s[i] = -2
        who = speakers(S, SWITCH * fps)
        starts = [(i, who[i]) for i in range(b - a) if i == 0 or who[i] != who[i - 1]]
        for (i, who), (j, _) in zip(starts, starts[1:] + [(b - a, 0)]):
            d = here[who]
            seen = sorted(q for q in d if a + i <= q < a + j) or [min(d, key=lambda q: abs(q - a - i))]
            head = np.array([d[q][:3] for q in seen])
            at = np.arange(a + i, a + j)
            cx, cy = [np.interp(at, seen, head[:, q]) for q in (0, 1)]
            out.append((a + i, cx, cy, float(np.median(head[:, 2]))))
    return out


def speakers(S, price):
    """Which row of S to show at each moment: the best total score, where every change of person costs `price`."""
    total, came = S[:, 0].copy(), []
    for now in S.T[1:]:
        best = int(total.argmax())
        change = total[best] - price > total
        came.append(np.where(change, best, np.arange(len(total))))
        total = np.where(change, total[best] - price, total) + now
    who = [int(total.argmax())]
    for step in reversed(came):
        who.append(int(step[who[-1]]))
    return who[::-1]


def calm(v, slack, fps):
    """A camera that stands still while the head moves less than `slack`, and glides when it moves more."""
    held, out = float(np.median(v[: int(fps)])), []
    for x in v:
        held = min(max(held, x - slack), x + slack)
        out.append(held)
    k = int(fps * 0.8)
    soft = np.convolve(np.pad(out, k, 'edge'), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), 'same')
    return soft[k:-k]


def exact(video, start, cuts):
    """The first frame, at 30 a second, of the new shot for each cut found at 10 a second."""
    out = {}
    for c in cuts:
        a = max(0, c - 0.3)
        raw = subprocess.run(
            [
                *('ffmpeg', '-v', 'error', '-ss', f'{start + a:.3f}', '-t', '0.55', '-i', str(video)),
                *('-r', '30', '-vf', 'scale=64:36', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'),
            ],
            stdout=subprocess.PIPE,
        ).stdout
        im = np.frombuffer(raw, np.uint8).reshape(-1, 36 * 64).astype(np.float32)
        if len(im) > 1:
            out[c] = round(a * 30) + 1 + int(np.abs(im[1:] - im[:-1]).mean(1).argmax())
    return out


def upright(info):
    return abs(info['w'] / info['h'] - 9 / 16) < 0.02


def aim(C, cut_frames, fps, dur, w, h, shape):
    """Top left corner and height of the crop for every frame at 30 a second."""
    full = h if w / h > shape else w / shape
    cut_at = {round(c * fps): f for c, f in cut_frames.items()}
    begins = [cut_at.get(i, round(i / fps * 30)) for i, *_ in C] + [round(dur * 30) + 30]
    begins[0] = 0
    camera = []
    for (_, x, y, size), a, b in zip(C, begins, begins[1:]):
        # a small face gets a closer crop, never past 1.6 times
        ch = full if size is None else min(h, max(full / 1.6, min(full, size * w / 0.30 / shape)))
        cw = ch * shape
        x, y = calm(x, 0.12 * cw / w, fps), calm(y, 0.08 * ch / h, fps)
        at = np.linspace(0, len(x) - 1, max(1, b - a))
        left = np.clip(np.interp(at, np.arange(len(x)), x) * w - cw / 2, 0, w - cw)
        top = np.clip(np.interp(at, np.arange(len(y)), y) * h - ch * 0.40, 0, h - ch)
        camera += [(u, v, ch) for u, v in zip(left, top)][: max(0, b - a)]
    return camera


def reframe(video, out, start=0, end=None, mode='auto', W=1080, H=1920):
    info = with_picture(video)
    dur = (end or info['dur']) - start
    io = ['-ss', str(start), '-t', str(dur), '-i', video]
    en = [
        '-c:v',
        'libx264',
        '-preset',
        'veryfast',
        '-crf',
        '15',
        '-r',
        '30',
        '-c:a',
        'aac',
        '-b:a',
        '256k',
        '-pix_fmt',
        'yuv420p',
    ]
    if upright(info):
        ff(*io, '-vf', f'scale={W}:{H}', *en, out)
        return 'already vertical'
    C = None
    if mode == 'auto':
        F, cuts, fps = analyse(video, start, dur, info)
        x = (
            pcm(video)[int(start * SR) : int((start + dur) * SR)]
            if info['audio']
            else np.zeros(int(dur * SR))
        )
        C = path(F, cuts, fps, x, info, dur)
    if not C:
        ff(
            *io,
            '-filter_complex',
            f'split[a][b];[a]scale={W//4}:{H//4}:force_original_aspect_ratio=increase,crop={W//4}:{H//4},gblur=14,eq=brightness=-.12,scale={W}:{H}[bg];[b]scale={W}:-2[f];[bg][f]overlay=0:(H-h)/2',
            *en,
            out,
        )
        return 'whole picture on blur (no face found)'
    w, h = info['w'] // 2 * 2, info['h'] // 2 * 2
    camera = aim(C, exact(video, start, cuts), fps, dur, w, h, W / H)
    p = subprocess.Popen(
        [
            'ffmpeg',
            '-v',
            'error',
            *map(str, io),
            '-vf',
            f'crop={w}:{h}:0:0',
            '-r',
            '30',
            '-f',
            'rawvideo',
            '-pix_fmt',
            'yuv420p',
            '-an',
            '-',
        ],
        stdout=subprocess.PIPE,
        bufsize=10**7,
    )
    q = subprocess.Popen(
        [
            'ffmpeg',
            '-v',
            'error',
            '-y',
            '-f',
            'rawvideo',
            '-pix_fmt',
            'bgr24',
            '-s',
            f'{W}x{H}',
            '-r',
            '30',
            '-i',
            '-',
            *map(str, io),
            '-map',
            '0:v',
            '-map',
            '1:a?',
            '-t',
            str(dur),
            *en,
            str(out),
        ],
        stdin=subprocess.PIPE,
    )
    sz = w * h * 3 // 2
    for x0, y0, ch in camera[: round(dur * 30)]:
        b = p.stdout.read(sz)
        if len(b) < sz:
            break
        im = cv2.cvtColor(np.frombuffer(b, np.uint8).reshape(h * 3 // 2, w), cv2.COLOR_YUV2BGR_I420)
        k = H / ch
        view = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]])
        q.stdin.write(
            cv2.warpAffine(im, view, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes()
        )
    q.stdin.close()
    p.stdout.close()
    p.wait()
    if q.wait():
        raise Stop('The new video could not be written; the reason is above')
    return f'followed the speaker, {len(C)} camera position{"s" if len(C) > 1 else ""}'


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('video')
    p.add_argument('out')
    p.add_argument('--start', type=float, default=0, help='seconds')
    p.add_argument('--end', type=float, help='seconds')
    p.add_argument('--mode', choices=['auto', 'fit'], default='auto')
    a = p.parse_args()
    if not Path(a.video).exists():
        raise Stop(f'No video at {a.video}')
    if Path(a.out).resolve() == Path(a.video).resolve():
        raise Stop('The new file would replace your video', next='give another name for the second file')
    length = with_picture(a.video)['dur']
    if not 0 <= a.start < (a.end or length) <= length + 0.5:
        raise Stop(f'--start and --end must be inside the video, which is {length:.1f} s long')
    Path(a.out).resolve().parent.mkdir(parents=True, exist_ok=True)
    how = reframe(a.video, a.out, a.start, a.end, a.mode)
    print(how)
    made = probe(a.out)
    want = min(a.end or length, length) - a.start
    checks = [
        dict(name='size', ok=(made['w'], made['h']) == (1080, 1920), value=f"{made['w']}x{made['h']}"),
        dict(name='length', ok=abs(made['dur'] - want) < 0.2, value=f"{made['dur']:.2f} s"),
    ]
    return 0 if report.done(files=dict(video=a.out), checks=checks, how=how) else 1


if __name__ == '__main__':
    report.run(main)
