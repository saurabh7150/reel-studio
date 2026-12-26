#!/usr/bin/env python3
"""Copy the feel of a reel you like, not its content.
  reference.py liked.mp4 -o ref        writes ref/measures.json, ref/frames.jpg and ref/style.json
Then look at frames.jpg, change style.json (caption look, effects), and use it:  reel.py mine.mp4 --style ref/style.json
Measured: cuts per minute, brightness, colour strength, main colours, how lively the sound is. Which effects it uses
cannot be measured: that needs eyes on frames.jpg.
"""
import argparse

from common import *
import cv2


def measure(video, out):
    out.mkdir(parents=True, exist_ok=True)
    info = probe(video); w, h = 180, int(round(info['h'] * 180 / info['w'] / 2) * 2); fps = 10
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(video), '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    V = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    hist = [cv2.normalize(cv2.calcHist([f], [0, 1, 2], None, [6] * 3, [0, 256] * 3), None).ravel() for f in V]
    cuts = [i / fps for i in range(1, len(V)) if cv2.compareHist(hist[i - 1], hist[i], cv2.HISTCMP_CORREL) < .75]
    cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > .25]
    pick = V[:: max(1, len(V) // 40)]; hsv = np.stack([cv2.cvtColor(f, cv2.COLOR_RGB2HSV) for f in pick])
    px = pick.reshape(-1, 3)[::37].astype(np.float32)
    _, lab, cen = cv2.kmeans(px, 5, None, (3, 20, 1.), 2, cv2.KMEANS_PP_CENTERS)
    order = np.bincount(lab.ravel()).argsort()[::-1]
    M = dict(length=round(info['dur'], 1), cuts_per_minute=round(len(cuts) / info['dur'] * 60, 1), first_cut=cuts[0] if cuts else None, seconds_per_shot=round(info['dur'] / (len(cuts) + 1), 2),
             brightness=round(float(hsv[..., 2].mean()) / 255, 2), colour_strength=round(float(hsv[..., 1].mean()) / 255, 2), warmth=round(float(px[:, 0].mean() - px[:, 2].mean()) / 255, 2),
             colours=['#%02x%02x%02x' % tuple(int(v) for v in cen[k]) for k in order], loudness=loudness(video)[0] if info['audio'] else None)
    n = 15; ts = [info['dur'] * (i + .5) / n for i in range(n)]
    ff(*[x for t in ts for x in ('-ss', f'{t:.2f}', '-i', video)], '-filter_complex', ''.join(f'[{i}:v]scale=216:-2,trim=end_frame=1,setsar=1[v{i}];' for i in range(n)) + ''.join(f'[v{i}]' for i in range(n)) + f'xstack=inputs={n}:layout=' + '|'.join('+'.join(['0'] + ['w0'] * (i % 5)) + '_' + '+'.join(['0'] + ['h0'] * (i // 5)) for i in range(n)), '-frames:v', '1', out / 'frames.jpg')
    return M


def style(M):
    dark, strong, warm = M['brightness'] < .38, M['colour_strength'] > .45, M['warmth'] > .08
    base = json.loads((HERE / 'styles.json').read_text())['glow-trail' if dark else 'collage' if strong and warm else 'tight-type' if strong else 'editorial' if M['cuts_per_minute'] < 12 else 'clean']
    vivid = [c for c in M['colours'] if max(int(c[i:i + 2], 16) for i in (1, 3, 5)) - min(int(c[i:i + 2], 16) for i in (1, 3, 5)) > 70]
    base.update({'for': 'copied feel, edit me', 'every': round(max(2.4, min(7, M['seconds_per_shot'] * 1.6)), 1), 'punch': [1.0, 1.2 if M['cuts_per_minute'] > 30 else 1.1]})
    base.pop('like', None)
    if vivid: base['colors'] = vivid
    return base


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('video'); a.add_argument('-o', '--out', default='ref'); z = a.parse_args(); o = Path(z.out)
    M = measure(z.video, o); (o / 'measures.json').write_text(json.dumps(M, indent=1)); (o / 'style.json').write_text(json.dumps(style(M), indent=1))
    print(json.dumps(M)); print('look at', o / 'frames.jpg', 'then edit', o / 'style.json')
