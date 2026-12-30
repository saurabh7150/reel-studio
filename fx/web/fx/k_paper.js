// The quick paper look: cut-card backgrounds, people, things, titles and transitions, 12 poses a second.
// Units: the frame is 9 wide and 16 tall, middle (0, 0), y up. See ../paper.js.
import { def as add } from '../engine.js';
import * as K from '../kit.js';
import * as S from '../paper.js';
import { act, person, WHO } from '../people.js';
import { prop, PROPS, rupee } from '../props.js';

const { clamp, E, lerp, list, pr } = K;
const { box, el, poly, round, rr, shade, smooth, stroke, U } = S;
const RED = '#E2412E',
  GOLD = '#F5B72E',
  TEAL = '#1F8A84',
  PURPLE = '#533D76';
const high = (y, auto) => (y === '' || y == null ? auto : 8 - 16 * +y); // option y (0 top, 1 bottom) to units
const cat = 'paper';
/** Everything in this file is made of cards, so the film look can build it for real (paperfilm/). */
const def = (id, meta, make) => add(id, { film: true, ...meta }, make);

/** How a card lands: bigger and turned, then down on the table. */
function land(n, t, at, { r = 0, k = 1, from = 1.5, turn = 14 } = {}) {
  const p = pr(t, at, at + 0.26, 'back');
  n.set({ hidden: t < at, k: k * lerp(from, 1, p), r: r + turn * (1 - p), z: 0.5 + (1 - p) * 1.2 });
}

// ---------- backgrounds ----------
const bg = (id, cue, desc, opts, build) =>
  def(
    'bg-paper-' + id,
    { cat: 'background', kind: 'backdrop', cue, desc, hold: true, steps: 12, opts },
    (c) => {
      const P = S.paper(c.behind, { jitter: 0.5 });
      const live = build(P, c) || (() => {});
      return (t, p) =>
        P.draw(t, (s) => {
          const push = +(c.o.push ?? 0.05);
          P.camera.k = 1.04 + push * (s / c.D);
          P.camera.x = 0.35 * Math.sin((s / c.D) * 2 - 1);
          live(s, p);
        });
    },
  );
const sheet = (P, c, z = -2) => P.cut(null, box(-7, -11, 7, 11), c, { z, wobble: 0, thick: 0, still: true });
/** Ground with a soft wavy edge; everything below y is filled. */
function hill(P, c, y, z, amp = 0.3, seed = 1, w = 14) {
  const top = Array.from({ length: 41 }, (_, i) => {
    const x = -w / 2 + (w * i) / 40;
    return [x, y + amp * Math.sin(x * 0.8 + seed) + amp * 0.5 * Math.sin(x * 1.9 + seed * 2)];
  });
  return P.cut(null, poly([...top, [w / 2, -12], [-w / 2, -12]]), c, { z, still: true });
}
const sunburst = (P, c, z, y, n = 16) => {
  const a = (Math.PI * 2) / n,
    R = 16;
  const ray = (i) => poly([[0, 0], [R * Math.cos(a * i), R * Math.sin(a * i)], [R * Math.cos(a * (i + 0.5)), R * Math.sin(a * (i + 0.5))]]); // prettier-ignore
  return P.cut(null, U(...Array.from({ length: n }, (_, i) => ray(i))), c, { y, z, wobble: 0, still: true });
};

bg('rays', 'hook, big claim', 'Folded paper rays turn slowly behind the scene', { color: PURPLE, push: '0.05' }, (P, c) => {
  sheet(P, c.o.color);
  const rays = sunburst(P, shade(c.o.color, 1.13), -1.7, 0.6),
    disc = P.cut(null, el(1.1), shade(c.o.color, 0.8), { y: 0.6, z: -1.6 });
  hill(P, shade(c.o.color, 0.62), -5.4, -1.2, 0.22, 2);
  hill(P, shade(c.o.color, 0.46), -6.7, -0.9, 0.25, 4);
  return (t) => {
    rays.set({ r: t * 5 });
    disc.set({ r: t * 5 });
  };
}); // prettier-ignore

function town(P, y, z, seed, colours, k = 1) {
  const r = K.rng(seed);
  for (let x = -5.6; x < 5.6; ) {
    const w = (1.3 + r() * 1.1) * k,
      h = (2.4 + r() * 3) * k,
      c = colours[Math.floor(r() * colours.length)];
    P.cut(null, box(x, y - 2, x + w, y + h), c, { z, still: true });
    const cols = Math.max(2, Math.round(w / (0.62 * k)));
    const rows = Math.floor(h / (0.8 * k));
    const win = [];
    for (let i = 0; i < cols; i++)
      for (let j = 0; j < rows; j++)
        if (r() > 0.2) win.push(rr(0.28 * k, 0.38 * k, 0.03, x + (w * (i + 0.5)) / cols, y + h - (0.55 + j * 0.8) * k));
    if (win.length) P.cut(null, U(...win), shade(c, 1.45), { z: z + 0.03, thick: 0, still: true, wobble: 0.003 });
    if (r() > 0.5) P.cut(null, box(x - 0.1, y + h - 0.05, x + w + 0.1, y + h + 0.2), shade(c, 0.75), { z: z + 0.05, still: true });
    x += w + 0.06 + r() * 0.2;
  }
} // prettier-ignore
bg('city', 'market, street, business', 'A paper street with houses, clouds and a road', { color: '#8CCBE6', color2: '#F4745B', push: '0.05' }, (P, c) => {
  sheet(P, c.o.color);
  const sun = prop(P, null, 'sun', { x: -2.6, y: 5.6, k: 0.85, z: -1.9 });
  const clouds = [prop(P, null, 'cloud', { x: 2.4, y: 6.1, k: 0.75, z: -1.8 }), prop(P, null, 'cloud', { x: -0.6, y: 4.4, k: 0.5, z: -1.8 })];
  town(P, -3.4, -1.6, 3, [shade(c.o.color, 0.82), shade(c.o.color, 0.72)], 1.25);
  town(P, -4.2, -1.3, 8, [c.o.color2, 'gold', 'teal', 'lilac', 'mint'], 1);
  P.cut(null, box(-7, -12, 7, -4.1), 'silver', { z: -1.0, still: true });
  P.cut(null, box(-7, -12, 7, -4.7), 'road', { z: -0.9, still: true });
  const dash = P.group(null, { z: -0.85, still: true });
  for (let i = -5; i < 6; i++) P.cut(dash, rr(0.9, 0.16, 0.04, i * 1.7, -6), 'cream', { thick: 0.01 });
  return (t) => { sun.live(t); clouds.forEach((q) => q.live(t)); };
}); // prettier-ignore

