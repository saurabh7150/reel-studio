// Scenery for reels without footage: backgrounds that fill the frame and move slowly, and scene changes.
import { def } from '../engine.js';
import * as K from '../kit.js';
import { rgb, shade } from '../paper.js';

const { el, svg, rng, lerp, pr, draw, tex, step } = K;
const TAU = Math.PI * 2;
const rgba = (c, a) => `rgba(${rgb(c)},${a})`;
const bg = (id, cue, desc, opts, make, more = {}) =>
  def('bg-' + id, { cat: 'background', kind: 'backdrop', cue, desc, hold: true, opts, ...more }, (c) => {
    c.under.style.zIndex = -1;
    return make(c, el(c.behind, 'position:absolute;inset:0;overflow:hidden'));
  });
const FULL = 'position:absolute;inset:0;';
/** Fine grain, so soft colour changes do not show steps after the app compresses the film. */
const noise = (p, a = 0.5) =>
  el(p, `${FULL}background:${tex('grain')};opacity:${a};mix-blend-mode:soft-light`);

bg(
  'gradient',
  'calm, modern',
  'Large soft clouds of colour drift into each other',
  { color: '#241a52', color2: '#7b4dff', color3: '#ff7a59' },
  (c, p) => {
    // painted small and stretched: soft colour needs no detail
    const cv = el(p, `${FULL}width:1080px;height:1920px;image-rendering:auto`, '', 'canvas');
    cv.width = 135;
    cv.height = 240;
    const g = cv.getContext('2d', { willReadFrequently: true });
    const blobs = [
      [c.o.color2, 86, 0.25, 0.2, 0.31],
      [c.o.color3, 68, 0.85, 0.42, 0.23],
      [shade(c.o.color2, 1.25), 57, 0.15, 0.78, 0.27],
      [shade(c.o.color3, 0.75), 60, 0.8, 0.98, 0.19],
    ];
    noise(p, 0.55);
    return (t) => {
      g.fillStyle = c.o.color;
      g.fillRect(0, 0, 135, 240);
      blobs.forEach(([k, r, x, y, f], i) => {
        const cx = x * 135 + 18 * Math.sin(t * f * 2.6 + i * 2),
          cy = y * 240 + 17 * Math.cos(t * f * 2.2 + i * 1.3);
        const q = g.createRadialGradient(cx, cy, 0, cx, cy, r * (1 + 0.12 * Math.sin(t * f * 2 + i)));
        // eased stops: a straight fade shows a visible edge
        for (let s = 0; s <= 8; s++) q.addColorStop(s / 8, rgba(k, 0.85 * (1 - s / 8) ** 2 * (1 + s / 4)));
        g.fillStyle = q;
        g.fillRect(0, 0, 135, 240);
      });
    };
  },
);

bg(
  'grid',
  'tech, data, app',
  'Dark floor of light lines runs toward you under a glow',
  { color: '#0a0f1f', color2: '#3d7bff' },
  (c, p) => {
    p.style.background = `radial-gradient(1200px 900px at 50% 44%,${rgba(c.o.color2, 0.42)},${rgba(c.o.color2, 0)} 70%),${c.o.color}`;
    const cv = el(p, `position:absolute;left:0;top:0`, '', 'canvas');
    cv.width = 1080;
    cv.height = 1920;
    const g = cv.getContext('2d', { willReadFrequently: true });
    const horizon = 1080,
      line = shade(c.o.color2, 1.35);
    const near = (y) => Math.min(1, (y - horizon) / 500); // lines fade out toward the horizon
    const stars = el(p, FULL);
    const r = rng(6);
    for (let i = 0; i < 46; i++)
      el(stars, `position:absolute;left:${r() * 1080}px;top:${r() * 1000}px;width:${2 + r() * 4}px;height:${2 + r() * 4}px;border-radius:9px;background:#fff;opacity:${0.12 + r() * 0.5}`);
    noise(p, 0.4);
    return (t) => {
      g.clearRect(0, 0, 1080, 1920);
      g.strokeStyle = line;
      for (let i = -16; i <= 16; i++) {
        const q = g.createLinearGradient(0, horizon, 0, horizon + 500);
        q.addColorStop(0, rgba(line, 0));
        q.addColorStop(1, rgba(line, 0.55));
        g.strokeStyle = q;
        g.lineWidth = 3;
        g.beginPath();
        g.moveTo(540 + i * 16, horizon);
        g.lineTo(540 + i * 250, 1920);
        g.stroke();
      }
      for (let i = 0; i < 26; i++) {
        const depth = 1 + i - ((t * 1.3) % 1), // rows come nearer and pass under the camera
          y = horizon + 840 / depth;
        g.strokeStyle = rgba(line, 0.6 * near(y));
        g.lineWidth = Math.max(1, 5 / depth ** 0.6);
        g.beginPath();
        g.moveTo(0, y);
        g.lineTo(1080, y);
        g.stroke();
      }
      stars.style.transform = `translateY(${-t * 7}px)`;
    };
  },
); // prettier-ignore

