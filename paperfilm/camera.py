"""The film look: paper scenes built from real cards in Blender, with real light and shadows.

  footage(plan_file)          ->  plan for fx/render.mjs, with the paper scenes as its clip
  footage(plan_file, [1.2])   ->  the same for a few moments only, half size and quick
  blender()                   ->  the command that runs Blender here, or None
  problems(plan)              ->  what the film look cannot draw

How: fx/film.mjs notes where every card of every paper effect is, 12 poses a second. Here the cards become outlines
and are stacked so that none cuts through another. shoot.py photographs each pose. tears.py rips the last picture of
a scene off the next one. Captions and all effects that are not paper are drawn on top by the usual engine.

Pictures are kept in PROJECT/film/shots under a name made from all that is in them, so a second run only takes
those that changed.
"""

import base64
import hashlib
import importlib.util
import json
import multiprocessing
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [p for p in (str(ROOT), str(HERE)) if p not in sys.path]
from core.report import Stop  # noqa: E402

POSES, FPS = 12, 30
SIZE, SMALL = (1080, 1920), (540, 960)
SAMPLES = 3  # with noise removal; more takes longer and looks the same
FAR = 26  # height of the camera, as in fx/web/paper.js
ALONE = 'python studio.py setup --film'


# ---------- Blender ----------
def blender():
    """The command in front of job.json, or None. The bpy package is used first, then the Blender app."""
    if importlib.util.find_spec('bpy'):
        return [sys.executable, str(HERE / 'shoot.py')]
    places = [os.environ.get('BLENDER'), shutil.which('blender')]
    places.append('/Applications/Blender.app/Contents/MacOS/Blender')
    if platform.system() == 'Windows':
        folder = Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'Blender Foundation'
        places += sorted(folder.glob('Blender */blender.exe'), reverse=True)
    app = next((str(p) for p in places if p and Path(p).is_file()), None)
    return app and [app, '-b', '--factory-startup', '-P', str(HERE / 'shoot.py'), '--']


def need_blender():
    command = blender()
    if not command:
        raise Stop(
            'The film-paper look needs Blender, which is not installed',
            next=f'{ALONE}   (about 430 MB, once), or use the quick look: --look paper',
        )
    return command


# ---------- what belongs to the film, and what is drawn on top ----------
def is_paper(name):
    from core.plan import effects

    e = effects().get(name) or {}
    return bool(e.get('film')) and e['kind'] != 'transition'


def is_change(name):
    from tears import CHANGES

    return name in CHANGES


def problems(plan):
    out = []
    if plan.get('work'):
        out.append(('work', 'the film look has no place for a filmed clip', 'take "film" or "work" out'))
    for i, e in enumerate(plan.get('effects') or []):
        name = str(e.get('fx')) if isinstance(e, dict) else ''
        if name.startswith('bg-') and not name.startswith('bg-paper-'):
            out.append(
                (
                    f'effects[{i}] {name}',
                    'this background would hide the paper scene',
                    'use a bg-paper-... background, or another look',
                )
            )
    return [dict(level='error', code='film', where=a, problem=b, fix=c) for a, b, c in out]


