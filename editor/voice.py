"""The voice of a reel with no presenter: a recording, ElevenLabs, or a silent stand-in, with a time for each word."""

import base64
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from common import FILLER, ff, keep_ranges, norm, pcm, probe, remap, transcribe

from core.report import Stop, warn

ROOT = Path(__file__).resolve().parent.parent
API = os.environ.get('ELEVENLABS_URL', 'https://api.elevenlabs.io')


def secret(name):
    """A key from the environment, or from the file .env in the studio folder (which git never uploads)."""
    if os.environ.get(name):
        return os.environ[name].strip()
    f = ROOT / '.env'
    if f.exists():
        for line in f.read_text(encoding='utf-8-sig').splitlines():
            m = re.match(rf'\s*{name}\s*=\s*(.+)', line)
            if m:
                return m[1].strip().strip('"\'')
    return None


def words_from_letters(alignment):
    """ElevenLabs gives a time for every letter; join them to words. [stage directions] are not spoken."""
    out, word, start, end, quiet = [], '', None, 0, 0
    for c, s, e in zip(
        alignment['characters'],
        alignment['character_start_times_seconds'],
        alignment['character_end_times_seconds'],
    ):
        if c == '[':
            quiet += 1
        if quiet == 0 and not c.isspace():
            start = s if start is None else start
            word += c
            end = e
        if c == ']' and quiet:
            quiet -= 1
        elif c.isspace() and word:
            out.append(dict(w=word, s=round(start, 3), e=round(end, 3)))
            word, start = '', None
    if word:
        out.append(dict(w=word, s=round(start, 3), e=round(end, 3)))
    return [w for w in out if re.search(r'[\w₹%]', w['w'])]


def refused(code, body):
    """A failed answer of ElevenLabs as (one sentence, what to do)."""
    try:
        detail = json.loads(body).get('detail')
    except (ValueError, AttributeError):
        detail = body.strip()
    if isinstance(detail, list):  # a list of wrong fields
        detail = detail[0] if detail else ''
    status, words = '', detail
    if isinstance(detail, dict):
        status = str(detail.get('status') or detail.get('code') or '')
        words = detail.get('message') or detail.get('msg') or status
    words = re.sub(r'\s+', ' ', str(words or '')).strip()[:200]
    said = f'. It said: "{words}"' if words and not words.startswith('<') else ''
    other = 'or give a recording with --voice voice.mp3'
    if 'quota' in status or 'credit' in status:  # sent with the same 401 as a wrong key
        return (
            'The ElevenLabs account has too few credits left' + said,
            f'add credits or shorten the script, {other}',
        )
    problem, fix = {
        401: ('ElevenLabs does not accept the key', 'copy the key again into ELEVENLABS_API_KEY in the .env file'),
        402: ('The plan of this ElevenLabs account does not allow this', f'choose another voice or plan, {other}'),
        403: ('The ElevenLabs key may not do this', 'allow "Text to Speech" for the key on the ElevenLabs site'),
        404: ('ElevenLabs has no such voice', 'copy the voice id again from the voice page'),
        429: ('ElevenLabs is busy or gets too many requests', 'wait a minute and run the same command again'),
    }.get(code, (f'ElevenLabs answered with error {code}', f'check the voice id and "lang", {other}'))  # fmt: skip
    if code >= 500:
        problem, fix = (
            'ElevenLabs has a fault on its side',
            'wait a few minutes and run the same command again',
        )
    return problem + said, fix


