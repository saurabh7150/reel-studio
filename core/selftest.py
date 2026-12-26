"""Tries every part of the studio on this computer and writes selftest-report.txt, to send back if something fails.

  selftest.py [--quick]     --quick leaves out the speed test and the speech test

The report holds program versions, times and error texts. Your name and folder names are taken out of it.
"""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / 'editor'), str(ROOT / 'fx'), str(ROOT / 'sound')]
from core import report  # noqa: E402

REPORT = ROOT / 'selftest-report.txt'
SPEECH = ROOT / 'tests/speech.mp3'


def private(text):
    """Without the person's name: home folder, studio folder, user and computer name."""
    text = str(text)
    for path, name in ((ROOT, '<studio>'), (Path(tempfile.gettempdir()), '<temp>'), (Path.home(), '<home>')):
        for form in {str(path), path.as_posix(), str(path).replace('\\', '\\\\')}:
            text = re.sub(re.escape(form), lambda m: name, text, flags=re.I if os.name == 'nt' else 0)
    for word in {os.environ.get('USERNAME'), os.environ.get('USER'), platform.node()}:
        if word and len(word) > 2 and word.lower() not in ('root', 'user', 'admin'):
            text = re.sub(rf'(?<![\w]){re.escape(word)}(?![\w])', '<name>', text, flags=re.I)
    return text


def output(*cmd):
    r = subprocess.run(
        [str(c) for c in cmd], capture_output=True, encoding='utf-8', errors='replace', timeout=900
    )
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-900:])
    return r.stdout.strip()


class Tests:
    def __init__(self):
        # a folder with a space and Hindi letters: exactly what breaks careless tools
        self.folder = Path(tempfile.mkdtemp()) / 'self test नमूना'
        self.folder.mkdir()

    def programs(self):
        import cv2
        import numpy
        import onnxruntime
        import scipy

        ff = output('ffmpeg', '-version').split('\n')[0].split(' Copyright')[0]
        chrome = output('node', ROOT / 'fx/lib/where-chrome.mjs')
        packages = ', '.join(f'{m.__name__} {m.__version__}' for m in (cv2, numpy, scipy, onnxruntime))
        return f"node {output('node', '--version')}, {ff}, {Path(chrome).name}, {packages}"

    def plan(self, name, effects, **more):
        d = self.folder / name
        d.mkdir(exist_ok=True)
        f = d / 'plan.json'
        f.write_text(json.dumps(dict(effects=effects, **more), ensure_ascii=False), encoding='utf-8')
        return f

    def pictures(self):
        """Flat drawing, 3D, glass and Hindi letters."""
        import cv2
        import numpy as np

        effects = [
            dict(fx='tight-type', opts=dict(text='SELF|TEST')),
            dict(fx='golden-slam', opts=dict(text='3D')),
            dict(fx='glass-pill', opts=dict(text='Glass')),
            dict(fx='cap-basic', words=[dict(w='नमस्ते', s=0, e=1), dict(w='₹500', s=1, e=2)]),
        ]
        for i, e in enumerate(effects):
            e.update(start=i * 2, end=i * 2 + 2)
        plan = self.plan('pictures', effects, duration=8)
        at = ['1.5', '3.5', '5.5', '6.8']
        output('node', ROOT / 'fx/render.mjs', plan, plan.parent, '--still', ','.join(at), '--scale', '.4')
        spread = []
        for t in at:
            im = cv2.imdecode(np.fromfile(str(plan.parent / f't{float(t):.2f}.jpg'), np.uint8), 1)
            spread.append(round(float(im.std())))
        if min(spread) < 4:
            raise RuntimeError(f'a picture came out empty: contrast {spread}')
        return f'4 of 4 drawn, contrast {spread}'

    def film(self):
        """A short film with sound, through the same path as every reel."""
        from core import film

        plan = self.plan(
            'film',
            [
                dict(fx='tight-type', start=0, end=1.5, opts=dict(text='REEL|STUDIO')),
                dict(fx='glass-pill', start=1.5, end=3, opts=dict(text='It works')),
            ],
            duration=3,
        )
        made, checks = film.render(plan.parent)
        bad = [f"{c['name']} {c['value']}" for c in checks if not c['ok']]
        if bad:
            raise RuntimeError('; '.join(bad))
        return ', '.join(c['value'] for c in checks)

    def cutout(self):
        """The model that cuts a person out of the background."""
        import numpy as np
        import onnxruntime as ort

        s = ort.InferenceSession(str(ROOT / 'fx/models/modnet.onnx'), providers=['CPUExecutionProvider'])
        x = np.zeros((1, 3, 512, 288), np.float32)
        t0 = time.time()
        for _ in range(3):
            s.run(None, {s.get_inputs()[0].name: x})
        return f'{3 / (time.time() - t0):.1f} pictures a second'

    def listening(self):
        """The speech model, on a short free recording."""
        from common import transcribe

        words = [w['w'] for w in transcribe(SPEECH, 'en')['words']]
        if len(words) < 3:
            raise RuntimeError(f'heard only: {words}')
        return f'heard: {" ".join(words)}'

    def speed(self):
        from core import speed

        found = speed.measure()
        return json.dumps(dict(best=found['best'], results=found['results']))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--quick', action='store_true')
    a = p.parse_args()
    tests = Tests()
    jobs = [
        ('programs', tests.programs),
        ('pictures', tests.pictures),
        ('film', tests.film),
        ('cut-out', tests.cutout),
    ]
    if not a.quick:
        jobs += [('listening', tests.listening), ('speed', tests.speed)]
    lines = [
        'Reel Studio self-test',
        time.strftime('%Y-%m-%d %H:%M'),
        f'{platform.system()} {platform.release()} {platform.version()} {platform.machine()}, '
        f'{os.cpu_count()} cores, Python {platform.python_version()}',
        '',
    ]
    checks = []
    for name, job in jobs:
        print(f'{name} ...', flush=True)
        t0 = time.time()
        try:
            ok, text = True, job()
        except BaseException as e:  # a tool may also stop with SystemExit; the other tests still run
            if isinstance(e, KeyboardInterrupt):
                raise
            more = getattr(e, 'problems', None)
            ok, text = False, f'{type(e).__name__}: {e}' + (f' {more}' if more else '')
        text = private(text)
        lines.append(f"{'ok  ' if ok else 'FAIL'} {name} ({time.time() - t0:.1f} s): {text}")
        checks.append(dict(name=name, ok=ok, value=text if len(text) < 200 else text[:200] + ' ...'))
    shutil.rmtree(tests.folder.parent, ignore_errors=True)
    REPORT.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    ok = report.done(
        files=dict(report=REPORT),
        checks=checks,
        next=(
            'python studio.py speed'
            if all(c['ok'] for c in checks)
            else 'send selftest-report.txt back, it says what failed'
        ),
    )
    return 0 if ok else 1


if __name__ == '__main__':
    report.run(main)
