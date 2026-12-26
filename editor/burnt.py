#!/usr/bin/env python3
"""Does this video already have captions in the picture? Then ours are left out.

  burnt.py video.mp4      prints where they are, or "none"

Looks at about 16 frames with a small text finder (PP-OCRv3 detection, Apache-2.0). Captions are text near the
middle of the frame, seen in many frames, whose shape keeps changing. A logo or a shop sign stays the same.
"""

import subprocess
import sys
from pathlib import Path

import numpy as np

from common import FX, with_picture


def text_boxes(session, bgr, limit=640):
    """Boxes [x0, y0, x1, y1] of text in 0 to 1 of the frame."""
    import cv2

    h, w = bgr.shape[:2]
    k = limit / max(h, w)
    nw, nh = [max(32, round(v * k / 32) * 32) for v in (w, h)]
    x = cv2.resize(bgr, (nw, nh)).astype(np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    score = session.run(None, {session.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[
        0
    ][0, 0]
    found, _ = cv2.findContours((score > 0.35).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in found:
        bx, by, bw, bh = cv2.boundingRect(c)
        if bw * bh < 40 or bw < bh or score[by : by + bh, bx : bx + bw].mean() < 0.3:
            continue
        out.append([bx / nw, by / nh, (bx + bw) / nw, (by + bh) / nh])
    return out


def find(video, frames=16):
    """{"height": middle of the captions, 0 is the top and 1 the bottom} when captions are burnt in, else None."""
    import onnxruntime as ort

    info = with_picture(video)
    size = 360 if info['w'] <= info['h'] else 640
    h = round(info['h'] * size / info['w'] / 2) * 2
    raw = subprocess.run(
        [
            *(
                'ffmpeg',
                '-v',
                'error',
                '-i',
                str(video),
                '-vf',
                f'fps={frames / max(info["dur"], 0.5):.4f},scale={size}:{h}',
            ),
            *('-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'),
        ],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    pictures = np.frombuffer(raw, np.uint8)
    pictures = pictures[: len(pictures) // (size * h * 3) * size * h * 3].reshape(-1, h, size, 3)
    if len(pictures) < 3:
        return None
    session = ort.InferenceSession(str(FX / 'models/text.onnx'), providers=['CPUExecutionProvider'])
    bands = {}  # height on screen -> widths seen there, one entry a frame
    for i, im in enumerate(pictures):
        for x0, y0, x1, y1 in text_boxes(session, im):
            centred = abs((x0 + x1) / 2 - 0.5) < 0.14
            if centred and 0.12 < x1 - x0 and 0.012 < y1 - y0 < 0.14 and 0.3 < y0 < 0.92:
                bands.setdefault(round((y0 + y1) / 2 * 12), {})[i] = (x1 - x0, (y0 + y1) / 2)
    best = None
    for band, seen in bands.items():
        near = {**bands.get(band - 1, {}), **bands.get(band + 1, {}), **seen}
        widths = [w for w, _ in near.values()]
        if len(near) >= 0.4 * len(pictures) and np.std(widths) > 0.035:
            if not best or len(near) > best[0]:
                best = (len(near), float(np.median([y for _, y in near.values()])))
    return dict(height=round(best[1], 2)) if best else None


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__.strip())
    print(find(sys.argv[1]) or 'none')