bg('hills', 'village, growth, calm', 'Green paper hills with trees under a big sun', { color: '#8CCBE6', color2: '#3F9B57', push: '0.05' }, (P, c) => {
  sheet(P, c.o.color);
  const sun = prop(P, null, 'sun', { x: 2.3, y: 5.2, k: 1.05, z: -1.9 });
  const cl = [prop(P, null, 'cloud', { x: -2.4, y: 5.9, k: 0.8, z: -1.8 }), prop(P, null, 'cloud', { x: 0.4, y: 3.6, k: 0.5, z: -1.8 })];
  hill(P, shade(c.o.color2, 1.35), -1.6, -1.6, 0.6, 1.2);
  hill(P, shade(c.o.color2, 1.15), -2.8, -1.4, 0.55, 3.6);
  [[-3.4, -1.6, 0.62], [3.2, -1.9, 0.75], [-1.9, -2.2, 0.45]].forEach(([x, y, k]) => prop(P, null, 'tree', { x, y: y + 1.5 * k - 0.4, k, z: -1.3, colour: shade(c.o.color2, 0.9) }));
  hill(P, c.o.color2, -4.4, -1.1, 0.35, 0.4);
  hill(P, shade(c.o.color2, 0.78), -6.4, -0.8, 0.25, 5);
  return (t) => { sun.live(t); cl.forEach((q) => q.live(t)); };
}); // prettier-ignore

bg('room', 'home, family, office', 'A paper room with a window, a picture and a plant', { color: '#F2C48D', color2: '#1F8A84', push: '0.05' }, (P, c) => {
  sheet(P, c.o.color);
  for (let i = 0; i < 9; i++) P.cut(null, rr(0.34, 14, 0.02, -4.8 + i * 1.2, 2), shade(c.o.color, 1.13), { z: -1.95, thick: 0, still: true });
  P.cut(null, rr(3.1, 3.7, 0.1, -1.9, 3.7), 'white', { z: -1.7, still: true });
  P.cut(null, rr(2.7, 3.3, 0.06, -1.9, 3.7), 'sky', { z: -1.65, thick: 0.01, still: true });
  const cloud = prop(P, null, 'cloud', { x: -1.9, y: 4.2, k: 0.42, z: -1.6 });
  P.cut(null, U(rr(2.7, 0.14, 0.02, -1.9, 3.7), rr(0.14, 3.3, 0.02, -1.9, 3.7)), 'white', { z: -1.5, still: true });
  for (const [x, q] of [[-3.7, 1], [-0.1, -1]]) P.cut(null, round([[x - 0.55, 5.8], [x + 0.55, 5.8], [x + 0.35 - q * 0.1, 1.4], [x - 0.35 - q * 0.1, 1.4]], 0.1), c.o.color2, { z: -1.4, still: true });
  P.cut(null, rr(5.4, 0.18, 0.08, -1.9, 5.95), 'brown', { z: -1.35, still: true });
  P.cut(null, rr(1.9, 2.3, 0.05, 2.6, 4.3), 'brown', { z: -1.7, r: 2 });
  P.cut(null, rr(1.6, 2, 0.03, 2.6, 4.3), 'cream', { z: -1.65, r: 2, thick: 0.01 });
  P.cut(null, S.move(U(el(0.42, 0.42, 0, 0.35), round([[-0.62, -0.62], [0.62, -0.62], [0.42, 0], [-0.42, 0]], 0.2)), { x: 2.6, y: 4.2 }), 'coral', { z: -1.6, r: 2, thick: 0.01 });
  P.cut(null, box(-7, -12, 7, -4.6), 'brown', { z: -1.2, still: true });
  P.cut(null, box(-7, -4.75, 7, -4.45), shade('brown', 1.35), { z: -1.1, still: true });
  P.cut(null, el(3.6, 0.95, 0, -6.6), c.o.color2, { z: -1.0, still: true });
  P.cut(null, el(3.1, 0.75, 0, -6.6), shade(c.o.color2, 1.3), { z: -0.95, thick: 0.01, still: true });
  prop(P, null, 'plant', { x: 3.7, y: -3.6, k: 0.95, z: -0.9 });
  return (t) => cloud.live(t);
}); // prettier-ignore

bg('stage', 'reveal, prize, announcement', 'A paper theatre: curtains open, lights and a round floor', { color: '#B72F22', color2: '#1F8A84', push: '0.04' }, (P, c) => {
  sheet(P, c.o.color2);
  const rays = sunburst(P, shade(c.o.color2, 1.18), -1.8, 0.5, 14);
  hill(P, shade(c.o.color2, 0.55), -4.6, -1.5, 0);
  P.cut(null, el(3.7, 0.95, 0, -5.4), shade('gold', 0.75), { z: -1.35, y: -0.28, still: true });
  P.cut(null, el(3.7, 0.95, 0, -5.4), 'gold', { z: -1.3, still: true });
  const half = [-1, 1].map((q) => {
    const g = P.group(null, { z: -1.1, still: true, cast: 1 });
    for (let i = 0; i < 5; i++) P.cut(g, round([[q * (i * 0.62 - 0.1), 8.6], [q * (i * 0.62 + 0.62), 8.6], [q * (i * 0.62 + 0.66), -9], [q * (i * 0.62 - 0.14), -9]], 0.1), i % 2 ? shade(c.o.color, 0.82) : c.o.color, { z: i * 0.01 });
    return g;
  });
  const top = P.group(null, { z: -0.8, cast: 1 });
  P.cut(top, U(box(-6, 7.1, 6, 10), ...Array.from({ length: 9 }, (_, i) => el(0.68, 0.72, -5 + i * 1.25, 7.1))), c.o.color);
  P.cut(top, U(...Array.from({ length: 9 }, (_, i) => S.minus(el(0.68, 0.72, -5 + i * 1.25, 7.1), el(0.56, 0.6, -5 + i * 1.25, 7.16), box(-7, 7.12, 7, 9)))), 'gold', { z: 0.02, thick: 0.01 });
  const lamps = Array.from({ length: 9 }, (_, i) => P.cut(null, el(0.17), 'cream', { x: -4.4 + i * 1.1, y: -7.2, z: -0.7 }));
  hill(P, shade(c.o.color, 0.5), -7.0, -0.75, 0);
  return (t) => {
    rays.set({ r: t * 4 });
    const open = pr(t, 0.05, 0.75, 'io');
    half.forEach((g, i) => g.set({ x: (i ? 1 : -1) * lerp(0, 3.35, open) }));
    lamps.forEach((l, i) => l.set({ alpha: (Math.floor(t * 4) + i) % 2 ? 1 : 0.55 }));
  };
}); // prettier-ignore

