#!/usr/bin/env python3
"""Turn a clip into what the effects engine needs: frames, face positions, and the person cut out.

  prep.py clip.mp4 workdir [--start S --end E] [--no-person] [--all]
  prep.py --cut workdir --plan plan.json        cut the person out only where this plan needs it

Goes in:   a video file
Comes out: workdir/f/00001.jpg ...   frames, 1080x1920, 30 a second
           workdir/m/00001.png ...   the person's outline for the frames that need it
           workdir/plate.jpg         the empty room, only when an effect asks for it
           workdir/clip.json         length, size and face position for each frame

Cutting out the person is the slowest step in the studio, so it is done only for frames where an effect uses it.
"""

import argparse
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault('OPENCV_LOG_LEVEL', 'ERROR')  # before cv2 is loaded
import cv2  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
MODEL = HERE / 'models/modnet.onnx'
WARM_UP = 3  # frames drawn before a range so its first outline is as calm as the rest
STILL = 0.0035  # average change between two outlines under which the one between them can be blended


def matte_sessions():
    """Several small workers beat one big one: 4.0 against 3.0 frames a second on 4 cores."""
    import onnxruntime as ort

    cores = os.cpu_count() or 4
    have = ort.get_available_providers()
    fast = [p for p in ('CUDAExecutionProvider', 'CoreMLExecutionProvider') if p in have]
    count = 1 if fast else max(1, min(6, cores // 2))
    options = ort.SessionOptions()
    options.intra_op_num_threads = max(1, cores // count)
    return [
        ort.InferenceSession(str(MODEL), options, providers=fast + ['CPUExecutionProvider'])
        for _ in range(count)
    ]


def matte(session, bgr, ref=512):
    """How much of each pixel is the person, 0 to 1. Smaller than the frame: 512 on its short side."""
    h, w = bgr.shape[:2]
    k = ref / min(h, w)
    nw, nh = [max(32, int(round(x * k / 32)) * 32) for x in (w, h)]
    x = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 127.5 - 1
    return session.run(None, {session.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]


def raw_mattes(out, frames):
    """Outlines for these frame numbers. Every second one is blended from its neighbours when little moved."""
    sessions = matte_sessions()
    free = list(sessions)

    def one(i):
        session = free.pop()
        try:
            return i, matte(session, cv2.imread(str(out / f'f/{i + 1:05d}.jpg')))
        finally:
            free.append(session)

    done = {}

    def compute(numbers, label):
        with ThreadPoolExecutor(len(sessions)) as pool:
            for k, (i, m) in enumerate(pool.map(one, numbers), 1):
                done[i] = m
                if k % 60 == 0:
                    print(f'  {label} {k} of {len(numbers)}', flush=True)

    wanted = set(frames)
    ends = {i for i in wanted if i - 1 not in wanted or i + 1 not in wanted}
    compute(sorted(ends | {i for i in wanted if i % 2 == 0}), 'cut-out')
    rest = []
    for i in sorted(wanted - done.keys()):
        a, b = done[i - 1], done[i + 1]
        if np.abs(a - b).mean() < STILL:
            done[i] = (a + b) / 2
        else:
            rest.append(i)
    if rest:
        compute(rest, 'moving frames')
    return done


def write_mattes(out, frames):
    """Make and save the outlines for these frames, calmed so edges don't flicker."""
    frames = sorted(frames)
    n = json.loads((out / 'clip.json').read_text(encoding='utf-8'))['n']
    wanted = set(frames)
    lead = {j for i in frames if i - 1 not in wanted for j in range(max(0, i - WARM_UP), i)}
    raw = raw_mattes(out, [i for i in wanted | lead if i < n])
    previous = None
    last = None
    for i in sorted(raw):
        m = raw[i]
        if previous is not None and last == i - 1:  # calm flicker, but let real movement through
            keep = np.clip(np.abs(m - previous) * 4, 0.45, 1)
            m = previous * (1 - keep) + m * keep
        previous, last = m, i
        if i in wanted:
            alpha = (np.clip((m - 0.05) / 0.9, 0, 1) * 255).astype(np.uint8)
            white = np.full_like(alpha, 255)
            cv2.imwrite(
                str(out / f'm/{i + 1:05d}.png'),
                np.dstack([white, white, white, alpha]),
                [cv2.IMWRITE_PNG_COMPRESSION, 1],
            )


def clean_plate(out, n):
    """The empty room: background seen across the clip, holes behind the person filled softly."""
    picks = list(range(0, n, max(1, n // 12)))
    outlines = {
        i: cv2.imread(str(out / f'm/{i + 1:05d}.png'), -1)[:, :, 3]
        for i in picks
        if (out / f'm/{i + 1:05d}.png').exists()
    }
    for i, m in raw_mattes(out, [i for i in picks if i not in outlines]).items():
        outlines[i] = (np.clip((m - 0.05) / 0.9, 0, 1) * 255).astype(np.uint8)
    total = weight = None
    for i in picks:
        frame = cv2.resize(
            cv2.imread(str(out / f'f/{i + 1:05d}.jpg')), (540, 960), interpolation=cv2.INTER_AREA
        )
        m = cv2.resize(outlines[i], (540, 960))
        w = (cv2.dilate(m, np.ones((25, 25))) < 8).astype(np.float32)[..., None]
        total = frame * w if total is None else total + frame * w
        weight = w if weight is None else weight + w
    # shrink step by step so far-away background flows into the hole, then grow back
    levels = [(total.astype(np.float32), weight)]
    while min(levels[-1][0].shape[:2]) > 2:
        a, w = levels[-1]
        s = (max(1, a.shape[1] // 2), max(1, a.shape[0] // 2))
        half = [cv2.resize(x, s, interpolation=cv2.INTER_AREA) for x in (a, w)]
        levels.append((half[0], half[1].reshape(s[1], s[0], 1)))
    a, w = levels[-1]
    room = a / np.maximum(w, 1e-4) if w.sum() > 0 else np.full_like(a, 90)
    for a, w in levels[-2::-1]:
        bigger = cv2.resize(room, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
        k = np.clip(w * 2, 0, 1)
        room = bigger * (1 - k) + a / np.maximum(w, 1e-4) * k
    cv2.imwrite(
        str(out / 'plate.jpg'), np.clip(room, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92]
    )


def find_faces(files, width, height):
    """The biggest face in each frame as [x, y, w, h], smoothed. Frames without one keep the last seen."""
    detector = cv2.FaceDetectorYN.create(str(HERE / 'models/yunet.onnx'), '', (270, 480), 0.6)
    faces = []
    found = 0
    last = None
    for f in files:
        small = cv2.resize(cv2.imread(str(f)), (270, round(270 * height / width / 2) * 2))
        detector.setInputSize((small.shape[1], small.shape[0]))
        seen = detector.detect(small)[1]
        if seen is not None and len(seen):
            big = max(seen, key=lambda q: q[2] * q[3])
            box = [float(v * width / 270) for v in big[:4]]
            found += 1
            last = box if last is None else [a * 0.7 + b * 0.3 for a, b in zip(last, box)]
        faces.append(last)
    first = next((x for x in faces if x), None)
    return [x or first for x in faces], found


def frames(video, out, start=0.0, end=None, fps=30.0, size='1080x1920', person=True):
    """Save the frames and clip.json. Fast: no cutting out yet."""
    width, height = map(int, size.split('x'))
    out = Path(out)
    for d in ('f', 'm'):
        (out / d).mkdir(parents=True, exist_ok=True)
        for old in (out / d).iterdir():
            old.unlink()
    (out / 'plate.jpg').unlink(missing_ok=True)
    part = ['-ss', str(start)] + (['-t', str(end - start)] if end else [])
    # fill the frame and centre-crop; use editor/reframe.py first when the subject is off centre
    fit = f'scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps={fps}'
    subprocess.run(
        [
            'ffmpeg',
            '-v',
            'error',
            '-y',
            *part,
            '-i',
            str(video),
            '-vf',
            fit,
            '-q:v',
            '2',
            str(out / 'f/%05d.jpg'),
        ],
        check=True,
    )
    files = sorted((out / 'f').iterdir())
    if not files:
        raise SystemExit(f'No pictures could be read from {video}. Is it a video?')
    faces, found = find_faces(files, width, height)
    clip = dict(
        n=len(files),
        fps=fps,
        w=width,
        h=height,
        person=person and found > 0,
        faces=faces,
        src=str(Path(video).resolve()),
        start=start,
    )
    (out / 'clip.json').write_text(json.dumps(clip), encoding='utf-8')
    print(f'{len(files)} frames, face in {found}')
    return clip


def cut_for(plan_file):
    """Make the outlines this plan needs and does not have yet. Returns how many frames were done."""
    plan_file = Path(plan_file).resolve()
    plan = json.loads(plan_file.read_text(encoding='utf-8'))
    if not plan.get('work'):
        return 0
    out = plan_file.parent / plan['work']
    clip = json.loads((out / 'clip.json').read_text(encoding='utf-8'))
    if not clip['person']:
        return 0
    answer = subprocess.run(
        ['node', str(HERE / 'render.mjs'), str(plan_file), '--needs'],
        stdout=subprocess.PIPE,
        check=True,
        encoding='utf-8',
    )
    needs = json.loads(answer.stdout)
    todo = [i for i in needs['frames'] if not (out / f'm/{i + 1:05d}.png').exists()]
    print(f"cut-out: needed on {len(needs['frames'])} of {clip['n']} frames, {len(todo)} to make", flush=True)
    if todo:
        write_mattes(out, todo)
    if needs['plate'] and not (out / 'plate.jpg').exists():
        clean_plate(out, clip['n'])
    return len(todo)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('video', nargs='?')
    p.add_argument('out', nargs='?')
    p.add_argument('--start', type=float, default=0)
    p.add_argument('--end', type=float)
    p.add_argument('--fps', type=float, default=30)
    p.add_argument('--size', default='1080x1920')
    p.add_argument('--no-person', action='store_true', help='the clip has no person to cut out')
    p.add_argument('--all', action='store_true', help='cut out every frame now')
    p.add_argument('--cut', metavar='WORKDIR', help='only add the cut-outs that --plan needs')
    p.add_argument('--plan')
    a = p.parse_args()
    if a.cut or (a.plan and not a.video):
        cut_for(a.plan)
        return
    if not a.video or not a.out:
        p.error('give a video and a work folder')
    clip = frames(a.video, a.out, a.start, a.end, a.fps, a.size, not a.no_person)
    if a.all and clip['person']:
        write_mattes(Path(a.out), range(clip['n']))
        clean_plate(Path(a.out), clip['n'])


if __name__ == '__main__':
    main()
