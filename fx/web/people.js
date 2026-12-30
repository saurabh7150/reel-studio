// Jointed paper people. person(P, parent, look) returns {g, pose(angles), face(mood, ...)}; feet stand at y = 0
// and a man is about 6.6 units tall. Left and right are those of the screen.
import * as K from './kit.js';
import { box, el, flip, minus, poly, rr, round, shade, smooth, stroke, U } from './paper.js';

const SKIN = {
  light: '#E2B48A',
  fair: '#D69A6A',
  brown: '#C98A5A',
  tan: '#B97848',
  dark: '#8E5A38',
  deep: '#6B4129',
};
export const WHO = {
  man: { body: 'man', top: 'teal', bottom: 'dark', skin: 'brown', moustache: true },
  uncle: {
    body: 'man',
    top: 'orange',
    bottom: 'blue',
    skin: 'tan',
    moustache: true,
    glasses: true,
    hair: '#8C8790',
  },
  boss: { body: 'man', top: '#2B3350', bottom: '#2B3350', skin: 'fair', tie: 'red' },
  friend: { body: 'man', top: 'gold', bottom: 'blue', skin: 'dark', beard: true },
  woman: { body: 'saree', top: 'pink', bottom: 'pink', skin: 'fair' },
  girlfriend: { body: 'kurta', top: 'purple', bottom: 'gold', skin: 'brown' },
  lady: { body: 'kurta', top: 'red', bottom: 'cream', skin: 'light', glasses: true },
  grandma: { body: 'saree', top: 'teal', bottom: 'teal', skin: 'tan', hair: '#C9C4CC', glasses: true },
  boy: { body: 'boy', top: 'white', bottom: 'blue', skin: 'brown' },
  girl: { body: 'girl', top: 'white', bottom: 'blue', skin: 'brown' },
};

/** Your own characters, such as {ravi: {like: 'man', hair: 'curly', wear: 'hoodie', top: 'gold'}}. See core/people.py. */
export function cast(own) {
  for (const [name, look] of Object.entries(own || {})) {
    const { like = 'man', ...rest } = look;
    WHO[name] = { ...(WHO[like] || WHO.man), ...rest };
  }
}

/** Named poses. A pose is a function of time, so arms keep moving; numbers are degrees, 0 hangs down, 180 is up. */
export const POSES = {
  stand: (t) => ({ armL: 9, armR: 9, foreL: 6, foreR: 6, head: 2 * Math.sin(t * 1.7) }),
  talk: (t) => ({ armL: 14, foreL: 20, armR: 38 + 9 * Math.sin(t * 5), foreR: 78 + 14 * Math.sin(t * 6.1), head: 3 * Math.sin(t * 3.3) }),
  point: (t) => ({ armL: 10, foreL: 12, armR: 98 + 3 * Math.sin(t * 7), foreR: 6, head: -4 }),
  show: (t) => ({ armL: 10, foreL: 10, armR: 62, foreR: 40 + 4 * Math.sin(t * 4), handR: 20, head: -3 }),
  cheer: (t) => ({ armL: 152 + 10 * Math.sin(t * 9), foreL: 16, armR: 152 - 10 * Math.sin(t * 9), foreR: 16, head: 4 * Math.sin(t * 9), jump: 0.35 * Math.abs(Math.sin(t * 4.5)) }),
  worry: (t) => ({ armL: 132, foreL: 122, armR: 132, foreR: 122, head: 5 * Math.sin(t * 5) }),
  think: (t) => ({ armL: 26, foreL: 104, armR: 38, foreR: 138, head: -7 + 2 * Math.sin(t * 2) }),
  stop: (t) => ({ armL: 10, foreL: 8, armR: 96, foreR: 82 + 3 * Math.sin(t * 8), head: 0 }),
  wave: (t) => ({ armL: 9, foreL: 6, armR: 128, foreR: 34 + 26 * Math.sin(t * 8), head: 3 }),
  shrug: (t) => ({ armL: 40, foreL: 92, armR: 40, foreR: 92, handL: 30, handR: 30, head: 8 * Math.sin(t * 2.2) }),
  walk: (t) => ({ armL: 9 + 22 * Math.sin(t * 7), foreL: 12, armR: 9 - 22 * Math.sin(t * 7), foreR: 12, legL: 15 * Math.sin(t * 7), legR: -15 * Math.sin(t * 7), jump: 0.1 * Math.abs(Math.cos(t * 7)) }),
  hold: () => ({ armL: 34, foreL: 82, armR: 34, foreR: 82, head: 0 }),
}; // prettier-ignore

