#!/usr/bin/env python3
"""Talking video in, finished reel out.
  reel.py clip.mp4 -o out --style glass [--lang hi] [--words times.json] [--music bed.mp3] [--stills]
  reel.py --render out            render again after editing out/plan.json
  reel.py --styles                list the looks
Steps: words, cut pauses and retakes, 9:16 on the speaker, cut-out, plan effects on the spoken words, sound, render, check.
"""
import argparse, shutil
from common import *
from scipy.io import wavfile
STY = json.loads((HERE/'styles.json').read_text())
STOP = set('the a an and or but so to of in on at for is are was were be it its this that these you your we our i my me he she they them with as if not no do does did can will just very from by have has had about into then than there here what which who how why when hai hain ka ki ke ko se mein me main ne par aur ya to toh bhi hi ye yeh wo woh vo kya kyun kaise jo jab tab ab ek ho hota hoti hote tha thi the kar karo karte karna raha rahi rahe liye gaya gayi aap hum tum mera meri aapka aapki aapke aapko apna apni apne kuch koi bahut sab le lo de do sakta sakti sakte'.split())
NEG = set('no not never dont don\'t stop without mat nahi nahin kabhi bina galat wrong mistake cancel'.split())
UNIT = set('lakh lakhs crore crores hazaar hazar thousand percent % din days ghante hours hour saal years year months month mahine rupaye rupees rs k million'.split())
NUMW = set('do teen char chaar paanch panch chhe saat aath nau das bees pachaas sau chaudah two three four five six seven eight nine ten fourteen hundred'.split())
ICONS = [('lock', 'safe secure lock security suraksh bharosa trust'), ('cal', 'day days month din mahine time date kal aaj week'), ('bell', 'call alert remind yaad'), ('doc', 'paper papers document rc statement form file'), ('heart', 'love family ghar home parivar'), ('comment', 'question sawaal ask pooch comment dm message'), ('up', 'grow more zyada badh increase top'), ('star', 'best lakh crore money paisa cash value')]
SFX = {'film-burn': 'whoosh', 'comet-words': 'whoosh', 'golden-slam': 'slam', 'stamp-slam': 'slam', 'tight-type': 'thud', 'giant-two': 'thud', 'giant-two-outline': 'thud', 'cloud-slam': 'impact', 'word-hide-reveal': 'riser', 'torn-cover': 'rip', 'paper-headline': 'paper', 'cutout-collage': 'paper', 'crayon-circle': 'paper', 'flower-bloom': 'pop', 'punch-zoom': 'swipe', 'payoff-tag': 'ding', 'backdrop-swap': 'whoosh', 'glass-object': 'pop', 'glass-pill': 'pop', 'big-number-behind': 'impact', 'dream-room': 'whoosh', 'echo-trail': 'whoosh', 'struck-pill': 'swipe', 'sky-reveal': 'riser', 'basic-headline': 'pop', 'zoom-hold': None, 'grade': None}
KEEPCAP = set('comet-words backdrop-swap cloud-slam sky-reveal doodle-halo echo-trail dream-room punch-zoom film-burn vertigo flower-bloom zoom-hold grade headline-wall-sky riso-print ascii-me pixel-me engraving orbit-cards'.split())
nm = lambda w: re.sub(r"[^\w%₹'’]", '', w.lower())

def sentences(W):
    S = []; c = []
    for i, w in enumerate(W):
        c.append(w); n = W[i+1] if i+1 < len(W) else None
        if not n or re.search(r'[.!?।]$', w['w']) or n['s']-w['e'] > .55 or (len(c) > 9 and re.search(r',$', w['w'])) or len(c) > 16: S.append(c); c = []
    return S
def moment(S):
    """the one word worth showing in a sentence: a marked word, a number, a 'no', or the most solid word"""
    r = [dict(x, t=re.sub(r'[*]', '', x['w']), n=nm(x['w'].replace('*', ''))) for x in S]
    for i, x in enumerate(r):
        num = re.search(r'\d', x['n']) or (x['n'] in NUMW and i+1 < len(r) and r[i+1]['n'] in UNIT)
        if num and not re.fullmatch(r'[12]', x['n']):
            j = i+1
            while j < len(r) and j < i+4 and (r[j]['n'] in UNIT or r[j]['n'] in ('se', 'to', 'tak') or re.search(r'\d', r[j]['n'])): j += 1
            return 'number', i, j, r
    k = next((i for i, x in enumerate(S) if '*' in x['w']), None)
    if k is None:
        c = [(len(x['n'])+(2 if i > len(r)*.4 else 0), i) for i, x in enumerate(r) if x['n'] not in STOP and len(x['n']) > 3]; k = max(c)[1] if c else len(r)-1
    return ('neg' if any(x['n'] in NEG for x in r[max(0, k-2):k+2]) else 'key'), k, k+1, r