bg(
  'spotlight',
  'premium, reveal, product',
  'A dark studio with a light cone and floating dust',
  { color: '#15161c', color2: '#ffd9a0' },
  (c, p) => {
    p.style.background = `linear-gradient(${shade(c.o.color, 0.7)} 0 62%,${shade(c.o.color, 1.12)} 78%,${shade(c.o.color, 0.8)})`;
    const cone = el(
      p,
      `position:absolute;left:-200px;top:-260px;width:1480px;height:1900px;transform-origin:50% 0;` +
        `background:linear-gradient(${rgba(c.o.color2, 0.5)},${rgba(c.o.color2, 0.05)} 88%,transparent);clip-path:polygon(46% 0,54% 0,88% 100%,12% 100%);filter:blur(34px)`,
    );
    el(p, `position:absolute;left:90px;top:1330px;width:900px;height:270px;border-radius:50%;background:radial-gradient(${rgba(c.o.color2, 0.5)},${rgba(c.o.color2, 0)} 70%)`);
    const r = rng(8);
    const dust = Array.from({ length: 34 }, () => {
      const s = 3 + r() * 7;
      const d = el(p, `position:absolute;left:0;top:0;width:${s}px;height:${s}px;border-radius:9px;background:${c.o.color2};filter:blur(${s > 7 ? 2 : 0.6}px)`);
      return { d, x: 190 + r() * 700, y: 120 + r() * 1300, v: 10 + r() * 24, a: r() * 6 };
    });
    noise(p, 0.45);
    return (t) => {
      cone.style.transform = `rotate(${2.5 * Math.sin(t * 0.8)}deg)`;
      dust.forEach((q) => K.put(q.d, { x: q.x + 24 * Math.sin(t * 0.7 + q.a), y: ((q.y - t * q.v + 1500) % 1500), o: 0.2 + 0.35 * Math.abs(Math.sin(t * 0.9 + q.a)) }));
    };
  },
); // prettier-ignore

bg(
  'sunset',
  'travel, freedom, retro',
  'A striped sun sinks behind layered hills and a shining sea',
  { color: '#ff5f6d', color2: '#ffc371', color3: '#2b1b4d' },
  (c, p) => {
    p.style.background = `linear-gradient(${shade(c.o.color3, 1.12)},${c.o.color} 42%,${c.o.color2} 68%)`;
    const sun = el(
      p,
      `position:absolute;left:250px;top:600px;width:580px;height:580px;border-radius:50%;background:linear-gradient(#fff3c4,${c.o.color2} 55%,${c.o.color});` +
        `mask-image:linear-gradient(#000 0 46%,transparent 46% 48%,#000 48% 57%,transparent 57% 60%,#000 60% 68%,transparent 68% 72.500%,#000 72.500% 80%,transparent 80% 86%,#000 86%);box-shadow:0 0 160px ${c.o.color2}`,
    );
    const hills = [0, 1, 2].map((i) => {
      const y = 1000 + i * 90,
        r = rng(20 + i);
      let d = `M-200 1920 L-200 ${y}`;
      for (let x = -200; x <= 1400; x += 130) d += ` L${x} ${(y - 40 - r() * (170 - i * 40)).toFixed(0)}`;
      return svg(p, 1080, 1920, `<path d="${d} L1400 1920Z" fill="${shade(c.o.color3, 1.3 - i * 0.15)}"/>`);
    });
    const sea = el(p, `position:absolute;left:0;right:0;top:1290px;bottom:0;background:linear-gradient(${shade(c.o.color, 0.8)},${c.o.color3})`);
    const r = rng(3);
    const glints = Array.from({ length: 26 }, (_, i) => ({
      d: el(sea, `position:absolute;left:50%;top:${14 + i * i * 0.92}px;height:${4 + i * 0.35}px;border-radius:9px;background:${c.o.color2}`),
      w: 90 + r() * 340 + i * 6,
      a: r() * 6,
    }));
    noise(p, 0.5);
    return (t) => {
      sun.style.transform = `translateY(${t * 7}px)`;
      hills.forEach((h, i) => (h.style.transform = `translateX(${-t * (3 + i * 5)}px)`));
      glints.forEach(({ d, w, a }) => {
        const k = w * (0.72 + 0.28 * Math.sin(t * 2.4 + a));
        d.style.width = k + 'px';
        d.style.marginLeft = -k / 2 + 14 * Math.sin(t * 1.3 + a) + 'px';
        d.style.opacity = 0.3 + 0.4 * Math.abs(Math.sin(t * 1.8 + a));
      });
    };
  },
); // prettier-ignore

