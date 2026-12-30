"""Sound effects, free to use anywhere: recordings (CC0, in bank.flac) where there is one, else made here in code.

make('whoosh', seed=3)  ->  mono sound at 48 kHz        NAMES lists them all
"""

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
T = lambda d: np.arange(int(d * SR)) / SR


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [max(20, lo), min(hi, SR * 0.48)], 'band', fs=SR, output='sos'), x)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)


def env(n, a, d, c=4.0):
    t = np.arange(n) / SR
    return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-np.maximum(0, t - a) * c / d)


def room(x, size=0.25, wet=0.18, seed=1):
    r = np.random.default_rng(seed)
    n = int(size * SR)
    ir = lp(r.standard_normal(n), 6500) * np.exp(-np.arange(n) / SR * 7 / size)
    y = fftconvolve(np.pad(x, (0, n)), ir)[: len(x) + n]
    y /= np.abs(y).max() + 1e-9
    return np.pad(x, (0, n)) + wet * y * np.abs(x).max()


def sweep(n, f0, f1, r, q=0.5):
    """noise pushed through a filter that glides from f0 to f1"""
    x = r.standard_normal(n)
    out = np.zeros(n)
    B = 1024
    w = np.hanning(B * 2)
    x = np.pad(x, (0, B * 2))
    out = np.pad(out, (0, B * 2))
    for i in range(0, n, B):
        f = f0 * (f1 / f0) ** (i / n)
        F = np.fft.rfft(x[i : i + 2 * B] * w)
        fr = np.fft.rfftfreq(2 * B, 1 / SR)
        out[i : i + 2 * B] += np.fft.irfft(F * np.exp(-((np.log((fr + 1) / f) / q) ** 2)))
    return out[:n]


def whoosh(r, d=0.42, up=True):
    n = int(d * SR)
    p = np.arange(n) / n
    pk = 0.62 if up else 0.3
    e = np.where(p < pk, (p / pk) ** 2.4, ((1 - p) / (1 - pk)) ** 1.7)
    return room(
        sweep(n, 350 * (1 + r.random() * 0.4), 3600, r, 0.75) * e + 0.4 * sweep(n, 160, 900, r) * e, 0.2, 0.15
    )


def pop(r):
    t = T(0.13)
    f = 420 + r.random() * 120 + 620 * np.exp(-t * 70)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.055)


def click(r):
    t = T(0.05)
    return bp(r.standard_normal(len(t)), 1800, 7500) * env(len(t), 0.0004, 0.007) + 0.35 * np.sin(
        2 * np.pi * 1750 * t
    ) * env(len(t), 0.0004, 0.012)


def key(r):
    a, b = click(r), click(r)
    out = np.zeros(int(0.12 * SR))
    out[: len(a)] += lp(a, 4200)
    k = int((0.045 + r.random() * 0.02) * SR)
    out[k : k + len(b)] += 0.45 * lp(b, 3000)
    return out


def typing(r, d=0.8, rate=13):
    out = np.zeros(int((d + 0.15) * SR))
    t = 0
    while t < d:
        k = key(r) * (0.6 + r.random() * 0.4)
        i = int(t * SR)
        out[i : i + len(k)] += k[: len(out) - i]
        t += (1 / rate) * (0.6 + r.random() * 0.8)
    return out


def thud(r):
    t = T(0.5)
    f = 48 + 92 * np.exp(-t * 26)
    return room(
        np.tanh(1.7 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.26))
        + 0.5 * lp(r.standard_normal(len(t)), 900) * env(len(t), 0.001, 0.03),
        0.22,
        0.12,
    )


def slam(r):
    a = thud(r)
    n = bp(r.standard_normal(int(0.28 * SR)), 300, 5200) * env(int(0.28 * SR), 0.0008, 0.07)
    a[: len(n)] += 0.75 * n
    return np.tanh(a * 1.25)


def impact(r):
    t = T(1.5)
    f = 38 + 60 * np.exp(-t * 12)
    return room(
        np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.95))
        + 0.6 * bp(r.standard_normal(len(t)), 120, 2600) * env(len(t), 0.001, 0.12),
        0.9,
        0.35,
    )


def riser(r, d=1.1):
    n = int(d * SR)
    p = np.arange(n) / n
    f = 180 * 2 ** (p * 2.6)
    return (
        sweep(n, 500, 7500, r, 0.6) * p**2.2 + 0.16 * np.sin(2 * np.pi * np.cumsum(f) / SR) * p**2
    ) * np.minimum(1, (1 - p) * 40)


def ding(r):
    t = T(1.1)
    return room(
        sum(
            a * np.sin(2 * np.pi * f * t) * np.exp(-t * k)
            for f, a, k in [(1568, 1, 5), (3136, 0.42, 8), (4704 * 1.01, 0.2, 12), (2093, 0.35, 6)]
        )
        * np.minimum(1, t * 900),
        0.5,
        0.16,
    )


def coin(r):
    t = T(0.7)
    a = sum(
        np.sin(2 * np.pi * f * t + r.random() * 6) * np.exp(-t * k) * g
        for f, g, k in [(4186, 1, 13), (5920, 0.8, 16), (7350, 0.6, 19), (9100, 0.35, 24)]
    )
    b = np.zeros_like(a)
    k = int(0.075 * SR)
    b[k:] = a[:-k] * 0.8
    return (a + b) * np.minimum(1, t * 3000)


