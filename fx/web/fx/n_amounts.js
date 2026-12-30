// Amounts you can see: a note that loses a piece, piles next to each other, months on a calendar. The sizes are true:
// a piece of 2% is 2% of the note, and a pile twice as high is twice the money. All of them can open a reel, so they
// keep the rules of m_openings.js: everything important is there in the first frame, and it moves at once.
import * as K from '../kit.js';
import * as S from '../paper.js';
import { act, MOODS, person, WHO } from '../people.js';
import { rupee } from '../props.js';
import { camera, def, headline, knock } from './m_openings.js';

const { abs, clamp, el, esc, F, lerp, list, pr } = K;
const { both, minus, poly, rr, shade } = S;
const FLAT = { thick: 0, wobble: 0.003 },
  THIN = { thick: 0.014, lift: 0.5 };
const px = (y) => 960 - S.UNIT * y; // from the paper's units to the page
const ink = (c) => (S.bright(c) > 0.55 ? '#17161c' : '#ffffff');

const SCALE = [
  [/^(k|thousand|hazaa?r|हज़ार|हजार)\b|^(हज़ार|हजार)/i, 1e3],
  [/^(l|lakhs?|lacs?|लाख)\b|^लाख/i, 1e5],
  [/^(m|mn|million)\b/i, 1e6],
  [/^(cr|crores?|karod)\b|^करोड़|^करोड/i, 1e7],
  [/^(bn|billion)\b/i, 1e9],
];
/** "₹1,90,500" -> 190500, "8.5 lakh" -> 850000 */
export function amount(text) {
  const plain = String(text).replace(/[०-९]/g, (d) => d.charCodeAt(0) - 0x966);
  const m = plain.match(/(\d[\d,]*(?:\.\d+)?)\s*(.*)$/s);
  const v = m ? parseFloat(m[1].replace(/,/g, '')) : 0;
  if (!(v > 0)) throw Error(`"${text}" has no amount in it; write it in figures, such as ₹2,00,000 or 8 lakh`);
  return v * (SCALE.find(([r]) => r.test(m[2]))?.[1] || 1);
}
/** "60 months" -> 60, "5 years" -> 60 */
export function months(text) {
  const year = /\b(years?|yrs?|saal|sal)\b|साल|वर्ष/i.test(text);
  return Math.round(amount(text) * (year ? 12 : 1));
}

/** One person who watches, and changes mood at `turn`: who::pose::mood::mood afterwards */
function watcher(P, text, at, k = 0.92) {
  if (!String(text).trim()) return null;
  const [name, pose = 'stand', mood = 'smile', then = ''] = list(text)[0].split('::').map((q) => q.trim());
  if (!WHO[name]) throw Error(`no paper person called "${name}"; there are: ${Object.keys(WHO).join(', ')}`);
  const me = person(P, null, name);
  return (s, turn, look = [0.6, 0.4]) => {
    const after = s >= turn && then,
      since = after ? s - turn : s;
    const jump = 0.4 * Math.max(0, Math.sin(Math.min(1, since / 0.32) * Math.PI));
    me.g.set({ x: at[0], y: at[1] + jump, z: 1.2, k: k / (1 + 0.42 * ((me.look.head || 1) - 1)), r: 4 * knock(since) });
    act(me, s, { pose: after && !MOODS[then] ? then : pose, mood: after && MOODS[then] ? then : mood, look, talking: pose === 'talk' });
  };
}

