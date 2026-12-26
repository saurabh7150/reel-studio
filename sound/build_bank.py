#!/usr/bin/env python3
"""How sound/bank.flac was made. You only need this to add or change a recording.

  build_bank.py FOLDER      FOLDER holds raw/ID.wav, piano/NOTE.wav, zither/NOTE.wav and lute/NOTE.wav

Every recording is CC0 (no rights reserved): one-shots from FSD50K (freesound.org sound IDs below),
instruments from the Versilian Community Sample Library. Each is cut, cleaned, tuned and joined into one file;
bank.json says where each one starts.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

SR = 48000
HERE = Path(__file__).resolve().parent
NOTES = dict(C=0, Cs=1, D=2, Ds=3, E=4, F=5, Fs=6, G=7, Gs=8, A=9, As=10, B=11)


def load(path):
    r = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
        capture_output=True,
        check=True,
    )
    x = np.frombuffer(r.stdout, np.float32).astype(float)
    return x - x.mean()


def highpass(x, f):
    return sosfiltfilt(butter(2, f, 'high', fs=SR, output='sos'), x)


def stretch(x, rate):
    """Faster and higher (rate over 1) or slower and lower."""
    at = np.arange(int(len(x) / rate)) * rate
    return np.interp(at, np.arange(len(x)), x)


def piece(folder, i, at=None, d=1.0, hp=60, rate=1.0, out=0.06, level=0):
    """d seconds of recording i, from its first loud moment or from `at` seconds."""
    x = load(folder / f'raw/{i}.wav')
    if at is None:
        at = max(0, np.argmax(np.abs(x) > 0.06 * np.abs(x).max()) / SR - 0.001)
    x = stretch(x[int(max(0, at - 0.006) * SR) :][: int(d * SR * rate)], rate)
    x = highpass(x, hp)
    k = min(int(out * SR), len(x))
    x[-k:] *= np.linspace(1, 0, k)
    x[:96] *= np.linspace(0, 1, min(96, len(x)))
    return x / np.abs(x).max() * 10 ** (level / 20)


def layer(*parts):
    """Several (sound, start) on top of each other."""
    n = max(len(x) + int(t * SR) for x, t in parts)
    y = np.zeros(n)
    for x, t in parts:
        y[int(t * SR) : int(t * SR) + len(x)] += x
    return y


def shots(folder):
    p = lambda i, **k: piece(folder, i, **k)
    clap = lambda: layer(
        (p(388544, d=0.35, hp=300), 0),
        (p(388543, d=0.3, hp=300, level=-3), 0.012),
        (p(432910, d=0.4, hp=250, level=-3), 0.006),
    )  # noqa: E501
    return {
        # ---- drums
        'kick': layer((p(191600, d=0.4, hp=38, out=0.12), 0), (p(332668, at=0.05, d=0.2, hp=90, level=-9), 0)),
        'kick-soft': layer((p(422316, d=0.4, hp=42), 0), (p(422325, d=0.2, hp=200, level=-8), 0)),
        'boom-808': p(81754, d=1.6, hp=28, out=0.5),
        'snare': p(91793, d=0.35, hp=110, out=0.1),
        'clap': clap(),
        'snap': p(169619, d=0.3, hp=300, out=0.1),
        'hat': p(45057, d=0.12, hp=3500, out=0.05),
        'hat-open': p(45063, at=0.0, d=0.45, hp=3500, out=0.25),
        'shaker': p(99841, d=0.16, hp=2500),
        'tambourine': p(99856, d=0.22, hp=2500),
        'crash': p(29776, d=2.6, hp=350, out=1.4),
        'na': p(130421, d=0.5),
        'tas': p(130426, d=0.5),
        'tun': p(130416, d=0.9, out=0.2),
        'te': p(130418, d=0.2),
        'ka': p(130407, d=0.25),
        'ghe': p(130404, d=0.9, hp=35, out=0.2),
        'ghe-short': p(130411, d=0.6, hp=35, out=0.2),
        # ---- sound effects; a name with a number is another take of the same sound
        'whoosh-1': p(402194, d=0.8, hp=90, out=0.3),
        'whoosh-2': p(402204, d=0.9, hp=150, out=0.4),
        'swipe-1': p(402209, d=0.45, hp=90, out=0.15),
        'swipe-2': p(402262, d=0.45, hp=90, out=0.15),
        'swipe-3': p(402196, d=0.45, hp=90, out=0.15),
        'pop-1': p(353241, at=0.13, d=0.18, hp=200),
        'pop-2': p(353241, at=0.13, d=0.18, hp=200, rate=1.12),
        'pop-3': p(353241, at=0.13, d=0.18, hp=200, rate=1.24),
        'thud-1': layer((p(332668, at=0.05, d=0.4, hp=36), 0), (p(389665, d=0.4, hp=60, level=-5), 0)),
        'slam-1': layer((p(369117, d=0.5, hp=40), 0), (p(148997, at=0.02, d=0.3, hp=200, level=-2), 0), (clap() * 0.4, 0)),  # noqa: E501
        'impact-1': layer((p(400997, at=0.27, d=1.6, hp=28, out=0.8), 0), (p(430977, d=2.2, hp=30, out=1.2, level=-3), 0), (p(422316, d=0.4, hp=42, level=1), 0)),  # noqa: E501
        'stamp-1': layer((p(332668, at=0.05, d=0.35, hp=45), 0), (p(328768, at=0.31, d=0.2, hp=500, level=-9), 0), (p(319154, at=9.5, d=0.2, hp=200, level=-5), 0)),  # noqa: E501
        'paper-1': layer((p(319154, at=2.16, d=0.3, hp=150), 0), (p(148995, at=0.21, d=0.18, hp=200, level=-7), 0)),  # noqa: E501
        'paper-2': layer((p(319154, at=7.57, d=0.3, hp=150), 0), (p(148995, at=0.21, d=0.18, hp=200, level=-7), 0)),  # noqa: E501
        'paper-3': layer((p(319154, at=12.9, d=0.3, hp=150), 0), (p(332668, at=0.05, d=0.2, hp=60, level=-9), 0)),  # noqa: E501
        'page-1': layer((p(382654, at=13.23, d=0.45, hp=200, out=0.2), 0), (p(402209, d=0.4, hp=200, level=-8), 0)),  # noqa: E501
        'flutter-1': layer((p(319154, at=22.51, d=0.9, hp=400, out=0.4), 0), (p(382654, at=12.95, d=0.8, hp=400, out=0.4, level=-5), 0.02)),  # noqa: E501
        'rip-1': p(390877, at=0.71, d=0.6, hp=250, out=0.25, rate=1.15),
        'rip-2': p(390877, at=1.43, d=0.6, hp=250, out=0.25, rate=1.15),
        'rip-3': p(390877, at=1.81, d=0.6, hp=250, out=0.25, rate=1.15),
        'crumple-1': p(426256, at=0.43, d=0.55, hp=250, out=0.25),
        'crumple-2': p(426256, at=1.68, d=0.55, hp=250, out=0.25),
        'coin-1': p(400115, at=0.2, d=0.55, hp=600, out=0.3),
        'coins-1': layer((p(395824, d=1.5, hp=700, out=0.8), 0), (p(391951, at=0.57, d=1.6, hp=700, out=0.8, level=-1), 0.1)),  # noqa: E501
        'snip-1': layer((p(397609, at=0.39, d=0.3, hp=200), 0), (p(424988, at=0.38, d=0.4, hp=800, level=-2), 0)),
        'lock-1': layer((p(328768, at=0.31, d=0.25, hp=250), 0), (p(400997, at=0.27, d=0.5, hp=50, out=0.3, level=-3), 0)),  # noqa: E501
        'car-door-1': layer((p(332668, at=0.05, d=0.45, hp=30), 0), (p(406197, d=0.6, hp=80, out=0.3, level=-3), 0)),  # noqa: E501
        'horn-1': p(406173, at=0.6, d=1.0, hp=300, out=0.08),
        'drive-1': p(411841, at=4.6, d=2.2, hp=60, out=1.0),
        'pencil-1': p(137105, at=0.06, d=0.2, hp=600),
        'shutter-1': p(270871, at=0.70, d=0.3, hp=300, out=0.1),
        'typing-1': p(417548, at=5.0, d=1.0, hp=200, out=0.1),
        'click-1': p(333575, at=0.155, d=0.12, hp=300),
        'ding-1': p(204466, at=0.21, d=1.1, hp=500, out=0.6),
        'applause-1': p(334941, at=1.6, d=3.0, hp=150, out=1.6),
        'cheer-1': p(182571, at=2.4, d=2.6, hp=150, out=1.4),
        'gong-1': p(316642, at=0.2, d=3.5, hp=60, out=2.4),
    }  # fmt: skip


def tuned(x, midi):
    """Cut the note at its start and correct its pitch by the strongest partial."""
    x = x[max(0, np.argmax(np.abs(x) > 0.05 * np.abs(x).max()) - 60) :]
    part = x[: SR // 2]
    size = 1 << 19
    f = np.fft.rfftfreq(size, 1 / SR)
    level = np.abs(np.fft.rfft(part * np.hanning(len(part)), size))
    level[f < 60] = 0
    top = 69 + 12 * np.log2(f[level.argmax()] / 440)
    return stretch(x, 2 ** ((round(top) - top) / 12)), midi


def notes(folder):
    """name -> (sound, midi note)"""
    out = {}
    for kind, d in (('piano', 3.2), ('zither', 1.8), ('lute', 1.4)):
        for f in sorted((folder / kind).glob('*.wav')):
            midi = NOTES[f.stem[:-1]] + 12 * (int(f.stem[-1]) + 1)
            x, midi = tuned(load(f), midi)
            x = x[: int(d * SR)]
            x[-SR // 4 :] *= np.linspace(1, 0, SR // 4)
            out[f'{kind}-{f.stem}'] = (highpass(x, 40), midi)
    mallet = {96082: 72, 96094: 76, 96106: 80, 96085: 84, 96097: 88, 96109: 92}
    bell = {373367: 79, 373364: 84, 373368: 91, 373365: 96}
    for kind, ids, d in (('mallet', mallet, 0.6), ('bell', bell, 1.6)):
        for i, midi in ids.items():
            x, _ = tuned(load(folder / f'raw/{i}.wav'), midi)
            x = x[: int(d * SR)]
            x[-SR // 8 :] *= np.linspace(1, 0, SR // 8)
            out[f'{kind}-{midi}'] = (highpass(x, 150), midi)
    return out


def main(folder):
    folder = Path(folder)
    index, parts, at = {}, [], 0
    everything = [(k, x, None) for k, x in shots(folder).items()]
    everything += [(k, x, m) for k, (x, m) in notes(folder).items()]
    for name, x, midi in everything:
        x = x / np.abs(x).max() * 0.9
        index[name] = [at, len(x)] + ([midi] if midi else [])
        parts += [x, np.zeros(240)]
        at += len(x) + 240
    whole = (np.concatenate(parts) * 32767).astype(np.int16)
    wavfile.write('/tmp/bank.wav', SR, whole)
    subprocess.run(
        ['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/bank.wav', '-compression_level', '12', str(HERE / 'bank.flac')],
        check=True,
    )  # fmt: skip
    (HERE / 'bank.json').write_text(json.dumps(index, indent=0), encoding='utf-8')
    print(len(index), 'sounds,', round(at / SR), 's')


if __name__ == '__main__':
    main(sys.argv[1])
