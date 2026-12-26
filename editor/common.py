"""Shared pieces for reel.py and clips.py."""

import os

os.environ.setdefault('OPENCV_LOG_LEVEL', 'ERROR')  # quiet; must be set before cv2 is loaded
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FX = ROOT / 'fx'
sys.path[:0] = [str(HERE), str(ROOT / 'sound')]
SR = 16000


def run(*a, **k):
    return subprocess.run([str(x) for x in a], check=True, **k)


def ff(*a):
    run('ffmpeg', '-v', 'error', '-y', *a)


def probe(p):
    """Size, length and whether there is sound. A file that is not a video or sound ends in one plain sentence."""
    if not Path(p).exists():
        raise SystemExit(f'No such file: {p}')
    facts = 'stream=codec_type,width,height:stream_side_data=rotation:stream_disposition=attached_pic:format=duration'
    answer = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', facts, '-of', 'json', str(p)],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    d = json.loads(answer.stdout or '{}')
    if answer.returncode or not d.get('streams'):
        raise SystemExit(
            f'{Path(p).name} cannot be opened: it is not a video or sound file, or it is damaged'
        )
    kinds = d['streams']
    # the cover picture inside a music file is not a video
    v = next(
        (s for s in kinds if s['codec_type'] == 'video' and not s.get('disposition', {}).get('attached_pic')),
        {},
    )
    w, h = v.get('width', 0), v.get('height', 0)
    if any(abs(int(s.get('rotation', 0))) in (90, 270) for s in v.get('side_data_list', [])):
        w, h = h, w
    return dict(
        w=w,
        h=h,
        dur=float(d['format'].get('duration', 0)),
        audio=any(s['codec_type'] == 'audio' for s in kinds),
    )


def with_picture(p):
    """probe, for tools that need something to look at."""
    info = probe(p)
    if not info['w'] or not info['dur']:
        raise SystemExit(f'{Path(p).name} has no moving picture in it')
    return info


def pcm(p, sr=SR):
    if not probe(p)['audio']:
        raise SystemExit('This video has no sound, so there are no words to work with')
    return np.frombuffer(
        subprocess.check_output(
            ['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']
        ),
        np.float32,
    )


def join_bits(W):
    """'10' ',00' ',000' and '80' '%' come as pieces: put them back together"""
    out = []
    for w in W:
        if out and re.match(r'^[,.:%\'’-]\S*$', w['w']) and w['s'] - out[-1]['e'] < 0.6:
            out[-1] = dict(out[-1], w=out[-1]['w'] + w['w'], e=w['e'])
        else:
            out.append(w)
    return out


FILLER = re.compile(r'^(u+m+|u+h+|e+r+m*|h+m+|a+h+m+|अं+|उम्+|अम्+|हम्म+)[.,…]*$', re.I)


MODEL = 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'
# without an example of written speech, the model often leaves out every capital and full stop
WRITTEN = {
    'en': 'Good morning. Today we have one question: how does it work? Let us begin.',
    'hi': 'नमस्ते। आज हमारा एक सवाल है: यह कैसे काम करता है? चलिए, शुरू करते हैं।',
}


def transcribe(video, lang=None, model=MODEL, cache=None, quick=False):
    """Word times: [{w, s, e, p}], kept in `cache`. quick is about 4 times faster and misses some words."""
    c = Path(cache) if cache else None
    if c and c.exists():
        return json.loads(c.read_text(encoding='utf-8'))
    sound = pcm(video)
    os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
    from faster_whisper import BatchedInferencePipeline, WhisperModel

    m = WhisperModel(model, device='cpu', compute_type='int8', cpu_threads=os.cpu_count() or 4)
    if quick:
        lang = lang or m.detect_language(sound, vad_filter=True, language_detection_segments=3)[0]
        seg, info = BatchedInferencePipeline(m).transcribe(
            sound,
            language=lang,
            word_timestamps=True,
            batch_size=8,
            beam_size=1,
            initial_prompt=WRITTEN.get(lang),
        )
    else:
        how = dict(word_timestamps=True, vad_filter=True, condition_on_previous_text=False, beam_size=3)
        # hotwords work like a prompt given for every half minute; in Hindi they made the model drop a sentence
        english = dict(language='en', hotwords=WRITTEN['en'], **how)
        if lang == 'en':
            seg, info = m.transcribe(sound, **english)
        else:
            seg, info = m.transcribe(sound, language=lang, **how)
            if info.language == 'en':
                seg, info = m.transcribe(sound, **english)
    W = [
        dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 2))
        for s in seg
        for w in s.words
        if w.word.strip()
    ]
    r = dict(lang=info.language, words=join_bits(W))
    if c:
        c.parent.mkdir(parents=True, exist_ok=True)
        c.write_text(json.dumps(r, ensure_ascii=False), encoding='utf-8')
    return r


