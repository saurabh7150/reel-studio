#!/usr/bin/env python3
"""Turn any video into 9:16 that follows the person speaking.
reframe.py in.mp4 out.mp4 [--start S --end E] [--mode auto|fit]
auto: finds faces, picks the one whose mouth moves while there is sound, holds the shot steady, cuts between speakers.
fit: whole picture kept, over a blurred copy.
"""
import argparse, subprocess, sys
from common import *
import cv2
def analyse(video, start, dur, info, step=5):
    """faces five times a second, with mouth movement"""
    w = 640; h = int(round(info['h']*w/info['w']/2)*2)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(dur), '-i', str(video), '-vf', f'fps={step*2},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    det = cv2.FaceDetectorYN.create(str(FX/'models/yunet.onnx'), '', (w, h), .6); prev = None; out = []; hist = None; cuts = []; i = 0
    while True:
        b = p.stdout.read(w*h*3)
        if len(b) < w*h*3: break
        im = np.frombuffer(b, np.uint8).reshape(h, w, 3); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        H = cv2.normalize(cv2.calcHist([im], [0, 1, 2], None, [6, 6, 6], [0, 256]*3), None).ravel()
        if hist is not None and cv2.compareHist(hist, H, cv2.HISTCMP_CORREL) < .72: cuts.append(i/(step*2))
        hist = H
        if i % 2 == 0 or not out: F = det.detect(im)[1]; F = [] if F is None else F
        fs = []
        for f in F:
            x, y, fw, fh = f[:4]; mx, my = (f[10]+f[12])/2, (f[11]+f[13])/2; r = int(max(5, fw*.24)); a, b2 = int(max(0, my-r*.8)), int(max(0, mx-r)); mv = 0.
            if prev is not None:
                q, k = g[a:a+2*r, b2:b2+2*r], prev[a:a+2*r, b2:b2+2*r]
                ea, eb = int(max(0, y+fh*.15)), int(max(0, x+fw*.2)); e1, e2 = g[ea:ea+2*r, eb:eb+2*r], prev[ea:ea+2*r, eb:eb+2*r]
                if q.size and e1.size: mv = float(cv2.absdiff(q, k).mean())-.6*float(cv2.absdiff(e1, e2).mean())   # mouth moves more than the rest
            fs.append(((x+fw/2)/w, (y+fh/2)/h, fw/w, mv))
        out.append(fs); prev = g; i += 1
    p.wait(); return out, cuts, step*2
def path(F, cuts, fps, x, info, dur):
    """one crop centre per sample: steady while the head stays inside, a hard cut when the speaker changes"""
    n = len(F); snd = np.array([np.sqrt(np.mean(x[int(i/fps*SR):int((i+1)/fps*SR)]**2)+1e-12) if int(i/fps*SR) < len(x) else 0 for i in range(n)]); loud = snd > max(snd.max()*.06, 1e-4)
    tr = []   # tracks of the same face
    for i, fs in enumerate(F):
        for f in fs:
            b = min((t for t in tr if i-t['l'] < fps*1.5 and abs(t['x']-f[0]) < .13), key=lambda t: abs(t['x']-f[0]), default=None)
            if b is None: b = dict(x=f[0], l=i, d={}); tr.append(b)
            b['x'] = f[0]; b['l'] = i; b['d'][i] = f
    tr = [t for t in tr if len(t['d']) > max(3, n*.03)]
    if not tr: return None
    S = np.zeros((len(tr), n)); k = int(fps*1.6)
    for a, t in enumerate(tr):
        m = np.zeros(n)
        for i, f in t['d'].items(): m[i] = (max(0, f[3])*loud[i]+.15)*(f[2]**.35)
        S[a] = np.convolve(m, np.ones(k)/k, 'same')
        for i in range(n):
            if not any(j in t['d'] for j in range(max(0, i-3), min(n, i+4))): S[a, i] = -1
    pick = []; cur = int(S[:, :k].mean(1).argmax()); since = 0; cs = {int(c*fps) for c in cuts}
    for i in range(n):
        b = int(S[:, i].argmax()); hard = i in cs or S[cur, i] < 0
        if b != cur and (hard or (S[b, i] > S[cur, i]*1.45+.02 and i-since > fps*1.6)): cur = b; since = i
        pick.append(cur)
    C = []; cx = None
    for i in range(n):
        d = tr[pick[i]]['d']; f = d.get(i) or d.get(min(d, key=lambda j: abs(j-i))); jump = i == 0 or pick[i] != pick[i-1] or i in cs
        if jump: near = [d[j][0] for j in range(i, min(n, i+int(fps))) if j in d]; cx = float(np.median(near)) if near else f[0]
        elif abs(f[0]-cx) > .045: cx += (f[0]-cx)*.16      # follow gently
        C.append((cx, f[1], f[2], jump))
    return C
