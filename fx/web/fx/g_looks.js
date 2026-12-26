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
  icon,
  typed,
  tex,
  torn,
  wob,
  step,
  E,
} = K;
const TAU = Math.PI * 2;
const lum = (d, i) => (d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11) / 255;
// read the current frame small, person or whole
function grab(c, w, h, who = 'im') {
  const v = grab.c || (grab.c = document.createElement('canvas'));
  v.width = w;
  v.height = h;
  const g = v.getContext('2d', { willReadFrequently: true });
  g.clearRect(0, 0, w, h);
  const s = who === 'per' ? c.ctx.person : c.ctx.im;
  if (s) g.drawImage(s, 0, 0, w, h);
  return g.getImageData(0, 0, w, h).data;
}
const full = (p, css = '') => {
  const v = el(p, 'position:absolute;inset:0;' + css, '', 'canvas');
  v.width = 1080;
  v.height = 1920;
  return v.getContext('2d');
};
def(
  'ascii-me',
  {
    cat: 'tech',
    cue: 'code, AI',
    desc: 'You turn into glowing letters, column by column, then back',
    opts: { color: '#39ff88', chars: ' .:-=+*#%@', bg: '#04100a' },
  },
  (c) => {
    const g = full(c.front),
      C = c.o.chars,
      W = 72,
      H = 96,
      cw = 15,
      ch = 20;
    return (t) => {
      const m = c.fade(t, 0.5, 0.4),
        d = grab(c, W, H);
      g.clearRect(0, 0, 1080, 1920);
      const X = E.io(m) * 1200;
      g.save();
      g.beginPath();
      g.rect(0, 0, X, 1920);
      g.clip();
      g.fillStyle = c.o.bg;
      g.fillRect(0, 0, 1080, 1920);
      g.font = `700 21px ${F.mono}`;
      g.textBaseline = 'top';
      g.shadowColor = c.o.color;
      for (let y = 0; y < H; y++)
        for (let x = 0; x < W; x++) {
          const i = (y * W + x) * 4,
            l = clamp(lum(d, i) * 1.35 - 0.05),
            k = Math.min(C.length - 1, (l * C.length) | 0);
          if (!k) continue;
          g.globalAlpha = 0.25 + l * 0.75;
          g.fillStyle = c.o.color;
          g.fillText(C[k], x * cw, y * ch);
        }
      g.restore();
      g.globalAlpha = 1;
      if (X > 0 && X < 1100) {
        g.fillStyle = c.o.color;
        g.fillRect(X - 6, 0, 10, 1920);
      }
    };
  },
);
def(
  'ascii-letters',
  {
    cat: 'tech',
    cue: 'built from words',
    desc: 'Only you become letters, built from your own word, in full colour',
    opts: { text: 'REEL', bg: '#0b0c12' },
  },
  (c) => {
    const S = c.scene(`background:${c.o.bg}`),
      g = full(c.front),
      W = 68,
      H = 88,
      L = K.chars(c.o.text);
    return (t) => {
      const m = c.fade(t, 0.35, 0.3),
        d = grab(c, W, H, 'per');
      S.style.opacity = m;
      c.V.perFilter = `opacity(${1 - m})`;
      g.clearRect(0, 0, 1080, 1920);
      g.textBaseline = 'top';
      const cw = 1080 / W,
        ch = 1920 / H,
        off = Math.floor(t * 10);
      for (let y = 0; y < H; y++)
        for (let x = 0; x < W; x++) {
          const i = (y * W + x) * 4;
          if (d[i + 3] < 90) continue;
          const l = lum(d, i);
          g.globalAlpha = m * clamp(m * 3 - (y / H) * 1.5);
          g.fillStyle = `rgb(${Math.min(255, d[i] * 1.2 + 48)},${Math.min(255, d[i + 1] * 1.2 + 48)},${Math.min(255, d[i + 2] * 1.2 + 56)})`;
          g.font = `800 ${10 + l * 18}px ${F.mono}`;
          g.fillText(L[(x + y * 3 + off) % L.length], x * cw, y * ch);
        }
      g.globalAlpha = 1;
    };
  },
);
def(
  'pixel-me',
  {
    cat: 'tech',
    cue: 'game, retro',
    desc: 'You drop into big game pixels with fewer colours, then snap back sharp',
    opts: { size: '22', bar: 'LEVEL UP' },
  },
  (c) => {
    const g = full(c.front);
    g.imageSmoothingEnabled = false;
    const h = el(
      c.front,
      abs(0, 170, 1080) + `text-align:center;font:400 66px ${F.pix};color:#fff;text-shadow:7px 7px 0 #000`,
    );
    h.textContent = c.o.bar;
    fit(h, 960);
    return (t) => {
      const m = c.fade(t, 0.4, 0.35),
        s = Math.max(4, Math.round(lerp(4, +c.o.size, m))),
        W = Math.ceil(1080 / s),
        H = Math.ceil(1920 / s),
        d = grab(c, W, H);
      const o = new ImageData(W, H),
        e = o.data;
      for (let i = 0; i < d.length; i += 4) {
        const x = (i / 4) % W,
          y = (i / 4 / W) | 0,
          b = (x + y) % 2 ? 5 : -5;
        for (let k = 0; k < 3; k++) e[i + k] = clamp(Math.round((d[i + k] * 1.12 + b) / 42) * 42, 0, 255);
        e[i + 3] = 255;
      }
      const v = document.createElement('canvas');
      v.width = W;
      v.height = H;
      v.getContext('2d').putImageData(o, 0, 0);
      g.clearRect(0, 0, 1080, 1920);
      g.globalAlpha = clamp(m * 4);
      g.drawImage(v, 0, 0, W * s, H * s);
      g.globalAlpha = 1;
      put(h, { o: t > 0.45 && t < c.D - 0.4 && Math.floor(t * 4) % 4 < 3 ? 1 : 0 });
    };
  },
);
def(
  'riso-print',
  {
    cat: 'mood',
    cue: 'art, print',
    desc: 'A two-ink print look with dots and inks slightly out of line',
    opts: { ink1: '#ff4c3b', ink2: '#1c47d8', paper: '#f6efdf' },
  },
  (c) => {
    const g = full(c.front),
      rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
    const W = 180,
      H = 320,
      s = 6;
    return (t) => {
      const m = c.fade(t, 0.2, 0.17),
        d = grab(c, W, H),
        k = Math.floor(t * 8);
      g.globalAlpha = 1;
      g.clearRect(0, 0, 1080, 1920);
      g.globalCompositeOperation = 'source-over';
      g.fillStyle = c.o.paper;
      g.fillRect(0, 0, 1080, 1920);
      g.globalCompositeOperation = 'multiply';
      for (const [ink, ang, ox, oy, f] of [
        [
          c.o.ink1,
          0.26,
          7 + (k % 3),
          -5,
          (i) => clamp(1.02 - lum(d, i) * 1.02 - 0.05 + ((d[i] - d[i + 2]) / 255) * 0.45),
        ],
        [c.o.ink2, 1.3, -6, 6 - (k % 2) * 3, (i) => clamp((0.62 - lum(d, i)) * 1.75)],
      ]) {
        g.fillStyle = ink;
        g.beginPath();
        const st = 11.5,
          ca = Math.cos(ang),
          sa = Math.sin(ang);
        for (let a = -1300; a < 1300; a += st)
          for (let b = -1300; b < 1300; b += st) {
            const x = 540 + a * ca - b * sa,
              y = 960 + a * sa + b * ca;
            if (x < 0 || y < 0 || x >= 1080 || y >= 1920) continue;
            const v = f((((y / s) | 0) * W + ((x / s) | 0)) * 4),
              r = Math.sqrt(v) * st * 0.72;
            if (r > 0.9) {
              g.moveTo(x + ox + r, y + oy);
              g.arc(x + ox, y + oy, r, 0, TAU);
            }
          }
        g.fill();
      }
      g.globalCompositeOperation = 'source-over';
      g.canvas.style.opacity = m;
    };
  },
);
def(
  'engraving',
  {
    cat: 'mood',
    cue: 'money, history',
    desc: 'You are engraved like a banknote portrait, line by line',
    opts: { ink: '#1d4a36', paper: '#e9efdc' },
  },
  (c) => {
    const g = full(c.front),
      W = 216,
      H = 384;
    return (t) => {
      const m = c.fade(t, 0.1, 0.17),
        d = grab(c, W, H),
        rv = pr(t, 0, 0.8, 'io');
      g.clearRect(0, 0, 1080, 1920);
      g.globalAlpha = 1;
      g.fillStyle = c.o.paper;
      g.fillRect(0, 0, 1080, 1920);
      g.strokeStyle = g.fillStyle = c.o.ink;
      const L = (x, y) => {
        const i = ((clamp(y / 5, 0, H - 1) | 0) * W + (clamp(x / 5, 0, W - 1) | 0)) * 4;
        return lum(d, i);
      };
      const st = 11.5;
      for (let r = 0; r < 1920 / st + 14; r++) {
        if ((r * st) / 2000 > rv) break;
        const top = [],
          bot = [];
        for (let x = -6; x <= 1086; x += 6) {
          const y = r * st - 70 + Math.sin(x / 170 + 0.6) * 30 + Math.cos(x / 90) * 4,
            w = clamp(1.08 - L(x, y) * 1.12, 0.05, 1) * st * 0.52;
          top.push([x, y - w]);
          bot.push([x, y + w]);
        }
        g.beginPath();
        top.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
        bot.reverse().forEach((p) => g.lineTo(p[0], p[1]));
        g.fill();
      }
      g.lineWidth = 2.2;
      g.beginPath();
      for (let k = -1920; k < 1080; k += 13) {
        let on = false;
        for (let q = 0; q <= 1920 * rv; q += 8) {
          const x = k + q,
            y = q;
          if (x < 0 || x > 1080) {
            on = false;
            continue;
          }
          if (L(x, y) < 0.27) {
            on ? g.lineTo(x, y) : g.moveTo(x, y);
            on = true;
          } else on = false;
        }
      }
      g.stroke();
      g.canvas.style.opacity = m;
    };
  },
);
def(
  'xray-cutout',
  {
    cat: 'tech',
    cue: 'inside, andar se',
    desc: 'A scan bar passes over you and shows an x-ray version of you',
    opts: { color: '#8fe9ff' },
  },
  (c) => {
    const cv = el(c.front, 'position:absolute;inset:0', '', 'canvas');
    cv.width = 540;
    cv.height = 960;
    cv.style.cssText += 'width:1080px;height:1920px';
    const g = cv.getContext('2d'),
      b = el(c.front, abs(0, 0, 1080, 12) + `background:${c.o.color};box-shadow:0 0 60px 12px ${c.o.color}`);
    return (t) => {
      const p = 0.5 - 0.5 * Math.cos(clamp(t / c.D) * TAU),
        y = p * 960;
      g.clearRect(0, 0, 540, 960);
      g.save();
      g.beginPath();
      g.rect(0, 0, 540, y);
      g.clip();
      g.fillStyle = '#04121d';
      g.fillRect(0, 0, 540, 960);
      g.filter = 'invert(1) grayscale(1) contrast(1.7) brightness(.82)';
      g.drawImage(c.ctx.person, 0, 0, 540, 960);
      g.filter = 'none';
      g.globalCompositeOperation = 'multiply';
      g.fillStyle = c.o.color;
      g.fillRect(0, 0, 540, 960);
      g.globalCompositeOperation = 'screen';
      g.globalAlpha = 0.22;
      g.fillStyle = '#0d3d5c';
      g.fillRect(0, 0, 540, 960);
      g.restore();
      put(b, { y: y * 2 - 6 });
    };
  },
);
def(
  'xray-mic',
  {
    cat: 'tech',
    cue: 'my mic, sound',
    desc: 'A glass microphone shows its parts and sound waves run through it',
    opts: { text: 'capsule|grille|body', color: '#6fe3ff' },
  },
  (c) => {
    const L = list(c.o.text),
      y = c.y(560) - 20,
      P = [],
      s = svg(
        c.front,
        1080,
        1920,
        `<g transform="translate(390 ${y})" fill="none" stroke="${c.o.color}" stroke-width="6" stroke-linecap="round"><rect x="40" y="0" width="220" height="330" rx="110" fill="rgba(10,30,48,.82)"/>${Array.from({ length: 6 }, (_, i) => `<path d="M48 ${70 + i * 36}H252" stroke-opacity=".5" stroke-width="3"/>`).join('')}${Array.from({ length: 5 }, (_, i) => `<path d="M${80 + i * 35} ${24}V306" stroke-opacity=".35" stroke-width="3"/>`).join('')}<circle cx="150" cy="140" r="62" fill="${c.o.color}33"/><circle cx="150" cy="140" r="34"/><path d="M40 380h220l-24 190H64z" fill="rgba(10,30,48,.82)"/><path d="M92 420h116M98 460h104M104 500h92" stroke-opacity=".6"/><path d="M40 330v50M260 330v50"/></g>`,
      ),
      W = [0, 1, 2, 3].map((i) => {
        const d = svg(
          c.front,
          1080,
          1920,
          `<path d="M${350 - i * 52} ${y + 40 + i * -10}q-46 110 0 ${220 + i * 20}M${730 + i * 52} ${y + 40 + i * -10}q46 110 0 ${220 + i * 20}" fill="none" stroke="${c.o.color}" stroke-width="9" stroke-linecap="round"/>`,
        );
        return d;
      }),
      T = [
        [700, 140, 1],
        [60, 60, 0],
        [700, 470, 1],
      ].map((p, i) =>
        L[i]
          ? el(
              c.front,
              abs(p[2] ? 760 : 40, y + p[1], 280) +
                `font:700 38px ${F.mono};color:${c.o.color};text-align:${p[2] ? 'left' : 'right'};text-shadow:0 2px 14px #000`,
              esc(L[i]),
            )
          : null,
      );
    s.style.filter = `drop-shadow(0 0 22px ${c.o.color}88)`;
    return (t) => {
      put(s.parentNode, { y: lerp(500, 0, pr(t, 0, 0.45, 'out5')), o: pr(t, 0, 0.15) });
      W.forEach((d, i) => {
        d.style.opacity = pr(t, 0.3, 0.5) * clamp(0.5 + 0.5 * Math.sin(t * 10 - i * 1.1));
      });
      T.forEach((d, i) => d && put(d, { o: pr(t, 0.6 + i * 0.15, 0.8 + i * 0.15) }));
      c.V.filter = `brightness(${1 - 0.35 * c.fade(t, 0.3)}) saturate(${1 - 0.4 * c.fade(t, 0.3)})`;
    };
  },
);
def(
  'xray-layers',
  {
    cat: 'editing',
    cue: 'how this reel is made',
    desc: 'Your shot tilts in 3D and splits into layers: background, you, text, sound',
    opts: { items: 'background|you|captions|sound', color: '#8fe9ff', text: 'YOUR HOOK' },
  },
  (c) => {
    const S = el(
        c.front,
        'position:absolute;inset:0;background:radial-gradient(circle at 50% 45%,#1d2740,#07090f 75%);perspective:2600px',
      ),
      I = list(c.o.items),
      G = el(S, abs(270, 430, 540, 960) + 'transform-style:preserve-3d');
    const mk = () => {
      const v = el(G, 'position:absolute;inset:0;border-radius:26px', '', 'canvas');
      v.width = 540;
      v.height = 960;
      return v;
    };
    const a = mk(),
      b = mk(),
      d = el(
        G,
        'position:absolute;inset:0;border-radius:26px;display:grid;place-items:center;padding-top:520px',
      ),
      e = el(
        G,
        'position:absolute;inset:0;border-radius:26px;display:flex;align-items:center;justify-content:center;gap:11px;padding-top:760px',
      );
    const w = el(
      d,
      `font:400 100px ${F.tall};color:#ffe23f;-webkit-text-stroke:3px #000;white-space:nowrap`,
      esc(c.o.text),
    );
    fit(w, 470);
    const B = Array.from({ length: 22 }, () =>
      el(e, `width:12px;height:120px;border-radius:9px;background:${c.o.color}`),
    );
    const A = [a, b, d, e],
      T = I.slice(0, 4).map((x, i) =>
        el(
          A[i].tagName === 'CANVAS' ? G : G,
          abs(0, -66) + `font:700 44px ${F.mono};color:${c.o.color};white-space:nowrap`,
          esc(x),
        ),
      );
    return (t) => {
      const im = c.ctx.im,
        g = a.getContext('2d'),
        q = b.getContext('2d');
      if (im) {
        g.filter = 'brightness(.85)';
        g.drawImage(c.ctx.plate, 0, 0, 540, 960);
        g.filter = 'none';
      }
      q.clearRect(0, 0, 540, 960);
      q.drawImage(c.ctx.person, 0, 0, 540, 960);
      const p = pr(t, 0.15, 0.85, 'io');
      G.style.transform = `scale(${lerp(2, 1, p)}) translateX(${-60 * p}px) rotateY(${-42 * p + wob(t, 2, 0.5)}deg) rotateX(${10 * p}deg)`;
      put(S, { o: pr(t, 0, 0.1) });
      A.forEach((n, i) => {
        const z = (i - 1.5) * 210 * pr(t, 0.35, 1.05, 'back');
        n.style.transform = `translateZ(${z}px)`;
        n.style.boxShadow = `0 0 0 ${3 * p}px ${c.o.color}77`;
        if (T[i]) {
          T[i].style.transform = `translateZ(${z}px)`;
          T[i].style.opacity = pr(t, 0.95 + i * 0.1, 1.15 + i * 0.1);
        }
      });
      B.forEach(
        (n, i) =>
          (n.style.transform = `scaleY(${0.2 + 0.8 * Math.abs(Math.sin(t * 7 + i * 0.9) * Math.cos(t * 3 + i))})`),
      );
    };
  },
);
def(
  'vertigo',
  {
    cat: 'hook',
    cue: 'wait, kya',
    desc: 'Dolly zoom: you stay the same size while the room rushes away behind you',
    opts: { amount: '0.55' },
  },
  (c) => {
    const s = el(c.behind, 'position:absolute;inset:0', '', 'canvas');
    s.width = 540;
    s.height = 960;
    s.style.cssText += 'width:1080px;height:1920px';
    const g = s.getContext('2d');
    return (t) => {
      const p = E.io(clamp(t / (c.D - 0.15))),
        z = 1.02 + +c.o.amount * (1 - p) + 0.0,
        f = c.fbox;
      if (!c.ctx.im) return;
      g.filter = 'none';
      const cx = f.cx / 2,
        cy = f.cy / 2;
      g.setTransform(z + 0.16, 0, 0, z + 0.16, cx * (1 - z - 0.16), cy * (1 - z - 0.16));
      g.drawImage(c.ctx.plate, 0, 0, 540, 960);
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.filter = 'none';
      const k = 1 + 0.1 * p;
      c.V.perT = `translate(${f.cx}px,${f.cy}px) scale(${k}) translate(${-f.cx}px,${-f.cy}px)`;
      c.V.x = wob(t, 4);
    };
  },
);
def(
  'punch-zoom',
  {
    cat: 'emphasis',
    cue: 'make a point',
    desc: 'Two fast stepped punches onto your face, then release',
    opts: { zoom: '1.42', steps: '2' },
  },
  (c) => (t) => {
    const n = +c.o.steps,
      Z = +c.o.zoom,
      f = c.face;
    let z = 1;
    for (let i = 0; i < n; i++) z += ((Z - 1) / n) * pr(t, 0.02 + i * 0.42, 0.12 + i * 0.42, 'back');
    z = lerp(z, 1, pr(t, c.D - 0.18, c.D, 'io'));
    c.V.s = z;
    c.V.ox = f.cx;
    c.V.oy = f.cy;
    const k = ((t * 1000) / 420) % 1 < 0.25 ? 1 : 0;
    c.V.blur = k * 0;
  },
);
def(
  'pull-back',
  {
    cat: 'transition',
    cue: 'bigger picture',
    desc: 'The camera pulls back: your video is one screen on a wall of many',
    opts: { text: 'the bigger picture' },
  },
  (c) => {
    const G = el(c.under, 'position:absolute;inset:0;background:#0b0c12');
    const Q = [];
    for (let r = -2; r <= 2; r++)
      for (let k = -2; k <= 2; k++)
        if (r || k) {
          const d = c.pic(
            G,
            Math.abs(r * 5 + k) + 1,
            abs(-540, -960, 1080, 1920) + 'border-radius:80px;filter:brightness(.62)',
          );
          d.r = r;
          d.k = k;
          Q.push(d);
        }
    const l = el(
      c.front,
      abs(60, 1560, 960) +
        `text-align:center;font:italic 400 110px ${F.ital};color:#fff;text-shadow:0 5px 34px #000`,
      esc(c.o.text),
    );
    fit(l, 940);
    return (t) => {
      const s = lerp(1, 0.4, pr(t, 0.1, 1.2, 'io'));
      c.window(540 - 540 * s, 900 - 900 * s - (1 - s) * 20, 1080 * s, 1920 * s, 70 * s * (s < 1 ? 1 : 0));
      const cy = 900 - 900 * s - (1 - s) * 20 + 960 * s;
      Q.forEach((d) => put(d, { x: 540 + d.k * 1130 * s, y: cy + d.r * 1970 * s, s }));
      put(l, { o: pr(t, 1.1, 1.4), y: lerp(40, 0, pr(t, 1.1, 1.4)) });
    };
  },
);
def(
  'frame-break',
  {
    cat: 'hook',
    cue: 'out of the box',
    desc: 'Your shot shrinks into a frame but you stay bigger than it, breaking out of the edge',
    opts: { color: '#5b5bff', border: '#ffffff' },
  },
  (c) => {
    const s = c.scene(
      `background:linear-gradient(160deg,${c.o.color},color-mix(in srgb,${c.o.color} 55%,#000))`,
    );
    const f = c.fbox,
      X = 140,
      Y = Math.max(330, f.top + 140),
      W = 800,
      H = 1180,
      b = el(
        c.behind,
        abs(X, Y, W, H) +
          `border-radius:44px;overflow:hidden;box-shadow:0 0 0 16px ${c.o.border},0 50px 110px rgba(0,0,0,.45)`,
      ),
      v = el(b, abs(-X, -Y, 1080, 1920), '', 'canvas');
    v.width = 540;
    v.height = 960;
    v.style.width = '1080px';
    v.style.height = '1920px';
    const g = v.getContext('2d');
    return (t) => {
      if (c.ctx.im) {
        g.drawImage(c.ctx.plate, -20, -36, 580, 1032);
      }
      const p = pr(t, 0, 0.5, 'back');
      s.style.opacity = pr(t, 0, 0.25);
      put(b, { s: lerp(1.5, 1, p), r: lerp(-4, 0, p) });
      const k = lerp(1, 0.97, p);
      c.person({ s: k, y: 0 });
      c.V.perClip = `inset(0 ${lerp(0, X / k - 8, p)}px ${lerp(0, 1920 - Y - H, p)}px ${lerp(0, X / k - 8, p)}px round 0 0 44px 44px)`;
    };
  },
);
def(
  'presenter-split',
  {
    cat: 'comparison',
    cue: 'these instead',
    desc: 'You move to the lower half; a full comparison card takes the top',
    opts: {
      left: 'Wait for perfect::Nothing gets made',
      right: 'Start small::Better every day',
      color: '#1fbf75',
      bg: '#f4f0e6',
    },
  },
  (c) => {
    const S = el(c.under, `position:absolute;inset:0;background:${c.o.bg}`),
      mk = (s, i) => {
        const [a, b] = s.split('::'),
          d = el(
            c.front,
            abs(i ? 556 : 44, 110, 480, 690) +
              `border-radius:44px;background:${i ? c.o.color : '#fff'};color:${i ? '#fff' : '#23252e'};box-shadow:0 24px 54px rgba(0,0,0,.18);text-align:center;padding:60px 30px`,
          );
        el(
          d,
          `width:150px;height:150px;border-radius:50%;margin:0 auto 46px;display:grid;place-items:center;background:${i ? '#fff' : '#ffe3e0'}`,
          icon(i ? 'check' : 'x', 94, i ? c.o.color : '#e5342b'),
        );
        const h = el(d, `font:800 74px/1.06 ${F.mont};letter-spacing:-2px`, esc(a));
        fit(h, 420, 250);
        el(d, `font:500 44px/1.2 ${F.sans};opacity:.8;margin-top:26px`, esc(b || ''));
        return d;
      },
      A = mk(c.o.left, 0),
      B = mk(c.o.right, 1);
    return (t) => {
      const p = pr(t, 0, 0.4, 'io') * (1 - pr(t, c.D - 0.2, c.D, 'io'));
      c.window(lerp(0, 44, p), lerp(0, 860, p), lerp(1080, 992, p), lerp(1920, 1000, p), 44 * p);
      put(A, { y: lerp(-900, 0, pr(t, 0.12, 0.5, 'back')) });
      put(B, { y: lerp(-900, 0, pr(t, 0.3, 0.68, 'back')), s: 1 + 0.03 * pr(t, 1, 1.3, 'back') });
    };
  },
);
def(
  'paper-window',
  {
    cat: 'transition',
    cue: 'reveal',
    desc: 'Scissors cut a shape out of paper and your shot shows through the hole',
    opts: { color: '#e6452e', shape: 'circle' },
  },
  (c) => {
    const cv = full(c.front, 'filter:drop-shadow(0 12px 18px rgba(0,0,0,.45))'),
      im = new Image();
    im.src = tex('paper', c.o.color).slice(4, -1);
    const f = c.fbox,
      cx = 540,
      cy = f.cy + 60,
      R = 560;
    const hv = Array.from({ length: 30 }, (_, i) => {
      const a = (i / 30) * TAU,
        r = R * (c.o.shape === 'heart' ? 1 : 0.96 + c.r() * 0.08);
      return [cx + Math.cos(a) * r * 0.86, cy + Math.sin(a) * r * 1.12];
    });
    const sc = el(
      c.front,
      abs(-70, -70, 140, 140),
      `<svg width="150" height="150" viewBox="0 0 100 100"><g fill="none" stroke="#2a2a30" stroke-width="7"><circle cx="20" cy="26" r="14"/><circle cx="20" cy="74" r="14"/></g><path id="a" d="M30 34L96 60 88 66 28 42z" fill="#d6dae2"/><path id="b" d="M30 66L96 40 88 34 28 58z" fill="#f4f6fa"/></svg>`,
    );
    return (t) => {
      const g = cv,
        q = step(t, 15),
        p = clamp((q - 0.15) / 0.95),
        n = p * hv.length;
      g.globalCompositeOperation = 'source-over';
      g.clearRect(0, 0, 1080, 1920);
      const pat = im.complete && im.width ? g.createPattern(im, 'repeat') : c.o.color;
      g.fillStyle = pat;
      g.fillRect(0, 0, 1080, 1920);
      const fall = pr(t, 1.12, 1.6, 'in');
      g.beginPath();
      hv.forEach((v, i) => (i ? g.lineTo(v[0], v[1]) : g.moveTo(v[0], v[1])));
      g.closePath();
      if (p >= 1) {
        g.globalCompositeOperation = 'destination-out';
        g.fillStyle = '#000';
        g.fill();
        g.globalCompositeOperation = 'source-over';
        if (fall < 1) {
          g.save();
          g.translate(cx, cy + fall * 1900);
          g.rotate(fall * 0.7);
          g.translate(-cx, -cy);
          g.fillStyle = pat;
          g.beginPath();
          hv.forEach((v, i) => (i ? g.lineTo(v[0], v[1]) : g.moveTo(v[0], v[1])));
          g.fill();
          g.restore();
        }
      } else {
        g.beginPath();
        for (let i = 0; i <= n; i++) {
          const v = hv[i % hv.length];
          i ? g.lineTo(v[0], v[1]) : g.moveTo(v[0], v[1]);
        }
        g.strokeStyle = 'rgba(30,8,4,.75)';
        g.lineWidth = 6;
        g.stroke();
      }
      const i = Math.min(hv.length - 1, n | 0),
        a = hv[i],
        b = hv[(i + 1) % hv.length],
        k = n % 1;
      put(sc, {
        x: lerp(a[0], b[0], k),
        y: lerp(a[1], b[1], k),
        r: Math.atan2(b[1] - a[1], b[0] - a[0]) * 57.3,
        o: p < 1 ? 1 : 1 - pr(t, 1.1, 1.2),
      });
      const z = 1 + pr(t, 1.7, 2.4, 'in') * 0;
      put(g.canvas, { s: z });
    };
  },
);
def(
  'swipe-looks',
  {
    cat: 'comparison',
    cue: 'before, after',
    desc: 'A diagonal wipe sweeps before to after with labels on each side',
    opts: { text: 'BEFORE|AFTER', before: 'grayscale(1) brightness(.82) contrast(.85)', color: '#ffffff' },
  },
  (c) => {
    const cv = full(c.front),
      L = list(c.o.text).map((x, i) =>
        el(
          c.front,
          abs(i ? 620 : 60, 210, 400) +
            `text-align:${i ? 'right' : 'left'};font:400 100px ${F.tall};color:#fff;text-shadow:0 5px 26px rgba(0,0,0,.6)`,
          esc(x),
        ),
      );
    return (t) => {
      const p =
          t < 0.5
            ? lerp(1.25, 0.5, pr(t, 0.05, 0.5, 'io'))
            : lerp(0.5, -0.25, pr(t, c.D - 0.7, c.D - 0.1, 'io')),
        x = p * 1080 + (t > 0.5 ? wob(t, 14) : 0),
        g = cv;
      g.clearRect(0, 0, 1080, 1920);
      if (!c.ctx.im) return;
      g.save();
      g.beginPath();
      g.moveTo(-400, 0);
      g.lineTo(x + 170, 0);
      g.lineTo(x - 170, 1920);
      g.lineTo(-400, 1920);
      g.clip();
      g.filter = c.o.before;
      g.drawImage(c.ctx.im, 0, 0, 1080, 1920);
      g.restore();
      g.strokeStyle = c.o.color;
      g.lineWidth = 12;
      g.beginPath();
      g.moveTo(x + 170, 0);
      g.lineTo(x - 170, 1920);
      g.stroke();
      L[0] && put(L[0], { o: clamp((p + 0.05) * 5) * pr(t, 0.1, 0.3) });
      L[1] && put(L[1], { o: clamp((1 - p - 0.1) * 5) });
    };
  },
);
def(
  'cutout-move',
  {
    cat: 'transition',
    cue: 'move over, side',
    desc: 'You slide aside as a cut-out, leaving room for a card on the empty side',
    opts: {
      text: 'What you need',
      items: 'One idea|A quiet room|Your phone',
      side: 'left',
      color: '#ffd84a',
    },
  },
  (c) => {
    const s = c.scene(`background:${c.o.color}`),
      R = c.o.side !== 'right',
      x = R ? 500 : 40,
      B = el(c.front, abs(x, 300, 540) + 'color:#17140a'),
      h = el(B, `font:400 118px/1 ${F.tall}`, esc(c.o.text));
    fit(h, 520, 360);
    const Q = list(c.o.items).map((i) => {
      const d = el(
        B,
        `display:flex;gap:20px;align-items:center;margin-top:30px;font:700 46px/1.1 ${F.sans}`,
        `<span style="flex:none;width:60px;height:60px;border-radius:50%;background:#17140a;display:grid;place-items:center">${icon('check', 36, c.o.color)}</span>${esc(i)}`,
      );
      return d;
    });
    return (t) => {
      const m = E.io(clamp(t / 0.45)) * (1 - E.io(clamp((t - c.D + 0.3) / 0.3)));
      s.style.opacity = clamp(m * 3);
      c.person({ x: (R ? -300 : 300) * m, s: lerp(1, 0.8, m), y: 0 });
      B.style.opacity = clamp(m * 2 - 1);
      put(h, { x: lerp(R ? 300 : -300, 0, pr(t, 0.2, 0.55)) });
      Q.forEach((d, i) =>
        put(d, {
          x: lerp(R ? 200 : -200, 0, pr(t, 0.45 + i * 0.14, 0.75 + i * 0.14, 'back')),
          o: pr(t, 0.45 + i * 0.14, 0.6 + i * 0.14),
        }),
      );
    };
  },
);
def(
  'glass-tunnel',
  {
    cat: 'hook',
    cue: 'first two seconds',
    desc: 'You fly out through a tunnel of glass frames into the shot',
    opts: { text: 'WAIT', color: '#9fd0ff' },
  },
  (c) => {
    const S = el(c.front, 'position:absolute;inset:0;perspective:800px;overflow:hidden');
    const Q = Array.from({ length: 14 }, (_, i) => {
      const d = el(
        S,
        abs(90, 160, 900, 1600) +
          `border-radius:120px;border:26px solid rgba(255,255,255,.2);box-shadow:inset 0 0 90px ${c.o.color}77,0 0 60px ${c.o.color}55,inset 0 0 0 3px rgba(255,255,255,.75)`,
      );
      d.z = i / 14;
      return d;
    });
    const w = el(
      S,
      abs(0, 820, 1080) +
        `text-align:center;font:400 380px/1 ${F.tall};color:#fff;text-shadow:0 0 90px ${c.o.color}`,
      esc(c.o.text),
    );
    fit(w, 980);
    return (t) => {
      const e = 1 - pr(t, c.D - 0.45, c.D - 0.05, 'in');
      Q.forEach((d) => {
        const z = (d.z + t * 0.75) % 1;
        put(d, { z: lerp(-3200, 790, z), r: z * 50 - 25, o: clamp(z * 4) * clamp((1 - z) * 8) * e });
      });
      put(w, {
        s: t < c.D - 0.4 ? lerp(0.4, 1, pr(t, 0, 0.35, 'back')) : lerp(1, 7, pr(t, c.D - 0.4, c.D, 'in')),
        o: t < c.D - 0.4 ? pr(t, 0, 0.1) : 1 - pr(t, c.D - 0.25, c.D),
      });
      c.V.s = lerp(1.5, 1, pr(t, 0.2, c.D, 'io'));
      c.V.blur = 10 * e;
      c.V.filter = `brightness(${lerp(1, 0.55, e)}) saturate(1.3)`;
    };
  },
);
