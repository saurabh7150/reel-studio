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
  wob,
  step,
  win,
  phone,
  cursor,
} = K;
const TAU = Math.PI * 2;
const caret = (t, c = '#fff', h = 46) =>
  Math.floor(t * 3) % 2
    ? ''
    : `<i style="display:inline-block;width:5px;height:${h}px;background:${c};vertical-align:-.12em;margin-left:5px"></i>`;
def(
  'ai-chat',
  {
    cat: 'tech',
    cue: 'ask AI, poocho',
    desc: 'A chat window: your question types in, dots think, the answer streams out',
    opts: {
      text: 'How do I start a channel?',
      reply: 'Start with what you already know. Film one small answer every day for a month.',
      name: 'Assistant',
      color: '#d97757',
    },
  },
  (c) => {
    const H = 600,
      y = c.y(H),
      B = el(c.front, abs(60, y, 960, H) + light(52) + 'background:#faf8f4;overflow:hidden');
    el(
      B,
      abs(44, 32) + `display:flex;gap:18px;align-items:center;font:700 38px ${F.sans};color:#26231f`,
      icon('spark', 44, c.o.color) + esc(c.o.name),
    );
    const u = el(
        B,
        'position:absolute;right:40px;top:112px;max-width:760px;background:#ebe6dc;border-radius:36px 36px 10px 36px;padding:26px 38px;font:500 46px/1.25 ' +
          F.sans +
          ';color:#26231f',
      ),
      a = el(B, abs(44, 300, 860) + `font:400 50px/1.32 ${F.serif};color:#26231f`),
      d = el(
        B,
        abs(48, 300) + 'display:flex;gap:14px',
        [0, 1, 2]
          .map(() => `<i style="width:22px;height:22px;border-radius:50%;background:${c.o.color}"></i>`)
          .join(''),
      );
    a.textContent = c.o.reply;
    fit(a, 860, 270);
    const W = c.o.reply.split(' ');
    return (t) => {
      put(B, { y: lerp(220, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.12) });
      u.innerHTML = esc(typed(c.o.text, pr(t, 0.2, 0.75, 'lin'))) + (t < 0.8 ? caret(t, '#26231f') : '');
      u.style.opacity = t > 0.2 ? 1 : 0;
      d.style.opacity = t > 0.8 && t < 1.15 ? 1 : 0;
      [...d.children].forEach(
        (x, i) => (x.style.transform = `translateY(${-14 * Math.max(0, Math.sin(t * 12 - i * 0.8))}px)`),
      );
      const n = Math.ceil(W.length * pr(t, 1.15, Math.max(1.7, c.D - 0.5), 'lin'));
      a.innerHTML = W.slice(0, n)
        .map((w, i) => `<span style="opacity:${i > n - 3 ? 0.45 : 1}">${esc(w)}</span>`)
        .join(' ');
    };
  },
);
def(
  'artifact-build',
  {
    cat: 'tech',
    cue: 'it made this, bana diya',
    desc: 'Code scrolls on one side, then the finished page slides over it',
    opts: { title: 'my-page.html', text: 'Learn it. Film it.', cta: 'Check now', color: '#5b5bff' },
  },
  (c) => {
    const H = 640,
      y = c.y(H),
      B = win(c.front, 50, y, 980, H, { title: c.o.title });
    const r = c.r,
      L = Array.from(
        { length: 26 },
        (_, i) =>
          `<div style="padding-left:${[0, 30, 60, 60, 90, 60, 30][i % 7]}px;height:38px;display:flex;gap:12px;align-items:center">${Array.from({ length: 1 + ((r() * 4) | 0) }, () => `<i style="height:15px;width:${(50 + r() * 170) | 0}px;border-radius:9px;background:${['#7aa2f7', '#9ece6a', '#bb9af7', '#e0af68', '#565f89'][(r() * 5) | 0]}"></i>`).join('')}</div>`,
      ).join('');
    const code = el(B.body, abs(40, 20, 900), L),
      P = el(B.body, 'position:absolute;inset:0;background:#fff');
    el(
      P,
      abs(0, 0, 980, H) +
        `background:linear-gradient(150deg,${c.o.color},color-mix(in srgb,${c.o.color} 45%,#ff7ac6))`,
    );
    const h = el(
      P,
      abs(60, 110, 860) + `font:800 108px/1.04 ${F.mont};color:#fff;letter-spacing:-4px`,
      esc(c.o.text),
    );
    fit(h, 860, 280);
    const b = el(
      P,
      abs(60, 420) +
        `background:#fff;color:#14161c;border-radius:99px;padding:26px 58px;font:700 46px ${F.sans}`,
      esc(c.o.cta),
    );
    const cur = cursor(P);
    return (t) => {
      put(B, { y: lerp(240, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.12) });
      code.style.clipPath = `inset(0 0 ${100 - 100 * pr(t, 0.15, 0.9, 'lin')}% 0)`;
      put(code, { y: -pr(t, 0.3, 1.1, 'lin') * 420 });
      put(P, { x: lerp(1000, 0, pr(t, 0.95, 1.35, 'out5')) });
      put(h, { y: lerp(40, 0, pr(t, 1.2, 1.5)), o: pr(t, 1.2, 1.4) });
      const m = pr(t, 1.4, 1.8, 'io');
      put(cur, { x: lerp(900, 300, m), y: lerp(560, 470, m) });
      put(b, { s: 1 - 0.1 * Math.sin(clamp((t - 1.8) / 0.2) * Math.PI) });
    };
  },
);
def(
  'chat-file-drop',
  {
    cat: 'tech',
    cue: 'upload, bhejo',
    desc: 'A file is dragged into a chat box, then the ask types itself',
    opts: { file: 'my-notes.pdf', text: 'Find the best lines', color: '#2f6bff' },
  },
  (c) => {
    const H = 470,
      y = c.y(H),
      B = el(c.front, abs(70, y, 940, H) + light(56));
    const z = el(
        B,
        abs(36, 36, 868, 232) +
          `border:5px dashed ${c.o.color}55;border-radius:36px;display:grid;place-items:center;font:600 42px ${F.sans};color:#9aa0b0`,
        'Drop your file',
      ),
      f = el(
        B,
        abs(60, 62, 430, 180) +
          `border-radius:28px;background:#fff;box-shadow:0 20px 50px rgba(20,30,80,.28),inset 0 0 0 2px #e8eaf1;display:flex;align-items:center;gap:22px;padding:26px;font:700 36px/1.15 ${F.sans};color:#14161c;z-index:3`,
        `<span style="flex:none;width:92px;height:116px;border-radius:14px;background:${c.o.color};display:grid;place-items:center">${icon('doc', 58)}</span><span style="overflow-wrap:anywhere">${esc(c.o.file)}</span>`,
      ),
      q = el(B, abs(48, 304, 680) + `font:500 50px/1.2 ${F.sans};color:#14161c`),
      s = el(
        B,
        abs(806, 334, 96, 96) + `border-radius:50%;background:${c.o.color};display:grid;place-items:center`,
        icon('up', 56),
      ),
      cur = cursor(B);
    return (t) => {
      put(B, { y: lerp(220, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.12) });
      const m = pr(t, 0.2, 0.75, 'io');
      put(f, {
        x: lerp(620, 0, m),
        y: lerp(-560, 0, m),
        r: lerp(12, 0, m),
        s: t > 0.75 ? 1 + 0.06 * Math.sin(clamp((t - 0.75) / 0.25) * Math.PI) : 1.06,
      });
      put(cur, {
        x: lerp(980, 360, m) + pr(t, 0.8, 1.1) * 700,
        y: lerp(-430, 170, m) + pr(t, 0.8, 1.1) * 300,
        o: 1 - pr(t, 1, 1.15),
      });
      z.style.borderColor = t > 0.75 ? c.o.color : c.o.color + '55';
      z.style.background = t > 0.6 ? c.o.color + '14' : 'transparent';
      q.innerHTML =
        t > 0.95
          ? esc(typed(c.o.text, pr(t, 0.95, 1.6, 'lin'))) + (t < 1.7 ? caret(t, c.o.color, 50) : '')
          : '<span style="color:#a9adb8">Type your question</span>';
      put(s, { s: t > 1.65 && t < 1.8 ? 0.84 : 1 });
    };
  },
);
def(
  'prompt-bar',
  {
    cat: 'tech',
    cue: 'just type, likho',
    desc: 'One glowing prompt bar, typed live, with a rainbow edge while it thinks',
    opts: { text: 'make my reel in one shot' },
  },
  (c) => {
    const y = c.y(170),
      G = el(
        c.front,
        abs(56, y - 14, 968, 188) +
          'border-radius:99px;filter:blur(22px);background:conic-gradient(from var(--a),#ff5f9e,#ffb84d,#6affc9,#5ea1ff,#b06bff,#ff5f9e)',
      ),
      E2 = el(
        c.front,
        abs(63, y - 7, 954, 174) +
          'border-radius:99px;background:conic-gradient(from var(--a),#ff5f9e,#ffb84d,#6affc9,#5ea1ff,#b06bff,#ff5f9e)',
      ),
      B = el(
        c.front,
        abs(70, y, 940, 160) +
          `border-radius:99px;background:#101117;color:#fff;font:500 54px/160px ${F.sans};padding-left:62px;white-space:nowrap;overflow:hidden`,
      ),
      s = el(
        c.front,
        abs(876, y + 26, 108, 108) + 'border-radius:50%;background:#fff;display:grid;place-items:center',
        icon('up', 60, '#101117'),
      );
    const m = el(B, '', '', 'span');
    m.textContent = c.o.text;
    const fs = fit(m, 730);
    return (t) => {
      const p = pr(t, 0, 0.45, 'spring'),
        T = 1.35,
        g = clamp((t - T) / 0.3);
      for (const n of [G, E2, B]) put(n, { sx: lerp(0.2, 1, p), o: pr(t, 0, 0.1) });
      m.innerHTML = esc(typed(c.o.text, pr(t, 0.35, T - 0.1, 'lin'))) + caret(t, '#fff', fs);
      for (const n of [G, E2]) n.style.setProperty('--a', t * 260 + 'deg');
      G.style.opacity = 0.35 + 0.65 * g;
      put(s, { s: pr(t, 0.3, 0.6, 'back') * (t > T - 0.05 && t < T + 0.1 ? 0.82 : 1) });
    };
  },
);
def(
  'prompt-card',
  {
    cat: 'tech',
    cue: 'the full prompt',
    desc: 'A whole prompt fills a card fast, then the card tilts and a Copied tag pops',
    opts: {
      title: 'PROMPT',
      text: 'You are my script editor. Read my last three scripts. List every line that can go. Rank the hooks from strong to weak. Explain each choice in simple words. Then write a new first line for the next one.',
      color: '#ffb23e',
    },
  },
  (c) => {
    const H = 640,
      y = c.y(H),
      B = el(c.front, abs(80, y, 920, H) + dark(46) + 'padding:44px 50px');
    el(B, `font:700 30px ${F.mono};letter-spacing:8px;color:${c.o.color};margin-bottom:24px`, esc(c.o.title));
    const a = el(B, `font:500 44px/1.42 ${F.mono};color:#e9eaf0`, esc(c.o.text));
    fit(a, 820, 480);
    const k = el(
      B,
      `position:absolute;right:36px;bottom:-34px;background:${c.o.color};color:#17120a;font:800 42px ${F.sans};border-radius:99px;padding:18px 40px;display:flex;gap:14px;align-items:center`,
      icon('check', 44, '#17120a') + 'Copied',
    );
    return (t) => {
      put(B, {
        y: lerp(240, 0, pr(t, 0, 0.4, 'back')),
        rx: lerp(24, 0, pr(t, 0, 0.5)),
        ry: lerp(0, -7, pr(t, 1, c.D)),
        p: 1500,
        o: pr(t, 0, 0.12),
      });
      const n = typed(c.o.text, pr(t, 0.15, 1.15, 'lin'));
      a.innerHTML = esc(n) + `<span style="opacity:0">${esc(c.o.text.slice(n.length))}</span>`;
      put(k, { s: pr(t, 1.35, 1.65, 'back') });
    };
  },
);
def(
  'download-bar',
  {
    cat: 'tech',
    cue: 'downloading, ho raha hai',
    desc: 'A label types, the bar fills, then it turns into a tick',
    opts: { text: 'Loading my savings', done: 'Done', color: '#28c76f' },
  },
  (c) => {
    const y = c.y(240),
      B = el(c.front, abs(80, y, 920, 230) + dark(48)),
      a = el(B, abs(50, 38, 640) + `font:700 52px ${F.sans};color:#fff;white-space:nowrap`),
      n = el(B, abs(670, 38, 200) + `font:700 52px ${F.mono};color:${c.o.color};text-align:right`),
      w = el(B, abs(50, 136, 820, 46) + 'border-radius:30px;background:#2b2d38;overflow:hidden'),
      b = el(
        w,
        `height:100%;border-radius:30px;background:repeating-linear-gradient(115deg,${c.o.color} 0 26px,color-mix(in srgb,${c.o.color} 72%,#fff) 26px 52px)`,
      );
    a.textContent = c.o.text;
    fit(a, 600);
    return (t) => {
      put(B, { y: lerp(180, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.12) });
      const T = Math.min(1.75, c.D * 0.7),
        q = clamp((t - 0.45) / (T - 0.45)),
        p = q < 0.6 ? q * 1.25 : q < 0.75 ? 0.75 + (q - 0.6) * 0.3 : 0.795 + (q - 0.75) * 0.82;
      a.textContent = q >= 1 ? c.o.done : typed(c.o.text, pr(t, 0.15, 0.6, 'lin'));
      n.innerHTML =
        q >= 1
          ? `<span style="display:inline-block;transform:scale(${pr(t, T, T + 0.3, 'back')})">${icon('check', 64, c.o.color)}</span>`
          : Math.round(p * 100) + '%';
      b.style.width = p * 100 + '%';
      b.style.backgroundPosition = t * 90 + 'px 0';
    };
  },
);
def(
  'settings-switches',
  {
    cat: 'tech',
    cue: 'turn on, off',
    desc: 'Settings rows slide in and flip, one goes red and off',
    opts: { items: 'Distractions::off|Daily habit::on|Clear plan::on', title: 'Settings', color: '#34c759' },
  },
  (c) => {
    const I = list(c.o.items).map((x) => x.split('::')),
      H = I.length * 128 + 100,
      y = c.y(H);
    el(c.front, '');
    const h = el(
      c.front,
      abs(110, y, 800) + `font:800 58px ${F.sans};color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.7)`,
      esc(c.o.title),
    );
    const B = el(c.front, abs(80, y + 90, 920, I.length * 128) + light(44) + 'overflow:hidden');
    const cs = ['#ff9500', '#007aff', '#af52de', '#ff2d55', '#5ac8fa'];
    const R = I.map((x, i) => {
      const r = el(B, abs(0, i * 128, 920, 128) + `${i ? 'border-top:2px solid #edeff4;' : ''}`);
      el(
        r,
        abs(34, 26, 76, 76) + `border-radius:20px;background:${cs[i % 5]};display:grid;place-items:center`,
        icon(['bell', 'gear', 'spark', 'star', 'lock'][i % 5], 48),
      );
      const l = el(
        r,
        abs(140, 0, 560) + `font:600 48px/128px ${F.sans};color:#14161c;white-space:nowrap`,
        esc(x[0]),
      );
      fit(l, 540);
      const s = el(r, abs(746, 29, 130, 70) + 'border-radius:40px'),
        k = el(
          s,
          abs(5, 5, 60, 60) + 'border-radius:50%;background:#fff;box-shadow:0 5px 12px rgba(0,0,0,.28)',
        );
      return { r, s, k, on: x[1] !== 'off' };
    });
    return (t) => {
      put(B, { y: lerp(220, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.12) });
      put(h, { o: pr(t, 0.1, 0.3) });
      R.forEach((x, i) => {
        const p = pr(t, 0.55 + i * 0.28, 0.8 + i * 0.28, 'io'),
          v = x.on ? p : 1 - p;
        x.s.style.background = v > 0.5 ? c.o.color : x.on ? '#e3e5eb' : '#ff3b30';
        put(x.k, { x: v * 60, sx: 1 + 0.25 * Math.sin(p * Math.PI) });
      });
    };
  },
);
def(
  'whiteboard',
  {
    cat: 'steps',
    cue: 'workflow, process',
    desc: 'A marker draws boxes and arrows on a real-looking whiteboard, writing each step',
    opts: { title: 'The plan', items: 'Find idea|Film it|Post it', color: '#1f5eff' },
  },
  (c) => {
    const I = list(c.o.items),
      H = I.length * 178 + 190,
      y = c.y(H),
      B = el(
        c.front,
        abs(56, y, 968, H) +
          'border-radius:18px;background:linear-gradient(140deg,#fff,#eef2f5 60%,#fff);box-shadow:inset 0 0 0 16px #c4cad1,inset 0 0 34px 14px rgba(0,0,0,.14),0 40px 90px rgba(0,0,0,.4)',
      );
    const tt = el(B, abs(70, 42) + `font:400 76px ${F.marker};color:#e0342b`),
      P = svg(
        B,
        968,
        H,
        `<g fill="none" stroke="${c.o.color}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">${I.map(
          (_, i) => {
            const Y = 160 + i * 178;
            return `<path d="M96 ${Y + 4}C400 ${Y - 6} 700 ${Y + 8} 872 ${Y}C880 ${Y + 40} 868 ${Y + 90} 874 ${Y + 116}C600 ${Y + 122} 300 ${Y + 110} 92 ${Y + 118}C98 ${Y + 80} 90 ${Y + 30} 96 ${Y - 4}"/>${i < I.length - 1 ? `<path d="M484 ${Y + 124}V${Y + 166}M464 ${Y + 148}L484 ${Y + 170}L506 ${Y + 146}"/>` : ''}`;
          },
        ).join('')}</g>`,
      ).querySelectorAll('path');
    const W = I.map((x, i) => {
      const d = el(
        B,
        abs(110, 160 + i * 178, 750) +
          `text-align:center;font:400 64px/122px ${F.marker};color:#1b1d23;white-space:nowrap`,
        esc(x),
      );
      fit(d, 700);
      return d;
    });
    const pen = el(
      B,
      abs(0, 0, 60, 220) + 'transform-origin:30px 0;z-index:5',
      `<div style="width:12px;height:24px;margin:0 auto;background:${c.o.color};border-radius:6px 6px 0 0"></div><div style="width:46px;margin:0 auto;height:190px;border-radius:12px;background:linear-gradient(90deg,#e9ecef,#fff 40%,#b9c0c7);box-shadow:0 20px 30px rgba(0,0,0,.35)"></div>`,
    );
    const n = I.length,
      sl = Math.min(0.62, (c.D - 0.7) / n);
    return (t) => {
      put(B, { y: lerp(260, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.12) });
      tt.textContent = typed(c.o.title, pr(t, 0.2, 0.5, 'lin'));
      let px = 500,
        py = 80;
      let k = 0;
      I.forEach((x, i) => {
        const T = 0.45 + i * sl;
        const p = pr(t, T, T + sl * 0.45, 'io');
        draw(P[k], p);
        if (p > 0 && p < 1) {
          const q = pointOn(P[k], p);
          px = q.x;
          py = q.y;
        }
        k++;
        W[i].textContent = typed(x, pr(t, T + sl * 0.4, T + sl * 0.8, 'lin'));
        const w = pr(t, T + sl * 0.4, T + sl * 0.8, 'lin');
        if (w > 0) {
          px = 200 + w * 560;
          py = 250 + i * 178 - Math.sin(w * 40) * 14;
        }
        if (i < n - 1) {
          draw(P[k], pr(t, T + sl * 0.8, T + sl));
          k++;
        }
      });
      put(pen, { x: px - 30, y: py, r: -38, o: pr(t, 0.3, 0.4) * (1 - pr(t, 0.45 + n * sl, 0.7 + n * sl)) });
    };
  },
);
// five looks of the same step flow
const flow = (id, cue, desc, st) =>
  def(id, { cat: 'steps', cue, desc, opts: { items: 'Find idea|Film it|Post it', color: st.color } }, (c) => {
    const I = list(c.o.items),
      n = I.length,
      h = st.h || 150,
      g = st.g || 74,
      H = n * h + (n - 1) * g,
      y = c.y(H),
      X = (i) => (st.zig ? (i % 2 ? 380 : 90) : 130),
      wd = st.zig ? 610 : 820;
    if (st.board) el(c.front, abs(40, y - 50, 1000, H + 100) + st.board());
    const N = I.map((x, i) => {
      const d = el(
        c.front,
        abs(X(i), y + i * (h + g), wd, h) +
          st.box(c, i) +
          'display:flex;align-items:center;gap:30px;padding:0 40px;z-index:3',
      );
      d.b = el(d, st.badge(c, i), st.num ? st.num(i) : i + 1);
      d.t = el(d, `font:${st.font};color:${st.ink};white-space:nowrap;letter-spacing:-1px`, esc(x));
      fit(d.t, wd - 210);
      return d;
    });
    const L = I.slice(1).map((_, i) => {
      const x0 = X(i) + wd / 2,
        x1 = X(i + 1) + wd / 2,
        ya = y + i * (h + g) + h,
        yb = ya + g;
      const s = svg(
        c.front,
        1080,
        1920,
        `<path d="M${x0} ${ya}C${x0} ${ya + g * 0.6} ${x1} ${yb - g * 0.6} ${x1} ${yb}" fill="none" stroke="${st.line || c.o.color}" stroke-width="${st.lw || 8}" stroke-linecap="round" ${st.dash ? '' : ''} style="${st.lcss || ''}"/>`,
        'z-index:2',
      );
      return s.querySelector('path');
    });
    const dot = el(
      c.front,
      abs(-15, -15, 30, 30) +
        `border-radius:50%;background:${st.dot || c.o.color};box-shadow:0 0 30px ${st.dot || c.o.color};z-index:4`,
    );
    const sl = Math.min(0.55, (c.D - 0.7) / n);
    return (t) => {
      const q = st.fps ? step(t, st.fps) : t;
      N.forEach((d, i) => {
        const T = 0.05 + i * sl;
        put(d, { ...st.enter(pr(q, T, T + 0.35, 'back'), i, q), o: pr(q, T, T + 0.1) });
        d.b.style.transform = `scale(${pr(q, T + 0.15, T + 0.45, 'back')})`;
      });
      let on = 0;
      L.forEach((p, i) => {
        const v = pr(q, 0.05 + i * sl + 0.3, 0.05 + (i + 1) * sl + 0.05, 'io');
        draw(p, v);
        if (v > 0 && v < 1) {
          const a = pointOn(p, v);
          put(dot, { x: a.x, y: a.y });
          on = 1;
        }
      });
      dot.style.opacity = on;
    };
  });
