#!/usr/bin/env python3
"""Cut a clip into frames, person cut-outs and face boxes for the effects engine.
prep.py clip.mp4 workdir [--start S --end E] [--no-person] [--fps 30] [--size 1080x1920]
"""
import argparse, json, subprocess, sys, os
from pathlib import Path
import numpy as np, cv2
HERE = Path(__file__).resolve().parent

def matte_session():
    import onnxruntime as ort
    so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count() or 4
    return ort.InferenceSession(str(HERE/'models/modnet.onnx'), so, providers=['CPUExecutionProvider'])

def matte(sess, bgr, ref=512):
    h, w = bgr.shape[:2]
    k = ref/min(h, w); nw, nh = [max(32, int(round(x*k/32))*32) for x in (w, h)]
    x = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)/127.5-1
    a = sess.run(None, {sess.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    return a

def clean_plate(out, files):
    """The empty room: background seen across the clip, holes behind the person filled softly."""
    acc = wgt = None
    for f in files[::max(1, len(files)//12)]:
        im = cv2.resize(cv2.imread(str(f)), (540, 960), interpolation=cv2.INTER_AREA).astype(np.float32)
        m = cv2.resize(cv2.imread(str(out/'m'/(f.stem+'.png')), -1)[:, :, 3], (540, 960))
        w = (cv2.dilate(m, np.ones((25, 25))) < 8).astype(np.float32)[..., None]
        acc = im*w if acc is None else acc+im*w; wgt = w if wgt is None else wgt+w
    pyr = [(acc, wgt)]
    while min(pyr[-1][0].shape[:2]) > 2:
        a, w = pyr[-1]; s = (max(1, a.shape[1]//2), max(1, a.shape[0]//2))
        pyr.append((cv2.resize(a, s, interpolation=cv2.INTER_AREA), cv2.resize(w, s, interpolation=cv2.INTER_AREA).reshape(s[1], s[0], 1)))
    a, w = pyr[-1]; cur = a/np.maximum(w, 1e-4) if w.sum() > 0 else np.full_like(a, 90)
    for a, w in pyr[-2::-1]:
        up = cv2.resize(cur, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC); k = np.clip(w*2, 0, 1)
        cur = up*(1-k)+a/np.maximum(w, 1e-4)*k
    cv2.imwrite(str(out/'plate.jpg'), np.clip(cur, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])

def main():
    p = argparse.ArgumentParser(); p.add_argument('video'); p.add_argument('out')
    p.add_argument('--start', type=float, default=0); p.add_argument('--end', type=float)
    p.add_argument('--fps', type=float, default=30); p.add_argument('--size', default='1080x1920')
    p.add_argument('--no-person', action='store_true'); a = p.parse_args()
    W, H = map(int, a.size.split('x')); out = Path(a.out)
    for d in ('f', 'm'):
        (out/d).mkdir(parents=True, exist_ok=True)
        for old in (out/d).iterdir(): old.unlink()
    cut = ['-ss', str(a.start)] + (['-t', str(a.end-a.start)] if a.end else [])
    # fill the frame and centre-crop; use editor/reframe.py first when the subject is off centre
    vf = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={a.fps}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *cut, '-i', a.video, '-vf', vf, '-q:v', '2', str(out/'f/%05d.jpg')], check=True)
    files = sorted((out/'f').iterdir()); faces = []; found = 0
    det = cv2.FaceDetectorYN.create(str(HERE/'models/yunet.onnx'), '', (270, 480), 0.6)
    sess = None if a.no_person else matte_session(); prev = None; last = None
    for i, f in enumerate(files):
        im = cv2.imread(str(f))
        s = cv2.resize(im, (270, round(270*H/W/2)*2)); det.setInputSize((s.shape[1], s.shape[0]))
        r = det.detect(s)[1]
        if r is not None and len(r):
            b = max(r, key=lambda q: q[2]*q[3]); k = W/270; box = [float(v*k) for v in b[:4]]; found += 1
            last = box if last is None else [l*.7+n*.3 for l, n in zip(last, box)]
        faces.append(last)
        if sess:
            m = matte(sess, im)
            if prev is not None:   # calm flicker, but let real movement through
                d = np.clip(np.abs(m-prev)*4, .45, 1); m = prev*(1-d)+m*d
            prev = m
            g = (np.clip((m-.05)/.9, 0, 1)*255).astype(np.uint8)
            la = np.dstack([np.full_like(g, 255)]*3+[g])
            cv2.imwrite(str(out/'m'/(f.stem+'.png')), la, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        if sess and i % 60 == 59: print(f'  cut-out {i+1} of {len(files)} frames', flush=True)
    if sess: clean_plate(out, files)
    first = next((x for x in faces if x), None)
    faces = [x or first for x in faces]
    json.dump(dict(n=len(files), fps=a.fps, w=W, h=H, person=bool(sess) and found > 0, faces=faces,
                   src=str(Path(a.video).resolve()), start=a.start), open(out/'clip.json', 'w'))
    print(f'{len(files)} frames, face in {found}, person cut-out: {bool(sess)}')
if __name__ == '__main__': main()
