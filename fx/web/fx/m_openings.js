// Openings: the first scene of a reel. Most viewers decide within about two seconds, often with the sound off, so
// every effect here follows three rules: the whole message is on screen in the very first frame, something moves
// from the first frame on, and the picture changes again before three seconds are over.
import { def as add } from '../engine.js';
import * as K from '../kit.js';
import * as S from '../paper.js';
import { act, MOODS, person, WHO } from '../people.js';
import { prop } from '../props.js';

const { abs, clamp, el, esc, F, lerp, list, pr, svg } = K;
export const def = (id, cue, desc, opts, make) => add(id, { cat: 'opening', hold: true, cue, desc, opts }, make);
const dark = (c) => S.bright(c) < 0.5;
const shadow = (c) => (dark(c) ? 'none' : '0 10px 44px rgba(0,0,0,.5)');

/** A knock that is strongest in the first frame and gone after half a second. */
export const knock = (t, at = 0) => (t < at ? 0 : Math.exp(-(t - at) * 8) * Math.cos((t - at) * 17));
/** The background jumps back from a close-up and then keeps coming nearer. It never shrinks below the frame. */
export function camera(c, t, hits = []) {
  const hit = hits.reduce((a, at) => a + 0.09 * Math.max(0, knock(t, at)), 0);
  c.V.s *= 1.03 + 0.3 * Math.exp(-t * 6) + 0.014 * t + hit;
}

/** "BUY *THREE* now" -> [{w: 'BUY'}, {w: 'THREE', key: true}, {w: 'now'}] */
function marked(text) {
  let key = false;
  return String(text)
    .split(/\s+/)
    .filter(Boolean)
    .map((w) => {
      const starts = /^\*/.test(w),
        ends = /\*[^*\w]*$/.test(w);
      if (starts) key = true;
      const out = { w: w.replaceAll('*', ''), key };
      if (ends) key = false;
      return out;
    })
    .filter((x) => x.w);
}

/** Words set as large as they go in a box: tries 1 to 6 lines and keeps the arrangement with the biggest letters. */
export function headline(parent, text, { x = 60, y, w = 960, h, font = F.fat, color, hl, line = 1.02, most = 330 }) {
  const words = marked(text);
  const box = el(
    parent,
    abs(x, y, w, h) + 'display:flex;flex-direction:column;align-items:center;justify-content:center;',
  );
  const probe = el(parent, `position:absolute;visibility:hidden;white-space:pre;font:400 100px/1 ${font}`, '', 'span');
  const width = (s) => ((probe.textContent = s), probe.getBoundingClientRect().width);
  const wide = words.map((q) => width(q.w)),
    space = width('a a') - width('aa');
  let best = { size: 0 };
  for (let n = 1; n <= Math.min(6, words.length); n++) {
    // the narrowest measure that still gives n lines
    let lo = Math.max(...wide),
      hi = wide.reduce((a, b) => a + b + space, 0);
    const split = (m) => {
      const L = [[]];
      let run = 0;
      wide.forEach((v, i) => {
        if (run && run + space + v > m) {
          L.push([]);
          run = 0;
        }
        L.at(-1).push(i);
        run += (run ? space : 0) + v;
      });
      return L;
    };
    for (let i = 0; i < 22; i++) {
      const m = (lo + hi) / 2;
      if (split(m).length <= n) hi = m;
      else lo = m;
    }
    const size = Math.min(most, (w / hi) * 100, h / (n * line));
    if (size > best.size * 1.04) best = { size, lines: split(hi) };
  }
  probe.remove();
  const made = best.lines.map((L) => {
    const row = el(box, `white-space:nowrap;font:400 ${best.size}px/${line} ${font};letter-spacing:-.01em`);
    return L.map((i, k) => {
      const q = words[i];
      const n = el(
        row,
        `display:inline-block;position:relative;margin-right:${k < L.length - 1 ? (space / 100).toFixed(3) + 'em' : 0};color:${q.key ? hl : color};text-shadow:${shadow(q.key ? hl : color)}`,
        esc(q.w),
        'span',
      );
      n.key = q.key;
      return n;
    });
  });
  return { box, words: made.flat(), size: best.size };
}