def seconds(text):
    """0:01:02,500 or 62.5 as seconds."""
    return sum(float(v) * 60**i for i, v in enumerate(reversed(text.replace(',', '.').split(':'))))


def subtitle_words(text):
    """Words with times from .srt or .vtt. Automatic captions show each line twice or more: it counts once."""
    W, before = [], []
    cues = re.findall(
        r'(\d[\d:.,]*)[ \t]*-->[ \t]*(\d[\d:.,]*)[^\n]*\n(.*?)(?=\n[ \t]*\n|\Z)', text.replace('\r', ''), re.S
    )
    for a, b, body in cues:
        start, end = seconds(a), seconds(b)
        lines = [ln for ln in body.split('\n') if re.sub(r'<[^>]+>', '', ln).strip()]
        plain = [re.sub(r'<[^>]+>', '', ln).split() for ln in lines]
        if all(p in before for p in plain):
            continue
        fresh = [(ln, p) for ln, p in zip(lines, plain) if p not in before]
        before = plain
        length = sum(len(w) + 1 for _, p in fresh for w in p) or 1
        at = start
        for ln, p in fresh:
            exact = re.split(r'<(\d[\d:.]+)>', ln)  # every word with its own time, as YouTube writes them
            if len(exact) > 1:
                bits = [(start, exact[0])] + [(seconds(x), y) for x, y in zip(exact[1::2], exact[2::2])]
                bits = [(s, re.sub(r'<[^>]+>', '', w).strip()) for s, w in bits]
                bits = [(s, w) for s, w in bits if w]
                for (s, w), (e, _) in zip(bits, bits[1:] + [(end, '')]):
                    W.append(dict(w=w, s=round(s, 3), e=round(min(e, s + 0.2 + 0.09 * len(w)), 3)))
                continue
            for w in p:
                step = (end - start) * (len(w) + 1) / length
                W.append(dict(w=w, s=round(at, 3), e=round(at + step * len(w) / (len(w) + 1), 3)))
                at += step
    return W


def load_words(p):
    """accept our own format, a plain list, Whisper JSON, ElevenLabs style, .srt or .vtt"""
    if not Path(p).exists():
        raise SystemExit(f'No such file: {p}')
    t = Path(p).read_text(encoding='utf-8-sig')
    if str(p).lower().endswith(('.srt', '.vtt')):
        return subtitle_words(t)
    d = json.loads(t)
    if isinstance(d, dict):
        d = d.get('words') or [w for s in d.get('segments', []) for w in s.get('words', [])]
    g = lambda w, *k: next(w[x] for x in k if x in w)
    return join_bits(
        [
            dict(
                w=str(g(w, 'w', 'word', 'text')).strip(),
                s=float(g(w, 's', 'start', 'start_time')),
                e=float(g(w, 'e', 'end', 'end_time')),
            )
            for w in d
            if str(g(w, 'w', 'word', 'text')).strip()
        ]
    )


def norm(w):
    return re.sub(r'[^\w\u0900-\u097f]', '', w.lower())


