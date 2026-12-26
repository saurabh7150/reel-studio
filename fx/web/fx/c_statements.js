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
  glass,
  dark,
  light,
  svg,
  draw,
  pointOn,
  icon,
  typed,
  splitChars,
  splitWords,
  tex,
  torn,
  wob,
  step,
  smooth,
} = K;
const TAU = Math.PI * 2;
// pick the words marked *like this*
const mark = (s, css) => esc(s).replace(/\*(.+?)\*/g, `<span style="${css}">$1</span>`);
const top = (c) => Math.max(110, c.fbox.top - 150);
def(
  'basic-headline',
  {
    cat: 'statement',
    cue: "here's the thing",
    desc: 'Clean two-line headline, the *marked* word in colour',
    opts: { text: 'Here is the *one thing* nobody tells you', color: '#ffd02e' },
  },
  (c) => {
    const y = c.hasPerson ? c.y(330) : 760,
      B = el(
        c.front,
        abs(80, y, 920) +
          `text-align:center;font:800 104px/1.08 ${F.mont};letter-spacing:-3px;color:#fff;text-shadow:0 6px 44px rgba(0,0,0,.65)`,
      );
    B.innerHTML = mark(c.o.text, `color:${c.o.color}`);
    fit(B, 920, 400);
    const W = [];
    (function w(n) {
      [...n.childNodes].forEach((k) => {
        if (k.nodeType === 3) {
          const f = document.createDocumentFragment();
          k.textContent.split(/(\s+)/).forEach((s) => {
            if (s.trim()) {
              const d = el(null, 'display:inline-block', esc(s), 'span');
              W.push(d);
              f.appendChild(d);
            } else f.append(s);
          });
          k.replaceWith(f);
        } else w(k);
      });
    })(B);
    return (t) =>
      W.forEach((w, i) =>
        put(w, {
          y: lerp(46, 0, pr(t, i * 0.06, 0.35 + i * 0.06, 'back')),
          o: pr(t, i * 0.06, 0.14 + i * 0.06),
        }),
      );
  },
);
def(
  'golden-slam',
  {
    cat: 'emphasis',
    cue: 'the key word',
    desc: 'One big gold word slams in with light rays and sparks',
    opts: { text: 'FREE' },
  },
  (c) => {
    const f = c.fbox,
      R = el(
        c.behind,
        abs(540 - 1100, f.cy - 1100, 2200, 2200) +
          'background:repeating-conic-gradient(rgba(255,205,90,.5) 0 5deg,transparent 5deg 15deg);-webkit-mask:radial-gradient(circle,#000 10%,transparent 62%);mask:radial-gradient(circle,#000 10%,transparent 62%)',
      );
    const w = el(
      c.front,
      abs(30, c.y(300), 1020) +
        `text-align:center;font:400 330px/1.1 ${F.tall};white-space:nowrap;background:linear-gradient(180deg,#fff6cf 8%,#ffd766 34%,#c98309 56%,#ffe69a 66%,#f3a712 92%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 4px 0 #7a4b00) drop-shadow(0 18px 34px rgba(0,0,0,.6))`,
      esc(c.o.text),
    );
    fit(w, 960);
    const S = Array.from({ length: 26 }, () => {
      const d = el(c.front, abs(540, c.y(300) + 170), icon('spark', 24 + c.r() * 40, '#ffe38a'));
      d.a = c.r() * TAU;
      d.v = 250 + c.r() * 430;
      return d;
    });
    return (t) => {
      c.V.bgFilter = c.V.perFilter = `brightness(${1 - 0.45 * c.fade(t, 0.15)})`;
      if (c.V.perFilter) c.V.perFilter = `brightness(${1 - 0.15 * c.fade(t, 0.15)})`;
      put(R, { r: t * 22, o: pr(t, 0.12, 0.4) });
      const p = pr(t, 0, 0.2, 'in');
      put(w, { s: lerp(3.2, 1, p) * (1 + 0.05 * Math.exp(-t * 3) * Math.sin(t * 30)), o: pr(t, 0, 0.12) });
      S.forEach((d, i) => {
        const q = pr(t, 0.18, 1.1 + (i % 4) * 0.2);
        put(d, {
          x: Math.cos(d.a) * d.v * q,
          y: Math.sin(d.a) * d.v * q * 0.75,
          s: Math.sin(q * Math.PI) * 1.3,
          r: t * 90,
          o: t > 0.18 ? 1 : 0,
        });
      });
    };
  },
);
def(
  'cloud-slam',
  {
    cat: 'statement',
    cue: 'big claim',
    desc: 'You float among clouds and a huge word lands behind you',
    opts: { text: 'FREEDOM', color: '#ffffff' },
  },
  (c) => {
    c.scene('background:linear-gradient(#2f7fe0,#8cc4f7 55%,#eaf5ff)');
    const cl = (p, x, y, s, o = 1) => {
      const d = el(
        p,
        abs(x, y, 700, 300) + `filter:blur(${10 * s}px);opacity:${o}`,
        Array.from(
          { length: 9 },
          (_, i) =>
            `<i style="position:absolute;left:${i * 66 + c.r() * 30}px;top:${90 - Math.sin((i / 8) * 3.1) * 90 + c.r() * 50}px;width:${180 + c.r() * 110}px;height:${150 + c.r() * 70}px;border-radius:50%;background:radial-gradient(circle at 45% 30%,#fff 40%,#dfeefc 75%,rgba(223,238,252,0) 100%)"></i>`,
        ).join(''),
      );
      d.k = s;
      return d;
    };
    const C = [cl(c.behind, -150, 240, 1, 0.95), cl(c.behind, 520, 90, 1.2, 0.9)];
    const w = el(
      c.behind,
      abs(0, top(c) - 60, 1080) +
        `text-align:center;font:400 380px/1 ${F.tall};white-space:nowrap;color:${c.o.color};text-shadow:0 30px 60px rgba(20,60,130,.35)`,
      esc(c.o.text),
    );
    fit(w, 1040);
    C.push(
      cl(c.behind, 300, 760, 1),
      cl(c.behind, -280, 980, 1.3),
      cl(c.front, -220, 1500, 1.5),
      cl(c.front, 300, 1560, 1.7),
      cl(c.front, 660, 1440, 1.4),
    );
    return (t) => {
      C.forEach((d, i) =>
        put(d, {
          x: (i % 2 ? -1 : 1) * t * (16 + i * 7),
          s: 1.35,
          y: lerp(i > 4 ? 500 : 0, 0, pr(t, 0, 0.6)),
        }),
      );
      const p = pr(t, 0.1, 0.32, 'in');
      put(w, { s: lerp(2.8, 1, p) + t * 0.01, o: pr(t, 0.1, 0.2) });
      c.person({ y: 14 * Math.sin(t * 1.6) + 20, s: 0.97 });
      c.V.perFilter = 'saturate(1.05) brightness(1.06)';
    };
  },
);
def(
  'sky-reveal',
  {
    cat: 'intro',
    cue: 'opening word',
    desc: 'The room opens into sky and an embossed word rises from the horizon',
    opts: { text: 'NAYA SAAL', top: '#0a4bb5', bottom: '#ffc58a' },
  },
  (c) => {
    const s = c.scene(`background:linear-gradient(${c.o.top},#6fb1ee 52%,${c.o.bottom})`);
    el(
      s,
      abs(290, 560, 500, 500) +
        'border-radius:50%;background:radial-gradient(circle,#fff,rgba(255,240,200,.6) 30%,transparent 70%)',
    );
    const w = el(
      c.behind,
      abs(0, c.hasPerson ? top(c) - 20 : 760, 1080) +
        `text-align:center;font:400 360px/1.05 ${F.tall};white-space:nowrap;background:linear-gradient(#dcecff,#8fc0f2);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 -3px 1px rgba(255,255,255,.95)) drop-shadow(0 7px 3px rgba(8,50,120,.55)) drop-shadow(0 26px 34px rgba(5,40,110,.35))`,
      esc(c.o.text),
    );
    fit(w, 1000);
    return (t) => {
      s.style.clipPath = `circle(${pr(t, 0, 0.7, 'io') * 150}% at 50% 60%)`;
      put(w, { y: lerp(480, 0, pr(t, 0.3, 0.95, 'out5')), o: pr(t, 0.3, 0.5), s: 1 + t * 0.012 });
    };
  },
);
def(
  'headline-wall-sky',
  {
    cat: 'proof',
    cue: 'everyone is talking',
    desc: 'Your own headlines drift past on a blue sky, behind you',
    opts: {
      items:
        'Your first headline goes here|Second line of proof|Third point from your page|One more line|Last line',
      by: 'your page',
    },
  },
  (c) => {
    c.scene('background:linear-gradient(#3d8ff0,#a8d5ff 70%,#eef7ff)');
    const I = list(c.o.items),
      N = 9,
      Q = Array.from({ length: N }, (_, i) => {
        const d = el(
          c.behind,
          abs((i % 2) * 500 + 20 + c.r() * 40, i * 215 - 60, 520) +
            `background:#fff;border-radius:18px;padding:30px 34px;box-shadow:0 26px 60px rgba(20,60,130,.28);color:#14161c;font:700 46px/1.14 ${F.serif}`,
          `<div style="font:600 24px ${F.sans};color:#8a90a0;margin-bottom:12px">${esc(c.o.by)}</div>${esc(I[i % I.length])}`,
        );
        d.a = (c.r() - 0.5) * 7;
        return d;
      });
    return (t) =>
      Q.forEach((d, i) =>
        put(d, {
          y: lerp(500, 0, pr(t, i * 0.07, 0.5 + i * 0.07)) - t * (26 + (i % 3) * 14),
          r: d.a,
          s: pr(t, i * 0.07, 0.4 + i * 0.07, 'back'),
          o: pr(t, i * 0.07, 0.15 + i * 0.07),
        }),
      );
  },
);
def(
  'paper-headline',
  {
    cat: 'hook',
    cue: 'first line',
    desc: 'Torn paper strips slap down, one line of the hook on each',
    opts: { text: 'STOP|doing this|with your money', color: '#e8352a' },
  },
  (c) => {
    const L = list(c.o.text),
      y = c.hasPerson ? c.y(L.length * 170) : 620;
    const Q = L.map((x, i) => {
      const d = el(
        c.front,
        abs(0, y + i * 172, 1080) +
          'display:flex;justify-content:center;filter:drop-shadow(0 14px 16px rgba(0,0,0,.4))',
      );
      const p = el(
        d,
        `padding:20px 58px;background:${i === 0 ? `${c.o.color} ${tex('paper', c.o.color)}` : tex('paper', '#f7f1e2')};color:${i === 0 ? '#fff' : '#17130e'};font:${i === 0 ? `400 150px/1.02 ${F.tall}` : `400 100px/1.15 ${F.type}`};white-space:nowrap;clip-path:${torn(c.r, { n: 46, d: 1.2 })}`,
        esc(x),
      );
      fit(p, 900);
      return d;
    });
    return (t) =>
      Q.forEach((d, i) => {
        const T = 0.06 + i * 0.24,
          p = pr(step(t, 15), T, T + 0.16, 'in');
        put(d, {
          s: lerp(1.7, 1, p),
          r: [-3, 2, -1.5][i % 3] + wob(step(t, 8), 0.3, 1, i),
          y: lerp(-60, 0, p),
          o: t >= T ? 1 : 0,
        });
      });
  },
);
def(
  'torn-cover',
  {
    cat: 'hook',
    cue: 'cover, title',
    desc: 'A torn paper block covers the lower half; the title sits on it like a zine cover',
    opts: { text: 'The first mistake', sub: 'and how to skip it', color: '#f4ecd8', ink: '#18130d' },
  },
  (c) => {
    const y = c.hasPerson ? c.fbox.chin + 70 : 760,
      B = el(c.front, abs(-20, y, 1120, 1920 - y + 60) + 'filter:drop-shadow(0 -16px 22px rgba(0,0,0,.45))');
    const w = el(
      B,
      'position:absolute;inset:0;background:#fff;clip-path:' + torn(c.r, { n: 70, d: 2.2, sides: 't' }),
    );
    const p = el(
      B,
      `position:absolute;inset:16px 0 0;background:${tex('paper', c.o.color)};clip-path:` +
        torn(c.r, { n: 70, d: 2.4, sides: 't' }),
    );
    const a = el(
      p,
      abs(80, 100, 960) + `font:900 170px/.98 ${F.serif};letter-spacing:-5px;color:${c.o.ink}`,
      esc(c.o.text),
    );
    fit(a, 940, 380);
    const b = el(
      p,
      abs(84, 120 + a.offsetHeight, 900) + `font:400 74px/1.1 ${F.hand};color:#c5321f`,
      esc(c.o.sub),
    );
    return (t) => {
      const q = step(t, 14);
      put(B, { y: lerp(900, 0, pr(q, 0, 0.4, 'out5')), r: wob(step(t, 6), 0.15) });
      put(a, { y: lerp(70, 0, pr(q, 0.25, 0.55)), o: pr(q, 0.25, 0.4) });
      b.textContent = typed(c.o.sub, pr(t, 0.6, 1.2, 'lin'));
    };
  },
);
def(
  'paper-chapter',
  {
    cat: 'section',
    cue: 'part two, next',
    desc: 'A full sheet of paper with the chapter number wipes in and out',
    opts: { num: '02', text: 'The real reason', color: '#ef4a2b' },
  },
  (c) => {
    const B = el(c.front, abs(-40, -40, 1160, 2000) + 'filter:drop-shadow(0 0 40px rgba(0,0,0,.6))'),
      p = el(
        B,
        `position:absolute;inset:0;background:${tex('paper', '#f3ead6')};clip-path:${torn(c.r, { n: 60, d: 1.6 })}`,
      );
    const n = el(
      p,
      abs(110, 520) + `font:900 560px/.8 ${F.serif};color:${c.o.color};letter-spacing:-26px`,
      esc(c.o.num),
    );
    const l = svg(
      p,
      900,
      40,
      `<path d="M0 20C150 4 300 34 450 18S760 8 900 22" fill="none" stroke="#1a1510" stroke-width="7" stroke-linecap="round"/>`,
      'left:124px;top:1070px',
    ).querySelector('path');
    const a = el(
      p,
      abs(120, 1130, 920) + `font:900 128px/1.02 ${F.serif};color:#1a1510;letter-spacing:-4px`,
      esc(c.o.text),
    );
    fit(a, 900, 420);
    return (t) => {
      const q = step(t, 15),
        o = pr(q, c.D - 0.35, c.D, 'in');
      put(B, { x: lerp(1300, 0, pr(q, 0, 0.32, 'out5')) - 1300 * o, r: lerp(7, 0, pr(q, 0, 0.35)) - 5 * o });
      put(n, { s: lerp(1.5, 1, pr(q, 0.2, 0.4, 'in')), o: pr(q, 0.2, 0.28) });
      draw(l, pr(t, 0.4, 0.8));
      put(a, { y: lerp(60, 0, pr(q, 0.45, 0.75)), o: pr(q, 0.45, 0.6) });
    };
  },
);
def(
  'section-slam',
  {
    cat: 'section',
    cue: 'first, second, step 2',
    desc: 'Solid colour bars shut like doors with the section title, then open',
    opts: { num: '1', text: 'START HERE', color: '#ff4a1c', color2: '#121212' },
  },
  (c) => {
    const a = el(c.front, abs(0, 0, 1080, 962) + `background:${c.o.color}`),
      b = el(c.front, abs(0, 958, 1080, 962) + `background:${c.o.color2}`);
    const n = el(a, abs(70, 430) + `font:400 560px/.95 ${F.tall};color:#fff`, esc(c.o.num)),
      w = el(b, abs(70, 60, 940) + `font:400 230px/1.02 ${F.tall};color:#fff`, esc(c.o.text));
    fit(w, 940, 560);
    return (t) => {
      const i = pr(t, 0, 0.24, 'in'),
        o = pr(t, c.D - 0.3, c.D, 'io'),
        h = t > 0.24 ? Math.exp(-(t - 0.24) * 10) * Math.sin((t - 0.24) * 60) * 18 : 0;
      put(a, { y: -980 * (1 - i) - 980 * o + h });
      put(b, { y: 980 * (1 - i) + 980 * o + h });
      put(n, { x: lerp(-200, 0, pr(t, 0.2, 0.55, 'out5')), s: 1 });
      put(w, { x: lerp(200, 0, pr(t, 0.2, 0.55, 'out5')) });
    };
  },
);
def(
  'stamp-slam',
  {
    cat: 'emphasis',
    cue: 'approved, rejected, done',
    desc: 'An ink stamp hits with a shake and leaves worn ink',
    opts: { text: 'APPROVED', color: '#13924a', angle: '-11' },
  },
  (c) => {
    const y = c.y(260) + 20,
      id = 'wear' + c.o.text.length;
    const B = el(
      c.front,
      abs(90, y, 900, 270) + 'display:grid;place-items:center',
      `<svg width="0" height="0"><filter id="${id}"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -7 0 0 0 5.5"/><feComposite in="SourceGraphic" operator="in"/></filter></svg>`,
    );
    const s = el(
      B,
      `grid-area:1/1;border:16px solid ${c.o.color};outline:5px solid ${c.o.color};outline-offset:9px;border-radius:20px;color:${c.o.color};background:rgba(255,255,255,.9);font:400 190px/1.12 ${F.tall};letter-spacing:8px;padding:0 46px;white-space:nowrap;filter:url(#${id})`,
      esc(c.o.text),
    );
    fit(s, 760);
    return (t) => {
      const p = pr(t, 0.08, 0.24, 'in'),
        h = t > 0.24 ? Math.exp(-(t - 0.24) * 11) * Math.sin((t - 0.24) * 85) : 0;
      put(B, { s: lerp(3.4, 1, p), r: lerp(+c.o.angle + 14, +c.o.angle, p), o: pr(t, 0.08, 0.16) });
      c.V.x = h * 16;
      c.V.y = h * 24;
      c.V.s = 1.03;
    };
  },
);
def(
  'app-stamp',
  {
    cat: 'cta',
    cue: 'app name',
    desc: 'An app-style icon stamps down and leaves its label',
    opts: { text: 'Your app', icon: 'star', color: '#5b5bff' },
  },
  (c) => {
    const y = c.y(430),
      B = el(
        c.front,
        abs(390, y, 300, 300) +
          `border-radius:70px;background:linear-gradient(160deg,color-mix(in srgb,${c.o.color} 65%,white),${c.o.color} 70%);box-shadow:0 40px 80px rgba(0,0,0,.45),inset 0 4px 4px rgba(255,255,255,.5);display:grid;place-items:center`,
        c.own ? '' : icon(c.o.icon, 170, '#fff'),
      );
    if (c.own) c.pic(B, 0, 'position:absolute;inset:0;border-radius:70px');
    const R = el(c.front, abs(390, y, 300, 300) + `border-radius:70px;border:10px solid ${c.o.color}`),
      l = el(
        c.front,
        abs(90, y + 330, 900) +
          `text-align:center;font:800 74px ${F.mont};color:#fff;text-shadow:0 5px 30px rgba(0,0,0,.6)`,
        esc(c.o.text),
      );
    return (t) => {
      const p = pr(t, 0.05, 0.25, 'in');
      put(B, {
        s: lerp(2.8, 1, p) * (1 - 0.12 * Math.sin(clamp((t - 0.25) / 0.25) * Math.PI)),
        r: lerp(-25, 0, p),
        o: pr(t, 0.05, 0.15),
      });
      const q = pr(t, 0.25, 0.8);
      put(R, { s: 1 + q * 0.9, o: t > 0.25 ? 1 - q : 0 });
      put(l, { y: lerp(50, 0, pr(t, 0.35, 0.65, 'back')), o: pr(t, 0.35, 0.5) });
    };
  },
);
def(
  'slot-word',
  {
    cat: 'emphasis',
    cue: 'which one, kaunsa',
    desc: 'Words spin like a slot reel and lock on yours',
    opts: { text: '*CASH*|GOLD|LUCK|TIME|WORK', lead: 'You need', color: '#ffd23f' },
  },
  (c) => {
    const L = list(c.o.text),
      w = (L.find((x) => x.includes('*')) || L[0]).replace(/\*/g, ''),
      A = L.map((x) => x.replace(/\*/g, '')).filter((x) => x !== w),
      N = 24,
      y = c.y(330);
    const l = el(
      c.front,
      abs(60, y, 960) +
        `text-align:center;font:700 62px ${F.sans};color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.7)`,
      esc(c.o.lead),
    );
    const B = el(
        c.front,
        abs(90, y + 92, 900, 230) +
          dark(44) +
          'overflow:hidden;background:linear-gradient(#050506,#1f2027 30%,#1f2027 70%,#050506)',
      ),
      s = el(
        B,
        '',
        Array.from(
          { length: N + 1 },
          (_, i) =>
            `<div style="height:230px;font:400 176px/236px ${F.tall};text-align:center;color:${i === N ? c.o.color : '#fff'};white-space:nowrap"><span>${esc(i === N ? w : A[i % A.length] || w)}</span></div>`,
        ).join(''),
      );
    [...s.children].forEach((d) => fit(d, 840));
    el(
      B,
      'position:absolute;inset:0;border-radius:44px;box-shadow:inset 0 30px 40px rgba(0,0,0,.75),inset 0 -30px 40px rgba(0,0,0,.75)',
    );
    const T = Math.min(1.35, c.D * 0.6);
    return (t) => {
      const p = clamp(t / T),
        q = 1 - Math.pow(1 - p, 3.2),
        v = 1 - p;
      put(s, { y: -230 * N * q - (p >= 1 ? 0 : 0) });
      s.style.filter = v > 0.12 ? `blur(${v * 5}px)` : 'none';
      put(B, { s: (1 + 0.09 * Math.sin(clamp((t - T) / 0.35) * Math.PI)) * pr(t, 0, 0.25, 'back') });
      put(l, { o: pr(t, 0, 0.2) });
      if (t > T) B.style.boxShadow = `0 0 0 7px ${c.o.color},0 0 90px ${c.o.color}66`;
    };
  },
);
def(
  'giant-two',
  {
    cat: 'statement',
    cue: 'two words, contrast',
    desc: 'Two giant words: one behind your head, one across your chest, moving apart',
    opts: { text: 'MORE|MONEY', color: '#ffffff', color2: '#ffe23f' },
  },
  (c) => {
    const [a, b] = list(c.o.text),
      A = el(
        c.behind,
        abs(0, top(c) - 70, 1080) +
          `text-align:center;font:400 460px/1 ${F.tall};color:${c.o.color};white-space:nowrap`,
        esc(a),
      ),
      B = el(
        c.front,
        abs(0, Math.max(c.fbox.chin + 200, 1180), 1080) +
          `text-align:center;font:400 460px/1 ${F.tall};color:${c.o.color2};white-space:nowrap;mix-blend-mode:normal;text-shadow:0 12px 50px rgba(0,0,0,.4)`,
        esc(b || ''),
      );
    fit(A, 1060);
    fit(B, 1000, 420);
    return (t) => {
      put(A, { x: lerp(-1100, 0, pr(t, 0, 0.35, 'out5')) - t * 9, o: 1 });
      put(B, { x: lerp(1100, 0, pr(t, 0.12, 0.47, 'out5')) + t * 9 });
    };
  },
);
def(
  'giant-two-outline',
  {
    cat: 'statement',
    cue: 'two words, contrast',
    desc: 'The same pair with an outline word that fills up like a gauge',
    opts: { text: 'WORK|LESS', color: '#c9ff3d' },
  },
  (c) => {
    const [a, b] = list(c.o.text),
      mk = (p, y, s) => {
        const d = el(
          p,
          abs(0, y, 1080) +
            `text-align:center;font:400 430px/1.05 ${F.tall};color:transparent;-webkit-text-stroke:6px #fff;white-space:nowrap`,
          esc(s),
        );
        fit(d, 1020, 470);
        const g = d.cloneNode(true);
        g.style.webkitTextStroke = '0';
        g.style.color = c.o.color;
        p.appendChild(g);
        d.g = g;
        return d;
      };
    const A = mk(c.behind, top(c) - 60, a),
      B = mk(c.front, Math.max(c.fbox.chin + 200, 1180), b || '');
    return (t) =>
      [A, B].forEach((d, i) => {
        const q = {
          y: lerp(120, 0, pr(t, i * 0.12, 0.4 + i * 0.12, 'back')),
          o: pr(t, i * 0.12, 0.15 + i * 0.12),
        };
        put(d, q);
        put(d.g, q);
        d.g.style.clipPath = `inset(${100 - 100 * pr(t, 0.35 + i * 0.35, 0.95 + i * 0.35, 'io')}% 0 0 0)`;
      });
  },
);
def(
  'strike-swap',
  {
    cat: 'strike',
    cue: 'not this, that',
    desc: 'The wrong word gets a brush strike and drops; the right one takes its place',
    opts: { text: 'SELL|KEEP', color: '#ff2e2e', good: '#ffffff' },
  },
  (c) => {
    const [a, b] = list(c.o.text),
      y = top(c) - 50,
      A = el(c.behind, abs(0, y, 1080, 420) + 'display:grid;place-items:center'),
      w = el(A, `font:400 400px/1 ${F.tall};color:#fff;white-space:nowrap`, esc(a));
    fit(w, 1000);
    const st = svg(
      A,
      1080,
      420,
      `<path d="M50 236C240 190 420 262 610 206S930 180 1035 214" fill="none" stroke="${c.o.color}" stroke-width="54" stroke-linecap="round"/><path d="M120 280C380 230 640 292 960 246" fill="none" stroke="${c.o.color}" stroke-width="20" stroke-linecap="round" opacity=".8"/>`,
    ).querySelectorAll('path');
    const B = el(
      c.behind,
      abs(0, y, 1080) + `text-align:center;font:400 400px/1 ${F.tall};color:${c.o.good};white-space:nowrap`,
      esc(b || ''),
    );
    fit(B, 1000);
    const T = Math.min(1.05, c.D * 0.45);
    return (t) => {
      put(w, { s: lerp(1.3, 1, pr(t, 0, 0.25)), o: pr(t, 0, 0.1) });
      draw(st[0], pr(t, 0.4, 0.62, 'io'));
      draw(st[1], pr(t, 0.55, 0.72, 'io'));
      const q = pr(t, T, T + 0.4, 'in');
      put(A, { y: q * 1500, r: q * 16, o: 1 });
      put(B, { y: lerp(-420, 0, pr(t, T + 0.12, T + 0.5, 'back')), o: t > T + 0.12 ? 1 : 0 });
    };
  },
);
def(
  'struck-pill',
  {
    cat: 'strike',
    cue: 'without, bina',
    desc: 'A glass pill holds the word, a line crosses it and it dims',
    opts: { text: 'paperwork', lead: 'no more', color: '#ff4d4d' },
  },
  (c) => {
    const y = c.y(190),
      P = el(c.front, abs(0, y, 1080) + 'display:flex;justify-content:center'),
      b = el(
        P,
        glass(120) +
          `padding:34px 70px;font:700 108px/1.1 ${F.sans};color:#fff;letter-spacing:-3px;position:relative;white-space:nowrap;text-shadow:0 2px 14px rgba(0,0,0,.35)`,
        `<span style="opacity:.75;font-weight:500">${esc(c.o.lead)}</span> <b style="position:relative">${esc(c.o.text)}<i style="position:absolute;left:-3%;top:52%;height:14px;width:106%;background:${c.o.color};border-radius:9px;transform-origin:0 50%"></i></b>`,
      );
    fit(b, 780);
    const l = b.querySelector('i'),
      w = b.querySelector('b');
    return (t) => {
      put(P, {
        y: lerp(90, 0, pr(t, 0, 0.4, 'back')),
        s: lerp(0.8, 1, pr(t, 0, 0.4, 'back')),
        o: pr(t, 0, 0.12),
      });
      l.style.transform = `rotate(-2deg) scaleX(${pr(t, 0.55, 0.8, 'io')})`;
      w.style.color = `rgba(255,255,255,${1 - 0.45 * pr(t, 0.75, 1)})`;
    };
  },
);
def(
  'glass-pill',
  {
    cat: 'statement',
    cue: 'short label',
    desc: 'A liquid glass pill stretches open from a dot with your line',
    opts: { text: 'Same day answer', icon: 'spark' },
  },
  (c) => {
    const y = c.y(170),
      P = el(c.front, abs(90, y, 900, 164) + glass(90, 30) + 'overflow:hidden'),
      b = el(
        P,
        `position:absolute;left:0;width:900px;height:100%;display:flex;align-items:center;justify-content:center;gap:28px;font:700 72px ${F.sans};color:#fff;letter-spacing:-2px;white-space:nowrap;text-shadow:0 2px 12px rgba(0,0,0,.3)`,
        icon(c.o.icon, 64, '#fff') + `<span>${esc(c.o.text)}</span>`,
      );
    fit(b.lastChild, 700);
    const g = el(
      P,
      abs(0, 0, 200, 164) + 'background:linear-gradient(100deg,transparent,rgba(255,255,255,.6),transparent)',
    );
    return (t) => {
      const p = pr(t, 0.12, 0.6, 'spring'),
        w = lerp(164, 900, p);
      P.style.width = w + 'px';
      P.style.left = 540 - w / 2 + 'px';
      b.style.left = (w - 900) / 2 + 'px';
      put(P, { s: pr(t, 0, 0.25, 'back') });
      b.style.opacity = pr(t, 0.35, 0.6);
      put(g, { x: lerp(-260, 1000, pr(t, 0.7, 1.5, 'io')) });
    };
  },
);
def(
  'series-tag',
  {
    cat: 'section',
    cue: 'episode, part',
    desc: 'A small series tag with part number slides in and stays out of the way',
    opts: { text: 'Reel basics', num: 'Part 3', color: '#ffe14d' },
  },
  (c) => {
    const B = el(
      c.front,
      abs(60, 250) +
        'display:flex;height:92px;border-radius:22px;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.35)',
    );
    el(
      B,
      `background:#111318;color:#fff;font:700 44px/92px ${F.sans};padding:0 34px;letter-spacing:-1px`,
      esc(c.o.text),
    );
    const n = el(
      B,
      `background:${c.o.color};color:#111318;font:800 44px/92px ${F.mont};padding:0 32px;transform-origin:0 50%`,
      esc(c.o.num),
    );
    return (t) => {
      put(B, { x: lerp(-820, 0, pr(t, 0, 0.45, 'out5')) });
      n.style.transform = `rotateY(${lerp(90, 0, pr(t, 0.35, 0.7, 'back'))}deg)`;
    };
  },
);
def(
  'payoff-tag',
  {
    cat: 'emphasis',
    cue: 'the result',
    desc: 'A swing tag on a string drops down with the payoff',
    opts: { text: '20 minutes', label: 'done in', color: '#ffde3b' },
  },
  (c) => {
    const y = c.hasPerson ? c.fbox.chin + 60 : 640,
      G = el(c.front, abs(0, -60, 1080, 1920) + 'transform-origin:540px 0'),
      G2 = el(c.behind, abs(0, -60, 1080, 1920) + 'transform-origin:540px 0');
    svg(G2, 1080, 1920, `<path d="M540 0V${y + 90}" stroke="#fff" stroke-width="7" stroke-opacity=".9"/>`);
    const B = el(
      G,
      abs(200, y + 60, 680, 330) +
        `background:${c.o.color};clip-path:polygon(12% 0,88% 0,100% 22%,100% 100%,0 100%,0 22%);color:#17150a;text-align:center;padding-top:74px`,
    );
    el(G, abs(516, y + 74, 48, 48) + 'border-radius:50%;background:#23211a;box-shadow:inset 0 0 0 9px #fff');
    el(B, `font:600 48px ${F.sans};opacity:.75`, esc(c.o.label));
    const w = el(B, `font:800 144px/1.15 ${F.mont};letter-spacing:-6px;white-space:nowrap`, esc(c.o.text));
    fit(w, 610);
    return (t) => {
      const d = Math.exp(-t * 2.1);
      const q = { y: lerp(-1700, 0, pr(t, 0, 0.4, 'out5')), r: 9 * d * Math.cos(t * 6.5) };
      put(G, q);
      put(G2, q);
    };
  },
);
def(
  'serif-close',
  {
    cat: 'statement',
    cue: 'last line',
    desc: 'The room darkens and a quiet serif line closes the reel',
    opts: { text: 'Keep it small. *Do it daily.*', color: '#ffd9a0' },
  },
  (c) => {
    const S = el(c.front, 'position:absolute;inset:0;background:rgba(8,8,11,.5)'),
      B = el(S, abs(100, 0, 880, 1800) + 'display:flex;align-items:center;text-align:center'),
      a = el(
        B,
        `width:100%;font:400 140px/1.08 ${F.ital};color:#fff;letter-spacing:-3px`,
        mark(c.o.text, `font-style:italic;color:${c.o.color}`),
      ),
      l = el(S, abs(440, 1500, 200, 4) + `background:${c.o.color}`);
    fit(a, 880, 800);
    return (t) => {
      const m = pr(t, 0, 0.45);
      c.V.blur = 26 * m;
      c.V.s = 1 + 0.08 * m;
      c.V.filter = `brightness(${1 - 0.45 * m}) saturate(${1 - 0.4 * m})`;
      put(S, { o: m });
      a.style.filter = `blur(${lerp(22, 0, pr(t, 0.25, 0.95))}px)`;
      put(a, { o: pr(t, 0.25, 0.8), s: lerp(1.06, 1, pr(t, 0.2, c.D)) });
      put(l, { sx: pr(t, 0.7, 1.2, 'io') });
    };
  },
);
def(
  'drop-in',
  {
    cat: 'intro',
    cue: 'intro, entry',
    desc: 'You drop into frame from above with a squash and a dust ring',
    opts: { color: '#ffcf33' },
  },
  (c) => {
    const s = c.scene(`background:${c.o.color}`);
    el(
      s,
      'position:absolute;inset:0;background:radial-gradient(circle at 50% 45%,rgba(255,255,255,.55),transparent 60%)',
    );
    const D = Array.from({ length: 18 }, (_, i) => {
      const d = el(c.front, abs(500, 1780, 90, 90) + 'border-radius:50%;background:#fff');
      d.s = i % 2 ? 1 : -1;
      d.v = 0.35 + c.r();
      return d;
    });
    return (t) => {
      const p = pr(t, 0.05, 0.38, 'in'),
        k = t > 0.38 ? Math.exp(-(t - 0.38) * 7) * Math.sin((t - 0.38) * 26) : 0;
      c.person({
        y: lerp(-2100, 0, p),
        sy: (t < 0.38 ? 1.1 : 1) - k * 0.14,
        sx: (t < 0.38 ? 0.94 : 1) + k * 0.12,
      });
      D.forEach((d, i) => {
        const q = pr(t, 0.38, 1);
        put(d, {
          x: d.s * q * 620 * d.v,
          y: -q * 150 * d.v,
          s: q * 2.1 * d.v,
          o: t > 0.38 ? (1 - q) * 0.9 : 0,
        });
      });
      c.V.y = k * 30;
    };
  },
);
def(
  'handwritten-aside',
  {
    cat: 'emphasis',
    cue: 'by the way, waise',
    desc: 'A handwritten side note with a curly arrow pointing at you',
    opts: { text: 'yes, really!', color: '#ffffff', side: 'left' },
  },
  (c) => {
    const f = c.fbox,
      R = c.o.side === 'right',
      x = R ? 640 : 40,
      y = Math.max(70, f.top - 90),
      w = el(
        c.front,
        abs(x, y, 420) +
          `font:700 100px/.95 ${F.hand};color:${c.o.color};text-shadow:0 3px 18px rgba(0,0,0,.65)`,
      );
    w.textContent = c.o.text;
    fit(w, 410, 240);
    const p = svg(
      c.front,
      330,
      230,
      `<g fill="none" stroke="${c.o.color}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" ${R ? 'transform="translate(330,0) scale(-1,1)"' : ''}><path d="M20 10C10 110 80 170 150 120S130 30 110 90 180 200 290 170"/><path d="M246 140L294 170 258 214"/></g>`,
      `left:${R ? 610 : 130}px;top:${y + w.offsetHeight + 10}px;filter:drop-shadow(0 3px 8px rgba(0,0,0,.6))`,
    ).querySelectorAll('path');
    return (t) => {
      w.textContent = typed(c.o.text, pr(t, 0, 0.6, 'lin'));
      put(w, { r: R ? 5 : -5 + wob(step(t, 6), 0.5) });
      draw(p[0], pr(t, 0.55, 1, 'io'));
      draw(p[1], pr(t, 1, 1.15));
    };
  },
);
def(
  'crayon-circle',
  {
    cat: 'emphasis',
    cue: 'this one, yahi',
    desc: 'A crayon writes your word, circles it and adds rays',
    opts: { text: 'YAHI!', color: '#ff3d2e' },
  },
  (c) => {
    const y = c.y(330),
      fl = 'cr' + c.o.text.length;
    const s = svg(
      c.front,
      1080,
      1920,
      `<filter id="${fl}" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".07" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter><g filter="url(#${fl})" fill="none" stroke="${c.o.color}" stroke-linecap="round"><path d="M250 ${y + 190}C210 ${y + 30} 480 ${y - 10} 640 ${y + 10}S930 ${y + 90} 880 ${y + 210} 560 ${y + 350} 400 ${y + 320} 190 ${y + 230} 290 ${y + 70}" stroke-width="15"/>${Array.from(
        { length: 9 },
        (_, i) => {
          const a = (i / 9) * TAU + 0.2;
          return `<path d="M${560 + Math.cos(a) * 400} ${y + 165 + Math.sin(a) * 225}L${560 + Math.cos(a) * 490} ${y + 165 + Math.sin(a) * 290}" stroke-width="13"/>`;
        },
      ).join('')}</g>`,
    ).querySelectorAll('g path');
    const w = el(
      c.front,
      abs(280, y + 58, 560) +
        `text-align:center;font:400 190px/1.1 ${F.marker};color:${c.o.color};white-space:nowrap;filter:url(#${fl})`,
      esc(c.o.text),
    );
    fit(w, 520);
    return (t) => {
      const q = step(t, 12);
      w.textContent = typed(c.o.text, pr(q, 0, 0.5, 'lin'));
      put(w, { r: -3 + wob(q, 0.4, 3) });
      draw(s[0], pr(q, 0.5, 0.95, 'io'));
      for (let i = 1; i < s.length; i++) draw(s[i], pr(q, 0.95 + i * 0.03, 1.1 + i * 0.03));
    };
  },
);