def(
  'open-tear',
  'money that goes missing: fees, tax, a cut',
  'A huge note with the amount on it; the share that goes gets torn off at its true size, and the note shows what is left',
  {
    text: 'You get *less*',
    from: '₹2,000',
    to: '₹1,500',
    part: 'fees',
    cast: '',
    at: '',
    color: '#ffffff',
    hl: '#ffd400',
    note: '#7ccf94',
  },
  (c) => {
    const P = S.paper(c.front),
      W = 7.8,
      H = 4.3,
      Y = 0.6,
      green = c.o.note;
    const share = 1 - amount(c.o.to) / amount(c.o.from);
    if (!(share > 0 && share < 0.95))
      throw Error(`open-tear needs "to" smaller than "from" by less than 95%, not ${c.o.from} and ${c.o.to}`);
    const at = +(c.o.at || Math.min(1.2, c.D * 0.5));
    headline(c.front, c.o.text, { y: 225, h: 390, most: 210, color: c.o.color, hl: c.o.hl });

    // ---- where it tears: a small share is a corner, a bigger one a strip. Its area is the true share.
    const corner = share <= 0.15,
      rough = (n, i) => (i === 0 || i === n ? 0 : (c.r() - 0.5) * 0.17);
    let edge, middle, pivot;
    if (corner) {
      const a = Math.sqrt(2 * share * W * H * 1.5),
        b = (2 * share * W * H) / a,
        n = Math.max(6, Math.round(a * 7)),
        L = Math.hypot(a, b);
      edge = Array.from({ length: n + 1 }, (_, i) => {
        const q = i / n,
          w = rough(n, i);
        return [W / 2 - a + a * q - (b / L) * w, H / 2 - b * q - (a / L) * w];
      });
      pivot = [W / 2, H / 2 - b];
      middle = [W / 2 - a / 3, H / 2 - b / 3];
    } else {
      const x = W / 2 - share * W;
      edge = S.tornEdge(-H / 2 - 0.1, H / 2 + 0.1, x, 7, 0.16).map(([y, q]) => [q, y]).reverse(); // prettier-ignore
      pivot = [x, -H / 2];
      middle = [(x + W / 2) / 2, 0];
    }
    const far = W; // well outside the note
    const beyond = (list, d = 0) =>
      corner
        ? poly([...list.map(([x, y]) => [x - d, y - d]), [far, list.at(-1)[1] - d], [far, far], [list[0][0] - d, far]])
        : poly([...list.map(([x, y]) => [x - d, y]), [far, -far], [far, far]]);
    const gone = beyond(edge),
      fibre = beyond(edge, 0.09);

    const deep = shade(green, 0.5),
      pale = shade(green, 1.28);
    const parts = [
      [rr(W, H, 0.14), green, { z: 0 }],
      [minus(rr(W - 0.36, H - 0.36, 0.1), rr(W - 0.52, H - 0.52, 0.08)), deep, { z: 0.02, ...FLAT }],
      [S.el(3.15, 1.62), pale, { z: 0.03, ...FLAT }],
      ...[-1, 1].flatMap((q) => [
        [S.el(0.42, 0.42, q * 3.35, -1.35 * q), pale, { z: 0.04, ...FLAT }],
        [S.move(rupee(0.5), { x: q * 3.35, y: -1.35 * q }), deep, { z: 0.05, ...FLAT }],
      ]),
    ];
    const size = (words, w, most) => Math.min(most, w / S.text(words, 1, { track: 1 }).width);
    const big = S.text(c.o.from, size(c.o.from, 6.6, 2.2), { track: 1 });
    parts.push([big, deep, { z: 0.06, ...THIN }]);
    const table = P.group(null, { x: 0, y: Y, z: 0.4, cast: 1 });
    const whole = P.group(table),
      kept = P.group(table),
      torn = P.group(null, { z: 1.4, cast: 1 }),
      bit = P.group(torn, { x: -middle[0], y: -middle[1] });
    P.cut(kept, minus(rr(W, H, 0.14), gone), S.PAL.white, { z: -0.01 });
    P.cut(bit, both(rr(W, H, 0.14), fibre), S.PAL.white, { z: -0.01 });
    let first;
    parts.forEach(([shape, colour, o], i) => {
      P.cut(whole, shape, colour, o);
      const n = P.cut(kept, minus(shape, fibre), colour, o);
      if (i === parts.length - 1) first = n; // the amount changes, see below
      P.cut(bit, both(shape, gone), colour, o);
    });
    // what is left, in the room that is left
    const room = corner ? W - 1.2 : W * (1 - share) - 0.5,
      mid = corner ? -0.15 : -W / 2 + (W * (1 - share)) / 2;
    const now = P.group(kept, { x: mid, y: -0.22, z: 0.1 });
    const s2 = size(c.o.to, room * 0.96, 2.1),
      left = S.text(c.o.to, s2, { track: 1 });
    P.cut(now, S.grow(left, 0.13), S.PAL.white, { z: 0 });
    P.cut(now, left, '#c4261d', { z: 0.05, ...THIN });
    const s1 = size(c.o.from, room * 0.5, 0.62),
      old = S.text(c.o.from, s1, { track: 1 });
    const was = P.group(kept, { x: mid, y: 1.42, z: 0.07 });
    P.cut(was, old, deep, { ...FLAT });
    P.cut(was, S.stroke([[-old.width / 2 - 0.12, -0.04], [old.width / 2 + 0.12, 0.08]], 0.09), '#c4261d', { z: 0.02, ...FLAT }); // prettier-ignore
    S.ghost(c.front, c.o.from, 0, Y, big.width, size(c.o.from, 6.6, 2.2));
    S.ghost(c.front, c.o.to, mid, Y - 0.22, left.width, s2);

    // ---- under the note: somebody who watches, the piece, and what it is for
    const watch = watcher(P, c.o.cast, [-2.3, -7.7], 0.84);
    const w0 = corner ? W / 2 - edge[0][0] : share * W,
      h0 = corner ? H / 2 - edge.at(-1)[1] : H;
    const flat = !corner && w0 < h0; // a tall strip comes to rest on its side
    const k = Math.min(1, (watch ? 3.7 : 4.1) / (flat ? h0 : w0), (watch ? 2.3 : 2.6) / (flat ? w0 : h0));
    const rest = [watch ? 2.15 : c.o.part ? 2.35 : 0, watch ? -2.95 : -3.6];
    const label =
      c.o.part &&
      headline(c.front, c.o.part, watch
        ? { x: 550, w: 470, y: 1475, h: 150, most: 104, color: c.o.color, hl: c.o.hl }
        : { x: 80, w: 560, y: 1220, h: 340, most: 170, color: c.o.color, hl: c.o.hl }); // prettier-ignore
    const rip = 0.42,
      lands = at + rip + 0.3;
    return (t) => {
      camera(c, t, [at + rip, lands]);
      if (label) K.put(label.box, { o: t < lands ? 0 : 1, s: 1 + 0.2 * Math.max(0, knock(t, lands)) });
      P.draw(K.step(t, 24), (s) => {
        const ripped = s >= at;
        whole.set({ hidden: ripped });
        kept.set({ hidden: !ripped });
        torn.set({ hidden: !ripped });
        const pull = pr(s, at - 0.3, at) * (1 - pr(s, at, at + rip)); // it is pulled before it gives
        const hit = knock(s) + 0.5 * knock(s, at + rip);
        table.set({ x: -0.12 * pull, y: Y + 0.16 * Math.sin(s * 2.6), k: 1 + 0.05 * hit, r: -2 + 3 * hit + 1.1 * Math.sin(s * 3.1) + 1.6 * pull * Math.sin(s * 40) });
        const told = s >= at + rip * 0.6;
        first.set({ hidden: told });
        now.set({ hidden: !told, k: 1 + 0.16 * Math.exp(-Math.max(0, s - at - rip * 0.6) * 9) });
        was.set({ hidden: !told });
        // first it opens around the end that still holds, then it falls to its place
        const open = pr(s, at, at + rip, 'io'),
          fall = pr(s, at + rip, lands, 'io'),
          a = ((corner ? 30 : -13) * open * Math.PI) / 180;
        const dx = middle[0] - pivot[0],
          dy = middle[1] - pivot[1];
        const from = [pivot[0] + dx * Math.cos(a) - dy * Math.sin(a), Y + pivot[1] + dx * Math.sin(a) + dy * Math.cos(a)];
        torn.set({
          x: lerp(from[0], rest[0], fall),
          y: lerp(from[1], rest[1], fall) + 1.1 * Math.sin(fall * Math.PI) + (fall >= 1 ? 0.08 * Math.sin(s * 3) : 0),
          k: lerp(1, k, fall),
          r: lerp((a * 180) / Math.PI, (flat ? -84 : 9) + 5 * knock(s, lands) + 1.5 * Math.sin(s * 2.4), fall),
        });
        watch?.(s, at + rip * 0.5, s < at ? [0.5, 0.9] : [0.9, 0.5]);
      });
    };
  },
);