# ---------- cards ----------
def letters(step):
    """Outline of drawn letters: whatever font or script the browser used."""
    import cv2
    import numpy as np
    from shapely.geometry import Polygon

    png = np.frombuffer(base64.b64decode(step['mask']), np.uint8)
    mask = cv2.imdecode(png, cv2.IMREAD_UNCHANGED)[..., 3]
    mask = cv2.copyMakeBorder(mask, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    lines, tree = cv2.findContours((mask > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = Polygon()
    for line, (_, _, _, parent) in sorted(zip(lines, tree[0] if len(lines) else []), key=lambda q: q[1][3]):
        p = cv2.approxPolyDP(line, 0.9, True)[:, 0].astype(float)
        if len(p) < 3:
            continue
        ring = Polygon([(step['x'] + (a - 0.5) / step['u'], step['y'] - (b - 0.5) / step['u']) for a, b in p])
        out = out.union(ring.buffer(0)) if parent < 0 else out.difference(ring.buffer(0))
    return out


def outline(steps):
    """The steps of a shape (add, cut, keep) as one outline."""
    from shapely.geometry import LineString, Polygon

    out = Polygon()
    for q in steps:
        if 'shape' in q:
            s = outline(q['shape'])
        elif 'mask' in q:
            s = letters(q)
        elif q.get('line'):
            s = LineString(q['p']).buffer(q['line'] / 2, quad_segs=6)
        else:
            s = Polygon(q['p']).buffer(0)
        if q.get('grow'):
            s = s.buffer(q['grow'], quad_segs=6)
        out = dict(add=out.union, cut=out.difference, keep=out.intersection)[q['how']](s)
    return out


def cut_out(card):
    """A card as shoot.py wants it, and its corners."""
    shape = outline(card['shape']).simplify(0.0015)
    parts = [g for g in getattr(shape, 'geoms', [shape]) if g.geom_type == 'Polygon' and g.area > 1e-5]
    rings = [
        [[round(x, 4), round(y, 4)] for x, y in ring.coords[:-1]]
        for g in parts
        for ring in (g.exterior, *g.interiors)
    ]
    thick = round(card['thick'] * 2.2, 4) or 0.008  # print is as thin as it can be
    made = dict(rings=[r for r in rings if len(r) > 2], colour=card['colour'], thick=thick)
    made['gap'] = 0.004 + 0.035 * card['lift']  # air under the card, which gives it a shadow
    made['name'] = hashlib.sha1(json.dumps(made).encode()).hexdigest()[:12]
    made['box'] = shape.bounds if parts else None
    return made


def stack(items, cards):
    """Lift every card over those it covers. The picture stays as it was drawn: higher cards are made smaller."""
    import numpy as np

    n = len(items)
    boxes, tops = np.zeros((n, 4)), np.zeros(n)
    out = []
    for i, (name, a, b, c, d, e, f, z, alpha) in enumerate(items):
        card = cards[name]
        x0, y0, x1, y1 = card['box']
        x = [a * p + c * q + e for p in (x0, x1) for q in (y0, y1)]
        y = [b * p + d * q + f for p in (x0, x1) for q in (y0, y1)]
        box = boxes[i] = min(x), min(y), max(x), max(y)
        under = boxes[:i]
        meets = (under[:, 0] < box[2]) & (under[:, 2] > box[0]) & (under[:, 1] < box[3]) & (under[:, 3] > box[1])
        low = max(z, (tops[:i][meets].max() + card['gap']) if meets.any() else -9)
        tops[i] = low + card['thick']
        if box[0] > 6.5 or box[2] < -6.5 or box[1] > 10 or box[3] < -10:
            continue
        middle = low + card['thick'] / 2
        k = (FAR - middle) / (FAR - z)
        out.append((name, *[round(float(v) * k, 4) for v in (a, b, c, d, e, f)], round(float(middle), 4), alpha))
    return out


def fibre(file):
    """Paper from close by, as greys; it repeats without a seam."""
    import cv2
    import numpy as np
    from scipy.ndimage import gaussian_filter

    if not file.exists():
        r, n = np.random.default_rng(3), 1024

        def layer(size):
            g = gaussian_filter(r.standard_normal((n, n)), size, mode='wrap')
            return g / g.std()

        o = 0.55 * layer(1.1) + 0.5 * layer(3) + 0.5 * layer(60) + 0.45 * (layer((0.6, 5)) + layer((5, 0.6)))
        grey = np.uint8(np.clip(o / o.std() * 0.16 + 0.5, 0, 1) * 255)
        cv2.imencode('.png', grey)[1].tofile(str(file))
    return file


# ---------- taking the pictures ----------
def record(plan_file, plan, poses, folder):
    """Where every card is in these poses: ({name: card}, {pose: items})"""
    paper = [e for e in plan['effects'] if is_paper(e['fx'])]
    # backgrounds first: everything else lies on them
    paper.sort(key=lambda e: not e['fx'].startswith('bg-'))
    small = dict(duration=plan['duration'], effects=paper)
    if plan.get('people'):
        small['people'] = plan['people']
    if plan.get('words'):
        words = plan['words']
        small['words'] = words if isinstance(words, list) else os.path.relpath(plan_file.parent / words, folder)
    (folder / 'paper.json').write_text(json.dumps(small, ensure_ascii=False), encoding='utf-8')
    done = subprocess.run(
        ['node', str(ROOT / 'fx/film.mjs'), str(folder / 'paper.json'), str(folder / 'cards.json')]
        + [','.join(map(str, poses))]
    )
    if done.returncode:
        raise Stop('The paper scenes could not be laid out; the reason is above')
    data = json.loads((folder / 'cards.json').read_text(encoding='utf-8'))
    (folder / 'cards.json').unlink()
    cards = {name: cut_out(c) for name, c in data['cards'].items()}
    for items in data['poses'].values():
        for q in items:
            if q[8] < 0.995:
                cards[q[0]]['clear'] = True
    return cards, {
        int(p): stack([q for q in items if cards[q[0]]['box']], cards) for p, items in data['poses'].items()
    }


def shoot(shots, cards, folder, size):
    """Take the pictures that are not there yet. shots: {pose: items} -> {pose: file}"""
    store = folder / 'shots'
    store.mkdir(parents=True, exist_ok=True)
    code = hashlib.sha1((HERE / 'shoot.py').read_bytes()).hexdigest()
    files, todo, used = {}, [], {}
    for pose, items in sorted(shots.items()):
        seen, named = {}, {}
        for q in sorted(items, key=lambda q: q[0]):  # two cards that are the same get a number each
            card = cards[q[0]]
            k = seen[card['name']] = seen.get(card['name'], 0) + 1
            named[q[0]] = f"{card['name']}-{k}"
            used[named[q[0]]] = {a: card[a] for a in ('rings', 'colour', 'thick', 'clear') if a in card}
        final = [(named[q[0]], *q[1:]) for q in items]
        clear = [bool(cards[q[0]].get('clear')) for q in items]
        key = hashlib.sha1(json.dumps([code, size, SAMPLES, final, clear]).encode()).hexdigest()[:20]
        files[pose] = store / f'{key}.jpg'
        if not files[pose].exists() and all(s['file'] != str(files[pose]) for s in todo):
            todo.append(dict(file=str(files[pose]), cards=final))
    if not todo:
        return files
    command = need_blender()
    cores = os.cpu_count() or 4
    crews = max(1, min(4, cores // 2, len(todo)))
    if len(todo) < len(files):
        print(f'{len(files) - len(todo)} of {len(files)} pictures are kept from before', flush=True)
    print(f'{len(todo)} pictures to take in Blender', flush=True)
    begun, count, jobs = time.time(), [0], []
    lock = threading.Lock()

    def follow(process, log):
        for line in process.stdout:
            if not line.startswith('SHOT'):
                log.append(line)
                del log[:-25]
                continue
            with lock:
                count[0] += 1
                n = count[0]
                if n == 12 or n % 25 == 0 or n == len(todo):
                    left = (time.time() - begun) / n * (len(todo) - n) / 60
                    print(f'  {n} of {len(todo)}, about {left:.0f} min left', flush=True)

    for k in range(crews):
        part = todo[len(todo) * k // crews : len(todo) * (k + 1) // crews]
        names = {q[0] for s in part for q in s['cards']}
        job = folder / f'job{k}.json'
        data = dict(size=size, samples=SAMPLES, threads=-(-cores // crews), paper=str(fibre(folder / 'fibre.png')))
        data.update(cards={n: used[n] for n in names}, shots=part)
        if os.environ.get('STUDIO_FILM_CPU'):
            data['gpu'] = False
        job.write_text(json.dumps(data), encoding='utf-8')
        process = subprocess.Popen(
            [*command, str(job)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding='utf-8',
            errors='replace',
        )
        log = []
        reader = threading.Thread(target=follow, args=(process, log), daemon=True)
        reader.start()
        jobs.append((process, reader, log, job))
    try:
        for process, reader, _, _ in jobs:
            process.wait()
            reader.join()
    finally:
        for process, *_ in jobs:
            if process.poll() is None:
                process.kill()
    missing = [s for s in todo if not Path(s['file']).exists()]
    if missing:
        tail = ''.join(next((log for p, _, log, _ in jobs if p.returncode or log), []))
        print(tail, file=sys.stderr)
        raise Stop(
            f'Blender stopped before {len(missing)} of {len(todo)} pictures were taken',
            next='run the same command again; the pictures that are there are kept',
        )
    for *_, job in jobs:
        job.unlink()
    return files


# ---------- the clip under the captions ----------
def picture_of(file):
    import cv2
    import numpy as np

    im = cv2.imdecode(np.fromfile(str(file), np.uint8), cv2.IMREAD_COLOR)
    return im if im.shape[1] == SIZE[0] else cv2.resize(im, SIZE, interpolation=cv2.INTER_CUBIC)


def torn_picture(job):
    """One picture of a scene change. Runs in its own process."""
    import cv2
    from tears import change

    name, old, new, pose, seed, out = job
    im = change(name, picture_of(old)[..., ::-1], picture_of(new)[..., ::-1], pose, seed)
    cv2.imencode('.jpg', im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])[1].tofile(str(out))


def changes(plan):
    """[(name, first pose of the new scene, seed)]"""
    starts = [e['start'] for e in plan['effects'] if e['fx'].startswith('bg-')]
    out = []
    for e in sorted((e for e in plan['effects'] if is_change(e['fx'])), key=lambda e: e['start']):
        middle = (e['start'] + e['end']) / 2
        at = min(starts, key=lambda s: abs(s - middle), default=middle)
        at = at if abs(at - middle) < 0.3 else middle
        first = int(-(-(at * POSES - 0.5) // 1))
        if first > 0:
            out.append((e['fx'], first, int(e.get('seed') or len(out) + 1)))
    return out


def footage(plan_file, times=None):
    from tears import POSES as LONG

    plan_file = Path(plan_file).resolve()
    plan = json.loads(plan_file.read_text(encoding='utf-8'))
    need_blender()
    folder = plan_file.parent / 'film'
    work = folder / ('look' if times else 'clip')
    (work / 'f').mkdir(parents=True, exist_ok=True)
    total = round(plan['duration'] * FPS)
    pose_of = lambda i: int(i / FPS * POSES + 1e-6)
    frames = range(total) if times is None else sorted({min(total - 1, int(t * FPS + 1e-4)) for t in times})
    tears = {first + k: (name, first, k, seed) for name, first, seed in changes(plan) for k in range(LONG)}
    wanted = {pose_of(i) for i in frames}
    wanted |= {tears[p][1] - 1 for p in wanted if p in tears}
    cards, shots = record(plan_file, plan, sorted(wanted), folder)
    files = shoot(shots, cards, folder, SMALL if times else SIZE)

    pictures, jobs = {}, []
    for p in {pose_of(i) for i in frames}:
        pictures[p] = files[p]
        if p in tears:
            name, first, k, seed = tears[p]
            code = hashlib.sha1((HERE / 'tears.py').read_bytes()).hexdigest()
            key = hashlib.sha1(f'{code} {name} {files[first - 1].stem} {files[p].stem} {k} {seed}'.encode())
            pictures[p] = folder / 'shots' / f'{key.hexdigest()[:20]}.jpg'
            if not pictures[p].exists():
                jobs.append((name, files[first - 1], files[p], k, seed, pictures[p]))
    if jobs:
        # new processes, not copies of this one: a copy can wait for ever on a lock that OpenCV held
        fresh = multiprocessing.get_context('spawn')
        with ProcessPoolExecutor(min(4, os.cpu_count() or 1), mp_context=fresh) as pool:
            list(pool.map(torn_picture, jobs))

    # "src" names all pictures, so that saved parts of the film are drawn again only when one of them is another
    src = hashlib.sha1(' '.join(pictures[pose_of(i)].stem for i in frames).encode()).hexdigest()
    clip = json.dumps(dict(n=total, fps=FPS, w=1080, h=1920, person=False, faces=[None] * total, src=src, start=0))
    note = work / 'clip.json'
    names = {f'{i + 1:05d}.jpg': pictures[pose_of(i)] for i in frames}
    there = {f.name for f in (work / 'f').iterdir()}
    if there != set(names) or not note.exists() or note.read_text(encoding='utf-8') != clip:
        note.unlink(missing_ok=True)
        for f in (work / 'f').iterdir():
            f.unlink()
        for name, picture in names.items():
            shutil.copyfile(picture, work / 'f' / name)
        note.write_text(clip, encoding='utf-8')
    if times is None:  # keep the pictures of this version, and the small ones for the stills
        keep = set(files.values()) | set(pictures.values())
        for f in (folder / 'shots').glob('*.jpg'):
            if f not in keep and f.stat().st_size > 0 and picture_size(f) == SIZE:
                f.unlink()

    top = dict(plan, work=work.name)
    top.pop('film', None)
    top['effects'] = [
        dict(e, images=str((plan_file.parent / e['images']).resolve())) if e.get('images') else e
        for e in plan['effects']
        if not is_paper(e['fx']) and not is_change(e['fx'])
    ]
    for key in ('words', 'audio'):
        if isinstance(top.get(key), str):
            top[key] = str(plan_file.parent / top[key])
    over = folder / ('look.json' if times else 'top.json')
    over.write_text(json.dumps(top, ensure_ascii=False, indent=1), encoding='utf-8')
    return over


def picture_size(file):
    from PIL import Image

    with Image.open(file) as im:
        return im.size
