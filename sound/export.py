#!/usr/bin/env python3
"""Write the studio's own sounds as .wav files, to use in any editor.

export.py list                                   names of the sound effects and the music styles
export.py effects FOLDER [whoosh,pop]            all sound effects, or the ones you name
export.py music STYLE SECONDS FILE.wav           a music bed (more settings: python sound/music.py --help)
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
import music  # noqa: E402
from sfx import NAMES, RECORDED, SR, make  # noqa: E402

from core import report  # noqa: E402
from core.report import Stop  # noqa: E402


def effects(folder, only=None):
    wrong = [n for n in only or [] if n not in NAMES]
    if wrong:
        raise Stop('No sound called ' + ', '.join(wrong), next='python studio.py sounds')
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    count = 0
    for name in only or NAMES:
        for take in range(len(RECORDED.get(name, 'abc'))):
            wavfile.write(folder / f'{name}-{take + 1}.wav', SR, (make(name, take) * 32767).astype(np.int16))
            count += 1
    return count


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('job', nargs='?', choices=['list', 'effects', 'music'], default='list')
    p.add_argument('rest', nargs='*')
    a = p.parse_args()
    if a.job == 'effects':
        folder = a.rest[0] if a.rest else 'sounds'
        count = effects(folder, a.rest[1].split(',') if len(a.rest) > 1 else None)
        print(f'{count} files in {folder}')
        report.done(files=dict(folder=folder), count=count)
    elif a.job == 'music':
        if len(a.rest) != 3 or not a.rest[1].replace('.', '', 1).isdigit():
            raise Stop(
                'Give a style, seconds and a file', next='python studio.py sounds music upbeat 30 bed.wav'
            )
        info = music.write(a.rest[2], a.rest[0], float(a.rest[1]))
        report.done(files=dict(music=a.rest[2]), **info)
    else:
        print('sound effects: ' + ' '.join(NAMES))
        for name, s in music.STYLES.items():
            print(f"music {name:8} {s['does']}")
        report.done(effects=NAMES, music={k: v['does'] for k, v in music.STYLES.items()})


if __name__ == '__main__':
    report.run(main)
