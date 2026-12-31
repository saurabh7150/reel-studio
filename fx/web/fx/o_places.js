// One place, one take: the camera travels from one spot to the next while people walk along. Nothing is cut, so the
// viewer always knows where they are, and every new thought still brings a new picture.
import * as K from '../kit.js';
import * as S from '../paper.js';
import { act, MOODS, person, POSES, WHO } from '../people.js';
import { prop, PROPS } from '../props.js';
import { def, headline, knock } from './m_openings.js';

const { E, el, F, lerp, list, pr } = K;
const { box, rr, shade, U } = S;
const APART = 11; // from one spot to the next; the frame is 9 wide
const FLOOR = -7.3; // where people stand

/** Pieces of scenery that scroll at their own pace: 1 stands on the ground, 0.3 is far away, 1.4 passes close by. */
function scenery(P, far) {
  const all = [];
  const add = (depth, x, make) => {
    const g = P.group(null, { still: true });
    const live = make(g);
    all.push({ g, depth, x, live });
  };
  return {
    add,
    /** The same kind of thing again and again: make(group, i) returns how much room it needs. */
    row(depth, make, start = -6.5) {
      const end = depth * far + 7;
      for (let x = start, i = 0; x < end && i < 400; i++) {
        let room = 1;
        add(depth, x, (g) => ((room = make(g, i)), null));
        x += room;
      }
    },
    draw(at, t) {
      for (const { g, depth, x, live } of all) {
        const seen = x - depth * at;
        const hidden = seen < -9.5 || seen > 8;
        g.set({ x: at + seen, hidden });
        if (!hidden) live?.(t);
      }
    },
  };
}
const sky = (P, c) => P.cut(null, box(-7, -11, 7, 11), c, { z: -2, wobble: 0, thick: 0, still: true });
const ground = (P, y, c, z) => P.cut(null, box(-7, -12, 7, y), c, { z, wobble: 0.004, still: true });

/** A house front with windows; its left edge is at 0. */
function front(P, g, r, y, z, colours, k, lit) {
  const w = (1.7 + r() * 1.3) * k,
    h = (3 + r() * 3.2) * k,
    c = colours[Math.floor(r() * colours.length)];
  P.cut(g, box(0, y - 2, w, y + h), c, { z, still: true });
  const cols = Math.max(2, Math.round(w / (0.7 * k))),
    win = [];
  for (let i = 0; i < cols; i++)
    for (let j = 0; j < Math.floor(h / (0.9 * k)); j++)
      if (r() > 0.25) win.push(rr(0.32 * k, 0.44 * k, 0.03, (w * (i + 0.5)) / cols, y + h - (0.6 + j * 0.9) * k));
  if (win.length) P.cut(g, U(...win), lit || shade(c, 1.4), { z: z + 0.03, thick: 0, still: true, wobble: 0.003 });
  if (r() > 0.5) P.cut(g, box(-0.1, y + h - 0.05, w + 0.1, y + h + 0.2), shade(c, 0.75), { z: z + 0.05, still: true });
  return w + 0.08 + r() * 0.25;
}
const post = (P, g, dark, glow) => {
  P.cut(g, box(-0.16, -12, 0.16, 5), dark, { z: 1.8 });
  P.cut(g, rr(1.5, 0.3, 0.1, 0, 5), dark, { z: 1.82 });
  P.cut(g, S.el(0.42, 0.34, 0, 4.7), glow, { z: 1.81 });
};

const AIR = '#4E9FCB'; // white words must be easy to read on it, so the clouds are only a little lighter
const cloud = (P, g, i, k) => prop(P, g, 'cloud', { x: 0, y: 6.7 - (i % 3) * 1.7, k, z: -1.9, colour: shade(AIR, 1.13) });