bg('night', 'story, worry, dream', 'Night sky with a moon, stars and sleeping houses', { color: '#2B2350', color2: '#533D76', push: '0.05' }, (P, c) => {
  sheet(P, c.o.color);
  [6.4, 4.9, 3.5].forEach((r, i) => P.cut(null, el(r, r, 1.7, 4.4, 60), shade(c.o.color, 1.1 + i * 0.09), { z: -1.95 + i * 0.05, still: true }));
  prop(P, null, 'moon', { x: 1.7, y: 4.4, k: 0.95, z: -1.7 });
  const r = K.rng(4);
  const stars = Array.from({ length: 12 }, () => prop(P, null, 'star', { x: -4 + r() * 8, y: 0.5 + r() * 6.8, k: 0.1 + r() * 0.12, z: -1.75 }));
  town(P, -3.8, -1.5, 5, [c.o.color2, shade(c.o.color2, 0.8), shade(c.o.color2, 1.15)], 0.95);
  hill(P, shade(c.o.color, 0.75), -4.7, -1.1, 0.25, 2);
  hill(P, shade(c.o.color, 0.55), -6.5, -0.8, 0.2, 5);
  return (t) => stars.forEach((s, i) => s.set({ alpha: 0.55 + 0.45 * Math.sin(t * 3 + i * 1.9) }));
}); // prettier-ignore

bg('desk', 'steps, how to, list', 'A craft table from above: cutting mat, scraps, pencil and scissors', { color: '#C99C66', color2: '#1F8A84', push: '0.04' }, (P, c) => {
  sheet(P, c.o.color);
  P.cut(null, rr(8.2, 13.6, 0.25), c.o.color2, { z: -1.8, r: -1.2 });
  const lines = [];
  for (let i = -4; i <= 4; i++) lines.push(rr(0.025, 13, 0.01, i * 0.95, 0));
  for (let i = -6; i <= 6; i++) lines.push(rr(7.6, 0.025, 0.01, 0, i * 0.95));
  P.cut(null, U(...lines), shade(c.o.color2, 1.35), { z: -1.78, r: -1.2, thick: 0, wobble: 0 });
  prop(P, null, 'scissors', { x: 3.3, y: -6.4, r: 118, k: 1.05, z: -1.3 });
  const pencil = P.group(null, { x: -3.75, y: 6.2, r: 64, z: -1.3, cast: 0.6 });
  P.cut(pencil, box(-1.5, -0.17, 1.2, 0.17), 'gold');
  P.cut(pencil, poly([[1.2, -0.17], [1.2, 0.17], [1.7, 0]]), 'cream', { z: 0.01 });
  P.cut(pencil, poly([[1.53, -0.06], [1.53, 0.06], [1.7, 0]]), 'dark', { z: 0.02, thick: 0 });
  P.cut(pencil, rr(0.34, 0.36, 0.05, -1.6, 0), 'pink', { z: 0.01 });
  const r = K.rng(9);
  for (let i = 0; i < 15; i++) {
    const side = r() < 0.5 ? -1 : 1;
    P.cut(null, i % 3 ? poly([[-0.2, -0.13], [0.22, -0.05], [0.02, 0.22]]) : rr(0.36, 0.13, 0.02), ['red', 'gold', 'pink', 'mint', 'cream'][i % 5], { x: side * (3.1 + r() * 1.3), y: -7 + r() * 14, r: r() * 180, z: -1.6 });
  }
}); // prettier-ignore

// ---------- words ----------
def(
  'paper-title',
  {
    cat,
    steps: 12,
    cue: 'big headline',
    desc: 'Cut-out letters with a sticker edge land word by word; a line with a *marked* word gets the second colour',
    opts: { text: 'BIG|IDEA!', color: '#FBF7EE', hl: GOLD, border: RED, y: '' },
  },
  (c) => {
    const P = S.paper(c.front);
    const raw = list(c.o.text).slice(0, 3),
      marked = raw.some((l) => l.includes('*'));
    const second = raw.map((l, i) => (marked ? l.includes('*') : i % 2 === 1));
    const lines = raw.map((l) => l.replace(/\*/g, ''));
    const top = high(c.o.y, 5.6);
    let y = top,
      n = 0;
    const parts = [];
    lines.forEach((line, i) => {
      let size = lines.length === 1 ? 2.1 : lines.length === 2 ? 1.85 : 1.5;
      const opt = { track: 1 };
      const wide = S.text(line, 1, opt).width;
      size = Math.min(size, 7.5 / wide);
      if (i) y -= size * 0.5 + 0.34;
      const all = S.text(line, size, opt).width;
      const gap = S.text('n', size, opt).width * 0.42;
      const words = line.split(/\s+/);
      const w = words.map((x) => S.text(x, size, opt).width);
      let x = -(w.reduce((a, b) => a + b, 0) + gap * (words.length - 1)) / 2;
      const fill = second[i] ? c.o.hl : c.o.color,
        edge = second[i] ? '#FBF7EE' : c.o.border;
      const row = P.group(null, { y, r: i % 2 ? 1.4 : -1.6, z: i * 0.12 });
      words.forEach((word, k) => {
        const g = P.group(row, { x: x + w[k] / 2, cast: 0.8 });
        const s = S.text(word, size, opt);
        P.cut(g, S.grow(s, 0.27), S.PAL.dark, { z: 0 });
        P.cut(g, S.grow(s, 0.17), edge, { z: 0.04 });
        P.cut(g, s, bright(edge, fill), { z: 0.09 });
        parts.push([g, n++, (k % 2 ? 1 : -1) * 1.1]);
        x += w[k] + gap;
      });
      S.ghost(c.front, line, 0, y, all, size);
      y -= size * 0.5;
    });
    const each = Math.min(0.17, 0.7 / parts.length);
    return (t) => P.draw(t, (s) => parts.forEach(([g, i, r]) => land(g, s, 0.02 + i * each, { r })));
  },
);
/** Letters must stand out from their edge: if both are light, the letters turn dark. */
const bright = (edge, fill) =>
  Math.abs(S.bright(edge) - S.bright(fill)) < 0.3 ? (S.bright(edge) > 0.5 ? S.PAL.dark : S.PAL.white) : fill;