def keep_ranges(words, x, dur, gap=0.32, pad=0.07, fillers=True, retakes=True):
    """which parts stay: drops silence, um/uh, and the first try when a line is said twice"""
    drop = set()
    for i, w in enumerate(words):
        if fillers and FILLER.match(w['w']):
            drop.add(i)
    if retakes:
        n = [norm(w['w']) for w in words]
        for i in range(len(n)):
            for j in range(i + 2, min(i + 12, len(n) - 2)):
                k = 0
                while j + k < len(n) and i + k < j and n[i + k] and n[i + k] == n[j + k]:
                    k += 1
                # same three or more words, started again within a few seconds after a break: keep the later try
                if (
                    (k >= 3 or (k == 2 and j == i + 2))
                    and words[j]['s'] - words[j - 1]['e'] > 0.18
                    and words[j]['s'] - words[i]['s'] < 9
                ):
                    drop.update(range(i, j))
                    break
    keep = []
    # the loud part near each word edge wins over the listed time, so no syllable is cut
    hop = SR // 100
    rms = np.sqrt(np.add.reduceat(x**2, np.arange(0, len(x), hop)) / hop + 1e-12)
    lim = max(np.percentile(rms, 15) * 2.2, rms.max() * 0.02)
    for i, w in enumerate(words):
        if i in drop:
            continue
        a, b = w['s'] - pad, w['e'] + pad
        k = int(b * 100)
        while (
            k < len(rms)
            and rms[k] > lim
            and b < w['e'] + 0.3
            and (i + 1 >= len(words) or b < words[i + 1]['s'] - 0.01)
        ):
            b += 0.01
            k += 1
        k = int(a * 100)
        while (
            k > 0
            and rms[min(k, len(rms) - 1)] > lim
            and a > w['s'] - 0.2
            and (i == 0 or a > words[i - 1]['e'] + 0.01)
        ):
            a -= 0.01
            k -= 1
        a, b = max(0, a), min(dur, b)
        if keep and a - keep[-1][1] < gap - 2 * pad and (i - 1) not in drop:
            keep[-1][1] = max(b, keep[-1][1])
        elif keep and a <= keep[-1][1]:
            keep[-1][1] = max(b, keep[-1][1])
        else:
            keep.append([a, b])
    return [[round(a * 30) / 30, round(b * 30) / 30] for a, b in keep if b - a > 0.08], sorted(drop)


def remap(words, keep, drop=()):
    out = []
    base = 0
    R = []
    for a, b in keep:
        R.append((a, b, base))
        base += b - a
    for i, w in enumerate(words):
        if i in drop:
            continue
        m = (w['s'] + w['e']) / 2
        for a, b, o in R:
            if a <= m <= b:
                out.append(dict(w, s=round(max(a, w['s']) - a + o, 3), e=round(min(b, w['e']) - a + o, 3)))
                break
    return out, [round(o, 3) for _, _, o in R], base


def cut(video, keep, out, vf=''):
    """join the kept parts, frame-exact, with tiny sound fades so cuts never click"""
    ex = 'between(t,%.4f,%.4f)'
    v = '+'.join(ex % (a, b - 0.001) for a, b in keep)
    P = []
    n = len(keep)
    for i, (a, b) in enumerate(keep):
        P.append(
            f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.008,afade=t=out:st={max(0, b-a-.012):.4f}:d=0.012[a{i}]'
        )
    P.append(''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1[a]')
    P.append(f"[0:v]fps=30,select='{v}',setpts=N/30/TB{','+vf if vf else ''}[v]")
    s = Path(out).with_suffix('.txt')
    s.write_text(';\n'.join(P), encoding='utf-8')
    ff(
        '-i',
        video,
        '-/filter_complex' if ffver() >= 7 else '-filter_complex_script',
        s,
        '-map',
        '[v]',
        '-map',
        '[a]',
        '-r',
        '30',
        '-c:v',
        'libx264',
        '-preset',
        'veryfast',
        '-crf',
        '14',
        '-c:a',
        'aac',
        '-b:a',
        '256k',
        out,
    )
    s.unlink()


def ffver():
    return int(
        (re.search(r'version n?(\d+)', subprocess.check_output(['ffmpeg', '-version'], text=True)) or [0, 6])[
            1
        ]
    )


def loudness(p):
    t = subprocess.run(
        ['ffmpeg', '-hide_banner', '-i', str(p), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
        capture_output=True,
        text=True,
    ).stderr
    f = lambda k: float(re.findall(k + r':\s+(-?[\d.]+|-inf)', t)[-1].replace('-inf', '-99'))
    return f('I'), f('Peak')