const SLEEVE = 0.8; // how much darker the folds are

export function person(P, parent, who = 'man', change = {}) {
  const look = { ...(WHO[who] || WHO.man), ...change };
  const kid = look.body === 'boy' || look.body === 'girl',
    lady = look.body === 'saree' || look.body === 'kurta',
    man = look.body === 'man';
  const skin = SKIN[look.skin] || look.skin,
    skin2 = shade(skin, 0.83),
    hair = look.hair || '#231A1F',
    wear = man ? look.wear || 'shirt' : '',
    top = look.top,
    top2 = shade(top, SLEEVE);
  const S = kid ? 0.74 : 1,
    H = kid ? 2.0 : 2.9; // height of the hip
  const me = { look },
    print = { thick: 0, wobble: 0.004 }; // flat things on a card, such as a pocket line
  const small = { thick: 0.014, lift: 0.5, wobble: 0.004 };
  me.g = P.group(parent, { cast: 0.9 });
  const jump = P.group(me.g);
  const cut = P.cut;

  // legs
  const legs = [-1, 1].map((q) => {
    const leg = P.group(jump, { x: q * (kid ? 0.33 : 0.42), y: H, z: -0.12 }),
      w = kid ? 0.24 : 0.36;
    if (look.body === 'saree') {
      // the drape covers the legs
    } else if (kid) {
      cut(leg, round([[-w * 0.8, -H * 0.4], [w * 0.8, -H * 0.4], [w * 0.7, -H + 0.28], [-w * 0.7, -H + 0.28]], 0.05), skin);
      cut(leg, rr(w * 1.6, 0.34, 0.05, 0, -H + 0.42), 'white', small);
      if (look.body === 'boy') cut(leg, round([[-w, 0.25], [w, 0.25], [w * 1.05, -H * 0.5], [-w * 1.05, -H * 0.5]], 0.05), look.bottom);
    } else cut(leg, round([[-w, 0.25], [w, 0.25], [w * 0.82, -H + 0.3], [-w * 0.82, -H + 0.3]], 0.06), look.bottom);
    cut(leg, round([[-0.3 - (q < 0 ? 0.12 : 0), -H], [0.3 + (q > 0 ? 0.12 : 0), -H], [0.27, -H + 0.32], [-0.27, -H + 0.32]], 0.1), man ? 'brown' : lady ? 'gold' : 'black', { z: 0.02 });
    return leg;
  }); // prettier-ignore

  // body
  const body = P.group(jump, { y: H });
  if (look.body === 'saree') {
    cut(
      body,
      round(
        [
          [-0.72, 0.5],
          [0.72, 0.5],
          [1.02, -H + 0.22],
          [-1.02, -H + 0.22],
        ],
        0.12,
      ),
      top,
      { z: -0.04 },
    );
    cut(
      body,
      round(
        [
          [-1.02, -H + 0.22],
          [1.02, -H + 0.22],
          [1.0, -H + 0.5],
          [-1.0, -H + 0.5],
        ],
        0.04,
      ),
      'gold',
      { z: 0.02, ...small },
    );
    for (const q of [-0.45, 0, 0.4])
      cut(
        body,
        poly([
          [q, 0.3],
          [q + 0.05, 0.3],
          [q * 1.5 + 0.06, -H + 0.55],
          [q * 1.5, -H + 0.55],
        ]),
        top2,
        { z: 0.01, ...print },
      );
  }
  if (look.body === 'kurta')
    cut(
      body,
      round(
        [
          [-0.82, 0.4],
          [0.82, 0.4],
          [1.12, -1.25],
          [-1.12, -1.25],
        ],
        0.1,
      ),
      top,
      { z: 0.03 },
    );
  const blouse = look.body === 'saree' ? 'gold' : top;
  cut(
    body,
    round(
      [
        [-0.8 * S, -0.08],
        [-0.98 * S, 1.75 * S],
        [-0.72 * S, 2.12 * S],
        [0.72 * S, 2.12 * S],
        [0.98 * S, 1.75 * S],
        [0.8 * S, -0.08],
      ],
      0.14,
    ),
    blouse,
    { z: 0.06 },
  );
  cut(body, rr(0.46 * S, 0.55 * S, 0.1, 0, 2.2 * S), skin2, { z: 0.04 });
  if (wear === 'hoodie') {
    cut(body, minus(el(0.98, 0.62, 0, 2.22), el(0.42, 0.3, 0, 2.42)), top2, { z: 0.02 }); // the hood lies behind the neck
    cut(body, minus(el(0.6, 0.36, 0, 2.02), el(0.4, 0.3, 0, 2.16)), top2, { z: 0.12, ...small });
    for (const q of [-1, 1]) {
      cut(body, rr(0.06, 0.62, 0.02, q * 0.2, 1.46), 'white', { z: 0.14, ...small });
      cut(body, el(0.06, 0.08, q * 0.2, 1.12), 'cream', { z: 0.15, ...small });
    }
    cut(body, round([[-0.56, 0.16], [0.56, 0.16], [0.4, 0.78], [-0.4, 0.78]], 0.08), top2, { z: 0.1, ...small });
    cut(body, rr(1.66, 0.2, 0.05, 0, -0.02), top2, { z: 0.1, ...small });
  } else if (wear === 'jacket') {
    cut(body, round([[-0.36, -0.06], [0.36, -0.06], [0.42, 2.1], [-0.42, 2.1]], 0.05), look.under || 'white', { z: 0.08, ...small });
    cut(body, el(0.27, 0.2, 0, 2.12), skin2, { z: 0.09, ...print });
    for (const q of [-1, 1]) {
      cut(body, round([[q * 0.32, -0.06], [q * 0.44, -0.06], [q * 0.5, 2.08], [q * 0.36, 2.08]], 0.02), top2, { z: 0.12, ...small });
      cut(body, round([[q * 0.36, 2.2], [q * 0.74, 2.1], [q * 0.66, 1.8], [q * 0.34, 1.74]], 0.05), top2, { z: 0.14, ...small });
    }
    cut(body, rr(0.5, 0.18, 0.04, -0.57, -0.02), top2, { z: 0.11, ...small });
    cut(body, rr(0.5, 0.18, 0.04, 0.57, -0.02), top2, { z: 0.11, ...small });
  } else if (wear === 'tshirt') {
    cut(body, el(0.36, 0.26, 0, 2.12), skin2, { z: 0.09, ...print });
    cut(body, rr(1.62, 0.12, 0.03, 0, -0.02), top2, { z: 0.1, ...small });
  } else if (man) {
    if (look.tie) {
      cut(
        body,
        poly([
          [-0.3, 2.14],
          [0.3, 2.14],
          [0, 1.1],
        ]),
        'white',
        { z: 0.08, ...small },
      );
      cut(
        body,
        round(
          [
            [-0.11, 2.02],
            [0.11, 2.02],
            [0.17, 1.0],
            [0, 0.78],
            [-0.17, 1.0],
          ],
          0.03,
        ),
        look.tie,
        { z: 0.1, ...small },
      );
      for (const q of [-1, 1])
        cut(
          body,
          poly([
            [q * 0.34, 2.14],
            [q * 0.62, 2.1],
            [q * 0.44, 1.35],
            [0, 0.72],
            [q * 0.06, 1.0],
          ]),
          top2,
          { z: 0.12, ...small },
        );
    } else {
      cut(body, rr(0.06, 1.7, 0.02, 0, 0.88), top2, { z: 0.08, ...print });
      for (const q of [-1, 1])
        cut(
          body,
          poly([
            [q * 0.42, 2.16],
            [0, 1.62],
            [q * 0.12, 1.42],
            [q * 0.6, 1.95],
          ]),
          'white',
          { z: 0.12, ...small },
        );
      for (const q of [0.35, 0.8, 1.25]) cut(body, el(0.045, 0.045, 0, q), 'cream', { z: 0.13, ...print });
      cut(body, rr(0.42, 0.44, 0.05, 0.44, 1.15), top2, { z: 0.09, ...small });
    }
    cut(body, rr(1.62, 0.2, 0.04, 0, 0.02), 'brown', { z: 0.1, ...small });
    cut(body, rr(0.26, 0.22, 0.04, 0, 0.02), 'gold', { z: 0.14, ...small });
  }
  if (look.body === 'saree') {
    cut(
      body,
      round(
        [
          [-0.86, 0],
          [-0.3, 0],
          [0.98, 1.85],
          [0.62, 2.14],
          [0.3, 2.1],
          [-0.92, 0.75],
        ],
        0.08,
      ),
      top,
      { z: 0.13 },
    );
    cut(
      body,
      poly([
        [-0.9, 0.78],
        [0.28, 2.12],
        [0.4, 2.1],
        [-0.84, 0.6],
      ]),
      top === 'red' ? 'gold' : 'red',
      { z: 0.18, ...small },
    );
  }
  if (look.body === 'kurta') {
    cut(body, U(rr(0.34, 1.0, 0.06, 0, 1.55)), look.bottom, { z: 0.09, ...small });
    cut(body, el(0.2, 0.26, 0, 2.05), skin2, { z: 0.1, ...print });
    for (const q of [1.62, 1.4, 1.18]) cut(body, el(0.04, 0.04, 0, q), top2, { z: 0.12, ...print });
    // a scarf over one shoulder
    cut(
      body,
      round(
        [
          [-0.72, 2.12],
          [-0.34, 2.16],
          [-0.2, 0.2],
          [-0.32, -1.0],
          [-0.78, -0.95],
          [-0.66, 0.3],
        ],
        0.08,
      ),
      look.bottom,
      { z: 0.14 },
    );
  }
  if (kid) {
    cut(
      body,
      poly([
        [-0.3, 1.6],
        [0, 1.2],
        [0.3, 1.6],
        [0.2, 1.62],
        [0, 1.36],
        [-0.2, 1.62],
      ]),
      'white',
      { z: 0.12, ...small },
    );
    cut(
      body,
      poly([
        [-0.07, 1.3],
        [0.07, 1.3],
        [0.1, 0.75],
        [0, 0.62],
        [-0.1, 0.75],
      ]),
      'red',
      { z: 0.13, ...small },
    );
    const bag = look.body === 'boy' ? 'gold' : 'pink';
    for (const q of [-1, 1]) cut(body, rr(0.17, 1.25, 0.05, q * 0.44, 0.95), bag, { z: 0.15, ...small });
    cut(body, rr(1.55, 1.75, 0.3, 0, 0.95), look.body === 'boy' ? 'orange' : 'coral', { z: -0.16 });
    if (look.body === 'girl')
      cut(
        body,
        round(
          [
            [-0.62, 0.35],
            [0.62, 0.35],
            [0.95, -0.75],
            [-0.95, -0.75],
          ],
          0.06,
        ),
        look.bottom,
        { z: 0.05 },
      );
  }

  // arms
  const arm = (q) => {
    const sh = P.group(body, { x: q * 0.84 * S, y: 1.78 * S, z: look.front === false ? -0.1 : 0.17 }),
      u = 1.15 * S,
      f = 1.02 * S,
      w = 0.25 * S;
    cut(sh, round([[-w, 0.2 * S], [w, 0.2 * S], [w * 0.85, -u - 0.08], [-w * 0.85, -u - 0.08]], 0.1), blouse);
    const e = P.group(sh, { y: -u, z: 0.02 });
    const long = (man && wear !== 'tshirt') || look.body === 'kurta';
    cut(e, round([[-w * 0.8, 0.14], [w * 0.8, 0.14], [w * 0.62, -f], [-w * 0.62, -f]], 0.08), long ? top : skin);
    if (long && man) cut(e, rr(w * 1.7, 0.16, 0.03, 0, -f + 0.06), wear === 'shirt' ? 'white' : top2, { z: 0.01, ...small });
    if (lady) cut(e, rr(w * 1.5, 0.1, 0.03, 0, -f + 0.1), 'gold', { z: 0.01, ...small });
    const h = P.group(e, { y: -f - 0.02, z: 0.02 });
    const finger = (x) => stroke([[x * S, -0.2 * S], [x * 1.35 * S, -0.5 * S]], 0.105 * S);
    cut(h, U(el(0.2 * S, 0.24 * S, 0, -0.16 * S), finger(-0.13), finger(-0.02), finger(0.1), stroke([[q * -0.12 * S, -0.1 * S], [q * -0.3 * S, -0.28 * S]], 0.11 * S)), skin, { wobble: 0.004 });
    // brass pins hold the joints
    cut(sh, el(0.07 * S), 'gold', { z: 0.05, ...small });
    cut(e, el(0.055 * S), 'gold', { z: 0.03, ...small });
    return [sh, e, h];
  }; // prettier-ignore
  const [armL, foreL, handL] = arm(-1),
    [armR, foreR, handR] = arm(1);
  me.handL = handL;
  me.handR = handR;

  // head
  const head = P.group(body, { y: kid ? 1.62 : 2.36, z: 0.24, k: (kid ? 0.92 : 1) * (look.head || 1) });
  if (lady) {
    const bun = look.body === 'saree';
    cut(
      head,
      U(
        el(1.02, 1.12, 0, 0.88),
        bun
          ? el(0.48, 0.48, 0.72, 1.75)
          : round(
              [
                [-1.02, 0.9],
                [1.02, 0.9],
                [1.12, -0.9],
                [0.7, -1.15],
                [-0.7, -1.15],
                [-1.12, -0.9],
              ],
              0.3,
            ),
        round(
          [
            [-1, 0.9],
            [1, 0.9],
            [0.95, -0.15],
            [-0.95, -0.15],
          ],
          0.2,
        ),
      ),
      hair,
      { z: -0.36 },
    );
  }
  if (look.body === 'girl')
    for (const q of [-1, 1]) {
      cut(
        head,
        smooth([
          [q * 0.85, 1.1],
          [q * 1.35, 1.25],
          [q * 1.5, 0.6],
          [q * 1.2, 0.1],
          [q * 1, 0.5],
        ]),
        hair,
        { z: -0.1 },
      );
      cut(head, el(0.15, 0.15, q * 0.98, 1.12), 'red', { z: 0.02, ...small });
    }
  for (const q of [-1, 1]) cut(head, el(0.17, 0.24, q * 0.84, 0.72), skin2, { z: -0.05 });
  const face = smooth([
    [-0.8, 1.05],
    [-0.55, 1.62],
    [0, 1.8],
    [0.55, 1.62],
    [0.8, 1.05],
    [0.74, 0.45],
    [0.4, 0.02],
    [0, -0.1],
    [-0.4, 0.02],
    [-0.74, 0.45],
  ]);
  cut(head, face, skin, { z: 0.03 });
  const beard = smooth([
    [-0.78, 0.85],
    [-0.72, 0.4],
    [-0.4, -0.04],
    [0, -0.17],
    [0.4, -0.04],
    [0.72, 0.4],
    [0.78, 0.85],
    [0.56, 0.62],
    [0.3, 0.5],
    [0, 0.52],
    [-0.3, 0.5],
    [-0.56, 0.62],
  ]);
  if (look.beard) cut(head, minus(beard, el(0.27, 0.13, 0, 0.22)), hair, { z: 0.05, ...small });
  const fringe = {
    man: [[-0.88, 0.95], [-0.95, 1.55], [-0.55, 2.06], [0.1, 2.16], [0.72, 1.98], [0.98, 1.5], [0.88, 0.95], [0.7, 1.2], [0.62, 1.46], [0.1, 1.42], [-0.45, 1.56], [-0.7, 1.25]],
    boy: [[-0.88, 1], [-0.92, 1.6], [-0.4, 2.05], [0.35, 2.1], [0.9, 1.65], [0.88, 1], [0.66, 1.36], [0.3, 1.5], [0.05, 1.32], [-0.25, 1.52], [-0.62, 1.35]],
    girl: [[-0.9, 0.95], [-0.92, 1.6], [-0.4, 2], [0.4, 2], [0.92, 1.6], [0.9, 0.95], [0.7, 1.3], [0, 1.42], [-0.7, 1.3]],
    lady: [[-0.9, 0.75], [-0.98, 1.5], [-0.5, 2], [0.5, 2], [0.98, 1.5], [0.9, 0.75], [0.72, 1.25], [0, 1.68], [-0.72, 1.25]],
  }; // prettier-ignore
  if (look.style === 'curly') {
    // a cloud of curls: some behind the head, some over the forehead
    const curls = (n, from, to, rx, ry, cy, r) =>
      Array.from({ length: n }, (_, i) => {
        const a = ((from + ((to - from) * i) / (n - 1)) * Math.PI) / 180;
        return el(r, r, rx * Math.cos(a), cy + ry * Math.sin(a));
      });
    cut(head, U(el(0.98, 0.86, 0, 1.5), ...curls(11, -12, 192, 1.0, 0.86, 1.42, 0.27)), hair, { z: -0.12 });
    cut(head, U(...curls(7, 22, 158, 0.78, 0.5, 1.36, 0.27), el(0.6, 0.3, 0, 1.86)), hair, { z: 0.13 });
    for (const [x, y] of [[-0.62, 1.95], [-0.1, 2.12], [0.45, 2.0], [-0.3, 1.72], [0.22, 1.76], [0.78, 1.62], [-0.86, 1.56]]) // prettier-ignore
      cut(head, minus(el(0.17, 0.17, x, y), el(0.13, 0.13, x + 0.03, y - 0.05)), shade(hair, 1.2), { z: 0.15, ...print });
  } else if (look.style !== 'bald') cut(head, smooth(fringe[lady ? 'lady' : look.body]), hair, { z: 0.13 });
  if (man && !look.style)
    cut(
      head,
      smooth([
        [-0.5, 1.72],
        [-0.1, 1.98],
        [0.4, 1.94],
        [0.1, 1.84],
      ]),
      shade(hair, 1.16),
      { z: 0.15, ...print },
    );
  if (look.body === 'saree') cut(head, el(0.07, 0.07, 0, 1.32), 'red', { z: 0.16, ...print });
  if (lady) for (const q of [-1, 1]) cut(head, el(0.08, 0.13, q * 0.84, 0.42), 'gold', { z: 0.05, ...small });
  for (const q of [-1, 1])
    cut(head, el(0.15, 0.1, q * 0.5, 0.5), 'coral', { z: 0.08, alpha: 0.55, ...print });
  const eyes = [-1, 1].map((q) => {
    const e = P.group(head, { x: q * 0.32, y: 0.88, z: 0.09 });
    cut(e, el(0.2, 0.23), 'white', small);
    const pupil = P.group(e, { z: 0.01 });
    cut(pupil, el(0.125, 0.14), 'black', print);
    cut(pupil, el(0.04, 0.04, 0.04, 0.05), 'white', { z: 0.005, ...print });
    return { e, pupil };
  });
  const browShape = smooth([[-0.24, -0.02], [0, 0.09], [0.24, 0], [0.22, -0.08], [0, 0], [-0.22, -0.09]]); // prettier-ignore
  const brows = [-1, 1].map((q) =>
    cut(head, q > 0 ? browShape : flip(browShape), look.hair ? shade(hair, 0.75) : hair, { x: q * 0.33, y: 1.24, z: 0.12, ...small }),
  ); // prettier-ignore
  if (look.glasses) {
    const ring = (q) => minus(el(0.3, 0.29, q * 0.34, 0.86), el(0.24, 0.23, q * 0.34, 0.86));
    cut(head, U(ring(-1), ring(1), rr(0.14, 0.06, 0.02, 0, 0.9)), look.glasses === true ? 'black' : look.glasses, { z: 0.17, ...small });
  }
  cut(
    head,
    smooth([
      [-0.02, 0.8],
      [0.13, 0.54],
      [0.02, 0.46],
      [-0.13, 0.54],
    ]),
    skin2,
    { z: 0.11, ...small },
  );
  if (look.moustache)
    cut(head, smooth([[0, 0.46], [0.2, 0.49], [0.42, 0.32], [0.2, 0.33], [0, 0.36], [-0.2, 0.33], [-0.42, 0.32], [-0.2, 0.49]]), look.hair ? hair : '#231A1F', { z: 0.15, ...small }); // prettier-ignore
  const my = look.moustache ? 0.2 : 0.28,
    mouths = {};
  const mouth = (name, ...pieces) => {
    mouths[name] = P.group(head, { y: my, z: 0.09 });
    pieces.forEach(([s, c], i) => cut(mouths[name], s, c, { z: i * 0.004, ...print }));
  };
  const half = Array.from({ length: 13 }, (_, i) => [0.3 * Math.cos((-Math.PI * i) / 12), 0.08 + 0.3 * Math.sin((-Math.PI * i) / 12)]); // prettier-ignore
  const lip = look.beard ? '#5A1E22' : 'black';
  mouth('smile', [
    stroke(
      [
        [-0.24, 0.05],
        [-0.1, -0.05],
        [0.1, -0.05],
        [0.24, 0.05],
      ],
      0.07,
    ),
    lip,
  ]);
  mouth(
    'grin',
    [poly(half), 'black'],
    [rr(0.46, 0.09, 0.03, 0, 0.02), 'white'],
    [el(0.13, 0.06, 0, -0.14), 'red'],
  );
  mouth('oh', [el(0.15, 0.19), 'black'], [el(0.09, 0.07, 0, -0.08), 'red']);
  mouth('sad', [
    stroke(
      [
        [-0.22, -0.08],
        [-0.08, 0.03],
        [0.08, 0.03],
        [0.22, -0.08],
      ],
      0.07,
    ),
    lip,
  ]);
  mouth('flat', [
    stroke(
      [
        [-0.18, -0.01],
        [0.18, 0.02],
      ],
      0.07,
    ),
    lip,
  ]);
  mouth('small', [el(0.11, 0.07), 'black']);

  /** mood: smile grin oh sad flat small. look: [-1..1, -1..1] where the eyes go. brow: + worried, - angry. */
  me.face = (mood = 'smile', { look: at = [0, 0], blink = false, brow = 0, lift = 0 } = {}) => {
    for (const [n, m] of Object.entries(mouths)) m.hidden = n !== mood;
    for (const { e, pupil } of eyes) {
      e.set({ ky: blink ? 0.12 : 1 });
      pupil.set({ x: at[0] * 0.08, y: at[1] * 0.09 });
    }
    brows.forEach((b, i) => b.set({ y: 1.24 + lift, r: brow * (i === 0 ? 1 : -1) }));
  };
  /** Angles in degrees: 0 hangs down, 90 is straight out, 180 is up. */
  me.pose = (a) => {
    armL.set({ r: -(a.armL || 0) });
    foreL.set({ r: -(a.foreL || 0) });
    handL.set({ r: -(a.handL || 0) });
    armR.set({ r: a.armR || 0 });
    foreR.set({ r: a.foreR || 0 });
    handR.set({ r: a.handR || 0 });
    legs[0].set({ r: a.legL || 0 });
    legs[1].set({ r: a.legR || 0 });
    head.set({ r: a.head || 0 });
    body.set({ r: a.lean || 0 });
    jump.set({ y: a.jump || 0 });
  };
  me.pose(POSES.stand(0));
  me.face('smile');
  return me;
}