bg(
  'halftone',
  'loud, comic, offer',
  'Comic print: rays and dots that swell from one corner',
  { color: '#ffd400', color2: '#ff3d2e' },
  (c, p) => {
    p.style.background = c.o.color;
    const cv = el(p, FULL, '', 'canvas');
    cv.width = 1080;
    cv.height = 1920;
    const g = cv.getContext('2d', { willReadFrequently: true });
    return (t) => {
      g.clearRect(0, 0, 1080, 1920);
      g.fillStyle = shade(c.o.color, 1.35);
      for (let i = 0; i < 14; i++) {
        const a = (i / 14) * TAU + t * 0.09;
        g.beginPath();
        g.moveTo(540, 860);
        g.lineTo(540 + 2200 * Math.cos(a), 860 + 2200 * Math.sin(a));
        g.lineTo(540 + 2200 * Math.cos(a + TAU / 28), 860 + 2200 * Math.sin(a + TAU / 28));
        g.fill();
      }
      g.fillStyle = c.o.color2;
      g.beginPath();
      const s = 46;
      for (let y = 0; y < 1920 / s + 1; y++)
        for (let x = -1; x < 1080 / s + 1; x++) {
          const px = x * s + (y % 2 ? s / 2 : 0),
            py = y * s;
          const d = Math.min(Math.hypot(px - 1080, py - 1920), Math.hypot(px, py) + 260);
          const r = 27 * Math.max(0, 1 - d / 900) + 2.5 * Math.sin(t * 2.4 + d / 120);
          if (r > 1.5) {
            g.moveTo(px + r, py);
            g.arc(px, py, r, 0, TAU);
          }
        }
      g.fill();
    };
  },
  { steps: 12 },
); // prettier-ignore

bg(
  'chalkboard',
  'lesson, maths, how to',
  'A school board with chalk dust, a wooden frame and drawings that appear at the edges',
  { color: '#1f4037' },
  (c, p) => {
    p.style.background = `radial-gradient(900px 1300px at 45% 40%,${shade(c.o.color, 1.12)},${shade(c.o.color, 0.72)})`;
    const r = rng(14);
    for (let i = 0; i < 9; i++)
      el(p, `position:absolute;left:${r() * 900 - 150}px;top:${r() * 1800}px;width:${400 + r() * 500}px;height:${60 + r() * 130}px;border-radius:50%;background:rgba(255,255,255,${0.03 + r() * 0.035});transform:rotate(${r() * 50 - 25}deg);filter:blur(16px)`);
    const chalk = 'fill="none" stroke="rgba(255,255,255,.4)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"';
    const s = svg(p, 1080, 1920, `<g ${chalk}><path d="M90 190 q60 -90 120 0 t120 0"/><path d="M830 150 l130 0 l-65 -110 z"/><path d="M70 1700 l0 -190 M70 1700 l210 0 M80 1690 q100 -20 180 -170"/><path d="M900 1560 a75 75 0 1 0 .1 0 M900 1635 l62 -48"/><path d="M80 1050 l64 0 M112 1018 l0 64"/><path d="M936 960 l60 60 M996 960 l-60 60"/></g>`);
    const lines = [...s.querySelectorAll('path')];
    noise(p, 0.9);
    el(p, `${FULL}border:26px solid #8a5a33;box-shadow:inset 0 0 0 5px rgba(0,0,0,.35),inset 0 0 90px rgba(0,0,0,.55)`);
    return (t) => lines.forEach((l, i) => draw(l, pr(t, 0.15 + i * 0.22, 0.75 + i * 0.22, 'io')));
  },
); // prettier-ignore

