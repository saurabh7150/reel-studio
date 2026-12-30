// The stage. A page loads this file, calls FX.init(plan) once, then FX.draw(seconds) for each frame.
// Layers, from back to front:
//   #under   behind everything, seen when the shot is shrunk into a window
//   #cam     the camera: #bgc (the filmed frame), #behind (graphics behind the person), #per (the cut-out person)
//   #front   graphics in front
// An effect is def(id, meta, make). make(c) builds its page elements once and returns fn(t, p, c),
// called for each frame with t = seconds since the effect began and p = 0 to 1 over its length.
// Useful meta: hold (no fade at the end), steps: 12 (poses a second, for hand-made looks), kind (backdrop, transition).
import * as K from './kit.js';
const $ = (i) => document.getElementById(i),
  reg = {};
export function def(id, meta, make) {
  if (reg[id]) throw Error('twice: ' + id);
  reg[id] = { id, ...meta, make };
}
let o = {},
  clip = null,
  live = [],
  cache = new Map(),
  mods = [];
const load = (u) =>
  cache.get(u) ||
  (cache.set(
    u,
    new Promise((r) => {
      const i = new Image();
      i.onload = () => r(i);
      i.onerror = () => r(null);
      i.src = u;
    }),
  ),
  cache.get(u));
const pad = (n) => String(n).padStart(5, '0');
const layers = (l) => [l.c.behind, l.c.under, l.c.front];
/** Make the page elements of one effect. The same seed each time, so it always looks the same. */
function build(l) {
  $('cam').style.transform = 'none'; // the last frame's zoom must not be measured as part of the words
  for (const layer of layers(l)) layer.style.display = ''; // hidden words cannot be measured
  l.c.r = K.rng(l.seed || 11);
  l.fn = l.R.make(l.c) || (() => {});
}
/** Take them away again. A long film would otherwise hold hundreds of large pictures in memory. */
function drop(l) {
  for (const layer of layers(l)) {
    for (const c of layer.querySelectorAll('canvas')) c.width = 0;
    layer.innerHTML = '';
  }
  l.fn = null;
}
/** Build what is on screen now, wait for its pictures, and drop what is more than a second away. */
async function prepare(act, t) {
  for (const l of live) if (l.fn && !o.keep && (t > l.end + 1 || t < l.start - 1)) drop(l);
  for (const l of act) {
    if (l.fn) continue;
    build(l);
    const urls = layers(l).flatMap((layer) =>
      [...layer.querySelectorAll('*')].map((n) => n.style.backgroundImage?.match(/url\("?([^")]+)/)?.[1]),
    );
    await Promise.all(urls.filter((u) => u && !u.startsWith('data')).map(load));
  }
}
/** What the effects may change for one frame: camera (s, x, y, r), filters, and the person's own layer. */
const view = () => ({
  s: 1,
  x: 0,
  y: 0,
  r: 0,
  blur: 0,
  filter: '',
  ox: 540,
  oy: 960,
  bgFilter: '',
  bgT: '',
  bgHide: 0,
  perFilter: '',
  perMask: '',
  perClip: '',
  perHide: 0,
  perT: '',
});
const GREY = Object.assign(document.createElement?.('canvas') ?? {}, { width: 270, height: 480 });
const PLAIN = view(),
  LAYER = ['bgFilter', 'bgT', 'bgHide', 'perFilter', 'perMask', 'perClip', 'perHide', 'perT'];
/** Does this frame need the person cut out? Yes when something sits behind them or moves only one of the two layers. */
const usesCutout = (act, V, ctx) =>
  ctx.asked.size > 0 ||
  LAYER.some((k) => V[k] !== PLAIN[k]) ||
  act.some((l) => l.c.behind.childElementCount > 0);