def(
  'open-grow',
  'two to four amounts to compare',
  'Piles of notes or coins, or bars, as high as their amounts: the first stands there at once, the next ones pile up when they are said; what is more, or missing, is marked',
  {
    text: 'What you *really* pay',
    items: 'Price::₹800|You pay::₹1,100',
    thing: 'note',
    cast: '',
    times: '',
    color: '#ffffff',
    hl: '#ffd400',
    color2: '#ff5340',
    note: '#6cc487',
  },
  (c) => {
    const P = S.paper(c.front);
    const it = list(c.o.items).slice(0, 4).map((x) => x.split('::').map((q) => q.trim())); // prettier-ignore
    if (it.length < 2 || it.some((x) => !x[1])) throw Error('open-grow needs 2 to 4 entries, each label::amount');
    const v = it.map((x) => amount(x[1])),
      top = Math.max(...v),
      n = it.length;
    const told = list(c.o.times).map(Number);
    const start = v.map((_, i) => (i ? told[i] || 0.7 + (i - 1) * 0.8 : 0));
    headline(c.front, c.o.text, { y: 225, h: 350, most: 200, color: c.o.color, hl: c.o.hl });

    const who = String(c.o.cast).trim(),
      gap = who ? [0, 0, 2.95, 2.1, 1.6][n] : [0, 0, 4.1, 2.8, 2.1][n],
      w = Math.min(3.3, gap - 0.32),
      cx = who ? -1.35 : 0,
      ground = -4.6,
      high = 5.6;
    // as many layers as fit the amounts best
    let layers = 14,
      miss = 9;
    for (let q = 12; q <= 19; q++) {
      const e = Math.max(...v.map((x) => Math.abs(Math.max(1, Math.round((x / top) * q)) / ((x / top) * q) - 1)));
      if (e < miss - 0.004) [layers, miss] = [q, e];
    }
    const h = high / layers;
    const base = Math.max(1, Math.round((v[0] / top) * layers));
    const main = c.o.thing === 'coin' ? '#f2b632' : c.o.note;
    const slab = (g, x, i, extra) => {
      const col = shade(extra ? c.o.color2 : main, i % 2 ? 0.93 : 1.04);
      const node = P.group(g, { x: x + ((i * 7) % 5) * 0.022 - 0.044, y: ground + (i + 0.5) * h, z: 0.01 * i, r: ((i * 5) % 3) * 0.5 - 0.5 });
      if (c.o.thing === 'coin') {
        P.cut(node, rr(w * 0.82, h * 0.98, h * 0.42), col);
        P.cut(node, rr(w * 0.72, h * 0.16, h * 0.08, 0, h * 0.14), shade(col, 1.3), { z: 0.004, ...FLAT });
        for (const q of [-0.3, -0.18, -0.06, 0.06, 0.18, 0.3]) P.cut(node, rr(0.035, h * 0.34, 0.01, q * w, -h * 0.2), shade(col, 0.68), { z: 0.004, ...FLAT }); // prettier-ignore
      } else {
        P.cut(node, rr(w, h * 0.98, 0.05), col);
        for (const q of [-0.22, 0.12]) P.cut(node, rr(w * 0.95, h * 0.07, 0.01, 0, h * q), shade(col, 0.7), { z: 0.003, ...FLAT });
        P.cut(node, rr(w * 0.2, h * 0.98, 0.02), extra ? '#fff3d6' : '#f7efd9', { z: 0.006, ...FLAT });
      }
      return node;
    };
    const piles = it.map(([name, value], j) => {
      const x = cx + (j - (n - 1) / 2) * gap,
        g = P.group(null, { z: 0.1 * j, cast: 1 });
      const many = Math.max(1, Math.round((v[j] / top) * layers)),
        extra = n === 2 && j === 1;
      const o = { x, name, value, j, g, many, tall: many * h };
      if (c.o.thing === 'bar') {
        o.tall = (v[j] / top) * high;
        const low = extra ? Math.min(o.tall, (v[0] / top) * high) : o.tall;
        o.bars = [[low, 0, main], ...(o.tall > low + 1e-6 ? [[o.tall - low, low, c.o.color2]] : [])].map(([tall, y, col]) => {
          const b = P.group(g, { x, y: ground + y });
          P.cut(b, S.box(-w / 2, 0, w / 2, tall), col);
          return { b, y, tall };
        });
      } else o.slabs = Array.from({ length: many }, (_, i) => slab(g, x, i, extra && i >= base));
      const wide = (gap - 0.12) * S.UNIT;
      const line = (y, s, colour, words, font = F.fat) =>
        el(c.front, `position:absolute;left:${540 + x * S.UNIT - wide / 2}px;top:${y}px;width:${wide}px;text-align:center;white-space:nowrap;font:400 ${s}px/1.1 ${font};color:${colour};text-shadow:${S.bright(colour) < 0.5 ? 'none' : '0 6px 26px rgba(0,0,0,.45)'}`, `<span>${esc(words)}</span>`); // prettier-ignore
      o.sum = line(0, 128, c.o.color, value, F.tall);
      o.tag = line(px(ground) + 24, 66, c.o.color, name);
      K.fit(o.sum.firstChild, wide);
      K.fit(o.tag.firstChild, wide);
      o.up = o.sum.offsetHeight + 8;
      return o;
    });
    // what is missing compared with the first pile
    const less = n === 2 && v[1] < v[0] ? piles[0].tall - piles[1].tall : 0;
    const hole =
      less > 0.08 &&
      el(c.front, abs(540 + (piles[1].x - w / 2) * S.UNIT, px(ground + piles[0].tall), w * S.UNIT, less * S.UNIT) + `box-sizing:border-box;border:9px dashed ${c.o.color2};border-radius:16px`); // prettier-ignore
    // its amount stands in the gap, or above it when the gap is low
    if (hole && less * S.UNIT < piles[1].up + 16) piles[1].lift = less;
    else if (hole) K.fit(piles[1].sum.firstChild, w * S.UNIT - 44);
    P.cut(null, rr(gap * n - (who ? 0.1 : 0.2), 0.14, 0.06, cx, ground - 0.09), c.o.color, { z: 0.05 });
    const watch = watcher(P, who, [3.05, -6.1], 0.86);
    const grown = start.map((s, j) => s + (c.o.thing === 'bar' ? 0.5 : 0.24 + piles[j].many * 0.034));
    const each = 0.034;
    return (t) => {
      camera(c, t, grown.slice(1));
      const k = knock(t);
      for (const o of piles) {
        const j = o.j;
        const seen = j ? (o.bars ? pr(t, start[j], grown[j], 'io') : clamp((t - start[j] - 0.12) / (o.many * each))) : 1;
        const hit = Math.max(0, knock(t, grown[j]));
        const up = o.lift && t >= grown[j] ? o.lift * pr(t, grown[j] - 0.05, grown[j] + 0.2) : 0;
        const y = px(ground + o.tall * seen + up) - o.up;
        const last = n === 2 ? j === 1 : v[j] === top;
        o.sum.style.color = last && t >= grown[j] ? c.o.hl : c.o.color;
        K.put(o.sum, { y: y - 30 * (j ? 0 : Math.max(0, k)), s: 1 + 0.2 * (j ? hit : 0.4 * k), o: t < (j ? grown[j] - 0.04 : 0) ? 0 : 1 }); // a half-counted amount would be a wrong one
      }
      if (hole) K.put(hole, { o: t < grown[1] ? 0 : 0.65 + 0.35 * Math.cos((t - grown[1]) * 7), s: 1 });
      P.draw(K.step(t, 24), (s) => {
        for (const o of piles) {
          const j = o.j;
          if (o.bars) {
            for (const { b, y, tall } of o.bars) {
              const now = j ? o.tall * pr(s, start[j], grown[j], 'io') : o.tall;
              b.set({ ky: Math.max(0.001, clamp((now - y) / tall)), hidden: now <= y });
            }
          } else
            o.slabs.forEach((node, i) => {
              const a = j ? start[j] + i * each : -9,
                q = pr(s, a, a + 0.24, 'in');
              const hop = j ? 0 : 0.35 * (i / o.many) * Math.max(0, Math.sin(Math.min(1, s / 0.36) * Math.PI));
              node.set({ y: ground + (i + 0.5) * h + 2.6 * (1 - q) + hop, hidden: s < a, alpha: clamp(q * 4) });
            });
          const sway = 1.1 * Math.sin(s * 2.7 + j) * 0.35;
          o.g.set({ r: 0, x: 0.03 * sway });
        }
        watch?.(s, grown.at(-1), [-0.8, 0.5]);
      });
    };
  },
);