/** Lines of text on a card, as big as fits. Returns the height used. */
function write(P, c, parent, at, words, { w, size, ink, y = 0, z = 0.05, thick = 0.014 }) {
  let s = size;
  const wide = S.text(words, 1, { track: 1 }).width;
  s = Math.min(s, w / wide);
  P.cut(parent, S.text(words, s, { track: 1, y }), ink, { z, thick, lift: 0.5 });
  S.ghost(c.front, words, at[0], at[1] + y, wide * s, s);
  return s;
}

def(
  'paper-number',
  {
    cat,
    steps: 12,
    cue: 'price, amount',
    desc: 'A big price tag swings in on a string while the number counts up',
    opts: { num: '₹500', text: 'per month', color: GOLD, y: '' },
  },
  (c) => {
    const P = S.paper(c.front),
      y = high(c.o.y, 3.4);
    const g = P.group(null, { x: 0, y: 9.2, z: 0.6, cast: 1 });
    const d = y - 9.2; // hangs from above the frame
    P.cut(g, stroke([[0, 0], [0.05, d * 0.5], [0, d + 2.05]], 0.06), 'red', { z: -0.05 }); // prettier-ignore
    P.cut(g, round([[-1.5, 2.1], [1.5, 2.1], [2.75, 1.0], [2.75, -2.1], [-2.75, -2.1], [-2.75, 1.0]], 0.28), c.o.color, { y: d }); // prettier-ignore
    const ink = S.inkOn(c.o.color),
      loud = S.bright(c.o.color) > 0.55 ? RED : S.PAL.white; // the final number
    P.cut(g, round([[-1.42, 1.94], [1.42, 1.94], [2.58, 0.92], [2.58, -1.94], [-2.58, -1.94], [-2.58, 0.92]], 0.22), shade(c.o.color, 1.22), { y: d, z: 0.03, thick: 0.01 }); // prettier-ignore
    P.cut(g, el(0.3), 'white', { y: d + 1.55, z: 0.05 });
    P.cut(g, el(0.15), 'dark', { y: d + 1.55, z: 0.07, thick: 0 });
    const size = Math.min(1.75, 4.7 / S.text(c.o.num, 1).width);
    const shown = new Map(); // one card for each value it passes on the way up
    const card = (v) => {
      if (!shown.has(v))
        shown.set(v, P.cut(g, S.text(v, size), v === c.o.num ? loud : ink, { y: d + 0.12, z: 0.08 }));
      return shown.get(v);
    };
    const t2 = P.group(g, { y: d - 1.35 });
    if (c.o.text) write(P, c, t2, [0, y - 1.35], c.o.text.toUpperCase(), { w: 4.5, size: 0.62, ink });
    S.ghost(c.front, c.o.num, 0, y + 0.12, S.text(c.o.num, size).width, size);
    return (t) =>
      P.draw(t, (s) => {
        const p = pr(s, 0.15, 0.85, 'io');
        const now = p >= 1 ? card(c.o.num) : card(K.count(c.o.num, Math.round(p * 8) / 8));
        for (const n of shown.values()) n.hidden = n !== now;
        g.set({
          y: 9.2 + 7 * (1 - pr(s, 0, 0.3)),
          r: 9 * Math.exp(-s * 1.5) * Math.cos(s * 5.5) + 0.8 * Math.sin(s * 1.8),
        });
        now.set({ k: s > 0.85 ? 1 + 0.16 * Math.exp(-(s - 0.85) * 9) : 1 });
      });
  },
);

def(
  'paper-list',
  {
    cat,
    steps: 12,
    cue: 'steps, points',
    desc: 'Coloured cards get pinned one under the other, each with a tick',
    opts: { title: '', items: 'First thing|Second thing|Third thing', y: '' },
  },
  (c) => {
    const P = S.paper(c.front),
      items = list(c.o.items).slice(0, 5),
      cols = [TEAL, GOLD, '#F4745B', PURPLE, '#2C62B4'];
    const step = Math.min(1.95, 7.6 / items.length);
    let y = high(c.o.y, c.o.title ? 5.9 : 5.0);
    const all = [];
    if (c.o.title) {
      const g = P.group(null, { y, cast: 0.8 });
      const s = Math.min(0.85, 6.4 / S.text(c.o.title.toUpperCase(), 1).width);
      P.cut(g, rr(S.text(c.o.title.toUpperCase(), s).width + 1, s + 0.62, 0.1), 'dark');
      write(P, c, g, [0, y], c.o.title.toUpperCase(), { w: 6.4, size: s, ink: 'cream' });
      all.push([g, -2]);
      y -= 1.9;
    }
    items.forEach((x, i) => {
      const at = y - i * step,
        h = step - 0.35,
        col = cols[i % 5];
      const g = P.group(null, { x: 0, y: at, cast: 0.8 });
      P.cut(g, rr(7.4, h, 0.14), col);
      const size = Math.min(h * 0.44, 5.2 / S.text(x, 1).width);
      const w = S.text(x, size).width;
      P.cut(g, S.text(x, size, { x: -1.95 + w / 2 }), S.inkOn(col), { z: 0.05, thick: 0.014, lift: 0.5 });
      S.ghost(c.front, x, -1.95 + w / 2, at, w, size);
      const badge = P.group(g, { x: -2.9, z: 0.05 });
      P.cut(badge, el(h * 0.33), 'white');
      const tick = P.cut(badge, stroke([[-0.24, 0], [-0.06, -0.2], [0.32, 0.26]].map((q) => q.map((v) => v * h * 0.85)), 0.14 * h), 'green', { z: 0.04 }); // prettier-ignore
      P.cut(g, el(0.11), 'red', { x: 3.35, y: h / 2 - 0.24, z: 0.09 });
      all.push([g, i, tick]);
    });
    const gap = Math.min(0.75, Math.max(0.25, (c.D - 0.9) / items.length));
    return (t) =>
      P.draw(t, (s) =>
        all.forEach(([g, i, tick]) => {
          const at = i < 0 ? 0 : 0.12 + i * gap;
          land(g, s, at, { r: i % 2 ? 0.8 : -0.9, turn: i % 2 ? -12 : 12 });
          if (tick) tick.set({ hidden: s < at + 0.3, k: 1 + 0.5 * Math.exp(-(s - at - 0.3) * 12) });
        }),
      );
  },
);

