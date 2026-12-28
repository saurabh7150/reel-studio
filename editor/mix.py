"""Puts voice, sound effects and music together at -14 LUFS, the level Instagram and YouTube play at.

mix(folder, plan, voice)  ->  folder/mix.wav
voice  the clip or a voice recording; None for a reel with music only
"""

import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.path[:0] = [str(Path(__file__).resolve().parent.parent / 'sound')]
from common import ff, loudness  # noqa: E402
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
    return track[: int(seconds * SR)]


def mix(folder, plan, voice=None):
    folder = Path(folder)
    seconds = plan['duration']
    track = effects_track(plan['effects'], seconds, plan.get('sfx_level', 0.5), bool(plan.get('film')))
    wavfile.write(folder / 'sfx.wav', SR, (np.clip(track, -1, 1) * 32767).astype(np.int16))
    music = plan.get('music')
    inputs = ['-i', folder / 'sfx.wav']
    steps = ['[0:a]aformat=channel_layouts=stereo[s]']
    parts = ['[s]']
    n = 1
    if voice:
        inputs += ['-i', voice]
        steps.append(
            f'[{n}:a]aresample=48000,highpass=f=75,'
            'acompressor=threshold=-21dB:ratio=2.6:attack=8:release=160:makeup=3,'
            f'aformat=channel_layouts=stereo,apad=whole_dur={seconds:.3f},asplit=2[v][key]'
        )
        parts.append('[v]')
        n += 1
    if music:
        inputs += ['-stream_loop', '-1', '-i', folder / music]
        level = plan.get('music_level', 0.34 if voice else 0.8)
        steps.append(
            f'[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={level},afade=t=in:d=0.05,'
            f'afade=t=out:st={max(0, seconds - 1.2):.2f}:d=1.2[m0]'
        )
        if voice:  # music dips under the voice
            steps.append('[m0][key]sidechaincompress=threshold=0.035:ratio=7:attack=20:release=320[m]')
        else:
            steps.append('[m0]anull[m]')
        parts.append('[m]')
    elif voice:
        steps.append('[key]anullsink')
    steps.append(f"{''.join(parts)}amix=inputs={len(parts)}:normalize=0[o]")
    raw = folder / 'mix-raw.wav'
    ff(*inputs, '-filter_complex', ';'.join(steps), '-map', '[o]', '-t', f'{seconds:.3f}', raw)
    level, _ = loudness(raw)
    gain = -14 - level if level > -60 else 0  # an almost silent film stays silent
    final = folder / 'mix.wav'
    extra = 0
    for _ in range(3):  # the limiter takes a little loudness away, so look again and make up for it
        ff(
            *('-i', raw, '-af'),
            f'volume={gain + extra:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled',
            *('-ar', '48000', final),
        )
        short = -14 - loudness(final)[0]
        if gain == 0 or abs(short) < 0.4 or extra + short > 5:
            break
        extra += short
    raw.unlink()
    return final