/** One to three paper people, already on stage in the first frame. */
function people(c, layer, cast, feet = -7.9, size = 1) {
  const P = S.paper(layer),
    who = list(cast)
      .slice(0, 3)
      .map((x) => x.split('::').map((q) => q.trim())),
    n = who.length,
    k = [1.12, 1, 0.8][n - 1] * size,
    gap = n === 2 ? 4.3 : 2.9;
  const all = who.map(([name, pose = 'stand', mood = 'smile'], i) => {
    if (!WHO[name])
      throw Error(`no paper person called "${name}"; there are: ${Object.keys(WHO).join(', ')}`);
    return { me: person(P, null, name), pose, mood, i, x: (i - (n - 1) / 2) * gap };
  });
  return (t) =>
    P.draw(K.step(t, 12), (s) => {
      for (const { me, pose, mood, i, x } of all) {
        const hop = 0.5 * Math.max(0, Math.sin(Math.min(1, s / 0.34) * Math.PI)) * (i % 2 ? 0.6 : 1);
        me.g.set({ x, y: feet + hop, k: k / (1 + 0.42 * ((me.look.head || 1) - 1)), z: 0.1 * i, r: 5 * knock(s) * (i % 2 ? 1 : -1) });
        const look = n > 1 ? [i < (n - 1) / 2 ? 0.8 : i > (n - 1) / 2 ? -0.8 : 0, 0.1] : [0, 0.2];
        act(me, s, { pose, mood, look, talking: pose === 'talk', seed: i });
      }
    });
}

/** One big thing cut from paper that drops, lands and keeps hopping. */
function thing(c, layer, name, y = -3.6) {
  const P = S.paper(layer),
    g = prop(P, null, name, { x: 0, y, k: 2.1, z: 0.1 });
  return (t) =>
    P.draw(K.step(t, 12), (s) => {
      const beat = Math.max(0, Math.sin((s * Math.PI) / 0.62)) * (s < 0.62 ? 1.1 : 0.35);
      g.live?.(s);
      g.set({ x: 0, y: y + beat, k: 2.1 * (1 + 0.08 * knock(s)), r: 7 * Math.sin(s * 5) * Math.exp(-s * 0.8) });
    });
}

def(
  'open-headline',
  'first words of a reel',
  'The whole hook in huge letters from the very first frame; the key words get a marker stroke, people or a thing stand under it',
  { text: 'Your phone knows *too much*', color: '#ffffff', hl: '#ffd400', cast: '', item: '', font: 'fat' },
  (c) => {
    const below = c.o.cast || c.o.item;
    const stage = below ? el(c.front, 'position:absolute;inset:0') : null;
    const live = c.o.cast ? people(c, stage, c.o.cast) : c.o.item ? thing(c, stage, c.o.item) : null;
    const h = headline(c.front, c.o.text, {
      y: below ? 246 : 330,
      h: below ? 660 : 1080,
      color: c.o.color,
      hl: c.o.hl,
      font: F[c.o.font],
    });
    const keys = h.words.filter((n) => n.key);
    const lines = keys.map((n) => {
      const w = n.offsetWidth,
        q = h.size;
      n.style.zIndex = 1;
      const s = svg(
        n,
        w,
        q,
        `<path d="M${-q * 0.03} ${q * 0.98} Q${w * 0.5} ${q * 0.86} ${w + q * 0.03} ${q * 0.95}" fill="none" stroke="${c.o.hl}" stroke-width="${q * 0.075}" stroke-linecap="round"/>`,
      );
      return s.firstChild;
    });
    return (t) => {
      camera(c, t, [1.15, 2.1]);
      live?.(t);
      const k = knock(t);
      K.put(h.box, { s: 1 + 0.05 * k + 0.012 * t, r: -2.4 * k, y: -6 * Math.sin(t * 2.4) });
      keys.forEach((n, i) => {
        const beat = knock(t, 1.15 + i * 0.09) + 0.8 * knock(t, 2.1 + i * 0.09);
        K.put(n, { s: 1 + 0.13 * beat, r: 3 * beat });
        K.draw(lines[i], pr(t, 0.3 + i * 0.14, 0.62 + i * 0.14));
      });
    };
  },
);

