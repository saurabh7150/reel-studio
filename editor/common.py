"""Shared pieces for reel.py and clips.py."""
import json, os, re, subprocess, sys, hashlib
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; FX = ROOT/'fx'
sys.path[:0] = [str(HERE), str(ROOT/'sound')]
from hinglish import romanise
SR = 16000
def run(*a, **k): return subprocess.run([str(x) for x in a], check=True, **k)
def ff(*a): run('ffmpeg', '-v', 'error', '-y', *a)
def probe(p):
    d = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:stream_side_data=rotation:format=duration', '-of', 'json', str(p)]))
    v = next((s for s in d['streams'] if s['codec_type'] == 'video'), {}); w, h = v.get('width', 0), v.get('height', 0)
    if any(abs(int(s.get('rotation', 0))) in (90, 270) for s in v.get('side_data_list', [])): w, h = h, w
    return dict(w=w, h=h, dur=float(d['format']['duration']), audio=any(s['codec_type'] == 'audio' for s in d['streams']))
def pcm(p, sr=SR):
    if not Path(p).exists(): raise SystemExit(f'No such file: {p}')
    if not probe(p)['audio']: raise SystemExit('This video has no sound, so there are no words to work with. For effects without speech, write a plan by hand: fx/README.md shows how.')
    return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']), np.float32)
def join_bits(W):
    """'10' ',00' ',000' and '80' '%' come as pieces: put them back together"""
    out = []
    for w in W:
        if out and re.match(r'^[,.:%\'’-]\S*$', w['w']) and w['s']-out[-1]['e'] < .6: out[-1] = dict(out[-1], w=out[-1]['w']+w['w'], e=w['e'])
        else: out.append(w)
    return out
FILLER = re.compile(r'^(u+m+|u+h+|e+r+m*|h+m+|a+h+m+|अं+|उम्+|अम्+|हम्म+)[.,…]*$', re.I)

def transcribe(video, lang=None, model='mobiuslabsgmbh/faster-whisper-large-v3-turbo', cache=None):
    """word times: [{w, s, e, p}] ; cached next to the work files"""
    c = Path(cache) if cache else None
    if c and c.exists(): return json.loads(c.read_text())
    os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device='cpu', compute_type='int8', cpu_threads=os.cpu_count() or 4)
    seg, info = m.transcribe(pcm(video), language=lang, word_timestamps=True, vad_filter=True, condition_on_previous_text=False, beam_size=3)
    W = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 2)) for s in seg for w in s.words if w.word.strip()]
    r = dict(lang=info.language, words=join_bits(W))
    if c: c.parent.mkdir(parents=True, exist_ok=True); c.write_text(json.dumps(r, ensure_ascii=False))
    return r

def load_words(p):
    """accept our own format, a plain list, Whisper JSON, ElevenLabs style, .srt or .vtt"""
    t = Path(p).read_text(encoding='utf-8-sig')
    if str(p).lower().endswith(('.srt', '.vtt')):
        W = []
        for a, b, txt in re.findall(r'(\d[\d:.,]+)\s*-->\s*(\d[\d:.,]+)[^\n]*\n(.*?)(?=\n\s*\n|\Z)', t, re.S):
            f = lambda x: sum(float(v)*60**i for i, v in enumerate(reversed(x.replace(',', '.').split(':'))))
            ws = re.sub(r'<[^>]+>', '', txt).split(); s, e = f(a), f(b); L = sum(len(w)+1 for w in ws) or 1; k = 0
            for w in ws: W.append(dict(w=w, s=round(s+(e-s)*k/L, 3), e=round(s+(e-s)*(k+len(w))/L, 3))); k += len(w)+1
        return W
    d = json.loads(t)
    if isinstance(d, dict): d = d.get('words') or [w for s in d.get('segments', []) for w in s.get('words', [])]
    g = lambda w, *k: next(w[x] for x in k if x in w)
    return join_bits([dict(w=str(g(w, 'w', 'word', 'text')).strip(), s=float(g(w, 's', 'start', 'start_time')), e=float(g(w, 'e', 'end', 'end_time'))) for w in d if str(g(w, 'w', 'word', 'text')).strip()])