/** The face that goes with a mood word, with blinking and a talking mouth. */
export const MOODS = {
  happy: { mouth: 'grin', brow: 9, lift: 0.05 },
  smile: { mouth: 'smile', brow: 9, lift: 0.02 },
  shock: { mouth: 'oh', brow: 10, lift: 0.16 },
  worried: { mouth: 'sad', brow: 20, lift: 0.05 },
  angry: { mouth: 'flat', brow: -20, lift: -0.06 },
  calm: { mouth: 'flat', brow: 0, lift: 0 },
};
export function act(me, t, { pose = 'stand', mood = 'smile', look = [0, 0], talking = 0, seed = 0 } = {}) {
  const m = MOODS[mood] || MOODS.smile;
  me.pose((POSES[pose] || POSES.stand)(t + seed * 0.7));
  const every = 2.6 + (seed % 3) * 0.5,
    blink = (t + seed) % every > every - 0.13;
  // while someone speaks the mouth opens and closes at the pace of syllables
  const open = talking && Math.sin(t * 25 + seed) + 0.6 * Math.sin(t * 15.7) > -0.15;
  me.face(talking ? (open ? (Math.sin(t * 9) > 0.2 ? 'oh' : 'small') : m.mouth) : m.mouth, {
    look,
    blink,
    brow: m.brow,
    lift: m.lift,
  });
}