def(
  'paper-versus',
  {
    cat,
    steps: 12,
    cue: 'this or that',
    desc: 'Two paper cards fall side by side, one gets a cross and one a tick',
    opts: { left: 'Before::Slow and costly', right: 'After::Quick and simple', y: '' },
  },
  (c) => {
    const P = S.paper(c.front),
      y = high(c.o.y, 2.6);
    const cards = [c.o.left, c.o.right].map((x, i) => {
      const [head, line = ''] = String(x).split('::'),
        col = i ? TEAL : RED,
        cx = i ? 2.1 : -2.1;
      const g = P.group(null, { x: cx, y, cast: 1 });
      P.cut(g, rr(3.9, 6, 0.2), 'cream');
      P.cut(g, round([[-1.95, 1.5], [1.95, 1.5], [1.95, 3], [-1.95, 3]], 0.2), col, { z: 0.03 }); // prettier-ignore
      write(P, c, g, [cx, y], head.toUpperCase(), { w: 3.3, size: 0.85, ink: 'white', y: 2.25, z: 0.08 });
      const rows = wrap(line, 12).slice(0, 4);
      rows.forEach((r, k) =>
        write(P, c, g, [cx, y], r, { w: 3.3, size: 0.52, ink: 'dark', y: 0.75 - k * 0.78, z: 0.06 }),
      );
      const m = prop(P, g, i ? 'check' : 'cross', { y: -2.2, k: 0.62, z: 0.12 });
      return [g, m, i];
    });
    return (t) =>
      P.draw(t, (s) =>
        cards.forEach(([g, m, i]) => {
          land(g, s, 0.04 + i * Math.min(0.9, c.D * 0.28), { r: i ? 1.6 : -1.8, turn: i ? 22 : -22 });
          const at = 0.42 + i * Math.min(0.9, c.D * 0.28);
          m.set({ hidden: s < at, k: 0.62 * (1 + 1.2 * Math.exp(-Math.max(0, s - at) * 13)) });
        }),
      );
  },
);
const wrap = (s, n) => {
  const out = [''];
  for (const w of String(s).split(/\s+/)) {
    if ((out[out.length - 1] + ' ' + w).trim().length > n && out[out.length - 1]) out.push(w);
    else out[out.length - 1] = (out[out.length - 1] + ' ' + w).trim();
  }
  return out;
};

def(
  'paper-bubble',
  {
    cat,
    steps: 12,
    cue: 'they say',
    desc: 'A paper speech bubble pops up with a line of talk',
    opts: { text: 'Really?', side: 'left', color: '#FBF7EE', y: '' },
  },
  (c) => {
    const P = S.paper(c.front),
      q = c.o.side === 'right' ? 1 : -1,
      rows = list(c.o.text).flatMap((x) => wrap(x, 15)).slice(0, 8); // prettier-ignore
    const size = 0.72,
      widest = Math.max(...rows.map((r) => S.text(r, size).width));
    const k = Math.min(1, 6.2 / widest, 4 / rows.length),
      w = widest * k + 1.2,
      h = rows.length * 1.08 * k + 0.75;
    const y = high(c.o.y, 3.2),
      x = q * (4.2 - w / 2);
    const g = P.group(null, { x, y, cast: 0.9 });
    P.cut(g, U(rr(w, h, 0.42), poly([[q * 0.1 * w, -h / 2 + 0.1], [q * 0.3 * w, -h / 2 + 0.1], [q * 0.26 * w, -h / 2 - 0.85]])), c.o.color); // prettier-ignore
    rows.forEach((r, i) =>
      write(P, c, g, [x, y], r, {
        w: 6.2,
        size: size * k,
        ink: S.inkOn(c.o.color),
        y: ((rows.length - 1) / 2 - i) * 1.08 * k,
      }),
    );
    return (t) => P.draw(t, (s) => land(g, s, 0.02, { r: q * -1.5, from: 0.3, turn: q * 16 }));
  },
);

def(
  'paper-chart',
  {
    cat,
    steps: 12,
    cue: 'growth, comparison',
    desc: 'Paper bars grow to their values, each with its label and number',
    opts: { title: '', items: 'Jan::20|Feb::35|Mar::60', pick: '3', y: '' },
  },
  (c) => {
    const P = S.paper(c.front),
      items = list(c.o.items).slice(0, 6).map((x) => x.split('::')); // prettier-ignore
    const value = (x) => parseFloat(String(x[1] ?? 0).replace(/[^\d.-]/g, '')) || 0;
    const most = Math.max(...items.map(value), 1e-9),
      y0 = high(c.o.y, 2) - 3.2,
      H = 5.2;
    const step = 7 / items.length,
      w = Math.min(1.5, step * 0.68);
    const card = P.group(null, { cast: 1, y: y0 + 2.9 });
    P.cut(card, rr(8, 8.2, 0.2), 'cream', { z: -0.1 });
    if (c.o.title)
      write(P, c, card, [0, y0 + 2.9], c.o.title.toUpperCase(), { w: 6.8, size: 0.6, ink: 'dark', y: 3.45 });
    P.cut(null, rr(7.3, 0.09, 0.03, 0, y0), 'dark', { z: 0.02, thick: 0.01 });
    const cols = [TEAL, '#F4745B', PURPLE, '#2C62B4', '#8FD0B5', '#F2A0B0'];
    const bars = items.map((x, i) => {
      const h = Math.max(0.12, (H * value(x)) / most) * (c.o.title ? 0.92 : 1),
        cx = (i - (items.length - 1) / 2) * step;
      const col = i === +c.o.pick - 1 ? RED : cols[i % 6];
      const bar = P.group(null, { x: cx, y: y0, z: 0.06, still: true });
      P.cut(bar, box(-w / 2, 0, w / 2, h), col, { still: true });
      const lab = Math.min(0.42, (step * 0.92) / S.text(x[0], 1).width);
      P.cut(null, S.text(x[0], lab), 'dark', { x: cx, y: y0 - 0.5, z: 0.03, thick: 0 });
      S.ghost(c.front, x[0], cx, y0 - 0.5, step * 0.9, lab);
      const num = P.group(null, { x: cx, y: y0 + h + 0.42, z: 0.1 });
      const s = Math.min(0.52, (step * 0.95) / S.text(x[1] ?? '', 1).width);
      P.cut(num, S.text(x[1] ?? '', s), col === RED ? RED : 'dark', { thick: 0.014, lift: 0.5 });
      S.ghost(c.front, x[1] ?? '', cx, y0 + h + 0.42, step * 0.9, s);
      return { bar, num, i };
    });
    return (t) =>
      P.draw(t, (s) => {
        for (const { bar, num, i } of bars) {
          const p = pr(s, 0.12 + i * 0.16, 0.62 + i * 0.16, 'back');
          bar.set({ ky: Math.max(0.01, p) });
          num.set({ hidden: s < 0.55 + i * 0.16, k: 1 + 0.5 * Math.exp(-(s - 0.55 - i * 0.16) * 12) });
        }
      });
  },
);

