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
  E,
  splitWords,
  splitChars,
} = K;
const TAU = Math.PI * 2;
const wave = (p, x, y, w, h, n, r, c) => {
  const d = el(p, abs(x, y, w, h) + 'display:flex;align-items:center;gap:3px');
  const B = Array.from({ length: n }, (_, i) =>
    el(
      d,
      `flex:1;height:${10 + 80 * Math.abs(Math.sin(i * 0.37) * Math.cos(i * 0.13)) * (0.4 + r() * 0.6)}%;background:${c};border-radius:4px`,
    ),
  );
  d.b = B;
  return d;
};
function tracks(p, c, W, o = {}) {
  const r = c.r,
    T = [
      ['#7b61ff', [0.0, 0.22, 0.24, 0.5, 0.52, 0.76, 0.78, 1]],
      ['#ffb020', [0.05, 0.3, 0.42, 0.7]],
      ['#ff5a7a', [0.3, 0.44, 0.62, 0.8]],
    ],
    H = o.h || 84,
    Q = [];
  T.forEach((q, j) => {
    for (let i = 0; i < q[1].length; i += 2) {
      const x = q[1][i] * W,
        w = (q[1][i + 1] - q[1][i]) * W - 8,
        d = el(
          p,
          abs(x, j * (H + 14), w, H) +
            `border-radius:14px;background:${q[0]};overflow:hidden;box-shadow:inset 0 3px 0 rgba(255,255,255,.28)`,
        );
      if (!j) for (let k = 0; k < w / 70; k++) c.pic(d, k + i, abs(k * 70, 16, 68, H - 16) + 'opacity:.75');
      else el(d, abs(16, H / 2 - 9, w * 0.55, 18) + 'border-radius:9px;background:rgba(255,255,255,.55)');
      Q.push(d);
    }
  });
  const a = el(p, abs(0, 3 * (H + 14), W, H) + 'border-radius:14px;background:#123d33;overflow:hidden');
  wave(a, 0, 0, W, H, 90, r, '#2ee5a5');
  Q.push(a);
  return Q;
}
def(
  'timeline-hook',
  {
    cat: 'editing',
    cue: 'edit, first line',
    desc: 'An editor window opens around your shot, clips land on the timeline and play starts',
    opts: { text: 'How this was edited', color: '#ff4d4d' },
  },
  (c) => {
    el(c.under, 'position:absolute;inset:0;background:#0f1015');
    const P = el(c.front, abs(0, 1130, 1080, 790) + 'background:#17181f;border-top:3px solid #2b2d38');
    const tb = el(
        P,
        abs(40, 24, 1000, 64) +
          `display:flex;gap:26px;align-items:center;font:700 32px ${F.mono};color:#c8cbd8`,
      ),
      ru = el(
        P,
        abs(40, 110, 1000, 30),
        Array.from(
          { length: 26 },
          (_, i) =>
            `<i style="position:absolute;left:${i * 40}px;bottom:0;width:2px;height:${i % 5 ? 10 : 24}px;background:#555a6b"></i>`,
        ).join(''),
      ),
      G = el(P, abs(40, 160, 1000, 420)),
      Q = tracks(G, c, 1000),
      ph = el(
        P,
        abs(40, 104, 6, 500) + `background:${c.o.color};box-shadow:0 0 24px ${c.o.color}`,
        `<i style="position:absolute;left:-13px;top:-6px;width:32px;height:32px;border-radius:8px 8px 16px 16px;background:${c.o.color}"></i>`,
      ),
      h = el(
        c.front,
        abs(60, 960, 960) +
          `text-align:center;font:400 120px/1.05 ${F.tall};color:#fff;text-shadow:0 6px 30px #000`,
        esc(c.o.text),
      );
    fit(h, 900, 150);
    return (t) => {
      const p = pr(t, 0, 0.4, 'io');
      c.window(lerp(0, 240, p), lerp(0, 60, p), lerp(1080, 600, p), lerp(1920, 1040, p), 30 * p);
      put(P, { y: lerp(800, 0, p) });
      Q.forEach((d, i) =>
        put(d, {
          y: lerp(-200, 0, pr(t, 0.3 + i * 0.05, 0.55 + i * 0.05, 'back')),
          o: pr(t, 0.3 + i * 0.05, 0.4 + i * 0.05),
        }),
      );
      put(ph, { x: clamp((t - 0.7) / (c.D - 0.5)) * 820 });
      tb.innerHTML = `${icon('play', 34, '#fff')}<span>00:00:${String(((t * 30) % 60) | 0).padStart(2, '0')}</span><span style="margin-left:auto;color:${c.o.color}">● REC</span>`;
      put(h, { s: lerp(1.4, 1, pr(t, 0.5, 0.75, 'in')), o: pr(t, 0.5, 0.65) });
    };
  },
);
def(
  'timeline-strip',
  {
    cat: 'editing',
    cue: 'every second counts',
    desc: 'A slim glass timeline under your chin whose playhead follows the real time',
    opts: { items: 'Hook|Problem|Fix|Ask', color: '#ffd23f' },
  },
  (c) => {
    const y = c.y(190),
      B = el(c.front, abs(50, y, 980, 186) + glass(40)),
      I = list(c.o.items),
      w = 900 / I.length;
    const Q = I.map((x, i) => {
        const d = el(
            B,
            abs(40 + i * w, 34, w - 10, 118) +
              'border-radius:20px;background:rgba(0,0,0,.42);overflow:hidden',
          ),
          f = el(d, `position:absolute;inset:0;background:${c.o.color};transform-origin:0 50%`),
          l = el(
            d,
            `position:absolute;inset:0;text-align:center;font:800 44px/118px ${F.sans};white-space:nowrap`,
            esc(x),
          );
        fit(l, w - 40);
        return { f, l };
      }),
      h = el(
        B,
        abs(37, 14, 8, 158) + 'border-radius:9px;background:#fff;box-shadow:0 0 22px rgba(255,255,255,.8)',
      );
    return (t) => {
      put(B, { y: lerp(140, 0, pr(t, 0, 0.35, 'back')), o: pr(t, 0, 0.1) });
      const p = clamp((t - 0.25) / (c.D - 0.5));
      put(h, { x: p * 890 });
      Q.forEach((q, i) => {
        const k = clamp(p * I.length - i);
        q.f.style.transform = `scaleX(${k})`;
        q.l.style.color = k > 0.5 ? '#15130a' : '#fff';
      });
    };
  },
);
def(
  'timeline-tall',
  {
    cat: 'editing',
    cue: 'timeline, editing',
    desc: 'Glowing tracks fill the wall behind you with a big timecode in front',
    opts: { text: 'THE EDIT', color: '#7cf0ff' },
  },
  (c) => {
    c.scene('background:radial-gradient(circle at 50% 30%,#17223c,#06080f 72%)');
    const G = el(c.behind, abs(-100, 120, 1700, 900) + 'transform-origin:0 0'),
      A = el(G, abs(0, 0, 1700, 400)),
      B = el(G, abs(-180, 470, 1700, 400));
    tracks(A, c, 1700, { h: 92 });
    tracks(B, c, 1700, { h: 92 });
    const ph = el(
        c.behind,
        abs(536, 60, 8, 1100) + `background:${c.o.color};box-shadow:0 0 40px 6px ${c.o.color}`,
      ),
      w = el(
        c.front,
        abs(0, c.y(230) + 40, 1080) +
          `text-align:center;font:400 220px/1 ${F.tall};color:#fff;text-shadow:0 8px 50px rgba(0,0,0,.6)`,
        esc(c.o.text),
      ),
      k = el(
        c.front,
        abs(0, c.y(230) + 280, 1080) +
          `text-align:center;font:700 62px ${F.mono};color:${c.o.color};text-shadow:0 3px 18px #000,0 0 5px #000`,
      );
    fit(w, 940);
    return (t) => {
      put(A, { x: -t * 130 });
      put(B, { x: -t * 70 });
      G.style.transform = `perspective(1900px) rotateX(14deg) scale(${lerp(1.25, 1, pr(t, 0, 0.6))})`;
      const f = (t * 30) | 0;
      k.textContent = `00:0${t | 0}:${String(f % 30).padStart(2, '0')}`;
      put(w, { y: lerp(90, 0, pr(t, 0.15, 0.5, 'back')), o: pr(t, 0.15, 0.3) });
      c.V.perFilter = 'brightness(.95) contrast(1.05)';
      ph.style.opacity = pr(t, 0, 0.2);
    };
  },
);
def(
  'timeline-split',
  {
    cat: 'editing',
    cue: 'cut here',
    desc: 'A blade cuts your shot in two; the halves slide apart and snap back',
    opts: { text: 'CUT', color: '#ff4d4d' },
  },
  (c) => {
    const mk = () => {
        const v = el(c.front, 'position:absolute;inset:0', '', 'canvas');
        v.width = 1080;
        v.height = 1920;
        return v;
      },
      A = mk(),
      B = mk(),
      bg = el(
        c.under,
        'position:absolute;inset:0;background:repeating-linear-gradient(45deg,#15161c 0 40px,#1b1c24 40px 80px)',
      ),
      L = el(c.front, abs(537, 0, 6, 1920) + `background:${c.o.color};box-shadow:0 0 40px ${c.o.color}`),
      w = el(
        c.front,
        abs(440, 850) + `font:400 190px/1 ${F.tall};color:${c.o.color};writing-mode:vertical-rl;display:none`,
        esc(c.o.text),
      ),
      pl = el(
        c.front,
        abs(420, c.fbox.chin + 250, 240, 130) +
          `border-radius:30px;background:${c.o.color};color:#fff;text-align:center;font:400 96px/134px ${F.tall}`,
        esc(c.o.text),
      );
    return (t) => {
      const p = pr(t, 0.35, 0.75, 'back') * (1 - pr(t, c.D - 0.35, c.D - 0.1, 'in')),
        on = t > 0.3;
      for (const v of [A, B]) {
        v.getContext('2d').clearRect(0, 0, 1080, 1920);
        if (on && c.ctx.im) v.getContext('2d').drawImage(c.ctx.im, 0, 0);
      }
      c.V.x = on ? 3000 : 0;
      A.style.clipPath = 'inset(0 50% 0 0 round 0 36px 36px 0)';
      B.style.clipPath = 'inset(0 0 0 50% round 36px 0 0 36px)';
      put(A, { x: -95 * p, y: -28 * p });
      put(B, { x: 95 * p, y: 28 * p });
      put(L, { sy: pr(t, 0.08, 0.3, 'in'), o: on ? 0 : 1 });
      L.style.transformOrigin = '50% 0';
      put(pl, { s: pr(t, 0.3, 0.55, 'back') * (1 - pr(t, c.D - 0.35, c.D - 0.2)) });
    };
  },
);
def(
  'pauses-removed',
  {
    cat: 'editing',
    cue: 'no pauses, bina ruke',
    desc: 'Your sound wave: silent parts turn red, get cut, and the rest slides together',
    opts: { label: 'pauses', done: 'tight', color: '#2ee5a5' },
  },
  (c) => {
    const y = c.y(330),
      B = el(c.front, abs(50, y, 980, 330) + dark(44)),
      r = c.r,
      S = [
        [150, 1],
        [90, 0],
        [210, 1],
        [120, 0],
        [130, 1],
        [80, 0],
        [120, 1],
      ];
    let x = 40;
    const Q = S.map(([w, on]) => {
        const d = el(
          B,
          abs(x, 100, w - 8, 160) +
            `border-radius:18px;background:${on ? '#123d33' : '#26272f'};overflow:hidden`,
        );
        if (on) wave(d, 8, 10, w - 24, 140, Math.round(w / 9), r, c.o.color);
        else el(d, abs(8, 77, w - 24, 6) + 'background:#8b2f38;border-radius:4px');
        d.w = w;
        d.x = x;
        d.on = on;
        x += w;
        return d;
      }),
      l = el(
        B,
        abs(40, 30, 900) + `display:flex;justify-content:space-between;font:700 40px ${F.sans};color:#fff`,
      );
    return (t) => {
      put(B, { y: lerp(180, 0, pr(t, 0, 0.35, 'back')), o: pr(t, 0, 0.1) });
      let sh = 0,
        cut = 0,
        k = 0;
      Q.forEach((d) => {
        let T = 0;
        if (!d.on) {
          T = 0.7 + k * 0.32;
          k++;
          const p = pr(t, T, T + 0.24, 'io');
          d.style.background = t > T - 0.22 ? '#ff3b4e' : '#26272f';
          d.style.transform = `translateX(${-sh}px) scaleX(${1 - p})`;
          d.style.transformOrigin = '0 50%';
          d.style.opacity = 1 - p * 0.6;
          sh += d.w * p;
          if (p >= 1) cut++;
        } else d.style.transform = `translateX(${-sh}px)`;
      });
      const tot = Q.filter((d) => !d.on).length;
      const ce = (900 - (900 - sh)) / 2;
      Q.forEach((d) => (d.style.left = d.x + ce + 'px'));
      l.innerHTML =
        cut < tot
          ? `<span>${esc(c.o.label)}</span><span style="color:#ff5a6c">−${cut}</span>`
          : `<span style="color:${c.o.color}">${esc(c.o.done)}</span>${icon('check', 52, c.o.color)}`;
    };
  },
);
def(
  'oscilloscope',
  {
    cat: 'mood',
    cue: 'sound, awaaz',
    desc: 'A green scope screen draws moving wave shapes behind you',
    opts: { color: '#4dff9e' },
  },
  (c) => {
    const s = c.scene('background:radial-gradient(circle at 50% 35%,#0b2a1c,#030a07 75%)');
    svg(
      s,
      1080,
      1920,
      Array.from(
        { length: 19 },
        (_, i) =>
          `<path d="M0 ${i * 108}H1080M${i * 108} 0V1920" stroke="${c.o.color}" stroke-opacity="${i % 5 ? 0.09 : 0.2}" stroke-width="2"/>`,
      ).join(''),
    );
    const v = el(c.behind, 'position:absolute;inset:0', '', 'canvas');
    v.width = 1080;
    v.height = 1920;
    const g = v.getContext('2d');
    return (t) => {
      g.clearRect(0, 0, 1080, 1920);
      g.lineCap = 'round';
      g.shadowColor = c.o.color;
      const A = pr(t, 0, 0.5, 'back'),
        m = pr(t, 1.1, 1.7, 'io');
      for (const [w, o, b] of [
        [16, 0.22, 50],
        [6, 1, 24],
      ]) {
        g.lineWidth = w;
        g.globalAlpha = o;
        g.shadowBlur = b;
        g.strokeStyle = c.o.color;
        g.beginPath();
        for (let i = 0; i <= 700; i++) {
          const u = i / 700,
            x1 = u * 1080,
            y1 =
              430 +
              Math.sin(u * 26 + t * 13) *
                190 *
                Math.sin(u * Math.PI) *
                (0.55 + 0.45 * Math.sin(t * 5 + u * 9)) *
                A,
            a = u * TAU * 2,
            x2 = 540 + Math.sin(a * 3 + t * 2) * 430,
            y2 = 560 + Math.sin(a * 2 + t * 1.4) * 420,
            x = lerp(x1, x2, m),
            y = lerp(y1, y2, m);
          i ? g.lineTo(x, y) : g.moveTo(x, y);
        }
        g.stroke();
      }
      g.globalAlpha = 1;
      c.V.perFilter = 'brightness(.88) saturate(.8)';
    };
  },
);
def(
  'pixel-type',
  {
    cat: 'statement',
    cue: 'type it, likho',
    desc: 'Chunky pixel letters type out behind you with a soft glow',
    opts: { text: 'NEXT LEVEL', color: '#ff9ad5' },
  },
  (c) => {
    const L = c.o.text.split(' '),
      y = Math.max(110, c.fbox.top - 130),
      H = el(
        c.behind,
        abs(0, y, 1080) +
          `text-align:center;font:400 170px/1.3 ${F.pix};color:${c.o.color};text-shadow:0 0 50px ${c.o.color},0 0 130px ${c.o.color}aa`,
      ),
      B = el(
        c.front,
        abs(0, c.y(200) + 30, 1080) +
          `text-align:center;font:400 150px/1.3 ${F.pix};color:${c.o.color};text-shadow:0 0 44px ${c.o.color},0 6px 26px rgba(0,0,0,.6)`,
      );
    H.textContent = L[0];
    fit(H, 1000, 240);
    B.textContent = L.slice(1).join(' ') || ' ';
    fit(B, 900, 230);
    const b = L.slice(1).join(' ');
    return (t) => {
      c.V.filter = '';
      c.V.bgFilter = `brightness(${1 - 0.45 * c.fade(t, 0.3)})`;
      const p = pr(t, 0.05, 0.6, 'lin'),
        q = pr(t, 0.65, 1.2, 'lin'),
        k = Math.floor(t * 4) % 2 ? '' : '▌';
      H.textContent = typed(L[0], p) + (p < 1 ? '▌' : '');
      B.textContent = b ? typed(b, q) + (p >= 1 && (q < 1 || k) ? '▌' : ' ') : ' ';
    };
  },
);
// a little 12x12 pixel worker, drawn from text
const BOT = [
  '...oooooo...',
  '..owwwwwwo..',
  '..owkwwkwo..',
  '..owwwwwwo..',
  '..owwkkwwo..',
  '...oooooo...',
  '.occcccccco.',
  'oocccyyccoo',
  '.occcccccco.',
  '..occcccco..',
  '..oo....oo..',
  '..oo....oo..',
];
const sprite = (g, x, y, s, t, col) =>
  BOT.forEach((r, j) =>
    [...r].forEach((q, i) => {
      if (q === '.') return;
      let dx = 0,
        dy = 0;
      if (j > 9)
        ((dx = 0),
          (dy =
            (i < 6 ? 1 : -1) * (Math.floor(t * 10) % 2 ? -1 : 0) * (i < 6 ? 1 : 0) +
            (i >= 6 && !(Math.floor(t * 10) % 2) ? -1 : 0)));
      g.fillStyle = { o: '#1b1d2b', w: '#fff4dc', k: '#1b1d2b', c: col, y: '#ffe14d' }[q];
      g.fillRect(Math.round(x + i * s + dx), Math.round(y + (j + dy) * s), s + 0.5, s + 0.5);
    }),
  );
