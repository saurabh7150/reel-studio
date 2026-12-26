"""Recorded sounds and instrument notes, all CC0. See build_bank.py for where each one comes from.

shot('kick')               one recording, mono, 48 kHz
note('piano', 60, 1.2)     a note at MIDI pitch 60 for 1.2 s, from the nearest recorded note
"""

import json
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 48000
HERE = Path(__file__).resolve().parent


@lru_cache(1)
def _all():
    r = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', str(HERE / 'bank.flac'), '-f', 's16le', '-ac', '1', '-'],
        capture_output=True,
        check=True,
    )
    index = json.loads((HERE / 'bank.json').read_text(encoding='utf-8'))
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768, index


def names():
    return list(_all()[1])


def shot(name):
    sound, index = _all()
    at, n = index[name][:2]
    return sound[at : at + n]


@lru_cache(512)
def note(kind, midi, seconds):
    index = _all()[1]
    best = min((k for k in index if k.startswith(kind + '-')), key=lambda k: abs(index[k][2] - midi))
    x = shot(best)
    rate = 2 ** ((midi - index[best][2]) / 12)
    n = min(int(seconds * SR), int(len(x) / rate) - 1)
    y = np.interp(np.arange(n) * rate, np.arange(len(x)), x)
    k = min(n, int(min(0.09, seconds / 3) * SR))
    y[-k:] *= np.linspace(1, 0, k)
    return y