def(
  'open-number',
  'a surprising number',
  'One enormous number from the first frame, cracks shoot out behind it, the line that explains it above and below',
  { text: '42%', lead: 'You throw away', label: 'of your food', color: '#ffffff', hl: '#ffd400' },
  (c) => {
    const rays = svg(
      c.front,
      1080,
      1920,
      Array.from({ length: 18 }, (_, i) => {
        const a = (i / 18) * Math.PI * 2 + c.r() * 0.2,
          r0 = 470,
          r1 = 800 + c.r() * 380;
        return `<path d="M${540 + r0 * Math.cos(a)} ${900 + r0 * Math.sin(a)} L${540 + r1 * Math.cos(a)} ${900 + r1 * Math.sin(a)}" stroke="${c.o.hl}" stroke-width="${10 + c.r() * 14}" stroke-linecap="round" opacity=".85"/>`;
      }).join(''),
    );
    const top = c.o.lead && headline(c.front, c.o.lead, { y: 270, h: 250, most: 150, color: c.o.color, hl: c.o.hl });
    const n = headline(c.front, `*${c.o.text.replaceAll('*', '').replace(/\s+/g, '\u00a0')}*`, {
      x: 50,
      w: 980,
      y: 560,
      h: 640,
      most: 560,
      font: F.tall,
      color: c.o.color,
      hl: c.o.hl,
    });
    const low = c.o.label && headline(c.front, c.o.label, { y: 1230, h: 300, most: 150, color: c.o.color, hl: c.o.hl });
    const paths = [...rays.querySelectorAll('path')];
    return (t) => {
      camera(c, t, [1.2, 2.2]);
      const k = knock(t) + 0.7 * knock(t, 1.2) + 0.6 * knock(t, 2.2);
      K.put(n.box, { s: 1 + 0.07 * Math.min(1, k) + 0.012 * t, r: -3 * k });
      if (top) K.put(top.box, { y: -26 * k });
      if (low) K.put(low.box, { y: 26 * k });
      const at = t < 1.2 ? 0 : t < 2.2 ? 1.2 : 2.2;
      paths.forEach((p, i) => {
        const q = clamp((t - at + 0.13 - (i % 3) * 0.03) / 0.7);
        const L = (p._L ||= p.getTotalLength());
        p.style.strokeDasharray = `${L * 0.55} ${L * 3}`;
        p.style.strokeDashoffset = lerp(L * 0.5, -L * 1.02, K.E.out(q));
        p.style.visibility = q >= 1 ? 'hidden' : 'visible';
      });
    };
  },
);

def(
  'open-strike',
  'a common belief that is wrong',
  'What everybody says stands there in full, then a brush crosses it out and the truth slams over it',
  { text: 'Drink 8 glasses a day', label: 'Not true.', color: '#ffffff', hl: '#ff3d2e', at: '0.6' },
  (c) => {
    const h = headline(c.front, c.o.text, { y: 250, h: 960, color: c.o.color, hl: c.o.color });
    const s = svg(
      c.front,
      1080,
      1920,
      `<path d="M70 960 C300 700 700 860 1010 560" fill="none" stroke="${c.o.hl}" stroke-width="64" stroke-linecap="round"/><path d="M90 600 C380 760 720 780 1000 1010" fill="none" stroke="${c.o.hl}" stroke-width="64" stroke-linecap="round"/>`,
    );
    const [a, b] = s.querySelectorAll('path');
    const tag = el(
      c.front,
      `position:absolute;left:540px;top:1330px;white-space:nowrap;padding:.16em .42em .2em;border-radius:.16em;background:${c.o.hl};color:${S.bright(c.o.hl) > 0.55 ? '#14121c' : '#fff'};font:400 170px/1.05 ${F.fat};box-shadow:0 26px 70px rgba(0,0,0,.4)`,
      esc(c.o.label),
    );
    K.fit(tag, 860);
    const cross = +c.o.at,
      lands = cross + 0.33;
    const half = tag.offsetWidth / 2,
      high = tag.offsetHeight / 2;
    return (t) => {
      const nod = lands > 1.6 ? knock(t, 1) : 0; // a little life while the answer is still to come
      camera(c, t, [lands + 0.17, lands > 1.6 ? 1 : lands + 1.2]);
      const k = knock(t) + 0.6 * nod;
      K.put(h.box, { s: 1 + 0.05 * k + 0.012 * Math.min(t, cross), r: -2 * k, o: 1 - 0.45 * pr(t, lands, lands + 0.25) });
      K.draw(a, pr(t, cross, cross + 0.2, 'io'));
      K.draw(b, pr(t, cross + 0.16, cross + 0.36, 'io'));
      const p = pr(t, lands, lands + 0.17, 'in'),
        w = knock(t, lands + 0.17) + 0.6 * knock(t, lands + 1.2);
      K.put(tag, { x: -half, y: -high, s: lerp(2.6, 1, p) + 0.09 * w, r: -5 + 4 * w, o: t < lands ? 0 : clamp(p * 3) });
    };
  },
);