def shutter(r):
    out = np.zeros(int(0.2 * SR))
    for at, g in ((0, 1), (0.075, 0.8)):
        x = bp(r.standard_normal(int(0.045 * SR)), 900, 6800) * env(int(0.045 * SR), 0.0006, 0.016) * g
        i = int(at * SR)
        out[i : i + len(x)] += x
    return out


def paper(r):
    n = int(0.36 * SR)
    g = np.repeat(r.random(n // 240 + 1) ** 2.6, 240)[:n]
    return bp(r.standard_normal(n), 1400, 9500) * lp(g, 160) * np.sin(np.pi * np.arange(n) / n) ** 0.6 * 3


def rip(r):
    n = int(0.5 * SR)
    g = np.repeat(r.random(n // 120 + 1) ** 4, 120)[:n]
    p = np.arange(n) / n
    return sweep(n, 1500, 5200, r, 0.7) * (0.25 + 4 * lp(g, 500)) * np.minimum(1, p * 18) * (1 - p) ** 0.7


def swipe(r):
    return whoosh(r, 0.22)


def glitch(r):
    out = np.zeros(int(0.3 * SR))
    i = 0
    while i < len(out) - 2400:
        n = int(r.integers(500, 2300))
        f = r.choice([90, 180, 740, 1480, 2900])
        out[i : i + n] = np.sign(
            np.sin(2 * np.pi * f * np.arange(n) / SR)
        ) * r.random() * 0.6 + r.standard_normal(n) * 0.25 * (r.random() > 0.5)
        i += n + int(r.integers(0, 900))
    return lp(out, 6500)


def tick(r):
    return 0.8 * click(r)


def notify(r):
    t = T(0.55)
    a = np.zeros(len(t))
    for at, f in ((0, 988), (0.11, 1319)):
        k = int(at * SR)
        q = t[: len(t) - k]
        a[k:] += (
            (np.sin(2 * np.pi * f * q) + 0.25 * np.sin(4 * np.pi * f * q))
            * np.exp(-q * 11)
            * np.minimum(1, q * 600)
        )
    return room(a, 0.3, 0.1)


def ring(r):
    """A phone that rings twice and buzzes on the table."""
    t = T(1.25)
    a = np.zeros(len(t))
    for at in (0, 0.62):
        for k, f in enumerate((1175, 1480, 1175, 1480, 1760)):
            i = int((at + k * 0.09) * SR)
            q = t[: len(t) - i]
            a[i:] += (np.sin(2 * np.pi * f * q) + 0.3 * np.sin(4 * np.pi * f * q)) * np.exp(-q * 13) * np.minimum(1, q * 500)  # fmt: skip
    buzz = np.sign(np.sin(2 * np.pi * 155 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 24 * t))
    return room(a + 0.28 * lp(buzz, 900) * (t % 0.62 < 0.5), 0.2, 0.1)


ALL = dict(
    ring=ring,
    whoosh=whoosh,
    swipe=swipe,
    pop=pop,
    click=click,
    key=key,
    typing=typing,
    thud=thud,
    slam=slam,
    impact=impact,
    riser=riser,
    ding=ding,
    coin=coin,
    shutter=shutter,
    paper=paper,
    rip=rip,
    glitch=glitch,
    tick=tick,
    notify=notify,
)


# recordings used instead of the made-up sound, taken in turn; the rest are recordings only
RECORDED = {
    'whoosh': ('whoosh-1', 'whoosh-2'),
    'swipe': ('swipe-1', 'swipe-2', 'swipe-3'),
    'pop': ('pop-1', 'pop-2', 'pop-3'),
    'thud': ('thud-1',),
    'slam': ('slam-1',),
    'impact': ('impact-1',),
    'paper': ('paper-1', 'paper-2', 'paper-3'),
    'rip': ('rip-1', 'rip-2', 'rip-3'),
    'coin': ('coin-1',),
    'shutter': ('shutter-1',),
    'typing': ('typing-1',),
    'click': ('click-1',),
    'stamp': ('stamp-1',),
    'page': ('page-1',),
    'flutter': ('flutter-1',),
    'crumple': ('crumple-1', 'crumple-2'),
    'coins': ('coins-1',),
    'snip': ('snip-1',),
    'lock': ('lock-1',),
    'car-door': ('car-door-1',),
    'horn': ('horn-1',),
    'drive': ('drive-1',),
    'pencil': ('pencil-1',),
    'bell': ('ding-1',),
    'applause': ('applause-1',),
    'cheer': ('cheer-1',),
    'gong': ('gong-1',),
}
NAMES = list(dict.fromkeys([*ALL, *RECORDED]))


def make(name, seed=0, gain=1.0):
    """One sound effect, mono at 48 kHz. Another seed gives another take."""
    if name in RECORDED:
        from bank import shot

        takes = RECORDED[name]
        x = shot(takes[seed % len(takes)]).astype(float)
    elif name in ALL:
        x = np.asarray(ALL[name](np.random.default_rng(seed)), float)
    else:
        raise ValueError(f'no sound "{name}"; there are: ' + ', '.join(NAMES))
    x = x - x.mean()
    n = min(len(x), 240)
    x[-n:] *= np.linspace(1, 0, n)
    return x / (np.abs(x).max() + 1e-9) * 0.89 * gain