def(
  'pixel-helper',
  {
    cat: 'tech',
    cue: 'does it for me',
    desc: 'A small pixel worker walks along your card, carries each item to Done',
    opts: { items: 'Find photos|Write hook|Post it', color: '#ff7a45' },
  },
  (c) => {
    const I = list(c.o.items),
      n = I.length,
      H = n * 112 + 150,
      y = c.y(H),
      B = el(
        c.front,
        abs(70, y, 940, H) + light(36) + 'border:8px solid #1b1d2b;border-radius:14px;overflow:hidden',
      ),
      Q = I.map((x, i) => {
        const d = el(
            B,
            abs(36, 130 + i * 112, 850, 92) +
              `font:400 32px/92px ${F.pix};color:#1b1d2b;white-space:nowrap;background:#f1f2f7;padding-left:110px`,
            `<span>${esc(x)}</span>`,
          ),
          b = el(d, abs(22, 18, 56, 56) + 'border:7px solid #1b1d2b;background:#fff');
        fit(d.firstChild, 640);
        d.b = b;
        return d;
      }),
      cv = el(B, abs(0, 0, 924, H), '', 'canvas');
    cv.width = 924;
    cv.height = H;
    const g = cv.getContext('2d');
    const sl = (c.D - 0.7) / n;
    return (t) => {
      put(B, { y: lerp(220, 0, pr(t, 0, 0.35, 'back')), o: pr(t, 0, 0.1) });
      g.clearRect(0, 0, 924, H);
      const k = clamp((t - 0.3) / sl, 0, n - 0.001),
        i = k | 0,
        p = k - i,
        x = lerp(i % 2 ? 760 : 30, i % 2 ? 30 : 760, E.io(p));
      const yy = 130 + i * 112 - 96 + Math.abs(Math.sin(t * 14)) * -8;
      sprite(g, x, (t < 0.3 + n * sl ? yy : 130 + (n - 1) * 112 - 96) + 0, 9, t, c.o.color);
      Q.forEach((d, j) => {
        const T = 0.3 + j * sl + sl * 0.55,
          on = t > T;
        d.b.innerHTML = on
          ? `<svg width="42" height="42" viewBox="0 0 7 7"><path d="M1 3h1v1h1v1h1V4h1V3h1V1h1v2H6v1H5v2H3V5H2V4H1z" fill="#1fa463"/></svg>`
          : '';
        d.style.background = on ? '#d9f6e4' : '#f1f2f7';
      });
    };
  },
);
def(
  'pixel-laptop',
  {
    cat: 'tech',
    cue: 'coding, code',
    desc: 'A pixel-art laptop pops open and code types onto its screen',
    opts: { text: 'let idea = note()|let reel = make(idea)|post(reel) // daily|done()', color: '#ffb86b' },
  },
  (c) => {
    const y = c.y(600),
      W = 760,
      x = 160,
      L = list(c.o.text),
      B = el(c.front, abs(x, y, W, 600)),
      sc = el(
        B,
        abs(40, 0, 680, 440) +
          'background:#2b2f45;box-shadow:inset 0 0 0 16px #c9cede,0 0 0 8px #1b1d2b,0 40px 80px rgba(0,0,0,.4);transform-origin:50% 100%;padding:44px 46px',
      ),
      T = L.map(() => el(sc, `font:400 46px/1.55 ${F.crt};color:#e6e9f5;white-space:pre;height:72px`)),
      b = el(B, abs(0, 448, W, 60) + 'background:#aeb4c8;box-shadow:0 0 0 8px #1b1d2b'),
      b2 = el(B, abs(290, 456, 180, 18) + 'background:#7f869e');
    const col = (s) =>
      esc(s)
        .replace(/(\/\/.*)$/, '<span style="color:#7d86a8">$1</span>')
        .replace(/\b(let|return|if)\b/g, '<span style="color:#ff7eb6">$1</span>')
        .replace(/(\w+)\(/g, `<span style="color:${c.o.color}">$1</span>(`);
    const tot = L.join('').length;
    return (t) => {
      const q = step(t, 14);
      put(B, { y: lerp(700, 0, pr(q, 0, 0.3, 'back')) });
      sc.style.transform = `perspective(1200px) rotateX(${lerp(-92, 0, pr(q, 0.2, 0.5, 'back'))}deg)`;
      let n = Math.floor(tot * pr(t, 0.5, Math.min(1.8, c.D - 0.4), 'lin'));
      L.forEach((s, i) => {
        const k = clamp(n, 0, s.length);
        T[i].innerHTML = col(s.slice(0, k)) + (k > 0 && k < s.length ? '█' : '');
        n -= s.length;
      });
    };
  },
);
def(
  'badge-unlock',
  {
    cat: 'growth',
    cue: 'unlocked, mil gaya',
    desc: 'A locked badge shakes, cracks open with light and turns gold',
    opts: { text: 'Unlocked', sub: 'New level', icon: 'star', color: '#ffc53d' },
  },
  (c) => {
    const y = c.y(560),
      R = el(
        c.front,
        abs(540 - 600, y + 190 - 600, 1200, 1200) +
          `background:repeating-conic-gradient(${c.o.color}77 0 7deg,transparent 7deg 20deg);mask:radial-gradient(circle,#000 8%,transparent 60%);-webkit-mask:radial-gradient(circle,#000 8%,transparent 60%)`,
      );
    const hex = 'polygon(50% 0,93% 25%,93% 75%,50% 100%,7% 75%,7% 25%)',
      B = el(c.front, abs(350, y, 380, 380) + 'filter:drop-shadow(0 30px 46px rgba(0,0,0,.5))'),
      o = el(B, `position:absolute;inset:0;clip-path:${hex}`),
      i1 = el(B, `position:absolute;inset:26px;clip-path:${hex};display:grid;place-items:center`),
      l = el(
        c.front,
        abs(90, y + 400, 900) +
          `text-align:center;font:800 100px/1.05 ${F.mont};color:#fff;letter-spacing:-3px;text-shadow:0 6px 34px rgba(0,0,0,.7)`,
        esc(c.o.text),
      ),
      s = el(
        c.front,
        abs(90, y + 510, 900) +
          `text-align:center;font:600 46px ${F.sans};color:${c.o.color};text-shadow:0 3px 16px rgba(0,0,0,.8)`,
        esc(c.o.sub),
      ),
      fl = el(c.front, 'position:absolute;inset:0;background:#fff');
    const T = Math.min(0.95, c.D * 0.4);
    return (t) => {
      const on = t >= T;
      o.style.background = on
        ? `linear-gradient(140deg,#fff3c4,${c.o.color} 40%,#b97a0a)`
        : 'linear-gradient(140deg,#8a8e9c,#4a4d59)';
      i1.style.background = on
        ? `linear-gradient(320deg,#fff0b8,${c.o.color} 45%,#d99412)`
        : 'linear-gradient(#5b5e6c,#3b3d48)';
      const k = on ? c.o.icon : 'lock';
      if (i1.k !== k) {
        i1.innerHTML = icon(k, 170, on ? '#fff' : '#b4b8c6');
        i1.k = k;
      }
      put(B, {
        s: pr(t, 0, 0.3, 'back') * (on ? 1 + 0.22 * Math.exp(-(t - T) * 5) * Math.cos((t - T) * 18) : 1),
        r: on ? 0 : Math.sin(t * 60) * 5 * pr(t, 0.35, T),
        p: 1200,
        ry: on ? 360 * (1 - pr(t, T, T + 0.7)) : 0,
      });
      put(R, { r: t * 28, s: pr(t, T, T + 0.5, 'back'), o: on ? 0.9 : 0 });
      fl.style.opacity = on ? (1 - pr(t, T, T + 0.22)) * 0.85 : 0;
      put(l, { y: lerp(50, 0, pr(t, T + 0.1, T + 0.4, 'back')), o: pr(t, T + 0.1, T + 0.25) });
      put(s, { o: pr(t, T + 0.35, T + 0.6) });
    };
  },
);
def(
  'select-drag',
  {
    cat: 'editing',
    cue: 'bigger, bada',
    desc: 'You get selected like a design layer; a cursor drags the corner and you grow',
    opts: { to: '1.22', color: '#0d99ff', label: 'You' },
  },
  (c) => {
    const f = c.fbox,
      X = Math.max(50, f.cx - 430),
      Y = Math.max(60, f.top - 60),
      W = 860,
      H = 1920 - Y - 240;
    const s = c.scene('background:#e9ebf0');
    svg(
      s,
      1080,
      1920,
      Array.from(
        { length: 36 },
        (_, i) => `<path d="M0 ${i * 60}H1080M${i * 60} 0V1920" stroke="#cfd3dd" stroke-width="2"/>`,
      ).join(''),
    );
    const B = el(
        c.front,
        abs(X, Y, W, H) + `border:6px solid ${c.o.color};transform-origin:50% 100%`,
        [
          [0, 0],
          [1, 0],
          [0, 1],
          [1, 1],
        ]
          .map(
            (q) =>
              `<i style="position:absolute;left:calc(${q[0] * 100}% - 18px);top:calc(${q[1] * 100}% - 18px);width:36px;height:36px;background:#fff;border:6px solid ${c.o.color}"></i>`,
          )
          .join(''),
      ),
      l = el(
        B,
        abs(-6, -66) +
          `background:${c.o.color};color:#fff;font:700 34px/60px ${F.sans};padding:0 22px;border-radius:10px 10px 0 0`,
        esc(c.o.label),
      ),
      n = el(
        B,
        `position:absolute;left:50%;bottom:-74px;transform:translateX(-50%);background:${c.o.color};color:#fff;font:700 34px/58px ${F.sans};padding:0 22px;border-radius:12px`,
      ),
      q = K.cursor(c.front, 84);
    return (t) => {
      const p = pr(t, 0.6, 1.35, 'io'),
        z = lerp(0.72, 0.72 * +c.o.to, p) * lerp(1.38, 1, pr(t, 0, 0.35, 'io'));
      c.person({ s: z });
      c.V.perMask = 'none';
      const w = W * z,
        h = (1920 - Y) * z - 150;
      Object.assign(B.style, {
        left: 540 - w / 2 + 'px',
        top: 1920 - (1920 - Y) * z + 'px',
        width: w + 'px',
        height: h + 'px',
      });
      B.style.opacity = pr(t, 0.3, 0.4);
      n.textContent = Math.round(z * 139) + '%';
      const m = pr(t, 0.3, 0.58, 'io');
      put(q, { x: lerp(1000, 540 + w / 2 - 12, m), y: lerp(1500, 1920 - (1920 - Y) * z - 10, m) });
    };
  },
);
def(
  'rising-checklist',
  {
    cat: 'list',
    cue: 'first, then, phir',
    desc: 'Glass rows rise one at a time, older ones move up and get ticked',
    opts: { items: 'Send your idea|Free first draft|Ready the same week', color: '#3ddc84' },
  },
  (c) => {
    const I = list(c.o.items),
      H = I.length * 142,
      y = c.y(H);
    const Q = I.map((x) => {
      const d = el(
        c.front,
        abs(80, y + (I.length - 1) * 142, 920, 124) +
          glass(62) +
          `display:flex;align-items:center;gap:28px;padding:0 28px;font:700 52px ${F.sans};color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.4)`,
      );
      d.k = el(
        d,
        'flex:none;width:72px;height:72px;border-radius:50%;display:grid;place-items:center;box-shadow:inset 0 0 0 5px rgba(255,255,255,.8)',
      );
      const s = el(d, 'white-space:nowrap', esc(x));
      fit(s, 740);
      return d;
    });
    const sl = (c.D - 0.5) / I.length;
    return (t) =>
      Q.forEach((d, i) => {
        const T = 0.05 + i * sl;
        let up = 0;
        for (let j = i + 1; j < I.length; j++) up += pr(t, 0.05 + j * sl, 0.05 + j * sl + 0.35, 'back');
        put(d, {
          y: lerp(260, 0, pr(t, T, T + 0.4, 'back')) - up * 142,
          s: lerp(0.8, 1, pr(t, T, T + 0.4, 'back')),
          o: pr(t, T, T + 0.12),
        });
        const on = t > T + sl * 0.6;
        d.k.style.background = on ? c.o.color : 'transparent';
        d.k.innerHTML = on ? icon('check', 46, '#fff') : '';
        d.k.style.transform = `scale(${on ? pr(t, T + sl * 0.6, T + sl * 0.6 + 0.25, 'back') : 1})`;
      });
  },
);
def(
  'meadow-slab',
  {
    cat: 'list',
    cue: 'here is my list',
    desc: 'A thick glass slab stands in a sunny meadow with your list engraved on it',
    opts: { title: 'Before you sign', items: 'Read the rate|Ask about fees|Keep a copy' },
  },
  (c) => {
    const S = el(
      c.front,
      'position:absolute;inset:0;background:linear-gradient(#5fb2f5,#cfeaff 46%,#fff3cf 58%)',
    );
    el(
      S,
      abs(640, 170, 300, 300) +
        'border-radius:50%;background:radial-gradient(circle,#fffbe0 30%,rgba(255,240,170,.5) 45%,transparent 70%)',
    );
    const h = (y, co, a, b) =>
      svg(
        S,
        1080,
        1920,
        `<path d="M0 ${y}C270 ${y - a} 540 ${y + b} 810 ${y - a * 0.4}S1080 ${y} 1080 ${y}V1920H0Z" fill="${co}"/>`,
      );
    h(1130, '#7cc47e', 90, 40);
    h(1240, '#54ab58', 50, 60);
    const g = el(
        S,
        abs(150, 420, 780, 1010) +
          'border-radius:60px;background:linear-gradient(135deg,rgba(255,255,255,.62),rgba(255,255,255,.2) 45%,rgba(255,255,255,.38));backdrop-filter:blur(16px) brightness(1.08);box-shadow:inset 0 0 0 3px rgba(255,255,255,.8),inset -14px -14px 34px rgba(255,255,255,.55),18px 24px 0 -4px rgba(190,230,235,.65),0 70px 90px rgba(20,70,30,.35);padding:80px 70px',
      ),
      tt = el(
        g,
        `font:800 82px/1.08 ${F.mont};color:#12324a;letter-spacing:-3px;margin-bottom:50px`,
        esc(c.o.title),
      );
    fit(tt, 640, 190);
    const Q = list(c.o.items).map((x, i) => {
      const d = el(
        g,
        `display:flex;gap:26px;align-items:center;font:600 54px/1.15 ${F.sans};color:#17405c;margin-bottom:44px`,
        `<span style="flex:none;width:64px;height:64px;border-radius:50%;background:#2f9e5b;display:grid;place-items:center">${icon('check', 40)}</span>${esc(x)}`,
      );
      return d;
    });
    h(1450, '#3f9447', 40, 30);
    const cv = el(S, abs(0, 1300, 1080, 620), '', 'canvas');
    cv.width = 1080;
    cv.height = 620;
    const x = cv.getContext('2d'),
      r = c.r,
      G = Array.from({ length: 520 }, () => [
        r() * 1100 - 10,
        150 + r() * 470,
        40 + r() * 90,
        r(),
        r() * 0.6 + 0.2,
      ]).sort((a, b) => a[1] - b[1]);
    return (t) => {
      put(S, { o: pr(t, 0, 0.2) });
      put(g, { y: lerp(900, 0, pr(t, 0.1, 0.7, 'out5')), rx: lerp(18, 0, pr(t, 0.1, 0.8)), p: 1800 });
      Q.forEach((d, i) =>
        put(d, {
          x: lerp(-40, 0, pr(t, 0.6 + i * 0.2, 0.9 + i * 0.2)),
          o: pr(t, 0.6 + i * 0.2, 0.8 + i * 0.2),
        }),
      );
      x.clearRect(0, 0, 1080, 620);
      for (const [a, b, h2, k, q] of G) {
        const s = Math.sin(t * 2.2 + a * 0.01 + k * 3) * 16;
        x.strokeStyle = `hsl(${112 + k * 22} ${46 + k * 14}% ${26 + q * 30}%)`;
        x.lineWidth = 5;
        x.beginPath();
        x.moveTo(a, b);
        x.quadraticCurveTo(a + s * 0.3, b - h2 * 0.6, a + s, b - h2);
        x.stroke();
        if (k > 0.93) {
          x.fillStyle = ['#fff', '#ffd23f', '#ff8fb1'][((a * 7) % 3) | 0];
          for (let e = 0; e < 5; e++) {
            x.beginPath();
            x.arc(a + s + Math.cos(e * 1.257) * 9, b - h2 + Math.sin(e * 1.257) * 9, 7.5, 0, TAU);
            x.fill();
          }
          x.fillStyle = '#e8961a';
          x.beginPath();
          x.arc(a + s, b - h2, 6, 0, TAU);
          x.fill();
        }
      }
    };
  },
);
// whole looks: room, frame and type that belong together
const scene = (id, like, cue, desc, opts, fn) => def(id, { cat: 'scene', like, cue, desc, opts }, fn);
scene(
  'scene-stage',
  'Dark Stage scene',
  'big moment',
  'A dark stage with a spotlight on you, floor glow and one line',
  { text: 'One decision. *A new life.*', color: '#ffd9a0' },
  (c) => {
    const s = c.scene('background:#07070a');
    el(
      s,
      abs(-60, -200, 1200, 1900) +
        `background:conic-gradient(from 0deg at 50% 0%,transparent 158deg,${c.o.color}44 170deg,${c.o.color}77 180deg,${c.o.color}44 190deg,transparent 202deg);filter:blur(16px)`,
    );
    el(
      s,
      abs(40, 1450, 1000, 360) +
        `border-radius:50%;background:radial-gradient(${c.o.color}88,transparent 70%);filter:blur(20px)`,
    );
    el(c.front, abs(0, 1180, 1080, 740) + 'background:linear-gradient(transparent,#07070a 82%)');
    const h = el(
      c.front,
      abs(90, 1330, 900) + `text-align:center;font:600 100px/1.08 ${F.serif};color:#fff;letter-spacing:-3px`,
      esc(c.o.text).replace(/\*(.+?)\*/g, `<span style="color:${c.o.color}">$1</span>`),
    );
    fit(h, 900, 260);
    return (t) => {
      const on = t < 0.1 ? 0.15 : t < 0.18 ? 1 : t < 0.24 ? 0.3 : 1;
      s.style.filter = `brightness(${on})`;
      c.person({ s: 0.88, y: -70 });
      c.V.perFilter = `brightness(${0.92 * on}) contrast(1.12) saturate(.85)`;
      h.style.filter = `blur(${18 * (1 - pr(t, 0.35, 0.9))}px)`;
      put(h, { o: pr(t, 0.35, 0.8) });
    };
  },
);
scene(
  'scene-notes',
  'Editorial Notes scene',
  'note this',
  'Magazine page: your photo column, big serif title and margin notes',
  {
    title: 'What nobody *will* say',
    items: 'Start before you feel ready|Small steps count',
    num: 'No. 4',
    paper: '#f3efe6',
    color: '#c8321f',
  },
  (c) => {
    el(c.under, `position:absolute;inset:0;background:${tex('paper', c.o.paper)}`);
    const n = el(
        c.front,
        abs(70, 96, 940) +
          `display:flex;justify-content:space-between;border-top:5px solid #17130e;padding-top:18px;font:600 32px ${F.sans};color:#17130e`,
        `<span>${esc(c.o.num)}</span><span>Notes</span>`,
      ),
      h = el(
        c.front,
        abs(66, 180, 950) + `font:900 150px/.98 ${F.serif};letter-spacing:-5px;color:#17130e`,
        esc(c.o.title).replace(/\*(.+?)\*/g, `<i style="color:${c.o.color}">$1</i>`),
      );
    fit(h, 940, 320);
    const Y = 230 + h.offsetHeight,
      Q = list(c.o.items).map((x, i) =>
        el(
          c.front,
          abs(690, Y + 70 + i * 330, 330) +
            `border-top:4px solid ${c.o.color};padding-top:20px;font:400 48px/1.18 ${F.ital};color:#17130e`,
          esc(x),
        ),
      );
    return (t) => {
      const p = pr(t, 0, 0.5, 'out5');
      c.window(66, Y + lerp(300, 0, p), 580, 1780 - Y, 4);
      put(h, { y: lerp(60, 0, pr(t, 0.1, 0.5)), o: pr(t, 0.1, 0.35) });
      put(n, { sx: pr(t, 0, 0.4) });
      n.style.transformOrigin = '0 0';
      Q.forEach((d, i) =>
        put(d, {
          y: lerp(40, 0, pr(t, 0.6 + i * 0.3, 0.95 + i * 0.3)),
          o: pr(t, 0.6 + i * 0.3, 0.9 + i * 0.3),
        }),
      );
    };
  },
);
scene(
  'scene-mint',
  'Mint Modular scene',
  'clean, simple',
  'Mint modular blocks: your shot in one block, title, number and tag in the others',
  {
    title: 'Morning plan',
    num: '20 min',
    sub: 'from start to finish',
    tag: 'step 1',
    color: '#bff0d8',
    ink: '#0c3b2c',
  },
  (c) => {
    el(c.under, `position:absolute;inset:0;background:${c.o.color}`);
    const B = (x, y, w, h, bg, co) =>
        el(
          c.front,
          abs(x, y, w, h) + `border-radius:54px;background:${bg};color:${co};overflow:hidden;padding:44px`,
        ),
      a = B(50, 110, 980, 300, '#fff', c.o.ink),
      b = B(690, 440, 340, 480, c.o.ink, c.o.color),
      d = B(690, 950, 340, 480, '#fff36d', c.o.ink),
      e = B(50, 1460, 980, 190, '#fff', c.o.ink);
    const t1 = el(a, `font:800 170px/1.2 ${F.mont};letter-spacing:-8px;white-space:nowrap`, esc(c.o.title));
    fit(t1, 880);
    const n = el(b, `font:800 120px/1 ${F.mont};letter-spacing:-5px;margin-top:20px`, esc(c.o.num));
    fit(n, 250);
    el(b, `font:600 40px/1.2 ${F.sans};position:absolute;left:44px;right:34px;bottom:44px`, esc(c.o.sub));
    el(d, 'width:210px;height:210px;margin:24px auto', icon('check', 210, c.o.ink));
    el(d, `text-align:center;font:800 54px ${F.mont};margin-top:36px`, esc(c.o.tag));
    const pb = el(e, abs(44, 75, 892, 40) + `border-radius:30px;background:${c.o.color};overflow:hidden`),
      pf = el(pb, `height:100%;border-radius:30px;background:${c.o.ink}`);
    return (t) => {
      const p = pr(t, 0.05, 0.5, 'back');
      c.window(50, lerp(1300, 440, p), 610, 990, 54);
      [a, b, d, e].forEach((q, i) => put(q, { s: pr(t, 0.1 + i * 0.1, 0.5 + i * 0.1, 'back') }));
      pf.style.width = clamp(t / c.D) * 100 + '%';
    };
  },
);
scene(
  'scene-warm',
  'Warm Demo scene',
  'let me show you',
  'Warm studio look: soft peach room, your shot in a rounded card with a demo card overlapping',
  { title: 'Let me show you', sub: 'takes 20 seconds', color: '#ffd9bd', accent: '#e8622c' },
  (c) => {
    el(
      c.under,
      `position:absolute;inset:0;background:radial-gradient(circle at 25% 15%,#fff2e6,${c.o.color} 60%,#f5b68c)`,
    );
    const h = el(
      c.front,
      abs(80, 130, 920) + `font:700 128px/1.02 ${F.serif};letter-spacing:-4px;color:#4a2413`,
      esc(c.o.title),
    );
    fit(h, 900, 270);
    const s = el(
        c.front,
        abs(84, 160 + h.offsetHeight) +
          `background:${c.o.accent};color:#fff;font:700 42px ${F.sans};padding:14px 36px;border-radius:99px`,
        esc(c.o.sub),
      ),
      Y = 270 + h.offsetHeight,
      B = el(
        c.front,
        abs(470, 1190, 540, 420) +
          'border-radius:44px;background:#fff;box-shadow:0 40px 90px rgba(120,55,15,.4);overflow:hidden;border:14px solid #fff',
      );
    c.pic(B, 1, 'position:absolute;inset:0;border-radius:30px');
    const q = K.cursor(c.front, 90, 'hand');
    return (t) => {
      const p = pr(t, 0, 0.55, 'back');
      c.window(80, lerp(1700, Y, p), 760, 1500 - Y, 60);
      put(h, { y: lerp(50, 0, pr(t, 0.1, 0.45)), o: pr(t, 0.1, 0.35) });
      put(s, { s: pr(t, 0.4, 0.7, 'back') });
      put(B, {
        y: lerp(400, 0, pr(t, 0.45, 0.85, 'back')),
        r: lerp(12, 3, pr(t, 0.45, 0.9)),
        o: pr(t, 0.45, 0.55),
      });
      const m = pr(t, 0.9, 1.4, 'io');
      put(q, {
        x: lerp(1000, 740, m),
        y: lerp(1800, 1410, m),
        s: Math.abs(t - 1.5) < 0.08 ? 0.82 : 1,
        o: pr(t, 0.85, 0.95),
      });
    };
  },
);
const words8 = ['classic', 'BOUNCE', 'serif', 'Neon', 'type', 'marker'];
scene(
  'scene-type-wall',
  'Caption Styles scene',
  'so many styles',
  'The same word in a wall of different type styles behind you, one lights up at a time',
  { text: 'style', color: '#ffe23f' },
  (c) => {
    c.scene('background:#111218');
    const S = [
        F.tall,
        F.ital,
        F.marker,
        F.neon,
        F.pix,
        F.script,
        F.serif,
        F.mono,
        F.block,
        F.hand,
        F.dm,
        F.type,
      ],
      Q = S.map((f, i) => {
        const d = el(
            c.behind,
            abs((i % 2) * 540, 50 + (i >> 1) * 200, 540, 190) +
              `display:grid;place-items:center;font:400 150px/1 ${f};color:#4a4d5c;white-space:nowrap`,
          ),
          s = el(d, '', esc(c.o.text));
        fit(s, 470, 150);
        return d;
      });
    return (t) => {
      const k = Math.floor(t * 7);
      Q.forEach((d, i) => {
        const o = (i * 5 + 3) % 12 === k % 12 || (i * 5 + 3) % 12 === (k + 5) % 12;
        d.style.color = o ? c.o.color : '#4a4d5c';
        put(d, { s: (o ? 1.12 : 1) * pr(t, i * 0.02, 0.25 + i * 0.02, 'back') });
      });
      c.person({ s: 0.9 });
    };
  },
);
scene(
  'scene-type-stack',
  'Caption Styles 2 scene',
  'pick a style',
  'Cards of type styles flip through under your chin like a deck',
  { items: 'Loud|Quiet|Classy|Handmade|Digital', color: '#6b5bff' },
  (c) => {
    const I = list(c.o.items),
      S = [F.tall, F.ital, F.serif, F.hand, F.pix],
      bg = ['#ffe23f', '#ffffff', '#1c1a17', '#f3ead6', '#0b1a12'],
      co = ['#111', '#111', '#ffe6b8', '#c5321f', '#4dff9e'],
      H = 430,
      y = c.y(H),
      Q = I.map((x, i) => {
        const d = el(
            c.front,
            abs(130, y, 820, H) +
              `border-radius:56px;background:${bg[i % 5]};color:${co[i % 5]};box-shadow:0 34px 70px rgba(0,0,0,.4);display:grid;place-items:center;font:400 230px/1.05 ${S[i % 5]};white-space:nowrap`,
          ),
          s = el(d, '', esc(x));
        fit(s, 680, 300);
        d.style.zIndex = 50 - i;
        return d;
      }),
      sl = (c.D - 0.3) / I.length;
    return (t) => {
      const k = clamp((t - 0.1) / sl, 0, I.length - 1),
        b = k | 0,
        p = E.io(clamp((k - b - 0.6) / 0.4)),
        q = b + p;
      Q.forEach((d, i) => {
        const o = i - q;
        if (o < 0) put(d, { x: -1000 * Math.min(1, -o), r: -24 * Math.min(1, -o), o: o < -0.98 ? 0 : 1 });
        else put(d, { y: o * 26 + lerp(300, 0, pr(t, 0, 0.35, 'back')), s: 1 - o * 0.05, o: o > 3 ? 0 : 1 });
      });
    };
  },
);