def(
  'open-versus',
  'two people disagree',
  'The screen is split between two short claims that push each other back and forth; the chosen one takes over',
  { left: 'Buy it::pay once', right: 'Rent it::pay forever', color: '#ff3d2e', color2: '#241a52', pick: '1' },
  (c) => {
    const half = (text, colour, first) => {
      const [big, small = ''] = String(text).split('::'),
        ink = S.bright(colour) > 0.55 ? '#14121c' : '#ffffff';
      const p = el(c.front, `position:absolute;inset:0;background:${colour}`);
      const g = el(p, 'position:absolute;inset:0');
      const h = headline(g, big.trim(), { y: first ? 215 : 1040, h: 470, most: 300, line: 0.98, color: ink, hl: ink });
      const low =
        small.trim() &&
        headline(g, small.trim(), { y: first ? 690 : 1490, h: 120, most: 92, color: ink, hl: ink, font: 'Poppins,Mukta' });
      if (low) low.box.style.opacity = 0.86;
      return { p, g, h };
    };
    const lower = half(c.o.right, c.o.color2, false),
      upper = half(c.o.left, c.o.color, true);
    const edge = svg(c.front, 1080, 1920, `<path fill="none" stroke="#fff" stroke-width="16"/>`).firstChild;
    const wins = +c.o.pick === 2 ? -1 : 1;
    return (t) => {
      const push =
        80 * Math.exp(-t * 6) * Math.cos(t * 15) +
        55 * Math.sin(t * 5.2) * Math.exp(-t * 0.7) +
        lerp(0, wins * 120, pr(t, 1.5, 1.72, 'back'));
      const a = 960 + push + 90,
        b = 960 + push - 90;
      upper.p.style.clipPath = `polygon(0 0,1080px 0,1080px ${b}px,0 ${a}px)`;
      edge.setAttribute('d', `M-20 ${a + 3} L1100 ${b - 3}`);
      const w = knock(t, 1.6);
      K.put(upper.g, { y: push * 0.35, s: 1 + (wins > 0 ? 0.07 * pr(t, 1.5, 1.72) + 0.06 * w : 0) });
      K.put(lower.g, { y: push * 0.35, s: 1 + (wins < 0 ? 0.07 * pr(t, 1.5, 1.72) + 0.06 * w : 0) });
      upper.p.style.filter = wins > 0 ? 'none' : `brightness(${1 - 0.45 * pr(t, 1.5, 1.8)})`;
      lower.p.style.filter = wins < 0 ? 'none' : `brightness(${1 - 0.45 * pr(t, 1.5, 1.8)})`;
    };
  },
);

def(
  'open-chat',
  'a message that starts a story',
  'A chat between two people is already open; the next message is being typed and lands while you look',
  {
    items: 'them::Are you up?|me::Yes, why?|them::I sold the car.',
    name: 'Rahul',
    color: '#1f8a5b',
    color2: '#ffffff',
    paper: '#efe7db',
    times: '',
  },
  (c) => {
    const all = list(c.o.items).slice(0, 18).map((x) => {
      const [who, ...rest] = x.split('::');
      const text = rest.join('::').trim();
      return rest.length ? { me: who.trim() === 'me', note: who.trim() === 'note', text } : { me: false, text: who.trim() };
    }); // prettier-ignore
    const told = list(c.o.times).map(Number); // when each message is said
    // these are there from the first frame
    const first = Math.max(0, all.findIndex((m) => !m.note)); // a time above it belongs to it
    const ready = first + (told.length ? 1 : Math.max(1, Math.min(2, all.length - first - 1)));
    const ink = (bg) => (S.bright(bg) > 0.55 ? '#17161c' : '#ffffff');
    const card = el(
      c.front,
      abs(50, 210, 980, 1330) +
        `background:${c.o.paper};border-radius:64px;overflow:hidden;box-shadow:0 50px 130px rgba(0,0,0,.45);transform-origin:50% 60%`,
    );
    el(
      card,
      `position:absolute;left:0;right:0;top:0;height:170px;background:${c.o.color};color:${ink(c.o.color)};display:flex;align-items:center;gap:30px;padding:0 46px;font:700 58px Poppins,Mukta;z-index:3`,
      `<i style="width:104px;height:104px;border-radius:50%;background:rgba(255,255,255,.28);display:grid;place-items:center;font:700 56px Poppins,Mukta;font-style:normal">${esc(K.chars(c.o.name)[0] || '')}</i><span>${esc(c.o.name)}</span>`,
    );
    const lane = el(card, 'position:absolute;left:0;right:0;top:170px;bottom:0');
    const gap = 30,
      longest = Math.max(...all.map((m) => m.text.length)),
      size = all.length > 4 || longest > 40 ? 74 : 92;
    const talk = all.map((m) => {
      const bg = m.me ? c.o.color : c.o.color2;
      if (m.note) {
        // a time or "missed call" in the middle, as chat apps show it
        const b = el(lane, 'position:absolute;left:0;right:0;top:0;text-align:center;transform-origin:50% 100%', `<span style="display:inline-block;padding:14px 34px;border-radius:30px;background:rgba(0,0,0,.09);color:${ink(c.o.paper)};font:600 48px/1.2 Poppins,Mukta">${esc(m.text)}</span>`); // prettier-ignore
        b.tall = b.offsetHeight;
        return b;
      }
      const b = el(
        lane,
        `position:absolute;${m.me ? 'right' : 'left'}:40px;top:0;max-width:800px;padding:30px 44px 34px;border-radius:52px;border-bottom-${m.me ? 'right' : 'left'}-radius:12px;background:${bg};color:${ink(bg)};font:600 ${size}px/1.16 Poppins,Mukta;box-shadow:0 6px 16px rgba(0,0,0,.12);transform-origin:${m.me ? '100%' : '0%'} 100%`,
        esc(m.text),
      );
      b.tall = b.offsetHeight;
      return b;
    });
    const typing = el(
      lane,
      `position:absolute;top:0;padding:38px 46px;border-radius:52px;display:flex;gap:18px;box-shadow:0 6px 16px rgba(0,0,0,.12)`,
      '<i></i><i></i><i></i>',
    );
    const dots = [...typing.children];
    // the paper is as high as the talk will be
    const tall = clamp(talk.reduce((a, b) => a + b.tall + gap, 0) + 170 + 110, 760, 1330);
    card.style.height = tall + 'px';
    card.style.top = 210 + (1330 - tall) * 0.4 + 'px';
    const room = tall - 170 - 50,
      wait = 0.75; // seconds between two messages
    const lands = (i) => (i < ready ? 0 : (told[i] ?? 0.7 + (i - ready) * wait));
    const grown = (i, t) => (i < ready ? 1 : pr(t, lands(i) - 0.02, lands(i) + 0.16));
    return (t) => {
      camera(c, t, talk.map((_, i) => lands(i)).slice(ready));
      const next = talk.findIndex((_, i) => lands(i) > t);
      let used = 0;
      talk.forEach((b, i) => (used += (b.tall + gap) * grown(i, t)));
      const more = next < 0 || all[next].note || t <= lands(next) - 1.6 ? 0 : 150;
      let y = Math.min(44, room - used - more);
      talk.forEach((b, i) => {
        const p = i < ready ? 1 : pr(t, lands(i), lands(i) + 0.2, 'back');
        const pop = 0.05 * knock(t, lands(i));
        K.put(b, { y, s: (i < ready ? 1 : lerp(0.5, 1, p)) + pop, o: t < lands(i) ? 0 : 1 });
        y += (b.tall + gap) * grown(i, t);
      });
      const types = next >= 0 && !all[next].note && t > lands(next) - 1.6; // nobody types for ten seconds
      typing.style.visibility = types ? 'visible' : 'hidden';
      if (types) {
        const me = all[next].me,
          bg = me ? c.o.color : c.o.color2;
        typing.style.background = bg;
        typing.style.left = me ? 'auto' : '40px';
        typing.style.right = me ? '40px' : 'auto';
        K.put(typing, { y });
        dots.forEach((d, i) => {
          d.style.cssText = `width:26px;height:26px;border-radius:50%;background:${ink(bg)};opacity:${0.35 + 0.65 * Math.max(0, Math.sin(t * 11 - i * 0.9))};transform:translateY(${-14 * Math.max(0, Math.sin(t * 11 - i * 0.9))}px)`;
        });
      }
      const k = knock(t);
      K.put(card, { s: 1 + 0.045 * k + 0.008 * t, r: -2 * k });
    };
  },
);

