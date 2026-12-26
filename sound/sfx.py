#!/usr/bin/env python3
"""Sound effects made from scratch in code, free to use anywhere.
sfx.py list | sfx.py make outdir | from sfx import make  ->  make('whoosh', seed=3) returns a mono array at 48 kHz
"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000
T = lambda d: np.arange(int(d*SR))/SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [max(20, lo), min(hi, SR*.48)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def env(n, a, d, c=4.): t = np.arange(n)/SR; return np.clip(t/max(a, 1e-4), 0, 1)*np.exp(-np.maximum(0, t-a)*c/d)
def room(x, size=.25, wet=.18, seed=1):
    r = np.random.default_rng(seed); n = int(size*SR); ir = lp(r.standard_normal(n), 6500)*np.exp(-np.arange(n)/SR*7/size)
    y = fftconvolve(np.pad(x, (0, n)), ir)[:len(x)+n]; y /= np.abs(y).max()+1e-9
    return np.pad(x, (0, n))+wet*y*np.abs(x).max()
def sweep(n, f0, f1, r, q=.5):
    """noise pushed through a filter that glides from f0 to f1"""
    x = r.standard_normal(n); out = np.zeros(n); B = 1024; w = np.hanning(B*2)
    x = np.pad(x, (0, B*2)); out = np.pad(out, (0, B*2))
    for i in range(0, n, B):
        f = f0*(f1/f0)**(i/n); F = np.fft.rfft(x[i:i+2*B]*w); fr = np.fft.rfftfreq(2*B, 1/SR)
        out[i:i+2*B] += np.fft.irfft(F*np.exp(-(np.log((fr+1)/f)/q)**2))
    return out[:n]
def whoosh(r, d=.42, up=True):
    n = int(d*SR); p = np.arange(n)/n; pk = .62 if up else .3
    e = np.where(p < pk, (p/pk)**2.4, ((1-p)/(1-pk))**1.7); return room(sweep(n, 350*(1+r.random()*.4), 3600, r, .75)*e+.4*sweep(n, 160, 900, r)*e, .2, .15)
def pop(r):
    t = T(.13); f = 420+r.random()*120+620*np.exp(-t*70); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(t), .002, .055)
def click(r): t = T(.05); return bp(r.standard_normal(len(t)), 1800, 7500)*env(len(t), .0004, .007)+.35*np.sin(2*np.pi*1750*t)*env(len(t), .0004, .012)
def key(r):
    a, b = click(r), click(r); out = np.zeros(int(.12*SR)); out[:len(a)] += lp(a, 4200); k = int((.045+r.random()*.02)*SR); out[k:k+len(b)] += .45*lp(b, 3000); return out
def typing(r, d=.8, rate=13):
    out = np.zeros(int((d+.15)*SR)); t = 0
    while t < d: k = key(r)*(.6+r.random()*.4); i = int(t*SR); out[i:i+len(k)] += k[:len(out)-i]; t += (1/rate)*(.6+r.random()*.8)
    return out
def thud(r):
    t = T(.5); f = 48+92*np.exp(-t*26); return room(np.tanh(1.7*np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(t), .002, .26))+.5*lp(r.standard_normal(len(t)), 900)*env(len(t), .001, .03), .22, .12)
def slam(r):
    a = thud(r); n = bp(r.standard_normal(int(.28*SR)), 300, 5200)*env(int(.28*SR), .0008, .07); a[:len(n)] += .75*n; return np.tanh(a*1.25)
def impact(r):
    t = T(1.5); f = 38+60*np.exp(-t*12); return room(np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(t), .003, .95))+.6*bp(r.standard_normal(len(t)), 120, 2600)*env(len(t), .001, .12), .9, .35)
def riser(r, d=1.1):
    n = int(d*SR); p = np.arange(n)/n; f = 180*2**(p*2.6); return (sweep(n, 500, 7500, r, .6)*p**2.2+.16*np.sin(2*np.pi*np.cumsum(f)/SR)*p**2)*np.minimum(1, (1-p)*40)
def ding(r):
    t = T(1.1); return room(sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f, a, k in [(1568, 1, 5), (3136, .42, 8), (4704*1.01, .2, 12), (2093, .35, 6)])*np.minimum(1, t*900), .5, .16)
def coin(r):
    t = T(.7); a = sum(np.sin(2*np.pi*f*t+r.random()*6)*np.exp(-t*k)*g for f, g, k in [(4186, 1, 13), (5920, .8, 16), (7350, .6, 19), (9100, .35, 24)]); b = np.zeros_like(a); k = int(.075*SR); b[k:] = a[:-k]*.8; return (a+b)*np.minimum(1, t*3000)
def shutter(r):
    out = np.zeros(int(.2*SR))
    for at, g in ((0, 1), (.075, .8)): x = bp(r.standard_normal(int(.045*SR)), 900, 6800)*env(int(.045*SR), .0006, .016)*g; i = int(at*SR); out[i:i+len(x)] += x
    return out
def paper(r):
    n = int(.36*SR); g = np.repeat(r.random(n//240+1)**2.6, 240)[:n]; return bp(r.standard_normal(n), 1400, 9500)*lp(g, 160)*np.sin(np.pi*np.arange(n)/n)**.6*3
def rip(r):
    n = int(.5*SR); g = np.repeat(r.random(n//120+1)**4, 120)[:n]; p = np.arange(n)/n; return sweep(n, 1500, 5200, r, .7)*(.25+4*lp(g, 500))*np.minimum(1, p*18)*(1-p)**.7
def swipe(r): return whoosh(r, .22)
def glitch(r):
    out = np.zeros(int(.3*SR)); i = 0
    while i < len(out)-2400: n = int(r.integers(500, 2300)); f = r.choice([90, 180, 740, 1480, 2900]); out[i:i+n] = np.sign(np.sin(2*np.pi*f*np.arange(n)/SR))*r.random()*.6+r.standard_normal(n)*.25*(r.random() > .5); i += n+int(r.integers(0, 900))
    return lp(out, 6500)
def tick(r): return .8*click(r)
def notify(r):
    t = T(.55); a = np.zeros(len(t))
    for at, f in ((0, 988), (.11, 1319)): k = int(at*SR); q = t[:len(t)-k]; a[k:] += (np.sin(2*np.pi*f*q)+.25*np.sin(4*np.pi*f*q))*np.exp(-q*11)*np.minimum(1, q*600)
    return room(a, .3, .1)
ALL = dict(whoosh=whoosh, swipe=swipe, pop=pop, click=click, key=key, typing=typing, thud=thud, slam=slam, impact=impact, riser=riser, ding=ding, coin=coin, shutter=shutter, paper=paper, rip=rip, glitch=glitch, tick=tick, notify=notify)
def make(name, seed=0, gain=1.):
    x = np.asarray(ALL[name](np.random.default_rng(seed)), float); x -= x.mean(); n = min(len(x), 240); x[-n:] *= np.linspace(1, 0, n); return x/(np.abs(x).max()+1e-9)*.89*gain
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'make':
        import pathlib; o = pathlib.Path(sys.argv[2]); o.mkdir(parents=True, exist_ok=True)
        for k in ALL:
            for s in range(3): wavfile.write(o/f'{k}-{s+1}.wav', SR, (make(k, s)*32767).astype(np.int16))
        print(len(ALL)*3, 'files in', o)
    else: print(' '.join(ALL))