window.FX = {
  reg,
  /** frames that needed a cut-out that was not on disk */
  missing: new Set(),
  /** Which frames of this plan need the person cut out, and is the empty room needed? Draws without taking pictures. */
  async needs(total, fps) {
    const frames = new Set();
    let plate = false;
    this.probing = true;
    for (let i = 0; i < Math.round(total * fps); i++) {
      await this.draw(i / fps);
      if (this.last.cutout) frames.add(this.last.frame);
      plate ||= this.last.plate;
    }
    this.probing = false;
    this.missing.clear();
    return { frames: [...frames].sort((a, b) => a - b), plate };
  },
  /**
   * Where the words of each effect sit when they are fully up, in 0 to 1 of the frame.
   * Used to warn about words that leave the frame, cover the face, or lie under the app's own buttons.
   */
  async layout() {
    const out = [];
    for (const l of live) {
      const t = l.start + Math.min((l.end - l.start) * 0.62, 2.2);
      await this.draw(t);
      const boxes = [];
      for (const layer of [l.c.behind, l.c.front]) {
        const walk = document.createTreeWalker(layer, NodeFilter.SHOW_TEXT);
        for (let n = walk.nextNode(); n; n = walk.nextNode()) {
          if (!n.textContent.trim() || !n.parentElement.checkVisibility({ opacityProperty: true })) continue;
          let clipped = false; // inside a phone, card or window that hides what runs over
          for (let p = n.parentElement; p && p !== layer; p = p.parentElement)
            if (getComputedStyle(p).overflow !== 'visible') clipped = true;
          const r = document.createRange();
          r.selectNodeContents(n);
          const b = r.getBoundingClientRect();
          if (b.width < 2 || b.height < 2) continue;
          boxes.push({
            text: n.textContent.trim().slice(0, 40),
            behind: layer === l.c.behind,
            clipped,
            x0: b.left / 1080,
            y0: b.top / 1920,
            x1: b.right / 1080,
            y1: b.bottom / 1920,
          });
        }
      }
      const f = l.c.face;
      const face =
        f?.real && !this.lastMoved ? [f.x / 1080, f.y / 1920, (f.x + f.w) / 1080, f.chin / 1920] : null;
      out.push({ index: l.index, fx: l.fx, t, boxes, face });
    }
    return out;
  },
  async init(q) {
    o = q;
    clip = o.clip;
    const bad = [];
    (await import('./people.js')).cast(o.people);
    for (const m of o.modules) await import(m);
    // media for tiles: the caller's pictures, or stills from the clip itself, or plain gradients
    const auto = clip
      ? Array.from(
          { length: 9 },
          (_, i) => `/work/f/${pad(1 + Math.floor(((clip.n - 1) * ((i * 5) % 9)) / 8))}.jpg`,
        )
      : [];
    for (const [index, e] of o.effects.entries()) {
      const R = reg[e.fx];
      if (!R) throw Error('no effect called ' + e.fx);
      const opts = { ...R.opts, ...(e.opts || {}) };
      const used = Object.keys(R.opts || {}).filter(
        (k) =>
          !(k in (e.opts || {})) &&
          /text|to|from|title|items|label|name|handle|price|lines|rows|sub|num/.test(k) &&
          R.opts[k] !== '',
      );
      if (used.length) bad.push(e.fx + ': ' + used.join(', '));
      const mk = (p, z) => {
        const d = document.createElement('div');
        d.className = 'L';
        d.style.zIndex = z || 0;
        p.appendChild(d);
        return d;
      };
      const imgs = o.images?.[e.images] || [];
      const src = imgs.length ? imgs : auto;
      const c = {
        W: 1080,
        H: 1920,
        o: opts,
        D: e.end - e.start + (e.ready || 0),
        under: mk($('under')),
        behind: mk($('behind')),
        front: mk($('front')),
        r: K.rng(e.seed || 11),
        hasPerson: !!clip?.person,
        hasClip: !!clip,
        words: e.words || [],
        own: imgs.length > 0,
        img: (i) => (src.length ? src[i % src.length] : null),
        pic(p, i, css = '') {
          const u = this.img(i),
            h = (i * 47) % 360;
          return K.el(
            p,
            `background:${u ? `url(${u}) center 22%/cover` : `linear-gradient(${120 + i * 31}deg,hsl(${h} 62% 58%),hsl(${(h + 50) % 360} 58% 32%))`};${css}`,
          );
        },
        // scene(css): paint a full background behind the person. y(h): a safe top for a card of height h
        scene(css) {
          return K.el(this.behind, 'position:absolute;inset:-4px;' + css);
        },
        y(h, min = 0) {
          const f = this.fbox;
          return clip && f.real
            ? Math.max(min, f.chin + 45, Math.min(f.chin + 130, 1600 - h))
            : (1920 - h) / 2 - 30;
        },
        fade(t, a = 0.22, b = 0.2) {
          return K.clamp(t / a) * (1 - K.clamp((t - this.D + b) / b));
        },
        // move the cut-out person: x,y in pixels, scale from the bottom centre
        person(p = {}) {
          const k = p.sx ?? p.s ?? 1;
          if (k < 0.93) this.V.perMask = 'linear-gradient(90deg,transparent,#000 3%,#000 97%,transparent)';
          this.V.perT = `translate(${540 + (p.x || 0)}px,${1920 + (p.y || 0)}px) rotate(${p.r || 0}deg) scale(${p.sx ?? p.s ?? 1},${p.sy ?? p.s ?? 1}) translate(-540px,-1920px)`;
        },
        // put the whole shot inside a rounded window
        window(x, y, w, h, r = 40, zoom = 1) {
          this.V.win = { x, y, w, h, r, zoom };
        },
      };
      c.fbox = c0(clip, e.start + (e.end - e.start) / 2);
      c.face = c.fbox;
      live.push({ ...e, index, c, fn: null, R });
    }
    // load every font in use first, so that each effect measures its words with the right letters
    await document.fonts.ready;
    const fonts = new Set();
    for (const l of live) {
      build(l);
      for (const layer of layers(l))
        for (const n of layer.querySelectorAll('*')) {
          const s = getComputedStyle(n);
          fonts.add(s.fontStyle + ' ' + s.fontWeight + ' 40px ' + s.fontFamily);
        }
      drop(l);
    }
    await Promise.all([...fonts].map((f) => document.fonts.load(f, 'Aक').catch(() => {})));
    return { defaults: bad };
  },
  /**
   * For the film look: every paper card on screen at second t, back to front, as [name, a, b, c, d, e, f, z, alpha].
   * Cards that were not in an earlier answer are described in full in `made`. Needs FILMING, see ../film.mjs.
   */
  async cards(t) {
    const { plainCard } = await import('./paper.js');
    const told = (this.told ??= new Set()),
      made = {},
      list = [];
    await this.draw(t);
    const act = live.filter((l) => l.fn && t >= l.start - 1e-6 && t < l.end - 1e-6);
    for (const layer of [...act.map((l) => [l, l.c.behind]), ...act.map((l) => [l, l.c.front])]) {
      const [l, at] = layer;
      if (!at.filmed || +(at.style.opacity || 1) < 0.5) continue; // paper does not fade, it is there or not
      for (const q of at.filmed) {
        if (Math.abs(q.m[0] * q.m[3] - q.m[1] * q.m[2]) < 1e-5) continue;
        const name = `${l.index}.${q.card.id}`;
        if (!told.has(name)) made[name] = plainCard(q.card);
        told.add(name);
        list.push([name, ...[...q.m, q.z, q.alpha].map((v) => +v.toFixed(5))]);
      }
    }
    return { made, list };
  },
  async draw(t) {
    const i = clip
      ? o.loop
        ? Math.floor(t * clip.fps + 1e-4) % clip.n
        : K.clamp(Math.floor(t * clip.fps + 1e-4), 0, clip.n - 1)
      : 0;
    const V = view();
    let fi = i;
    const act = live.filter((l) => t >= l.start - 1e-6 && t < l.end - 1e-6);
    const pose = heldPose(act, t);
    this.same = pose !== null && pose === this.pose; // the renderer then uses the last picture again
    this.pose = pose;
    if (this.same) return act.length;
    await prepare(act, t);
    for (const l of live) {
      const on = act.includes(l);
      l.c.front.style.display = l.c.behind.style.display = l.c.under.style.display = on ? '' : 'none';
      if (on && !l.R.hold && !l.hold) {
        const w = 1 - K.clamp((t - l.end + 0.17) / 0.17);
        for (const n of [l.c.front, l.c.behind, l.c.under]) n.style.opacity = w;
      }
    }
    for (const l of act) {
      if (l.R.freeze)
        fi = K.clamp(
          Math.floor((l.start + l.R.freeze(l.c, t - l.start)) * clip?.fps || 0),
          0,
          (clip?.n || 1) - 1,
        );
    }
    const quick = this.probing, // needs() only asks what would be used, so any picture will do
      im = clip ? (quick ? GREY : await load(`/work/f/${pad(fi + 1)}.jpg`)) : null,
      ma = clip?.person && !quick ? await load(`/work/m/${pad(fi + 1)}.png`) : null;
    if (cache.size > 60)
      for (const k of [...cache.keys()].slice(0, 20))
        if (k.startsWith('/work/f') || k.startsWith('/work/m')) cache.delete(k);
    const g = $('bgc').getContext('2d'),
      q = $('per').getContext('2d');
    g.clearRect(0, 0, 1080, 1920);
    q.clearRect(0, 0, 1080, 1920);
    if (im) {
      g.drawImage(im, 0, 0, 1080, 1920);
    }
    if (ma) {
      q.globalCompositeOperation = 'source-over';
      q.drawImage(im, 0, 0, 1080, 1920);
      q.globalCompositeOperation = 'destination-in';
      q.drawImage(ma, 0, 0, 1080, 1920);
      q.globalCompositeOperation = 'source-over';
    }
    const plate = (ma && (await load('/work/plate.jpg'))) || im;
    const ctx = {
      im,
      g,
      q,
      V,
      clip,
      asked: new Set(),
      get ma() {
        this.asked.add('person');
        return ma;
      },
      /** the cut-out person as a canvas */
      get person() {
        this.asked.add('person');
        return q.canvas;
      },
      /** the empty room behind the person */
      get plate() {
        this.asked.add('plate');
        return plate;
      },
    };
    $('over').innerHTML = '';
    $('over').style.cssText = '';
    for (const l of act) {
      l.c.face = c0(clip, (fi + 0.5) / (clip?.fps || 30));
      l.c.V = V;
      l.c.ctx = ctx;
      // hand-made looks hold each pose: all of them change together, on the same tick of the film
      // ready: the effect is that many seconds along when it appears, so an opening is complete in its first frame
      const lt = Math.max(0, (l.R.steps ? K.step(t, l.R.steps) : t) - l.start) + (l.ready || 0);
      await l.fn(lt, K.clamp(lt / l.c.D), l.c);
    }
    this.last = { cutout: usesCutout(act, V, ctx), plate: ctx.asked.has('plate'), frame: fi };
    this.lastMoved = V.s !== 1 || !!V.win || !!V.perT; // the face is no longer where the clip has it
    if (this.last.cutout && clip?.person && !ma) this.missing.add(fi);
    const cam = $('cam');
    cam.style.transformOrigin = `${V.ox}px ${V.oy}px`;
    cam.style.transform =
      V.s === 1 && !V.x && !V.y && !V.r
        ? 'none'
        : `translate(${V.x}px,${V.y}px) rotate(${V.r}deg) scale(${V.s})`;
    cam.style.clipPath = 'none';
    if (V.win) {
      const w = V.win,
        s = Math.max(w.w / 1080, w.h / 1920) * w.zoom,
        lw = w.w / s,
        lh = w.h / s,
        f = c0(clip, (fi + 0.5) / (clip?.fps || 30)),
        lx = K.clamp(f.cx - lw / 2, 0, 1080 - lw),
        ly = K.clamp(f.cy + f.h * 0.12 - lh / 2, 0, 1920 - lh);
      cam.style.transformOrigin = '0 0';
      cam.style.transform = `translate(${w.x - lx * s}px,${w.y - ly * s}px) scale(${s})`;
      cam.style.clipPath = `inset(${ly}px ${1080 - lx - lw}px ${1920 - ly - lh}px ${lx}px round ${w.r / s}px)`;
    }
    cam.style.filter = V.filter + (V.blur ? ` blur(${V.blur}px)` : '') || 'none';
    $('bgc').style.filter = V.bgFilter || 'none';
    $('per').style.filter = V.perFilter || 'none';
    $('per').style.transform = V.perT || 'none';
    $('per').style.maskImage = V.perMask || 'none';
    $('per').style.clipPath = V.perClip || 'none';
    $('bgc').style.transform = V.bgT || 'none';
    $('bgc').style.opacity = 1 - V.bgHide;
    $('per').style.opacity = 1 - V.perHide;
    return act.length;
  },
};
/** A name for the picture when nothing in it moves between ticks, else null. */
function heldPose(act, t) {
  if (clip || !act.length) return null;
  const names = act.map((l) => {
    const fading = !l.R.hold && !l.hold && t > l.end - 0.18;
    return l.R.steps && !fading
      ? `${l.index}:${Math.floor(t * l.R.steps + 1e-6)}:${t <= l.start + 1e-6}`
      : null;
  });
  return names.includes(null) ? null : names.join(' ');
}
function c0(clip, t) {
  const b = clip?.faces?.[K.clamp(Math.floor(t * clip.fps), 0, clip.n - 1)];
  const f = b ? { x: b[0], y: b[1], w: b[2], h: b[3] } : { x: 360, y: 420, w: 360, h: 460 };
  f.cx = f.x + f.w / 2;
  f.cy = f.y + f.h / 2;
  f.top = Math.max(0, f.y - f.h * 0.36);
  f.chin = f.y + f.h;
  f.real = !!b;
  return f;
}
window.ready = true;
def('gallery-label', { cat: 'zz', hidden: true, desc: '', hold: true, opts: { text: '', cat: '' } }, (c) => {
  const d = K.el(
    c.front,
    `position:absolute;left:0;right:0;bottom:0;height:120px;background:#0c0d11;color:#fff;font:700 48px/120px Inter;padding:0 44px;display:flex;justify-content:space-between`,
    `<span>${c.o.text}</span><span style="opacity:.55;font-weight:500">${c.o.cat}</span>`,
  );
  return () => {};
});
