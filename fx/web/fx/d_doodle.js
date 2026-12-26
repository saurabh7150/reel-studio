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
  tex,
  torn,
  wob,
  step,
} = K;
const TAU = Math.PI * 2;
def(
  'doodle-halo',
  {
    cat: 'emphasis',
    cue: 'me, main',
    desc: 'A hand-drawn outline boils around you like a sticker being traced',
    opts: { color: '#fff04d', width: '16' },
  },
  (c) => {
    const cv = el(c.behind, 'position:absolute;inset:0', '', 'canvas');
    cv.width = 1080;
    cv.height = 1920;
    const g = cv.getContext('2d'),
      tm = document.createElement('canvas');
    tm.width = 1080;
    tm.height = 1920;
    const q = tm.getContext('2d');
    return (t) => {
      g.clearRect(0, 0, 1080, 1920);
      if (!c.ctx.ma) return;
      const k = Math.floor(t * 8),
        W = +c.o.width * pr(t, 0, 0.4, 'back');
      q.globalCompositeOperation = 'source-over';
      q.clearRect(0, 0, 1080, 1920);
      q.drawImage(c.ctx.ma, 0, 0, 1080, 1920);
      q.globalCompositeOperation = 'source-in';
      q.fillStyle = c.o.color;
      q.fillRect(0, 0, 1080, 1920);
      for (let i = 0; i < 22; i++) {
        const a = (i / 22) * TAU,
          r = W * (1.15 + 0.35 * Math.sin(i * 2.7 + k * 1.9));
        g.drawImage(tm, Math.cos(a) * r, Math.sin(a) * r);
      }
      c.V.bgFilter = `grayscale(${pr(t, 0, 0.3)}) brightness(${1 - 0.35 * pr(t, 0, 0.3)})`;
    };
  },
);
def(
  'doodle-notes',
  {
    cat: 'emphasis',
    cue: 'explaining',
    desc: 'Crown, stars, arrows and underlines draw themselves around you',
    opts: { text: 'boss move', color: '#ffffff', accent: '#ffd52e' },
  },
  (c) => {
    const f = c.fbox,
      cx = f.cx,
      ty = f.top + 20;
    const s = svg(
      c.front,
      1080,
      1920,
      `<g fill="none" stroke="${c.o.accent}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"><path d="M${cx - 140} ${ty}L${cx - 160} ${ty - 150}L${cx - 70} ${ty - 70}L${cx} ${ty - 180}L${cx + 70} ${ty - 70}L${cx + 160} ${ty - 150}L${cx + 140} ${ty}Z"/><path d="M130 600l24 52 56 6-42 38 12 56-50-29-50 29 12-56-42-38 56-6z"/><path d="M930 420l18 40 44 5-33 30 9 44-38-22-38 22 9-44-33-30 44-5z"/></g><g fill="none" stroke="${c.o.color}" stroke-width="10" stroke-linecap="round"><path d="M70 900C110 860 150 940 190 900"/><path d="M70 950C110 910 150 990 190 950"/><path d="M900 760l90-60M920 820h105M900 880l90 50"/><path d="M220 1450C400 1410 640 1470 860 1425M260 1490C440 1465 620 1500 800 1475"/></g>`,
    ).querySelectorAll('path');
    const w = el(
      c.front,
      abs(140, 1270, 800) +
        `text-align:center;font:700 170px/1 ${F.hand};color:${c.o.color};text-shadow:0 3px 20px rgba(0,0,0,.6);white-space:nowrap`,
    );
    w.textContent = c.o.text;
    fit(w, 780);
    return (t) => {
      const q = step(t, 12);
      s.forEach((p, i) => draw(p, pr(q, 0.05 + i * 0.13, 0.45 + i * 0.13, 'io')));
      s[0].closest('svg').style.transform =
        `translate(${wob(step(t, 7), 2)}px,${wob(step(t, 7), 2, 1.3, 2)}px)`;
      w.textContent = typed(c.o.text, pr(q, 0.45, 1, 'lin'));
      put(w, { r: -3 });
    };
  },
);
def(
  'pause-circle',
  {
    cat: 'emphasis',
    cue: 'look here, yeh dekho',
    freeze: (c, t) => (t > 0.12 && t < c.D - 0.12 ? 0.12 : t),
    desc: 'Freeze frame in black and white; only the circled spot keeps its colour, with a note',
    opts: { text: 'look here', x: '.5', y: '.34', r: '230', color: '#ffe23b' },
  },
  (c) => {
    const x = c.o.x * 1080,
      y = c.o.y * 1920,
      r = +c.o.r,
      cv = el(c.front, 'position:absolute;inset:0', '', 'canvas');
    cv.width = 1080;
    cv.height = 1920;
    const g = cv.getContext('2d');
    const s = svg(
      c.front,
      1080,
      1920,
      `<g fill="none" stroke="${c.o.color}" stroke-width="14" stroke-linecap="round"><path d="M${x + r} ${y - 20}C${x + r * 0.9} ${y - r * 1.2} ${x - r * 1.1} ${y - r * 1.15} ${x - r} ${y}S${x + r * 0.8} ${y + r * 1.25} ${x + r * 1.05} ${y - 60}"/><path d="M${x + r * 0.8} ${y + r * 0.8}C${x + r * 1.2} ${y + r * 1.5} ${x + r * 0.8} ${y + r * 2.2} ${x + 60} ${y + r * 2.5}"/></g>`,
    ).querySelectorAll('path');
    const w = el(
      c.front,
      abs(90, y + r * 2.55, 900) +
        `text-align:center;font:700 150px/1 ${F.hand};color:${c.o.color};text-shadow:0 4px 24px rgba(0,0,0,.7)`,
    );
    return (t) => {
      const m = c.fade(t, 0.15, 0.12);
      c.V.filter = `grayscale(${m}) contrast(${1 + 0.15 * m}) brightness(${1 - 0.25 * m})`;
      c.V.s = 1 + 0.05 * pr(t, 0.12, c.D);
      c.V.ox = x;
      c.V.oy = y;
      g.clearRect(0, 0, 1080, 1920);
      if (c.ctx.im && m > 0.4) {
        g.save();
        g.beginPath();
        g.arc(x, y, r * c.V.s, 0, TAU);
        g.clip();
        g.translate(x, y);
        g.scale(c.V.s, c.V.s);
        g.translate(-x, -y);
        g.drawImage(c.ctx.im, 0, 0, 1080, 1920);
        g.restore();
      }
      draw(s[0], pr(t, 0.15, 0.5, 'io'));
      draw(s[1], pr(t, 0.5, 0.75));
      w.textContent = typed(c.o.text, pr(t, 0.7, 1.05, 'lin'));
    };
  },
);
def(
  'comments-reply',
  {
    cat: 'proof',
    cue: 'you asked, aapne poocha',
    desc: 'A comment card pops in, gets doodled on, then your reply types below',
    opts: {
      name: 'viewer',
      text: 'Does this work for beginners?',
      reply: 'Yes! Watch this',
      me: 'you',
      color: '#ff3d5a',
    },
  },
  (c) => {
    const y = c.y(430),
      av = (p, n, bg) =>
        el(
          p,
          `position:absolute;left:36px;top:36px;width:92px;height:92px;border-radius:50%;background:${bg};color:#fff;font:800 44px/92px ${F.sans};text-align:center`,
          esc(n[0]?.toUpperCase() || '?'),
        );
    const A = el(c.front, abs(70, y, 860, 200) + light(44)),
      B = el(c.front, abs(170, y + 224, 840, 190) + light(44) + 'background:#111318');
    av(A, c.o.name, 'linear-gradient(135deg,#7a7f8f,#434857)');
    el(A, abs(156, 40) + `font:700 32px ${F.sans};color:#7b8090`, '@' + esc(c.o.name));
    const a = el(A, abs(156, 88, 670) + `font:600 46px/1.15 ${F.sans};color:#14161c`, esc(c.o.text));
    fit(a, 670, 104);
    av(B, c.o.me, `linear-gradient(135deg,${c.o.color},#ff9a3d)`);
    el(
      B,
      abs(156, 36) + `font:700 32px ${F.sans};color:#9ba0b0`,
      '@' +
        esc(c.o.me) +
        ' <b style="background:#2a2d38;border-radius:8px;padding:3px 12px;color:#cfd3e0;font-size:24px">creator</b>',
    );
    const b = el(B, abs(156, 88, 660) + `font:600 50px/1.15 ${F.sans};color:#fff`);
    const d = svg(
      A,
      860,
      200,
      `<g fill="none" stroke="${c.o.color}" stroke-width="9" stroke-linecap="round"><path d="M150 158C330 142 560 172 800 150"/><path d="M790 20l26-46M826 48l50-22M700 8l-6-50"/></g>`,
    ).querySelectorAll('path');
    return (t) => {
      put(A, {
        y: lerp(120, 0, pr(t, 0, 0.4, 'back')),
        s: lerp(0.85, 1, pr(t, 0, 0.4, 'back')),
        r: -1.5,
        o: pr(t, 0, 0.1),
      });
      draw(d[0], pr(t, 0.45, 0.75, 'io'));
      draw(d[1], pr(t, 0.7, 0.95));
      put(B, { y: lerp(90, 0, pr(t, 0.75, 1.1, 'back')), r: 1, o: pr(t, 0.75, 0.85) });
      b.textContent = typed(c.o.reply, pr(t, 1, 1.55, 'lin'));
    };
  },
);
def(
  'comment-keyword',
  {
    cat: 'cta',
    cue: 'comment X',
    desc: 'Comment bar types your keyword; copies of it bubble up behind you',
    opts: { text: 'GUIDE', color: '#3897f0' },
  },
  (c) => {
    const f = c.fbox,
      y = c.y(150) + 60,
      Q = Array.from({ length: 12 }, (_, i) => {
        const d = el(
          c.behind,
          abs(40 + ((i * 277) % 800), 0) +
            light(40) +
            `padding:20px 36px;font:700 ${38 + (i % 3) * 12}px ${F.sans};color:#15171d;white-space:nowrap`,
          esc(c.o.text),
        );
        d.s = (i * 0.13) % 1.5;
        return d;
      });
    const B = el(c.front, abs(70, y, 940, 148) + light(80));
    el(B, abs(26, 26, 96, 96) + 'border-radius:50%;background:linear-gradient(135deg,#ff9a3d,#ff3d7a)');
    const w = el(B, abs(152, 0, 600) + `font:600 58px/148px ${F.sans};color:#14161c;white-space:nowrap`),
      p = el(
        B,
        abs(738, 0, 180) + `font:700 48px/148px ${F.sans};color:${c.o.color};text-align:center`,
        'Post',
      );
    return (t) => {
      put(B, { y: lerp(180, 0, pr(t, 0, 0.35, 'back')), o: pr(t, 0, 0.1) });
      const q = typed(c.o.text, pr(t, 0.35, 0.95, 'lin'));
      w.innerHTML =
        (q ? esc(q) : '<span style="color:#a9adb8;font-weight:500">Add a comment…</span>') +
        (Math.floor(t * 3) % 2 || t > 1.15
          ? ''
          : `<i style="display:inline-block;width:5px;height:62px;background:${c.o.color};vertical-align:middle;margin-left:4px"></i>`);
      put(p, { s: t > 1.05 && t < 1.2 ? 0.8 : 1 });
      Q.forEach((d, i) => {
        const T = 1.15 + d.s * 0.55,
          k = clamp((t - T) / 1.7);
        put(d, {
          y: lerp(1500, 60, k),
          x: wob(t, 16, 1, i),
          s: pr(t, T, T + 0.25, 'back'),
          r: wob(t, 4, 1, i),
        });
      });
    };
  },
);
def(
  'follow-bell',
  {
    cat: 'cta',
    cue: 'follow',
    desc: 'A cursor taps Follow, it turns to Following and the bell rings',
    opts: { name: 'yourpage', color: '#0a84ff', sub: 'New reel every day' },
  },
  (c) => {
    const y = c.y(230),
      B = el(c.front, abs(70, y, 940, 220) + light(60));
    const a = el(
      B,
      abs(36, 36, 148, 148) +
        `border-radius:50%;overflow:hidden;box-shadow:0 0 0 7px #fff,0 0 0 13px ${c.o.color}`,
    );
    c.pic(a, 0, 'position:absolute;inset:0;background-size:230%;background-position:50% 27%');
    const n = el(
      B,
      abs(222, 52, 330) + `font:800 52px ${F.sans};color:#14161c;white-space:nowrap`,
      esc(c.o.name),
    );
    fit(n, 320);
    el(B, abs(222, 122, 330) + `font:500 32px ${F.sans};color:#858a98;white-space:nowrap`, esc(c.o.sub));
    const b = el(
        B,
        abs(566, 60, 250, 100) + `border-radius:30px;text-align:center;font:700 42px/100px ${F.sans}`,
      ),
      k = el(B, abs(836, 66, 84, 84) + 'transform-origin:50% 5%', icon('bell', 76, '#14161c')),
      q = K.cursor(B, 86, 'hand'),
      r = el(k, abs(52, -4, 34, 34) + 'border-radius:50%;background:#ff3b30');
    return (t) => {
      put(B, { y: lerp(200, 0, pr(t, 0, 0.4, 'back')), o: pr(t, 0, 0.1) });
      const on = t > 0.95;
      b.textContent = on ? 'Following' : 'Follow';
      b.style.background = on ? '#e9ebf0' : c.o.color;
      b.style.color = on ? '#14161c' : '#fff';
      put(b, { s: 1 - 0.12 * Math.sin(clamp((t - 0.88) / 0.2) * Math.PI) });
      const m = pr(t, 0.4, 0.9, 'io'),
        m2 = pr(t, 1.1, 1.4, 'io');
      put(q, {
        x: lerp(lerp(900, 680, m), 870, m2),
        y: lerp(lerp(400, 100, m), 110, m2),
        s: Math.abs(t - 0.95) < 0.07 || Math.abs(t - 1.45) < 0.07 ? 0.82 : 1,
        o: 1 - pr(t, 1.7, 1.9),
      });
      const u = t > 1.45 ? Math.exp(-(t - 1.45) * 2.6) * Math.sin((t - 1.45) * 34) * 26 : 0;
      k.style.transform = `rotate(${u}deg)`;
      k.firstChild.style.color = t > 1.45 ? c.o.color : '#14161c';
      put(r, { s: pr(t, 1.5, 1.75, 'back') });
    };
  },
);
def(
  'wand-edits',
  {
    cat: 'editing',
    cue: 'magic, automatically',
    desc: 'A magic wand waves and edit chips pop out with sparkles',
    opts: { items: 'Captions|Zooms|Colour|Music|Cuts', color: '#a98bff' },
  },
  (c) => {
    const I = list(c.o.items),
      y = c.y(420),
      pos = [
        [90, 40],
        [470, 0],
        [700, 150],
        [180, 210],
        [520, 290],
      ];
    const Q = I.slice(0, 5).map((x, i) => {
      const d = el(
        c.front,
        abs(pos[i][0], y + pos[i][1]) +
          glass(60) +
          `padding:22px 40px;font:700 54px ${F.sans};color:#fff;white-space:nowrap;display:flex;gap:18px;align-items:center;text-shadow:0 2px 10px rgba(0,0,0,.35)`,
        icon('spark', 42, c.o.color) + esc(x),
      );
      return d;
    });
    const S = Array.from({ length: 40 }, (_, i) => {
      const d = el(c.front, abs(0, 0), icon('spark', 16 + c.r() * 34, i % 3 ? '#fff' : c.o.color));
      d.i = i % 5;
      d.a = c.r() * TAU;
      d.v = 60 + c.r() * 170;
      return d;
    });
    const w = el(
      c.front,
      abs(0, 0, 40, 360) + 'transform-origin:20px 20px;z-index:9',
      '<div style="width:26px;height:330px;margin-left:7px;border-radius:14px;background:linear-gradient(90deg,#222,#666 45%,#111);box-shadow:0 14px 30px rgba(0,0,0,.4)"><div style="height:52px;border-radius:14px;background:linear-gradient(90deg,#ddd,#fff,#bbb)"></div></div>',
    );
    return (t) => {
      const P = Q.map((d, i) => [pos[i][0] + 130, y + pos[i][1] + 50]),
        k = clamp((t - 0.05) / 0.26, 0, 4.99),
        j = Math.min(P.length - 1, k | 0),
        n = Math.min(P.length - 1, j + 1),
        e = K.E.io(k % 1);
      put(w, {
        x: lerp(P[j][0], P[n][0], e),
        y: lerp(P[j][1], P[n][1], e),
        r: -32 + Math.sin(t * 9) * 12,
        o: 1 - pr(t, 1.7, 1.9),
      });
      Q.forEach((d, i) => put(d, { s: pr(t, 0.05 + i * 0.26, 0.4 + i * 0.26, 'back'), y: wob(t, 5, 1, i) }));
      S.forEach((d) => {
        const T = 0.05 + d.i * 0.26,
          p = pr(t, T, T + 0.8),
          q = P[d.i] || [0, 0];
        put(d, {
          x: q[0] + Math.cos(d.a) * d.v * p,
          y: q[1] + Math.sin(d.a) * d.v * p + p * p * 60,
          s: t > T ? Math.sin(p * Math.PI) * 1.3 : 0,
          r: t * 120,
        });
      });
    };
  },
);
def(
  'hand-puppet',
  {
    cat: 'mood',
    cue: 'story, kahani',
    desc: 'A lamp clicks on and a hand-shadow bird flaps across the wall behind you',
    opts: { color: '#ffdb9a' },
  },
  (c) => {
    const W = c.scene('background:#1a0f07'),
      L = el(
        c.behind,
        `position:absolute;inset:0;background:radial-gradient(circle at 50% 22%,#fff0cf 0,${c.o.color} 22%,#b9813f 42%,#3a2210 70%)`,
      );
    const s = svg(
        c.behind,
        1080,
        900,
        `<g fill="#1a0d05" style="filter:blur(3px)"><g id=wl><path d="M540 420C470 300 330 210 150 230 190 260 200 280 190 300 230 310 240 330 235 352 280 352 292 372 290 394 350 392 440 440 520 480Z"/></g><g id=wr><path d="M540 420C610 300 750 210 930 230 890 260 880 280 890 300 850 310 840 330 845 352 800 352 788 372 790 394 730 392 640 440 560 480Z"/></g><path d="M500 400C500 350 520 330 540 300 545 285 560 280 570 292L598 300 572 312C575 350 585 390 580 430 580 500 560 560 540 590 515 550 498 480 500 400Z"/></g>`,
      ),
      [a, b] = [s.querySelector('#wl'), s.querySelector('#wr')];
    return (t) => {
      const on = t < 0.08 ? 0 : t < 0.16 ? 0.6 : t < 0.22 ? 0.15 : 1;
      L.style.opacity = on;
      const q = step(t, 14),
        w = Math.sin(q * 9);
      a.setAttribute(
        'transform',
        `translate(540 430) rotate(${w * 20}) scale(1 ${1 + w * 0.15}) translate(-540 -430)`,
      );
      b.setAttribute(
        'transform',
        `translate(540 430) rotate(${-w * 20}) scale(1 ${1 + w * 0.15}) translate(-540 -430)`,
      );
      put(s.parentNode, { x: lerp(-420, 420, clamp(t / c.D)), y: -40 + w * -26, s: 0.86, o: on });
      c.person({ s: 0.74 });
      c.V.perFilter = `brightness(${lerp(0.5, 0.86, on)}) sepia(.32)`;
    };
  },
);