def(
  'open-talk',
  'two people disagree, ask, answer',
  'Two paper people close up; a bubble shows what one of them says, the mouth moves with it, the other one reacts, then answers',
  {
    items: 'man::It costs nothing!::cheer::happy|friend::Wait. One question.::stop::calm',
    cast: '',
    times: '',
    color: '#ffffff',
    hl: '#e8341f',
    size: '1',
  },
  (c) => {
    const said = list(c.o.items).slice(0, 8).map((x) => {
      const [who, text = '', pose = 'talk', mood = 'smile', other = ''] = x.split('::').map((q) => q.trim());
      return { who, text, pose, mood, other };
    }); // prettier-ignore
    const names = [...new Set([...list(c.o.cast).map((x) => x.trim()), ...said.map((q) => q.who)])].slice(0, 2);
    for (const name of [...names, ...said.map((q) => q.who)]) {
      if (!WHO[name]) throw Error(`no paper person called "${name}"; there are: ${Object.keys(WHO).join(', ')}`);
      if (!names.includes(name)) throw Error('open-talk has room for two people; give the third a scene of their own');
    }
    // when each line starts: told by the voice, or shared out by its length
    const told = list(c.o.times).map(Number);
    const long = said.map((q) => 0.7 + 0.3 * q.text.split(/\s+/).length),
      all = long.reduce((a, b) => a + b, 0),
      pace = Math.min(1.15, (c.D - 0.2) / all);
    const starts = said.map((_, i) => (i ? (told[i] ?? long.slice(0, i).reduce((a, b) => a + b, 0) * pace) : 0));
    const now = (t) => starts.reduce((a, at, i) => (t >= at ? i : a), 0);
    const P = S.paper(el(c.front, 'position:absolute;inset:0')),
      n = names.length,
      k = (n === 1 ? 1.6 : 1.36) * +c.o.size;
    const crew = names.map((name, i) => ({ name, i, me: person(P, null, name), x: n === 1 ? 0 : i ? 2.5 : -2.5 }));
    const ink = dark(c.o.color) ? '#ffffff' : '#17161c';
    const bubbles = said.map((q) => {
      const right = names.indexOf(q.who) === 1,
        only = n === 1;
      const box = el(c.front, abs(60, 210, 960, 560) + 'display:flex;flex-direction:column;justify-content:flex-end;align-items:' + (only ? 'center' : right ? 'flex-end' : 'flex-start')); // prettier-ignore
      const letters = q.text.replaceAll('*', '').length,
        size = letters < 14 ? 150 : letters < 26 ? 122 : letters < 44 ? 98 : 80;
      const b = el(
        box,
        `position:relative;max-width:900px;padding:44px 56px 50px;border-radius:64px;background:${c.o.color};color:${ink};font:400 ${size}px/1.08 ${F.fat};text-align:center;text-wrap:balance;box-shadow:0 26px 60px rgba(0,0,0,.32);transform-origin:${only ? 50 : right ? 78 : 22}% 112%`,
        marked(q.text).map((w) => `<span${w.key ? ` style="color:${c.o.hl}"` : ''}>${esc(w.w)}</span>`).join(' '),
      );
      const hold = el(b, `position:absolute;width:120px;height:84px;bottom:-78px;${only ? 'left:44%' : right ? 'right:150px' : 'left:150px'}`); // prettier-ignore
      svg(hold, 120, 84, `<path d="M8 0 H104 Q${right ? '70 40 96 82 Q30 60 8 0' : '92 60 24 82 Q50 40 8 0'}Z" fill="${c.o.color}"/>`); // prettier-ignore
      return box;
    });
    const saying = (t, i) =>
      c.words.length && told.length
        ? c.words.some((w) => t >= w.s - 0.03 && t < w.e + 0.02)
        : t < starts[i] + 0.25 + 0.052 * said[i].text.length;
    // how somebody listens when nothing else is asked for
    const REACT = { happy: 'smile', angry: 'worried', shock: 'shock', worried: 'worried', calm: 'calm', smile: 'smile' };
    return (t) => {
      camera(c, t, starts.slice(1));
      const i = now(t),
        q = said[i];
      bubbles.forEach((b, j) => {
        b.style.visibility = j === i ? 'visible' : 'hidden';
        const hit = knock(t, starts[j]);
        K.put(b.firstChild, { s: 1 + 0.1 * hit + 0.006 * (t - starts[j]), r: (names.indexOf(said[j].who) ? 1 : -1) * (1.2 + 2 * hit) }); // prettier-ignore
      });
      P.draw(K.step(t, 12), (s) => {
        for (const { name, me, x, i: place } of crew) {
          const speaks = name === q.who,
            since = s - starts[i],
            jump = 0.34 * Math.max(0, Math.sin(Math.min(1, since / 0.3) * Math.PI));
          const close = pr(since, 0, 0.3); // the one who speaks comes nearer
          me.g.set({
            x: x * (speaks ? 0.94 : 1.04),
            y: -10.8 * +c.o.size + (speaks ? jump : 0.2 * jump) - 0.5 * (speaks ? close : 0),
            k: k * (speaks ? 1 + 0.07 * close : 1),
            z: speaks ? 0.6 : 0,
            r: (place ? -1 : 1) * (speaks ? 2 : -2.5 * Math.exp(-since * 5) - 1),
          });
          const away = n > 1 ? (place ? -0.8 : 0.8) : 0;
          // the listener keeps the pose of a stop or a think, else stands and watches
          const rest = q.other ? (MOODS[q.other] ? ['stand', q.other] : [q.other, REACT[q.mood]]) : ['stand', REACT[q.mood] || 'calm']; // prettier-ignore
          act(me, s, {
            pose: speaks ? q.pose : rest[0],
            mood: speaks ? q.mood : rest[1],
            look: speaks ? [away * 0.5, 0] : [away, 0.1],
            talking: speaks && saying(s, i),
            seed: place,
          });
        }
      });
    };
  },
);

