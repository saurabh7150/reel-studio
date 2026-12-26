// Things made of cut paper. prop(P, parent, name, colour) returns a group about 3 units big with its middle at
// (0, 0); things that stand (car, house, tree) have their feet at y = -1.5. Some move by themselves: g.live(t).
import * as K from './kit.js';
import {
  both,
  box,
  el,
  grow,
  minus,
  move,
  poly,
  rr,
  round,
  shade,
  smooth,
  stroke,
  text,
  U,
} from './paper.js';

const FLAT = { thick: 0, wobble: 0.003 },
  THIN = { thick: 0.014, lift: 0.6, wobble: 0.004 };
const star = (r, inner = 0.45, n = 5) =>
  Array.from({ length: n * 2 }, (_, i) => {
    const a = Math.PI / 2 + (i * Math.PI) / n,
      q = i % 2 ? r * inner : r;
    return [q * Math.cos(a), q * Math.sin(a)];
  });
const heart = (k = 1) => smooth([[0, -1.3], [-0.75, -0.55], [-1.3, 0.25], [-1.1, 0.95], [-0.5, 1.1], [0, 0.62], [0.5, 1.1], [1.1, 0.95], [1.3, 0.25], [0.75, -0.55]].map(([x, y]) => [x * k, y * k])); // prettier-ignore
export const rupee = (s) =>
  U(
    stroke([[-0.34 * s, 0.5 * s], [0.34 * s, 0.5 * s]], 0.12 * s),
    stroke([[-0.34 * s, 0.22 * s], [0.34 * s, 0.22 * s]], 0.12 * s),
    stroke([[-0.3 * s, 0.5 * s], [-0.02 * s, 0.5 * s], [0.14 * s, 0.4 * s], [0.18 * s, 0.24 * s], [0.12 * s, 0.06 * s], [-0.04 * s, -0.04 * s], [-0.28 * s, -0.04 * s], [0.2 * s, -0.56 * s]], 0.12 * s),
  ); // prettier-ignore
const tick = (s) => stroke([[-0.5 * s, 0], [-0.12 * s, -0.4 * s], [0.6 * s, 0.5 * s]], 0.26 * s); // prettier-ignore