const PLACES = {
  street(P, s, spots, r, night) {
    const air = night ? '#2B2350' : AIR;
    const back = [sky(P, air)];
    if (night) {
      s.add(0.03, 3.1, (g) => (prop(P, g, 'moon', { x: 0, y: 6.95, k: 0.48, z: -1.95 }), null));
      for (let i = 0; i < 12; i++) s.add(0.03, -4.2 + r() * 9, (g) => {
        const star = prop(P, g, 'star', { x: 0, y: 1 + r() * 6.4, k: 0.09 + r() * 0.1, z: -1.96 });
        return (t) => star.set({ alpha: 0.6 + 0.4 * Math.sin(t * 3 + i * 1.9) });
      }); // prettier-ignore
    } else {
      s.add(0.03, -3.1, (g) => prop(P, g, 'sun', { x: 0, y: 6.95, k: 0.45, z: -1.88 }).live);
      s.row(0.14, (g, i) => (cloud(P, g, i, 0.55 + (i % 2) * 0.3), 4.2));
    }
    const far = night ? ['#4a3b72', '#403266'] : [shade(air, 0.84), shade(air, 0.75)];
    s.row(0.35, (g) => front(P, g, r, -3.6, -1.7, far, 1.15, night ? '#8f7bbd' : 0));
    const near = night ? ['#7a3d58', '#5b4a8c', '#2f6470', '#8a5a34'] : ['#F4745B', 'gold', 'teal', 'lilac', 'mint'];
    s.row(0.8, (g, i) => {
      if (i % 4 === 2) return prop(P, g, 'tree', { x: 1.2, y: -3, k: 1.05, z: -1.25, colour: night ? '#2e5d4c' : 'green' }), 2.6;
      return front(P, g, r, -4.6, -1.35, near, 1, night ? '#ffd98a' : 0);
    }); // prettier-ignore
    back.push(ground(P, -4.6, night ? '#4a4668' : 'silver', -1.1), ground(P, -5.5, night ? '#262238' : 'road', -1.0));
    s.row(1, (g) => (P.cut(g, rr(1.1, 0.18, 0.04, 0, -6.1), night ? '#8d88ad' : 'cream', { z: -0.95, thick: 0.01 }), 2.2));
    for (let i = 0; i < spots - 1; i++) s.add(1.45, 1.45 * APART * (i + 0.5), (g) => post(P, g, night ? '#17142a' : '#3c4250', night ? '#ffe9a8' : '#f4ecd2')); // prettier-ignore
    return back;
  },
  night: (P, s, spots, r) => PLACES.street(P, s, spots, r, true),
  road(P, s, spots, r) {
    const back = [sky(P, AIR)],
      green = '#3F9B57';
    s.add(0.03, 3.1, (g) => prop(P, g, 'sun', { x: 0, y: 6.95, k: 0.48, z: -1.88 }).live);
    s.row(0.14, (g, i) => (cloud(P, g, i, 0.55 + (i % 2) * 0.3), 4.4));
    s.row(0.3, (g, i) => (P.cut(g, S.el(3.4, 2.3 + (i % 3) * 0.7, 2, -4.4), shade(green, i % 2 ? 1.42 : 1.33), { z: -1.75 + (i % 2) * 0.03, still: true }), 3.7)); // prettier-ignore
    back.push(ground(P, -4.4, shade(green, 1.18), -1.6));
    s.row(0.62, (g, i) => (prop(P, g, i % 5 === 3 ? 'house' : 'tree', { x: 1, y: i % 5 === 3 ? -3.2 : -3.1, k: i % 5 === 3 ? 0.95 : 0.7 + r() * 0.4, z: -1.5 }), 2.2 + r() * 1.6)); // prettier-ignore
    back.push(ground(P, -5, green, -1.3), ground(P, -5.9, 'road', -1.1));
    s.row(1, (g) => (P.cut(g, rr(1.1, 0.18, 0.04, 0, -6.4), 'cream', { z: -1.05, thick: 0.01 }), 2.2));
    for (let i = 0; i < spots - 1; i++) s.add(1.45, 1.45 * APART * (i + 0.5), (g) => (prop(P, g, 'plant', { x: 0, y: -5.4, k: 1.7, z: 1.8 }), null)); // prettier-ignore
    return back;
  },
  home(P, s, spots, r) {
    const walls = ['#C9803F', '#3B8C82', '#B2564B', '#5F68A6'],
      back = [sky(P, walls[0])];
    // every spot is a room of its own; the walls between them pass close by
    for (let i = 0; i < spots; i++) {
      const c = walls[i % walls.length];
      s.add(1, i * APART, (g) => {
        P.cut(g, box(-APART / 2, -11, APART / 2, 11), c, { z: -1.98, wobble: 0, thick: 0, still: true });
        const stripes = Array.from({ length: 10 }, (_, k) => rr(0.3, 22, 0.02, -APART / 2 + 0.55 + k * 1.1, 0));
        P.cut(g, U(...stripes), shade(c, 1.08), { z: -1.96, thick: 0, still: true, wobble: 0 });
        const kind = i % 3;
        if (kind === 0) {
          P.cut(g, rr(3.1, 3.4, 0.1, -2.3, -0.7), 'white', { z: -1.8, still: true });
          P.cut(g, rr(2.7, 3, 0.06, -2.3, -0.7), 'sky', { z: -1.75, thick: 0.01, still: true });
          P.cut(g, U(rr(2.7, 0.14, 0.02, -2.3, -0.7), rr(0.14, 3, 0.02, -2.3, -0.7)), 'white', { z: -1.7, still: true });
        } else if (kind === 1) {
          for (const [x, y, c2] of [[-3, -0.6, 'coral'], [-0.4, 0, 'teal'], [2.9, -0.5, 'gold']]) {
            P.cut(g, rr(1.5, 1.8, 0.05, x, y), 'brown', { z: -1.8 });
            P.cut(g, rr(1.2, 1.5, 0.03, x, y), 'cream', { z: -1.75, thick: 0.01 });
            P.cut(g, S.el(0.36, 0.36, x, y), c2, { z: -1.7, thick: 0.01 });
          }
        } else {
          for (const y of [-2.2, -0.5]) {
            P.cut(g, rr(4.4, 0.24, 0.04, 1.6, y), 'brown', { z: -1.7 });
            for (let k = 0; k < 6; k++) P.cut(g, rr(0.42, 1 + (k % 3) * 0.22, 0.03, 0.1 + k * 0.52, y + 0.62 + (k % 3) * 0.11), ['red', 'teal', 'gold', 'lilac'][(k + i) % 4], { z: -1.68 }); // prettier-ignore
          }
        }
        prop(P, g, 'plant', { x: kind === 2 ? -3.9 : 3.95, y: -4, k: 0.95, z: -1.2 });
        return null;
      });
    }
    back.push(ground(P, -4.9, 'brown', -1.5));
    s.row(1, (g) => (P.cut(g, box(0, -5.05, 6.9, -4.75), shade('brown', 1.35), { z: -1.4, still: true }), 6.8));
    for (let i = 0; i < spots; i++) s.add(1, i * APART, (g) => (P.cut(g, S.el(4, 0.95, 0, -7.2), ['teal', 'coral', 'purple'][i % 3], { z: -1.3, still: true }), null)); // prettier-ignore
    for (let i = 0; i < spots - 1; i++) s.add(1.3, 1.3 * APART * (i + 0.5), (g) => {
      P.cut(g, box(-0.75, -12, 0.75, 12), shade(walls[i % walls.length], 0.72), { z: 1.8, still: true });
      P.cut(g, box(-0.5, -12, 0.5, 12), shade(walls[(i + 1) % walls.length], 0.86), { z: 1.83, still: true });
      return null;
    }); // prettier-ignore
    return back;
  },
};
export const PLACE_NAMES = Object.keys(PLACES);