def reframe(video, out, start=0, end=None, mode='auto', W=1080, H=1920):
    info = probe(video); dur = (end or info['dur'])-start; io = ['-ss', str(start), '-t', str(dur), '-i', video]; en = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-r', '30', '-c:a', 'aac', '-b:a', '256k', '-pix_fmt', 'yuv420p']
    ar = info['w']/info['h']
    if abs(ar-W/H) < .02: ff(*io, '-vf', f'scale={W}:{H}', *en, out); return 'already vertical'
    C = None
    if mode == 'auto':
        F, cuts, fps = analyse(video, start, dur, info); x = pcm(video)[int(start*SR):int((start+dur)*SR)] if info['audio'] else np.zeros(int(dur*SR)); C = path(F, cuts, fps, x, info, dur)
    if not C: ff(*io, '-filter_complex', f'split[a][b];[a]scale={W//4}:{H//4}:force_original_aspect_ratio=increase,crop={W//4}:{H//4},gblur=14,eq=brightness=-.12,scale={W}:{H}[bg];[b]scale={W}:-2[f];[bg][f]overlay=0:(H-h)/2', *en, out); return 'whole picture on blur (no face found)'
    # crop height by face size: a small face gets a closer crop, never past 1.6 times
    fw = float(np.median([c[2] for c in C]))*info['w']; ch = info['h'] if ar > W/H else info['w']*H/W; ch = min(info['h'], max(ch/1.6, min(ch, fw/.30*H/W))); cw = ch*W/H
    p = subprocess.Popen(['ffmpeg', '-v', 'error', *map(str, io), '-r', '30', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-an', '-'], stdout=subprocess.PIPE, bufsize=10**7)
    q = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', *map(str, io), '-map', '0:v', '-map', '1:a?', *en, '-shortest', str(out)], stdin=subprocess.PIPE)
    w, h = info['w'], info['h']; sz = w*h*3//2; i = 0; cx = cy = None
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz: break
        im = cv2.cvtColor(np.frombuffer(b, np.uint8).reshape(h*3//2, w), cv2.COLOR_YUV2BGR_I420); j = min(len(C)-1, int(i/30*fps)); tx, ty, _, jump = C[j]
        if cx is None or (jump and int((i-1)/30*fps) != j): cx, cy = tx, ty
        else: cx += (tx-cx)*.12; cy += (ty-cy)*.04
        x0 = min(max(cx*w-cw/2, 0), w-cw); y0 = min(max(cy*h-ch*.40, 0), h-ch)
        q.stdin.write(cv2.warpAffine(im, np.float32([[W/cw, 0, -x0*W/cw], [0, H/ch, -y0*H/ch]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes()); i += 1
    q.stdin.close(); q.wait(); p.wait(); return f'followed the speaker, {sum(c[3] for c in C)} camera positions'
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('video'); a.add_argument('out'); a.add_argument('--start', type=float, default=0); a.add_argument('--end', type=float); a.add_argument('--mode', default='auto'); z = a.parse_args()
    print(reframe(z.video, z.out, z.start, z.end, z.mode))
