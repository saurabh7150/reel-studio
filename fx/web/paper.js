// Cut paper in code: shapes, cards with grain, edges and shadows, and groups that move like paper puppets.
// The frame is 9 wide and 16 tall, (0, 0) in the middle, y up; 1 unit is 120 pixels. Bigger z is nearer.
//
//   const P = paper(c.front);                       // one see-through canvas
//   const g = P.group(null, { x: 1, y: -2 });       // a part that moves together
//   P.cut(g, rr(2, 1), 'red', { z: 0.1 });          // a card in it
//   return (t) => P.draw(t, () => g.set({ r: 5 }));  // called for each new pose, 12 a second
//
// Each card is drawn once with its grain and edge, kept, and only moved after that, so frames are quick.
import * as K from './kit.js';

export const UNIT = 120;
const FAR = 26; // distance of the camera
export const PAL = {
  purple: '#533D76', dark: '#1B1530', gold: '#F5B72E', cream: '#FFF1D6', white: '#FBF7EE', red: '#E2412E',
  coral: '#F4745B', teal: '#1F8A84', mint: '#8FD0B5', sky: '#8CCBE6', blue: '#2C62B4', green: '#3F9B57',
  leaf: '#9CCB5B', orange: '#F28A2E', pink: '#F2A0B0', grey: '#8D8A96', silver: '#D5D1D6', brown: '#7A4A2E',
  lilac: '#B9A3DA', kraft: '#C99C66', road: '#4A4656', black: '#15121A', note: '#7FBF8E', night: '#2B2350',
}; // prettier-ignore
export const colour = (c) => PAL[c] || c;