bg(
  'blueprint',
  'plan, build, property',
  'Technical drawing paper: fine squares and a house plan that draws itself',
  { color: '#1d4e9e', drawing: 'house' },
  (c, p) => {
    const a = 'rgba(255,255,255,.13)',
      b = 'rgba(255,255,255,.26)';
    p.style.background = `linear-gradient(${b} 2px,transparent 2px) 0 0/240px 240px,linear-gradient(90deg,${b} 2px,transparent 2px) 0 0/240px 240px,linear-gradient(${a} 1px,transparent 1px) 0 0/48px 48px,linear-gradient(90deg,${a} 1px,transparent 1px) 0 0/48px 48px,radial-gradient(1000px 1300px at 50% 40%,${shade(c.o.color, 1.12)},${shade(c.o.color, 0.74)})`;
    if (c.o.drawing === 'none') {
      noise(p, 0.6);
      return () => {};
    }
    const s = svg(p, 1080, 1920, `<g fill="none" stroke="rgba(255,255,255,.42)" stroke-width="5" stroke-linecap="round"><path d="M150 1700 L150 1180 L540 900 L930 1180 L930 1700 Z"/><path d="M100 1215 L540 895 L980 1215"/><path d="M450 1700 L450 1450 L630 1450 L630 1700"/><path d="M230 1290 h150 v150 h-150 z M305 1290 v150 M230 1365 h150"/><path d="M700 1290 h150 v150 h-150 z M775 1290 v150 M700 1365 h150"/><path d="M150 1770 h780 M150 1750 v40 M930 1750 v40"/><path d="M1010 1180 v520 M990 1180 h40 M990 1700 h40"/></g>`);
    const lines = [...s.querySelectorAll('path')];
    noise(p, 0.6);
    return (t) => lines.forEach((l, i) => draw(l, pr(t, 0.05 + i * 0.2, 0.9 + i * 0.2, 'io')));
  },
); // prettier-ignore

bg(
  'notebook',
  'notes, study, tips',
  'A ruled page with a red margin, holes and a coffee ring',
  { color: '#fbf6e9', color2: '#9cc3e6' },
  (c, p) => {
    p.style.background = `linear-gradient(90deg,transparent 148px,#e88b8b 148px 152px,transparent 152px),repeating-linear-gradient(transparent 0 86px,${c.o.color2} 86px 89px),${tex('paper', c.o.color)}`;
    for (let i = 0; i < 6; i++)
      el(p, `position:absolute;left:46px;top:${180 + i * 310}px;width:52px;height:52px;border-radius:50%;background:#4b4238;box-shadow:inset 5px 7px 9px rgba(0,0,0,.7),0 2px 0 #fff`);
    el(p, `position:absolute;left:760px;top:1480px;width:300px;height:300px;border-radius:50%;border:16px solid rgba(135,85,40,.2);box-shadow:inset 0 0 0 5px rgba(135,85,40,.1);transform:rotate(20deg) scaleY(.97)`);
    const shade_ = el(p, `position:absolute;inset:-200px;background:linear-gradient(115deg,rgba(60,40,10,.2),transparent 32%,transparent 70%,rgba(60,40,10,.17))`);
    return (t) => K.put(shade_, { x: 40 * Math.sin(t * 0.5) });
  },
); // prettier-ignore

// ---------- transitions: they cover the whole frame in the middle, so put the cut there ----------
const across = (id, desc, opts, make) =>
  def('cut-' + id, { cat: 'transition', kind: 'transition', cue: 'next scene', desc, hold: true, opts }, (c) => {
    c.front.style.zIndex = 900; // over everything else
    const move = make(c, el(c.front, `${FULL}overflow:hidden`));
    return (t) => move(K.clamp(t / c.D));
  }); // prettier-ignore
across('bars', 'Slanted colour bars sweep across', { color: '#ff4a1c', color2: '#ffd02e' }, (c, p) => {
  const bars = [c.o.color2, c.o.color, shade(c.o.color, 0.55), c.o.color].map((col, i) =>
    el(p, `position:absolute;left:-400px;top:${i * 500 - 60}px;width:1880px;height:520px;background:${col};transform-origin:50% 50%`),
  ); // prettier-ignore
  return (q) =>
    bars.forEach((d, i) => {
      const a = K.E.io(K.clamp((q - i * 0.05) / 0.38)),
        b = K.E.io(K.clamp((q - 0.5 - i * 0.05) / 0.35));
      d.style.transform = `translateX(${(1 - a) * -2300 + b * 2300}px) skewX(-14deg)`;
    });
}); // prettier-ignore
across('iris', 'The picture closes to a dot and opens on the next scene', { color: '#0b0d18' }, (c, p) => {
  const d = el(p, `position:absolute;left:540px;top:860px;width:0;height:0;border-radius:50%`);
  return (q) => {
    const r = 1250 * (q < 0.5 ? 1 - K.E.io(K.clamp(q / 0.46)) : K.E.io(K.clamp((q - 0.54) / 0.46)));
    d.style.width = d.style.height = 2 * r + 'px';
    d.style.margin = `${-r}px`;
    d.style.boxShadow = `0 0 0 2600px ${c.o.color},inset 0 0 0 ${Math.min(14, r)}px ${shade(c.o.color, 1.5)}`;
  };
}); // prettier-ignore
across('flash', 'A quick flash of light that hides the cut', { color: '#ffffff' }, (c, p) => {
  p.style.background = c.o.color;
  return (q) => (p.style.opacity = q < 0.5 ? K.E.in(q / 0.5) : 1 - K.E.out((q - 0.5) / 0.5));
}); // prettier-ignore