// ---------- people and things ----------
def(
  'paper-people',
  {
    cat,
    steps: 12,
    cue: 'who it is about',
    desc: 'One to four jointed paper people who move, blink and talk with the voice',
    opts: { cast: 'man::talk::happy', x: '', y: '', size: '1' },
  },
  (c) => {
    const P = S.paper(c.front);
    const who = list(c.o.cast).slice(0, 4).map((x) => x.split('::').map((q) => q.trim())); // prettier-ignore
    const n = who.length,
      k = (n === 1 ? 1.28 : n === 2 ? 1.12 : n === 3 ? 0.88 : 0.74) * +c.o.size;
    const middle = c.o.x === '' ? 0 : (+c.o.x - 0.5) * 9,
      gap = n === 2 ? 4.1 : n === 3 ? 2.95 : 2.2;
    const feet = c.o.y === '' ? -7.5 : high(c.o.y);
    const all = who.map(([name, pose, mood, says], i) => {
      if (!WHO[name])
        throw Error(`no paper person called "${name}"; there are: ${Object.keys(WHO).join(', ')}`);
      const me = person(P, null, name);
      return { me, pose, mood, says, i, x: middle + (i - (n - 1) / 2) * gap };
    });
    const saying = (t) => c.words.some((w) => t >= w.s - 0.03 && t < w.e + 0.02);
    return (t) =>
      P.draw(t, (s) => {
        for (const { me, pose = 'stand', mood = 'smile', says, i, x } of all) {
          const p = pr(s, i * 0.12, 0.34 + i * 0.12, 'back');
          me.g.set({ x, y: feet - 7 * (1 - p), k: k / (1 + 0.42 * ((me.look.head || 1) - 1)), z: 0.1 * i, r: 8 * (1 - p) * (i % 2 ? 1 : -1) });
          // the one who speaks is the first, or whoever has "voice" as a fourth word
          const speaks = says === 'voice' || (pose === 'talk' && !who.some((w) => w[3] === 'voice'));
          const look = n > 1 && !speaks ? [i < (n - 1) / 2 ? 0.8 : -0.8, 0.1] : [0, 0];
          act(me, s, { pose, mood, look, talking: speaks && saying(s), seed: i });
        }
      });
  },
);

/** Places for 1 to 6 things: [x, y, size]. */
const SPOTS = {
  1: [[0, 0, 1.75]],
  2: [[-2.05, 0.1, 1.12], [2.05, -0.1, 1.12]],
  3: [[-2.2, 1.35, 1], [2.2, 1.35, 1], [0, -1.75, 1.05]],
  4: [[-2.05, 1.7, 0.95], [2.05, 1.7, 0.95], [-2.05, -1.8, 0.95], [2.05, -1.8, 0.95]],
  5: [[-2.8, 1.9, 0.78], [0, 2.1, 0.78], [2.8, 1.9, 0.78], [-1.5, -1.4, 0.85], [1.5, -1.4, 0.85]],
  6: [[-2.8, 1.9, 0.78], [0, 2.1, 0.78], [2.8, 1.9, 0.78], [-2.8, -1.4, 0.78], [0, -1.2, 0.78], [2.8, -1.4, 0.78]],
}; // prettier-ignore
def(
  'paper-things',
  {
    cat,
    steps: 12,
    cue: 'show the object',
    desc: 'One to six things cut from paper drop in: car, house, phone, coin, lock, bulb and 34 more, each with a label if you like',
    opts: { items: 'house::Home|car::Car', colors: '', y: '', size: '1' },
  },
  (c) => {
    const P = S.paper(c.front),
      items = list(c.o.items).slice(0, 6).map((x) => x.split('::').map((q) => q.trim())), // prettier-ignore
      cols = list(c.o.colors),
      y0 = high(c.o.y, 2.2),
      big = +c.o.size;
    const all = items.map(([name, label], i) => {
      const [x, y, k] = SPOTS[items.length][i];
      const g = P.group(null, { x: x * Math.min(1, big + 0.1), y: y0 + y * big });
      const wide = name === 'car' ? 0.62 : name === 'bike' ? 0.85 : 1;
      const it = prop(P, g, name, {
        k: k * big * (items.length === 1 && wide < 1 ? wide * 1.35 : wide),
        colour: cols[i],
      });
      if (label) {
        const ly = -1.5 * k * big - 0.55,
          size = Math.min(
            items.length === 1 ? 0.72 : 0.48,
            (items.length > 3 ? 2.4 : items.length > 1 ? 3.5 : 7) / S.text(label, 1).width,
          );
        const w = S.text(label, size).width;
        const tag = P.group(g, { y: ly, z: 0.3, r: i % 2 ? 1.5 : -1.5 });
        P.cut(tag, rr(w + size * 0.9, size * 1.75, 0.07), 'cream');
        write(P, c, tag, [x, y0 + y * big + ly], label, { w: 9, size, ink: 'dark' });
      }
      return { g, it, i };
    });
    const gap = Math.min(0.55, Math.max(0.12, (c.D - 0.7) / items.length));
    return (t) =>
      P.draw(t, (s) =>
        all.forEach(({ g, it, i }) => {
          land(g, s, 0.03 + i * gap, { from: 0.2, turn: i % 2 ? 26 : -26 });
          it.live?.(Math.max(0, s - i * gap));
          it.roll?.(s * 0.9);
        }),
      );
  },
);

