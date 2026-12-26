// Captions that follow the words. Words come from the plan: [{w:"text", s:start, e:end}], mark a key word as "*word*".
import { def } from '../engine.js';
import * as K from '../kit.js';
import { inkOn } from '../paper.js';
const {
  el,
  put,
  pr,
  abs,
  F,
  fit,
  esc,
  clamp,
  lerp,
  glass,
  dark,
  light,
  svg,
  draw,
  icon,
  typed,
  tex,
  torn,
  wob,
  step,
  E,
  chars,
  rng,
} = K;
const TAU = Math.PI * 2;
const SAMPLE = 'Your phone can make a *film* today without a big crew. You *keep* the idea and press record';
function phrases(c, max) {
  let W = c.words.length
    ? c.words
    : SAMPLE.split(' ').map((w, i) => ({ w, s: 0.1 + i * 0.27, e: 0.1 + i * 0.27 + 0.25 }));
  W = W.map((x) => {
    const k = /^\*.*\*[.,!?।]*$/.test(x.w);
    return { t: x.w.replace(/\*/g, ''), s: x.s, e: x.e, k, last: x.last };
  });
  const P = [];
  let p = [];
  W.forEach((w, i) => {
    p.push(w);
    const n = W[i + 1];
    if (
      p.length >= max ||
      !n ||
      w.last || // the scene ends here
      n.s - w.e > 0.38 ||
      /[.!?।]$/.test(w.t) ||
      (/,$/.test(w.t) && p.length > 1)
    ) {
      const before = P.at(-1);
      // a lonely last word of a scene joins the line before
      if (
        w.last &&
        p.length === 1 &&
        max > 2 &&
        before &&
        !before.at(-1).last &&
        !/[.!?।]$/.test(before.at(-1).t)
      )
        before.push(w);
      else P.push(p);
      p = [];
    }
  });
  return P.map((p, i) => {
    if (!p.some((w) => w.k)) {
      const b = p.reduce((a, w) => (w.t.length > a.t.length ? w : a), p[0]);
      if (b.t.length > 4 || /\d/.test(b.t)) b.k = true;
    }
    return {
      w: p,
      s: Math.max(0, p[0].s - 0.04),
      e: P[i + 1] ? Math.min(P[i + 1][0].s - 0.04, p.at(-1).e + 0.7) : p.at(-1).e + 0.6,
    };
  });
}
const cap = (name, like, desc, o, S) =>
  def(
    'cap-' + name,
    {
      cat: 'captions',
      like: like + (like ? ' captions' : ''),
      cue: 'while you talk',
      desc,
      hold: true,
      opts: { y: '', color: '#ffffff', hl: '#ffe23f', size: '1', words: '', ...o },
    },
    (c) => {
      const n = +c.o.words || S.n || 3,
        P = phrases(c, n),
        H = S.h || 260,
        Y = c.o.y !== '' ? +c.o.y * 1920 : S.y ? S.y(c) : c.y(H) + 20;
      const live = P.map((p, pi) => {
        const b = el(
          S.behind ? c.behind : c.front,
          abs(S.x ?? 70, Y, S.w ?? 940, S.fixed ? H : null) +
            `text-align:${S.align || 'center'};${S.box ? S.box(c, pi) : ''}`,
        );
        const inn = S.inner ? el(b, S.inner(c, pi)) : b;
        const A = p.w.map((w, i) => {
          const d = el(
            inn,
            `display:${S.disp || 'inline-block'};white-space:pre;margin:${S.gap || '0 .13em'};${S.css(c, w, i, pi)}`,
            '',
            'span',
          );
          d.w = w;
          d.i = i;
          d.txt = S.up ? w.t.toUpperCase() : S.low ? w.t.toLowerCase() : w.t;
          d.textContent = d.txt;
          if (S.word) S.word(c, d, w, i);
          return d;
        });
        const z = parseFloat(getComputedStyle(b).fontSize) * +c.o.size;
        b.style.fontSize = z + 'px';
        fit(b, (S.w ?? 940) - (S.pad || 0), S.maxh || 420);
        if (S.done) S.done(c, b, A, inn);
        return { p, b, inn, A, pi };
      });
      return (t) => {
        for (const L of live) {
          const on = t >= L.p.s && t < L.p.e;
          L.b.style.display = on ? '' : 'none';
          if (!on) continue;
          const u = t - L.p.s,
            left = L.p.e - t;
          S.line && S.line(c, L.b, u, left, L);
          L.A.forEach((d, i) => {
            const a = t - d.w.s,
              act = t >= d.w.s - 0.02 && (!L.A[i + 1] || t < L.A[i + 1].w.s - 0.02);
            S.act(c, d, a, act, u, L, left);
          });
        }
      };
    },
  );
const SH = 'text-shadow:0 5px 26px rgba(0,0,0,.65),0 2px 5px rgba(0,0,0,.5);',
  OUT = (w, c = '#000') => `-webkit-text-stroke:${w}px ${c};paint-order:stroke fill;`;
const pop = (d, a, o = {}) =>
  put(d, {
    s: lerp(o.from ?? 0.6, 1, pr(a, 0, o.t ?? 0.18, 'back')),
    y: lerp(o.y ?? 0, 0, pr(a, 0, o.t ?? 0.18)),
    o: clamp(a / 0.05 + 0.0) * (a >= -0.02 ? 1 : 0),
  });