flow(
  'flow-paper',

  'how it works',
  'Steps on cream paper cards joined by ink lines',
  {
    color: '#d5452b',
    fps: 14,
    ink: '#1c1812',
    font: `700 62px ${F.serif}`,
    box: (c, i) =>
      `background:${tex('paper', '#f6eedb')};border-radius:10px;box-shadow:0 3px 0 #cdbf9f,0 26px 46px rgba(0,0,0,.35);`,
    badge: (c) =>
      `flex:none;width:86px;height:86px;border-radius:50%;background:${c.o.color};color:#fff;font:900 50px/84px ${F.serif};text-align:center`,
    line: '#1c1812',
    lw: 7,
    enter: (p, i) => ({ y: lerp(-70, 0, p), r: [-1.6, 1.2, -0.8][i % 3] * 1, s: lerp(1.15, 1, p) }),
  },
);
flow(
  'flow-glass',

  'how it works',
  'Steps on dark glass with a light travelling between them',
  {
    color: '#6ea8ff',
    ink: '#fff',
    font: `600 60px ${F.sans}`,
    box: () => dark(40),
    badge: (c) =>
      `flex:none;width:86px;height:86px;border-radius:26px;background:linear-gradient(150deg,${c.o.color},#2447a8);color:#fff;font:700 46px/86px ${F.sans};text-align:center`,
    enter: (p) => ({ y: lerp(80, 0, p), s: lerp(0.86, 1, p) }),
  },
);
flow('flow-neon', 'how it works', 'Zigzag steps joined by one glowing neon line', {
  zig: true,
  color: '#35f0c0',
  ink: '#fff',
  h: 170,
  g: 60,
  lw: 9,
  font: `400 62px ${F.neon}`,
  box: (c) =>
    `background:rgba(6,9,18,.88);border-radius:34px;box-shadow:0 0 0 5px ${c.o.color},0 0 46px ${c.o.color}99,inset 0 0 40px ${c.o.color}33;`,
  badge: (c) =>
    `flex:none;width:70px;font:400 78px/80px ${F.neon};color:${c.o.color};text-shadow:0 0 26px ${c.o.color}`,
  lcss: 'filter:drop-shadow(0 0 12px currentColor)',
  enter: (p) => ({ s: lerp(0.7, 1, p) }),
});
flow(
  'flow-steps',

  'step one, step two',
  'Big clean steps; each one grows as it becomes current',
  {
    color: '#ffcf24',
    ink: '#14161c',
    font: `800 60px ${F.mont}`,
    box: () => light(34),
    g: 44,
    badge: (c) =>
      `flex:none;width:92px;height:92px;border-radius:50%;background:${c.o.color};color:#14161c;font:800 50px/92px ${F.mont};text-align:center`,
    line: '#ffffff',
    lw: 12,
    enter: (p, i, t) => ({
      x: lerp(i % 2 ? 300 : -300, 0, p),
      s: 1 + 0.05 * Math.sin(clamp((t - 0.1 - i * 0.5) / 0.6) * Math.PI),
    }),
  },
);
flow(
  'flow-sticky',

  'ideas, plan',
  'Sticky notes slap onto a cork board with string between them',
  {
    zig: true,
    color: '#d5262b',
    fps: 14,
    ink: '#2a2410',
    h: 176,
    g: 52,
    font: `700 72px ${F.hand}`,
    board: () =>
      `background:${tex('kraft', '#c99f68')};border-radius:20px;box-shadow:inset 0 0 0 14px #7c5530,0 40px 90px rgba(0,0,0,.4);`,
    box: (c, i) =>
      `background:linear-gradient(170deg,${['#ffe66d', '#8fe3c0', '#ffb3c7', '#a9d3ff'][i % 4]},color-mix(in srgb,${['#ffe66d', '#8fe3c0', '#ffb3c7', '#a9d3ff'][i % 4]} 88%,#a08030));box-shadow:0 18px 26px rgba(0,0,0,.32);`,
    badge: (c) =>
      `flex:none;width:44px;height:44px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ff8d8d,${c.o.color} 60%);box-shadow:4px 9px 9px rgba(0,0,0,.4)`,
    num: () => '',
    lw: 6,
    enter: (p, i) => ({ s: lerp(1.5, 1, p), r: [-3, 2.5, -2][i % 3] }),
  },
);
def(
  'system-panels',
  {
    cat: 'tech',
    cue: 'my system, poora system',
    desc: 'Panels sit behind you; the camera jumps to each one as you name it',
    opts: { items: 'Idea|Film|Edit|Post', color: '#7c8cff', at: '' },
  },
  (c) => {
    c.scene('background:radial-gradient(circle at 50% 30%,#26305c,#090b16 70%)');
    const I = list(c.o.items).slice(0, 6),
      G = el(c.behind, 'position:absolute;inset:0;transform-origin:0 0');
    const Pp = I.map((x, i) => {
      const X = i % 2 ? 560 : 50,
        Y = 90 + (i >> 1) * 360,
        d = el(
          G,
          abs(X, Y, 470, 330) +
            `border-radius:36px;background:linear-gradient(160deg,rgba(255,255,255,.17),rgba(255,255,255,.05));box-shadow:inset 0 0 0 2.5px rgba(255,255,255,.22)`,
        );
      const l = el(d, abs(34, 30) + `font:800 58px ${F.sans};color:#fff;white-space:nowrap`, esc(x));
      fit(l, 400);
      el(
        d,
        abs(34, 130, 400),
        Array.from(
          { length: 4 },
          (_, k) =>
            `<i style="display:block;height:20px;border-radius:9px;margin-bottom:20px;width:${[90, 70, 82, 45][(k + i) % 4]}%;background:${k ? 'rgba(255,255,255,.2)' : c.o.color}"></i>`,
        ).join(''),
      );
      d.c = [X + 235, Y + 165];
      return d;
    });
    const T = c.o.at ? list(c.o.at).map(Number) : I.map((_, i) => 0.35 + (i * (c.D - 0.6)) / I.length);
    return (t) => {
      let k = -1;
      T.forEach((a, i) => {
        if (t >= a) k = i;
      });
      const p = k < 0 ? 0 : pr(t, T[k], T[k] + 0.32, 'io'),
        A = k > 0 ? Pp[k - 1].c : [540, 960],
        B = k < 0 ? [540, 960] : Pp[k].c,
        z0 = k > 0 ? 1.32 : 1,
        z1 = k < 0 ? 1 : 1.32,
        z = lerp(z0, z1, p),
        x = lerp(A[0], B[0], p),
        y = lerp(A[1], B[1], p),
        ty = lerp(k > 0 ? 330 : 960, k < 0 ? 960 : 330, p);
      put(G, { s: z, x: 540 - x * z, y: ty - y * z });
      Pp.forEach((d, i) => {
        d.style.boxShadow =
          i === k
            ? `inset 0 0 0 5px ${c.o.color},0 0 80px ${c.o.color}88`
            : 'inset 0 0 0 2.5px rgba(255,255,255,.2)';
        d.style.opacity = k < 0 || i === k ? 1 : 0.4;
      });
      c.person({ s: 0.72, y: 20 });
    };
  },
);
def(
  'into-folder',
  {
    cat: 'list',
    cue: 'organised, sab ek jagah',
    desc: 'Loose papers and pictures fly into one folder, which closes with a bounce',
    opts: { text: 'All my ideas', color: '#4da3ff', count: '14' },
  },
  (c) => {
    const y = c.y(470),
      cx = 540;
    const bk = el(
      c.front,
      abs(240, y, 600, 430),
      `<svg width="600" height="430" viewBox="0 0 600 430"><path d="M20 70a34 34 0 0 1 34-34h150l54 48h288a34 34 0 0 1 34 34v270a34 34 0 0 1-34 34H54a34 34 0 0 1-34-34z" fill="color-mix(in srgb,${c.o.color} 72%,#000)"/></svg>`,
    );
    const N = +c.o.count,
      Q = Array.from({ length: N }, (_, i) => {
        const d =
          i % 3
            ? el(
                c.front,
                abs(cx - 85, y + 60, 170, 214) +
                  'background:#fff;border-radius:16px;box-shadow:0 16px 34px rgba(0,0,0,.28);padding:24px 20px',
                Array.from(
                  { length: 6 },
                  (_, k) =>
                    `<i style="display:block;height:12px;border-radius:6px;background:${k ? '#d5d9e3' : c.o.color};width:${[60, 100, 88, 96, 70, 50][k]}%;margin-bottom:16px"></i>`,
                ).join(''),
              )
            : c.pic(
                c.front,
                i,
                abs(cx - 85, y + 60, 170, 214) +
                  'border-radius:16px;border:9px solid #fff;box-shadow:0 16px 34px rgba(0,0,0,.28)',
              );
        d.a = (i / N) * TAU + c.r();
        d.v = 760 + c.r() * 300;
        return d;
      });
    const fr = el(
      c.front,
      abs(240, y + 120, 600, 310) +
        `transform-origin:50% 100%;border-radius:18px 18px 40px 40px;background:linear-gradient(170deg,color-mix(in srgb,${c.o.color} 72%,#fff),${c.o.color} 60%);box-shadow:0 34px 70px rgba(0,0,0,.4),inset 0 4px 3px rgba(255,255,255,.6)`,
    );
    const l = el(
      fr,
      abs(20, 110, 560) + `text-align:center;font:800 62px ${F.sans};color:#fff;white-space:nowrap`,
      esc(c.o.text),
    );
    fit(l, 520);
    return (t) => {
      put(bk, { s: pr(t, 0, 0.3, 'back') });
      let last = 0;
      Q.forEach((d, i) => {
        const T = 0.15 + i * 0.07,
          p = pr(t, T, T + 0.55, 'in'),
          e = pr(t, 0, 0.25);
        last = T + 0.55;
        put(d, {
          x: Math.cos(d.a) * d.v * (1 - p) * e,
          y: Math.sin(d.a) * d.v * (1 - p) * e - Math.sin(p * Math.PI) * 160,
          r: (1 - p) * (i % 2 ? 60 : -60),
          s: lerp(1, 0.62, p),
          o: p >= 1 ? 0 : e,
        });
      });
      fr.style.transform = `perspective(1200px) rotateX(${lerp(-28, 0, pr(t, last, last + 0.35, 'back'))}deg) scale(${pr(t, 0, 0.3, 'back') * (1 + 0.05 * Math.sin(clamp((t - last) / 0.4) * Math.PI))})`;
    };
  },
);
def(
  'eye-dropper',
  {
    cat: 'editing',
    cue: 'colour, rang',
    desc: 'A dropper samples a colour from your shot and the whole room takes it',
    opts: { color: '#ff4f8b', text: '' },
  },
  (c) => {
    const f = c.fbox,
      X = f.cx + f.w * 0.15,
      Y = f.chin + 430,
      L = el(
        c.front,
        abs(-130, -130, 260, 260) +
          'border-radius:50%;overflow:hidden;box-shadow:0 0 0 12px #fff,0 0 0 17px rgba(0,0,0,.3),0 24px 60px rgba(0,0,0,.45)',
      ),
      g = el(
        L,
        'position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.14) 0 2px,transparent 2px 26px),repeating-linear-gradient(90deg,rgba(0,0,0,.14) 0 2px,transparent 2px 26px),' +
          c.o.color,
      );
    el(L, abs(117, 117, 26, 26) + 'box-shadow:0 0 0 4px #fff,0 0 0 7px #000');
    const S = c.scene(
        `background:radial-gradient(circle at 50% 40%,color-mix(in srgb,${c.o.color} 75%,#fff),${c.o.color} 70%)`,
      ),
      l = el(
        c.front,
        abs(0, 0, 300) +
          `text-align:center;font:700 44px ${F.mono};color:#14161c;background:#fff;border-radius:20px;padding:14px 0;box-shadow:0 16px 40px rgba(0,0,0,.3)`,
        c.o.text || c.o.color.toUpperCase(),
      );
    return (t) => {
      const p = pr(t, 0, 0.6, 'io'),
        x = lerp(1000, X, p),
        y = lerp(300, Y, p) + 0,
        k = 1 - 0.16 * Math.sin(clamp((t - 0.7) / 0.2) * Math.PI);
      put(L, { x, y, s: k * pr(t, 0, 0.2, 'back') * (1 - pr(t, 1.25, 1.5, 'in')) });
      put(l, { x: x - 150, y: y + 165, o: pr(t, 0.55, 0.7) * (1 - pr(t, 1.25, 1.45)) });
      S.style.clipPath = `circle(${pr(t, 0.8, 1.35, 'io') * 2300}px at ${X}px ${Y}px)`;
    };
  },
);
def(
  'feed-scroll',
  {
    cat: 'proof',
    cue: 'scrolling, feed',
    desc: 'A phone feed scrolls fast and stops on your post, which gets a double-tap heart',
    opts: { name: 'yourpage', text: 'the one that stops the scroll' },
  },
  (c) => {
    const w = 590,
      x = c.hasPerson ? 450 : 245,
      P = phone(c.front, x, c.hasPerson ? c.fbox.chin + 50 : 330, w, { bg: '#fff' }),
      S = el(P.scr, 'position:absolute;left:0;top:0;width:100%');
    const N = 7;
    for (let i = 0; i < N; i++) {
      const p = el(S, 'height:900px;position:relative');
      el(p, abs(24, 24, 64, 64) + `border-radius:50%;background:hsl(${i * 70} 70% 60%)`);
      el(p, abs(106, 36) + `font:700 30px ${F.sans};color:#14161c`, i === N - 2 ? esc(c.o.name) : '—');
      c.pic(p, i + 1, abs(0, 110, w, 650) + (i === N - 2 ? '' : 'filter:grayscale(.55) brightness(.9)'));
      el(
        p,
        abs(24, 784) + 'display:flex;gap:26px',
        icon(i === N - 2 ? 'heart' : 'heart', 52, i === N - 2 ? '#ff3040' : '#c4c8d2') +
          icon('comment', 50, '#14161c') +
          icon('send', 46, '#14161c'),
      );
      if (i === N - 2)
        el(p, abs(24, 846, 520) + `font:600 28px ${F.sans};color:#14161c;white-space:nowrap`, esc(c.o.text));
    }
    const h = el(
      P.scr,
      abs(w / 2 - 130, 430, 240, 240) + 'filter:drop-shadow(0 14px 26px rgba(0,0,0,.4))',
      icon('heart', 240, '#fff'),
    );
    return (t) => {
      put(P, { y: lerp(1200, 0, pr(t, 0, 0.45, 'out5')), r: c.hasPerson ? 4 : 0 });
      const p = pr(t, 0.35, 1.3, 'io');
      put(S, { y: -(N - 2) * 900 * p + 60 });
      S.style.filter = p > 0.05 && p < 0.93 ? `blur(${Math.sin(p * Math.PI) * 7}px)` : 'none';
      put(h, { s: pr(t, 1.5, 1.8, 'back') * (1 - pr(t, 2.1, 2.3, 'in')), r: -10 });
    };
  },
);
def(
  'jiggle-delete',
  {
    cat: 'strike',
    cue: 'delete, hata do',
    desc: 'App icons jiggle, a finger taps the minus, they pop away one by one',
    opts: { items: 'Stress|Noise|Queues|Fees', keep: 'Peace', color: '#34c759' },
  },
  (c) => {
    const I = [...list(c.o.items).slice(0, 5), c.o.keep],
      y = c.y(560);
    const cs = ['#ff5a5f', '#ff9f43', '#8c6cff', '#2d9cff', '#ff5fa2'];
    const Q = I.map((x, i) => {
      const d = el(c.front, abs(130 + (i % 3) * 285, y + ((i / 3) | 0) * 290, 240, 280));
      const b = el(
        d,
        abs(20, 0, 200, 200) +
          `border-radius:48px;background:linear-gradient(160deg,color-mix(in srgb,${i === I.length - 1 ? c.o.color : cs[i % 5]} 65%,#fff),${i === I.length - 1 ? c.o.color : cs[i % 5]});box-shadow:0 22px 44px rgba(0,0,0,.4),inset 0 3px 2px rgba(255,255,255,.5);display:grid;place-items:center`,
        icon(['bell', 'comment', 'cal', 'lock', 'gear', 'heart'][i === I.length - 1 ? 5 : i], 110),
      );
      const l = el(
        d,
        abs(-20, 212, 280) +
          `text-align:center;font:700 40px ${F.sans};color:#fff;text-shadow:0 3px 16px rgba(0,0,0,.8);white-space:nowrap`,
        esc(x),
      );
      fit(l, 270);
      d.m =
        i === I.length - 1
          ? null
          : el(
              d,
              abs(0, -14, 62, 62) +
                'border-radius:50%;background:#eceef3;box-shadow:0 5px 12px rgba(0,0,0,.35);display:grid;place-items:center',
              '<i style="width:30px;height:7px;border-radius:4px;background:#14161c"></i>',
            );
      return d;
    });
    const h = cursor(c.front, 96, 'hand'),
      n = I.length - 1,
      sl = Math.min(0.34, (c.D - 1) / n);
    return (t) => {
      let hx = 900,
        hy = y + 700;
      Q.forEach((d, i) => {
        const T = 0.6 + i * sl,
          o = i === n ? 0 : pr(t, T, T + 0.18, 'in');
        const j = t < 0.6 + n * sl ? Math.sin(t * 38 + i * 2) * 2.6 : 0;
        put(d, {
          s:
            pr(t, i * 0.04, 0.3 + i * 0.04, 'back') *
            (1 - o) *
            (i === n ? 1 + 0.28 * pr(t, 0.7 + n * sl, 1.05 + n * sl, 'back') : 1),
          r: j,
        });
        if (i < n) {
          const m = pr(t, T - sl * 0.8, T - 0.02, 'io');
          if (m > 0) {
            const px = i ? 130 + ((i - 1) % 3) * 285 + 30 : 900,
              py = i ? y + (((i - 1) / 3) | 0) * 290 + 20 : y + 700;
            hx = lerp(px, 130 + (i % 3) * 285 + 30, m);
            hy = lerp(py, y + ((i / 3) | 0) * 290 + 20, m);
          }
        }
      });
      put(h, { x: hx - 30, y: hy - 10, o: t < 0.6 + n * sl ? 1 : 1 - pr(t, 0.6 + n * sl, 0.8 + n * sl) });
    };
  },
);
def(
  'uninstall-trash',
  {
    cat: 'strike',
    cue: 'removed, uninstall',
    desc: 'A dialog asks, the button is pressed, the icon crumbles into dust',
    opts: {
      text: 'Delete “Excuses”?',
      sub: 'You will not miss it.',
      yes: 'Delete',
      no: 'Keep',
      color: '#ff3b30',
    },
  },
  (c) => {
    const y = c.y(500),
      B = el(
        c.front,
        abs(190, y, 700, 500) +
          'border-radius:60px;background:rgba(246,247,250,.94);backdrop-filter:blur(30px);box-shadow:0 40px 90px rgba(0,0,0,.45);text-align:center;overflow:hidden',
      );
    const r = c.r,
      N = 14,
      ic = el(c.front, abs(465, y + 44, 150, 150));
    const Q = Array.from({ length: N * N }, (_, i) => {
      const X = i % N,
        Y = (i / N) | 0,
        d = el(
          ic,
          abs((X * 150) / N, (Y * 150) / N, 150 / N + 0.6, 150 / N + 0.6) +
            `background:linear-gradient(160deg,#ff8a80,${c.o.color});background-size:150px 150px;background-position:${(-X * 150) / N}px ${(-Y * 150) / N}px`,
        );
      d.vx = (r() - 0.2) * 260;
      d.vy = -r() * 220;
      d.T = (X / N) * 0.35 + r() * 0.12;
      return d;
    });
    const a = el(B, abs(40, 220, 620) + `font:700 48px/1.15 ${F.sans};color:#14161c`, esc(c.o.text));
    fit(a, 600, 116);
    el(
      B,
      abs(40, 300, 620) + `font:500 36px ${F.sans};color:#7b8090;top:${230 + a.offsetHeight}px`,
      esc(c.o.sub),
    );
    el(
      B,
      abs(0, 390, 350, 110) +
        `border-top:2px solid #d5d8e0;border-right:2px solid #d5d8e0;font:600 44px/108px ${F.sans};color:#007aff`,
      esc(c.o.no),
    );
    const b = el(
        B,
        abs(350, 390, 350, 110) +
          `border-top:2px solid #d5d8e0;font:700 44px/108px ${F.sans};color:${c.o.color}`,
        esc(c.o.yes),
      ),
      cur = cursor(c.front, 90, 'hand');
    return (t) => {
      const p = pr(t, 0, 0.3, 'back'),
        T = 0.95;
      put(B, {
        s: lerp(1.2, 1, p) * (1 - 0.1 * pr(t, T + 0.3, T + 0.7)),
        o: pr(t, 0, 0.1) * (1 - pr(t, T + 0.55, T + 0.8)),
      });
      ic.style.opacity = pr(t, 0.05, 0.2);
      const m = pr(t, 0.35, 0.85, 'io');
      put(cur, {
        x: lerp(980, 690, m),
        y: lerp(y + 800, y + 430, m),
        s: Math.abs(t - T) < 0.07 ? 0.82 : 1,
        o: 1 - pr(t, T + 0.2, T + 0.35),
      });
      b.style.background = t > T - 0.05 && t < T + 0.12 ? '#e6e8ee' : 'transparent';
      Q.forEach((d) => {
        const q = clamp((t - T - 0.05 - d.T) / 0.75);
        put(d, { x: d.vx * q, y: d.vy * q + q * q * 420, r: q * 200, o: 1 - q });
      });
    };
  },
);
