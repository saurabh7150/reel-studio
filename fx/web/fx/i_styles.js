import { def } from '../engine.js';
import * as K from '../kit.js';
const {
  el,
  put,
  pr,
  abs,
  F,
  fit,
  esc,
  list,
  clamp,
  lerp,
  count,
  glass,
  dark,
  light,
  svg,
  draw,
  pointOn,
  icon,
  typed,
  tex,
  torn,
  wob,
  step,
  E,
  smooth,
} = K;
const TAU = Math.PI * 2;
def(
  'comet-words',
  {
    cat: 'emphasis',
    cue: 'key words overhead',
    desc: 'A comet of light sweeps overhead and the words form out of its trail',
    opts: { text: 'keep it simple', color: '#9ec5ff', color2: '#ffffff' },
  },
  (c) => {
    const f = c.fbox,
      y = Math.max(130, Math.min(300, f.top - 60)),
      W = el(
        y + 110 > f.top ? c.front : c.behind,
        abs(30, y, 1020) +
          `text-align:center;font:700 150px/1 ${F.sans};letter-spacing:-6px;color:${c.o.color2};white-space:nowrap`,
      ),
      L = K.splitChars(W, c.o.text);
    fit(W, 1000);
    const v = el(c.behind, 'position:absolute;inset:0', '', 'canvas');
    v.width = 1080;
    v.height = 1920;
    const g = v.getContext('2d'),
      T = 1.05,
      P = (u) => [lerp(-160, 1240, u), y + 80 + Math.sin(u * 5.2) * 66 - 30];
    const base = W.getBoundingClientRect().left,
      R = L.map((l) => {
        const b = l.getBoundingClientRect();
        return b.left + b.width / 2;
      });
    return (t) => {
      c.V.bgFilter = `brightness(${1 - 0.42 * c.fade(t, 0.3)})`;
      g.clearRect(0, 0, 1080, 1920);
      const u = clamp((t - 0.05) / T);
      g.globalCompositeOperation = 'lighter';
      for (let i = 0; i < 70; i++) {
        const q = u - i * 0.0062;
        if (q < 0 || (u >= 1 && i < 0)) continue;
        const p = P(q),
          r = 46 * (1 - i / 70),
          a = (1 - i / 70) * 0.42 * (u < 1 ? 1 : 0);
        const G = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], r);
        G.addColorStop(0, i < 4 ? '#fff' : c.o.color);
        G.addColorStop(1, 'transparent');
        g.globalAlpha = a;
        g.fillStyle = G;
        g.fillRect(p[0] - r, p[1] - r, r * 2, r * 2);
      }
      g.globalAlpha = 1;
      L.forEach((l, i) => {
        const k = (R[i] + 160) / 1400,
          d = t - 0.05 - k * T,
          p = clamp(d / 0.4);
        l.style.opacity = p;
        l.style.transform = `translateY(${(1 - E.out(p)) * 34}px)`;
        l.style.filter = `blur(${(1 - p) * 14}px)`;
        l.style.textShadow = `0 0 ${60 * (1 - clamp(d / 1.1)) + 14}px ${c.o.color},0 0 ${120 * (1 - clamp(d / 1.1))}px ${c.o.color}`;
      });
    };
  },
);
def(
  'echo-trail',
  {
    cat: 'mood',
    cue: 'again and again, bar bar',
    desc: 'Delayed copies of you fan out to both sides in two colours, then fold back in',
    opts: { color: '#ff3d6e', color2: '#3d7bff', count: '4' },
  },
  (c) => {
    const N = +c.o.count,
      v = el(c.behind, 'position:absolute;inset:0', '', 'canvas');
    v.width = 1080;
    v.height = 1920;
    const g = v.getContext('2d'),
      tm = document.createElement('canvas');
    tm.width = 540;
    tm.height = 960;
    const q = tm.getContext('2d');
    return (t) => {
      const p = pr(t, 0, 0.45, 'back') * (1 - pr(t, c.D - 0.35, c.D - 0.05, 'io'));
      c.V.bgFilter = `grayscale(${p}) brightness(${1 - 0.4 * clamp(p)})`;
      g.clearRect(0, 0, 1080, 1920);
      if (!c.ctx.ma) return;
      for (let i = N; i >= 1; i--)
        for (const s of [-1, 1]) {
          q.globalCompositeOperation = 'source-over';
          q.clearRect(0, 0, 540, 960);
          q.drawImage(c.ctx.person, 0, 0, 540, 960);
          q.globalCompositeOperation = 'source-atop';
          q.globalAlpha = 0.72;
          q.fillStyle = s < 0 ? c.o.color : c.o.color2;
          q.fillRect(0, 0, 540, 960);
          q.globalAlpha = 1;
          const k = 1 - i * 0.035;
          g.globalAlpha = 0.85 - 0.16 * i;
          const x = s * (i * 118 * p + wob(t, 6, 1, i));
          g.drawImage(tm, 540 + x - 540 * k, 1920 - 1920 * k, 1080 * k, 1920 * k);
        }
      g.globalAlpha = 1;
    };
  },
);
def(
  'film-burn',
  {
    cat: 'transition',
    cue: 'between two scenes',
    desc: 'A warm film burn blooms over the cut; put its middle on the cut',
    hold: true,
    opts: {},
  },
  (c) => {
    const v = el(c.front, 'position:absolute;inset:0;mix-blend-mode:screen', '', 'canvas');
    v.width = 270;
    v.height = 480;
    v.style.width = '1080px';
    v.style.height = '1920px';
    const g = v.getContext('2d'),
      r = c.r,
      B = Array.from({ length: 9 }, () => [r(), r(), 0.3 + r() * 0.6, r() * 6]);
    const fl = el(c.front, 'position:absolute;inset:0;background:#fff6e0');
    return (t) => {
      const p = clamp(t / c.D),
        a = Math.sin(p * Math.PI);
      g.clearRect(0, 0, 270, 480);
      for (const [x, y, s, k] of B) {
        const X = (x + (p - 0.5) * 1.5 + 0.1 * Math.sin(t * 9 + k)) * 270,
          Y = (y + 0.12 * Math.cos(t * 7 + k)) * 480,
          R = s * 330 * a + 1,
          G = g.createRadialGradient(X, Y, 0, X, Y, R);
        G.addColorStop(0, `rgba(255,240,190,${a})`);
        G.addColorStop(0.3, `rgba(255,170,60,${a * 0.8})`);
        G.addColorStop(0.62, `rgba(226,58,16,${a * 0.42})`);
        G.addColorStop(1, 'transparent');
        g.fillStyle = G;
        g.fillRect(0, 0, 270, 480);
      }
      fl.style.opacity = Math.pow(a, 7) * 0.9;
      c.V.x = Math.sin(t * 80) * 7 * a;
      c.V.filter = `brightness(${1 + 0.5 * a}) saturate(${1 + 0.5 * a})`;
    };
  },
);
def(
  'dream-room',
  {
    cat: 'mood',
    cue: 'imagine, socho',
    desc: 'The room melts into a slow dream sky with drifting orbs and soft bloom',
    opts: { text: '', color: '#ffb3d1', color2: '#8fb2ff', color3: '#ffe2b0' },
  },
  (c) => {
    const s = c.scene(`background:linear-gradient(${c.o.color2},${c.o.color} 55%,${c.o.color3})`),
      O = Array.from({ length: 9 }, (_, i) => {
        const z = 130 + c.r() * 330;
        return el(
          i > 6 ? c.front : c.behind,
          abs(
            i > 6 ? (i % 2 ? -60 : 820) : c.r() * 1000 - 80,
            i > 6 ? 1250 + c.r() * 350 : c.r() * 1500,
            z,
            z,
          ) +
            `border-radius:50%;background:radial-gradient(circle at 32% 28%,rgba(255,255,255,.95),rgba(255,255,255,.25) 42%,${[c.o.color, c.o.color2, c.o.color3][i % 3]}66 70%,rgba(255,255,255,.5) 100%);box-shadow:0 20px 60px rgba(90,60,140,.25);opacity:${i > 6 ? 0.75 : 0.9}`,
        );
      }),
      w = c.o.text
        ? el(
            c.behind,
            abs(0, Math.max(100, c.fbox.top - 160), 1080) +
              `text-align:center;font:italic 400 300px/1 ${F.ital};color:#fff;text-shadow:0 0 70px #fff`,
            esc(c.o.text),
          )
        : null;
    w && fit(w, 1020);
    const bl = el(
      c.front,
      `position:absolute;inset:0;background:radial-gradient(circle at 50% 20%,rgba(255,255,255,.5),transparent 60%);mix-blend-mode:soft-light`,
    );
    return (t) => {
      const m = c.fade(t, 0.6, 0.3);
      s.style.opacity = E.io(m);
      O.forEach((d, i) =>
        put(d, {
          y: -t * (20 + i * 7) + wob(t, 14, 0.6, i),
          x: wob(t, 24, 0.4, i * 2),
          s: pr(t, 0.1 + i * 0.05, 0.8 + i * 0.05, 'back'),
        }),
      );
      w && put(w, { o: pr(t, 0.4, 1), y: lerp(60, 0, pr(t, 0.4, 1)) });
      c.person({ y: wob(t, 6, 0.5) + 10, s: 0.95 });
      c.V.perFilter = `brightness(${1 + 0.06 * m}) saturate(${1 - 0.1 * m}) contrast(${1 - 0.06 * m}) drop-shadow(0 0 ${26 * m}px rgba(255,255,255,.65))`;
    };
  },
);
def(
  'flower-bloom',
  {
    cat: 'intro',
    cue: 'intro, naya',
    desc: 'Paper flowers bloom in stop motion around you and frame the shot',
    opts: { colors: '#ff5d73|#ffb52e|#ff8fc0|#7a5cff|#ffffff', text: '' },
  },
  (c) => {
    const C = list(c.o.colors),
      fl = (p, x, y, s, co, i) => {
        const n = 6 + (i % 3),
          k = el(p, abs(x - s / 2, y - s / 2, s, s) + 'filter:drop-shadow(0 12px 12px rgba(30,20,10,.38))');
        k.innerHTML = `<svg width="${s}" height="${s}" viewBox="-50 -50 100 100">${Array.from({ length: n }, (_, j) => `<path d="M0 0C-20 -14 -15 -46 0 -48 15 -46 20 -14 0 0Z" fill="${co}" transform="rotate(${(j * 360) / n})"/>`).join('')}${Array.from({ length: n }, (_, j) => `<path d="M0 0C-11 -10 -8 -28 0 -30 8 -28 11 -10 0 0Z" fill="color-mix(in srgb,${co} 72%,#000)" opacity=".45" transform="rotate(${((j + 0.5) * 360) / n})"/>`).join('')}<circle r="10" fill="${co === '#ffffff' ? '#ffb52e' : '#fff2c4'}"/><circle r="5.500" fill="#8a5a12" opacity=".5"/></svg>`;
        return k;
      },
      leaf = (p, x, y, s, a) => {
        const k = el(
          p,
          abs(x - s / 2, y - s / 2, s, s) + 'filter:drop-shadow(0 9px 9px rgba(30,20,10,.3))',
          `<svg width="${s}" height="${s}" viewBox="-50 -50 100 100"><path d="M0 48C-30 20 -24 -28 0 -48 24 -28 30 20 0 48Z" fill="#3f8a4f"/><path d="M0 44V-38" stroke="#2c6a3a" stroke-width="3"/></svg>`,
        );
        k.a = a;
        return k;
      };
    const P = [];
    const ring = [
      [60, 250],
      [200, 90],
      [420, 60],
      [680, 60],
      [900, 110],
      [1030, 280],
      [40, 520],
      [1050, 560],
      [30, 1640],
      [170, 1790],
      [380, 1850],
      [640, 1860],
      [880, 1800],
      [1040, 1650],
      [1060, 1380],
      [20, 1380],
    ];
    ring.forEach((q, i) => {
      for (let k = 0; k < 2; k++)
        P.push(
          Object.assign(
            leaf(
              c.front,
              q[0] + (c.r() - 0.5) * 150,
              q[1] + (c.r() - 0.5) * 150,
              170 + c.r() * 80,
              c.r() * 360,
            ),
            { T: i * 0.045, k: 1 },
          ),
        );
    });
    ring.forEach((q, i) =>
      P.push(
        Object.assign(fl(c.front, q[0], q[1], 210 + c.r() * 150, C[i % C.length], i), {
          T: 0.12 + i * 0.055,
          a: c.r() * 90,
        }),
      ),
    );
    const w = c.o.text
      ? el(
          c.front,
          abs(90, 1420, 900) +
            `text-align:center;font:400 170px/1.1 ${F.script};color:#fff;text-shadow:0 7px 26px rgba(0,0,0,.6)`,
          esc(c.o.text),
        )
      : null;
    w && fit(w, 820);
    return (t) => {
      const q = step(t, 12);
      P.forEach((d, i) => {
        const p = pr(q, d.T, d.T + 0.4, 'back');
        put(d, { s: p, r: d.a + (1 - p) * (d.k ? 50 : -120) + wob(step(t, 6), 2.2, 0.7, i) });
      });
      w && put(w, { o: pr(q, 0.8, 1), s: lerp(0.7, 1, pr(q, 0.8, 1.1, 'back')) });
    };
  },
);
def(
  'glass-object',
  {
    cat: 'mood',
    cue: 'one sentence, one object',
    desc: 'The room becomes one flat colour world with a single glass object and your line',
    opts: { text: 'It is already yours', icon: 'lock', color: '#ff7a59' },
  },
  (c) => {
    const s = c.scene(
      `background:radial-gradient(circle at 50% 24%,color-mix(in srgb,${c.o.color} 55%,#fff),${c.o.color} 58%,color-mix(in srgb,${c.o.color} 72%,#000))`,
    );
    const G = el(
      c.behind,
      abs(330, 70, 420, 420) +
        'border-radius:110px;background:linear-gradient(140deg,rgba(255,255,255,.75),rgba(255,255,255,.16) 45%,rgba(255,255,255,.4));box-shadow:inset 0 5px 5px #fff,inset 0 -10px 24px rgba(255,255,255,.5),0 50px 80px rgba(0,0,0,.25);display:grid;place-items:center',
      icon(c.o.icon, 230, 'rgba(255,255,255,.96)'),
    );
    const dn = clamp(520 - c.fbox.top, 0, 360),
      y = c.y(180) + dn - 10,
      P = el(c.front, abs(60, y, 960) + 'display:flex;justify-content:center'),
      b = el(
        P,
        glass(90) +
          `padding:34px 60px;font:700 80px/1.1 ${F.sans};letter-spacing:-3px;color:#fff;white-space:nowrap;text-shadow:0 2px 14px rgba(0,0,0,.25)`,
        esc(c.o.text),
      );
    fit(b, 780);
    return (t) => {
      s.style.clipPath = `circle(${pr(t, 0, 0.5, 'io') * 130}% at 50% 20%)`;
      put(G, {
        y: lerp(-600, 0, pr(t, 0.15, 0.65, 'back')) + wob(t, 7),
        ry: lerp(180, 0, pr(t, 0.15, 0.8)) + Math.sin(t * 1.4) * 14,
        p: 1300,
      });
      put(P, { y: lerp(120, 0, pr(t, 0.4, 0.75, 'back')), o: pr(t, 0.4, 0.52) });
      c.person({ y: dn * pr(t, 0, 0.4, 'io') * (1 - pr(t, c.D - 0.34, c.D - 0.04, 'io')) });
    };
  },
);
def(
  'backdrop-swap',
  {
    cat: 'mood',
    cue: 'new topic, new room',
    desc: 'A coloured studio backdrop rolls down behind you with a big soft word on it',
    opts: { text: 'FOCUS', color: '#2f5bff' },
  },
  (c) => {
    const s = c.scene(
        `background:linear-gradient(90deg,rgba(0,0,0,.2),transparent 14%,rgba(255,255,255,.12) 45%,transparent 72%,rgba(0,0,0,.24)),linear-gradient(${c.o.color},color-mix(in srgb,${c.o.color} 72%,#000))`,
      ),
      r = el(s, abs(-10, 1890, 1110, 60) + 'border-radius:30px;background:linear-gradient(#ddd,#777)'),
      w = el(
        s,
        abs(0, Math.max(60, c.fbox.top - 190), 1088) +
          `text-align:center;font:400 560px/1 ${F.tall};color:#fff;opacity:.94;white-space:nowrap`,
        esc(c.o.text),
      );
    fit(w, 1040, 620);
    return (t) => {
      const p = pr(t, 0, 0.42, 'back');
      put(s, { y: -1960 * (1 - Math.min(1.02, p)) });
      c.V.perFilter = 'contrast(1.06)';
    };
  },
);
def(
  'tight-type',
  {
    cat: 'statement',
    cue: 'strong line',
    desc: 'Tightly stacked lines of heavy type fill the lower half, each line the full width',
    opts: { text: 'ROKO MAT|BAS SHURU|KARO', color: '#ffffff', hl: '#ff4a1c', pick: '3' },
  },
  (c) => {
    const L = list(c.o.text),
      top0 = c.hasPerson ? c.fbox.chin + 70 : 420,
      mx = (1640 - top0) / L.length;
    const W = L.map((x, i) => {
      const d = el(
        c.front,
        abs(50, 0) +
          `font:400 300px/.98 ${F.tall};color:${i === c.o.pick - 1 ? c.o.hl : c.o.color};white-space:nowrap;letter-spacing:-4px;text-shadow:0 8px 40px rgba(0,0,0,.45);transform-origin:0 50%`,
        `<span>${esc(x)}</span>`,
      );
      let f = 300;
      const m = () => d.firstChild.getBoundingClientRect();
      f *= 980 / m().width;
      f = Math.min(f, mx / 0.98, 430);
      d.style.fontSize = f + 'px';
      d.h = f * 0.98;
      return d;
    });
    let y = top0;
    W.forEach((d) => {
      d.style.top = y + 'px';
      y += d.h;
    });
    return (t) =>
      W.forEach((d, i) => {
        const T = 0.03 + i * 0.15,
          p = pr(t, T, T + 0.22, 'out5');
        d.style.clipPath = `inset(${100 - 100 * p}% -20px 0 -20px)`;
        d.style.transform = `translateY(${(1 - p) * 70}px)`;
      });
  },
);
def(
  'word-hide-reveal',
  {
    cat: 'hook',
    cue: 'secret, raaz',
    desc: 'A torch beam sweeps the dark room and finds the big word hidden behind you',
    opts: { text: 'TRUTH', color: '#ffe9b0' },
  },
  (c) => {
    const w = el(
      c.behind,
      abs(0, Math.max(100, c.fbox.top - 170), 1080) +
        `text-align:center;font:400 380px/1 ${F.tall};color:${c.o.color};white-space:nowrap`,
      esc(c.o.text),
    );
    fit(w, 1040);
    const d = el(c.front, 'position:absolute;inset:0');
    return (t) => {
      const p = E.io(clamp((t - 0.1) / Math.min(1.5, c.D * 0.6))),
        a = pr(t, Math.min(1.7, c.D * 0.65), Math.min(2.1, c.D * 0.8), 'io'),
        x = lerp(-150, 1100, p) * (1 - a) + 540 * a,
        y = 330 + Math.sin(p * 5) * 130 * (1 - a) + a * 300,
        r = lerp(250, 1700, a);
      d.style.background = `radial-gradient(circle ${r}px at ${x}px ${y}px,transparent 55%,rgba(3,3,7,.9) 100%)`;
      d.style.opacity = pr(t, 0, 0.12);
    };
  },
);