const vis = (d, a) => {
  d.style.opacity = a >= -0.02 ? 1 : 0;
};
const SCRAPS = ['#fbf7ee', '#f5b72e', '#fbf7ee', '#fbf7ee', '#e2412e'];
cap(
  'paper',
  '',
  'Each word is a little strip of cut paper that lands crooked; the key word is on a coloured strip',
  { color: '#1b1530', hl: '#e2412e' },
  {
    n: 4,
    up: 1,
    h: 200,
    y: () => 1290,
    gap: '7px 5px',
    maxh: 330,
    box: () => `font:400 80px/1.12 ${F.tall};letter-spacing:.5px;`,
    css: (c, w, i) => {
      const bg = w.k ? c.o.hl : '#fbf7ee';
      return `color:${w.k ? inkOn(c.o.hl) : c.o.color};background:${tex('paper', bg)};padding:.05em .2em .07em;border-radius:5px;box-shadow:0 1px 0 rgba(255,255,255,.6) inset,0 3px 0 rgba(27,21,48,.35),4px 9px 12px rgba(20,8,30,.4);`;
    },
    act: (c, d, a, act, u, L) => {
      const s = step(Math.max(0, a), 12),
        turn = (((L.pi * 7 + d.i * 5) % 5) - 2) * 0.9;
      put(d, { s: lerp(1.35, 1, pr(s, 0, 0.16)), r: turn + lerp(9, 0, pr(s, 0, 0.16)), y: act ? -5 : 0, o: a >= -0.03 ? 1 : 0 });
    },
  },
); // prettier-ignore
cap(
  'basic',
  'Basic',
  'Clean white words, the spoken one brightens',
  {},
  {
    n: 5,
    box: () => `font:700 76px/1.16 ${F.sans};letter-spacing:-2px;${SH}`,
    css: (c) => `color:${c.o.color}`,
    act: (c, d, a, act) => {
      d.style.opacity = act ? 1 : a > 0 ? 0.92 : 0.5;
    },
  },
);
cap(
  'blue-italic',
  'Blue Italic',
  'Soft blue italic serif, words drift in',
  { color: '#cfe2ff', hl: '#6fa8ff' },
  {
    n: 4,
    box: () => `font:italic 400 112px/1.05 ${F.ital};letter-spacing:-3px;${SH}`,
    css: (c, w) => `color:${w.k ? c.o.hl : c.o.color}`,
    act: (c, d, a) => {
      d.style.filter = `blur(${12 * (1 - pr(a, 0, 0.25))}px)`;
      put(d, { x: lerp(26, 0, pr(a, 0, 0.3)), o: clamp(a / 0.18) });
    },
  },
);
cap(
  'boot',
  'Bootzy',
  'Thick chunky letters with a deep stacked shadow that stomp in',
  { hl: '#ff7a1a' },
  {
    n: 2,
    up: 1,
    box: () => `font:400 128px/1.12 ${F.block};letter-spacing:-6px`,
    css: (c, w) =>
      `color:${w.k ? c.o.hl : c.o.color};text-shadow:0 5px 0 #1b1430,0 10px 0 #1b1430,0 15px 0 #1b1430,0 28px 30px rgba(0,0,0,.5);-webkit-text-stroke:7px #1b1430;paint-order:stroke fill`,
    act: (c, d, a, act) =>
      put(d, {
        y: lerp(-90, 0, pr(a, 0, 0.16, 'in')),
        sy: 1 - 0.18 * Math.exp(-Math.max(0, a - 0.16) * 14) * (a > 0.16 ? 1 : 0),
        r: d.i % 2 ? 2 : -2,
        o: a >= 0 ? 1 : 0,
      }),
  },
);
cap(
  'bounce',
  'Bounce',
  'Words hop up like a ball as they are said',
  { hl: '#7dff6a' },
  {
    n: 3,
    box: () => `font:800 104px/1.12 ${F.mont};letter-spacing:-4px;${SH}`,
    css: (c) => `color:${c.o.color}`,
    act: (c, d, a, act) => {
      d.style.color = act ? c.o.hl : c.o.color;
      put(d, { y: lerp(110, 0, pr(a, 0, 0.42, 'bounce')), o: a >= -0.02 ? 1 : 0 });
    },
  },
);
cap(
  'caps-key',
  'Caps Keyword',
  'Small calm words, the key word in huge capitals on its own line',
  { hl: '#ffffff' },
  {
    n: 4,
    box: () => `font:500 60px/1.1 ${F.sans};${SH}`,
    css: (c, w) =>
      w.k
        ? `display:block;font:400 3.500em/1.12 ${F.tall};margin-top:.04em;color:${c.o.hl};letter-spacing:0`
        : `color:${c.o.color}`,
    word: (c, d, w) => {
      if (w.k) d.textContent = d.txt = w.t.replace(/[.,]$/, '').toUpperCase();
    },
    act: (c, d, a) =>
      d.w.k
        ? put(d, { s: lerp(1.5, 1, pr(a, 0, 0.16, 'in')), o: clamp(a / 0.06) })
        : put(d, { y: lerp(18, 0, pr(a, 0, 0.2)), o: clamp(a / 0.1) }),
  },
);
cap(
  'outline',
  'Caption style B',
  'Heavy white capitals, black outline, the spoken word turns yellow and lifts',
  {},
  {
    n: 3,
    up: 1,
    box: () => `font:400 134px/1.06 ${F.tall};letter-spacing:1px`,
    css: () => OUT(16),
    act: (c, d, a, act) => {
      d.style.color = act ? c.o.hl : c.o.color;
      put(d, { s: act ? 1.09 : 1, y: act ? -6 : 0 });
    },
  },
);
cap(
  'karaoke',
  'Caption style C',
  'A colour fills each word from left to right in time',
  { hl: '#ff4f7b' },
  {
    n: 4,
    box: () =>
      `font:800 96px/1.15 ${F.pop};letter-spacing:-3px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.6))`,
    css: () => `-webkit-background-clip:text;color:transparent`,
    act: (c, d, a) => {
      const p = clamp(a / Math.max(0.08, d.w.e - d.w.s)) * 100;
      d.style.backgroundImage = `linear-gradient(90deg,${c.o.hl} ${p}%,${c.o.color} ${p}%)`;
      d.style.webkitBackgroundClip = 'text';
    },
  },
);
cap(
  'block-slide',
  'Caption style D',
  'A solid block slides from word to word',
  { hl: '#5b5bff' },
  {
    n: 4,
    box: () => `font:800 92px/1.34 ${F.mont};letter-spacing:-3px;${SH}`,
    gap: '0 .06em',
    css: (c) => `color:${c.o.color};padding:0 .16em;position:relative;z-index:1`,
    done: (c, b, A) => {
      b.k = el(b, `position:absolute;left:0;top:0;border-radius:20px;background:${c.o.hl};z-index:0`);
    },
    line: (c, b, u, l, L) => {
      let i = 0;
      L.A.forEach((d, j) => {
        if (u + L.p.s >= d.w.s - 0.02) i = j;
      });
      const d = L.A[i],
        q = L.A[Math.max(0, i - 1)],
        p = i ? pr(u + L.p.s - d.w.s, 0, 0.14) : 1,
        m = (k) => lerp(q[k], d[k], p);
      Object.assign(b.k.style, {
        left: m('offsetLeft') + 'px',
        top: m('offsetTop') + 'px',
        width: m('offsetWidth') + 'px',
        height: m('offsetHeight') + 'px',
      });
    },
    act: () => {},
  },
);
cap(
  'underline',
  'Caption style E',
  'Quiet words with a hand-drawn underline that follows the key word',
  { hl: '#ff5a36' },
  {
    n: 4,
    box: () => `font:700 92px/1.25 ${F.sans};letter-spacing:-4px;${SH}`,
    css: (c) => `color:${c.o.color};position:relative`,
    done: (c, b, A) =>
      A.forEach((d) => {
        if (!d.w.k) return;
        const w = d.offsetWidth;
        d.u = svg(
          d,
          w,
          40,
          `<path d="M4 22C${w * 0.3} 6 ${w * 0.6} 34 ${w - 4} 14" fill="none" stroke="${c.o.hl}" stroke-width="13" stroke-linecap="round"/>`,
          `top:${d.offsetHeight * 0.86}px`,
        ).querySelector('path');
      }),
    act: (c, d, a) => {
      put(d, { o: clamp(a / 0.1), y: lerp(14, 0, pr(a, 0, 0.18)) });
      d.u && draw(d.u, pr(a, 0.08, 0.4, 'io'));
    },
  },
);
cap(
  'chalk',
  'Chalk Scribble',
  'Chalk handwriting with dusty edges, scribbled in letter by letter',
  { color: '#fdfaf0', hl: '#ffd87a' },
  {
    n: 3,
    box: () => `font:400 128px/1.1 ${F.marker};filter:drop-shadow(0 3px 10px rgba(0,0,0,.55))`,
    css: (c, w) =>
      `color:${w.k ? c.o.hl : c.o.color};-webkit-mask:${tex('grain')};-webkit-mask-size:190px;mask-mode:alpha`,
    done: (c, b, A) =>
      A.forEach((d) => {
        d.style.webkitMask = 'none';
        d.style.width = d.offsetWidth + 'px';
        d.style.textAlign = 'left';
        b.insertAdjacentHTML('afterbegin', '');
      }),
    act: (c, d, a) => {
      d.textContent = typed(d.txt, a / Math.max(0.12, (d.w.e - d.w.s) * 0.9)) || ' ';
      put(d, { r: wob(step(a + 2, 8), 0.8, 1, d.i), y: wob(step(a + 2, 8), 1.6, 1.3, d.i) });
    },
  },
);
cap(
  'cheesy',
  'Cheesy Bounce',
  'Fat rounded yellow letters that wobble like jelly',
  { color: '#ffd21f', hl: '#ff6b2c' },
  {
    n: 2,
    box: () => `font:800 158px/1 ${F.round};letter-spacing:-4px`,
    css: (c, w) =>
      `color:${w.k ? c.o.hl : c.o.color};${OUT(18, '#fff')}filter:drop-shadow(0 12px 0 rgba(120,60,0,.55)) drop-shadow(0 20px 18px rgba(0,0,0,.35))`,
    act: (c, d, a) => {
      const w = Math.exp(-Math.max(0, a) * 4) * Math.sin(a * 22);
      put(d, {
        sx: pr(a, 0, 0.12) * (1 + 0.2 * w),
        sy: pr(a, 0, 0.12) * (1 - 0.2 * w),
        r: d.i % 2 ? 3 : -3,
        o: a >= 0 ? 1 : 0,
      });
    },
  },
);
cap(
  'classic',
  'Classic',
  'Film subtitle: two calm lines on a soft black strip',
  {},
  {
    n: 7,
    h: 180,
    box: () => `font:600 58px/1.34 ${F.sans}`,
    inner: () =>
      'display:inline;background:rgba(0,0,0,.72);box-decoration-break:clone;-webkit-box-decoration-break:clone;padding:.1em .34em;border-radius:12px',
    gap: '0 .12em',
    disp: 'inline',
    css: (c) => `color:${c.o.color}`,
    act: () => {},
  },
);
cap(
  'clean-pop',
  'Clean Pop',
  'One or two words at a time, simple crisp pop',
  {},
  {
    n: 2,
    box: () => `font:800 138px/1.05 ${F.sans};letter-spacing:-7px;${SH}`,
    css: (c, w) => `color:${w.k ? c.o.hl : c.o.color}`,
    act: (c, d, a) => pop(d, a),
  },
);
cap(
  'command',
  'Command',
  'A command line types what you say',
  { color: '#d8ffe4', hl: '#39ff88' },
  {
    n: 5,
    h: 200,
    align: 'left',
    fixed: 1,
    box: () => dark(26) + `padding:44px 46px 40px;font:500 62px/1.35 ${F.mono}`,
    pad: 100,
    maxh: 180,
    gap: '0 .5em 0 0',
    css: (c) => `color:${c.o.color}`,
    done: (c, b, A) => {
      b.insertBefore(
        el(null, `display:inline-block;color:${c.o.hl};margin-right:.4em`, '›', 'span'),
        b.firstChild,
      );
      b.k = el(
        b,
        `display:inline-block;width:.55em;height:1em;background:${c.o.hl};vertical-align:-.15em`,
        '',
        'span',
      );
    },
    act: (c, d, a) => {
      d.textContent = typed(d.txt, a / 0.14);
      d.style.display = a >= 0 ? 'inline-block' : 'none';
    },
  },
);
cap(
  'editorial',
  'Editorial Highlight',
  'Magazine serif, a marker pen swipes behind the key word',
  { hl: '#ffe44d', color: '#ffffff' },
  {
    n: 4,
    box: () => `font:700 100px/1.16 ${F.serif};letter-spacing:-4px;${SH}`,
    css: (c, w) => (w.k ? `padding:0 .14em;text-shadow:none;color:${c.o.color}` : `color:${c.o.color}`),
    act: (c, d, a) => {
      put(d, { o: clamp(a / 0.12), y: lerp(16, 0, pr(a, 0, 0.2)) });
      if (d.w.k) {
        const p = pr(a, 0.04, 0.32, 'io');
        d.style.background = `linear-gradient(100deg,${c.o.hl} ${p * 100}%,transparent ${p * 100}%) 0 55%/100% 78% no-repeat`;
        d.style.color = p > 0.5 ? '#17130a' : c.o.color;
      }
    },
  },
);
cap(
  'breakup',
  'Explosive Breakup',
  'Big words that burst into flying pieces before the next line',
  { hl: '#ff3b30' },
  {
    n: 2,
    up: 1,
    box: () => `font:400 180px/1 ${F.tall};${SH}`,
    css: (c, w) => `color:${w.k ? c.o.hl : c.o.color}`,
    done: (c, b, A) =>
      A.forEach((d) => {
        d.textContent = '';
        d.L = chars(d.txt).map((x) => el(d, 'display:inline-block', esc(x), 'span'));
        d.L.forEach((l) => {
          l.a = c.r() * TAU;
          l.v = 300 + c.r() * 500;
          l.q = (c.r() - 0.5) * 700;
        });
      }),
    act: (c, d, a, act, u, L, left) => {
      const p = 1 - clamp(left / 0.2);
      put(d, { s: lerp(1.7, 1, pr(a, 0, 0.12, 'in')), o: a >= 0 ? 1 : 0 });
      d.L.forEach((l) =>
        put(l, {
          x: Math.cos(l.a) * l.v * p,
          y: Math.sin(l.a) * l.v * p + p * p * 160,
          r: l.q * p,
          o: 1 - p * p,
        }),
      );
    },
  },
);
cap(
  'extrude',
  'Extrude Caps',
  '3D extruded capitals that swing into place',
  { color: '#ffffff', hl: '#ffcf2e' },
  {
    n: 2,
    up: 1,
    box: () => `font:400 150px/1.1 ${F.fat};letter-spacing:-5px`,
    css: (c, w) =>
      `color:${w.k ? c.o.hl : c.o.color};text-shadow:${Array.from({ length: 16 }, (_, i) => `${i + 1}px ${i + 1}px 0 ${w.k ? '#a05a00' : '#3a4bd8'}`).join(',')},26px 34px 30px rgba(0,0,0,.45)`,
    act: (c, d, a) => put(d, { p: 900, ry: lerp(-80, 0, pr(a, 0, 0.3, 'back')), r: -3, o: a >= 0 ? 1 : 0 }),
  },
);
cap(
  'glass-focus',
  'Glass Focus',
  'All words are blurred glass; the spoken one comes into focus',
  {},
  {
    n: 4,
    h: 230,
    inner: () => glass(46) + `display:inline-block;padding:34px 44px`,
    box: () => `font:700 84px/1.18 ${F.sans};letter-spacing:-3px`,
    pad: 0,
    css: (c) => `color:${c.o.color}`,
    act: (c, d, a, act) => {
      d.style.filter = act ? 'none' : `blur(${a > 0 ? 3.5 : 8}px)`;
      d.style.opacity = act ? 1 : 0.62;
      d.style.transform = `scale(${act ? 1.06 : 1})`;
    },
  },
);
cap(
  'glow-box',
  'Glow Box',
  'The spoken word sits in a glowing box',
  { hl: '#a06bff' },
  {
    n: 3,
    box: () => `font:800 98px/1.32 ${F.mont};letter-spacing:-3px;${SH}`,
    gap: '0 .03em',
    css: (c) => `color:${c.o.color};padding:0 .18em;border-radius:24px`,
    act: (c, d, a, act) => {
      const g = act ? 1 : 0;
      d.style.background = g ? c.o.hl : 'transparent';
      d.style.boxShadow = g ? `0 0 70px ${c.o.hl},0 0 20px ${c.o.hl}` : 'none';
      put(d, { s: act ? lerp(0.86, 1, pr(a, 0, 0.16, 'back')) : 1, o: a > -0.02 ? 1 : 0.55 });
    },
  },
);
cap(
  'gold-chrome',
  'Gold Chrome',
  'Polished gold letters with a moving shine',
  {},
  {
    n: 2,
    up: 1,
    box: () =>
      `font:900 150px/1.08 ${F.serif};letter-spacing:-4px;filter:drop-shadow(0 3px 0 #6d4300) drop-shadow(0 16px 26px rgba(0,0,0,.65))`,
    css: () => 'color:transparent',
    act: (c, d, a) => {
      const x = lerp(-60, 160, clamp(a / 0.9));
      d.style.backgroundImage = `linear-gradient(105deg,transparent ${x - 14}%,rgba(255,255,255,.95) ${x}%,transparent ${x + 14}%),linear-gradient(#fff9db 5%,#f5cf62 36%,#9a6206 53%,#ffe698 64%,#d69a16 94%)`;
      d.style.webkitBackgroundClip = 'text';
      put(d, { y: lerp(50, 0, pr(a, 0, 0.25)), o: clamp(a / 0.12) });
    },
  },
);
cap(
  'hierarchy',
  'Hierarchy',
  'Key word big, the rest small, stacked like a poster',
  { hl: '#ffffff', color: '#ffe9c4' },
  {
    n: 4,
    align: 'left',
    x: 80,
    box: () => `font:600 58px/1.04 ${F.sans};letter-spacing:-1px;${SH}`,
    gap: '0 .22em 0 0',
    css: (c, w) =>
      w.k
        ? `display:block;font:800 3em/.95 ${F.mont};letter-spacing:-.05em;color:${c.o.hl}`
        : `color:${c.o.color}`,
    act: (c, d, a) => put(d, { x: lerp(d.w.k ? -60 : -20, 0, pr(a, 0, 0.24)), o: clamp(a / 0.1) }),
  },
);
cap(
  'kinetic',
  'Kinetic Bounce',
  'Words enter from different sides at different sizes and settle',
  { hl: '#ff4a6e' },
  {
    n: 3,
    box: () => `font:800 112px/1.08 ${F.mont};letter-spacing:-5px;${SH}`,
    css: (c, w, i) =>
      `color:${w.k ? c.o.hl : c.o.color};font-size:${[1, 0.74, 1.24][i % 3]}em;vertical-align:middle`,
    act: (c, d, a) => {
      const p = pr(a, 0, 0.3, 'back'),
        q = [
          [-1, 0],
          [0, 1],
          [1, 0],
          [0, -1],
        ][d.i % 4];
      put(d, {
        x: q[0] * 300 * (1 - p),
        y: q[1] * 190 * (1 - p),
        r: (1 - p) * (d.i % 2 ? 16 : -16),
        o: clamp(a / 0.06),
      });
    },
  },
);
cap(
  'kinetic-right',
  'Kinetic Right',
  'Right-aligned stack; each word pushes the last one up',
  { hl: '#7cf0ff' },
  {
    n: 3,
    h: 420,
    fixed: 1,
    align: 'right',
    w: 930,
    maxh: 9999,
    box: () => `font:400 150px/1 ${F.tall};${SH}`,
    up: 1,
    css: (c, w) => `position:absolute;right:0;bottom:0;color:${w.k ? c.o.hl : c.o.color}`,
    act: (c, d, a, act, u, L) => {
      let up = 0;
      for (let j = d.i + 1; j < L.A.length; j++) up += pr(u + L.p.s - L.A[j].w.s, 0, 0.2, 'back');
      put(d, {
        y: -up * 150 + lerp(80, 0, pr(a, 0, 0.2, 'back')),
        o: clamp(a / 0.05) * (1 - 0.35 * Math.min(1, up)),
      });
    },
  },
);
cap(
  'type-on',
  'Letter Type-On',
  'Letters type on at the speed you speak, with a thin cursor',
  { hl: '#ffffff' },
  {
    n: 5,
    h: 200,
    box: () => `font:600 82px/1.18 ${F.sans};letter-spacing:-3px;${SH}`,
    css: (c) => `color:${c.o.color}`,
    done: (c, b, A) =>
      A.forEach((d) => {
        const s = d.txt;
        d.textContent = '';
        d.L = chars(s).map((x) => el(d, '', esc(x), 'span'));
      }),
    act: (c, d, a, act) => {
      const n = d.L.length,
        k = Math.ceil(n * clamp(a / Math.max(0.1, (d.w.e - d.w.s) * 0.85)));
      d.L.forEach((l, i) => {
        l.style.opacity = i < k ? 1 : 0;
        l.style.boxShadow = act && i === k - 1 ? `5px 0 0 ${c.o.hl}` : 'none';
      });
    },
  },
);
cap(
  'glass-pill',
  'Liquid Glass Pill',
  'A liquid glass pill that resizes to fit each phrase',
  {},
  {
    n: 3,
    h: 190,
    box: () => `font:700 84px/1.1 ${F.sans};letter-spacing:-3px;display:flex;justify-content:center`,
    inner: () => glass(99) + 'padding:34px 56px;white-space:nowrap;overflow:hidden',
    pad: 120,
    css: (c) => `color:${c.o.color};text-shadow:0 2px 12px rgba(0,0,0,.35)`,
    line: (c, b, u, l, L) =>
      put(L.inn, { sx: lerp(0.55, 1, pr(u, 0, 0.32, 'spring')), sy: lerp(0.8, 1, pr(u, 0, 0.25, 'back')) }),
    act: (c, d, a, act) => {
      d.style.opacity = a >= -0.02 ? 1 : 0.35;
    },
  },
);
cap(
  'mint-box',
  'Mint Box',
  'Mint label boxes, one per word, stacked like tags',
  { hl: '#0d3b2e', color: '#b6f5d8' },
  {
    n: 3,
    box: () => `font:800 88px/1.22 ${F.mont};letter-spacing:-3px`,
    gap: '5px 5px',
    css: (c, w) =>
      `background:${w.k ? c.o.hl : c.o.color};color:${w.k ? c.o.color : c.o.hl};padding:.05em .3em;border-radius:22px;box-shadow:0 14px 30px rgba(0,0,0,.28)`,
    act: (c, d, a) => put(d, { s: pr(a, 0, 0.2, 'back'), r: 0, o: a >= 0 ? 1 : 0 }),
  },
);
cap(
  'neon',
  'Neon Sign',
  'Neon tube letters flicker on',
  { color: '#ff5bd1', hl: '#5bf0ff' },
  {
    n: 3,
    box: () => `font:400 124px/1.12 ${F.neon}`,
    css: () => '',
    act: (c, d, a) => {
      const k = d.w.k ? c.o.hl : c.o.color,
        on = a < 0 ? 0.1 : a < 0.05 ? 1 : a < 0.09 ? 0.2 : a < 0.13 ? 1 : a < 0.16 ? 0.5 : 1;
      d.style.color = on > 0.6 ? '#fff' : k + '55';
      d.style.textShadow =
        on > 0.4 ? `0 0 10px ${k},0 0 28px ${k},0 0 70px ${k},0 4px 16px rgba(0,0,0,.6)` : 'none';
      d.style.opacity = a < 0 ? 0.25 : 1;
    },
  },
);
cap(
  'old-tv',
  'Old TV',
  'Old television text with colour split, scan lines and a roll',
  { color: '#f4f7ff' },
  {
    n: 4,
    h: 220,
    box: () => `font:400 128px/1 ${F.crt}`,
    inner: () =>
      'display:inline-block;background:repeating-linear-gradient(rgba(0,0,0,.62) 0 5px,rgba(12,16,34,.8) 5px 9px);padding:24px 40px;border-radius:18px',
    css: (c) => `color:${c.o.color}`,
    line: (c, b, u, l, L) => {
      const j = u < 0.14 ? Math.sin(u * 300) * 24 : 0;
      put(L.inn, { x: j, sy: lerp(0.06, 1, pr(u, 0, 0.14)) });
    },
    act: (c, d, a, act, u) => {
      const k = 4 + 2 * Math.sin(u * 40);
      d.style.textShadow = `${k}px 0 0 rgba(255,40,80,.85),${-k}px 0 0 rgba(40,220,255,.85)`;
      d.style.opacity = a >= 0 ? 1 : 0.18;
    },
  },
);
cap(
  'paper-plane',
  'Paper Plane',
  'A paper plane flies along and drops the words behind it',
  { hl: '#ffd84a' },
  {
    n: 4,
    box: () => `font:700 118px/1.1 ${F.hand};${SH}`,
    css: (c, w) => `color:${w.k ? c.o.hl : c.o.color}`,
    done: (c, b, A) => {
      b.k = el(
        b,
        'position:absolute;left:0;top:0;width:110px;height:90px;filter:drop-shadow(0 12px 12px rgba(0,0,0,.4))',
        '<svg width="110" height="90" viewBox="0 0 110 90"><path d="M2 40L108 4 74 84 50 56z" fill="#fff"/><path d="M50 56L108 4 40 50 42 80z" fill="#cfd6e4"/></svg>',
      );
    },
    line: (c, b, u, l, L) => {
      const T = u + L.p.s;
      let i = 0;
      L.A.forEach((d, j) => {
        if (T >= d.w.s) i = j;
      });
      const d = L.A[i],
        n = L.A[i + 1],
        p = n ? clamp((T - d.w.s) / (n.w.s - d.w.s)) : Math.min(3, (T - d.w.s) / 0.3),
        x = n
          ? lerp(d.offsetLeft + d.offsetWidth * 0.4, n.offsetLeft + n.offsetWidth * 0.4, p)
          : d.offsetLeft + d.offsetWidth * 0.4 + p * 420,
        y =
          (n && n.offsetTop !== d.offsetTop ? lerp(d.offsetTop, n.offsetTop, p) : d.offsetTop) -
          86 -
          Math.sin(p * 3.14) * 30 -
          (n ? 0 : p * 90);
      put(b.k, { x, y, r: -8 + Math.sin(T * 6) * 6 });
    },
    act: (c, d, a) =>
      put(d, {
        y: lerp(-70, 0, pr(a, 0.02, 0.3, 'bounce')),
        r: lerp(-14, 0, pr(a, 0, 0.3)),
        o: clamp(a / 0.08),
      }),
  },
);
cap(
  'phrase-pops',
  'Phrase Pops',
  'The whole phrase pops as one, tilting a different way each time',
  { hl: '#ffe23f' },
  {
    n: 3,
    box: () => `font:800 118px/1.06 ${F.mont};letter-spacing:-5px;${SH}`,
    css: (c, w) => `color:${w.k ? c.o.hl : c.o.color}`,
    line: (c, b, u, l, L) =>
      put(b, { s: lerp(0.4, 1, pr(u, 0, 0.24, 'back')), r: [-4, 3, -2, 4][L.pi % 4], o: clamp(u / 0.05) }),
    act: () => {},
  },
);
cap(
  'sticker',
  'Pop Sticker',
  'Die-cut stickers: white border, colour fill, slapped on',
  { hl: '#ff4d8d', color: '#2b6bff' },
  {
    n: 2,
    up: 1,
    box: () => `font:400 150px/1.04 ${F.fat};letter-spacing:-6px`,
    css: (c, w) =>
      `color:${w.k ? c.o.hl : c.o.color};${OUT(34, '#fff')}filter:drop-shadow(0 10px 8px rgba(0,0,0,.45))`,
    act: (c, d, a) => {
      d.big ??= Math.min(1.8, Math.max(1, 1000 / (d.offsetWidth || 1))); // a long word lands from less far away
      put(d, { s: lerp(d.big, 1, pr(a, 0, 0.13, 'in')), r: d.i % 2 ? 5 : -5, o: a >= 0 ? 1 : 0 });
    },
  },
);
cap(
  'retro-type',
  'Retro Typer',
  'Typewriter letters on a paper strip with uneven ink',
  { color: '#1c1610', hl: '#b3261e' },
  {
    n: 4,
    h: 200,
    box: () => `font:400 86px/1.1 ${F.type};display:flex;justify-content:center`,
    inner: (c) =>
      `background:${tex('paper', '#f3ead2')};padding:34px 48px;box-shadow:0 18px 34px rgba(0,0,0,.4);clip-path:${torn(rng(5), { n: 30, d: 0.8 })};white-space:nowrap`,
    pad: 110,
    css: (c, w) => `color:${w.k ? c.o.hl : c.o.color}`,
    done: (c, b, A) =>
      A.forEach((d) => {
        const s = d.txt;
        d.textContent = '';
        d.L = chars(s).map((x) => {
          const l = el(d, 'display:inline-block', esc(x), 'span');
          l.y = (c.r() - 0.5) * 7;
          l.r = (c.r() - 0.5) * 5;
          l.o = 0.75 + c.r() * 0.25;
          return l;
        });
      }),
    line: (c, b, u, l, L) => put(L.inn, { y: lerp(60, 0, pr(step(u, 15), 0, 0.15)), r: -1.2 }),
    act: (c, d, a) => {
      const k = Math.ceil(d.L.length * clamp(a / 0.2));
      d.L.forEach((l, i) => put(l, { y: l.y, r: l.r, o: a >= 0 && i < k ? l.o : 0 }));
    },
  },
);
cap(
  'rolodex',
  'Rolodex flip',
  'Each word flips over like a card index',
  {},
  {
    n: 1,
    h: 260,
    fixed: 1,
    box: () => 'display:flex;justify-content:center',
    inner: () =>
      `position:relative;background:linear-gradient(#fffdf6 49.600%,#cfc7b2 49.600% 50.400%,#f3eddc 50.400%);border-radius:26px;padding:18px 60px;box-shadow:0 26px 50px rgba(0,0,0,.4);font:400 170px/1.2 ${F.tall};transform-origin:50% 50%`,
    pad: 140,
    css: () => 'color:#1c1a15',
    line: (c, b, u, l, L) => {
      L.inn.style.transform = `perspective(1100px) rotateX(${lerp(92, 0, pr(u, 0, 0.2, 'back'))}deg)`;
    },
    act: () => {},
  },
);
cap(
  'scatter',
  'Scatter Words',
  'Words land in loose places around you, not in a row',
  { hl: '#ffe23f' },
  {
    n: 3,
    h: 560,
    fixed: 1,
    y: (c) => (c.hasPerson ? c.fbox.chin + 60 : 520),
    maxh: 9999,
    x: 30,
    w: 1020,
    box: () => `font:800 116px/1 ${F.mont};letter-spacing:-5px;${SH}`,
    css: (c, w, i, p) => `position:absolute;color:${w.k ? c.o.hl : c.o.color};font-size:${w.k ? 1.5 : 0.9}em`,
    done: (c, b, A) => {
      const S = [
          [0.04, 0.04],
          [0.52, 0.3],
          [0.1, 0.62],
          [0.46, 0.02],
          [0.05, 0.36],
          [0.5, 0.66],
        ],
        k = (A[0].w.t.length % 2) * 3;
      A.forEach((d, i) => {
        const q = S[(i + k) % 6];
        fit(d, 620);
        d.style.left = clamp(q[0] * 1020, 0, 1000 - d.offsetWidth) + 'px';
        d.style.top = q[1] * 560 + 'px';
      });
    },
    act: (c, d, a) => put(d, { s: pr(a, 0, 0.2, 'back'), r: [-6, 5, -3][d.i % 3], o: a >= 0 ? 1 : 0 }),
  },
);
cap(
  'scrap-bubble',
  'Scrapbook Bubble',
  'Cut-paper speech bubbles with handwriting',
  { color: '#fff7dd', hl: '#e0412f' },
  {
    n: 4,
    h: 240,
    box: () => `font:700 112px/1 ${F.hand};display:flex;justify-content:center`,
    inner: (c, i) =>
      `background:${tex('paper', ['#fff7dd', '#d6f0ff', '#ffe0e6'][i % 3])};padding:48px 66px 54px;clip-path:polygon(2% 6%,97% 0,100% 74%,34% 79%,25% 100%,20% 80%,0 78%);`,
    pad: 150,
    maxh: 260,
    css: (c, w) => `color:${w.k ? c.o.hl : '#2a2118'}`,
    line: (c, b, u, l, L) => {
      b.style.filter = 'drop-shadow(0 16px 18px rgba(0,0,0,.4))';
      put(L.inn, { s: pr(step(u, 14), 0, 0.22, 'back'), r: [-3, 2, -1][L.pi % 3] + wob(step(u, 6), 0.5) });
    },
    act: (c, d, a) => vis(d, a),
  },
);
cap(
  'script-hero',
  'Script Hero',
  'A flowing script key word with small capitals around it',
  { hl: '#ffd9ec' },
  {
    n: 4,
    box: () => `font:700 54px/1.1 ${F.sans};letter-spacing:7px;${SH}`,
    css: (c, w) =>
      w.k
        ? `display:block;font:400 3.400em/1.25 ${F.script};letter-spacing:0;color:${c.o.hl}`
        : `color:${c.o.color};text-transform:uppercase`,
    act: (c, d, a) => {
      if (d.w.k) {
        const p = pr(a, 0, 0.45, 'io');
        d.style.clipPath = `inset(-30% ${100 - 108 * p}% -30% -10%)`;
      } else d.style.opacity = clamp(a / 0.12);
    },
  },
);
cap(
  'seam',
  'Seam Word',
  'The key word splits along a seam and the rest of the line shows between the halves',
  { hl: '#ffffff', color: '#17130a' },
  {
    n: 4,
    h: 330,
    fixed: 1,
    maxh: 9999,
    box: () => `font:700 56px/1 ${F.sans}`,
    css: () => 'display:none',
    done: (c, b, A) => {
      const k = A.find((d) => d.w.k) || A.at(-1),
        rest = A.filter((d) => d !== k)
          .map((d) => d.txt)
          .join(' ');
      const mk = (x) => {
        const h = el(
          b,
          `position:absolute;left:0;right:0;top:20px;text-align:center;font:400 250px/290px ${F.tall};color:${c.o.hl};text-shadow:0 8px 40px rgba(0,0,0,.45);white-space:nowrap`,
          esc(k.txt.replace(/[.,]$/, '').toUpperCase()),
        );
        fit(h, 900);
        h.style.lineHeight = '290px';
        h.style.clipPath = x ? 'inset(50% -40px -40px -40px)' : 'inset(-40px -40px 50% -40px)';
        return h;
      };
      b.a = mk(0);
      b.b = mk(1);
      b.m = el(
        b,
        `position:absolute;left:50%;top:128px;transform:translateX(-50%);background:#ffe23f;color:${c.o.color};padding:15px 34px;border-radius:12px;white-space:nowrap`,
        esc(rest || ' '),
      );
      if (!rest) b.m.style.display = 'none';
      fit(b.m, 800);
    },
    line: (c, b, u) => {
      const p = b.m.style.display === 'none' ? 0 : pr(u, 0.18, 0.42, 'back');
      put(b.a, { y: -46 * p, s: 1, o: clamp(u / 0.06) });
      put(b.b, { y: 46 * p, o: clamp(u / 0.06) });
      b.m.style.transform = `translateX(-50%) scaleY(${clamp(p)})`;
    },
    act: () => {},
  },
);
cap(
  'select-box',
  'Select Box',
  'A design-tool selection box hugs the spoken word',
  { hl: '#0d99ff' },
  {
    n: 4,
    box: () => `font:700 98px/1.3 ${F.sans};letter-spacing:-4px;${SH}`,
    css: (c) => `color:${c.o.color};padding:0 .1em`,
    done: (c, b) => {
      b.k = el(
        b,
        `position:absolute;left:0;top:0;border:5px solid ${c.o.hl};background:${c.o.hl}22`,
        [
          [0, 0],
          [1, 0],
          [0, 1],
          [1, 1],
        ]
          .map(
            (q) =>
              `<i style="position:absolute;left:calc(${q[0] * 100}% - 11px);top:calc(${q[1] * 100}% - 11px);width:22px;height:22px;background:#fff;border:4px solid ${c.o.hl}"></i>`,
          )
          .join(''),
      );
    },
    line: (c, b, u, l, L) => {
      let i = 0;
      L.A.forEach((d, j) => {
        if (u + L.p.s >= d.w.s - 0.02) i = j;
      });
      const d = L.A[i],
        q = L.A[Math.max(0, i - 1)],
        p = i ? pr(u + L.p.s - d.w.s, 0, 0.12) : 1,
        m = (k) => lerp(q[k], d[k], p);
      Object.assign(b.k.style, {
        left: m('offsetLeft') + 'px',
        top: m('offsetTop') + 8 + 'px',
        width: m('offsetWidth') + 'px',
        height: m('offsetHeight') - 14 + 'px',
      });
    },
    act: () => {},
  },
);
cap(
  'serif-hero',
  'Serif Hero',
  'Large elegant serif, one word glows into the next',
  { hl: '#ffe0b0' },
  {
    n: 2,
    box: () => `font:400 164px/1.02 ${F.dm};letter-spacing:-6px;${SH}`,
    css: (c, w) => `color:${w.k ? c.o.hl : c.o.color}`,
    act: (c, d, a) => {
      d.style.filter = `blur(${16 * (1 - pr(a, 0, 0.3))}px) brightness(${lerp(2, 1, pr(a, 0, 0.5))})`;
      put(d, { s: lerp(1.12, 1, pr(a, 0, 0.4)), o: clamp(a / 0.14) });
    },
  },
);
cap(
  'smoke',
  'Smoke Exit',
  'Words are solid while you speak, then drift away as smoke',
  {},
  {
    n: 3,
    box: () => `font:700 116px/1.1 ${F.serif};letter-spacing:-4px;${SH}`,
    css: (c) => `color:${c.o.color}`,
    done: (c, b, A) =>
      A.forEach((d, k) => {
        const s = d.txt;
        d.textContent = '';
        d.L = chars(s).map((x, i) =>
          Object.assign(el(d, 'display:inline-block', esc(x), 'span'), { q: i * 0.6 + k }),
        );
      }),
    act: (c, d, a, act, u, L, left) => {
      const p = 1 - clamp(left / 0.34);
      vis(d, a);
      d.L.forEach((l) => {
        const q = clamp(p * 1.25 - (l.q % 1) * 0.2);
        l.style.filter = q ? `blur(${q * 20}px)` : 'none';
        put(l, {
          x: Math.sin(l.q * 3) * 46 * q,
          y: -105 * q,
          s: 1 + q * 0.5,
          r: Math.sin(l.q * 5) * 24 * q,
          o: 1 - q,
        });
      });
    },
  },
);
cap(
  'hud',
  'Specimen HUD',
  'Lab-style readout: brackets, index numbers and a thin line to the word',
  { color: '#eafcff', hl: '#7cf0ff' },
  {
    n: 3,
    h: 250,
    align: 'left',
    x: 80,
    box: () =>
      `font:500 92px/1.2 ${F.space};letter-spacing:-5px;text-shadow:0 2px 14px rgba(0,0,0,.8);padding-left:34px`,
    css: (c, w) => `color:${w.k ? c.o.hl : c.o.color}`,
    done: (c, b, A) => {
      b.k = el(
        b,
        `position:absolute;left:0;top:-64px;font:500 30px ${F.mono};letter-spacing:3px;color:${c.o.hl};white-space:nowrap`,
      );
      b.l = el(b, `position:absolute;left:0;top:-14px;bottom:-14px;width:5px;background:${c.o.hl}`);
      b.f = el(
        b,
        `position:absolute;left:0;top:-18px;height:3px;width:900px;background:${c.o.hl};transform-origin:0 0;opacity:.7`,
      );
    },
    line: (c, b, u, l, L) => {
      b.k.textContent = `NO.${String(L.pi + 1).padStart(3, '0')}  /  ${(u + L.p.s).toFixed(2)}s`;
      b.f.style.transform = `scaleX(${pr(u, 0, 0.4)})`;
    },
    act: (c, d, a) => {
      const n = chars(d.txt).length,
        k = clamp(a / 0.18);
      d.textContent =
        a < 0
          ? ' '.repeat(n)
          : chars(d.txt)
              .map((x, i) => (i < k * n ? x : '#<>/_*'[(i + Math.floor(a * 40)) % 6]))
              .join('');
    },
  },
);
cap(
  'cube-bounce',
  'Tesseract bounce phrases',
  'Phrases sit on a turning cube that bounces between faces',
  { hl: '#ffcf2e' },
  {
    n: 3,
    h: 300,
    fixed: 1,
    box: () =>
      `perspective:1500px;font:800 98px/1.05 ${F.mont};letter-spacing:-4px;display:grid;place-items:center`,
    inner: (c, i) =>
      `transform-style:preserve-3d;background:${['#5b5bff', '#ff4f7b', '#13a06b', '#f07b16'][i % 4]};border-radius:34px;padding:50px 56px;box-shadow:0 34px 60px rgba(0,0,0,.4),inset 0 4px 3px rgba(255,255,255,.35)`,
    pad: 130,
    maxh: 250,
    css: () => 'color:#fff',
    line: (c, b, u, l, L) => {
      const p = pr(u, 0, 0.4, 'back'),
        q = pr(0.16 - l, 0, 0.16, 'in');
      L.inn.style.transform = `translateY(${-60 * Math.sin(clamp(u / 0.4) * Math.PI)}px) rotateY(${lerp(88, 0, p) - 88 * q}deg)`;
    },
    act: (c, d, a, act) => {
      d.style.color = act ? c.o.hl : '#fff';
    },
  },
);
cap(
  'drum-roll',
  'Tesseract rolodex phrases',
  'Phrases roll over a drum: last one leaves above, next one arrives below',
  { hl: '#ffffff' },
  {
    n: 4,
    h: 300,
    fixed: 1,
    box: () =>
      `perspective:1100px;font:800 104px/1.05 ${F.mont};letter-spacing:-4px;${SH}display:grid;place-items:center`,
    inner: () => 'display:block',
    css: (c) => `color:${c.o.hl}`,
    line: (c, b, u, l) => {
      const p = pr(u, 0, 0.28, 'out5'),
        q = pr(0.14 - l, 0, 0.14, 'in'),
        a = lerp(-75, 0, p) + 75 * q;
      b.firstChild.style.transform = `translateZ(-190px) rotateX(${a}deg) translateZ(190px)`;
      b.firstChild.style.opacity = clamp(p * 1.6) * (1 - q);
    },
    act: (c, d, a) => {
      d.style.opacity = a >= -0.05 ? 1 : 0.45;
    },
  },
);
cap(
  'tutorial',
  'Tutorial Yellow',
  'Clear yellow tutorial text with black outline, easy on any video',
  { color: '#ffe500' },
  {
    n: 5,
    h: 190,
    box: () => `font:700 80px/1.14 ${F.pop};letter-spacing:-1px`,
    css: (c) => `color:${c.o.color};${OUT(13)}`,
    act: (c, d, a) => {
      d.style.opacity = a >= -0.02 ? 1 : 0.0;
    },
  },
);
cap(
  'warm-key',
  'Warm Keyword',
  'Cream words with the key word in warm orange italic',
  { color: '#fff3e0', hl: '#ff9d5c' },
  {
    n: 4,
    box: () => `font:600 90px/1.12 ${F.sans};letter-spacing:-4px;${SH}`,
    css: (c, w) => (w.k ? `font:italic 400 1.450em/.9 ${F.ital};color:${c.o.hl}` : `color:${c.o.color}`),
    act: (c, d, a) =>
      put(d, {
        y: lerp(24, 0, pr(a, 0, 0.24)),
        s: d.w.k ? lerp(0.8, 1, pr(a, 0, 0.24, 'back')) : 1,
        o: clamp(a / 0.1),
      }),
  },
);
cap(
  'boil',
  'Wiggle boil',
  'Hand-lettered words that never sit still, redrawn eight times a second',
  { hl: '#ff6a3d' },
  {
    n: 3,
    box: () => `font:700 148px/1 ${F.hand};${SH}`,
    css: (c, w) => `color:${w.k ? c.o.hl : c.o.color}`,
    done: (c, b, A) =>
      A.forEach((d) => {
        const s = d.txt;
        d.textContent = '';
        d.L = chars(s).map((x) => el(d, 'display:inline-block', esc(x), 'span'));
      }),
    act: (c, d, a) => {
      vis(d, a);
      const k = Math.floor(Math.max(0, a) * 8);
      d.L.forEach((l, i) => {
        const r = rng(k * 31 + i * 7 + d.i * 101);
        put(l, { x: (r() - 0.5) * 6, y: (r() - 0.5) * 9, r: (r() - 0.5) * 9, s: 0.96 + r() * 0.09 });
      });
    },
  },
);