def phrase(r, i, j, most=6):
    """the words around the key word that make sense alone: its comma-to-comma part, cut to six words"""
    a = next((k+1 for k in range(i-1, -1, -1) if re.search(r'[,.!?।]$', r[k]['t'])), 0); b = next((k+1 for k in range(j-1, len(r)) if re.search(r'[,.!?।]$', r[k]['t'])), len(r))
    if b-a > most: b = min(b, max(j, i+5)); a = max(a, min(i, b-most))
    while b-a > 3 and r[a]['n'] in ('to', 'toh', 'aur', 'and', 'so', 'but', 'lekin', 'kyunki', 'because', 'ye', 'yeh'): a += 1
    return a, b
def fill(o, S, i, j, r, color):
    cl = lambda s: re.sub(r'^[\s,.!?]+|[\s,.!?।]+$', '', s)
    key = cl(' '.join(x['t'] for x in r[i:j])); a, b = phrase(r, i, j); line = cl(' '.join(x['t'] for x in r[a:b])); rest = cl(' '.join(x['t'] for x in r[j:j+3])) or cl(' '.join(x['t'] for x in r[max(0, i-3):i]))
    near = [cl(x['t']) for x in r[a:b]]; cont = [x for x in near if nm(x) not in STOP] or near; st = [cl(' '.join(x['t'] for x in r[max(a, i-3):i])), key, cl(' '.join(x['t'] for x in r[j:min(b, j+3)]))]
    st[2] = re.sub(r'(\s+|^)(ka|ki|ke|ko|se|mein|me|par|ne|of|the|a|an|to|in|on|for|and|aur)$', '', st[2], flags=re.I); st = [x for x in st if x][:3]; st = st[:next(q for q, x in enumerate(st) if x == key)+1] if len(' '.join(st)) > 34 else st
    ic = next((n for n, w in ICONS if any(x['n'] in w.split() for x in r)), 'spark'); pre = [x for x in map(cl, (x['t'] for x in r[a:i])) if nm(x) not in STOP][-1:]; post = [x for x in map(cl, (x['t'] for x in r[j:b])) if nm(x) not in STOP][:1]; two = (pre+[key] if pre else [key]+post) if j-i == 1 else [cl(r[i]['t']), cl(' '.join(x['t'] for x in r[i+1:j]))]
    V = {'$NUM': key.upper(), '$REST': rest, '$LINE': line, '$Line': line[:1].upper()+line[1:], '$KEY': key.upper(), '$key': key, '$STACK': '|'.join(st).upper(), '$TWO': '|'.join(two).upper(), '$ICON': ic, '$COLOR': color, '$ITEMS': '|'.join(dict.fromkeys(cont[:4]))}
    return {k: V.get(v, v) for k, v in o.items()}
