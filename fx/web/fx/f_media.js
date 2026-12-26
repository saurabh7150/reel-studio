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
  win,
  phone,
  cursor,
  E,
} = K;
const TAU = Math.PI * 2;
// a picture that keeps playing: the clip itself, drawn small
const live = (c, p, css) => {
  const v = el(p, css, '', 'canvas');
  v.width = 540;
  v.height = 960;
  const g = v.getContext('2d');
  v.play = () => {
    c.ctx?.im
      ? g.drawImage(c.ctx.im, 0, 0, 540, 960)
      : ((g.fillStyle = '#39405a'), g.fillRect(0, 0, 540, 960));
  };
  return v;
};
def(
  'film-rolls',
  {
    cat: 'proof',
    cue: 'behind the scenes',
    desc: 'Two film strips roll up and down with a picture held between them',
    opts: { text: 'the making of' },
  },
  (c) => {
    const S = el(c.front, 'position:absolute;inset:0;background:#0b0a09');
    const strip = (x, n) => {
      const w = el(S, abs(x, -200, 250, 2700) + 'background:#15120f;box-shadow:0 0 50px #000');
      for (let i = 0; i < n; i++) {
        c.pic(w, i, abs(38, i * 300 + 14, 174, 272) + 'border-radius:10px;filter:sepia(.3) contrast(1.1)');
        for (let k = 0; k < 5; k++)
          for (const q of [8, 220])
            el(w, abs(q, i * 300 + k * 60 + 12, 22, 34) + 'border-radius:6px;background:#efe6d4');
      }
      return w;
    };
    const a = strip(-30, 9),
      b = strip(860, 9);
    const m = el(
      S,
      abs(250, 430, 580, 1030) +
        'border-radius:20px;overflow:hidden;box-shadow:0 0 0 12px #efe6d4,0 40px 90px #000',
    );
    const v = c.own ? c.pic(m, 0, 'position:absolute;inset:0') : live(c, m, 'width:580px;height:1031px');
    const l = el(
      S,
      abs(150, 1530, 780) + `text-align:center;font:italic 400 92px ${F.ital};color:#efe6d4`,
      esc(c.o.text),
    );
    return (t) => {
      put(a, { y: -((t * 420) % 300) });
      put(b, { y: -300 + ((t * 420) % 300) });
      v.play?.();
      put(m, { s: lerp(0.7, 1, pr(t, 0, 0.45, 'back')), r: wob(t, 0.35) });
      put(S, { o: pr(t, 0, 0.12) });
      put(l, { y: lerp(50, 0, pr(t, 0.3, 0.6)), o: pr(t, 0.3, 0.5) });
      S.style.filter = `brightness(${1 + 0.06 * Math.sin(t * 47)})`;
    };
  },
);
def(
  'contact-sheet',
  {
    cat: 'proof',
    cue: 'many tries, shots',
    desc: 'A photographer contact sheet; a red grease pencil circles the chosen frame',
    opts: { text: 'the keeper', color: '#ff3b2b' },
  },
  (c) => {
    const S = el(c.front, 'position:absolute;inset:0;background:#0e0e0e'),
      G = el(S, 'position:absolute;inset:0;transform-origin:540px 960px');
    for (let r = 0; r < 6; r++) {
      el(G, abs(0, 40 + r * 312, 1080, 300) + 'background:#171717');
      for (let i = 0; i < 4; i++) {
        c.pic(G, r * 4 + i, abs(28 + i * 262, 74 + r * 312, 240, 232) + 'filter:grayscale(1) contrast(1.15)');
        el(
          G,
          abs(28 + i * 262, 44 + r * 312, 240) + `font:600 20px ${F.mono};color:#e9a23a`,
          `${r * 4 + i + 1}${i % 2 ? 'A' : ''} ▸`,
        );
      }
    }
    const X = 28 + 262 + 120,
      Y = 74 + 312 * 2 + 116,
      s = svg(
        G,
        1080,
        1920,
        `<g fill="none" stroke="${c.o.color}" stroke-width="15" stroke-linecap="round"><path d="M${X + 150} ${Y - 90}C${X + 20} ${Y - 190} ${X - 190} ${Y - 110} ${X - 160} ${Y + 40}S${X + 140} ${Y + 190} ${X + 165} ${Y + 10} ${X + 40} ${Y - 170} ${X - 60} ${Y - 140}"/></g>`,
      ).querySelector('path'),
      l = el(G, abs(X - 170, Y + 170, 560) + `font:400 84px ${F.marker};color:${c.o.color}`);
    return (t) => {
      const z = pr(t, 0.35, 1.1, 'io');
      put(G, { s: lerp(1, 1.75, z), x: lerp(0, (540 - X) * 1.75, z), y: lerp(0, (960 - Y) * 1.6, z) });
      draw(s, pr(t, 0.95, 1.4, 'io'));
      l.textContent = typed(c.o.text, pr(t, 1.35, 1.7, 'lin'));
      put(S, { o: pr(t, 0, 0.1) });
    };
  },
);
def(
  'scrap-collage',
  {
    cat: 'mood',
    cue: 'my setup, life',
    desc: 'Cut-out pictures with tape stack up around you on paper',
    opts: { color: '#efe5d0' },
  },
  (c) => {
    c.scene(`background:${tex('paper', c.o.color)}`);
    const P = [
      [-30, 60, -8],
      [640, 30, 7],
      [20, 520, 5],
      [720, 500, -6],
      [330, -30, 3],
      [-60, 980, -5],
      [760, 960, 8],
    ];
    const Q = P.map((p, i) => {
      const d = el(
        i > 4 ? c.front : c.behind,
        abs(p[0], p[1] + (i > 4 ? 260 : 0), 370, 470) + 'filter:drop-shadow(0 18px 22px rgba(50,30,10,.35))',
      );
      const q = el(
        d,
        'position:absolute;inset:0;background:#fff;clip-path:' + torn(c.r, { cut: i % 2, n: 30, d: 2 }),
      );
      c.pic(q, i, 'position:absolute;inset:16px;');
      el(d, abs(120, -22, 130, 50) + 'background:rgba(250,225,140,.8);box-shadow:0 3px 6px rgba(0,0,0,.12)');
      return d;
    });
    return (t) => {
      const q = step(t, 13);
      Q.forEach((d, i) => {
        const T = 0.04 + i * 0.11;
        put(d, {
          s: lerp(1.6, 1, pr(q, T, T + 0.16, 'in')),
          r: P[i][2] + wob(step(t, 6), 0.4, 1, i),
          o: q >= T ? 1 : 0,
        });
      });
      c.person({ s: 0.86, y: 0 });
      c.V.perFilter = 'drop-shadow(0 0 0 #fff) contrast(1.05)';
    };
  },
);
def(
  'cutout-collage',
  {
    cat: 'intro',
    cue: 'intro, who I am',
    desc: 'You become a white-edged paper cut-out on bold shapes, with labels around you',
    opts: { items: 'planner|music|coffee|home', color: '#ff5b2e', color2: '#ffd23f' },
  },
  (c) => {
    const s = c.scene(`background:${tex('paper', c.o.color2)}`),
      A = el(s, abs(90, 250, 900, 900) + `border-radius:50%;background:${c.o.color}`),
      B = Array.from({ length: 7 }, (_, i) =>
        el(s, abs(-60, 1240 + i * 96, 1200, 42) + 'background:#17130e;'),
      );
    const cv = el(c.behind, 'position:absolute;inset:0;transform-origin:540px 1920px', '', 'canvas');
    cv.width = 1080;
    cv.height = 1920;
    const g = cv.getContext('2d'),
      tm = document.createElement('canvas');
    tm.width = 1080;
    tm.height = 1920;
    const q = tm.getContext('2d');
    const I = list(c.o.items),
      P = [
        [40, 190, -7],
        [700, 250, 6],
        [30, 1250, 5],
        [690, 1320, -6],
      ];
    const L = I.slice(0, 4).map((x, i) => {
      const d = el(
        c.front,
        abs(P[i][0], P[i][1]) +
          `background:#fff;padding:14px 32px;font:400 60px ${F.type};color:#17130e;box-shadow:0 12px 20px rgba(0,0,0,.3);white-space:nowrap`,
        esc(x),
      );
      fit(d, 350);
      return d;
    });
    return (t) => {
      const k = step(t, 12);
      put(A, { s: pr(k, 0, 0.35, 'back') });
      B.forEach((b, i) => put(b, { x: lerp(-1200, 0, pr(k, 0.05 + i * 0.03, 0.35 + i * 0.03)), r: -7 }));
      g.clearRect(0, 0, 1080, 1920);
      if (c.ctx.ma) {
        q.globalCompositeOperation = 'source-over';
        q.clearRect(0, 0, 1080, 1920);
        q.drawImage(c.ctx.ma, 0, 0, 1080, 1920);
        q.globalCompositeOperation = 'source-in';
        q.fillStyle = '#fff';
        q.fillRect(0, 0, 1080, 1920);
        for (let i = 0; i < 20; i++)
          g.drawImage(tm, Math.cos((i / 20) * TAU) * 17, Math.sin((i / 20) * TAU) * 17);
      }
      const y = lerp(1700, 0, pr(k, 0.15, 0.5, 'out5')),
        r = wob(step(t, 6), 0.7);
      cv.style.transform = `translate(0,${y}px) rotate(${r}deg) scale(.88)`;
      c.person({ s: 0.88, y, r });
      c.V.perMask = 'none';
      L.forEach((d, i) => put(d, { s: pr(k, 0.5 + i * 0.12, 0.75 + i * 0.12, 'back'), r: P[i][2] }));
    };
  },
);
def(
  'documentary',
  {
    cat: 'mood',
    cue: 'story, sach',
    desc: 'Letterbox, slow push, film grain and a lower third that types in',
    opts: { text: 'Ravi Kumar', sub: 'Taxi owner, Pune', color: '#e2b04a' },
  },
  (c) => {
    const a = el(c.front, abs(0, 0, 1080, 210) + 'background:#000'),
      b = el(c.front, abs(0, 1710, 1080, 210) + 'background:#000'),
      g = el(
        c.front,
        `position:absolute;inset:0;background:${tex('grain')};mix-blend-mode:overlay;opacity:.55`,
      ),
      l = el(c.front, abs(80, 1400, 9, 190) + `background:${c.o.color}`),
      n = el(
        c.front,
        abs(120, 1396, 860) + `font:700 84px ${F.serif};color:#fff;text-shadow:0 4px 22px rgba(0,0,0,.7)`,
      ),
      s = el(
        c.front,
        abs(122, 1510, 860) +
          `font:500 46px ${F.sans};color:#f0e7d4;letter-spacing:1px;text-shadow:0 3px 16px rgba(0,0,0,.8)`,
        esc(c.o.sub),
      );
    return (t) => {
      const m = c.fade(t, 0.3, 0.17);
      c.V.filter = `contrast(${1 + 0.12 * m}) saturate(${1 - 0.42 * m}) sepia(${0.2 * m}) brightness(${1 - 0.12 * m})`;
      c.V.s = 1 + (0.09 * t) / c.D;
      c.V.oy = c.fbox.cy;
      put(a, { y: -210 * (1 - pr(t, 0, 0.4)) });
      put(b, { y: 210 * (1 - pr(t, 0, 0.4)) });
      g.style.backgroundPosition = `${(Math.floor(t * 24) * 137) % 512}px ${(Math.floor(t * 24) * 91) % 512}px`;
      l.style.transform = `scaleY(${pr(t, 0.35, 0.65)})`;
      n.textContent = typed(c.o.text, pr(t, 0.5, 0.95, 'lin'));
      put(s, { x: lerp(-30, 0, pr(t, 0.8, 1.1)), o: pr(t, 0.8, 1.05) });
    };
  },
);
def(
  'fan-deck',
  {
    cat: 'list',
    cue: 'options, all of them',
    desc: 'A deck of cards fans open under your chin; one lifts out',
    opts: { items: 'Hook|Story|Proof|Offer|Ask', pick: '2', color: '#ffcf33' },
  },
  (c) => {
    const I = list(c.o.items),
      n = I.length,
      k = +c.o.pick - 1,
      y = c.y(560);
    const Q = I.map((x, i) => {
      const d = el(
        c.front,
        abs(390, y + 30, 300, 430) +
          `border-radius:34px;background:${i === k ? c.o.color : '#fff'};box-shadow:0 22px 50px rgba(0,0,0,.35),inset 0 0 0 3px rgba(0,0,0,.05);transform-origin:50% 190%;color:#14161c`,
      );
      const p = c.pic(d, i, abs(20, 20, 260, 250) + 'border-radius:22px;');
      if (!c.own)
        p.style.background = `linear-gradient(150deg,hsl(${i * 67 + 20} 78% 66%),hsl(${i * 67 + 60} 70% 46%))`;
      const l = el(
        d,
        abs(16, 300, 268) + `text-align:center;font:800 50px ${F.mont};white-space:nowrap`,
        esc(x),
      );
      fit(l, 250);
      return d;
    });
    return (t) => {
      const o = pr(t, 0.2, 0.7, 'back');
      Q.forEach((d, i) => {
        const a = (i - (n - 1) / 2) * Math.min(17, 66 / n) * o,
          u = i === k ? pr(t, 0.95, 1.3, 'back') : 0;
        d.style.transform = `translateY(${lerp(700, 0, pr(t, 0, 0.35))}px) rotate(${a}deg) translateY(${-120 * u}px) scale(${1 + 0.12 * u})`;
        d.style.zIndex = i === k && u > 0.3 ? 9 : i;
      });
    };
  },
);
def(
  'orbit-cards',
  {
    cat: 'list',
    cue: 'everything around me',
    desc: 'Word tiles circle your head on a tilted ring, passing in front and behind',
    opts: { items: 'Hook|Light|Sound|Time|Cuts|Offer', color: '#ffffff' },
  },
  (c) => {
    const f = c.fbox,
      I = list(c.o.items),
      mk = (p) =>
        I.map((x, i) => {
          const d = el(
            p,
            abs(-120, -58, 240, 116) +
              `border-radius:34px;background:${c.o.color};color:#14161c;font:800 46px/116px ${F.mont};text-align:center;box-shadow:0 20px 40px rgba(0,0,0,.35);white-space:nowrap`,
            esc(x),
          );
          fit(d, 206);
          return d;
        });
    const A = mk(c.behind),
      B = mk(c.front),
      R = svg(
        c.behind,
        1080,
        1920,
        `<ellipse cx="${f.cx}" cy="${f.cy}" rx="470" ry="170" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="4" transform="rotate(-9 ${f.cx} ${f.cy})"/>`,
      );
    return (t) => {
      const e = pr(t, 0, 0.5, 'back');
      R.style.opacity = pr(t, 0.1, 0.5);
      A.forEach((_, i) => {
        const a = (i / I.length) * TAU + t * 1.35,
          z = Math.sin(a),
          x0 = Math.cos(a) * 470 * e,
          y0 = z * 170 * e,
          x = f.cx + x0 + y0 * 0.156,
          y = f.cy + y0 - x0 * 0.156 + (z > 0 ? 120 * z : 0),
          s = (0.78 + 0.24 * z) * e;
        put(A[i], { x, y, s, o: z <= 0 ? 0.92 : 0 });
        put(B[i], { x, y, s, o: z > 0 ? 1 : 0 });
      });
    };
  },
);
def(
  'pastel-room',
  {
    cat: 'mood',
    cue: 'soft, simple',
    desc: 'A pastel room with soft shapes, a giant word behind you and a caption chip',
    opts: { text: 'simple', sub: 'no big words', color: '#b79cf5', color2: '#ffd6e8' },
  },
  (c) => {
    const s = c.scene(`background:linear-gradient(170deg,${c.o.color},${c.o.color2})`);
    const S = [
      [-160, 120, 520, '#fff'],
      [720, 700, 560, '#fff'],
      [640, -120, 420, c.o.color2],
    ].map((q) => el(s, abs(q[0], q[1], q[2], q[2]) + `border-radius:50%;background:${q[3]};opacity:.2`));
    const w = el(
      c.behind,
      abs(0, Math.max(90, c.fbox.top - 190), 1080) +
        `text-align:center;font:400 380px/1.1 ${F.dm};color:#5a3fa3;white-space:nowrap;letter-spacing:-10px`,
      esc(c.o.text),
    );
    fit(w, 1040);
    const h = el(c.front, abs(0, c.y(130), 1080) + 'display:flex;justify-content:center'),
      p = el(
        h,
        `background:#fff;border-radius:99px;padding:26px 58px;font:600 56px ${F.sans};color:#5b4596;box-shadow:0 24px 60px rgba(90,60,150,.35);white-space:nowrap`,
        esc(c.o.sub),
      );
    fit(p, 800);
    return (t) => {
      put(w, { y: lerp(170, 0, pr(t, 0.05, 0.5, 'back')), o: pr(t, 0.05, 0.2) });
      S.forEach((d, i) => put(d, { x: wob(t, 20, 1, i), y: wob(t, 20, 1, i * 3), s: pr(t, 0, 0.5, 'back') }));
      put(p, { s: pr(t, 0.45, 0.75, 'back') });
      c.V.perFilter = 'saturate(.95) brightness(1.05)';
    };
  },
);
def(
  'look-picker',
  {
    cat: 'demo',
    cue: 'choose a style',
    desc: 'Looks slide behind you; a picker in front taps through and your shot changes with it',
    opts: { items: 'Natural|Mono|Warm|Night|Pop', color: '#ffffff' },
  },
  (c) => {
    const I = list(c.o.items).slice(0, 5),
      fl = [
        'none',
        'grayscale(1) contrast(1.15)',
        'sepia(.42) saturate(1.25)',
        'brightness(.68) saturate(.5) contrast(1.2)',
        'saturate(1.8) contrast(1.15)',
      ];
    const y = c.y(210) + 30;
    const B = el(c.front, abs(0, y, 1080, 210)),
      W = I.map((x, i) => {
        const d = el(B, abs(0, 0, 170, 210)),
          r = el(
            d,
            abs(10, 0, 150, 150) + 'border-radius:50%;overflow:hidden;box-shadow:0 14px 30px rgba(0,0,0,.4)',
          );
        c.pic(
          r,
          0,
          `position:absolute;inset:0;background-size:210%;background-position:50% 27%;filter:${fl[i]}`,
        );
        el(
          d,
          abs(-15, 162, 200) +
            `text-align:center;font:700 32px ${F.sans};color:#fff;text-shadow:0 2px 12px #000`,
          esc(x),
        );
        return d;
      }),
      R = el(
        B,
        abs(443, -18, 194, 194) +
          `border-radius:50%;border:9px solid ${c.o.color};box-shadow:0 0 30px rgba(0,0,0,.4)`,
      );
    const sl = (c.D - 0.4) / I.length;
    return (t) => {
      const k = clamp((t - 0.1) / sl, 0, I.length - 1),
        b = Math.min(I.length - 1, Math.floor(k + 0.0001)),
        fr = E.io(clamp((k - b - 0.62) / 0.38)),
        q = Math.min(I.length - 1, b + fr);
      W.forEach((d, i) => {
        const o = i - q;
        put(d, {
          x: 455 + o * 212,
          s: clamp(1.18 - 0.3 * Math.abs(o), 0.68, 1.18),
          o: pr(t, 0, 0.2) * clamp(1.5 - Math.abs(o) * 0.34),
        });
      });
      put(R, { s: pr(t, 0, 0.3, 'back') });
      c.V.filter = fl[Math.round(q)];
      c.V.s = 1 + 0.035 * Math.sin(fr * Math.PI);
    };
  },
);
def(
  'point-post',
  {
    cat: 'demo',
    cue: 'look at this post',
    desc: 'A post card swings in on the side you point to, beside your face',
    opts: { side: 'right', name: 'yourpage', text: 'saved this for you' },
  },
  (c) => {
    const R = c.o.side !== 'left',
      x = R ? 610 : 40,
      B = el(
        c.front,
        abs(x, c.hasPerson ? 170 : 560, 430, 620) + light(30) + `transform-origin:${R ? '100%' : '0'} 100%`,
      );
    el(B, abs(22, 20, 60, 60) + 'border-radius:50%;background:linear-gradient(135deg,#ff9a3d,#ff3d7a)');
    el(B, abs(98, 30) + `font:700 32px ${F.sans};color:#14161c`, esc(c.o.name));
    c.pic(B, 2, abs(0, 98, 430, 400));
    el(
      B,
      abs(22, 516) + 'display:flex;gap:18px',
      icon('heart', 42, '#ff3040') + icon('comment', 40, '#14161c') + icon('send', 36, '#14161c'),
    );
    const l = el(
      B,
      abs(22, 566, 390) + `font:600 28px ${F.sans};color:#14161c;white-space:nowrap`,
      esc(c.o.text),
    );
    fit(l, 386);
    return (t) => {
      const m = c.fade(t, 0.4, 0.2);
      c.V.x = (R ? -1 : 1) * 170 * E.io(m);
      c.V.y = 130 * E.io(m);
      c.V.s = 1 + 0.32 * E.io(m) * 0 + 0.0;
      c.V.s = 1.34 * E.io(m) + 1 * (1 - E.io(m));
      put(B, {
        r: lerp(R ? 40 : -40, R ? 4 : -4, pr(t, 0.1, 0.55, 'back')),
        s: pr(t, 0.1, 0.5, 'back'),
        o: pr(t, 0.1, 0.2),
      });
    };
  },
);
const bezel = (c, y, w, h) => {
  const x = (1080 - w) / 2,
    o = el(c.front, abs(x - 26, y - 26, w + 52, h + 52) + glass(58, 22)),
    s = el(
      o,
      abs(26, 26, w, h) +
        'border-radius:34px;overflow:hidden;background:#111;box-shadow:0 0 0 2px rgba(0,0,0,.25)',
    );
  o.s = s;
  return o;
};
def(
  'shot-bezel',
  {
    cat: 'demo',
    cue: 'this screen',
    desc: 'Your screenshot floats up in a thick glass frame with a light sweep',
    opts: { fit: 'cover' },
  },
  (c) => {
    const H = 560,
      y = c.y(H) + 10,
      B = bezel(c, y, 900, H),
      p = c.pic(B.s, 0, 'position:absolute;inset:0');
    if (c.own && c.o.fit === 'contain')
      ((p.style.backgroundSize = 'contain'), (p.style.backgroundRepeat = 'no-repeat'));
    const g = el(B, 'position:absolute;inset:0;border-radius:58px;overflow:hidden'),
      q = el(
        g,
        abs(0, -100, 240, 900) +
          'background:linear-gradient(90deg,transparent,rgba(255,255,255,.4),transparent);transform:skewX(-20deg)',
      );
    return (t) => {
      put(B, {
        y: lerp(500, 0, pr(t, 0, 0.5, 'out5')),
        rx: lerp(38, 5, pr(t, 0, 0.7)),
        ry: Math.sin(t * 1.3) * 4,
        p: 1600,
        o: pr(t, 0, 0.12),
      });
      q.style.transform = `translateX(${lerp(-400, 1200, pr(t, 0.6, 1.5, 'io'))}px) skewX(-20deg)`;
    };
  },
);
def(
  'rec-bezel',
  {
    cat: 'demo',
    cue: 'watch this',
    desc: 'A screen recording plays inside the glass frame with a REC dot and timer',
    opts: { speed: '1' },
  },
  (c) => {
    const H = 560,
      y = c.y(H) + 10,
      B = bezel(c, y, 900, H);
    const v = c.own
      ? c.pic(B.s, 0, 'position:absolute;inset:0')
      : live(c, B.s, 'width:900px;height:1600px;margin-top:-330px');
    const r = el(
      B.s,
      abs(26, 24) +
        `display:flex;gap:14px;align-items:center;background:rgba(0,0,0,.55);border-radius:99px;padding:10px 24px;font:700 32px ${F.mono};color:#fff`,
    );
    return (t) => {
      if (v.play) v.play();
      else {
        const n = Math.floor(t * 2 * +c.o.speed);
        const u = c.img(n);
        if (u) v.style.backgroundImage = `url(${u})`;
      }
      put(B, {
        y: lerp(500, 0, pr(t, 0, 0.5, 'out5')),
        ry: lerp(-26, 0, pr(t, 0, 0.7)),
        p: 1600,
        o: pr(t, 0, 0.12),
      });
      r.innerHTML = `<i style="width:22px;height:22px;border-radius:50%;background:#ff3b30;opacity:${Math.floor(t * 2) % 2 ? 0.25 : 1}"></i>0:${String(Math.floor(t)).padStart(2, '0')}`;
    };
  },
);
def(
  'rec-highlight',
  {
    cat: 'demo',
    cue: 'here, then here',
    desc: 'The screen dims and a bright box glides from spot to spot',
    opts: { spots: '.08,.1,.5,.16|.45,.4,.48,.2|.1,.72,.8,.18', color: '#ffde3b' },
  },
  (c) => {
    const H = 620,
      y = c.y(H),
      B = win(c.front, 60, y, 960, H, { title: '' }),
      p = c.pic(B.body, 0, 'position:absolute;inset:0');
    const w = 960,
      h = H - 62,
      S = list(c.o.spots).map((s) => s.split(',').map(Number)),
      hole = el(
        B.body,
        `position:absolute;border-radius:20px;box-shadow:0 0 0 2000px rgba(0,0,0,.62),0 0 0 7px ${c.o.color},0 0 50px ${c.o.color}`,
      );
    const sl = (c.D - 0.7) / S.length;
    return (t) => {
      put(B, { y: lerp(260, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.12) });
      const k = clamp((t - 0.45) / sl, 0, S.length - 1),
        i = Math.floor(k),
        q = E.io(clamp((k - i - 0.55) / 0.45)),
        a = S[i],
        b = S[Math.min(S.length - 1, i + 1)],
        m = a.map((v, j) => lerp(v, b[j], q));
      Object.assign(hole.style, {
        left: m[0] * w + 'px',
        top: m[1] * h + 'px',
        width: m[2] * w + 'px',
        height: m[3] * h + 'px',
        opacity: pr(t, 0.35, 0.55),
      });
    };
  },
);
def(
  'rec-zoom',
  {
    cat: 'demo',
    cue: 'zoom in here',
    desc: 'The recording zooms into one spot and a box draws around it with a label',
    opts: { spot: '.3,.42,.44,.16', text: 'this part', color: '#ff4d2e' },
  },
  (c) => {
    const H = 640,
      y = c.y(H),
      B = win(c.front, 50, y, 980, H, { title: '' }),
      w = 980,
      h = H - 62,
      G = el(B.body, 'position:absolute;inset:0;transform-origin:0 0');
    c.pic(G, 0, 'position:absolute;inset:0');
    const s = c.o.spot.split(',').map(Number),
      x = s[0] * w,
      Y = s[1] * h,
      W = s[2] * w,
      h2 = s[3] * h,
      P = svg(
        G,
        w,
        h,
        `<rect x="${x}" y="${Y}" width="${W}" height="${h2}" rx="14" fill="none" stroke="${c.o.color}" stroke-width="7"/>`,
      ).querySelector('rect');
    const l = el(
      B.body,
      abs(0, 0) +
        `background:${c.o.color};color:#fff;font:800 48px ${F.sans};padding:12px 32px;border-radius:18px;white-space:nowrap`,
      esc(c.o.text),
    );
    return (t) => {
      put(B, { y: lerp(260, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.12) });
      const z = lerp(1, 1.75, pr(t, 0.5, 1.05, 'io')),
        k = pr(t, 0.5, 1.05, 'io'),
        ox = lerp(0, w / 2 - (x + W / 2) * z, k),
        oy = lerp(0, h / 2 - (Y + h2 / 2) * z - 20, k);
      put(G, { s: z, x: ox, y: oy });
      draw(P, pr(t, 1, 1.4, 'io'));
      put(l, { x: ox + x * z, y: oy + (Y + h2) * z + 20, s: pr(t, 1.35, 1.6, 'back') });
    };
  },
);
def(
  'two-phones',
  {
    cat: 'comparison',
    cue: 'before and after, vs',
    desc: 'Two phones side by side, both playing, with labels',
    opts: { text: 'Before|After', color: '#28c76f' },
  },
  (c) => {
    const L = list(c.o.text),
      S = el(
        c.front,
        'position:absolute;inset:0;background:radial-gradient(circle at 50% 40%,#30364d,#0d0f17 75%)',
      );
    const P = [0, 1].map((i) => {
      const p = phone(S, i ? 566 : 54, 470, 460);
      p.v = c.own
        ? c.pic(p.scr, i, 'position:absolute;inset:0')
        : live(
            c,
            p.scr,
            'width:100%;height:100%;object-fit:cover;' +
              (i ? '' : 'filter:grayscale(1) contrast(.75) brightness(.85)'),
          );
      p.l = el(S, abs(i ? 566 : 54, 330, 460) + 'text-align:center');
      p.k = el(
        p.l,
        `display:inline-block;padding:14px 44px;border-radius:99px;font:800 56px ${F.mont};color:#fff;background:${i ? c.o.color : '#4b5068'}`,
        esc(L[i] || ''),
      );
      return p;
    });
    return (t) => {
      put(S, { o: pr(t, 0, 0.15) });
      P.forEach((p, i) => {
        p.v.play?.();
        put(p, {
          x: lerp(i ? 700 : -700, 0, pr(t, 0.05 + i * 0.12, 0.5 + i * 0.12, 'out5')),
          ry: lerp(i ? -40 : 40, i ? -6 : 6, pr(t, 0.05, 0.8)),
          p: 1800,
          y: wob(t, 5, 1, i),
        });
        put(p.k, { s: pr(t, 0.45 + i * 0.2, 0.75 + i * 0.2, 'back') });
      });
    };
  },
);
def(
  'trial-versions',
  {
    cat: 'demo',
    cue: 'test, versions',
    desc: 'One shot splits into four versions; the winner grows and gets a tick',
    opts: { items: 'Hook A|Hook B|Hook C|Hook D', pick: '3', color: '#2ee58a' },
  },
  (c) => {
    const I = list(c.o.items),
      k = +c.o.pick - 1,
      S = el(c.front, 'position:absolute;inset:0;background:#0c0d13');
    const fl = ['none', 'sepia(.6) saturate(1.4)', 'saturate(1.5) contrast(1.1)', 'grayscale(1)'];
    const Q = [0, 1, 2, 3].map((i) => {
        const d = el(
          S,
          abs(0, 0, 500, 860) +
            'border-radius:36px;overflow:hidden;box-shadow:0 0 0 3px rgba(255,255,255,.14)',
        );
        d.v = c.own
          ? c.pic(d, i, 'position:absolute;inset:0')
          : live(c, d, `width:500px;height:889px;filter:${fl[i]}`);
        d.l = el(
          d,
          abs(20, 740, 460) +
            `text-align:center;font:800 60px ${F.mont};color:#fff;background:rgba(0,0,0,.6);border-radius:26px;padding:14px 0`,
          esc(I[i] || ''),
        );
        return d;
      }),
      ch = el(
        S,
        abs(440, 1180, 200, 200) +
          `border-radius:50%;background:${c.o.color};display:grid;place-items:center;box-shadow:0 20px 60px ${c.o.color}88;z-index:9`,
        icon('check', 130, '#08130d'),
      );
    return (t) => {
      const a = pr(t, 0.1, 0.6, 'io'),
        b = pr(t, 1.15, 1.6, 'io');
      put(S, { o: pr(t, 0, 0.08) });
      Q.forEach((d, i) => {
        d.v.play?.();
        const gx = 30 + (i % 2) * 520,
          gy = 70 + (i >> 1) * 900,
          s0 = 2.16,
          x = lerp(290, gx, a),
          y = lerp(530, gy, a);
        if (i === k) {
          d.style.zIndex = 5;
          put(d, { x: lerp(x, 290, b), y: lerp(y, 430, b), s: lerp(lerp(s0, 1, a), 1.55, b) });
        } else put(d, { x, y, s: lerp(s0, 1, a) * (1 - 0.25 * b), o: 1 - b });
        d.l.style.opacity = a * (1 - b * (i === k ? 0 : 1));
      });
      put(ch, { s: pr(t, 1.55, 1.85, 'back') });
    };
  },
);
def(
  'effects-wall',
  {
    cat: 'proof',
    cue: 'all of these',
    desc: 'A tilted wall of moving tiles fills the frame and scrolls past',
    opts: { text: '100+ looks', color: '#ffffff' },
  },
  (c) => {
    const S = el(c.front, 'position:absolute;inset:0;background:#08090d;overflow:hidden'),
      G = el(S, abs(-420, -300, 1920, 2600));
    const C = [0, 1, 2, 3, 4].map((k) => {
      const d = el(G, abs(k * 386, 0, 366));
      for (let i = 0; i < 8; i++)
        c.pic(
          d,
          i * 3 + k,
          abs(0, i * 500, 366, 480) +
            `border-radius:30px;filter:${['none', 'saturate(1.6)', 'grayscale(1)', 'sepia(.5)', 'hue-rotate(40deg)', 'contrast(1.3)'][(i + k) % 6]}`,
        );
      return d;
    });
    const w = el(
      S,
      abs(40, 780, 1000) +
        `text-align:center;font:400 260px/1.05 ${F.tall};color:${c.o.color};text-shadow:0 0 90px #000,0 12px 60px #000`,
      esc(c.o.text),
    );
    fit(w, 960, 480);
    return (t) => {
      put(S, { o: pr(t, 0, 0.12) });
      G.style.transform = `perspective(1700px) rotateX(24deg) rotateZ(-13deg) scale(${lerp(1.45, 1.08, pr(t, 0, 0.9))})`;
      C.forEach((d, i) => put(d, { y: (i % 2 ? -900 : -300) + (i % 2 ? 1 : -1) * t * 150 }));
      put(w, { s: lerp(1.8, 1, pr(t, 0.4, 0.65, 'in')), o: pr(t, 0.4, 0.55) });
    };
  },
);
def(
  'library-shelves',
  {
    cat: 'demo',
    cue: 'my library, tools',
    desc: 'Camera glides past three shelves of labelled boxes behind you',
    opts: { items: 'Hooks|Sounds|Fonts|Clips|Colours|Cuts', title: 'the library' },
  },
  (c) => {
    c.scene('background:linear-gradient(#2a1d17,#130c09)');
    const I = list(c.o.items),
      G = el(c.behind, abs(-200, 40, 1700, 1700));
    for (let r = 0; r < 4; r++) {
      el(
        G,
        abs(0, r * 330 + 260, 1700, 34) +
          'background:linear-gradient(#9a6a41,#5a381f);box-shadow:0 26px 34px rgba(0,0,0,.6)',
      );
      for (let i = 0; i < 7; i++) {
        const h = 150 + ((i * 37 + r * 53) % 90),
          d = el(
            G,
            abs(26 + i * 238, r * 330 + 260 - h, 206, h) +
              `border-radius:12px 12px 4px 4px;background:hsl(${(i * 47 + r * 80) % 360} 48% 58%);box-shadow:inset 0 0 40px rgba(0,0,0,.28),0 0 0 2px rgba(0,0,0,.2)`,
          ),
          l = el(
            d,
            abs(18, h / 2 - 32, 170) +
              `background:#fbf4e4;color:#2a1d17;text-align:center;font:700 34px/62px ${F.type};white-space:nowrap`,
            esc(I[(i + r * 2) % I.length]),
          );
        fit(l, 156);
      }
    }
    const w = el(
      c.front,
      abs(0, c.y(150) + 60, 1080) +
        `text-align:center;font:italic 400 150px ${F.ital};color:#fff;text-shadow:0 6px 34px rgba(0,0,0,.7)`,
      esc(c.o.title),
    );
    fit(w, 960);
    return (t) => {
      put(G, { x: lerp(60, -330, t / c.D), s: lerp(1.12, 1, pr(t, 0, 0.8)) });
      c.V.perFilter = 'brightness(.93) sepia(.14)';
      put(w, { y: lerp(60, 0, pr(t, 0.25, 0.6)), o: pr(t, 0.25, 0.5) });
    };
  },
);
def(
  'scrapbook',
  {
    cat: 'mood',
    cue: 'memories, my story',
    desc: 'The shot sits in a taped photo on a scrapbook page with stickers and handwriting',
    opts: { text: 'the day it changed', color: '#e9d9b8' },
  },
  (c) => {
    el(c.under, `position:absolute;inset:0;background:${tex('kraft', c.o.color)}`);
    const l = el(
        c.front,
        abs(80, 1500, 920) +
          `text-align:center;font:700 130px/1 ${F.hand};color:#3a2a18;transform-origin:50% 0`,
      ),
      T = [
        [160, 250, -28],
        [760, 240, 24],
      ].map((p) =>
        el(
          c.front,
          abs(p[0], p[1], 190, 62) +
            `background:rgba(255,235,160,.82);box-shadow:0 5px 9px rgba(0,0,0,.15);transform:rotate(${p[2]}deg)`,
        ),
      ),
      S = [
        ['star', 90, 1330, 120, '#ffb400'],
        ['heart', 880, 1290, 130, '#ff4d6d'],
        ['spark', 900, 150, 100, '#2d9cff'],
      ].map((s) =>
        el(
          c.front,
          abs(s[1], s[2]) + 'filter:drop-shadow(0 0 0 #fff) drop-shadow(0 8px 10px rgba(0,0,0,.25))',
          icon(s[0], s[3], s[4]),
        ),
      ),
      B = el(c.under, abs(150, 250, 780, 1170) + 'background:#fff;box-shadow:0 26px 50px rgba(60,35,10,.4)');
    return (t) => {
      const q = step(t, 12);
      put(B, { s: lerp(1.35, 1, pr(q, 0, 0.35)), r: 0 });
      c.window(190, 290, 700, 1000, 6);
      l.textContent = typed(c.o.text, pr(t, 0.45, 1.2, 'lin'));
      put(l, { r: -2 });
      fitOnce(l);
      T.forEach((d, i) => (d.style.opacity = q > 0.3 + i * 0.1 ? 1 : 0));
      S.forEach((d, i) =>
        put(d, { s: pr(q, 0.7 + i * 0.15, 0.95 + i * 0.15, 'back'), r: wob(step(t, 5), 4, 1, i) }),
      );
    };
  },
);
const fitOnce = (l) => {
  if (l._f) return;
  const s = l.textContent;
  fit(l, 900, 240);
  l._f = s.length > 16;
};
def(
  'projector-wall',
  {
    cat: 'mood',
    cue: 'picture this, socho',
    desc: 'A projector beam lights the wall behind you with your pictures, dust in the light',
    opts: { color: '#ffe9c2' },
  },
  (c) => {
    const s = c.scene('background:#0d0b0a');
    const m = el(
        s,
        abs(90, 130, 900, 1020) +
          `background:#1a1613;overflow:hidden;box-shadow:0 0 130px 20px ${c.o.color}55`,
      ),
      I = [0, 1, 2].map((i) =>
        c.pic(m, i + 1, 'position:absolute;inset:0;filter:sepia(.4) brightness(1.1) contrast(.95)'),
      );
    const b = el(
        c.front,
        `position:absolute;inset:0;background:conic-gradient(from 0deg at 50% 118%,transparent 338deg,${c.o.color}38 345deg,${c.o.color}55 360deg,${c.o.color}38 15deg,transparent 22deg);mix-blend-mode:screen;display:none`,
      ),
      D = Array.from({ length: 50 }, () => {
        const d = el(
          c.behind,
          abs(c.r() * 1080, c.r() * 1500, 5, 5) + `border-radius:50%;background:${c.o.color}`,
        );
        d.p = c.r() * 9;
        return d;
      });
    const sl = c.D / 3;
    return (t) => {
      const k = Math.min(2, (t / sl) | 0),
        e = t % sl;
      I.forEach((d, i) => {
        d.style.display = i === k ? '' : 'none';
      });
      m.style.transform = `translateY(${e < 0.1 ? Math.sin(e * 60) * 22 : Math.sin(t * 50) * 1.5}px)`;
      m.style.filter = `brightness(${pr(t, 0, 0.25) * (1 + 0.05 * Math.sin(t * 61))})`;
      D.forEach((d) =>
        put(d, { x: wob(t, 30, 0.5, d.p), y: -t * 22, o: 0.25 + 0.5 * Math.abs(Math.sin(t + d.p)) }),
      );
      c.person({ s: 0.94 });
      c.V.perFilter = `brightness(${0.68 + 0.05 * Math.sin(t * 61)}) sepia(.28)`;
    };
  },
);
def(
  'sound-desk',
  {
    cat: 'demo',
    cue: 'live, on air',
    desc: 'A broadcast desk: ON AIR light, level meters and your shot on the monitor',
    opts: { text: 'ON AIR', color: '#ff3b30' },
  },
  (c) => {
    el(c.under, 'position:absolute;inset:0;background:linear-gradient(#1b1d25,#0a0b10)');
    const L = el(
      c.front,
      abs(300, 110, 480, 130) +
        `border-radius:26px;text-align:center;font:400 96px/134px ${F.tall};letter-spacing:8px;color:#fff`,
      esc(c.o.text),
    );
    fit(L, 420);
    el(
      c.under,
      abs(70, 300, 940, 900) +
        'border-radius:44px;background:linear-gradient(160deg,#4a4d5c,#14151c);box-shadow:0 40px 90px #000',
    );
    const P = el(
      c.front,
      abs(70, 1240, 940, 420) +
        'border-radius:36px;background:linear-gradient(#2c2f3b,#1a1c25);box-shadow:inset 0 3px 2px rgba(255,255,255,.18),0 30px 70px #000',
    );
    const M = Array.from({ length: 8 }, (_, i) => {
        const w = el(
          P,
          abs(40 + i * 76, 40, 52, 340) + 'border-radius:14px;background:#0b0c11;overflow:hidden',
        );
        return el(
          w,
          'position:absolute;left:0;right:0;bottom:0;height:100%;background:linear-gradient(#ff3b30,#ffd23f 30%,#2ee58a 55%);transform-origin:50% 100%',
        );
      }),
      K2 = [0, 1, 2, 3].map((i) => {
        const d = el(
          P,
          abs(674 + (i % 2) * 124, 44 + (i >> 1) * 176, 104, 104) +
            'border-radius:50%;background:conic-gradient(#777,#ddd,#777,#ddd,#777);box-shadow:0 10px 20px #000',
        );
        el(d, abs(47, 8, 10, 34) + 'border-radius:5px;background:#ff5a3c');
        return d;
      });
    return (t) => {
      const on = t < 0.12 ? 0 : t < 0.2 ? 1 : t < 0.27 ? 0.2 : 1;
      L.style.background = on > 0.5 ? c.o.color : '#3b1b1b';
      L.style.boxShadow = `0 0 ${90 * on}px ${c.o.color}`;
      c.window(100, 330, 880, 840, 26);
      M.forEach(
        (d, i) =>
          (d.style.transform = `scaleY(${clamp(0.35 + 0.32 * Math.sin(t * 9 + i * 1.7) + 0.25 * Math.sin(t * 17 + i * 0.9), 0.06, 1)})`),
      );
      K2.forEach((d, i) => put(d, { r: wob(t, 50, 0.6, i) }));
    };
  },
);
def(
  'make-of',
  {
    cat: 'demo',
    cue: 'watch it being made',
    desc: 'Your shot builds in layers: wireframe, grey, colour, then finished',
    opts: { items: 'sketch|shape|colour|done', color: '#7cf0ff' },
  },
  (c) => {
    const I = list(c.o.items),
      v = el(c.front, 'position:absolute;inset:0', '', 'canvas');
    v.width = 270;
    v.height = 480;
    v.style.width = '1080px';
    v.style.height = '1920px';
    const g = v.getContext('2d', { willReadFrequently: true });
    const l = el(c.front, abs(0, c.y(130) + 140, 1080) + 'display:flex;justify-content:center;gap:18px'),
      Q = I.slice(0, 4).map((x) =>
        el(
          l,
          `padding:18px 34px;border-radius:99px;font:700 42px ${F.sans};color:#fff;background:rgba(0,0,0,.5)`,
          esc(x),
        ),
      ),
      bar = el(c.front, abs(0, 0, 1080, 8) + `background:${c.o.color};box-shadow:0 0 40px ${c.o.color}`);
    const sl = (c.D - 0.25) / 4;
    return (t) => {
      const k = Math.min(3, (t / sl) | 0),
        p = E.io(clamp((t - k * sl) / (sl * 0.7)));
      Q.forEach((d, i) => {
        d.style.background = i === k ? c.o.color : 'rgba(0,0,0,.5)';
        d.style.color = i === k ? '#08131a' : '#fff';
      });
      const st = (i) => {
        if (i === 3) return null;
        return i;
      };
      g.clearRect(0, 0, 270, 480);
      if (!c.ctx.im) return;
      const wire = (clipY0, clipY1, mode) => {
        if (clipY1 <= clipY0) return;
        const t2 = wire.c || (wire.c = document.createElement('canvas'));
        t2.width = 270;
        t2.height = 480;
        const q = t2.getContext('2d', { willReadFrequently: true });
        if (mode === 1) q.filter = 'grayscale(1) contrast(.8) brightness(1.1) blur(1.5px)';
        if (mode === 2) q.filter = 'saturate(1.9) contrast(.9) blur(2.5px)';
        q.drawImage(c.ctx.im, 0, 0, 270, 480);
        if (mode === 0) {
          const im = q.getImageData(0, 0, 270, 480),
            d = im.data,
            o = q.createImageData(270, 480),
            e = o.data;
          const G = (i) => d[i] * 0.3 + d[i + 1] * 0.6 + d[i + 2] * 0.1;
          for (let y = 1; y < 479; y++)
            for (let x = 1; x < 269; x++) {
              const i = (y * 270 + x) * 4,
                a = Math.abs(G(i + 4) - G(i - 4)) + Math.abs(G(i + 1080) - G(i - 1080)),
                z = clamp((a - 12) / 40) * 255;
              e[i] = 20 + z * 0.45;
              e[i + 1] = 28 + z * 0.9;
              e[i + 2] = 44 + z;
              e[i + 3] = 255;
            }
          q.putImageData(o, 0, 0);
        }
        g.drawImage(t2, 0, clipY0, 270, clipY1 - clipY0, 0, clipY0, 270, clipY1 - clipY0);
      };
      const cut = 480 * p;
      if (k === 0) {
        wire(0, 480, 0);
      } else {
        if (k < 3) wire(0, cut, k);
        wire(cut, 480, k - 1);
      }
      put(bar, { y: k ? cut * 4 : -20, o: k && p < 1 ? 1 : 0 });
      if (k === 3 && p >= 1) v.style.opacity = 0;
      else v.style.opacity = 1;
    };
  },
);