def(
  'open-call',
  'the phone rings: who is it?',
  'A phone fills the frame and rings: it shakes, rings spread around the caller, and a thumb can take or refuse the call',
  { name: 'Unknown number', time: '9:14 PM', note: 'Incoming call', pick: '', at: '', label: '', color: '#182238', hl: '#35c26b' },
  (c) => {
    const phone = el(c.front, abs(130, 190, 820, 1400) + `background:#08090d;border-radius:120px;padding:22px;box-shadow:0 60px 140px rgba(0,0,0,.6),inset 0 0 0 4px #3a3e4a;transform-origin:50% 60%`); // prettier-ignore
    const glass = el(phone, `position:absolute;inset:22px;border-radius:100px;overflow:hidden;color:#fff;text-align:center;background:linear-gradient(170deg,${S.shade(c.o.color, 1.25)},${c.o.color} 45%,${S.shade(c.o.color, 0.5)})`); // prettier-ignore
    el(glass, 'position:absolute;left:50%;top:24px;width:210px;height:52px;margin-left:-105px;border-radius:30px;background:#08090d');
    el(glass, 'position:absolute;left:0;right:0;top:112px;font:700 104px/1 Poppins,Mukta', esc(c.o.time));
    const note = el(glass, 'position:absolute;left:0;right:0;top:246px;font:500 50px/1 Poppins,Mukta;opacity:.85', esc(c.o.note)); // prettier-ignore
    const rings = [0, 1, 2].map(() => el(glass, 'position:absolute;left:50%;top:520px;width:270px;height:270px;margin:-135px 0 0 -135px;border-radius:50%;border:8px solid #fff')); // prettier-ignore
    const face = el(glass, `position:absolute;left:50%;top:520px;width:270px;height:270px;margin:-135px 0 0 -135px;border-radius:50%;background:${S.shade(c.o.color, 1.55)};display:grid;place-items:center`); // prettier-ignore
    face.innerHTML = '<svg viewBox="0 0 24 24" width="190" height="190"><circle cx="12" cy="8.6" r="4.4" fill="#fff"/><path d="M3.6 22c.6-5 4-7.600 8.400-7.600s7.800 2.600 8.400 7.600z" fill="#fff"/></svg>'; // prettier-ignore
    const long = c.o.name.length;
    el(glass, `position:absolute;left:36px;right:36px;top:730px;font:800 ${long > 22 ? 62 : long > 14 ? 78 : 96}px/1.08 Poppins,Mukta;text-wrap:balance`, esc(c.o.name)); // prettier-ignore
    const button = (side, colour, turn) => {
      const b = el(glass, `position:absolute;${side}:92px;bottom:96px;width:180px;height:180px;border-radius:50%;background:${colour};display:grid;place-items:center;box-shadow:0 16px 40px rgba(0,0,0,.4)`); // prettier-ignore
      b.innerHTML = `<svg viewBox="0 0 24 24" width="104" height="104" style="transform:rotate(${turn}deg)"><path d="M6.600 10.800c1.400 2.800 3.800 5.100 6.600 6.600l2.200-2.200c.3-.3.7-.4 1-.2 1.100.4 2.300.6 3.600.6.600 0 1 .4 1 1V20c0 .6-.4 1-1 1C10.600 21 3 13.400 3 4c0-.6.4-1 1-1h3.500c.6 0 1 .4 1 1 0 1.300.2 2.500.6 3.600.1.3 0 .7-.2 1z" fill="#fff"/></svg>`; // prettier-ignore
      return b;
    };
    const no = button('left', '#e5372c', 135),
      yes = button('right', c.o.hl, 0);
    const pressed = { yes, no }[c.o.pick],
      at = pressed ? +(c.o.at || Math.max(1.2, c.D * 0.6)) : 1e9;
    const label = c.o.label && el(glass, `position:absolute;left:50px;right:50px;bottom:120px;font:800 76px/1.1 Poppins,Mukta;text-wrap:balance`, esc(c.o.label)); // prettier-ignore
    return (t) => {
      const rung = t % 2 < 1.25 && t < at; // rings, rests, rings again
      camera(c, t, [0, 2, 4, 6, 8].filter((x) => x && x < at));
      const shake = rung ? Math.sin(t * 74) : 0,
        k = knock(t) + 0.5 * knock(t % 2) * (t > 1.9 && t < at ? 1 : 0);
      K.put(phone, { x: 11 * shake, r: -1.5 + 1.5 * Math.sin(t * 61) * (rung ? 1 : 0), s: 1 + 0.05 * k + 0.008 * t });
      rings.forEach((r, i) => {
        const q = ((t * 0.9 + i / 3) % 1 + 1) % 1;
        K.put(r, { s: 1 + 1.5 * q, o: t < at ? 0.55 * (1 - q) : 0 });
      });
      const hop = rung ? 0.12 * Math.abs(Math.sin(t * 9)) : 0;
      const press = pr(t, at - 0.16, at) * (1 - pr(t, at, at + 0.12));
      K.put(yes, { s: 1 + hop - (pressed === yes ? 0.25 * press : 0), y: -120 * hop });
      K.put(no, { s: 1 - (pressed === no ? 0.25 * press : 0) });
      const over = pr(t, at + 0.05, at + 0.22);
      if (label) {
        yes.style.opacity = no.style.opacity = 1 - over;
        K.put(label, { o: over, s: 1 + 0.16 * knock(t, at + 0.1) });
      }
      note.style.opacity = t < at ? 0.55 + 0.4 * Math.abs(Math.sin(t * 3)) : 0.3;
    };
  },
);