def elevenlabs(text, voice, folder, model='eleven_v3', lang=None):
    """Speak `text` in one take. Costs credits of your ElevenLabs account."""
    key = secret('ELEVENLABS_API_KEY')
    if not key:
        raise Stop(
            'No ElevenLabs key found',
            next='put ELEVENLABS_API_KEY=your-key in a file called .env in the studio folder, '
            'or give a recording with --voice voice.mp3',
        )
    if not voice:
        raise Stop(
            'Which ElevenLabs voice?', next='use --voice elevenlabs:VOICE_ID (copy it from the voice page)'
        )
    body = dict(text=text, model_id=model)
    if lang and model != 'eleven_multilingual_v2':
        body['language_code'] = lang
    request = urllib.request.Request(
        f'{API.rstrip("/")}/v1/text-to-speech/{urllib.parse.quote(voice.strip(), safe="")}/with-timestamps'
        '?output_format=mp3_44100_128',
        json.dumps(body).encode(),
        {'xi-api-key': key, 'Content-Type': 'application/json'},
    )
    try:
        with urllib.request.urlopen(request, timeout=300) as r:
            answer = json.load(r)
        sound = base64.b64decode(answer['audio_base64'])
    except urllib.error.HTTPError as e:
        problem, fix = refused(e.code, e.read().decode('utf-8', 'replace'))
        raise Stop(problem, next=fix) from None
    except (OSError, UnicodeError) as e:  # no connection, no answer in time, or a key with odd letters
        if isinstance(e, UnicodeError):
            raise Stop(
                'The ElevenLabs key has letters that do not belong in it', next='copy it again'
            ) from None
        why = getattr(e, 'reason', None) or e
        raise Stop(
            f'ElevenLabs could not be reached: {why}', next='check the internet connection and run it again'
        ) from None
    except (ValueError, KeyError, TypeError):
        raise Stop(
            'ElevenLabs sent an answer without sound',
            next='run it again, or give a recording with --voice voice.mp3',
        ) from None
    (folder / 'voice-raw.mp3').write_bytes(sound)
    letters = answer.get('alignment') or answer.get('normalized_alignment')
    words = words_from_letters(letters) if letters else None
    warn('ElevenLabs: speech made on the free plan may not be used commercially; a paid plan allows it')
    return folder / 'voice-raw.mp3', words


def level(x):
    """How loud every hundredth of a second is."""
    return np.sqrt(np.add.reduceat(np.asarray(x) ** 2, np.arange(0, len(x), 160)) / 160 + 1e-12)


def loud(level):
    """For every hundredth of a second: is there more than room noise?"""
    top = np.percentile(level, 98)  # one click must not count as the voice
    return level > min(max(np.percentile(level, 15) * 2.2, top * 0.03), top * 0.08)


def quiet_parts(is_loud, start, end, least=0.06):
    """Pauses between two moments, as (from, to) in seconds."""
    a, b = max(0, int(start * 100)), min(len(is_loud), int(end * 100) + 1)
    out, since = [], None
    for k in range(a, b + 1):
        if k < b and not is_loud[k]:
            since = k if since is None else since
        elif since is not None:
            if (k - since) / 100 >= least:
                out.append((since / 100, k / 100))
            since = None
    return out


def pause_between(level, before, after):
    """The longest pause between the middles of two words; when noise or music fills it, the quietest moment."""
    start, end = (before['s'] + before['e']) / 2, (after['s'] + after['e']) / 2
    quiet = quiet_parts(loud(level), start, end)
    if quiet:
        return max(quiet, key=lambda q: q[1] - q[0])
    near = (before['e'] + after['s']) / 2  # stay close: letters like p and t are quiet moments inside a word
    a, b = int(max(start, near - 0.15) * 100), int(min(end, near + 0.15) * 100)
    smooth = np.convolve(level, np.ones(7) / 7, 'same')[a:b]
    if not len(smooth):
        return before['e'], after['s']
    at = (a + int(smooth.argmin())) / 100
    return at - 0.03, at + 0.04


def settle(words, is_loud):
    """Listening often starts a word inside the pause before it. Move such edges to where the voice really is."""
    out = []
    for i, w in enumerate(words):
        s, e = w['s'], w['e']
        for a, b in quiet_parts(is_loud, s, e, 0.16):
            if a - s < 0.15 and e - b > 0.05:
                s = b
            elif e - b < 0.05 and a - s > 0.05:
                e = a
        after = words[i + 1]['s'] if i + 1 < len(words) else len(is_loud) / 100
        limit = min(after, w['e'] + 0.3)
        if e == w['e']:  # the end of a word that is still loud belongs to it
            while e < limit and is_loud[min(int(e * 100), len(is_loud) - 1)]:
                e = min(limit, e + 0.01)
        out.append(dict(w, s=round(float(s), 3), e=round(float(e), 3)))
    return out


