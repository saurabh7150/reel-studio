import { def } from '../engine.js';
import LAND from '../land.js';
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
  smooth,
  icon,
  num,
  typed,
  E,
} = K;
const TAU = Math.PI * 2;
async function three(c, layer, setup) {
  const T = await import('three'),
    { RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js');
  const r = new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
  r.setSize(1080, 1920);
  r.toneMapping = T.ACESFilmicToneMapping;
  r.shadowMap.enabled = true;
  r.shadowMap.type = T.PCFSoftShadowMap;
  layer.appendChild(r.domElement);
  const S = new T.Scene(),
    cam = new T.PerspectiveCamera(30, 1080 / 1920, 0.1, 100);
  cam.position.set(0, 0, 18);
  const pm = new T.PMREMGenerator(r);
  S.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  S.environmentIntensity = 0.6;
  const k = new T.DirectionalLight('#fff4e2', 2.6);
  k.position.set(5, 9, 9);
  k.castShadow = true;
  k.shadow.mapSize.set(1024, 1024);
  Object.assign(k.shadow.camera, { left: -7, right: 7, top: 9, bottom: -9 });
  S.add(k);
  const f = setup(T, S, cam);
  return (t) => {
    f(t);
    r.render(S, cam);
  };
}
const lazy = (p) => {
  let f;
  return async (...a) => {
    f = f || (await p());
    return f(...a);
  };
};

def(
  'alarm-clock',
  {
    cat: 'time',
    cue: 'late, on time, subah',
    desc: 'A 3D twin-bell alarm clock drops in, rings, then shoots off screen',
    opts: { color: '#e5342b', y: null },
  },
  (c) =>
    lazy(() =>
      three(c, c.front, (T, S) => {
        const G = new T.Group();
        S.add(G);
        const M = (col, m = 0, r = 0.32) =>
          new T.MeshPhysicalMaterial({
            color: col,
            metalness: m,
            roughness: r,
            clearcoat: 1,
            clearcoatRoughness: 0.15,
          });
        const red = M(c.o.color, 0, 0.4),
          chrome = M('#dfe3ea', 1, 0.16),
          dk = M('#17181c');
        const add = (g, m, x = 0, y = 0, z = 0, rx = 0, rz = 0, p = G) => {
          const q = new T.Mesh(g, m);
          q.position.set(x, y, z);
          q.rotation.set(rx, 0, rz);
          q.castShadow = q.receiveShadow = true;
          p.add(q);
          return q;
        };
        add(new T.CylinderGeometry(1.75, 1.75, 0.95, 72), red, 0, 0, 0, Math.PI / 2);
        add(new T.TorusGeometry(1.76, 0.2, 24, 90), red, 0, 0, 0.42);
        const cv = document.createElement('canvas');
        cv.width = cv.height = 768;
        const g = cv.getContext('2d');
        g.fillStyle = '#fffaf0';
        g.fillRect(0, 0, 768, 768);
        g.fillStyle = '#17181c';
        g.textAlign = 'center';
        g.textBaseline = 'middle';
        g.font = '800 84px Inter';
        for (let i = 1; i <= 12; i++) {
          const a = (i / 12) * TAU;
          g.fillText(i, 384 + Math.sin(a) * 286, 388 - Math.cos(a) * 286);
        }
        for (let i = 0; i < 60; i++) {
          const a = (i / 60) * TAU;
          g.save();
          g.translate(384, 384);
          g.rotate(a);
          g.fillRect(-(i % 5 ? 2 : 5), -368, i % 5 ? 4 : 10, i % 5 ? 16 : 26);
          g.restore();
        }
        const tx = new T.CanvasTexture(cv);
        tx.colorSpace = T.SRGBColorSpace;
        add(
          new T.CircleGeometry(1.58, 72),
          new T.MeshStandardMaterial({ map: tx, roughness: 0.6 }),
          0,
          0,
          0.49,
        );
        const hand = (w, h, z, m) => {
          const q = new T.Group();
          add(new T.BoxGeometry(w, h, 0.05), m, 0, h / 2 - 0.12, 0, 0, 0, q);
          q.position.z = z;
          G.add(q);
          return q;
        };
        const hh = hand(0.13, 0.85, 0.56, dk),
          mh = hand(0.09, 1.2, 0.62, dk),
          sh = hand(0.035, 1.3, 0.67, red);
        add(new T.SphereGeometry(0.12, 24, 16), chrome, 0, 0, 0.66);
        const bells = [-1, 1].map((s) => {
          const q = add(
            new T.SphereGeometry(0.72, 40, 20, 0, TAU, 0, Math.PI / 2),
            chrome,
            s * 1.08,
            1.72,
            0,
            0,
            -s * 0.55,
          );
          add(new T.CylinderGeometry(0.06, 0.06, 0.4), chrome, s * 0.98, 1.6, 0, 0, -s * 0.55);
          return q;
        });
        const ham = add(new T.CapsuleGeometry(0.13, 0.5), dk, 0, 2.12, 0);
        add(new T.TorusGeometry(0.55, 0.08, 16, 40, Math.PI), chrome, 0, 2.4, 0);
        for (const s of [-1, 1])
          add(new T.CapsuleGeometry(0.14, 0.6), chrome, s * 1.15, -1.72, 0, 0, s * 0.5);
        const f = c.fbox,
          Y = c.o.y ?? (c.hasPerson ? -2.35 : 0),
          end = Math.max(0.9, c.D - 0.55);
        return (t) => {
          const inn = pr(t, 0, 0.5, 'back'),
            out = pr(t, end, c.D, 'in'),
            ring = t > 0.45 && t < end ? 1 : 0,
            sk = ring * Math.sin(t * 95);
          G.position.set(
            sk * 0.07 + out * 7,
            lerp(-9, Y, inn) + out * 8 + Math.abs(Math.sin(t * 22)) * ring * 0.1,
            0,
          );
          G.rotation.set(0.1, -0.38 + pr(t, 0, 0.6) * 0.25 + out * 1.6, sk * 0.05 - out * 0.7);
          G.scale.setScalar(1.02);
          hh.rotation.z = (-TAU * 7) / 12;
          mh.rotation.z = -t * 0.1;
          sh.rotation.z = (-Math.floor(t * 4) / 60) * TAU;
          ham.rotation.z = sk * 0.5;
          bells.forEach((b, i) => (b.rotation.z = (i ? -0.55 : 0.55) + sk * 0.06));
        };
      }),
    ),
);

def(
  'money-bars-3d',
  {
    cat: 'money',
    cue: 'costs, kharcha',
    desc: '3D bars rise one by one, each with its cost on top',
    opts: {
      items: 'Rent::₹18,000|Travel::₹6,500|Food::₹9,000|Shopping::₹22,000',
      color: '#1fb36a',
      top: '#ff5a3c',
    },
  },
  (c) => {
    const it = list(c.o.items).map((x) => x.split('::')),
      v = it.map((x) => parseFloat((x[1] || '1').replace(/[^\d.]/g, '')) || 1),
      mx = Math.max(...v),
      n = it.length;
    const lab = it.map((x) => {
      const d = el(
        c.front,
        abs(0, 0, 300) +
          `text-align:center;font:800 50px ${F.mont};color:#fff;text-shadow:0 4px 22px rgba(0,0,0,.75);white-space:nowrap`,
      );
      d.n = el(d, '', x[1]);
      el(d, `font:700 34px ${F.mont};opacity:.92`, esc(x[0]));
      return d;
    });
    return lazy(() =>
      three(c, el(c.front, 'position:absolute;inset:0;z-index:-1'), (T, S, cam) => {
        const base = c.hasPerson ? -4.1 : -3.2,
          W = 5.1 / n;
        cam.position.set(0, 1.2, 18);
        cam.lookAt(0, 0, 0);
        const bars = v.map((x, i) => {
          const h = 0.7 + (x / mx) * (c.hasPerson ? 2.6 : 4.6),
            m = new T.MeshPhysicalMaterial({
              color: x === mx ? c.o.top : c.o.color,
              roughness: 0.25,
              clearcoat: 1,
              metalness: 0.05,
            });
          const b = new T.Mesh(new T.BoxGeometry(W * 0.68, 1, W * 0.68), m);
          b.castShadow = b.receiveShadow = true;
          S.add(b);
          b.h = h;
          b.position.x = (i - (n - 1) / 2) * W;
          b.rotation.y = 0.5;
          return b;
        });
        const fl = new T.Mesh(new T.PlaneGeometry(30, 14), new T.ShadowMaterial({ opacity: 0.35 }));
        fl.rotation.x = -Math.PI / 2;
        fl.position.y = base;
        fl.receiveShadow = true;
        S.add(fl);
        return (t) =>
          bars.forEach((b, i) => {
            const p = pr(t, 0.08 + i * 0.16, 0.6 + i * 0.16, 'back'),
              h = Math.max(0.01, b.h * p);
            b.scale.y = h;
            b.position.y = base + h / 2;
            b.rotation.y = 0.5 + pr(t, 0, c.D) * 0.18;
            const q = new T.Vector3(b.position.x, base + h, 0).project(cam);
            put(lab[i], {
              x: (q.x + 1) * 540 - 150,
              y: (1 - q.y) * 960 - 175,
              o: pr(t, 0.3 + i * 0.16, 0.5 + i * 0.16),
            });
            lab[i].n.textContent = count(it[i][1] || '', pr(t, 0.1 + i * 0.16, 0.75 + i * 0.16));
          });
      }),
    );
  },
);

function chart(p, P, { w, h, color = '#2ee58a', fill = true, sw = 12 }) {
  const id = 'g' + Math.abs((P[1][1] * 97 + w) | 0) + color.slice(1);
  const s = svg(
    p,
    w,
    h,
    `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${color}" stop-opacity=".5"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient><clipPath id="${id}c"><rect x="0" y="-40" width="0" height="${h + 80}"/></clipPath></defs><path d="${smooth(P)} L${P.at(-1)[0]} ${h} L${P[0][0]} ${h}Z" fill="${fill ? `url(#${id})` : 'none'}" clip-path="url(#${id}c)"/><path d="${smooth(P)}" fill="none" stroke="${color}" stroke-width="${sw}" stroke-linecap="round"/><circle r="17" fill="#fff" stroke="${color}" stroke-width="9"/>`,
  );
  const L = s.querySelectorAll(':scope>path')[1],
    R = s.querySelector('clipPath rect'),
    C = s.querySelector('circle');
  return (q) => {
    draw(L, q);
    const a = pointOn(L, q);
    R.setAttribute('width', a.x);
    C.setAttribute('cx', a.x);
    C.setAttribute('cy', a.y);
    C.style.opacity = q > 0.01 ? 1 : 0;
    return a;
  };
}
const climb = (w, h, n = 9, r = () => 0.5) =>
  Array.from({ length: n }, (_, i) => [
    (i / (n - 1)) * w,
    h * (0.94 - 0.86 * Math.pow(i / (n - 1), 1.7)) + (i && i < n - 1 ? (r() - 0.5) * h * 0.13 : 0),
  ]);
const bars = ['#7c5cff', '#2ee58a', '#ffb020', '#ff5a7a', '#35b6ff'];
def(
  'growth-graph',
  {
    cat: 'growth',
    cue: 'from X to Y, badh gaya',
    desc: 'Dark card: line climbs from the first number to the last while the counter runs',
    opts: { from: '2', to: '14', label: 'Your label', color: '#2ee58a', ticks: 'Start|Now' },
  },
  (c) => {
    const h = 560,
      y = c.y(h),
      B = el(c.front, abs(70, y, 940, h) + dark(50) + 'padding:44px 54px');
    el(B, `font:600 34px ${F.sans};color:#a7abb8`, esc(c.o.label));
    const n = el(B, `font:800 118px/1.15 ${F.mont};color:#fff;letter-spacing:-4px`);
    const w = 832,
      k = svg(
        B,
        w,
        270,
        [0, 1, 2, 3]
          .map((i) => `<path d="M0 ${i * 78 + 8}H${w}" stroke="#fff" stroke-opacity=".09" stroke-width="2"/>`)
          .join(''),
        'left:54px;top:228px',
      );
    const f = chart(k.parentNode, climb(w, 260, 9, c.r), { w, h: 262, color: c.o.color });
    const T = list(c.o.ticks);
    el(
      B,
      abs(54, h - 56, w) + `display:flex;justify-content:space-between;font:600 26px ${F.sans};color:#7d8290`,
      T.map((x) => `<span>${esc(x)}</span>`).join(''),
    );
    return (t) => {
      const p = pr(t, 0.25, Math.min(1.7, c.D * 0.7), 'io');
      put(B, { y: lerp(180, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.2) });
      n.textContent = count(c.o.to, p, c.o.from);
      f(p);
    };
  },
);
def(
  'graph-peak',
  {
    cat: 'growth',
    cue: 'highest, sabse zyada',
    desc: 'The camera rides the line up and lands on the peak label',
    opts: { to: '₹10 lakh', label: 'highest point', color: '#ffcf33', bg: '#0b1020' },
  },
  (c) => {
    const S = el(
      c.front,
      'position:absolute;inset:0;background:radial-gradient(circle at 60% 30%,#1b2a55,' + c.o.bg + ' 65%)',
    );
    const G = el(S, abs(0, 0, 1080, 1920) + 'transform-origin:0 0');
    svg(
      G,
      1080,
      1920,
      Array.from(
        { length: 13 },
        (_, i) =>
          `<path d="M0 ${i * 160}H1080M${i * 160} 0V1920" stroke="#fff" stroke-opacity=".06" stroke-width="2"/>`,
      ).join(''),
    );
    const P = climb(860, 1000, 10, c.r).map((q) => [q[0] + 90, q[1] + 420]);
    const f = chart(G, P, { w: 1080, h: 1560, color: c.o.color, sw: 14 });
    const L = el(c.front, abs(90, 760, 900) + `text-align:center;color:#fff;`);
    const a = el(L, `font:800 190px/1 ${F.mont};letter-spacing:-7px;white-space:nowrap`, esc(c.o.to));
    fit(a, 900);
    el(L, `font:500 54px ${F.sans};color:${c.o.color};margin-top:26px`, esc(c.o.label));
    return (t) => {
      const T = Math.min(1.5, c.D * 0.6),
        p = pr(t, 0.1, T, 'io'),
        a = f(p),
        z = lerp(1.15, 2.5, pr(t, 0.2, T + 0.2, 'io'));
      const cx = lerp(540, 540, 1),
        cy = lerp(1000, 560, p);
      put(G, { s: z, x: cx - a.x * z, y: cy - a.y * z });
      put(S, { o: pr(t, 0, 0.2) });
      put(L, {
        y: lerp(80, 0, pr(t, T, T + 0.4, 'back')),
        s: lerp(0.7, 1, pr(t, T, T + 0.4, 'back')),
        o: pr(t, T, T + 0.15),
      });
    };
  },
);
def(
  'milestone-counter',
  {
    cat: 'number',
    cue: 'crossed, paar',
    desc: 'Odometer digits roll up; at the milestone the frame flashes and dots burst',
    opts: { to: '1,00,000', label: 'crossed', color: '#ffd23f' },
  },
  (c) => {
    const y = c.y(330),
      B = el(c.front, abs(0, y, 1080) + 'text-align:center');
    const row = el(
      B,
      `display:inline-flex;font:800 176px/200px ${F.mont};color:#fff;height:200px;letter-spacing:-4px;text-shadow:0 10px 50px rgba(0,0,0,.5)`,
    );
    const col = [...String(c.o.to)]
      .map((ch) => {
        if (!/\d/.test(ch)) return el(row, 'white-space:pre', esc(ch), 'span') && null;
        const w = el(row, 'height:200px;overflow:hidden;display:inline-block');
        const s = el(
          w,
          '',
          Array.from({ length: 41 }, (_, i) => `<div style="height:200px">${i % 10}</div>`).join(''),
        );
        s.d = +ch;
        return s;
      })
      .filter(Boolean);
    fit(row, 980);
    const lb = el(
      B,
      `display:inline-block;margin-top:20px;padding:14px 44px;border-radius:99px;background:${c.o.color};color:#15130a;font:800 50px ${F.mont}`,
      esc(c.o.label),
    );
    const sc = parseFloat(getComputedStyle(row).fontSize) / 176;
    row.style.transform = 'none';
    const dots = Array.from({ length: 44 }, () => {
      const d = el(
        c.front,
        abs(540, y + 130, 18, 18) +
          `border-radius:50%;background:${[c.o.color, '#fff', '#ff5a7a', '#35b6ff'][(c.r() * 4) | 0]}`,
      );
      d.a = c.r() * TAU;
      d.v = 260 + c.r() * 620;
      return d;
    });
    const T = Math.min(1.3, c.D * 0.55);
    return (t) => {
      col.forEach((s, i) => {
        const p = pr(t, 0.05, T - (col.length - 1 - i) * 0.03, 'io');
        put(s, { y: -(20 + s.d) * 200 * p + 0 });
      });
      put(row, { s: 1 + 0.12 * Math.sin(clamp((t - T) / 0.35) * Math.PI), o: pr(t, 0, 0.15) });
      put(lb, { s: pr(t, T, T + 0.35, 'back'), o: t > T ? 1 : 0 });
      dots.forEach((d) => {
        const p = pr(t, T, T + 1, 'out');
        put(d, {
          x: Math.cos(d.a) * d.v * p,
          y: Math.sin(d.a) * d.v * p * 0.9 + p * p * 160,
          s: 1 - p,
          o: t > T ? 1 : 0,
        });
      });
    };
  },
);
def(
  'tile-tunnel',
  {
    cat: 'number',
    cue: 'so many, hazaaron',
    desc: 'Fly through a tunnel of your pictures while a counter races',
    opts: { to: '1,000', label: 'reels later' },
  },
  (c) => {
    const S = el(c.front, 'position:absolute;inset:0;background:#07080c;perspective:900px;overflow:hidden');
    const N = 44,
      t0 = Array.from({ length: N }, (_, i) => {
        const d = c.pic(
          S,
          i,
          abs(540 - 150, 960 - 200, 300, 400) +
            'border-radius:26px;box-shadow:0 0 0 2px rgba(255,255,255,.15)',
        );
        d.a = i * 2.399;
        d.z = i / N;
        return d;
      });
    el(
      S,
      'position:absolute;inset:0;background:radial-gradient(circle,rgba(7,8,12,.88) 12%,transparent 45%,rgba(7,8,12,.6))',
    );
    const n = el(
      S,
      abs(0, 800, 1080) + `text-align:center;font:800 230px/1 ${F.mont};letter-spacing:-9px;color:#fff`,
      c.o.to,
    );
    fit(n, 900);
    const l = el(
      S,
      abs(0, 1040, 1080) + `text-align:center;font:italic 400 90px ${F.ital};color:#fff`,
      esc(c.o.label),
    );
    return (t) => {
      t0.forEach((d) => {
        const z = (d.z + t * 0.32 + pr(t, 0, 0.8) * 0.2) % 1;
        const Z = lerp(-3600, 820, z);
        put(d, {
          x: Math.cos(d.a) * 620,
          y: Math.sin(d.a) * 820,
          z: Z,
          r: Math.cos(d.a) * 12,
          o: clamp(z * 3) * clamp((1 - z) * 9),
        });
        d.style.zIndex = Math.round(z * 100);
      });
      S.lastChild.style.zIndex = n.style.zIndex = S.children[N].style.zIndex = 200;
      n.textContent = count(c.o.to, pr(t, 0.1, Math.min(1.8, c.D * 0.75), 'io'));
      put(l, { y: lerp(40, 0, pr(t, 0.5, 0.9)), o: pr(t, 0.5, 0.8) });
      put(S, { o: pr(t, 0, 0.15) });
    };
  },
);
def(
  'bento',
  {
    cat: 'proof',
    cue: 'results, stats',
    desc: 'A grid of rounded tiles pops in: number, ring, bars and a picture',
    opts: { items: '12 reels::this month|59%::done|7 days::time', title: 'At a glance', accent: '#5b5bff' },
  },
  (c) => {
    const I = list(c.o.items).map((x) => x.split('::')),
      H = 760,
      y = c.y(H),
      G = el(c.front, abs(60, y, 960, H)),
      B = (x, yy, w, h, bg, col = '#111') => {
        const d = el(
          G,
          abs(x, yy, w, h) +
            `border-radius:46px;background:${bg};color:${col};overflow:hidden;box-shadow:0 26px 60px rgba(0,0,0,.28)`,
        );
        return d;
      };
    const a = B(0, 0, 600, 370, '#fff'),
      b = B(624, 0, 336, 370, c.o.accent, '#fff'),
      d = B(0, 394, 336, 366, '#101116', '#fff'),
      e = B(360, 394, 600, 366, '#f1ede4');
    const t1 = [a, b, d, e];
    const big = (p, s, sub, sz) => {
      const n = el(
        p,
        abs(40, p === a ? 96 : 200, 520) +
          `font:800 ${sz}px/1 ${F.mont};letter-spacing:-4px;white-space:nowrap`,
        esc(s),
      );
      fit(n, p.offsetWidth - 80);
      el(p, abs(42, p.offsetHeight - 84, 500) + `font:600 34px ${F.sans};opacity:.7`, esc(sub));
      n.v = s;
      return n;
    };
    el(a, abs(42, 38) + `font:700 34px ${F.sans};color:${c.o.accent}`, esc(c.o.title));
    const n1 = big(a, I[0]?.[0] || '', I[0]?.[1] || '', 150);
    const pct = parseFloat(I[1]?.[0]) || 60,
      rg = svg(
        b,
        336,
        336,
        `<circle cx="168" cy="150" r="96" stroke="#fff" stroke-opacity=".22" stroke-width="26" fill="none"/><path d="M168 54a96 96 0 1 1 0 192a96 96 0 1 1 0-192" stroke="#fff" stroke-width="26" stroke-linecap="round" fill="none"/>`,
      );
    const rt = el(b, abs(0, 122, 336) + `text-align:center;font:800 54px/1 ${F.mont}`, esc(I[1]?.[0] || ''));
    el(b, abs(0, 292, 336) + `text-align:center;font:600 34px ${F.sans}`, esc(I[1]?.[1] || ''));
    const bs = Array.from({ length: 5 }, (_, i) =>
      el(
        d,
        abs(42 + i * 52, 40, 34, 200) +
          `border-radius:12px;background:${i === 4 ? '#2ee58a' : '#3a3c48'};transform-origin:50% 100%`,
      ),
    );
    const n3 = el(d, abs(42, 262, 280) + `font:800 50px ${F.mont};white-space:nowrap`, esc(I[2]?.[0] || ''));
    fit(n3, 250);
    el(d, abs(42, 318) + `font:600 26px ${F.sans};opacity:.6`, esc(I[2]?.[1] || ''));
    const pc = c.pic(e, 0, 'position:absolute;inset:0');
    return (t) => {
      t1.forEach((q, i) =>
        put(q, {
          s: pr(t, i * 0.09, 0.42 + i * 0.09, 'back'),
          y: lerp(90, 0, pr(t, i * 0.09, 0.4 + i * 0.09)),
          o: pr(t, i * 0.09, 0.12 + i * 0.09),
        }),
      );
      n1.textContent = count(n1.v, pr(t, 0.2, 1.1));
      draw(rg.querySelectorAll('path')[0], pr(t, 0.3, 1.2) * clamp(pct / 100));
      rt.textContent = count(I[1]?.[0] || '', pr(t, 0.3, 1.2));
      bs.forEach((q, i) => {
        q.style.transform = `scaleY(${pr(t, 0.35 + i * 0.07, 0.8 + i * 0.07, 'back') * (0.3 + i * 0.17)})`;
      });
      put(pc, { s: 1.15 - t * 0.03 });
    };
  },
);
def(
  'mission-dots',
  {
    cat: 'number',
    cue: 'mission, goal, X out of Y',
    desc: 'A stamp lands, then a field of dots fills to show how far along you are',
    opts: { text: 'MISSION', done: '38', total: '100', label: 'days done', color: '#ff4b2e' },
  },
  (c) => {
    const N = Math.min(200, +c.o.total || 100),
      dn = +c.o.done || 0,
      cl = N > 120 ? 20 : N > 60 ? 15 : 10,
      rw = Math.ceil(N / cl),
      g = Math.min(860 / cl, 66),
      H = rw * g + 330,
      y = c.y(H),
      B = el(c.front, abs(70, y, 940, H) + light(50) + `background:#f6f2e8 ${K.tex('paper', '#f6f2e8')}`);
    const s = el(
      B,
      abs(44, 40) +
        `border:9px solid ${c.o.color};color:${c.o.color};font:400 92px/1 ${F.tall};padding:16px 30px;border-radius:14px;letter-spacing:5px`,
      esc(c.o.text),
    );
    const n = el(B, abs(520, 40, 376) + `text-align:right;font:800 104px/1 ${F.mont};color:#16161a`);
    el(B, abs(520, 150, 376) + `text-align:right;font:600 34px ${F.sans};color:#77736a`, esc(c.o.label));
    const D = Array.from({ length: N }, (_, i) =>
      el(
        B,
        abs(470 - (cl * g) / 2 + (i % cl) * g + g * 0.14, 240 + ((i / cl) | 0) * g, g * 0.72, g * 0.72) +
          'border-radius:50%;background:#dcd6c8',
      ),
    );
    return (t) => {
      put(B, { y: lerp(200, 0, pr(t, 0, 0.35, 'back')), o: pr(t, 0, 0.15) });
      const k = pr(t, 0.3, 0.5, 'in');
      put(s, { s: lerp(3, 1, k), r: -6, o: t > 0.3 ? 1 : 0 });
      const q = Math.round(dn * pr(t, 0.55, Math.min(1.7, c.D * 0.75), 'io'));
      n.textContent = q + '/' + N;
      D.forEach((d, i) => {
        const on = i < q;
        d.style.background = on ? c.o.color : '#dcd6c8';
        d.style.transform = `scale(${i === q - 1 && q < dn ? 1.45 : 1})`;
      });
    };
  },
);
def(
  'month-flip',
  {
    cat: 'time',
    cue: 'hours, days, ghante',
    desc: 'Split-flap board flips down to the time you name',
    opts: { num: '48', text: 'HOURS', sub: '' },
  },
  (c) => {
    const y = c.hasPerson ? c.y(420) : 720,
      B = el(c.front, abs(0, y, 1080) + 'text-align:center');
    const mk = (s, w, h, f) => {
      const r = el(B, 'display:flex;justify-content:center;gap:14px;margin-bottom:16px');
      return [...s].map((ch) => {
        const d = el(
          r,
          `width:${w}px;height:${h}px;position:relative;border-radius:18px;background:linear-gradient(#2b2d33,#17181c 49.500%,#000 49.500%,#000 50.500%,#202227 50.500%,#131417);box-shadow:0 18px 40px rgba(0,0,0,.5),inset 0 2px 0 rgba(255,255,255,.18);font:400 ${f}px/${h + f * 0.08}px ${F.bebas};color:#fdf7e6;overflow:hidden`,
        );
        d.t = el(d, 'position:absolute;inset:0;text-align:center');
        el(d, `position:absolute;left:0;right:0;top:50%;height:3px;background:#000`);
        d.f = el(
          d,
          'position:absolute;left:0;right:0;top:0;height:50%;background:linear-gradient(#3a3c44,#1c1d22);transform-origin:50% 100%',
        );
        d.ch = ch;
        return d;
      });
    };
    const A = [
      ...mk(String(c.o.num), 230, 270, 270),
      ...mk(c.o.text, Math.min(120, 900 / c.o.text.length), 140, 120),
    ];
    if (c.o.sub) el(B, `font:600 44px ${F.sans};color:#fff;text-shadow:0 3px 20px #000`, esc(c.o.sub));
    const G = 'ABCDEFGHJKLMNPRSTUVWXYZ0123456789';
    return (t) => {
      put(B, { y: lerp(120, 0, pr(t, 0, 0.35)), o: pr(t, 0, 0.18) });
      A.forEach((d, i) => {
        const T = 0.35 + i * 0.09,
          k = Math.floor(t * 16),
          run = t < T;
        const dig = /\d/.test(d.ch);
        d.t.textContent = run ? (dig ? String((k * 7 + i * 3) % 10) : G[(k * 5 + i * 7) % 23]) : d.ch;
        const p = run ? (t * 16) % 1 : 1;
        d.f.style.transform = `rotateX(${-90 * p}deg)`;
        d.f.style.opacity = run ? 1 - p : 0;
      });
    };
  },
);
const DAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];
def(
  'week-cancelled',
  {
    cat: 'time',
    cue: 'never, cancel, nahi',
    desc: 'A full week of blocks fills in, then a red CANCELLED stamp wipes it out',
    opts: {
      items: 'Status call|Paperwork|Follow-up call|Waiting|Meeting|Photocopies|Waiting',
      text: 'CANCELLED',
      color: '#e3202b',
    },
  },
  (c) => {
    const H = 720,
      y = c.y(H),
      B = el(c.front, abs(50, y, 980, H) + light(40) + 'overflow:hidden'),
      I = list(c.o.items),
      cs = ['#4f8cff', '#ff9f43', '#2bbf7a', '#a26bff', '#ff6b81', '#22b8cf', '#f4b400'];
    DAYS.forEach((d, i) => {
      el(
        B,
        abs(i * 140, 0, 140, 84) +
          `text-align:center;font:700 30px/84px ${F.sans};color:#8a8d98;border-bottom:2px solid #eceef3;${i ? 'border-left:2px solid #eceef3' : ''}`,
        d,
      );
      if (i) el(B, abs(i * 140, 84, 2, H) + 'background:#eceef3');
    });
    const b = Array.from({ length: 12 }, (_, i) => {
      const d = el(
        B,
        abs(((i * 3) % 7) * 140 + 8, 100 + ((i * 5) % 4) * 152, 124, 134) +
          `border-radius:16px;background:${cs[i % 7]};color:#fff;font:700 24px/1.15 ${F.sans};padding:14px 11px;overflow-wrap:anywhere`,
        esc(I[i % I.length]),
      );
      return d;
    });
    const T = Math.min(1.25, c.D * 0.5);
    const s = el(
      B,
      abs(40, H / 2 - 120, 900, 240) +
        `border:18px solid ${c.o.color};border-radius:26px;background:rgba(255,255,255,.82);text-align:center;color:${c.o.color};font:400 180px/212px ${F.tall};letter-spacing:4px;white-space:nowrap`,
      esc(c.o.text),
    );
    fit(s, 820);
    return (t) => {
      const hit = t > T ? Math.exp(-(t - T) * 9) * Math.sin((t - T) * 70) * 16 : 0;
      put(B, { y: lerp(240, 0, pr(t, 0, 0.4, 'back')) + hit, x: hit * 0.6, o: pr(t, 0, 0.15), r: 0 });
      b.forEach((d, i) => {
        put(d, { s: pr(t, 0.18 + i * 0.06, 0.42 + i * 0.06, 'back') });
        d.style.filter = `grayscale(${pr(t, T, T + 0.2)})`;
        d.style.opacity = 1 - pr(t, T, T + 0.2) * 0.45;
      });
      put(s, {
        s: lerp(2.6, 1, pr(t, T - 0.12, T + 0.05, 'in')),
        r: -9,
        o: t > T - 0.12 ? pr(t, T - 0.12, T) : 0,
      });
    };
  },
);
def(
  'calendar-week',
  {
    cat: 'time',
    cue: 'this week, is hafte',
    desc: 'A desktop week view fills with events; the one you name is picked out by a cursor',
    opts: { items: 'Plan|Shoot|Edit|Review|Post', pick: 'Post', month: 'This week' },
  },
  (c) => {
    const H = 660,
      y = c.y(H),
      B = K.win(c.front, 40, y, 1000, H, { title: c.o.month, th: 'light' }),
      I = list(c.o.items);
    for (let i = 0; i < 5; i++) {
      el(
        B.body,
        abs(80 + i * 184, 0, 184, 66) +
          `text-align:center;font:700 28px/66px ${F.sans};color:#666b78;border-left:2px solid #edeff4;border-bottom:2px solid #edeff4`,
        DAYS[i],
      );
      el(B.body, abs(80 + i * 184, 66, 2, H) + 'background:#edeff4');
    }
    for (let j = 0; j < 5; j++) {
      el(B.body, abs(0, 66 + j * 106, 1000, 2) + 'background:#edeff4');
      el(B.body, abs(8, 74 + j * 106) + `font:500 22px ${F.sans};color:#a4a8b4`, (9 + j * 2) % 12 || 12);
    }
    const cs = ['#4f8cff', '#ff9f43', '#2bbf7a', '#a26bff', '#ff5c7a'];
    let pk;
    const ev = I.map((x, i) => {
      const d = el(
        B.body,
        abs(80 + (i % 5) * 184 + 8, 80 + ((i * 3 + 1) % 4) * 106, 168, 122) +
          `border-radius:16px;background:${cs[i % 5]}22;border-left:9px solid ${cs[i % 5]};color:#1c2030;font:700 30px ${F.sans};padding:14px;overflow:hidden`,
        esc(x),
      );
      if (x === c.o.pick) pk = [d, i];
      return d;
    });
    pk = pk || [ev.at(-1), ev.length - 1];
    const q = cursor2(B.body),
      T = Math.min(1.1, c.D * 0.5),
      px = 80 + (pk[1] % 5) * 184 + 110,
      py = 80 + ((pk[1] * 3 + 1) % 4) * 106 + 70;
    return (t) => {
      put(B, { y: lerp(240, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.15) });
      ev.forEach((d, i) => put(d, { s: pr(t, 0.2 + i * 0.1, 0.5 + i * 0.1, 'back') }));
      const m = pr(t, T - 0.5, T, 'io');
      put(q, { x: lerp(900, px, m), y: lerp(560, py, m), s: t > T && t < T + 0.12 ? 0.8 : 1 });
      if (t > T) {
        pk[0].style.background = cs[pk[1] % 5];
        pk[0].style.color = '#fff';
        put(pk[0], { s: 1 + 0.13 * pr(t, T, T + 0.3, 'back') });
        pk[0].style.zIndex = 4;
      }
    };
  },
);
const cursor2 = (p) => K.cursor(p, 72);
def(
  'calendar-day',
  {
    cat: 'time',
    cue: 'my day, aaj',
    desc: 'A phone rises showing the day plan; a red now-line slides down the hours',
    opts: { items: '9:00::Wake up late|11:00::Write the hook|2:00::Film it|5:00::Done', title: 'Today' },
  },
  (c) => {
    const w = 560,
      x = c.hasPerson ? 470 : 260,
      P = K.phone(c.front, x, c.hasPerson ? c.fbox.chin + 50 : 380, w),
      s = P.scr;
    el(s, abs(38, 90) + `font:800 62px ${F.sans};color:#111`, esc(c.o.title));
    const I = list(c.o.items).map((z) => z.split('::')),
      cs = ['#4f8cff', '#ff9f43', '#a26bff', '#2bbf7a', '#ff5c7a'];
    const R = I.map((z, i) => {
      el(s, abs(34, 196 + i * 158) + `font:600 24px ${F.sans};color:#9a9daa`, esc(z[0]));
      el(s, abs(120, 212 + i * 158, 420, 2) + 'background:#eceef3');
      return el(
        s,
        abs(120, 224 + i * 158, 390, 124) +
          `border-radius:20px;background:${cs[i % 5]};color:#fff;font:700 33px/1.15 ${F.sans};padding:20px`,
        esc(z[1] || ''),
      );
    });
    const L = el(
      s,
      abs(100, 200, 430, 5) + 'background:#ff3b30;border-radius:9px;z-index:5',
      '<i style="position:absolute;left:-9px;top:-8px;width:21px;height:21px;border-radius:50%;background:#ff3b30"></i>',
    );
    return (t) => {
      put(P, { y: lerp(1200, 0, pr(t, 0, 0.55, 'out5')), r: lerp(14, c.hasPerson ? 4 : 0, pr(t, 0, 0.6)) });
      R.forEach((d, i) =>
        put(d, {
          x: lerp(260, 0, pr(t, 0.35 + i * 0.12, 0.7 + i * 0.12)),
          o: pr(t, 0.35 + i * 0.12, 0.6 + i * 0.12),
        }),
      );
      put(L, { y: pr(t, 0.6, c.D - 0.2, 'io') * (I.length * 158 - 30) });
    };
  },
);
def(
  'right-now',
  {
    cat: 'time',
    cue: 'right now, abhi',
    desc: 'The word sits behind you with a live clock ticking under it',
    opts: { text: 'RIGHT NOW', color: '#ff3b30', clock: '12:00:00' },
  },
  (c) => {
    const f = c.fbox,
      w = el(
        c.behind,
        abs(20, Math.max(110, f.top - 190), 1040) +
          `text-align:center;font:400 330px/1 ${F.tall};color:#fff;white-space:nowrap`,
        esc(c.o.text),
      );
    fit(w, 1040);
    const y = c.y(130),
      P = el(
        c.front,
        abs(270, y, 540, 130) +
          dark(70) +
          `display:flex;align-items:center;justify-content:center;gap:26px;font:700 66px ${F.mono};color:#fff`,
      );
    const d = el(P, `width:30px;height:30px;border-radius:50%;background:${c.o.color}`),
      k = el(P);
    const [a, b, s] = c.o.clock.split(':').map(Number);
    return (t) => {
      w.style.color = Math.floor(t * 4) % 2 && t < 0.8 ? c.o.color : '#fff';
      put(w, { y: lerp(150, 0, pr(t, 0, 0.35, 'back')), s: 1 + t * 0.015, o: pr(t, 0, 0.1) });
      put(P, { s: pr(t, 0.25, 0.6, 'back') });
      d.style.opacity = 0.35 + 0.65 * Math.abs(Math.cos(t * 4));
      const q = a * 3600 + b * 60 + s + Math.floor(t);
      k.textContent = [(q / 3600) % 24, (q / 60) % 60, q % 60]
        .map((v) => String(v | 0).padStart(2, '0'))
        .join(':');
    };
  },
);
def(
  'globe-flight',
  {
    cat: 'travel',
    cue: 'flew, travelled, abroad',
    desc: 'A dotted globe turns while a glowing route arcs from one place to the other',
    opts: { from: 'Delhi::28.6,77.2', to: 'Mumbai::19.0,72.8', color: '#ffb020', bg: '#070b16' },
  },
  (c) => {
    const S = el(
        c.front,
        `position:absolute;inset:0;background:radial-gradient(circle at 50% 45%,#13244a,${c.o.bg} 62%)`,
      ),
      cv = el(S, 'position:absolute;inset:0', '', 'canvas');
    cv.width = 1080;
    cv.height = 1920;
    const g = cv.getContext('2d');
    const P = (s) => {
        const [n, q] = s.split('::');
        const [a, b] = (q || '0,0').split(',').map(Number);
        return { n, a: a / 57.3, b: b / 57.3 };
      },
      A = P(c.o.from),
      B = P(c.o.to),
      v = (p) => [Math.cos(p.a) * Math.sin(p.b), Math.sin(p.a), Math.cos(p.a) * Math.cos(p.b)];
    const a = v(A),
      b = v(B),
      om = Math.acos(clamp(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1)) || 0.01,
      sl = (p) => {
        const s = Math.sin(om);
        return a.map((x, i) => (Math.sin((1 - p) * om) * x + Math.sin(p * om) * b[i]) / s);
      };
    const D = LAND;
    const n1 = el(
      S,
      abs(0, 1490, 1080) + `text-align:center;font:800 92px ${F.mont};color:#fff;white-space:nowrap`,
      `${esc(A.n)} <span style="color:${c.o.color}">→</span> <span>${esc(B.n)}</span>`,
    );
    fit(n1, 960);
    const e2 = n1.lastChild;
    return (t) => {
      const p = pr(t, 0.35, Math.min(1.9, c.D * 0.75), 'io'),
        m = sl(0.15 + p * 0.7),
        lon = Math.atan2(m[0], m[2]) + lerp(-1.1, 0, pr(t, 0, 1)),
        lat = Math.asin(m[1]) * 0.8,
        z = (om < 0.5 ? 1.9 : 1.25) * lerp(0.75, 1, pr(t, 0, 1)),
        R = 430 * z,
        cx = 540,
        cy = 850,
        cl = Math.cos(lon),
        s1 = Math.sin(lon),
        cb = Math.cos(lat),
        sb = Math.sin(lat);
      const X = (q, h = 1) => {
        const x = q[0] * cl - q[2] * s1,
          zz = q[0] * s1 + q[2] * cl,
          y = q[1] * cb - zz * sb,
          w = q[1] * sb + zz * cb;
        return [cx + x * R * h, cy - y * R * h, w];
      };
      g.clearRect(0, 0, 1080, 1920);
      const gr = g.createRadialGradient(cx - R * 0.3, cy - R * 0.4, R * 0.1, cx, cy, R);
      gr.addColorStop(0, '#1d3a78');
      gr.addColorStop(1, '#0a142c');
      g.fillStyle = gr;
      g.shadowColor = '#4c8dff';
      g.shadowBlur = 90;
      g.beginPath();
      g.arc(cx, cy, R, 0, TAU);
      g.fill();
      g.shadowBlur = 0;
      for (const d of D) {
        const q = X([Math.cos(d[0]) * Math.sin(d[1]), Math.sin(d[0]), Math.cos(d[0]) * Math.cos(d[1])]);
        if (q[2] < 0) continue;
        g.fillStyle = d[2] ? `rgba(150,205,255,${0.35 + 0.65 * q[2]})` : `rgba(120,160,230,${0.13 * q[2]})`;
        g.beginPath();
        g.arc(q[0], q[1], (d[2] ? 4.7 : 2.6) * z * (0.45 + 0.55 * q[2]), 0, TAU);
        g.fill();
      }
      const H = Math.max(0.06, om * 0.22);
      g.lineCap = 'round';
      g.strokeStyle = c.o.color;
      g.shadowColor = c.o.color;
      g.shadowBlur = 30;
      g.lineWidth = 11;
      g.beginPath();
      for (let i = 0; i <= 60 * p; i++) {
        const k = i / 60,
          q = X(sl(k), 1 + H * Math.sin(k * Math.PI));
        i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]);
      }
      g.stroke();
      for (const [q, on] of [
        [X(a), 1],
        [X(b), p > 0.97],
      ]) {
        if (!on) continue;
        g.fillStyle = '#fff';
        g.beginPath();
        g.arc(q[0], q[1], 15, 0, TAU);
        g.fill();
        g.lineWidth = 5;
        g.globalAlpha = 1 - ((t * 1.4) % 1);
        g.beginPath();
        g.arc(q[0], q[1], 15 + ((t * 1.4) % 1) * 62, 0, TAU);
        g.stroke();
        g.globalAlpha = 1;
      }
      const h = X(sl(p), 1 + H * Math.sin(p * Math.PI));
      g.fillStyle = '#fff';
      g.beginPath();
      g.arc(h[0], h[1], 14, 0, TAU);
      g.fill();
      g.shadowBlur = 0;
      put(S, { o: pr(t, 0, 0.2) });
      put(n1, { y: lerp(60, 0, pr(t, 0.2, 0.5)), o: pr(t, 0.2, 0.45) });
      e2.style.opacity = pr(p, 0.8, 1);
    };
  },
);
def(
  'price-blurred',
  {
    cat: 'money',
    cue: 'price, kitna',
    desc: 'An offer card where the price stays blurred until the beat, then snaps clear',
    opts: {
      title: 'What you get',
      price: '₹0',
      items: 'First point|Second point|Third point',
      at: '1.4',
      color: '#ff5a1f',
    },
  },
  (c) => {
    const I = list(c.o.items),
      H = 330 + I.length * 82,
      y = c.y(H),
      B = el(c.front, abs(100, y, 880, H) + light(54) + 'padding:46px 56px');
    el(B, `font:700 40px ${F.sans};color:#8b8f9b`, esc(c.o.title));
    const p = el(
      B,
      `font:800 150px/1.2 ${F.mont};letter-spacing:-6px;color:#131418;white-space:nowrap`,
      esc(c.o.price),
    );
    fit(p, 770);
    const R = I.map((x) =>
        el(
          B,
          `display:flex;align-items:center;gap:22px;font:600 42px ${F.sans};color:#23252e;height:82px`,
          `<span style="width:48px;height:48px;border-radius:50%;background:${c.o.color};display:grid;place-items:center">${icon('check', 30)}</span>${esc(x)}`,
        ),
      ),
      T = +c.o.at;
    return (t) => {
      put(B, { y: lerp(260, 0, pr(t, 0, 0.45, 'back')), o: pr(t, 0, 0.15) });
      R.forEach((d, i) =>
        put(d, {
          x: lerp(-50, 0, pr(t, 0.3 + i * 0.13, 0.6 + i * 0.13)),
          o: pr(t, 0.3 + i * 0.13, 0.55 + i * 0.13),
        }),
      );
      const q = pr(t, T, T + 0.18, 'in');
      p.style.filter = `blur(${(1 - q) * 24}px)`;
      put(p, { s: 1 + 0.14 * Math.sin(clamp((t - T) / 0.4) * Math.PI) });
      p.style.transformOrigin = '0 50%';
      p.style.color = t > T ? c.o.color : '#131418';
    };
  },
);