def plan(W, cuts, dur, st, person=True):
    F = []; col = st.get('colors', ['#4a7dff']); n = {}; last = -9.; c = 0; B = []
    F.append(dict(fx='grade', start=0, end=dur, opts=st['grade']))
    edges = [0]+[x for x in cuts if .8 < x < dur-.5]+[dur]; p = st['punch']; k = 0; seg = [0]
    for x in edges[1:]:
        if x-seg[-1] >= 1.4 or x == dur: seg.append(x)
    for a, b in zip(seg, seg[1:]):
        z = p[k % len(p)]; k += 1
        F.append(dict(fx='zoom-hold', start=a, end=b, opts=dict(zoom=str(z), push='0.03')))
    for q, S in enumerate(sentences(W)):
        cue = st['cues']; first = q == 0 and 'open' in cue; full = S
        if first: S = [w for w in S if w['s'] < 2.4] or S      # the opener shows only words said while it is up
        kind, i, j, r = moment(S); opts = cue['open'] if first else cue.get(kind) or cue.get('key')
        t = max(0, S[i]['s']-.12) if not first else 0.
        if not opts or (not first and t-last < st['every']): continue
        fx, o = opts[n.get(kind, 0) % len(opts)]; n[kind] = n.get(kind, 0)+1
        e = min(dur, max(t+1.7, S[-1]['e']+.25 if S[-1]['e'] < t+3.6 else t+2.7)); s2 = next((x['s'] for x in W if x['s'] > e-.3), dur); e = min(dur, max(t+1.5, min(e, s2+.2)))
        if e-t < 1.2: continue
        F.append(dict(fx=fx, start=round(t, 3), end=round(e, 3), opts=fill(o, S, i, j, r, col[c % len(col)]), said=' '.join(x['w'] for x in full))); c += 1; last = t
        if fx not in KEEPCAP: B.append((t, e))
        if st.get('cut') and q and c % 2 == 0 and t > 1: F.append(dict(fx='film-burn' if st['cut'] == 'film-burn' else 'zoom-hold', start=round(max(0, t-.28), 3), end=round(t+.28, 3), opts={} if st['cut'] == 'film-burn' else dict(zoom='1.06')))
    # captions step aside while an effect is showing the same words
    t = 0; fx, o = st['caption']
    for a, b in sorted(B)+[(dur, dur)]:
        if a-t > .25: F.append(dict(fx=fx, start=round(t, 3), end=round(a, 3), opts=o))
        t = max(t, b)
    return F
def voice(x):  # soft top and tail
    return x
def mix(out, src, effects, dur, level, music=None):
    from sfx import make, SR as S2
    bed = np.zeros(int(dur*S2)+S2); last = {}
    for k, e in enumerate(effects):
        s = SFX.get(e['fx'], 'pop' if not e['fx'].startswith('cap-') else None)
        if e.get('sfx') is not None: s = e['sfx'] or None
        if not s: continue
        a = make(s, k)*level*.34; i = max(0, int((e['start']-(.12 if s in ('whoosh', 'swipe') else 0))*S2))
        if s == 'riser': i = int(e['start']*S2)
        bed[i:i+len(a)] += a[:max(0, len(bed)-i)]
    wavfile.write(out/'sfx.wav', S2, (np.clip(bed[:int(dur*S2)], -1, 1)*32767).astype(np.int16))
    I = ['-i', src, '-i', out/'sfx.wav']; g = '[0:a]aresample=48000,highpass=f=75,acompressor=threshold=-21dB:ratio=2.6:attack=8:release=160:makeup=3,aformat=channel_layouts=stereo,asplit=2[v][key];[1:a]aformat=channel_layouts=stereo[s];'
    if music: I += ['-stream_loop', '-1', '-i', music]; g += f'[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.34,afade=t=in:d=0.4,afade=t=out:st={max(0, dur-1.2):.2f}:d=1.2[m0];[m0][key]sidechaincompress=threshold=0.035:ratio=7:attack=20:release=320[m];[v][s][m]amix=inputs=3:normalize=0[o]'
    else: g += '[key]anullsink;[v][s]amix=inputs=2:normalize=0[o]'
    raw = out/'mix-raw.wav'; ff(*I, '-filter_complex', g, '-map', '[o]', '-t', f'{dur:.3f}', raw); i, pk = loudness(raw)
    ff('-i', raw, '-af', f'volume={-14-i:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled', '-ar', '48000', out/'mix.wav'); raw.unlink()
def stills(out, P, times=None):
    T = times or [round(e['start']+(e['end']-e['start'])*.62, 2) for e in P['effects'] if e['fx'] not in ('grade', 'zoom-hold', 'film-burn')][:24]
    d = out/'stills'; shutil.rmtree(d, ignore_errors=True); run('node', FX/'render.mjs', out/'plan.json', d, '--still', ','.join(map(str, T)), '--scale', '.4')
    I = [x for t in T for x in ('-i', d/f't{t:.2f}.jpg')]; c = min(6, len(T))
    if len(T) > 1: ff(*I, '-filter_complex', ''.join(f'[{i}]' for i in range(len(T)))+f'xstack=inputs={len(T)}:fill=white:layout='+'|'.join(f'{i%c*440}_{i//c*776}' for i in range(len(T))), out/'stills.jpg'); return out/'stills.jpg'