const MAKE = {
  car(P, g, c = 'red') {
    const b = P.group(g, { y: -1.5, k: 0.92 });
    const arch = U(el(0.8, 0.8, -1.8, 0.62), el(0.8, 0.8, 1.85, 0.62));
    const body = round([[-2.95, 0.5], [-3.02, 1.3], [-2.9, 1.8], [-2.6, 2.62], [-2.25, 2.95], [-0.1, 3], [0.42, 2.8], [1.2, 1.92], [2.45, 1.7], [2.95, 1.38], [3.08, 0.95], [3, 0.5]], 0.2);
    const w = [
      round([[-2.5, 1.92], [-2.28, 2.62], [-1.55, 2.68], [-1.55, 1.92]], 0.08),
      round([[-1.4, 1.92], [-1.4, 2.68], [-0.32, 2.7], [-0.32, 1.92]], 0.08),
      round([[-0.17, 1.92], [-0.17, 2.7], [0.18, 2.58], [0.82, 1.92]], 0.08),
    ];
    P.cut(b, move(body, { k: 0.97, y: 0.05 }), 'dark', { z: -0.26 });
    P.cut(b, minus(body, arch, ...w), c, { z: 0 });
    const d = shade(c, 0.74);
    P.cut(b, minus(round([[-2.98, 0.5], [-3, 0.86], [3.05, 0.86], [3, 0.5]], 0.05), arch), d, { z: 0.06, ...THIN });
    P.cut(b, poly([[-2.05, 1.95], [-1.85, 1.95], [-1.62, 2.55], [-1.82, 2.55]]), 'white', { z: -0.05, alpha: 0.7, ...FLAT });
    for (const l of [[[-1.47, 1.78], [-1.47, 0.92]], [[-0.24, 1.78], [-0.24, 0.92]], [[0.95, 1.72], [0.88, 0.92]]]) P.cut(b, stroke(l, 0.035), d, { z: 0.02, ...FLAT });
    for (const x of [-1.15, 0.06]) P.cut(b, rr(0.32, 0.09, 0.04, x, 1.56), 'cream', { z: 0.05, ...THIN });
    P.cut(b, round([[2.42, 1.62], [2.86, 1.38], [2.96, 1.16], [2.5, 1.26]], 0.05), 'cream', { z: 0.07, ...THIN });
    P.cut(b, round([[-2.98, 1.32], [-2.86, 1.72], [-2.68, 1.66], [-2.74, 1.28]], 0.04), 'orange', { z: 0.07, ...THIN });
    P.cut(b, round([[0.86, 1.86], [0.9, 2.1], [1.12, 2.08], [1.14, 1.86]], 0.05), d, { z: 0.09 });
    P.cut(b, rr(2.3, 0.1, 0.05, -1.2, 3.03), 'dark', { z: 0.04, ...THIN });
    const wheels = [-1.8, 1.85].map((x) => {
      const q = P.group(b, { x, y: 0.62, z: 0.1, still: true });
      P.cut(q, el(0.62), 'black');
      P.cut(q, el(0.4), 'silver', { z: 0.02 });
      for (let a = 0; a < 5; a++) P.cut(q, move(el(0.075, 0.11, 0, 0.24), { r: 72 * a }), 'dark', { z: 0.03, ...FLAT });
      P.cut(q, el(0.1), 'gold', { z: 0.04, ...THIN });
      return q;
    });
    g.roll = (dist) => wheels.forEach((q) => q.set({ r: ((-dist / 0.57) * 180) / Math.PI }));
  },
  bike(P, g, c = 'blue') {
    const b = P.group(g, { y: -1.5 });
    const wheels = [-1.55, 1.55].map((x) => {
      const q = P.group(b, { x, y: 0.72, still: true });
      P.cut(q, minus(el(0.72), el(0.5)), 'black');
      P.cut(q, U(...[0, 60, 120].map((r) => move(stroke([[-0.55, 0], [0.55, 0]], 0.05), { r }))), 'silver', { z: -0.02, ...THIN });
      P.cut(q, el(0.13), 'grey', { z: 0.03, ...THIN });
      return q;
    });
    P.cut(b, round([[-1.7, 0.85], [-1.2, 1.55], [-0.2, 1.5], [0.15, 0.8], [0.9, 0.85], [1.0, 2.3], [1.32, 2.3], [1.45, 0.75], [1.1, 0.6], [-1.5, 0.6]], 0.12), c, { z: 0.06 });
    P.cut(b, round([[-1.75, 1.6], [0.05, 1.6], [-0.05, 1.86], [-1.7, 1.92]], 0.12), 'dark', { z: 0.1 });
    P.cut(b, stroke([[1.16, 2.2], [0.98, 2.72], [0.6, 2.78]], 0.13), 'dark', { z: 0.08 });
    P.cut(b, el(0.2, 0.24, 1.36, 2.28), 'cream', { z: 0.12, ...THIN });
    g.roll = (dist) => wheels.forEach((q) => q.set({ r: ((-dist / 0.72) * 180) / Math.PI }));
  },
  house(P, g, c = 'coral') {
    const b = P.group(g, { y: -1.5 });
    P.cut(b, box(-1.35, 0, 1.35, 2.1), c);
    P.cut(b, round([[-1.75, 1.95], [1.75, 1.95], [0, 3.4]], 0.08), 'purple', { z: 0.08 });
    P.cut(b, box(0.7, 2.5, 1.05, 3.3), 'brown', { z: 0.02 });
    P.cut(b, rr(0.72, 1.2, 0.08, 0, 0.6), 'brown', { z: 0.05 });
    P.cut(b, el(0.05, 0.05, 0.22, 0.6), 'gold', { z: 0.07, ...THIN });
    for (const x of [-0.88, 0.88]) {
      P.cut(b, rr(0.6, 0.62, 0.04, x, 1.25), 'cream', { z: 0.05 });
      P.cut(b, U(box(x - 0.02, 0.95, x + 0.02, 1.55), box(x - 0.29, 1.23, x + 0.29, 1.27)), 'brown', { z: 0.06, ...FLAT });
    }
    P.cut(b, el(0.27, 0.27, 0, 2.55), 'cream', { z: 0.1, ...THIN });
  },
  shop(P, g, c = 'red') {
    const b = P.group(g, { y: -1.5 });
    P.cut(b, box(-1.7, 0, 1.7, 2.7), 'cream');
    P.cut(b, rr(1.5, 1.25, 0.05, -0.65, 0.95), 'sky', { z: 0.03 });
    P.cut(b, rr(0.8, 1.6, 0.05, 0.95, 0.8), 'teal', { z: 0.03 });
    P.cut(b, rr(3.6, 0.75, 0.08, 0, 2.95), c, { z: 0.06 });
    for (let i = 0; i < 6; i++) P.cut(b, U(box(-1.86 + i * 0.62, 1.95, -1.24 + i * 0.62, 2.5), el(0.31, 0.24, -1.55 + i * 0.62, 1.95)), i % 2 ? 'white' : c, { z: 0.12 + i * 0.002 });
  },
  tree(P, g, c = 'green') {
    const b = P.group(g, { y: -1.5 });
    P.cut(b, poly([[-0.16, 0], [0.16, 0], [0.1, 1.7], [-0.1, 1.7]]), 'brown');
    P.cut(b, smooth([[-1, 1.3], [-1.1, 2.3], [-0.4, 3.1], [0.45, 3.05], [1.1, 2.3], [0.95, 1.3], [0, 1.05]]), c, { z: 0.08 });
    P.cut(b, smooth([[-0.55, 1.8], [-0.5, 2.5], [0.05, 2.75], [0.45, 2.3], [0.2, 1.75]]), shade(c, 1.22), { z: 0.13 });
  },
  sun(P, g, c = 'gold') {
    const rays = P.group(g);
    P.cut(rays, U(...Array.from({ length: 12 }, (_, i) => move(poly([[-0.24, 0.95], [0.24, 0.95], [0, 1.65]]), { r: i * 30 }))), 'orange');
    P.cut(g, el(1), c, { z: 0.06 });
    P.cut(g, el(0.78), shade(c, 1.25), { z: 0.09, ...THIN });
    g.live = (t) => rays.set({ r: t * 9 });
  },
  moon(P, g, c = 'cream') {
    P.cut(g, el(1.3), c);
    for (const [x, y, r] of [[-0.4, 0.45, 0.26], [0.5, -0.2, 0.34], [-0.3, -0.6, 0.18]]) P.cut(g, el(r, r, x, y), shade(c, 0.9), { z: 0.02, ...FLAT });
  },
  cloud(P, g, c = 'white') {
    P.cut(g, U(el(0.7, 0.7, -0.85, -0.05), el(0.95, 0.95, 0, 0.25), el(0.65, 0.65, 0.95, 0), rr(2.9, 0.75, 0.36, 0, -0.38)), c);
    g.live = (t) => g.set({ x: g.home[0] + 0.25 * Math.sin(t * 0.7) });
  },
  coin(P, g, c = 'gold') {
    P.cut(g, el(1.3), c);
    P.cut(g, el(1.05), shade(c, 1.3), { z: 0.04, ...THIN });
    P.cut(g, rupee(1.15), shade(c, 0.66), { z: 0.07, ...THIN });
    g.live = (t) => g.set({ kx: g.size * (0.25 + 0.75 * Math.abs(Math.cos(t * 2.6))) });
  },
  note(P, g, c = 'note') {
    const d = shade(c, 0.62);
    P.cut(g, rr(3, 1.45, 0.07), c);
    P.cut(g, minus(rr(2.74, 1.2, 0.05), rr(2.6, 1.06, 0.04)), d, { z: 0.02, ...FLAT });
    P.cut(g, el(0.43), 'cream', { z: 0.03, ...THIN });
    P.cut(g, rupee(0.5), d, { z: 0.05, ...FLAT });
    for (const q of [-1, 1]) P.cut(g, el(0.14, 0.14, q, 0), d, { z: 0.03, ...FLAT });
  },
  cash(P, g, c = 'note') {
    for (let i = 0; i < 5; i++) {
      const b = P.group(g, { x: (i % 2) * 0.12 - 0.06, y: -1.1 + i * 0.52, z: i * 0.03, r: (i % 3) - 1 });
      P.cut(b, rr(2.7, 0.5, 0.05), c);
      for (const y of [-0.13, 0, 0.13]) P.cut(b, rr(2.5, 0.03, 0.01, 0, y), shade(c, 0.66), { z: 0.01, ...FLAT });
      P.cut(b, rr(0.66, 0.52, 0.03), 'cream', { z: 0.02, ...THIN });
      P.cut(b, rupee(0.26), 'purple', { z: 0.03, ...FLAT });
    }
  },
  piggy(P, g, c = 'pink') {
    for (const x of [-0.7, 0.6]) P.cut(g, rr(0.42, 0.7, 0.1, x, -1.05), shade(c, 0.8), { z: -0.05 });
    P.cut(g, el(1.4, 1.02), c);
    P.cut(g, smooth([[0.55, 0.75], [0.62, 1.3], [1.08, 0.85], [1.0, 0.45]]), shade(c, 0.85), { z: 0.05 });
    P.cut(g, el(0.3, 0.38, 1.32, -0.05), shade(c, 0.85), { z: 0.06 });
    for (const x of [1.24, 1.4]) P.cut(g, el(0.045, 0.08, x, -0.05), 'dark', { z: 0.08, ...FLAT });
    P.cut(g, el(0.09, 0.1, 0.82, 0.28), 'black', { z: 0.04, ...FLAT });
    P.cut(g, rr(0.72, 0.1, 0.04, -0.2, 0.9), 'dark', { z: 0.03, ...FLAT });
    P.cut(g, stroke([[-1.35, 0.1], [-1.62, 0.3], [-1.5, 0.5], [-1.72, 0.62]], 0.09), shade(c, 0.8), { z: -0.02 });
    const coin = P.group(g, { x: -0.2, y: 1.7, k: 0.36 });
    MAKE.coin(P, coin);
    g.live = (t) => { const q = (t * 0.8) % 1; coin.set({ y: 2.2 - 1.35 * q * q, hidden: q > 0.93 }); };
  },
  bag(P, g, c = 'kraft') {
    P.cut(g, stroke([[-0.42, 0.72], [-0.3, 1.32], [0.3, 1.32], [0.42, 0.72]], 0.14), shade(c, 0.7), { z: -0.03 });
    P.cut(g, round([[-1.05, 0.85], [1.05, 0.85], [1.22, -1.4], [-1.22, -1.4]], 0.1), c);
    P.cut(g, heart(0.42), 'red', { z: 0.04, y: -0.25 });
  },
  phone(P, g, c = 'dark') {
    P.cut(g, rr(1.9, 3.5, 0.26), c);
    P.cut(g, rr(1.66, 3.2, 0.16), 'white', { z: 0.02, ...THIN });
    P.cut(g, rr(0.5, 0.12, 0.06, 0, 1.46), c, { z: 0.03, ...FLAT });
    P.cut(g, rr(1.4, 0.8, 0.08, 0, 0.8), 'teal', { z: 0.04 });
    for (let i = 0; i < 3; i++) P.cut(g, rr(1.4, 0.34, 0.06, 0, 0.02 - i * 0.48), ['gold', 'pink', 'mint'][i], { z: 0.04, ...THIN });
  },
  laptop(P, g, c = 'silver') {
    P.cut(g, rr(3.2, 2.1, 0.14, 0, 0.35), 'dark');
    P.cut(g, rr(2.95, 1.85, 0.06, 0, 0.35), 'sky', { z: 0.02, ...THIN });
    P.cut(g, round([[-1.9, -0.72], [1.9, -0.72], [2.15, -1.08], [-2.15, -1.08]], 0.08), c, { z: 0.06 });
    [0.5, 0.85, 0.65, 1.2].forEach((h, i) => P.cut(g, box(-0.95 + i * 0.5, -0.35, -0.6 + i * 0.5, -0.35 + h), ['red', 'gold', 'teal', 'purple'][i], { z: 0.04, ...THIN }));
  },
  clock(P, g, c = 'red') {
    P.cut(g, el(1.4), c);
    P.cut(g, el(1.14), 'white', { z: 0.03, ...THIN });
    P.cut(g, U(...Array.from({ length: 12 }, (_, i) => move(rr(0.07, i % 3 ? 0.13 : 0.26, 0.02, 0, 0.94), { r: i * 30 }))), 'dark', { z: 0.04, ...FLAT });
    const h = P.group(g, { z: 0.06, still: true }), m = P.group(g, { z: 0.08, still: true });
    P.cut(h, rr(0.13, 0.7, 0.05, 0, 0.27), 'dark', THIN);
    P.cut(m, rr(0.09, 0.98, 0.04, 0, 0.41), 'dark', THIN);
    P.cut(g, el(0.11), 'gold', { z: 0.1, ...THIN });
    g.live = (t) => { m.set({ r: -t * 150 }); h.set({ r: -40 - t * 12.5 }); };
  },
  calendar(P, g, c = 'red') {
    P.cut(g, rr(2.8, 2.9, 0.1), 'white');
    P.cut(g, round([[-1.4, 0.75], [1.4, 0.75], [1.4, 1.45], [-1.4, 1.45]], 0.08), c, { z: 0.03 });
    for (const x of [-0.8, 0, 0.8]) P.cut(g, rr(0.14, 0.5, 0.06, x, 1.5), 'gold', { z: 0.07 });
    for (let i = 0; i < 12; i++) P.cut(g, rr(0.42, 0.42, 0.05, -0.93 + (i % 4) * 0.62, 0.32 - Math.floor(i / 4) * 0.62), i === 6 ? 'gold' : 'silver', { z: 0.02, ...THIN });
  },
  lock(P, g, c = 'gold') {
    P.cut(g, stroke([[-0.62, 0.1], [-0.62, 0.8], [-0.4, 1.25], [0, 1.42], [0.4, 1.25], [0.62, 0.8], [0.62, 0.1]], 0.27), 'silver', { z: -0.03 });
    P.cut(g, rr(2.1, 1.75, 0.2, 0, -0.55), c);
    P.cut(g, U(el(0.2, 0.2, 0, -0.4), poly([[-0.1, -0.45], [0.1, -0.45], [0.16, -1], [-0.16, -1]])), 'dark', { z: 0.03, ...FLAT });
  },
  key(P, g, c = 'gold') {
    P.cut(g, U(minus(el(0.72, 0.72, -0.95, 0), el(0.36, 0.36, -0.95, 0)), rr(2.1, 0.27, 0.06, 0.65, 0), box(1.05, -0.5, 1.26, 0), box(1.45, -0.4, 1.66, 0)), c);
  },
  magnifier(P, g, c = 'gold') {
    P.cut(g, stroke([[0.55, -0.6], [1.35, -1.45]], 0.36), 'brown', { z: -0.02 });
    P.cut(g, el(0.95, 0.95, -0.2, 0.25), 'sky', { alpha: 0.45, ...FLAT });
    P.cut(g, minus(el(1.15, 1.15, -0.2, 0.25), el(0.9, 0.9, -0.2, 0.25)), c, { z: 0.03 });
    P.cut(g, stroke([[-0.75, 0.35], [-0.6, 0.7], [-0.3, 0.85]], 0.1), 'white', { z: 0.02, alpha: 0.8, ...FLAT });
  },
  bulb(P, g, c = 'gold') {
    const glow = P.group(g, { z: -0.05 });
    P.cut(glow, U(...Array.from({ length: 9 }, (_, i) => move(rr(0.13, 0.42, 0.05, 0, 1.55), { r: -108 + i * 27 }))), 'orange', { y: 0.35 });
    P.cut(g, smooth([[0, 1.42], [-0.85, 1.1], [-1.02, 0.35], [-0.6, -0.35], [-0.42, -0.75], [0.42, -0.75], [0.6, -0.35], [1.02, 0.35], [0.85, 1.1]]), c);
    P.cut(g, stroke([[-0.3, -0.6], [-0.3, 0.2], [0, 0], [0.3, 0.2], [0.3, -0.6]], 0.07), shade(c, 0.66), { z: 0.03, ...FLAT });
    P.cut(g, rr(0.84, 0.56, 0.1, 0, -1.02), 'grey', { z: 0.03 });
    P.cut(g, U(rr(0.88, 0.07, 0.02, 0, -0.94), rr(0.88, 0.07, 0.02, 0, -1.12)), 'dark', { z: 0.05, ...FLAT });
    g.live = (t) => glow.set({ alpha: Math.sin(t * 9) > -0.4 ? 1 : 0 });
  },
  heart(P, g, c = 'red') {
    P.cut(g, heart(1.1), c);
    P.cut(g, smooth([[-0.95, 0.75], [-0.6, 0.98], [-0.35, 0.8], [-0.7, 0.55]]), shade(c, 1.35), { z: 0.03, ...FLAT });
    g.live = (t) => g.set({ k: g.size * (1 + 0.08 * Math.max(0, Math.sin(t * 7))) });
  },
  star(P, g, c = 'gold') {
    P.cut(g, round(star(1.5, 0.48), 0.12), c);
    P.cut(g, round(star(0.95, 0.48), 0.08), shade(c, 1.3), { z: 0.03, ...THIN });
    g.live = (t) => g.set({ r: 9 * Math.sin(t * 3) });
  },
  trophy(P, g, c = 'gold') {
    P.cut(g, minus(U(el(0.62, 0.55, -0.95, 0.75), el(0.62, 0.55, 0.95, 0.75)), el(0.38, 0.33, -0.95, 0.75), el(0.38, 0.33, 0.95, 0.75)), shade(c, 0.8), { z: -0.03 });
    P.cut(g, U(round([[-0.95, 1.4], [0.95, 1.4], [0.75, 0.2], [0.25, -0.35], [-0.25, -0.35], [-0.75, 0.2]], 0.15), box(-0.16, -0.95, 0.16, -0.3)), c);
    P.cut(g, rr(1.5, 0.5, 0.08, 0, -1.15), 'brown', { z: 0.03 });
    P.cut(g, move(poly(star(0.42)), { y: 0.72 }), 'white', { z: 0.04 });
  },
  chart(P, g, c = 'green') {
    P.cut(g, rr(3.2, 2.8, 0.12), 'white');
    [0.6, 1.0, 1.45, 2.0].forEach((h, i) => P.cut(g, rr(0.48, h, 0.04, -1.05 + i * 0.7, -1.1 + h / 2), ['coral', 'gold', 'teal', c][i], { z: 0.03 }));
    P.cut(g, U(stroke([[-1.2, -0.2], [-0.4, 0.25], [0.25, 0.5], [1.05, 1.1]], 0.1), poly([[0.8, 1.2], [1.3, 1.3], [1.15, 0.82]])), 'red', { z: 0.07 });
  },
  target(P, g, c = 'red') {
    [1.45, 1.1, 0.75, 0.4].forEach((r, i) => P.cut(g, el(r), i % 2 ? 'white' : c, { z: i * 0.03 }));
    P.cut(g, stroke([[0.05, 0.05], [1.5, 1.35]], 0.1), 'brown', { z: 0.14 });
    P.cut(g, poly([[1.25, 1.2], [1.35, 1.7], [1.75, 1.75], [1.65, 1.35]]), 'blue', { z: 0.16 });
  },
  rocket(P, g, c = 'white') {
    const fire = P.group(g, { y: -1.0, z: -0.04 });
    P.cut(fire, smooth([[-0.4, 0.1], [-0.3, -0.5], [0, -1], [0.3, -0.5], [0.4, 0.1]]), 'orange');
    P.cut(fire, smooth([[-0.2, 0.1], [-0.13, -0.3], [0, -0.6], [0.13, -0.3], [0.2, 0.1]]), 'gold', { z: 0.02 });
    for (const q of [-1, 1]) P.cut(g, poly([[q * 0.5, -0.2], [q * 1.1, -0.95], [q * 1.05, -1.2], [q * 0.45, -0.95]]), 'red', { z: -0.02 });
    P.cut(g, smooth([[0, 1.75], [-0.5, 0.95], [-0.62, 0], [-0.45, -1.05], [0.45, -1.05], [0.62, 0], [0.5, 0.95]]), c);
    P.cut(g, both(smooth([[0, 1.75], [-0.5, 0.95], [-0.62, 0], [-0.45, -1.05], [0.45, -1.05], [0.62, 0], [0.5, 0.95]]), box(-1, 0.95, 1, 2)), 'red', { z: 0.02, ...THIN });
    P.cut(g, el(0.3, 0.3, 0, 0.35), 'blue', { z: 0.03 });
    P.cut(g, el(0.2, 0.2, 0, 0.35), 'sky', { z: 0.05, ...THIN });
    g.live = (t) => { fire.set({ ky: 0.8 + 0.45 * Math.abs(Math.sin(t * 21)) }); g.set({ y: g.home[1] + 0.14 * Math.sin(t * 4) }); };
  },
  plane(P, g, c = 'white') {
    P.cut(g, poly([[1.8, 0.9], [-1.6, 0.35], [-0.45, -0.1]]), c, { z: 0.02 });
    P.cut(g, poly([[1.8, 0.9], [-0.45, -0.1], [-0.2, -1.05]]), shade(c, 0.86));
    P.cut(g, poly([[-0.45, -0.1], [-0.2, -1.05], [0.15, -0.3]]), shade(c, 0.7), { z: 0.01 });
    g.live = (t) => g.set({ y: g.home[1] + 0.22 * Math.sin(t * 2.6), r: 5 * Math.sin(t * 2.1) });
  },
  gift(P, g, c = 'teal') {
    P.cut(g, rr(2.4, 1.7, 0.06, 0, -0.55), c);
    P.cut(g, rr(2.7, 0.55, 0.06, 0, 0.45), shade(c, 1.15), { z: 0.04 });
    P.cut(g, box(-0.2, -1.4, 0.2, 0.72), 'gold', { z: 0.06 });
    for (const q of [-1, 1]) P.cut(g, smooth([[0, 0.75], [q * 0.4, 1.35], [q * 1.05, 1.3], [q * 0.95, 0.8]]), 'gold', { z: 0.08 });
    P.cut(g, el(0.17, 0.17, 0, 0.82), 'orange', { z: 0.12 });
  },
  letter(P, g, c = 'cream') {
    P.cut(g, rr(3, 2, 0.08), c);
    P.cut(g, poly([[-1.46, 0.95], [1.46, 0.95], [0, -0.25]]), shade(c, 0.9), { z: 0.03 });
    P.cut(g, heart(0.24), 'red', { z: 0.07, y: -0.1 });
  },
  book(P, g, c = 'blue') {
    P.cut(g, rr(3.2, 2.1, 0.08, 0, -0.06), c, { z: -0.02 });
    for (const q of [-1, 1]) {
      P.cut(g, round([[0, 0.9], [q * 1.45, 1.05], [q * 1.45, -0.85], [0, -1]], 0.05), 'white');
      for (let i = 0; i < 4; i++) P.cut(g, stroke([[q * 0.22, 0.56 - i * 0.38], [q * 1.2, 0.66 - i * 0.38]], 0.07), 'silver', { z: 0.02, ...FLAT });
    }
  },
  cup(P, g, c = 'red') {
    P.cut(g, minus(el(0.55, 0.5, 1.0, -0.3), el(0.32, 0.28, 1.0, -0.3)), c, { z: -0.02 });
    P.cut(g, round([[-1, 0.5], [1, 0.5], [0.75, -1.25], [-0.75, -1.25]], 0.14), c);
    P.cut(g, el(0.98, 0.16, 0, 0.5), 'brown', { z: 0.03, ...THIN });
    const steam = [-0.4, 0.2].map((x) => P.cut(g, stroke([[x, 0.8], [x + 0.14, 1.05], [x - 0.08, 1.3], [x + 0.1, 1.6]], 0.11), 'white', { alpha: 0.85, z: -0.05 }));
    g.live = (t) => steam.forEach((s, i) => s.set({ y: 0.12 * Math.sin(t * 3 + i * 2) }));
  },
  bell(P, g, c = 'gold') {
    P.cut(g, el(0.3, 0.3, 0, -1.12), shade(c, 0.7), { z: -0.02 });
    P.cut(g, U(smooth([[0, 1.3], [-0.6, 1.05], [-0.85, 0.2], [-0.95, -0.55], [-1.35, -0.98], [0, -1.05], [1.35, -0.98], [0.95, -0.55], [0.85, 0.2], [0.6, 1.05]]), el(0.2, 0.2, 0, 1.32)), c);
    P.cut(g, el(0.38, 0.38, 0.95, 0.95), 'red', { z: 0.05 });
    P.cut(g, text('1', 0.36, { x: 0.95, y: 0.95 }), 'white', { z: 0.07, ...FLAT });
    g.live = (t) => g.set({ r: 13 * Math.sin(t * 13) * Math.exp(-((t * 1.1) % 1.4) * 2) });
  },
  megaphone(P, g, c = 'red') {
    P.cut(g, round([[-0.25, -0.35], [0.05, -0.35], [0.2, -1.3], [-0.25, -1.3]], 0.08), 'dark', { z: -0.02 });
    P.cut(g, round([[-1.2, 0.35], [-1.2, -0.35], [-0.5, -0.4], [1.05, -1.1], [1.05, 1.1], [-0.5, 0.4]], 0.08), c);
    P.cut(g, el(0.24, 1.12, 1.05, 0), 'cream', { z: 0.04 });
    const waves = P.group(g);
    for (const [r, a] of [[0.45, 0], [0.35, 32], [0.35, -32]]) P.cut(waves, move(rr(r, 0.12, 0.05, 1.95, 0), { r: a }), 'gold');
    g.live = (t) => waves.set({ alpha: Math.sin(t * 12) > 0 ? 1 : 0 });
  },
  camera(P, g, c = 'dark') {
    P.cut(g, U(rr(3, 1.9, 0.2, 0, -0.1), rr(1.1, 0.5, 0.1, 0, 0.95)), c);
    P.cut(g, el(0.78, 0.78, 0, -0.1), 'silver', { z: 0.04 });
    P.cut(g, el(0.58, 0.58, 0, -0.1), 'blue', { z: 0.07 });
    P.cut(g, el(0.17, 0.17, -0.18, 0.12), 'white', { z: 0.09, alpha: 0.85, ...FLAT });
    P.cut(g, rr(0.42, 0.24, 0.05, 1.1, 0.55), 'gold', { z: 0.03, ...THIN });
  },
  fire(P, g, c = 'orange') {
    const a = P.group(g), b = P.group(g, { z: 0.05 });
    P.cut(a, smooth([[0, 1.6], [-0.35, 0.85], [-0.95, 0.35], [-1.05, -0.6], [-0.5, -1.35], [0.5, -1.35], [1.05, -0.6], [0.85, 0.3], [0.45, 0.6], [0.3, 1.05]]), c);
    P.cut(b, smooth([[0, 0.5], [-0.45, -0.2], [-0.5, -0.85], [0, -1.25], [0.5, -0.85], [0.4, -0.2]]), 'gold');
    g.live = (t) => { a.set({ ky: 1 + 0.07 * Math.sin(t * 17), r: 3 * Math.sin(t * 11) }); b.set({ ky: 1 + 0.12 * Math.sin(t * 23) }); };
  },
  scissors(P, g, c = 'orange') {
    const half = [1, -1].map((q) => {
      const h = P.group(g, { z: q > 0 ? 0 : 0.05, k: 0.42, x: -0.35 }), f = (s) => move(s, { ky: q, kx: 1 });
      P.cut(h, f(round([[-0.5, -0.34], [0.3, 0.42], [4.6, 0.06], [4.7, 0], [0.2, -0.3]], 0.03)), 'silver');
      P.cut(h, f(minus(U(stroke([[0.1, -0.05], [-1.6, -0.75], [-2.3, -1.05]], 0.62), el(1.32, 0.98, -3.2, -1.45)), el(0.84, 0.55, -3.2, -1.45))), c, { z: 0.03 });
      return h;
    });
    P.cut(g, el(0.1, 0.1, -0.35, 0), 'grey', { z: 0.1, ...THIN });
    g.live = (t) => { const a = 13 + 12 * Math.sin(t * 9); half[0].set({ r: a }); half[1].set({ r: -a }); };
  },
  check: (P, g, c = 'green') => { P.cut(g, el(1.4), c); P.cut(g, tick(1.35), 'white', { z: 0.05 }); },
  cross: (P, g, c = 'red') => { P.cut(g, el(1.4), c); P.cut(g, U(stroke([[-0.55, -0.55], [0.55, 0.55]], 0.36), stroke([[-0.55, 0.55], [0.55, -0.55]], 0.36)), 'white', { z: 0.05 }); },
  question: (P, g, c = 'gold') => { P.cut(g, grow(text('?', 2.4), 0.14), 'white'); P.cut(g, text('?', 2.4), c, { z: 0.05 }); g.live = (t) => g.set({ r: 8 * Math.sin(t * 4) }); },
  plant(P, g, c = 'green') {
    P.cut(g, round([[-0.7, -0.45], [0.7, -0.45], [0.5, -1.45], [-0.5, -1.45]], 0.08), 'coral', { z: 0.05 });
    P.cut(g, rr(1.6, 0.3, 0.06, 0, -0.45), shade('coral', 0.85), { z: 0.08 });
    [[-48, 1.5], [-18, 1.95], [14, 2.1], [46, 1.5]].forEach(([r, l], i) => P.cut(g, move(smooth([[0, 0], [-0.3, l * 0.45], [0, l], [0.3, l * 0.45]]), { r: -r, y: -0.45 }), i % 2 ? c : shade(c, 1.2), { z: i * 0.01 }));
  },
  umbrella(P, g, c = 'purple') {
    P.cut(g, stroke([[0, 0.8], [0, -1.15], [0.14, -1.4], [0.4, -1.38], [0.48, -1.12]], 0.12), 'brown', { z: -0.03 });
    P.cut(g, minus(both(el(1.7, 1.6, 0, 0), box(-2, 0, 2, 2)), el(0.3, 0.16, -1.13, 0), el(0.3, 0.16, -0.38, 0), el(0.3, 0.16, 0.38, 0), el(0.3, 0.16, 1.13, 0)), c);
    P.cut(g, both(el(0.62, 1.58, 0, 0), box(-2, 0.12, 2, 2)), shade(c, 1.25), { z: 0.02, ...THIN });
  },
  food(P, g, c = 'silver') {
    P.cut(g, el(1.55), c);
    P.cut(g, el(1.25), shade(c, 1.4), { z: 0.03, ...THIN });
    P.cut(g, smooth([[-0.9, 0.2], [-0.5, 0.75], [0.1, 0.6], [0.05, 0], [-0.55, -0.15]]), 'white', { z: 0.06 });
    P.cut(g, el(0.4, 0.38, 0.6, 0.35), 'orange', { z: 0.07 });
    P.cut(g, el(0.42, 0.36, 0.5, -0.5), 'leaf', { z: 0.06 });
    P.cut(g, el(0.4, 0.34, -0.45, -0.62), 'red', { z: 0.06 });
  },
}; // prettier-ignore
export const PROPS = Object.keys(MAKE);

/** o: x, y, z, r, k (size) and colour. Returns the group; call g.live?.(t) for its own movement. */
export function prop(P, parent, name, { colour, ...o } = {}) {
  if (!MAKE[name]) throw Error(`no paper thing called "${name}"; there are: ${PROPS.join(', ')}`);
  const g = P.group(parent, { cast: 0.8, ...o });
  g.home = [o.x || 0, o.y || 0];
  g.size = o.k ?? 1;
  MAKE[name](P, g, colour || undefined);
  return g;
}