def(
  'paper-drive',
  {
    cat,
    steps: 12,
    cue: 'on the way',
    desc: 'A paper car or scooter drives across with its wheels turning, and stops in the middle if you want',
    opts: { item: 'car', color: RED, stop: 'yes', y: '', size: '1' },
  },
  (c) => {
    const P = S.paper(c.front),
      k = 1.12 * +c.o.size,
      y = high(c.o.y, -5.9) + 1.5 * k;
    const it = prop(P, null, c.o.item === 'bike' ? 'bike' : 'car', { k, y, colour: c.o.color });
    const puffs = Array.from({ length: 5 }, () =>
      P.cut(null, el(0.4, 0.34), 'white', { alpha: 0.85, z: -0.2 }),
    );
    return (t) =>
      P.draw(t, (s) => {
        const p = c.o.stop === 'no' ? s / c.D : pr(s, 0, Math.min(1, c.D * 0.5), 'out');
        const x = c.o.stop === 'no' ? lerp(-9, 9, p) : lerp(-9, 0, p);
        const moving = c.o.stop === 'no' || p < 0.97;
        it.set({ x, y: y + (moving ? 0.05 * Math.sin(s * 30) : 0), r: moving ? 0.8 * Math.sin(s * 14) : 0 });
        it.roll(x / k);
        puffs.forEach((q, i) => {
          const a = (s * 1.6 + i / 5) % 1;
          q.set({
            hidden: !moving,
            x: x - 3 * k - a * 1.6,
            y: y - 1.15 * k + a * 0.8,
            k: 0.5 + a,
            alpha: 0.85 * (1 - a),
          });
        });
      });
  },
);

def(
  'paper-rain',
  {
    cat,
    steps: 12,
    cue: 'money, celebration',
    desc: 'Paper things rain through the picture: coins, notes, hearts, stars or confetti',
    opts: { item: 'coin', count: '16' },
  },
  (c) => {
    const P = S.paper(c.front),
      r = K.rng(12);
    const n = +c.o.count;
    const all = Array.from({ length: n }, (_, i) => {
      const k = 0.26 + r() * 0.34,
        x = -4.3 + r() * 8.6,
        sway = 0.3 + r() * 0.5,
        speed = 5 + k * 9 + r() * 2,
        at = r() * 17;
      const node =
        c.o.item === 'confetti'
          ? P.cut(
              null,
              i % 2 ? rr(0.5, 0.2, 0.03) : el(0.16),
              ['red', 'gold', 'teal', 'pink', 'blue'][i % 5],
              { z: k * 2 },
            )
          : prop(P, null, c.o.item, { k, z: k * 2 });
      return { node, x, k, sway, speed, at, spin: (r() - 0.5) * 150, a: r() * 360 };
    });
    return (t) =>
      P.draw(t, (s) =>
        all.forEach((q) => {
          const y = 9.2 - ((s * q.speed + q.at) % 18.4);
          q.node.live?.(s + q.at);
          // before the first drop reaches a place, nothing is there yet
          q.node.set({
            x: q.x + q.sway * Math.sin(s * 2 + q.at),
            y,
            r: q.a + s * q.spin,
            hidden: s * q.speed + q.at < 9.2 - y + 0.01 && y < 9.2 - s * q.speed - 0.5,
          });
        }),
      );
  },
);

// ---------- transitions: they cover the whole frame in the middle, so put the cut there ----------
const across = (id, desc, build) =>
  def(
    'paper-' + id,
    {
      cat: 'transition',
      kind: 'transition',
      cue: 'next scene',
      desc,
      hold: true,
      steps: 30,
      opts: { color: GOLD },
    },
    (c) => {
      const P = S.paper(c.front, { jitter: 0.3 });
      const move = build(P, c);
      c.front.style.zIndex = 900; // over everything else
      return (t, p) => P.draw(t, () => move(clamp(t / c.D), t));
    },
  );