def warn_numbers(W):
    """automatic listening gets numbers wrong ('10 lakh' came back as '10,00,00,000'): show every one for a check"""
    N = [' '.join(romanise(x['w']) for x in W[max(0, i-2):i+3])+f" (at {W[i]['s']:.1f} s)" for i, w in enumerate(W) if re.search(r'\d', w['w'])]
    if N: print('CHECK THESE NUMBERS against what was really said, then fix words.json or plan.json:\n  '+'\n  '.join(N))

def norm(w): return re.sub(r'[^\w\u0900-\u097f]', '', w.lower())

def keep_ranges(words, x, dur, gap=.32, pad=.07, fillers=True, retakes=True):
    """which parts stay: drops silence, um/uh, and the first try when a line is said twice"""
    drop = set()
    for i, w in enumerate(words):
        if fillers and FILLER.match(w['w']): drop.add(i)
    if retakes:
        n = [norm(w['w']) for w in words]
        for i in range(len(n)):
            for j in range(i+2, min(i+12, len(n)-2)):
                k = 0
                while j+k < len(n) and i+k < j and n[i+k] and n[i+k] == n[j+k]: k += 1
                # same three or more words, started again within a few seconds after a break: keep the later try
                if (k >= 3 or (k == 2 and j == i+2)) and words[j]['s']-words[j-1]['e'] > .18 and words[j]['s']-words[i]['s'] < 9: drop.update(range(i, j)); break
    keep = []
    # the loud part near each word edge wins over the listed time, so no syllable is cut
    hop = SR//100; rms = np.sqrt(np.add.reduceat(x**2, np.arange(0, len(x), hop))/hop+1e-12); lim = max(np.percentile(rms, 15)*2.2, rms.max()*.02)
    for i, w in enumerate(words):
        if i in drop: continue
        a, b = w['s']-pad, w['e']+pad; k = int(b*100)
        while k < len(rms) and rms[k] > lim and b < w['e']+.3 and (i+1 >= len(words) or b < words[i+1]['s']-.01): b += .01; k += 1
        k = int(a*100)
        while k > 0 and rms[min(k, len(rms)-1)] > lim and a > w['s']-.2 and (i == 0 or a > words[i-1]['e']+.01): a -= .01; k -= 1
        a, b = max(0, a), min(dur, b)
        if keep and a-keep[-1][1] < gap-2*pad and (i-1) not in drop: keep[-1][1] = max(b, keep[-1][1])
        elif keep and a <= keep[-1][1]: keep[-1][1] = max(b, keep[-1][1])
        else: keep.append([a, b])
    return [[round(a*30)/30, round(b*30)/30] for a, b in keep if b-a > .08], sorted(drop)

def remap(words, keep, drop=()):
    out = []; base = 0; R = []
    for a, b in keep: R.append((a, b, base)); base += b-a
    for i, w in enumerate(words):
        if i in drop: continue
        m = (w['s']+w['e'])/2
        for a, b, o in R:
            if a <= m <= b: out.append(dict(w, s=round(max(a, w['s'])-a+o, 3), e=round(min(b, w['e'])-a+o, 3))); break
    return out, [round(o, 3) for _, _, o in R], base

def cut(video, keep, out, vf=''):
    """join the kept parts, frame-exact, with tiny sound fades so cuts never click"""
    ex = 'between(t,%.4f,%.4f)'; v = '+'.join(ex % (a, b-.001) for a, b in keep)
    P = []; n = len(keep)
    for i, (a, b) in enumerate(keep): P.append(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.008,afade=t=out:st={max(0, b-a-.012):.4f}:d=0.012[a{i}]')
    P.append(''.join(f'[a{i}]' for i in range(n))+f'concat=n={n}:v=0:a=1[a]'); P.append(f"[0:v]fps=30,select='{v}',setpts=N/30/TB{','+vf if vf else ''}[v]")
    s = Path(out).with_suffix('.txt'); s.write_text(';\n'.join(P))
    ff('-i', video, '-/filter_complex' if ffver() >= 7 else '-filter_complex_script', s, '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-c:a', 'aac', '-b:a', '256k', out); s.unlink()
def ffver(): return int((re.search(r'version n?(\d+)', subprocess.check_output(['ffmpeg', '-version'], text=True)) or [0, 6])[1])

def loudness(p):
    t = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(p), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    f = lambda k: float(re.findall(k+r':\s+(-?[\d.]+|-inf)', t)[-1].replace('-inf', '-99')); return f('I'), f('Peak')
