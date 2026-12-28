"""Scene changes for the film look: the last picture becomes a printed sheet that is ripped, cut, peeled or crushed.

  change(name, old, new, pose, seed)  ->  picture        pose 0 to 4, twelve a second; pictures are RGB, 1080 x 1920
"""

import functools
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

W, H = 1080, 1920
POSES = 5
WHITE, CREAM = (252, 249, 241), (250, 244, 230)
SHEETS = [(245, 183, 46), (31, 138, 132), (226, 65, 46)]
EASE = [0.08, 0.24, 0.47, 0.76, 1.08]


# ---------- paper ----------
def random(seed):
    return np.random.default_rng(seed)


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


def wander(n, seed, scales=((260, 1), (70, 0.42), (22, 0.2), (7, 0.11), (2.2, 0.07))):
    """A line that wanders like a tear: n values around 0."""
    r = random(seed)
    out = np.zeros(n, np.float32)
    for size, amount in scales:
        k = int(n / size) + 5
        out += amount * np.interp(np.arange(n) / size, np.arange(k), r.uniform(-1, 1, k)).astype(np.float32)
    return out


@functools.lru_cache(None)
def grain():
    r = random(5)
    noise = lambda: r.standard_normal((H // 2, W // 2)).astype(np.float32)
    g = noise()
    f = 0.6 * blur(g, 0.6) / 0.5 + 0.35 * blur(g, 3) / 0.09 + 0.15 * blur(g, 40) / 0.007
    for a, b in ((6, 0.7), (0.7, 6)):
        f += cv2.GaussianBlur(noise(), (0, 0), a, sigmaY=b) * 2.6
    f = cv2.resize(f, (W, H))
    return f / f.std()


@functools.lru_cache(None)
def paper(colour):
    sheet = np.array(colour, np.float32)[None, None] * (1 + 0.022 * grain()[..., None])
    return np.clip(sheet, 0, 255).astype(np.uint8)


@functools.lru_cache(None)
def grid():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return x, y


def soft(d, w=1.3):
    """Distance to an edge, positive inside, as a mask with a smooth edge."""
    return (np.clip(d / w + 0.5, 0, 1) * 255).astype(np.uint8)


def blend(a, b, mask):
    m = mask[..., None].astype(np.uint16)
    return ((a * (255 - m) + b * m + 127) // 255).astype(np.uint8)


def shade(picture, k):
    return np.clip(picture.astype(np.float32) * k[..., None], 0, 255).astype(np.uint8)


def turn(r=0.0, x=0.0, y=0.0, k=1.0, at=(W / 2, H / 2)):
    m = cv2.getRotationMatrix2D(at, r, k)
    m[:, 2] += (x, y)
    return m


def lay(under, piece, mask, m=None, fall=(16, 24), softness=14, dark=0.5):
    """Put a piece on a picture, with a close shadow and a far one."""
    if m is not None:
        piece = cv2.warpAffine(piece, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        mask = cv2.warpAffine(mask, m, (W, H), flags=cv2.INTER_LINEAR)
    small = cv2.resize(mask, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    s = np.zeros_like(small)
    near = (fall[0] * 0.25, fall[1] * 0.25)
    for (dx, dy), b, k in ((fall, softness, dark), (near, max(2.0, softness * 0.25), dark * 0.7)):
        moved = cv2.warpAffine(small, np.float32([[1, 0, dx / 4], [0, 1, dy / 4]]), (W // 4, H // 4))
        s = np.maximum(s, k * blur(moved, b / 4))
    return blend(shade(under, 1 - cv2.resize(s, (W, H))), piece, mask)


def printed(old):
    """The last picture as a printed sheet: cream margin, a little grain, softer blacks."""
    x, y = grid()
    edge = 11 + 1.2 * wander(H, 3)[:, None]
    inside = soft(np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) - edge)
    ink = np.clip(old.astype(np.float32) * 0.95 + 9, 0, 255) * (1 + 0.018 * grain()[..., None])
    return blend(paper(CREAM), np.clip(ink, 0, 255).astype(np.uint8), inside)


def torn(sheet, d, seed, band=(16, 34)):
    """The part of a sheet where d is above 0, with a white fibrous edge. Returns piece and mask."""
    r = random(seed)
    n = cv2.resize(blur(r.standard_normal((H // 4, W // 4)).astype(np.float32), 5), (W, H)) / 0.056
    fibre = blur(r.standard_normal((H, W)).astype(np.float32), 1.1) / 0.26
    wide = np.clip(band[0] + (band[1] - band[0]) * (0.5 + 0.42 * n), 4, band[1] * 1.7)
    core = d - wide + 2.4 * fibre  # the printed side ends raggedly, before the paper does
    k = 1 - 0.16 * np.clip(1 - np.abs(d - wide) / 7, 0, 1) - 0.13 * np.clip(1 - d / 7, 0, 1) + 0.035 * fibre
    piece = blend(paper(WHITE), sheet, soft(core, 2.2))
    return shade(piece, np.where(core > 2, 1, k).astype(np.float32)), soft(d + 2.2 * fibre, 2.2)


# ---------- the changes: (printed old picture, new picture, pose, seed) ----------
def rip(old, new, pose, seed):
    """Down the middle, or across on every second seed."""
    x, y = grid()
    e = EASE[pose]
    if seed % 2:
        line = H * 0.47 + 60 * wander(W, seed) + (x[0] - W / 2) * 0.16
        d = line[None] - y
        a, ma = torn(old, d, seed + 1, (18, 42))
        b, mb = torn(old, -d, seed + 2, (5, 14))
        out = lay(new, b, mb, turn(-7 * e, 40 * e, 24 + 1080 * e**1.5, at=(0, H)), (18, 34), 20)
        return lay(out, a, ma, turn(-9 * e, -30 * e, -24 - 1120 * e**1.5, at=(W, 0)), (18, 34), 20)
    line = W * 0.5 + 60 * wander(H, seed) - (y[:, 0] - H / 2) * 0.12
    d = line[:, None] - x
    a, ma = torn(old, d, seed + 1, (18, 40))
    b, mb = torn(old, -d, seed + 2, (5, 13))
    out = lay(new, b, mb, turn(-13 * e, 30 + 760 * e**1.5, 60 * e * e, at=(W * 0.8, H * 1.05)), (22, 30), 20)
    return lay(out, a, ma, turn(12 * e, -24 - 800 * e**1.5, 90 * e * e, at=(W * 0.2, H * 1.05)), (22, 30), 20)


def strips(old, new, pose, seed):
    """Six strips are pulled out left and right."""
    x, y = grid()
    n = 6
    lines = [
        H * i / n + 26 * wander(W, seed + i) + (x[0] - W / 2) * 0.05 * (-1) ** i for i in range(1, n)
    ]
    for i, wait in enumerate([2, 5, 0, 3, 1, 4]):
        e = min(1.25, max(0, (pose + 1 - wait * 0.42) / 3.0)) ** 1.35
        if e >= 1.2:
            continue
        d = np.full((H, W), 999.0, np.float32)
        if i:
            d = np.minimum(d, y - lines[i - 1][None])
        if i < n - 1:
            d = np.minimum(d, lines[i][None] - y)
        piece, mask = torn(old, d, seed + 20 + i, (6, 20))
        q = 1 if i % 2 else -1
        m = turn(-q * 7 * e, q * 1180 * e, 40 * e, at=(W / 2, H * (i + 0.5) / n))
        new = lay(new, piece, mask, m, (14, 20), 12)
    return new


def blades(pose):
    """Paper scissors that ride along the cut."""
    out = Image.new('RGBA', (W, H))
    open_, (cx, cy) = (13, 5)[pose], ((430, 990), (800, 720))[pose]
    for q in (1, -1):
        half = Image.new('RGBA', (1400, 1400))
        draw = ImageDraw.Draw(half)
        at = lambda *points: [(700 + a, 700 + q * b) for a, b in points]
        draw.polygon(at((-40, -30), (30, 40), (620, 6), (20, -26)), fill=(203, 208, 218))
        draw.polygon(at((36, 30), (610, 6), (30, 4)), fill=(240, 243, 248))
        draw.line(at((0, 0), (-150, -78)), fill=(242, 138, 46), width=56)
        x, y = at((-270, -120))[0]
        draw.ellipse((x - 130, y - 88, x + 130, y + 88), fill=(242, 138, 46))
        draw.ellipse((x - 84, y - 48, x + 84, y + 48), fill=(0, 0, 0, 0))
        if q < 0:
            draw.ellipse((676, 676, 724, 724), fill=(213, 209, 214))
        half = half.rotate(34 + q * open_, Image.BICUBIC)
        out.alpha_composite(half.crop((700 - cx, 700 - cy, 700 - cx + W, 700 - cy + H)))
    a = np.array(out)
    return shade(a[..., :3], 1 + 0.03 * grain()), a[..., 3].copy()


def scissors(old, new, pose, seed):
    """Cut from corner to corner; the halves drop away."""
    x, y = grid()
    a = math.radians(-34)
    along = x * math.cos(a) + y * math.sin(a)
    d = -(x - W / 2) * math.sin(a) + (y - H * 0.47) * math.cos(a) + 3 * np.sin(along / 60)
    e = [0.05, 0.26, 0.55, 0.86, 1.15][pose]
    for q in (1, -1):
        piece = blend(paper(WHITE), old, soft(q * d - 5))
        if q > 0:
            m = turn(-16 * e, 120 * e + 10, 20 + 1500 * e**1.8, at=(0, H))
        else:
            m = turn(9 * e, -120 * e - 10, -14 - 1500 * e**1.7, at=(W, 0))
        new = lay(new, piece, soft(q * d), m, (20, 30), 18)
    return lay(new, *blades(pose), fall=(18, 26), softness=12) if pose < 2 else new


def peel(old, new, pose, seed):
    """The page is turned off from a corner; its back shows. Every second seed peels to the other side."""
    x, y = grid()
    if seed % 2:
        old, new = old[:, ::-1], new[:, ::-1]
    nx, ny = math.cos(math.radians(52)), math.sin(math.radians(52))
    line = (W * nx + H * ny) * [0.86, 0.64, 0.40, 0.17, -0.06][pose]
    d = line - (x * nx + y * ny)  # above 0 the page still lies flat
    fx, fy = x + 2.18 * d * nx, y + 2.18 * d * ny  # where this point of the turned part comes from
    inside = np.minimum(np.minimum(fx, W - 1 - fx), np.minimum(fy, H - 1 - fy))
    out = lay(new, old, soft(d), None, (26, 30), 26, 0.55)
    back = cv2.remap(old, fx, fy, cv2.INTER_LINEAR)
    back = blend(paper((246, 240, 226)), back, np.full((H, W), 22, np.uint8))  # the print shines through
    u = np.clip((d + 30) / 300, 0, 1)
    k = 0.66 + 0.46 * np.sin(np.clip(u * 2.2, 0, 1.75)) - 0.10 * np.clip((d - 260) / 900, 0, 1)
    k += np.where(inside < 5, 0.05, 0)
    turned = shade(back, k.astype(np.float32))
    out = lay(out, turned, soft(np.minimum(inside, d + 30)), None, (-16, 10), 22, 0.5)
    return out[:, ::-1].copy() if seed % 2 else out


def iris(old, new, pose, seed):
    """A hole is torn in the middle and grows, with coloured layers at its edge."""
    x, y = grid()
    r = np.hypot(x - W / 2, (y - H * 0.45) * 0.86)
    angle = np.arctan2(y - H * 0.45, x - W / 2)
    where = ((angle + math.pi) / (2 * math.pi) * 1999).astype(np.int32)
    radius, spread = [215, 420, 680, 990, 1330][pose], 0.6 + 0.16 * pose

    def outside(q, s):
        f = wander(2000, s, ((210, 1), (80, 0.7), (24, 0.25), (8, 0.13), (3, 0.07)))
        w = np.linspace(0, 1, 200)
        f[-200:] = f[-200:] * (1 - w) + f[0] * w  # the ends of the ring meet
        return r - q - q * 0.13 * f[where] - 14 * f[where]

    for i, (colour, off) in enumerate((((83, 61, 118), 0), ((245, 183, 46), 95), ((244, 116, 91), 190))):
        d = outside(radius + off * spread, seed + i)
        new = lay(new, *torn(paper(colour), d, seed + 7 * i + 1, (7, 20)), None, (12, 18), 12)
    return lay(new, *torn(old, outside(radius + 290 * spread, seed + 5), seed + 40), None, (14, 22), 16, 0.55)


def sheets(old, new, pose, seed):
    """Three coloured sheets are slapped over the picture and swept off again."""
    x, y = grid()
    out = old if pose < 1 else new
    rest = [(-9, -120, -60), (12, 130, 40), (-4, 0, 10)]
    for i, colour in enumerate(SHEETS):
        if pose == 0 and i == 2:
            continue
        edge = 3 * wander(H, seed + i)[:, None]
        d = np.minimum(np.minimum(x + 26, W + 26 - x), np.minimum(y + 26, H + 26 - y)) + edge
        r, dx, dy = rest[i] if pose else [(-9, -260, -200), (17, 330, 420)][i]
        g = max(0, pose - 1 - (2 - i) * 0.35) / 2.1
        if g >= 1.3:
            continue
        r += (-1) ** i * 20 * g
        dx += [-1500, 1600, -1300][i] * g**1.25
        dy += [-700, 300, 1500][i] * g**1.2
        sheet = shade(paper(colour), (1.06 - 0.12 * (x + y) / (W + H)).astype(np.float32))
        out = lay(out, sheet, soft(d), turn(r, dx, dy, 1.12), (24, 34), 22, 0.55)
    return out


def crumple(old, new, pose, seed):
    """The sheet gets creases, shrinks to a ball and is thrown out."""
    r = random(seed)
    across, down = 9, 15
    X, Y = np.meshgrid(np.linspace(0, W, across), np.linspace(0, H, down))
    X = X + r.normal(0, 26, X.shape) * ((X > 0) & (X < W))
    Y = Y + r.normal(0, 26, Y.shape) * ((Y > 0) & (Y < H))
    flat = np.stack([X.ravel(), Y.ravel()], 1).astype(np.float32)
    height = r.normal(0, 0.62, len(flat))
    middle = np.array([W / 2, H * 0.47])
    q = (flat - middle) / (W / 2, H / 2)
    far = np.hypot(*q.T) + 1e-6
    ball = np.sqrt(np.clip(far / 1.35, 0, 1)) * (1 + r.normal(0, 0.09, len(flat)))
    e = [0.16, 0.52, 0.86, 1, 1][pose]
    size = [0, 330, 235, 190, 150][pose]
    target = (q / far[:, None]) * ball[:, None] * size
    shrunk = (flat - middle) * [0.95, 0.62, 0.3, 0.2, 0.15][pose]
    to = shrunk * (1 - e) + target * e if pose else shrunk
    to = to + r.normal(0, 1, flat.shape) * [15, 20, 9, 7, 6][pose]
    a = math.radians([1.5, -7, 24, 70, 120][pose])
    to = to @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    to = to + middle + np.array([(0, 0), (-20, 30), (60, -120), (330, -560), (640, -1010)][pose])
    to = to.astype(np.float32)

    corners = []
    for j in range(down - 1):
        for i in range(across - 1):
            p = j * across + i
            s = p + across
            corners += [(p, p + 1, s + 1), (p, s + 1, s)] if (i + j) % 2 else [(p, p + 1, s), (p + 1, s + 1, s)]
    order = sorted(
        range(len(corners)),
        key=lambda t: height[list(corners[t])].sum() - 2.5 * far[list(corners[t])].mean() * (pose > 0),
    )
    back = paper((250, 245, 232))
    deep = [0.6, 0.72, 0.62, 0.6, 0.6][pose]
    picture, mask = np.zeros((H, W, 3), np.uint8), np.zeros((H, W), np.uint8)
    for t in order:  # one facet after the other, the lowest first
        c = list(corners[t])
        dst = to[c]
        x0, y0 = np.maximum(np.floor(dst.min(0)).astype(int) - 2, 0)
        x1, y1 = np.minimum(np.ceil(dst.max(0)).astype(int) + 3, (W, H))
        if x1 <= x0 or y1 <= y0:
            continue
        g = height[c]
        side = [np.array([*(flat[c[k]] - flat[c[0]]) / 130, g[k] - g[0]]) for k in (1, 2)]
        normal = np.cross(*side)
        normal /= np.linalg.norm(normal) + 1e-6
        normal *= np.sign(normal[2]) or 1
        light = 1 + deep * (0.42 * (normal @ np.array([-0.55, -0.6, 0.58])) - 0.24)
        source = back if pose and (t * 7 + seed) % 10 < [0, 0, 5, 6, 6][pose] else old
        w, h = int(x1 - x0), int(y1 - y0)
        m = cv2.getAffineTransform(flat[c], (dst - (x0, y0)).astype(np.float32))
        facet = cv2.warpAffine(source, m, (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
        cc = dst.mean(0)
        wider = cc + (dst - cc) * (1 + 1.6 / max(8, np.linalg.norm(dst - cc, axis=1).mean()))
        inside = np.zeros((h, w), np.uint8)
        points = np.round((wider - (x0, y0)) * 16).astype(np.int32)
        cv2.fillConvexPoly(inside, points, 255, cv2.LINE_AA, 4)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)  # light falls off over each facet, so folds look sharp
        fade = (xx + x0 - cc[0]) * normal[0] + (yy + y0 - cc[1]) * normal[1]
        fade = np.clip(light - 0.22 * deep * fade / (np.ptp(dst, 0).max() + 1), 0.35, 1.3)
        facet = shade(facet, fade.astype(np.float32))
        picture[y0:y1, x0:x1] = blend(picture[y0:y1, x0:x1], facet, inside)
        mask[y0:y1, x0:x1] = np.maximum(mask[y0:y1, x0:x1], inside)
    if pose >= 2 and mask.any():  # a tight ball: solid paper under the facets, round light, small wrinkles
        x, y = grid()
        cx, cy = x[mask > 0].mean(), y[mask > 0].mean()
        R = size * 1.02
        th, rad = np.arctan2(y - cy, x - cx), np.hypot(x - cx, y - cy)
        lumps = 0.05 * np.sin(5 * th + seed) + 0.035 * np.sin(11 * th + 2 * seed) + 0.02 * np.sin(23 * th)
        edge = R * (1 + lumps)
        picture = blend(shade(back, np.full((H, W), 0.80, np.float32)), picture, mask)
        up = np.sqrt(np.clip(1 - (rad / edge) ** 2, 0, 1))
        light = 0.5 + 0.62 * np.clip((-0.5 * (x - cx) - 0.58 * (y - cy)) / R + 0.62 * up, 0, 1)
        fold = blur(random(seed + pose).standard_normal((H // 2, W // 2)).astype(np.float32), 5)
        fold = np.abs(cv2.resize(fold / fold.std(), (W, H)))
        picture = cv2.addWeighted(picture, 0.72, back, 0.28, 0)
        picture = shade(picture, (light * (1 - 0.20 * np.exp(-((fold / 0.16) ** 2)))).astype(np.float32))
        mask = soft(edge - rad)
    fall = [(18, 26), (34, 50), (46, 70), (60, 90), (70, 110)][pose]
    return lay(new, picture, mask, None, fall, [16, 26, 30, 34, 36][pose])


CHANGES = {
    'paper-rip': rip,
    'paper-strips': strips,
    'paper-sheets': sheets,
    'paper-scissors': scissors,
    'paper-peel': peel,
    'paper-iris': iris,
    'paper-crumple': crumple,
}


def change(name, old, new, pose, seed=1):
    cv2.setNumThreads(1)
    return CHANGES[name](printed(old), new, pose, seed)