// ---------- colour helpers ----------
const probe = globalThis.document?.createElement?.('canvas')?.getContext?.('2d', { willReadFrequently: true });
export function rgb(c) {
  c = colour(c);
  if (/^#[0-9a-f]{6}$/i.test(c)) return [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
  probe.canvas.width = probe.canvas.height = 1;
  probe.fillStyle = c;
  probe.fillRect(0, 0, 1, 1);
  return [...probe.getImageData(0, 0, 1, 1).data].slice(0, 3);
}
/** k below 1 darkens, above 1 lightens. */
export const shade = (c, k) =>
  `rgb(${rgb(c).map((v) => Math.round(k < 1 ? v * k : v + (255 - v) * (k - 1)))})`;
export const bright = (c) => rgb(c).reduce((a, v, i) => a + v * [0.3, 0.59, 0.11][i], 0) / 255;
/** Dark or cream, whichever reads better on this colour. */
export const inkOn = (c) => (bright(c) > 0.55 ? PAL.dark : PAL.cream);

// ---------- shapes: a list of steps, each adds or takes away ----------
const bounds = (steps) => {
  const b = [1e9, 1e9, -1e9, -1e9];
  for (const s of steps) {
    if (s.how !== 'add') continue;
    const q = s.shape ? s.shape.box : s.box;
    b[0] = Math.min(b[0], q[0] - (s.grow || 0));
    b[1] = Math.min(b[1], q[1] - (s.grow || 0));
    b[2] = Math.max(b[2], q[2] + (s.grow || 0));
    b[3] = Math.max(b[3], q[3] + (s.grow || 0));
  }
  return b;
};
const shape = (steps) => ({ steps, box: bounds(steps) });
function pointBox(p, m = 0) {
  const xs = p.map((q) => q[0]),
    ys = p.map((q) => q[1]);
  return [Math.min(...xs) - m, Math.min(...ys) - m, Math.max(...xs) + m, Math.max(...ys) + m];
}
export const poly = (p) => shape([{ how: 'add', p, box: pointBox(p) }]);
/** Ellipse. */
export const el = (rx, ry = rx, x = 0, y = 0, n = 44) =>
  poly(
    Array.from({ length: n }, (_, i) => {
      const a = (i / n) * Math.PI * 2;
      return [x + rx * Math.cos(a), y + ry * Math.sin(a)];
    }),
  );
/** Polygon with rounded corners. */
export function round(p, r = 0.15) {
  const out = [];
  for (let i = 0; i < p.length; i++) {
    const a = p[(i - 1 + p.length) % p.length],
      b = p[i],
      c = p[(i + 1) % p.length];
    const la = Math.hypot(a[0] - b[0], a[1] - b[1]),
      lc = Math.hypot(c[0] - b[0], c[1] - b[1]);
    const ka = Math.min(r, la / 2.02) / (la || 1),
      kc = Math.min(r, lc / 2.02) / (lc || 1);
    const s = [b[0] + (a[0] - b[0]) * ka, b[1] + (a[1] - b[1]) * ka],
      e = [b[0] + (c[0] - b[0]) * kc, b[1] + (c[1] - b[1]) * kc];
    for (let k = 0; k <= 5; k++) {
      const u = k / 5,
        v = 1 - u;
      out.push([
        v * v * s[0] + 2 * u * v * b[0] + u * u * e[0],
        v * v * s[1] + 2 * u * v * b[1] + u * u * e[1],
      ]);
    }
  }
  return poly(out);
}
/** Rectangle with round corners, centred on x, y. */
export const rr = (w, h, r = 0.2, x = 0, y = 0) =>
  round(
    [
      [x - w / 2, y - h / 2],
      [x + w / 2, y - h / 2],
      [x + w / 2, y + h / 2],
      [x - w / 2, y + h / 2],
    ],
    r,
  );
export const box = (x0, y0, x1, y1) =>
  poly([
    [x0, y0],
    [x1, y0],
    [x1, y1],
    [x0, y1],
  ]);
/** Soft closed curve through points. */
export function smooth(P, n = 9) {
  const m = P.length,
    out = [];
  for (let i = 0; i < m; i++) {
    const [a, b, c, d] = [P[(i - 1 + m) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]];
    for (let k = 0; k < n; k++) {
      const t = k / n;
      out.push(
        [0, 1].map(
          (j) =>
            0.5 *
            (2 * b[j] +
              (c[j] - a[j]) * t +
              (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t +
              (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3),
        ),
      );
    }
  }
  return poly(out);
}
/** A band of width w along points, with round ends. */
export const stroke = (p, w) => shape([{ how: 'add', p, line: w, box: pointBox(p, w / 2) }]);
/** Letters. size is the height of a capital; x, y is the middle of the line. */
export function text(t, size, { font = 'Anton,HFat', weight = 400, x = 0, y = 0, track = 0, grow = 0 } = {}) {
  const g = probe;
  const em = 100;
  g.font = `${weight} ${em}px ${font}`;
  g.letterSpacing = `${track}px`;
  const cap = g.measureText('H').actualBoundingBoxAscent / em || 0.72;
  const f = size / cap; // font size in units
  const m = g.measureText(t);
  const w = (m.width / em) * f;
  g.letterSpacing = '0px';
  const up = (m.actualBoundingBoxAscent / em) * f,
    down = (m.actualBoundingBoxDescent / em) * f;
  const base = y - size / 2;
  const b = [
    x - w / 2 - 0.03 - grow,
    base - down - 0.03 - grow,
    x + w / 2 + 0.03 + grow,
    base + up + 0.03 + grow,
  ];
  return {
    ...shape([{ how: 'add', t, f, font, weight, track, x: x - w / 2, y: base, grow, box: b }]),
    width: w,
  };
}
export const U = (...s) => shape(s.map((q) => ({ how: 'add', shape: q })));
export const minus = (a, ...b) =>
  shape([{ how: 'add', shape: a }, ...b.map((q) => ({ how: 'cut', shape: q }))]);
export const both = (a, b) => ({
  ...shape([
    { how: 'add', shape: a },
    { how: 'keep', shape: b },
  ]),
});
/** The same outline, r units bigger all round (or smaller, below 0). */
export const grow = (a, r) => shape([{ how: 'add', shape: a, grow: r }]);
/** Moved, turned (degrees) or scaled copy. */
export function move(s, { x = 0, y = 0, r = 0, k = 1, kx = k, ky = k } = {}) {
  const c = Math.cos((r * Math.PI) / 180),
    d = Math.sin((r * Math.PI) / 180);
  const f = ([a, b]) => [x + a * kx * c - b * ky * d, y + a * kx * d + b * ky * c];
  const go = (q) =>
    shape(
      q.steps.map((s) => {
        if (s.shape) return { ...s, shape: go(s.shape) };
        if (s.t != null) throw Error('letters are moved with x and y');
        const p = s.p.map(f);
        const line = s.line && s.line * Math.sqrt(Math.abs(kx * ky));
        return { ...s, p, line, box: pointBox(p, (line || 0) / 2) };
      }),
    );
  return go(s);
}
export const flip = (s) => move(s, { kx: -1, ky: 1 });

/** Scissors never cut a perfect line: short straight snips that wander a little. */
function handCut(s, amount, seed) {
  if (!amount) return s;
  const r = K.rng(seed * 7919 + 13),
    a = [r() * 6.28, r() * 6.28, r() * 6.28, r() * 6.28];
  const f = ([x, y]) => [
    x + amount * (Math.sin(3.1 * y + 1.7 * x + a[0]) + 0.6 * Math.sin(7.3 * x + a[1])),
    y + amount * (Math.sin(2.7 * x - 1.9 * y + a[2]) + 0.6 * Math.sin(6.1 * y + a[3])),
  ];
  const cut = (p, closed) => {
    const out = [];
    for (let i = 0; i < p.length - (closed ? 0 : 1); i++) {
      const b = p[i],
        c = p[(i + 1) % p.length],
        n = Math.max(1, Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / 0.35));
      for (let k = 0; k < n; k++) out.push(f([K.lerp(b[0], c[0], k / n), K.lerp(b[1], c[1], k / n)]));
    }
    if (!closed) out.push(f(p[p.length - 1]));
    return out;
  };
  const go = (q) => ({
    ...q,
    steps: q.steps.map((s) =>
      s.shape ? { ...s, shape: go(s.shape) } : s.t != null ? s : { ...s, p: cut(s.p, !s.line) },
    ),
  });
  return go(s);
}

/** An edge torn by hand from (x0, y) to (x1, y): points that jump. */
export function tornEdge(x0, x1, y, seed = 1, rough = 0.12) {
  const r = K.rng(seed),
    out = [];
  let x = x0,
    drift = 0;
  while (x < x1) {
    drift = drift * 0.86 + (r() - 0.5) * rough * 1.5;
    out.push([x, y + drift + (r() - 0.5) * rough * 0.7]);
    x += 0.05 + r() * 0.13;
  }
  out.push([x1, y + drift]);
  return out;
}

// ---------- drawing a shape as a mask ----------
const CPU = { willReadFrequently: true }; // without a graphics card this is several times quicker
const canvas = (w, h) => {
  const c = document.createElement('canvas');
  c.width = Math.max(1, Math.ceil(w));
  c.height = Math.max(1, Math.ceil(h));
  return c;
};
function trace(g, p, closed) {
  g.beginPath();
  g.moveTo(p[0][0], -p[0][1]);
  for (let i = 1; i < p.length; i++) g.lineTo(p[i][0], -p[i][1]);
  if (closed) g.closePath();
}
const MODE = { add: 'source-over', cut: 'destination-out', keep: 'destination-in' };
const simple = (s) => s.steps.every((q) => q.how === 'add' && !(q.grow < 0) && (!q.shape || simple(q.shape)));
/** Paint shape s in the current colour. g is scaled so that 1 unit = `u` pixels. */
function paint(g, s, grow = 0) {
  for (const q of s.steps) {
    const more = grow + (q.grow || 0);
    if (q.how === 'add' && q.shape && more >= 0 && simple(q.shape)) {
      paint(g, q.shape, more);
      continue;
    }
    if (q.shape || q.how !== 'add') {
      // a part with holes of its own is painted aside first
      const m = g.getTransform(),
        aside = canvas(g.canvas.width, g.canvas.height),
        h = aside.getContext('2d', CPU);
      h.setTransform(m);
      h.lineJoin = h.lineCap = 'round';
      paint(h, q.shape || { steps: [{ ...q, how: 'add', grow: 0 }] });
      g.save();
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.globalCompositeOperation = MODE[q.how];
      if (more) thicken(g, aside, more * m.a);
      else g.drawImage(aside, 0, 0);
      g.restore();
      continue;
    }
    if (q.t != null) {
      g.save();
      g.font = `${q.weight} ${q.f * 100}px ${q.font}`; // drawn 100 times bigger and scaled: tiny fonts are not exact
      g.letterSpacing = `${q.track * q.f}px`;
      g.scale(0.01, 0.01);
      g.fillText(q.t, q.x * 100, -q.y * 100);
      if (more > 0) {
        g.lineWidth = more * 200;
        g.strokeText(q.t, q.x * 100, -q.y * 100);
      }
      g.restore();
      continue;
    }
    trace(g, q.p, !q.line);
    if (q.line) {
      g.lineWidth = q.line + 2 * Math.max(0, more);
      g.stroke();
    } else {
      g.fill();
      if (more > 0) {
        g.lineWidth = 2 * more;
        g.stroke();
      }
    }
  }
}
/** A painted mask made bigger or smaller by r pixels, by stamping it round a circle. */
function thicken(g, img, r) {
  if (r > 0) {
    for (let i = 0; i < 24; i++) {
      const a = (i / 24) * Math.PI * 2;
      g.drawImage(img, Math.cos(a) * r, Math.sin(a) * r);
    }
    g.drawImage(img, 0, 0);
    return;
  }
  // smaller: take away what is bigger than the empty space around it
  const w = img.width,
    h = img.height,
    empty = canvas(w, h),
    e = empty.getContext('2d', CPU);
  e.fillRect(0, 0, w, h);
  e.globalCompositeOperation = 'destination-out';
  e.drawImage(img, 0, 0);
  const out = canvas(w, h),
    o = out.getContext('2d', CPU);
  o.drawImage(img, 0, 0);
  o.globalCompositeOperation = 'destination-out';
  thicken(o, empty, -r);
  g.drawImage(out, 0, 0);
}

// ---------- grain ----------
let grainTile = null;
/** Paper fibre as light greys, 512 pixels square, repeats without a seam. */
function grain() {
  if (grainTile) return grainTile;
  const n = 512,
    r = K.rng(5),
    out = new Float32Array(n * n);
  const layer = (cells, amount) => {
    const v = Float32Array.from({ length: cells * cells }, () => r() - 0.5),
      k = n / cells;
    for (let y = 0; y < n; y++) {
      const fy = y / k,
        y0 = fy | 0,
        ty = fy - y0,
        sy = ty * ty * (3 - 2 * ty);
      for (let x = 0; x < n; x++) {
        const fx = x / k,
          x0 = fx | 0,
          tx = fx - x0,
          sx = tx * tx * (3 - 2 * tx),
          x1 = (x0 + 1) % cells,
          y1 = (y0 + 1) % cells;
        const a = K.lerp(v[y0 * cells + x0], v[y0 * cells + x1], sx),
          b = K.lerp(v[y1 * cells + x0], v[y1 * cells + x1], sx);
        out[y * n + x] += K.lerp(a, b, sy) * amount;
      }
    }
  };
  layer(512, 0.09);
  layer(256, 0.1);
  layer(128, 0.08);
  layer(8, 0.07);
  grainTile = canvas(n, n);
  const g = grainTile.getContext('2d', CPU),
    im = g.createImageData(n, n);
  for (let i = 0; i < n * n; i++) {
    const v = Math.round(255 * K.clamp(0.935 + out[i], 0, 1));
    im.data.set([v, v, v, 255], i * 4);
  }
  g.putImageData(im, 0, 0);
  // single fibres
  for (let i = 0; i < 260; i++) {
    const x = r() * n,
      y = r() * n,
      a = r() * 6.28,
      l = 5 + r() * 16;
    g.strokeStyle = r() < 0.5 ? 'rgba(255,255,255,.35)' : 'rgba(120,105,90,.13)';
    g.lineWidth = 0.7;
    g.beginPath();
    g.moveTo(x, y);
    g.quadraticCurveTo(
      x + Math.cos(a) * l * 0.5 + 2,
      y + Math.sin(a) * l * 0.5,
      x + Math.cos(a) * l,
      y + Math.sin(a) * l,
    );
    g.stroke();
  }
  return grainTile;
}

// ---------- cards ----------
let count = 0;
/** Draw a card once: thickness, colour, grain, lit edge, shaded edge. Returns {img, x, y, u}. */
function bake(card, u, turn) {
  const key = `${u.toFixed(1)} ${turn}`;
  const kept = card.made.get(key);
  if (kept) return kept;
  const pad = 0.1,
    [x0, y0, x1, y1] = card.shape.box;
  const w = (x1 - x0 + 2 * pad) * u,
    h = (y1 - y0 + 2 * pad) * u;
  const at = (g) => {
    g.setTransform(u, 0, 0, u, (pad - x0) * u, (y1 + pad) * u);
    g.lineJoin = g.lineCap = 'round';
    return g;
  };
  const mask = canvas(w, h);
  paint(at(mask.getContext('2d', CPU)), card.shape);
  // light comes from the top left of the room, whatever way the card is turned
  const a = (-turn * Math.PI) / 4,
    lx = -Math.SQRT1_2 * Math.cos(a) + Math.SQRT1_2 * Math.sin(a),
    ly = -Math.SQRT1_2 * Math.sin(a) - Math.SQRT1_2 * Math.cos(a);
  const thick = card.thick * u;
  const face = canvas(w, h),
    f = face.getContext('2d', CPU);
  f.drawImage(mask, 0, 0);
  f.globalCompositeOperation = 'source-in';
  f.fillStyle = card.colour;
  f.fillRect(0, 0, w, h);
  if (card.grain) {
    f.globalCompositeOperation = 'multiply';
    const pattern = f.createPattern(grain(), 'repeat');
    pattern.setTransform(
      new DOMMatrix([u / UNIT, 0, 0, u / UNIT, (card.id * 137) % 512, (card.id * 71) % 512]),
    );
    f.fillStyle = pattern;
    f.fillRect(0, 0, w, h);
    f.globalCompositeOperation = 'destination-in';
    f.drawImage(mask, 0, 0);
  }
  const edge = (dx, dy, css, blur = 0) => {
    // the part of the card that a moved copy of it does not cover
    const e = canvas(w, h),
      q = e.getContext('2d', CPU);
    q.drawImage(mask, 0, 0);
    q.globalCompositeOperation = 'destination-out';
    if (blur) q.filter = `blur(${blur}px)`;
    q.drawImage(mask, dx, dy);
    q.filter = 'none';
    q.globalCompositeOperation = 'source-in';
    q.fillStyle = css;
    q.fillRect(0, 0, w, h);
    f.globalCompositeOperation = 'source-atop';
    f.drawImage(e, 0, 0);
  };
  if (thick > 0.3) {
    const d = Math.max(1, 0.014 * u);
    edge(lx * d * 2.4, ly * d * 2.4, `rgba(20,8,30,${card.colour === PAL.white ? 0.16 : 0.2})`, d * 1.1);
    edge(-lx * d, -ly * d, 'rgba(255,250,235,.5)');
  }
  const img = canvas(w, h),
    g = img.getContext('2d', CPU);
  if (thick > 0.3) {
    // the side of the card, seen from the front
    const side = canvas(w, h),
      s = side.getContext('2d', CPU);
    for (let i = Math.ceil(thick); i > 0; i -= 1) s.drawImage(mask, -lx * i, -ly * i);
    s.globalCompositeOperation = 'source-in';
    s.fillStyle = shade(card.colour, 0.62);
    s.fillRect(0, 0, w, h);
    g.drawImage(side, 0, 0);
  }
  g.drawImage(face, 0, 0);
  const made = { img, mask, x: x0 - pad, y: y1 + pad, u };
  if (card.made.size > 14) card.made.delete(card.made.keys().next().value);
  card.made.set(key, made);
  return made;
}
/** The soft dark shape a card throws, at a quarter of the size. */
function softMask(card) {
  if (card.soft) return card.soft;
  const u = UNIT / 4,
    pad = 0.34,
    [x0, y0, x1, y1] = card.shape.box;
  const sharp = canvas((x1 - x0 + 2 * pad) * u, (y1 - y0 + 2 * pad) * u),
    g = sharp.getContext('2d', CPU);
  g.setTransform(u, 0, 0, u, (pad - x0) * u, (y1 + pad) * u);
  g.lineJoin = g.lineCap = 'round';
  g.fillStyle = g.strokeStyle = 'rgb(22,10,34)';
  paint(g, card.shape);
  const img = canvas(sharp.width, sharp.height),
    h = img.getContext('2d', CPU);
  h.filter = `blur(${0.055 * u}px)`;
  h.drawImage(sharp, 0, 0);
  return (card.soft = { img, sharp, x: x0 - pad, y: y1 + pad, u });
}

const times = (a, b) => [
  a[0] * b[0] + a[2] * b[1],
  a[1] * b[0] + a[3] * b[1],
  a[0] * b[2] + a[2] * b[3],
  a[1] * b[2] + a[3] * b[3],
  a[0] * b[4] + a[2] * b[5] + a[4],
  a[1] * b[4] + a[3] * b[5] + a[5],
];

class Node {
  constructor(parent, o, id = ++count) {
    this.kids = [];
    this.id = id;
    this.hidden = false;
    this.alpha = 1;
    this.x = this.y = this.z = this.r = 0;
    this.kx = this.ky = 1;
    this.set(o);
    parent.kids.push(this);
  }
  /** x, y, z in units, r in degrees, k size (kx, ky apart), alpha, hidden, cast: how far its shadow falls. */
  set(o = {}) {
    if (o.k != null) this.kx = this.ky = o.k;
    for (const k of ['x', 'y', 'z', 'r', 'kx', 'ky', 'alpha', 'hidden', 'cast', 'still'])
      if (o[k] != null) this[k] = o[k];
    return this;
  }
}

export function paper(layer, { jitter = 1 } = {}) {
  const cv = document.createElement('canvas');
  cv.width = 1080;
  cv.height = 1920;
  cv.style.cssText = 'position:absolute;left:0;top:0';
  layer.appendChild(cv);
  const g = cv.getContext('2d', CPU),
    root = { kids: [] },
    dim = canvas(270, 480),
    d = dim.getContext('2d', CPU),
    blurred = canvas(270, 480),
    e = blurred.getContext('2d', CPU);
  const camera = { x: 0, y: 0, k: 1, r: 0 };
  const filming = !!globalThis.FILMING; // the cards go to a real camera instead of this canvas, see ../film.mjs
  let own = 0; // when filming, numbers start again for each effect: the same effect then gives the same pictures
  const number = () => (filming ? ++own : ++count);

  /** Every visible card with its place on screen, far to near. */
  function flat(pose) {
    const out = [];
    let order = 0;
    const walk = (n, m, z, alpha, casts) => {
      if (n.hidden || n.alpha <= 0.003) return;
      const r = K.rng(n.id * 7919 + pose * 104729),
        j = n.still ? 0 : jitter * (n.card ? 0.35 : 1);
      const a = ((n.r + (r() - 0.5) * 0.5 * j) * Math.PI) / 180,
        c = Math.cos(a),
        s = Math.sin(a);
      const here = times(m, [
        c * n.kx,
        s * n.kx,
        -s * n.ky,
        c * n.ky,
        n.x + (r() - 0.5) * 0.016 * j,
        n.y + (r() - 0.5) * 0.016 * j,
      ]);
      z += n.z;
      alpha *= n.alpha;
      const cast = n.cast ? { by: n.cast, id: n.id } : casts;
      if (n.card) out.push({ card: n.card, m: here, z, alpha, cast, order: order++ });
      for (const k of n.kids) walk(k, here, z, alpha, cast);
    };
    const a = (camera.r * Math.PI) / 180,
      k = camera.k;
    const eye = [Math.cos(a) * k, Math.sin(a) * k, -Math.sin(a) * k, Math.cos(a) * k, 0, 0];
    for (const n of root.kids) walk(n, [1, 0, 0, 1, 0, 0], 0, 1, null);
    for (const q of out) {
      const near = filming ? 1 : FAR / (FAR - q.z); // nearer cards move more with the camera; a real one does that itself
      q.m = times(eye, times([near, 0, 0, near, -camera.x * near, -camera.y * near], q.m));
    }
    return out.sort((a, b) => a.z - b.z || a.order - b.order);
  }
  const place = (ctx, m, u, size, dx = 0, dy = 0) => {
    const s = (UNIT * size) / u;
    ctx.setTransform(
      m[0] * s,
      -m[1] * s,
      -m[2] * s,
      m[3] * s,
      (540 + UNIT * m[4] + dx) * size,
      (960 - UNIT * m[5] + dy) * size,
    );
  };

  const P = {
    canvas: cv,
    camera,
    /** a part whose pieces move together */
    group: (parent, o) => new Node(parent || root, o, number()),
    /** a card. lift: gap to the card below (its shadow); thick: 0 for print; wobble: how unsteady the scissors were */
    cut(parent, s, c, o = {}) {
      const n = new Node(parent || root, o, number());
      const wobble = o.wobble ?? 0.012;
      n.card = {
        id: n.id,
        shape: handCut(s, wobble, n.id),
        colour: colour(c),
        thick: o.thick ?? 0.028,
        lift: o.lift ?? (o.thick === 0 ? 0 : 1),
        grain: o.grain !== false,
        made: new Map(),
      };
      return n;
    },
    /** Move everything with pose(t) and draw. The engine calls an effect with `steps: 12` only 12 times a second. */
    draw(t, pose) {
      pose?.(t);
      const list = flat(Math.round(t * 12));
      if (filming) return void (layer.filmed = list);
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.globalAlpha = 1;
      g.clearRect(0, 0, 1080, 1920);
      const seen = new Set();
      for (const q of list) {
        if (q.cast && !seen.has(q.cast.id)) {
          // one shadow for the whole figure, thrown on what is behind it
          seen.add(q.cast.id);
          d.setTransform(1, 0, 0, 1, 0, 0);
          d.clearRect(0, 0, 270, 480);
          for (const p of list) {
            if (p.cast !== q.cast && p.cast?.id !== q.cast.id) continue;
            const f = softMask(p.card);
            place(d, p.m, f.u, 0.25);
            d.globalAlpha = p.alpha;
            d.drawImage(f.sharp, f.x * f.u, -f.y * f.u);
          }
          // blurred small, then drawn big: looks the same and is many times quicker
          const by = q.cast.by;
          e.clearRect(0, 0, 270, 480);
          e.filter = `blur(${(10 + 14 * by) / 4}px)`;
          e.drawImage(dim, 0, 0);
          e.filter = 'none';
          g.setTransform(1, 0, 0, 1, 0, 0);
          g.globalAlpha = 0.34;
          g.drawImage(blurred, 26 * by, 34 * by, 1080, 1920);
        }
        const size = Math.max(Math.hypot(q.m[0], q.m[1]), Math.hypot(q.m[2], q.m[3]));
        if (Math.abs(q.m[0] * q.m[3] - q.m[1] * q.m[2]) < 1e-5) continue;
        g.globalAlpha = q.alpha;
        const c = q.card;
        if (c.lift && c.thick) {
          const f = softMask(c);
          g.globalAlpha = q.alpha * 0.42;
          place(g, q.m, f.u, 1, 5 * c.lift, 8 * c.lift);
          g.drawImage(f.img, f.x * f.u, -f.y * f.u);
          g.globalAlpha = q.alpha;
        }
        // a card is drawn anew only when it gets clearly bigger or much smaller than the kept picture
        if (!c.u || c.u < UNIT * size * 0.94 || c.u > UNIT * size * 2.6)
          c.u = Math.min(400, UNIT * size * 1.12);
        const turn = ((Math.round(Math.atan2(q.m[1], q.m[0]) / (Math.PI / 4)) % 8) + 8) % 8;
        const b = bake(c, c.u, c.thick ? turn : 0);
        place(g, q.m, b.u, 1);
        g.drawImage(b.img, b.x * b.u, -b.y * b.u);
      }
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.globalAlpha = 1;
    },
  };
  return P;
}

// ---------- for the film look: cards as plain data ----------
/** Steps of a shape without the parts only the canvas needs. Letters become a mask with its place. */
const plainShape = (s) =>
  s.steps.map((q) => {
    const more = q.grow ? { grow: q.grow } : {};
    if (q.shape) return { how: q.how, shape: plainShape(q.shape), ...more };
    if (q.t == null) return { how: q.how, p: q.p, ...(q.line ? { line: q.line } : {}), ...more };
    const [x0, y0, x1, y1] = q.box,
      u = Math.min(420, 3000 / (x1 - x0)),
      m = canvas((x1 - x0) * u, (y1 - y0) * u),
      g = m.getContext('2d', CPU);
    g.setTransform(u, 0, 0, u, -x0 * u, y1 * u);
    g.fillStyle = g.strokeStyle = '#fff';
    g.lineJoin = g.lineCap = 'round';
    paint(g, { steps: [{ ...q, how: 'add', grow: 0 }] });
    return { how: q.how, mask: m.toDataURL().split(',')[1], u, x: x0, y: y1, ...more };
  });
export const plainCard = (card) => ({
  shape: plainShape(card.shape),
  colour: rgb(card.colour),
  thick: card.thick,
  lift: card.lift,
});

/** Real page text on top of drawn letters, see-through: fonts get loaded and the layout check can read it. */
export function ghost(layer, t, x, y, w, size, font = 'Anton,HFat') {
  return K.el(
    layer,
    `position:absolute;left:${540 + (x - w / 2) * UNIT}px;top:${960 - (y + size * 0.62) * UNIT}px;width:${w * UNIT}px;` +
      `height:${size * 1.24 * UNIT}px;overflow:visible;white-space:nowrap;color:transparent;font:400 ${size * UNIT}px/1.2 ${font}`,
    K.esc(t),
  );
}