/** "Words::man/shrug/shock::friend/talk::car" */
export function spot(text) {
  const [words, ...rest] = text.split('::').map((q) => q.trim());
  const who = [];
  let thing = '';
  for (const q of rest.filter(Boolean)) {
    const [name, pose = 'stand', mood = 'smile'] = q.split('/').map((x) => x.trim());
    if (WHO[name]) {
      if (!POSES[pose]) throw Error(`no pose called "${pose}"; there are: ${Object.keys(POSES).join(', ')}`);
      if (!MOODS[mood]) throw Error(`no mood called "${mood}"; there are: ${Object.keys(MOODS).join(', ')}`);
      who.push({ name, pose, mood });
    } else if (PROPS.includes(q)) thing = q;
    else throw Error(`"${q}" is no paper person and no thing. People: ${Object.keys(WHO).join(', ')}. Things: ${PROPS.join(', ')}`);
  }
  return { words, who: who.slice(0, 2), thing };
}

def(
  'open-place',
  'a story that goes on in one place',
  'One take: the camera travels along a street, a road or through rooms from one spot to the next, and whoever is in both spots walks along',
  {
    items: 'Shoes, *half price!*::man/cheer/happy::shop|Wait. One question.::man/shrug/shock::friend/stop/calm|*Then* you buy.::friend/show/smile::bag',
    place: 'street',
    times: '',
    color: '#ffffff',
    hl: '#ffd400',
  },
  (c) => {
    const spots = list(c.o.items).slice(0, 12).map(spot),
      n = spots.length,
      told = list(c.o.times).map(Number);
    if (!PLACES[c.o.place]) throw Error(`no place called "${c.o.place}"; there are: ${PLACE_NAMES.join(', ')}`);
    const starts = spots.map((_, i) => (i ? (told[i] ?? (c.D * i) / n) : 0));
    const ends = starts.map((_, i) => starts[i + 1] ?? c.D);
    const trip = starts.map((a, i) => (i ? Math.min(0.95, Math.max(0.45, 0.4 * (ends[i] - a))) : 0));
    const now = (t) => starts.reduce((a, at, i) => (t >= at ? i : a), 0);
    /** how far the way to spot i is done */
    const way = (t, i) => (i ? pr(t, starts[i], starts[i] + trip[i], 'io') : 1);

    const stage = el(c.front, 'position:absolute;inset:0'),
      P = S.paper(stage, { jitter: 0.5 }),
      s = scenery(P, (n - 1) * APART);
    const back = PLACES[c.o.place](P, s, n, c.r);

    // people: one figure for each name, wherever it appears
    const cast = {};
    spots.forEach(({ who, thing }, i) =>
      who.forEach((q, j) => {
        const x = who.length === 2 ? (j ? 2.05 : -2.05) : thing ? -1.9 : 0;
        const wide = who.length === 2 ? 0.98 : 1.1;
        (cast[q.name] ||= { me: person(P, null, q.name), at: {}, seed: Object.keys(cast).length }).at[i] = { ...q, x: i * APART + x, k: wide }; // prettier-ignore
      }),
    );
    const things = spots.map(({ who, thing }, i) => {
      if (!thing) return null;
      const both = who.length === 2,
        k = both ? 0.95 : who.length ? 1.35 : 2;
      const x = i * APART + (who.length === 1 ? 2 : 0),
        y = both ? -3.2 : FLOOR + 1.75 * k;
      return { g: prop(P, null, thing, { x, y, k, z: both ? -0.6 : 0.3 }), x, y, k };
    });
    const words = spots.map((q) => q.words && headline(c.front, q.words, { y: 225, h: 560, color: c.o.color, hl: c.o.hl }));

    return (t) => {
      const i = now(t),
        p = way(t, i),
        at = lerp(Math.max(0, i - 1), i, i ? p : 1) * APART;
      const inside = i ? p > 0 && p < 1 : false;
      const long = Math.max(0.1, ends[i] - starts[i] - trip[i]);
      // while somebody speaks the camera comes nearer to the faces, and steps back to travel
      const nearer = (u, from, dur) => 0.11 * E.io(Math.min(1, Math.max(0, (u - from - dur * 0.25) / Math.max(0.6, dur * 0.7))));
      const before = i ? nearer(starts[i], starts[i - 1] + trip[i - 1], Math.max(0.1, starts[i] - starts[i - 1] - trip[i - 1])) : 0;
      const zoom = 1 + (inside ? before * (1 - Math.min(1, p * 2.5)) : nearer(t, starts[i] + trip[i], long)) - (inside ? 0.05 * Math.sin(Math.PI * p) : 0) + 0.09 * Math.exp(-t * 6);
      P.camera.k = zoom;
      P.camera.x = at + 0.12 * Math.sin(t * 0.9);
      P.camera.y = -1.4 * (1 - 1 / zoom); // the heads keep their height
      P.camera.r = inside ? 0.8 * Math.sin(Math.PI * p) : 0.25 * Math.sin(t * 1.1);
      words.forEach((h, j) => {
        if (!h) return;
        const x = (j * APART - at) * 1.18 * S.UNIT; // they hang in the air close by, so they pass quicker
        const hit = j ? 0.6 * knock(t, starts[j] + trip[j]) : knock(t);
        h.box.style.visibility = Math.abs(x) < 1100 ? 'visible' : 'hidden';
        K.put(h.box, { x, y: -5 * Math.sin(t * 2.3), s: 1 + 0.05 * hit + 0.012 * Math.min(4, Math.max(0, t - starts[j])), r: -2 * hit });
      });
      P.draw(t, () => {
        const u = K.step(t, 12); // the camera glides, the paper moves 12 times a second
        for (const b of back) b.set({ x: at });
        s.draw(at, u);
        things.forEach((q, j) => {
          if (!q) return;
          const hidden = Math.abs(q.x - at) > 9;
          const beat = Math.max(0, Math.sin(((u - starts[j] - trip[j]) * Math.PI) / 0.5)) * (u >= starts[j] + trip[j] && u < starts[j] + trip[j] + 0.5 ? 0.45 : 0);
          if (!hidden) q.g.live?.(u);
          q.g.set({ hidden, x: q.x, y: q.y + beat, k: q.k, r: 2.5 * Math.sin(u * 2.2 + j) });
        });
        for (const { me, at: seen, seed } of Object.values(cast)) {
          const here = seen[i],
            last = seen[i - 1];
          const q = here || last;
          if (!q) {
            me.g.set({ hidden: true });
            continue;
          }
          const walks = here && last && p < 1;
          const x = walks ? lerp(last.x, here.x, p) : q.x;
          const since = Math.max(0, u - starts[i] - trip[i]);
          const hop = !walks && here ? 0.4 * Math.max(0, Math.sin(Math.min(1, since / 0.32) * Math.PI)) * (seed % 2 ? 0.6 : 1) : 0;
          me.g.set({
            hidden: Math.abs(x - at) > 8,
            x,
            y: FLOOR + hop,
            z: (walks ? 0.9 : 0.5) + 0.1 * seed, // who walks past somebody does so in front
            k: lerp(last?.k ?? q.k, q.k, here ? p : 0) / (1 + 0.42 * ((me.look.head || 1) - 1)),
            r: walks ? -3 * Math.sin(Math.PI * p) : 4 * (here ? knock(since) : 0) * (seed % 2 ? 1 : -1),
          });
          const two = spots[i].who.length > 1 || spots[i].thing;
          const speaks = q.pose === 'talk' && here && !walks && (c.words.length ? c.words.some((w) => t >= w.s - 0.03 && t < w.e + 0.02) : since < 0.3 + 0.055 * spots[i].words.length);
          act(me, walks ? u * 1.7 : u, { pose: walks ? 'walk' : q.pose, mood: walks ? last.mood : q.mood, look: walks ? [0.9, 0] : [two ? Math.sign(i * APART - q.x) * 0.8 : 0, 0.15], talking: speaks, seed }); // prettier-ignore
        }
      });
    };
  },
);