def says_twice(script):
    """True when the script itself repeats a few words soon after, so a repeat in the voice is no mistake."""
    n = [norm(w) for w in script.split() if norm(w)]
    for i in range(len(n)):
        for j in range(i + 2, min(i + 12, len(n) - 1)):
            if n[i : i + 2] == n[j : j + 2] and (j == i + 2 or n[i : i + 3] == n[j : j + 3]):
                return True
    return False


def tighten(source, words, out, gap=0.5, script=''):
    """Take out pauses over half a second, "um" and repeated lines. -> words with their new times

    What the script says itself is never taken out.
    """
    x = pcm(source)
    words = settle(words, loud(level(x)))
    keep, dropped = keep_ranges(
        words,
        x,
        probe(source)['dur'],
        gap=gap,
        pad=0.11,
        fillers=not any(FILLER.match(w) for w in script.split()),
        retakes=not says_twice(script),
    )
    parts = [
        f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,'
        f'afade=t=out:st={max(0, b - a - 0.012):.4f}:d=0.012[p{i}]'
        for i, (a, b) in enumerate(keep)
    ]
    chain = ';'.join(parts) + ';' + ''.join(f'[p{i}]' for i in range(len(keep)))
    ff('-i', source, '-filter_complex', chain + f'concat=n={len(keep)}:v=0:a=1[a]', '-map', '[a]', '-ar', '48000', '-ac', '1', out)  # fmt: skip
    timed, _, _ = remap(words, keep, set(dropped))
    return timed


def silent(lines, pace=2.7):
    """Word times for a reel with no voice: about 2.7 words a second, a short rest between scenes."""
    out, t = [], 0.15
    for line in lines:
        for w in line.split():
            d = max(0.16, (0.6 + 0.075 * len(w)) / pace)
            out.append(dict(w=w, s=round(t, 3), e=round(t + d * 0.92, 3)))
            t += d + (0.12 if re.search(r'[,.!?।]$', w) else 0)
        t += 0.3
    return out


def given(file):
    """Word times that came with a recording, so it need not be heard again. -> [{w, s, e}]

    Takes [{"w", "s", "e"}], [{"text", "start", "end"}] and the letter times of ElevenLabs. [directions] are left out.
    """
    if not Path(file).exists():
        raise Stop(f'No word times at {file}')
    try:
        data = json.loads(Path(file).read_text(encoding='utf-8-sig'))
    except ValueError as e:
        raise Stop(f'{Path(file).name} is not valid JSON: {e}') from None
    if isinstance(data, dict):
        letters = data.get('alignment') or data.get('normalized_alignment') or data
        if 'characters' in letters:
            return words_from_letters(letters)
        data = data.get('words') or []
    out = []
    for q in data:
        if not isinstance(q, dict):
            continue
        text = str(q.get('w') or q.get('text') or q.get('word') or '').strip()
        start, end = q.get('s', q.get('start')), q.get('e', q.get('end'))
        if text and isinstance(start, (int, float)) and isinstance(end, (int, float)):
            out.append(dict(w=text, s=float(start), e=float(end)))
    words, inside = [], False
    for w in out:  # a direction such as [very calm] may be several entries
        inside = inside or w['w'].startswith('[')
        if not inside and re.search(r'\w', w['w']):
            words.append(w)
        if w['w'].endswith(']'):
            inside = False
    if not words:
        raise Stop(
            f'No word times in {Path(file).name}',
            next='it needs a list such as [{"w": "hello", "s": 0.4, "e": 0.7}], or leave it out',
        )
    return words


def recorded(source, lang, folder):
    """Listen to a recording."""
    if not Path(source).exists():
        raise Stop(f'No voice file at {source}')
    if not probe(source)['audio']:
        raise Stop(f'{Path(source).name} has no sound')
    heard = transcribe(source, lang, cache=folder / 'words-raw.json')['words']
    if not heard:
        raise Stop('No speech found in the voice file')
    return heard


def ends_at(path, words):
    """When the voice really stops: the last loud moment, a little after the last word's time."""
    x = np.abs(pcm(path))
    hop = 160
    level = np.array([x[i : i + hop].max() for i in range(0, len(x) - hop, hop)])
    loud = np.nonzero(level > level.max() * 0.04)[0]
    return max(words[-1]['e'], (loud[-1] + 1) * hop / 16000 if len(loud) else 0)