// ---------- the sender ----------
/** The logo picture, or the name in letters when there is none. */
function sign(c, parent, name, w, h, ink) {
  if (c.own) return el(parent, `width:${w}px;height:${h}px;background:url(${c.img(0)}) center/contain no-repeat`);
  const n = el(
    parent,
    `width:${w}px;height:${h}px;display:flex;align-items:center;justify-content:center;white-space:nowrap;font:800 ${h * 0.8}px/1 Poppins,Mukta;color:${ink}`,
    `<span>${esc(name)}</span>`,
  );
  K.fit(n.firstChild, w, h);
  return n;
}
add(
  'brand-tag',
  {
    cat: 'brand',
    hold: true,
    cue: 'who made this',
    desc: 'Your logo or name on a small white tag at the top, there from the first frame when it opens the reel',
    opts: { name: 'Your name', color: '#17161c', y: '0.086' },
  },
  (c) => {
    const w = 400,
      h = 92;
    const tag = el(
      c.front,
      abs(540 - w / 2, 1920 * +c.o.y - h / 2, w, h) +
        'background:#fff;border-radius:22px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 30px rgba(0,0,0,.28)',
    );
    c.front.style.zIndex = 40;
    sign(c, tag, c.o.name, w - 56, h - 32, c.o.color);
    return (t) => {
      const p = pr(t, 0, 0.3, 'back'),
        out = pr(t, c.D - 0.2, c.D, 'in');
      K.put(tag, { y: -190 * (1 - p) - 230 * out, r: 1.2 * Math.sin(t * 2.3) });
    };
  },
);
add(
  'brand-card',
  {
    cat: 'brand',
    hold: true,
    cue: 'last seconds of a reel',
    desc: 'End card: logo or name, one line, a button with your web address that gets tapped, and the small print',
    opts: {
      name: 'Your name',
      title: 'Want the full list?',
      cta: 'yourname.com',
      note: 'Small print goes here.',
      color: '#17324d',
      button: '#f5b72e',
    },
  },
  (c) => {
    const ink = (q) => (S.bright(q) > 0.55 ? '#17161c' : '#ffffff');
    const back = el(
      c.front,
      `position:absolute;inset:0;background:radial-gradient(1100px 1200px at 50% 42%,${S.shade(c.o.color, 1.5)},${c.o.color} 75%)`,
    );
    const card = el(
      back,
      abs(90, 480, 900) +
        'background:#fff;border-radius:56px;padding:76px 60px 60px;display:flex;flex-direction:column;align-items:center;gap:48px;box-shadow:0 60px 140px rgba(0,0,0,.4)',
    );
    sign(c, card, c.o.name, 640, 170, c.o.color);
    if (c.o.title)
      el(
        card,
        `text-align:center;font:700 64px/1.15 Poppins,Mukta;color:#17161c;text-wrap:balance`,
        esc(c.o.title),
      );
    const button = el(
      card,
      `width:780px;height:150px;border-radius:75px;background:${c.o.button};color:${ink(c.o.button)};display:flex;align-items:center;justify-content:center;white-space:nowrap;font:800 74px/1 Poppins,Mukta;box-shadow:0 16px 36px rgba(0,0,0,.22)`,
      `<span>${esc(c.o.cta)}</span>`,
    );
    K.fit(button.firstChild, 690);
    if (c.o.note)
      el(card, `text-align:center;font:500 36px/1.35 Poppins,Mukta;color:#4b4a55;text-wrap:balance`, esc(c.o.note));
    card.style.top = Math.max(200, 860 - card.offsetHeight / 2) + 'px';
    const hand = K.cursor(back, 130, 'hand'),
      hx = 800,
      hy = card.offsetTop + button.offsetTop + 96;
    return (t) => {
      const p = pr(t, 0, 0.26, 'back'),
        tap = 0.95,
        down = pr(t, tap - 0.1, tap) - pr(t, tap, tap + 0.14);
      K.put(card, { s: lerp(0.86, 1, p) + 0.006 * t });
      K.put(button, { s: lerp(0.7, 1, pr(t, 0.12, 0.4, 'back')) * (1 - 0.06 * down) + 0.03 * Math.max(0, knock(t, tap)) });
      const q = pr(t, 0.4, tap - 0.1, 'io');
      K.put(hand, { x: lerp(1000, hx, q), y: lerp(1700, hy, q) + 10 * down, s: 1 - 0.1 * down, o: pr(t, 0.35, 0.5) });
    };
  },
);