def(
  'open-months',
  'how long it takes: more or fewer months',
  'Every month is a small calendar page, twelve in a row: extra months drop in one by one, or months that are saved fall off',
  { text: 'Two more *years*', from: '36 months', to: '60 months', at: '', color: '#ffffff', hl: '#ffd400', color2: '#ff5340' },
  (c) => {
    const a = months(c.o.from),
      b = months(c.o.to),
      all = Math.max(a, b),
      same = Math.min(a, b);
    if (a === b || all > 360) throw Error('open-months needs two different lengths of at most 360 months');
    const at = +(c.o.at || Math.min(1.2, c.D * 0.5));
    headline(c.front, c.o.text, { y: 225, h: 330, most: 200, color: c.o.color, hl: c.o.hl });
    const line = { h: 130, y: 600, most: 110, w: 430 };
    const one = headline(c.front, c.o.from, { ...line, x: 60, color: c.o.color, hl: c.o.hl }),
      two = headline(c.front, c.o.to, { ...line, x: 600, color: c.o.hl, hl: c.o.hl });
    const arrow = K.svg(c.front, 1080, 1920, `<path d="M512 665 H572 M551 641 L575 665 L551 689" fill="none" stroke="${c.o.color}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>`); // prettier-ignore
    const rows = Math.ceil(all / 12),
      step = Math.min(112, 790 / rows),
      gap = Math.min(10, step * 0.14),
      high = step - gap,
      wide = 960 / 12 - 10,
      y0 = 780 + (790 - rows * step) / 2;
    const pages = Array.from({ length: all }, (_, i) => {
      const x = 60 + (i % 12) * 80 + 5,
        y = y0 + Math.floor(i / 12) * step;
      const extra = b > a && i >= a,
        head = extra ? c.o.color2 : '#3f6fd8';
      const n = el(c.front, abs(x, y, wide, high) + `border-radius:${Math.min(12, high * 0.2)}px;background:linear-gradient(${head} 0 30%,#fffdf6 30%);box-shadow:0 5px 12px rgba(0,0,0,.28)`); // prettier-ignore
      if (high > 44) el(n, `position:absolute;left:0;right:0;top:${high * 0.36}px;text-align:center;font:700 ${high * 0.4}px/1.2 Poppins,Mukta;color:${extra ? c.o.color2 : '#56607a'}`, 'JFMAMJJASOND'[i % 12]); // prettier-ignore
      const hole = b < a && i >= b && el(c.front, abs(x, y, wide, high) + `box-sizing:border-box;border-radius:${Math.min(12, high * 0.2)}px;border:3px dashed ${c.o.color};opacity:.4`); // prettier-ignore
      if (hole) c.front.insertBefore(hole, n);
      return { n, hole, i, row: Math.floor(i / 12), col: i % 12 };
    });
    const change = all - same,
      each = Math.min(0.05, 0.75 / change),
      done = at + change * each + 0.2;
    return (t) => {
      camera(c, t, [at, done]);
      const k = knock(t);
      K.put(one.box, { s: 1 + 0.08 * k, o: t < at ? 1 : 0.7 });
      const q = pr(t, at, at + 0.15);
      K.put(two.box, { o: q, s: 1 + 0.1 * Math.max(0, knock(t, at + 0.1)) + 0.1 * Math.max(0, knock(t, done)) });
      arrow.style.opacity = q;
      for (const { n, i, row, col, hole } of pages) {
        // a wave runs through the pages from the first frame on, and comes back
        const w = t * 17 - 1 - (row * 0.8 + col),
          wave = Math.exp(-(((((w % 34) + 34) % 34) - 3) ** 2) / 5);
        if (i < same || b > a) {
          const from = i < same ? -9 : at + (i - same) * each,
            p = pr(t, from, from + 0.22, 'in');
          const land = i < same ? 0 : Math.max(0, knock(t, from + 0.22));
          K.put(n, { y: -260 * (1 - p) - 13 * wave, s: 1 + 0.1 * wave + 0.25 * land, o: t < from ? 0 : clamp(p * 5), r: 12 * (1 - p) });
        } else {
          const from = at + (all - 1 - i) * each,
            p = clamp((t - from) / 0.6);
          K.put(n, { y: -13 * wave * (1 - p) + 900 * p * p - 90 * p, x: 60 * p * Math.sin(i), r: 140 * p * Math.sin(i * 2.4), o: p < 1 ? 1 - p * p : 0 }); // prettier-ignore
          hole.style.visibility = t > from ? 'visible' : 'hidden';
        }
      }
    };
  },
);
