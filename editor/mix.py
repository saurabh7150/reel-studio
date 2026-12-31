"""Puts voice, sound effects and music together at -14 LUFS, the level Instagram and YouTube play at.

mix(folder, plan, voice)  ->  folder/mix.wav
voice  the clip or a voice recording; None for a reel with music only

Under a voice the music does not simply get quieter. Only the band where words live steps back; kick, bass and
cymbals stay, so the beat is still there and every word is clear. clarity() says by how much, line by line.
"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt

sys.path[:0] = [str(Path(__file__).resolve().parent.parent / 'sound')]
from common import ff, loudness, pcm  # noqa: E402
from sfx import SR, make  # noqa: E402

# the sound each effect makes; "" is silent. A plan entry can override it with "sfx": "name" or "sfx": ""
SOUND = {
    'film-burn': 'whoosh',
    'comet-words': 'whoosh',
    'golden-slam': 'slam',
    'stamp-slam': 'slam',
    'tight-type': 'thud',
    'giant-two': 'thud',
    'giant-two-outline': 'thud',
    'cloud-slam': 'impact',
    'word-hide-reveal': 'riser',
    'torn-cover': 'rip',
    'paper-headline': 'paper',
    'cutout-collage': 'paper',
    'crayon-circle': 'paper',
    'flower-bloom': 'pop',
    'punch-zoom': 'swipe',
    'payoff-tag': 'ding',
    'backdrop-swap': 'whoosh',
    'glass-object': 'pop',
    'glass-pill': 'pop',
    'big-number-behind': 'impact',
    'dream-room': 'whoosh',
    'echo-trail': 'whoosh',
    'struck-pill': 'swipe',
    'sky-reveal': 'riser',
    'basic-headline': 'pop',
    'paper-title': 'paper',
    'paper-number': 'paper',
    'paper-list': 'paper',
    'paper-versus': 'paper',
    'paper-people': 'page',
    'paper-drive': 'drive',
    'paper-rain': 'coins',
    'paper-rip': 'rip',
    'paper-sheets': 'flutter',
    'paper-strips': 'swipe',
    'paper-scissors': 'snip',
    'paper-peel': 'page',
    'paper-crumple': 'crumple',
    'paper-iris': 'paper',
    'cut-bars': 'whoosh',
    'cut-iris': 'swipe',
    'cut-flash': 'swipe',
    'open-headline': 'impact',
    'open-number': 'slam',
    'open-strike': 'thud',
    'open-versus': 'impact',
    'open-chat': 'notify',
    'open-talk': 'pop',
    'open-call': 'ring',
    'open-tear': 'thud',
    'open-grow': 'coins',
    'open-months': 'page',
    'open-place': 'thud',
    'brand-tag': '',
    'brand-card': 'whoosh',
}
# more sounds inside one effect, in seconds from its start
MORE = {
    'open-headline': [(1.15, 'pop')],
    'open-number': [(1.2, 'thud')],
    'open-versus': [(1.5, 'slam')],
    'brand-card': [(0.95, 'key'), (1.0, 'ding')],
}
SILENT = ('cap-', 'bg-', 'zoom-hold', 'grade')
EARLY = {'whoosh': 0.12, 'swipe': 0.12}  # these peak late, so they start before the picture
# the sheet lands first, then it tears
LATE = {'paper-rip': 0.34, 'paper-scissors': 0.26, 'paper-crumple': 0.34, 'paper-drive': 0.05}
OF_THING = {
    'coin': 'coin',
    'note': 'coins',
    'piggy': 'coin',
    'car': 'car-door',
    'bike': 'horn',
    'phone': 'notify',
    'clock': 'tick',
    'lock': 'lock',
    'key': 'lock',
    'scissors': 'snip',
    'camera': 'shutter',
    'bell': 'bell',
    'trophy': 'ding',
    'star': 'ding',
    'check': 'ding',
    'laptop': 'key',
    'book': 'page',
    'letter': 'page',
}


CHANGES = [f'paper-{x}' for x in ('rip', 'sheets', 'strips', 'scissors', 'peel', 'crumple', 'iris')]


def sound_of(effect):
    if effect.get('sfx') is not None:
        return effect['sfx']
    if effect['fx'].startswith(SILENT):
        return ''
    if effect['fx'] in ('paper-things', 'paper-rain'):  # the first thing decides
        opts = effect.get('opts') or {}
        first = str(opts.get('items') or opts.get('item') or 'coin').split('|')[0].split('::')[0].strip()
        if effect['fx'] == 'paper-things' or first not in ('coin', 'note'):
            return OF_THING.get(first, 'paper')
    return SOUND.get(effect['fx'], 'pop')


def more_sounds(effect):
    """The later sounds of an effect: [(seconds from its start, name)]. "sfx" in the plan replaces them all."""
    if effect.get('sfx') is not None:
        return []
    opts = effect.get('opts') or {}
    if effect['fx'] == 'open-chat':  # each message that lands after the first ones, see m_openings.js
        many = len([x for x in str(opts.get('items', '')).split('|') if x.strip()])
        if opts.get('times'):
            return [(float(t), 'notify') for t in str(opts['times']).split('|')[1:many]]
        return [(0.7 + 0.75 * k, 'notify') for k in range(many - max(1, min(2, many - 1)))]
    if effect['fx'] == 'open-talk':
        many = len([x for x in str(opts.get('items', '')).split('|') if x.strip()])
        return [(float(t), 'pop') for t in str(opts.get('times') or '').split('|')[1:many] if t]
    if effect['fx'] == 'open-call':
        long = effect['end'] - effect['start']
        at = float(opts.get('at') or max(1.2, long * 0.6)) if opts.get('pick') else long
        rings = [(float(k), 'ring') for k in range(2, int(at) + 1, 2) if k + 0.6 < at]
        return rings + ([(at, 'click')] if opts.get('pick') else [])
    if effect['fx'] in ('open-tear', 'open-months'):  # the same moments as in n_amounts.js
        at = float(opts.get('at') or min(1.2, (effect['end'] - effect['start']) * 0.5))
        return [(at, 'rip'), (at + 0.72, 'thud')] if effect['fx'] == 'open-tear' else [(at, 'flutter')]
    if effect['fx'] == 'open-place':  # the camera leaves
        return [(float(t), 'whoosh') for t in str(opts.get('times') or '').split('|')[1:] if t]
    if effect['fx'] == 'open-grow':
        many = len([x for x in str(opts.get('items', '')).split('|') if x.strip()][:4])
        told = [float(t) for t in str(opts.get('times') or '').split('|') if t]
        what = {'coin': 'coins', 'bar': 'swipe'}.get(opts.get('thing'), 'flutter')
        return [(told[k] if k < len(told) else 0.7 + (k - 1) * 0.8, what) for k in range(1, many)]
    if effect['fx'] == 'open-strike':
        at = float(opts.get('at') or 0.6)
        return [(at, 'swipe'), (at + 0.5, 'slam')]
    return MORE.get(effect['fx'], [])


def effects_track(effects, seconds, level, film=False):
    """All sound effects on one mono track. film: scene changes start at the cut, there is no sheet that lands first."""
    track = np.zeros(int(seconds * SR) + SR)
    for k, e in enumerate(effects):
        name = sound_of(e)
        if not name:
            continue
        sound = make(name, k) * level * 0.34
        late = LATE.get(e['fx'], 0)
        if film and e['fx'] in CHANGES:
            late = (e['end'] - e['start']) / 2
        i = max(0, int((e['start'] - EARLY.get(name, 0) + late) * SR))
        if i < len(track):
            track[i : i + len(sound)] += sound[: len(track) - i]
        for at, extra in more_sounds(e):
            i = int((e['start'] + at) * SR)
            if e['start'] + at < e['end'] and i < len(track):
                sound = make(extra, k) * level * 0.3
                track[i : i + len(sound)] += sound[: len(track) - i]
    return track[: int(seconds * SR)]


decibel = lambda x: 10 * np.log10(np.mean(np.square(x)) + 1e-12)
gain = lambda d: 10 ** (d / 20)


def band(x, kind, hz):
    return sosfiltfilt(butter(2, hz, kind, fs=SR, output='sos'), x, axis=0)


def follow(x, ms):
    """How loud a sound is around each moment."""
    return np.sqrt(np.maximum(1e-12, uniform_filter1d(np.square(x), int(ms * SR / 1000), mode='constant')))


def even(voice):
    """The voice without rumble, quiet words brought up and shouted ones down. -> (voice, where someone speaks)"""
    v = band(voice, 'highpass', 85)
    e = follow(v, 60)
    talking = e > max(e.max() * 0.07, 1e-4)
    if not talking.any():
        return v, talking
    usual = np.sqrt(np.mean(np.square(v[talking])))
    lift = np.where(talking, np.clip((usual / np.maximum(e, 1e-5)) ** 0.45, 0.5, 2.2), 1.0)
    v = v * uniform_filter1d(lift, int(0.03 * SR))
    v = (
        v - 0.18 * band(v, 'bandpass', (220, 480)) + 0.35 * band(v, 'bandpass', (2300, 5500))
    )  # less mud, clearer letters
    e, top = follow(v, 8), 2.0 * np.sqrt(np.mean(np.square(v[talking])))
    v = v * uniform_filter1d(np.minimum(1, (top / np.maximum(e, 1e-6)) ** 0.6), 240)
    return v * gain(-16) / np.sqrt(np.mean(np.square(v[talking]))), talking


def under(sound, talking, middle, low, high):
    """Steps back while someone speaks: by `middle` dB where the words are, by less in the bass and the treble."""
    bass, air = band(sound, 'lowpass', 180), band(sound, 'highpass', 5000)
    g = talking[:, None]
    return bass * gain(-low) ** g + (sound - bass - air) * gain(-middle) ** g + air * gain(-high) ** g


def with_voice(folder, plan, voice, track):
    """Voice, music and effects as one stereo sound, and what is needed to measure how clear the voice is."""
    n = int(plan['duration'] * SR)
    fill = lambda x: np.pad(x[:n], [(0, max(0, n - len(x)))] + [(0, 0)] * (x.ndim - 1))
    v, talking = even(fill(pcm(voice, SR).astype(np.float64)))
    hold = uniform_filter1d(talking.astype(float), int(0.26 * SR), mode='constant')
    talking = uniform_filter1d(np.clip(hold * 2.4, 0, 1), 2400)
    effects = under(np.repeat(fill(track)[:, None], 2, 1), talking, 9, 2, 3)
    rest = effects
    if plan.get('music'):
        raw = folder / 'music-48.wav'
        ff(
            '-stream_loop',
            '-1',
            '-i',
            folder / plan['music'],
            '-t',
            f'{n / SR:.3f}',
            '-ar',
            str(SR),
            '-ac',
            '2',
            raw,
        )
        m = fill(wavfile.read(raw)[1].astype(np.float64) / 32768)
        raw.unlink()
        loud = np.abs(m).max(1) > 1e-4
        if loud.any():
            m *= gain(-17.5) / np.sqrt(np.mean(np.square(m[loud]))) * plan.get('music_level', 0.34) / 0.34
        m = under(m, talking, 15, 1, 5)
        end = min(n, int(1.2 * SR))
        m[n - end :] *= np.linspace(1, 0, end)[:, None]
        rest = effects + m
    return rest + v[:, None], v, rest


def clarity(v, rest, words, scenes=()):
    """How far the voice is above everything else where words live, for each scene: [(what is said, dB)]"""
    if not words:
        return []
    a, b = band(v, 'bandpass', (300, 3500)), band(rest.mean(1), 'bandpass', (300, 3500))
    ends = [s['end'] for s in scenes] or [w['e'] for w in words if w.get('last')] or [words[-1]['e']]
    out, since = [], 0
    for end in ends:
        mine = [w for w in words if since <= (w['s'] + w['e']) / 2 < end]
        since = end
        spots = [np.arange(int(w['s'] * SR), int(w['e'] * SR)) for w in mine]
        at = np.concatenate(spots) if spots else np.array([], int)
        at = at[at < len(a)]
        if len(at):
            out.append(
                (
                    ' '.join(w['w'] for w in mine).replace('*', ''),
                    round(float(decibel(a[at]) - decibel(b[at])), 1),
                )
            )
    return out


def mix(folder, plan, voice=None):
    folder = Path(folder)
    seconds = plan['duration']
    track = effects_track(plan['effects'], seconds, plan.get('sfx_level', 0.5), bool(plan.get('film')))
    wavfile.write(folder / 'sfx.wav', SR, (np.clip(track, -1, 1) * 32767).astype(np.int16))
    raw = folder / 'mix-raw.wav'
    (folder / 'voice-check.json').unlink(missing_ok=True)
    if voice:
        whole, v, rest = with_voice(folder, plan, voice, track)
        wavfile.write(raw, SR, whole.astype(np.float32))
        words = plan.get('words') or []
        if isinstance(words, str):
            words = (
                json.loads((folder / words).read_text(encoding='utf-8')) if (folder / words).exists() else []
            )
        rows = [dict(said=said, above=db) for said, db in clarity(v, rest, words, plan.get('scenes') or [])]
        (folder / 'voice-check.json').write_text(
            json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8'
        )
    else:
        inputs, steps, parts = ['-i', folder / 'sfx.wav'], ['[0:a]aformat=channel_layouts=stereo[s]'], ['[s]']
        if plan.get('music'):
            inputs += ['-stream_loop', '-1', '-i', folder / plan['music']]
            steps.append(
                f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={plan.get('music_level', 0.8)},"
                f'afade=t=in:d=0.05,afade=t=out:st={max(0, seconds - 1.2):.2f}:d=1.2[m]'
            )
            parts.append('[m]')
        steps.append(f"{''.join(parts)}amix=inputs={len(parts)}:normalize=0[o]")
        ff(*inputs, '-filter_complex', ';'.join(steps), '-map', '[o]', '-t', f'{seconds:.3f}', raw)
    level, _ = loudness(raw)
    push = -14 - level if level > -60 else 0  # an almost silent film stays silent
    final = folder / 'mix.wav'
    extra = 0
    for _ in range(3):  # the limiter takes a little loudness away, so look again and make up for it
        ff(
            *('-i', raw, '-af'),
            f'volume={push + extra:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled',
            *('-ar', '48000', final),
        )
        short = -14 - loudness(final)[0]
        if push == 0 or abs(short) < 0.4 or extra + short > 5:
            break
        extra += short
    raw.unlink()
    return final
