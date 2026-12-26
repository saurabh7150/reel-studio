// Shared drawing kit for every effect. Everything is a pure function of time, so any frame can be drawn alone.
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, p) => a + (b - a) * p;
export const E = {
  lin: (p) => p,
  out: (p) => 1 - Math.pow(1 - p, 3),
  out5: (p) => 1 - Math.pow(1 - p, 5),
  in: (p) => p * p * p,
  io: (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
  back: (p) => {
    const c = 1.9;
    return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2);
  },
  spring: (p) => (p <= 0 ? 0 : p >= 1 ? 1 : 1 - Math.exp(-7 * p) * Math.cos(11 * p)),
  bounce: (p) => {
    const n = 7.5625,
      d = 2.75;
    if (p < 1 / d) return n * p * p;
    if (p < 2 / d) return n * (p -= 1.5 / d) * p + 0.75;
    if (p < 2.5 / d) return n * (p -= 2.25 / d) * p + 0.9375;
    return n * (p -= 2.625 / d) * p + 0.984375;
  },
};
// progress of t between a and b, eased
export const pr = (t, a, b, e = 'out') => E[e](clamp((t - a) / (b - a || 1e-6)));
export const rng = (s) => () => {
  s |= 0;
  s = (s + 0x6d2b79f5) | 0;
  let t = Math.imul(s ^ (s >>> 15), 1 | s);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
export const list = (s) =>
  Array.isArray(s)
    ? s
    : String(s ?? '')
        .split('|')
        .map((x) => x.trim())
        .filter(Boolean);
export const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
const SEG = new Intl.Segmenter('hi', { granularity: 'grapheme' });
export const chars = (s) => [...SEG.segment(String(s))].map((x) => x.segment); // keeps Hindi letters whole
export function el(p, css = '', html = '', tag = 'div') {
  const d = document.createElement(tag);
  d.style.cssText = css;
  if (html !== '') d.innerHTML = html;
  p && p.appendChild(d);
  return d;
}
export function svg(p, w, h, inner, css = '') {
  const d = el(
    p,
    `position:absolute;left:0;top:0;width:${w}px;height:${h}px;${css}`,
    `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="overflow:visible;display:block">${inner}</svg>`,
  );
  return d.firstChild;
}
// transform and opacity in one go
export function put(n, { x = 0, y = 0, s = 1, sx, sy, r = 0, rx = 0, ry = 0, z = 0, o = 1, p } = {}) {
  n.style.transform = `${p ? `perspective(${p}px) ` : ''}translate3d(${x}px,${y}px,${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotate(${r}deg) scale(${sx ?? s},${sy ?? s})`;
  n.style.opacity = o;
}
// shrink text until it fits
export function fit(n, w, h = 1e9, min = 16) {
  let f = parseFloat(getComputedStyle(n).fontSize),
    i = 0;
  const R = document.createRange();
  R.selectNodeContents(n);
  while (i++ < 120 && f > min) {
    const b = R.getBoundingClientRect();
    if (b.width <= w + 1 && b.height <= h + 1) break;
    f *= 0.965;
    n.style.fontSize = f + 'px';
  }
  return f;
}
export const F = {
  sans: 'Inter,Mukta',
  fat: "'Archivo Black',HFat",
  tall: 'Anton,HFat',
  bebas: "'Bebas Neue',HFat",
  serif: "'Playfair Display','Rozha One'",
  ital: "'Instrument Serif','Rozha One'",
  hand: 'Caveat,Kalam',
  marker: "'Permanent Marker',Kalam",
  mono: "'JetBrains Mono',Mukta",
  space: "'Space Mono',Mukta",
  pix: "'Press Start 2P',HBold",
  script: 'Pacifico,Kalam',
  mont: 'Montserrat,Mukta',
  pop: 'Poppins',
  neon: "'Tilt Neon',Mukta",
  crt: 'VT323,HBold',
  type: "'Special Elite',Mukta",
  dm: "'DM Serif Display','Rozha One'",
  fatface: "'Abril Fatface','Rozha One'",
  round: "'Baloo 2'",
  block: "'Rubik Mono One',HFat",
};
export const glass = (r = 44, blur = 26, tint = 'rgba(255,255,255,.16)') =>
  `background:linear-gradient(145deg,rgba(255,255,255,.34),${tint} 38%,rgba(255,255,255,.09));backdrop-filter:blur(${blur}px) saturate(1.5) brightness(1.06);border-radius:${r}px;box-shadow:inset 0 2px 2px rgba(255,255,255,.65),inset 0 -2px 3px rgba(255,255,255,.22),inset 0 0 0 1.5px rgba(255,255,255,.22),0 34px 80px rgba(0,0,0,.34);`;
export const dark = (r = 40) =>
  `background:rgba(16,17,22,.86);backdrop-filter:blur(30px) saturate(1.4);border-radius:${r}px;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.13),inset 0 2px 0 rgba(255,255,255,.12),0 40px 90px rgba(0,0,0,.5);`;
export const light = (r = 40) =>
  `background:#fff;border-radius:${r}px;box-shadow:0 2px 6px rgba(20,20,40,.1),0 36px 80px rgba(10,10,30,.3);`;
export const abs = (x, y, w, h) =>
  `position:absolute;left:${x}px;top:${y}px;${w != null ? `width:${w}px;` : ''}${h != null ? `height:${h}px;` : ''}`;
// 12,34,567 for India or 1,234,567
export function num(v, o = {}) {
  const d = o.dec ?? 0;
  return (
    (o.pre ?? '') +
    Number(v).toLocaleString(o.loc ?? 'en-IN', { minimumFractionDigits: d, maximumFractionDigits: d }) +
    (o.suf ?? '')
  );
}
// read "₹12.5L", "672K", "59%" and count toward it in the same shape
export function count(target, p, from = 0) {
  const m = String(target).match(/^(.*?)([\d.,]+)(.*)$/);
  if (!m) return target;
  const v = parseFloat(m[2].replace(/,/g, '')),
    d = (m[2].split('.')[1] || '').length;
  const f = parseFloat(String(from).replace(/[^\d.]/g, '')) || 0;
  return m[1] + num(lerp(f, v, p), { dec: d }) + m[3];
}
export const typed = (s, p) => {
  const c = chars(s);
  return c.slice(0, Math.round(c.length * clamp(p))).join('');
};
export const splitChars = (p, s, css = '') =>
  chars(s).map((c) => el(p, 'display:inline-block;white-space:pre;' + css, esc(c), 'span'));
export const splitWords = (p, s, css = '') =>
  String(s)
    .split(/\s+/)
    .map((w, i, a) =>
      el(p, `display:inline-block;margin-right:${i < a.length - 1 ? '.26em' : 0};` + css, esc(w), 'span'),
    );
export function draw(path, p) {
  if (!path._L) {
    path._L = path.getTotalLength();
    path.style.strokeDasharray = path._L + ' ' + (path._L + 99);
  }
  path.style.strokeDashoffset = path._L * (1 - clamp(p));
  path.style.visibility = p <= 0.002 ? 'hidden' : 'visible';
}
export function pointOn(path, p) {
  if (!path._L) {
    path._L = path.getTotalLength();
  }
  const a = path.getPointAtLength(path._L * clamp(p)),
    b = path.getPointAtLength(path._L * clamp(p + 0.01));
  return { x: a.x, y: a.y, a: Math.atan2(b.y - a.y, b.x - a.x) * 57.3 };
}
export const smooth = (P) => {
  let d = `M${P[0][0]} ${P[0][1]}`;
  for (let i = 0; i < P.length - 1; i++) {
    const a = P[i - 1] || P[i],
      b = P[i],
      c = P[i + 1],
      e = P[i + 2] || c;
    d += ` C${b[0] + (c[0] - a[0]) / 6} ${b[1] + (c[1] - a[1]) / 6} ${c[0] - (e[0] - b[0]) / 6} ${c[1] - (e[1] - b[1]) / 6} ${c[0]} ${c[1]}`;
  }
  return d;
};
// torn or scissor-cut outlines, as clip-path
export function torn(r, { n = 34, d = 1.1, sides = 'tblr', cut = false } = {}) {
  const q = [];
  const j = (s) => (sides.includes(s) ? (cut ? r() * d * 0.9 : r() * d) : 0);
  const m = cut ? 6 : n;
  for (let i = 0; i < m; i++) q.push([(i / m) * 100, j('t')]);
  for (let i = 0; i < m; i++) q.push([100 - j('r'), (i / m) * 100]);
  for (let i = 0; i < m; i++) q.push([100 - (i / m) * 100, 100 - j('b')]);
  for (let i = 0; i < m; i++) q.push([j('l'), 100 - (i / m) * 100]);
  return `polygon(${q.map((a) => a[0].toFixed(2) + '% ' + a[1].toFixed(2) + '%').join(',')})`;
}
const _tex = {};
// paper, grain and dust made once from seeded noise
export function tex(kind = 'paper', c = '#f3ecdd', size = 512) {
  const k = kind + c + size;
  if (_tex[k]) return _tex[k];
  const r = rng(7),
    cv = document.createElement('canvas');
  cv.width = cv.height = size;
  const g = cv.getContext('2d', { willReadFrequently: true });
  if (kind !== 'grain') {
    g.fillStyle = c;
    g.fillRect(0, 0, size, size);
  }
  const im = g.getImageData(0, 0, size, size),
    d = im.data;
  for (let i = 0; i < d.length; i += 4) {
    const n = r() - 0.5;
    if (kind === 'grain') {
      const v = r() * 255;
      d[i] = d[i + 1] = d[i + 2] = v;
      d[i + 3] = 46;
    } else {
      const q = n * (kind === 'kraft' ? 34 : 15);
      d[i] += q;
      d[i + 1] += q;
      d[i + 2] += q;
    }
  }
  g.putImageData(im, 0, 0);
  if (kind !== 'grain')
    for (let i = 0; i < (kind === 'kraft' ? 420 : 190); i++) {
      g.strokeStyle = `rgba(${r() < 0.5 ? '255,255,255' : '70,50,30'},${r() * 0.13})`;
      g.lineWidth = 0.6 + r();
      const x = r() * size,
        y = r() * size,
        a = r() * 6.3,
        l = 5 + r() * 22;
      g.beginPath();
      g.moveTo(x, y);
      g.quadraticCurveTo(
        x + Math.cos(a) * l * 0.5 + r() * 5,
        y + Math.sin(a) * l * 0.5,
        x + Math.cos(a) * l,
        y + Math.sin(a) * l,
      );
      g.stroke();
    }
  return (_tex[k] = `url(${cv.toDataURL()})`);
}
export const ICON = {
  check:
    '<path d="M5 13l5 5L20 6" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>',
  x: '<path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>',
  heart:
    '<path d="M12 21C5 15 2 11.500 2 7.800 2 4.600 4.400 2.500 7.200 2.500c2 0 3.700 1.100 4.800 2.900 1.100-1.800 2.800-2.900 4.800-2.900C19.600 2.500 22 4.600 22 7.800 22 11.500 19 15 12 21z" fill="currentColor"/>',
  bell: '<path d="M12 2a6.500 6.500 0 0 0-6.500 6.500c0 6-2.500 7.500-2.500 7.500h18s-2.500-1.500-2.500-7.500A6.500 6.500 0 0 0 12 2zM9.500 19a2.600 2.600 0 0 0 5 0z" fill="currentColor"/>',
  play: '<path d="M7 4l14 8-14 8z" fill="currentColor"/>',
  folder:
    '<path d="M2 6a2 2 0 0 1 2-2h5l2.500 3H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2z" fill="currentColor"/>',
  doc: '<path d="M5 2h9l5 5v15H5z" fill="currentColor"/>',
  mic: '<rect x="8.500" y="2" width="7" height="12" rx="3.500" fill="currentColor"/><path d="M5 11a7 7 0 0 0 14 0M12 18v4" stroke="currentColor" stroke-width="2.200" fill="none" stroke-linecap="round"/>',
  star: '<path d="M12 1.500l3 7.300 7.800.6-6 5.100 1.900 7.600L12 18l-6.700 4.100 1.900-7.600-6-5.100 7.800-.6z" fill="currentColor"/>',
  spark: '<path d="M12 0c1 8 4 11 12 12-8 1-11 4-12 12-1-8-4-11-12-12 8-1 11-4 12-12z" fill="currentColor"/>',
  up: '<path d="M12 20V5M5 11l7-7 7 7" stroke="currentColor" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
  lock: '<rect x="4" y="10" width="16" height="12" rx="3" fill="currentColor"/><path d="M7.500 10V7a4.500 4.500 0 0 1 9 0v3" stroke="currentColor" stroke-width="2.500" fill="none"/>',
  send: '<path d="M22 2L2 10l8 4 4 8z" fill="currentColor"/>',
  plus: '<path d="M12 4v16M4 12h16" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>',
  eye: '<path d="M1 12s4-7.500 11-7.500S23 12 23 12s-4 7.500-11 7.500S1 12 1 12z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="3.500" fill="currentColor"/>',
  comment:
    '<path d="M12 2.500C6 2.500 2 6.500 2 11.500c0 3 1.500 5.500 4 7L5 22.500l5-2.200c.7.100 1.300.2 2 .2 6 0 10-4 10-9s-4-9-10-9z" fill="none" stroke="currentColor" stroke-width="2"/>',
  cal: '<rect x="2.500" y="4" width="19" height="17" rx="3" fill="none" stroke="currentColor" stroke-width="2.200"/><path d="M2.500 9.500h19M8 1.500v5M16 1.500v5" stroke="currentColor" stroke-width="2.200"/>',
  gear: '<path d="M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zm9.500 6l-2.300-1.300v-1.400L21.500 10l-2-3.500-2.500.9-1.200-.7L15.400 4H11l-.4 2.700-1.200.7-2.500-.9-2 3.500 2.300 1.300v1.400L4.900 14l2 3.500 2.500-.9 1.200.7.400 2.700h4.400l.4-2.700 1.200-.7 2.500.9z" fill="currentColor" fill-rule="evenodd"/>',
};
export const icon = (n, s = 40, c = '#fff') =>
  `<svg width="${s}" height="${s}" viewBox="0 0 24 24" style="color:${c};display:block;overflow:visible">${ICON[n] || ''}</svg>`;
export function cursor(p, s = 74, kind = 'arrow') {
  return el(
    p,
    `position:absolute;left:0;top:0;width:${s}px;height:${s}px;z-index:50;filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))`,
    kind === 'arrow'
      ? `<svg width="${s}" height="${s}" viewBox="0 0 24 24"><path d="M4 2l15.500 9.500-6.800 1.300 4 7.400-3 1.600-4-7.400L5 19z" fill="#111" stroke="#fff" stroke-width="1.500" stroke-linejoin="round"/></svg>`
      : `<svg width="${s}" height="${s}" viewBox="0 0 24 24"><path d="M9 11V4.200a1.700 1.700 0 0 1 3.400 0V10l6.300 1.200c1.300.3 2.100 1.400 1.900 2.700l-.9 5c-.3 1.800-1.800 3.100-3.600 3.100h-3.800c-1.200 0-2.300-.6-3-1.600L4.500 14.700c-.6-.9-.3-2 .6-2.500.8-.5 1.700-.3 2.400.3z" fill="#fff" stroke="#111" stroke-width="1.300"/></svg>`,
  );
}
export function phone(p, x, y, w, { h = w * 2.08, bg = '#fff', r = w * 0.145 } = {}) {
  const o = el(
    p,
    abs(x, y, w, h) +
      `background:linear-gradient(135deg,#55565c,#16171a 22%,#0a0a0c 70%,#4b4c52);border-radius:${r}px;box-shadow:0 50px 110px rgba(0,0,0,.5),inset 0 0 0 2px rgba(255,255,255,.18);`,
  );
  const b = w * 0.028;
  const s = el(o, `position:absolute;inset:${b}px;border-radius:${r - b}px;overflow:hidden;background:${bg}`);
  el(
    o,
    `position:absolute;left:50%;top:${b + w * 0.035}px;width:${w * 0.27}px;height:${w * 0.078}px;margin-left:${-w * 0.135}px;background:#050506;border-radius:99px;z-index:9`,
  );
  o.scr = s;
  return o;
}
export function win(p, x, y, w, h, { title = '', th = 'dark', bar = 62 } = {}) {
  const D = th === 'dark',
    o = el(
      p,
      abs(x, y, w, h) +
        `background:${D ? '#15161b' : '#fdfdfd'};border-radius:26px;overflow:hidden;box-shadow:0 0 0 1.5px ${D ? 'rgba(255,255,255,.14)' : 'rgba(0,0,0,.08)'},0 50px 110px rgba(0,0,0,.48);`,
    );
  el(
    o,
    `height:${bar}px;background:${D ? '#212229' : '#efeff2'};display:flex;align-items:center;padding:0 24px;gap:12px;font:600 24px Inter,Mukta;color:${D ? '#a9abb6' : '#74767f'}`,
    ['#ff5f57', '#febc2e', '#28c840']
      .map((c) => `<i style="width:19px;height:19px;border-radius:50%;background:${c}"></i>`)
      .join('') + `<span style="flex:1;text-align:center;margin-right:80px">${esc(title)}</span>`,
  );
  o.body = el(o, `position:absolute;left:0;right:0;top:${bar}px;bottom:0;overflow:hidden`);
  return o;
}
export const wob = (t, a = 1, f = 1, s = 0) =>
  a * (Math.sin(t * f * 2.1 + s) + Math.sin(t * f * 3.37 + s * 2.3) * 0.55);
export const step = (t, fps = 12) => Math.floor(t * fps + 1e-6) / fps; // hand-made, 12 poses a second
