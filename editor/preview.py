#!/usr/bin/env python3
"""Look at a project in your browser: play it with its sound, move through it, change words, colours and timing.

  preview.py PROJECT [--port 8770] [--no-browser]

It draws with the same engine as the film, so what you see is what you get. Save writes plan.json (the version from
before your first change is kept as plan-before.json) and runs the plan check. Stop it with Ctrl+C.
Only this computer can open the page.
"""

import argparse
import signal
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / 'editor'), str(ROOT / 'fx')]
from core import film, report  # noqa: E402
from core import plan as plans  # noqa: E402
from core.report import Stop  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('project')
    p.add_argument('--port', type=int, default=8770)
    p.add_argument('--no-browser', action='store_true', help='only print the address')
    a = p.parse_args()
    plan_file, _ = plans.load(a.project)
    film.place_cues(plan_file)
    film.sound(plan_file)
    import prep

    prep.cut_for(plan_file)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))  # so that the page's server stops with this program
    server = subprocess.Popen(
        [
            'node',
            str(ROOT / 'fx/preview.mjs'),
            str(plan_file),
            '--python',
            sys.executable,
            '--port',
            str(a.port),
        ],
        stdout=subprocess.PIPE,
        encoding='utf-8',
    )
    try:
        line = server.stdout.readline()
        if not line.startswith('PREVIEW '):
            raise Stop('The preview could not start; the reason is above')
        address = line.split()[1]
        print(f'open {address} in your browser; stop with Ctrl+C', flush=True)
        report.done(address=address)
        if not a.no_browser:
            webbrowser.open(address)
        return server.wait()
    except KeyboardInterrupt:
        return 0
    finally:
        server.terminate()


if __name__ == '__main__':
    report.run(main)
