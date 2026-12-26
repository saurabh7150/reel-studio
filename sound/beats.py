#!/usr/bin/env python3
"""Tempo and beat times of a piece of music, so cuts can land on the beat.

  beats.py music.mp3 [--bpm 120] [-o beats.json]

Prints the tempo, how sure it is (0 to 1), and the time of every beat; "strong" marks the heavier beats
(usually the first of four). --bpm helps when you know the tempo and the guess is half or double.
Method: how much louder each band gets from moment to moment, then the evenly spaced row of beats that catches
most of those jumps (dynamic programming, as in Ellis 2007).
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent.parent)]
from core import report  # noqa: E402
from core.report import Stop  # noqa: E402

SR, HOP, SIZE = 22050, 256, 1024
RATE = SR / HOP


def load(path):
    if not Path(path).exists():
        raise Stop(f'No file at {path}')
    r = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
        capture_output=True,
    )
    x = np.frombuffer(r.stdout, np.float32)
    if len(x) < SR:
        raise Stop('That file has no sound, or less than a second of it')
    return x


def onsets(x):
    """(all bands, bass only): how suddenly the sound grows at each moment."""
    n = 1 + (len(x) - SIZE) // HOP
    frames = np.lib.stride_tricks.sliding_window_view(x, SIZE)[::HOP][:n]
    window = np.hanning(SIZE).astype(np.float32)
    power = np.empty((n, SIZE // 2 + 1), np.float32)
    for i in range(0, n, 4096):
        power[i : i + 4096] = np.abs(np.fft.rfft(frames[i : i + 4096] * window, axis=1))
    # 32 bands, narrow at the bottom, as the ear hears them
    edges = np.unique(np.geomspace(2, SIZE // 2, 33).astype(int))
    bands = np.stack([power[:, a:b].mean(1) for a, b in zip(edges, edges[1:])], 1)
    level = np.log1p(60 * bands / (np.percentile(bands, 95) + 1e-9))
    jump = np.maximum(0, level[2:] - level[:-2])
    jump = np.vstack([np.zeros((2, jump.shape[1])), jump])
    total, bass = jump.mean(1), jump[:, :6].mean(1)

    def flat(v):  # take away the slow average so loud and quiet parts count the same
        k = int(RATE * 1.0)
        slow = np.convolve(v, np.ones(k) / k, 'same')
        v = np.maximum(0, v - slow)
        return v / (v.std() + 1e-9)

    return flat(total), flat(bass)


def tempo(strength, known=None):
    """Beats a minute and how clear they are."""
    v = strength - strength.mean()
    size = 1 << (2 * len(v) - 1).bit_length()
    spectrum = np.fft.rfft(v, size)
    match = np.fft.irfft(spectrum * np.conj(spectrum), size)[: int(RATE * 4)]
    match /= match[0] + 1e-9
    lags = np.arange(int(RATE * 60 / 200), int(RATE * 60 / 55))
    lags = lags[lags * 2 < len(match)]

    def near(at):  # strongest value close to a multiple of the beat
        at = np.round(at).astype(int)
        return np.max([match[np.clip(at + d, 0, len(match) - 1)] for d in (-1, 0, 1)], 0)

    score = near(lags) + 0.5 * near(lags * 2) + 0.25 * near(np.minimum(lags * 4, len(match) - 1))
    bpm = 60 * RATE / lags
    liked = np.exp(-0.5 * (np.log2(bpm / (known or 118)) / (0.08 if known else 0.75)) ** 2)
    best = int((score * liked).argmax())
    i = lags[best]
    # between two samples, the peak sits where a small curve through three points has its top
    a, b, c = match[i - 1 : i + 2]
    shift = 0.5 * (a - c) / (a - 2 * b + c) if abs(a - 2 * b + c) > 1e-9 else 0
    return 60 * RATE / (i + float(np.clip(shift, -0.5, 0.5))), float(np.clip(match[i], 0, 1))


def track(strength, bpm):
    """Frame numbers of the beats: evenly spaced, on the strongest jumps."""
    step = 60 * RATE / bpm
    smooth = np.convolve(strength, np.hanning(max(3, int(step / 8) | 1)), 'same')
    score, back = smooth.copy(), np.full(len(smooth), -1)
    reach = np.arange(-int(step * 2), -int(step / 2))
    cost = -120 * np.log(-reach / step) ** 2
    scale = smooth.std() + 1e-9
    for i in range(len(smooth)):
        j = i + reach
        ok = j >= 0
        if ok.any():
            options = score[j[ok]] + cost[ok] * scale * 0.12
            k = int(options.argmax())
            if options[k] > 0:
                score[i] += options[k]
                back[i] = j[ok][k]
    tail = max(0, len(score) - int(step * 1.5))
    i = tail + int(score[tail:].argmax())
    out = []
    while i >= 0:
        out.append(i)
        i = back[i]
    return np.array(out[::-1])


def beats(path, bpm=None):
    """{bpm, sure, beats: [seconds], strong: [seconds]}"""
    x = load(path)
    total, bass = onsets(x)
    speed, sure = tempo(total + 0.6 * bass, bpm)
    at = track(total + 0.6 * bass, speed)
    times = at / RATE + (SIZE / 2) / SR
    if len(at) > 8:  # a straight line through the beats evens out small errors, when the music keeps time
        k = np.arange(len(times))
        line = np.polyval(np.polyfit(k, times, 1), k)
        near = np.abs(line - times) < 0.06  # a few beats heard on the wrong note must not bend the line
        if near.mean() > 0.7:
            line = np.polyval(np.polyfit(k[near], times[near], 1), k)
        if (np.abs(line - times) < 0.045).mean() >= 0.85:
            times = line
            speed = 60 / (line[1] - line[0])
    heavy = [bass[max(0, i - 3) : i + 4].max() for i in at]
    first = int(np.argmax([np.mean(heavy[k::4]) if heavy[k::4] else 0 for k in range(4)]))
    good = times >= -0.02
    times = np.maximum(times, 0)
    return dict(
        bpm=round(float(speed), 2),
        sure=round(sure, 2),
        beats=[round(float(t), 3) for t, g in zip(times, good) if g],
        strong=[round(float(t), 3) for t, g in zip(times[first::4], good[first::4]) if g],
    )


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('music')
    p.add_argument('--bpm', type=float)
    p.add_argument('-o', '--out')
    a = p.parse_args()
    found = beats(a.music, a.bpm)
    print(f"{found['bpm']} beats a minute, sure: {found['sure']}, {len(found['beats'])} beats")
    print(' '.join(f'{t:.2f}' for t in found['beats'][:40]) + (' ...' if len(found['beats']) > 40 else ''))
    if found['sure'] < 0.2:
        report.warn('no steady beat found; give the tempo with --bpm if you know it')
    if a.out:
        Path(a.out).write_text(json.dumps(found), encoding='utf-8')
    report.done(files=dict(beats=a.out), **found)


if __name__ == '__main__':
    report.run(main)
