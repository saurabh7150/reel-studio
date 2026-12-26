#!/usr/bin/env python3
"""Music beds made to fit a film: any length, the big moment where you want it, beats on the cuts.

  music.py STYLE SECONDS out.wav [--drop 12.4] [--cuts 2.1,4.0,6.2]
  styles: desi, upbeat, calm, tense, bold

Played from recorded CC0 drums, tabla, piano, zither, lute, marimba and bells, plus a bass made in code,
so the result is free to use anywhere. The tempo moves a little (up to 7%) to put the most cuts on a beat.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
from bank import SR, note, shot  # noqa: E402

from core import report  # noqa: E402
from core.report import Stop  # noqa: E402

# One bar is 16 steps. In a drum row, 1 to 9 is how hard the hit is and . is a rest.
# chords: one per bar, (bass note, notes above). tune: per bar, (step, note, length in steps).
STYLES = {
    'desi': dict(
        does='tabla and plucked strings, playful; good for paper-cut reels',
        bpm=118,
        swing=0.1,
        light={'ghe': '7.....5.6.....4.', 'na': '...5..6....5..6.', 'te': '..3.33..3.3.33.3', 'shaker': '..3...3...3...3.'},
        full={'ghe': '9..5..6.8..5..6.', 'na': '..6.7...6.7..7.6', 'te': '.3.4.43.3.4.43.4', 'tun': '8.......7.......', 'kick-soft': '8...7...8...7...', 'clap': '....7.......7...', 'tambourine': '..5...5...5...5.'},
        chords=[(42, (54, 61, 66)), (47, (59, 63, 66)), (39, (58, 63, 66)), (37, (56, 61, 65))],
        lead='zither',
        tune=[
            [(0, 66, 2), (2, 63, 1), (3, 61, 2), (5, 59, 1), (6, 61, 2), (8, 63, 2), (10, 61, 1), (11, 59, 1), (12, 56, 2), (14, 59, 2)],
            [(0, 61, 2), (2, 59, 1), (3, 56, 2), (5, 54, 1), (6, 56, 2), (8, 59, 2), (10, 61, 1), (11, 63, 1), (12, 66, 4)],
            [(0, 66, 2), (2, 63, 1), (3, 61, 2), (5, 59, 1), (6, 61, 2), (8, 63, 2), (10, 66, 1), (11, 68, 1), (12, 66, 4)],
            [(0, 68, 2), (2, 66, 1), (3, 63, 2), (5, 61, 1), (6, 63, 2), (8, 61, 2), (10, 59, 1), (11, 56, 1), (12, 61, 4)],
        ],
        comp=('lute', '..5...5...5..5..'),
        bass='7..5..6.7..5..5.',
    ),
    'upbeat': dict(
        does='bright pop with marimba, claps and piano; tips, offers, good news',
        bpm=116,
        swing=0.04,
        light={'kick-soft': '8.......7.....5.', 'snap': '....7.......7...', 'shaker': '4.5.4.5.4.5.4.5.'},
        full={'kick': '9...8...9...8.4.', 'clap': '....8.......8...', 'hat': '..7...7...7...74', 'shaker': '4.5.4.5.4.5.4.5.', 'tambourine': '....5.......5...'},
        chords=[(38, (62, 66, 69)), (45, (61, 64, 69)), (47, (62, 66, 71)), (43, (62, 67, 71))],
        lead='mallet',
        tune=[
            [(0, 78, 2), (3, 81, 2), (6, 78, 2), (8, 76, 2), (11, 74, 2), (14, 76, 2)],
            [(0, 76, 2), (3, 81, 2), (6, 76, 2), (8, 73, 2), (11, 76, 2), (14, 78, 2)],
            [(0, 78, 2), (3, 83, 2), (6, 81, 2), (8, 78, 2), (11, 74, 2), (14, 76, 2)],
            [(0, 74, 2), (3, 79, 2), (6, 78, 2), (8, 76, 2), (11, 74, 4)],
        ],
        comp=('piano', '..9..9....9..9..'),
        comp_level=1.5,
        bass='8..6..7...6.7.5.',
    ),
    'calm': dict(
        does='slow piano and bells; stories, care, premium',
        bpm=88,
        swing=0.0,
        light={'shaker': '..3...3...3...3.'},
        full={'kick-soft': '7.....5.6.......', 'snap': '....5.......5...', 'shaker': '4.3.4.3.4.3.4.3.'},
        chords=[(41, (60, 65, 69)), (43, (59, 62, 67)), (45, (60, 64, 69)), (48, (60, 64, 67))],
        lead='bell',
        tune=[
            [(0, 84, 6), (8, 81, 6)],
            [(0, 83, 4), (6, 79, 8)],
            [(0, 84, 4), (6, 88, 4), (12, 86, 4)],
            [(0, 84, 8), (10, 79, 6)],
        ],
        comp=('piano', '6.4.5.4.5.4.5.4.'),
        broken=True,
        bass='6.......5.......',
    ),
    'tense': dict(
        does='low piano pulse and ticks that build; warnings, mistakes, mysteries',
        bpm=104,
        swing=0.0,
        light={'kick-soft': '7.......6.......', 'hat': '4...3...4...3...'},
        full={'kick': '9.....7.8.......', 'clap': '....7.......7..3', 'hat': '5.4.5.4.5.4.5.45', 'boom-808': '7...............'},
        chords=[(33, (57, 60, 64)), (33, (57, 60, 65)), (29, (57, 60, 65)), (28, (56, 59, 64))],
        lead='piano',
        tune=[
            [(0, 69, 2), (3, 72, 2), (6, 71, 2), (10, 69, 4)],
            [(0, 69, 2), (3, 72, 2), (6, 74, 2), (10, 72, 4)],
            [(0, 69, 2), (3, 72, 2), (6, 77, 2), (10, 76, 4)],
            [(0, 76, 4), (6, 74, 2), (8, 71, 2), (12, 68, 4)],
        ],
        comp=('piano', '5.5.5.5.5.5.5.5.'),
        low=True,
        bass='7...5...6...5...',
    ),
    'bold': dict(
        does='half-time drums with deep bass; loud claims, launches, sport',
        bpm=140,
        swing=0.0,
        light={'hat': '6.5.6.5.6.5.6.5.', 'snap': '........7.......'},
        full={'kick': '9.....7...7.....', 'clap': '........9.......', 'snare': '........5.....3.', 'hat': '7.6.7.6.7.6.7667', 'hat-open': '......4.........'},
        chords=[(30, (54, 57, 61)), (30, (54, 57, 61)), (26, (54, 57, 62)), (28, (56, 59, 64))],
        lead='zither',
        tune=[
            [(0, 66, 3), (3, 69, 3), (6, 73, 2), (8, 71, 3), (11, 69, 3), (14, 68, 2)],
            [(0, 66, 3), (3, 69, 3), (6, 73, 2), (8, 76, 3), (11, 73, 5)],
            [(0, 74, 3), (3, 73, 3), (6, 69, 2), (8, 66, 3), (11, 69, 5)],
            [(0, 68, 3), (3, 71, 3), (6, 76, 2), (8, 74, 3), (11, 73, 5)],
        ],
        comp=('lute', '8.....7.....5...'),
        comp_level=1.8,
        bass='9.....7...6.....',
        deep=True,
    ),
}  # fmt: skip


def fit(bpm, seconds, cuts=(), drop=None):
    """(bpm, time of a bar line): the tempo near `bpm` that puts the most cuts on beats and the drop on a bar."""
    if not len(cuts) and drop is None:
        return bpm, 0.0
    best = None
    cuts = np.array([c for c in cuts if 0.3 < c < seconds - 0.3])
    for speed in np.arange(bpm * 0.93, bpm * 1.07, 0.1):
        beat = 60 / speed
        starts = [drop] if drop is not None else np.arange(0, beat * 4, 0.01)
        for start in starts:
            off = (cuts - start) / beat if len(cuts) else np.zeros(1)
            off = np.abs(off - np.round(off)) * beat
            cost = np.minimum(off, 0.12).mean() + abs(speed / bpm - 1) * 0.08
            if best is None or cost < best[0]:
                best = (cost, speed, start)
    _, speed, start = best
    bar = 240 / speed
    return float(speed), float(start - np.ceil(start / bar - 1e-6) * bar)  # first bar line at or before 0


def bass_note(midi, seconds, deep):
    t = np.arange(int(seconds * SR)) / SR
    f = 440 * 2 ** ((midi - 69) / 12)
    if deep:  # a long bass drum tone that starts a little higher
        phase = 2 * np.pi * np.cumsum(f * (1 + 0.8 * np.exp(-t * 32))) / SR
        x = np.tanh(2.6 * np.sin(phase)) * np.exp(-t * 2.2)
    else:
        x = np.sin(2 * np.pi * f * t + 1.2 * np.exp(-t * 30)) + 0.3 * np.sin(4 * np.pi * f * t)
        x = np.tanh(1.5 * (x + 0.12 * np.sin(6 * np.pi * f * t))) * np.exp(-t * 1.6)
    k = min(len(x), int(0.04 * SR))
    x *= np.minimum(1, t / 0.004)
    x[-k:] *= np.linspace(1, 0, k)
    return x


class Band:
    """Three stereo tracks and a hand that puts sounds on them."""

    def __init__(self, seconds, seed):
        self.n = int(seconds * SR)
        self.tracks = {k: np.zeros((self.n + 4 * SR, 2)) for k in ('drums', 'tune', 'bass')}
        self.r = np.random.default_rng(seed)

    def put(self, track, x, t, level=1.0, pan=0.0):
        i = int(round(t * SR))
        if i < 0:
            x, i = x[-i:], 0
        y = self.tracks[track]
        n = min(len(x), len(y) - i)
        if n > 0:
            y[i : i + n, 0] += x[:n] * level * np.sqrt((1 - pan) / 2) * 1.414
            y[i : i + n, 1] += x[:n] * level * np.sqrt((1 + pan) / 2) * 1.414


PAN = {'hat': 0.25, 'shaker': -0.35, 'tambourine': 0.35, 'na': 0.18, 'te': 0.12, 'ghe': -0.12, 'snap': -0.1}


def sections(bars, drop):
    """What each bar does: 0 hit and rest, 1 light, 2 full, 3 full with everything; 'build' leads to the drop."""
    out = []
    for b in range(bars):
        if b < drop:
            left = drop - b
            out.append(
                'build' if left == 1 or (left == 2 and drop >= 7) else 1 if b < max(1, drop // 3) else 2
            )
        else:
            k = (b - drop) % 8
            out.append(3 if k < 4 else 2 if k < 6 else 3)
    if drop > 2:
        out[0] = 0 if drop > 4 else 1
    return out


def bed(style, seconds, cuts=(), drop=None, seed=1):
    """-> (stereo sound, {bpm, beats, strong, drop})"""
    if style not in STYLES:
        raise Stop(f'No music style "{style}"', next='choose one: ' + ', '.join(STYLES))
    S = STYLES[style]
    speed, zero = fit(S['bpm'], seconds, cuts, drop)
    beat = 60 / speed
    step, bar = beat / 4, beat * 4
    bars = int(np.ceil((seconds - zero) / bar - 1e-6))
    if drop is not None:
        drop_bar = int(round((drop - zero) / bar))
    else:
        drop_bar = round(bars * 0.42) if bars > 5 else 0
    band = Band(seconds, seed)
    plan = sections(bars, drop_bar)
    r = band.r
    at = lambda b, i: zero + b * bar + i * step + (S['swing'] * step if i % 2 else 0)
    soft = lambda ms=3: r.normal(0, ms / 1000)

    def drums(b, rows, gain, until=16):
        for name, row in rows.items():
            x = shot(name)
            for i, c in enumerate(row[:until]):
                if c != '.':
                    hard = (int(c) / 9) ** 1.4 * r.uniform(0.9, 1.05)
                    band.put('drums', x, at(b, i) + (soft(2) if name not in ('kick', 'clap') else 0), gain * hard, PAN.get(name, 0))  # fmt: skip

    def chord(b, gain, until=16):
        kind, row = S['comp']
        _, tones = S['chords'][b % 4]
        if S.get('low'):
            tones = tones[:1]
        k = 0
        for i, c in enumerate(row[:until]):
            if c == '.':
                continue
            hard = gain * int(c) / 9 * S.get('comp_level', 1)
            if S.get('broken'):
                order = (0, 2, 1, 2, 0, 2, 1, 2)
                band.put('tune', note(kind, tones[order[k % 8]] - (12 if k % 8 == 0 else 0), step * 5), at(b, i) + soft(), hard, 0.15)  # fmt: skip
            else:
                for j, m in enumerate(tones):
                    band.put('tune', note(kind, m, step * (1.6 if kind == 'piano' else 2.4)), at(b, i) + j * 0.007, hard * (0.9 - j * 0.1), 0.25 - 0.2 * j)  # fmt: skip
            k += 1

    def tune(b, gain, until=16, octave=False):
        for i, m, n in S['tune'][b % 4]:
            if i < until:
                hard = gain * (1.0 if i % 4 == 0 else 0.84) * r.uniform(0.93, 1.05)
                band.put('tune', note(S['lead'], m, n * step + 0.4), at(b, i) + soft(), hard, -0.15)
                if octave:
                    band.put('tune', note(S['lead'], m + (12 if m < 76 else -12), n * step + 0.3), at(b, i) + 0.004, hard * 0.4, 0.4)  # fmt: skip

    def bass(b, gain, until=16):
        low = S['chords'][b % 4][0]
        row = S['bass']
        hits = [i for i, c in enumerate(row[:until]) if c != '.']
        for i, j in zip(hits, hits[1:] + [until]):
            band.put('bass', bass_note(low, min((j - i) * step * 0.95, 1.6), S.get('deep')), at(b, i), gain * int(row[i]) / 9)  # fmt: skip

    for b, what in enumerate(plan):
        if what == 0:  # one struck chord, then room for the first words
            low, tones = S['chords'][0]
            start = max(
                at(b, 0), 0
            )  # the first bar line can lie before the film; the hit must still be heard
            band.put('drums', shot('impact-1'), start, 0.75)
            for j, m in enumerate((low + 12,) + tones):
                band.put('tune', note('piano', m, 2.4), start + j * 0.008, 0.5)
            drums(b, S['light'], 0.4)
        elif what == 1:
            drums(b, S['light'], 0.72)
            bass(b, 0.55)
            (chord if S.get('broken') or S.get('low') else tune)(b, 0.62)
        elif what == 2:
            drums(b, S['full'], 0.74)
            bass(b, 0.75)
            chord(b, 0.5)
            tune(b, 0.55)
        elif what == 3:
            drums(b, S['full'], 1.0)
            bass(b, 1.0)
            chord(b, 0.7)
            tune(b, 0.85, octave=True)
        else:  # build: hits get closer together, then half a beat of silence before the drop
            last = b == drop_bar - 1
            stop = 14 if last else 16
            drums(b, S['light'], 0.75, stop)
            chord(b, 0.55, stop)
            bass(b, 0.6, stop)
            for i in range(0, stop, 1 if last and speed < 125 else 2):
                band.put(
                    'drums',
                    shot('snare' if S['bpm'] > 110 else 'clap'),
                    at(b, i),
                    0.1 + 0.42 * (i / 16) ** 1.5,
                )
            if last:
                swell = shot('crash')[: int(1.5 * SR)][::-1].copy()
                swell *= np.linspace(0, 1, len(swell)) ** 1.5
                band.put('drums', swell, at(b, stop) - len(swell) / SR, 0.5)
        if b == drop_bar and drop_bar:
            band.put('drums', shot('impact-1'), at(b, 0), 1.0)
            band.put('drums', shot('crash'), at(b, 0), 0.42, 0.2)
        elif what == 3 and (b - drop_bar) % 4 == 0:
            band.put('drums', shot('crash'), at(b, 0), 0.25, 0.2)
    ends = int((seconds - zero) / beat + 0.02) - 1  # a last hit, so the film does not just stop
    if seconds > 6:
        t = zero + ends * beat
        for y in band.tracks.values():  # clear the way for it
            i = int(t * SR)
            y[i - 1200 : i] *= np.linspace(1, 0, 1200)[:, None]
            y[i:] = 0
        low, tones = S['chords'][0]
        band.put('drums', shot('impact-1'), t, 0.8)
        band.put('bass', bass_note(low, 1.2, S.get('deep')), t, 0.8)
        for j, m in enumerate((low + 12,) + tones + (tones[0] + 12,)):
            band.put('tune', note(S['lead'] if S['lead'] != 'bell' else 'piano', m if S['lead'] != 'mallet' else m + 12, 2.0), t + j * 0.006, 0.55)  # fmt: skip
    ir = r.standard_normal((int(0.9 * SR), 2)) * np.exp(-np.arange(int(0.9 * SR)) / SR * 7)[:, None]
    ir = sosfilt(butter(2, (250, 6500), 'band', fs=SR, output='sos'), ir, axis=0)
    ir /= np.sqrt((ir**2).sum(0))
    room = lambda x, wet: x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1)
    T = band.tracks
    bright = sosfilt(butter(1, 2200, 'high', fs=SR, output='sos'), T['tune'], axis=0)
    y = room(T['drums'], 0.06) * 0.8 + room(T['tune'] + 0.7 * bright, 0.16) * 0.95
    y += T['bass'] * (0.34 if S.get('deep') or S.get('low') else 0.5)
    y = sosfilt(butter(2, 38, 'high', fs=SR, output='sos'), y[: band.n], axis=0)  # phones cannot play lower
    y = np.tanh(y / (np.percentile(np.abs(y), 99.7) + 1e-9) * 0.9) * 0.8
    k = min(len(y), int(0.12 * SR))
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    times = zero + np.arange(int((seconds - zero) / beat) + 1) * beat
    good = times > -0.01
    return y, dict(
        style=style,
        bpm=round(speed, 2),
        drop=round(zero + drop_bar * bar, 3) if drop_bar else None,
        beats=[round(max(0, float(t)), 3) for t in times[good]],
        strong=[round(max(0, float(t)), 3) for k, t in enumerate(times) if k % 4 == 0 and t > -0.01],
    )


def write(path, style, seconds, cuts=(), drop=None):
    y, info = bed(style, seconds, cuts, drop)
    wavfile.write(path, SR, (y * 32767).astype(np.int16))
    return info


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('style', choices=list(STYLES))
    p.add_argument('seconds', type=float)
    p.add_argument('out')
    p.add_argument('--drop', type=float, help='when the music opens up, in seconds')
    p.add_argument('--cuts', help='times that should fall on a beat: 2.1,4.0')
    a = p.parse_args()
    if a.seconds < 2:
        raise Stop('Give at least 2 seconds')
    cuts = [float(c) for c in a.cuts.split(',')] if a.cuts else ()
    info = write(a.out, a.style, a.seconds, cuts, a.drop)
    print(f"{info['bpm']} beats a minute, opens up at {info['drop']} s")
    report.done(files=dict(music=a.out), **info)


if __name__ == '__main__':
    report.run(main)
