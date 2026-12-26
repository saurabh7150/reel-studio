"""Finds the fastest way to draw on this computer (graphics card or not, how many pages at once) and remembers it.

speed.py        writes .studio.json, which the renderer reads
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from core import report  # noqa: E402
from core.report import Stop  # noqa: E402

SAVED = ROOT / '.studio.json'


def measure():
    r = subprocess.run(
        ['node', str(ROOT / 'fx/render.mjs'), '--speed'],
        stdout=subprocess.PIPE,
        encoding='utf-8',
        timeout=900,
    )
    if r.returncode:
        raise Stop('The speed test could not draw; the reason is above', next='python studio.py check')
    return json.loads(r.stdout.strip().split('\n')[-1])


def main():
    if {'-h', '--help'} & set(sys.argv):
        print(__doc__)
        return
    found = measure()
    for r in found['results']:
        print(
            f"  {'graphics card' if r['gpu'] else 'processor':14} {r['jobs']} pages  {r['fps']:5} pictures a second"
        )
    best = found['best']
    # fewer pages use less memory, so more pages must be clearly faster to be worth it
    for r in sorted(found['results'], key=lambda r: r['jobs']):
        if r['gpu'] == best['gpu'] and r['fps'] > best['fps'] * 0.94:
            best = r
            break
    saved = dict(gpu=best['gpu'], jobs=best['jobs'])
    SAVED.write_text(json.dumps(saved), encoding='utf-8')
    if not any(r['gpu'] for r in found['results']):
        print('no graphics card that Chrome can use, so the processor draws')
    print(f"kept: {'graphics card' if best['gpu'] else 'processor'}, {best['jobs']} pages")
    report.done(files=dict(settings=SAVED), best=best, results=found['results'])


if __name__ == '__main__':
    report.run(main)