def check(f, dur):
    p = probe(f); i, pk = loudness(f); b = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-vf', 'blackdetect=d=.1:pix_th=.03', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr.count('black_start')
    R = [('size', p['w'] == 1080 and p['h'] == 1920, f"{p['w']}x{p['h']}"), ('length', abs(p['dur']-dur) < .12, f"{p['dur']:.2f}s"), ('loudness', -15.2 < i < -12.8, f'{i:.1f} LUFS'), ('peak', pk < -.5, f'{pk:.1f} dBTP'), ('black frames', b == 0, str(b))]
    for n, ok, v in R: print(('  ok   ' if ok else '  FIX  ')+n+': '+v)
    return all(r[1] for r in R)
def render(out, scale='1'):
    P = json.loads((out/'plan.json').read_text()); mix(out, out/'cut.mp4', P['effects'], P['duration'], P.get('sfx_level', .5), P.get('music'))
    f = out/'reel.mp4'; run('node', FX/'render.mjs', out/'plan.json', f, '--scale', scale); return f, P
def build(video, out, style='clean', lang=None, words=None, music=None, roman=True, tight=True, only_plan=False, do_stills=True, mode='auto', pre=None):
    out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=True); st = json.loads(Path(style).read_text()) if str(style).endswith('.json') else STY[style]; src = Path(video).resolve(); x = pcm(src); info = probe(src)
    W = pre if pre is not None else load_words(words) if words else transcribe(src, lang, cache=out/'words-raw.json')['words']
    if not W: raise SystemExit('No speech found. For a clip with no talking, write a plan by hand: see fx/README.md')
    keep, drop = keep_ranges(W, x, info['dur']) if tight else ([[0, round(info['dur']*30)/30]], [])
    Wd, cuts, dur = remap(W, keep, set(drop)); print(f"{len(W)} words; {info['dur']:.1f}s -> {dur:.1f}s, {len(keep)} parts, {len(drop)} words dropped")
    cut(src, keep, out/'tight.mp4'); print('framing:', reframe_(out/'tight.mp4', out/'cut.mp4', mode)); (out/'tight.mp4').unlink(missing_ok=True)
    if roman: Wd = [dict(w, w=romanise(w['w'])) for w in Wd]
    warn_numbers(Wd); (out/'words.json').write_text(json.dumps(Wd, ensure_ascii=False)); run(sys.executable, FX/'prep.py', out/'cut.mp4', out/'work')
    dur = min(dur, json.loads((out/'work/clip.json').read_text())['n']/30)
    P = dict(work='work', words='words.json', duration=round(dur, 3), audio='mix.wav', style=style, sfx_level=st['sfx'], effects=plan(Wd, cuts, dur, st))
    if music: P['music'] = str(Path(music).resolve())
    (out/'plan.json').write_text(json.dumps(P, ensure_ascii=False, indent=1)); print('plan:', ', '.join(f"{e['fx']}@{e['start']:.1f}" for e in P['effects'] if not e['fx'].startswith(('cap-', 'zoom-hold', 'grade'))))
    if do_stills: print('look at:', stills(out, P))
    if only_plan: return out/'plan.json'
    f, P = render(out); check(f, P['duration']); return f
def reframe_(a, b, mode):
    from reframe import reframe
    return reframe(a, b, 0, None, mode)
if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('video', nargs='?'); a.add_argument('-o', '--out', default='reel-out'); a.add_argument('--style', default='clean', help='a name from --styles, or a style.json from reference.py'); a.add_argument('--lang'); a.add_argument('--words'); a.add_argument('--music'); a.add_argument('--hindi-letters', action='store_true', help='keep Hindi script on screen'); a.add_argument('--no-cut', action='store_true'); a.add_argument('--stills', action='store_true', help='stop after the plan and the still pictures'); a.add_argument('--fit', action='store_true', help='keep the whole wide picture'); a.add_argument('--render', metavar='DIR'); a.add_argument('--styles', action='store_true'); z = a.parse_args()
    if z.styles:
        for k, v in STY.items(): print(f"{k:11} {v['for']}{'  (our take on '+v['like']+')' if v.get('like') else ''}")
    elif z.render: o = Path(z.render).resolve(); f, P = render(o); check(f, P['duration'])
    elif z.video and z.style not in STY and not z.style.endswith('.json'): raise SystemExit(f'No style called {z.style}. Choose: '+', '.join(STY))
    elif z.video: print(build(z.video, z.out, z.style, z.lang, z.words, z.music, not z.hindi_letters, not z.no_cut, z.stills, mode='fit' if z.fit else 'auto'))
    else: a.print_help()