/** A sheet with a hand-torn side: white core under the colour. side 1 tears to the right. */
function tornSheet(P, parent, colour, x0, x1, side, seed, z) {
  const e = S.tornEdge(-10, 10, 0, seed, 0.3).map(([a, b]) => [side > 0 ? x1 + b : x0 + b, a]);
  const outer = side > 0 ? x0 : x1;
  const shapeOf = (d) => poly([[outer, -10], ...e.map(([x, y]) => [x + side * d + 0.05 * Math.sin(y * 9), y]), [outer, 10]]); // prettier-ignore
  P.cut(parent, shapeOf(0.22), 'white', { z, wobble: 0 });
  P.cut(parent, shapeOf(0), colour, { z: z + 0.03, wobble: 0, thick: 0.01 });
}
across('rip', 'A sheet of paper slides over the picture and is ripped open down the middle, white core showing', (P, c) => {
  const half = [1, -1].map((q) => P.group(null, { cast: 1.4, still: true }));
  tornSheet(P, half[0], c.o.color, -7, 0.05, 1, 3, 0.4);
  tornSheet(P, half[1], c.o.color, -0.05, 7, -1, 3, 0.3);
  return (p) => {
    const cover = E.out(clamp(p / 0.42)),
      open = E.in(clamp((p - 0.54) / 0.46));
    half.forEach((g, i) => {
      const q = i ? 1 : -1;
      g.set({ x: q * open * 9.4, y: lerp(18, 0, cover) - open * 1.2, r: q * -open * 11 });
    });
  };
}); // prettier-ignore
across('sheets', 'Three coloured sheets sweep across one after the other', (P, c) => {
  const cols = [shade(c.o.color, 0.72), c.o.color, shade(c.o.color, 1.3)];
  const g = cols.map((col, i) => {
    const s = P.group(null, { z: 0.3 + i * 0.1, cast: 1.2, still: true });
    P.cut(s, round([[-7, -10.5], [7, -10.5], [7, 10.5], [-7, 10.5]], 0.3), col); // prettier-ignore
    return s;
  });
  return (p) =>
    g.forEach((s, i) => {
      const a = E.io(clamp((p - i * 0.07) / 0.45)),
        b = E.io(clamp((p - 0.52 - (2 - i) * 0.07) / 0.34));
      s.set({ x: lerp(15.5, 0, a) - 15.5 * b, r: lerp(7, 0, a) - 6 * b });
    });
}); // prettier-ignore
across('strips', 'Paper strips close like a blind and open again', (P, c) => {
  const n = 7,
    h = 17 / n;
  const g = Array.from({ length: n }, (_, i) =>
    P.cut(null, rr(12, h + 0.32, 0.05), i % 2 ? c.o.color : shade(c.o.color, 0.82), { y: 8.5 - h * (i + 0.5), z: 0.3 + (i % 2) * 0.08, still: true }),
  ); // prettier-ignore
  return (p) =>
    g.forEach((s, i) => {
      const q = i % 2 ? 1 : -1,
        a = E.out(clamp((p - i * 0.018) / 0.36)),
        b = E.in(clamp((p - 0.56 - i * 0.018) / 0.33));
      s.set({ x: q * 12.4 * (1 - a) - q * 12.4 * b });
    });
}); // prettier-ignore
across('scissors', 'A sheet covers the picture, scissors cut it from corner to corner and the halves fall away', (P, c) => {
  const slope = (x) => x * 0.67; // the line of the cut
  const half = [1, -1].map((q) => {
    const g = P.group(null, { cast: 1.3, still: true });
    P.cut(g, poly([[-8, slope(-8)], [8, slope(8)], [8, q * 17], [-8, q * 17]]), 'white', { z: 0.3, wobble: 0 });
    P.cut(g, poly([[-8, slope(-8) + q * 0.09], [8, slope(8) + q * 0.09], [8, q * 17], [-8, q * 17]]), q > 0 ? c.o.color : shade(c.o.color, 0.88), { z: 0.33, wobble: 0, thick: 0.01 });
    return g;
  });
  const whole = P.cut(null, box(-8, -17, 8, 17), c.o.color, { z: 0.45, wobble: 0, still: true });
  const tool = prop(P, null, 'scissors', { k: 1.5, z: 0.7, r: 34 });
  return (p) => {
    const cover = E.out(clamp(p / 0.36)),
      snip = clamp((p - 0.38) / 0.24),
      open = E.in(clamp((p - 0.56) / 0.44));
    half.forEach((g, i) => {
      const q = i ? -1 : 1;
      g.set({ x: lerp(-11, 0, cover) - q * open * 4, y: q * open * 17, r: q * open * 14 });
    });
    whole.set({ x: lerp(-13, 0, cover), hidden: snip > 0.4 });
    const x = lerp(-6.5, 8.5, snip);
    tool.live(snip * 0.9);
    tool.set({ x, y: slope(x), hidden: snip <= 0 || snip >= 1 });
  };
}); // prettier-ignore
across('peel', 'A sheet slides in and is peeled off towards the corner like a page', (P, c) => {
  const g = P.group(null, { cast: 1.4, still: true });
  P.cut(g, rr(13, 20, 0.2), 'white', { z: 0.3, x: 0.14, y: -0.14 });
  P.cut(g, rr(13, 20, 0.2), c.o.color, { z: 0.34, thick: 0.01 });
  return (p) => {
    const a = E.out(clamp(p / 0.42)),
      b = E.in(clamp((p - 0.54) / 0.46));
    g.set({ x: lerp(14, 0, a) - 13 * b, y: lerp(-6, 0, a) + 15 * b, r: lerp(-9, 0, a) + 24 * b });
  };
}); // prettier-ignore
across('crumple', 'A sheet covers the picture, is crushed into a ball and thrown out', (P, c) => {
  const flat = P.cut(null, rr(12, 19, 0.2), c.o.color, { z: 0.3, still: true, cast: 1.2 }),
    r = K.rng(5),
    lump = (n, a) => poly(Array.from({ length: n }, (_, i) => { const w = (i / n) * Math.PI * 2, q = a * (0.8 + 0.3 * r()); return [q * Math.cos(w), q * 1.15 * Math.sin(w)]; }));
  const ball = P.group(null, { z: 0.4, cast: 1.4 });
  P.cut(ball, lump(17, 4.4), c.o.color);
  for (let i = 0; i < 16; i++) P.cut(ball, poly([0, 1, 2].map(() => [(r() - 0.5) * 6, (r() - 0.5) * 6.6])), shade(c.o.color, 0.72 + r() * 0.55), { z: 0.02 + i * 0.002, thick: 0, wobble: 0 });
  return (p) => {
    const a = E.out(clamp(p / 0.4)),
      b = clamp((p - 0.54) / 0.46);
    flat.set({ y: lerp(19, 0, a), hidden: b > 0 });
    ball.set({ hidden: b <= 0, k: lerp(2.6, 0.45, E.out(b)), x: 9 * b ** 3, y: 11 * b ** 3, r: -140 * b });
  };
}); // prettier-ignore
across('iris', 'Rings of torn paper close over the picture and open again', (P, c) => {
  const ring = (inner, seed) => {
    const e = S.tornEdge(0, 6.4, 0, seed, 0.35),
      hole = poly(e.slice(0, -2).map(([a, d]) => [(inner + d) * Math.cos(a), (inner + d) * Math.sin(a)]));
    return S.minus(el(26, 26, 0, 0, 60), hole);
  };
  const g = [[shade(c.o.color, 0.72), 3], [c.o.color, 7], ['white', 11]].map(([col, seed], i) => P.cut(null, ring(3, seed), col, { z: 0.5 - i * 0.12, wobble: 0, still: true }));
  const lid = P.cut(null, box(-7, -11, 7, 11), c.o.color, { z: 0.6, still: true });
  return (p) => {
    const q = p < 0.5 ? 1 - E.io(clamp(p / 0.42)) : E.io(clamp((p - 0.58) / 0.42));
    g.forEach((n, i) => n.set({ k: 0.42 + q * (3 - i * 0.45), hidden: q > 0.995 }));
    lid.set({ hidden: q > 0.03 }); // smaller rings would no longer reach the edge of the frame
  };
}); // prettier-ignore
