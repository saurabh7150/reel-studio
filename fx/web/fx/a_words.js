import { def } from '../engine.js';
import * as K from '../kit.js';
const { el, put, pr, abs, F, fit, esc, list, clamp, lerp, count, glass } = K;
def(
  'big-number-behind',
  {
    cat: 'number',
    cue: 'a number',
    desc: 'Huge number behind the head, its word under the chin',
    opts: { num: '100K', text: 'in one month', color: '#ffffff', font: 'tall' },
  },
  (c) => {
    const f = c.face;
    const n = el(
      c.behind,
      abs(0, Math.max(150, f.top - 330), 1080) +
        `text-align:center;font:400 600px ${F[c.o.font]};line-height:1;color:${c.o.color};white-space:nowrap;text-shadow:0 24px 70px rgba(0,0,0,.35)`,
      c.o.num,
    );
    fit(n, 1010);
    const w = el(
      c.front,
      abs(90, Math.min(1440, f.chin + 250), 900) +
        `text-align:center;font:italic 400 128px ${F.ital};color:#fff;text-shadow:0 6px 40px rgba(0,0,0,.6)`,
      esc(c.o.text),
    );
    fit(w, 900);
    return (t) => {
      n.textContent = count(c.o.num, pr(t, 0.05, 0.9));
      put(n, {
        y: lerp(200, 0, pr(t, 0, 0.45, 'out5')),
        s: lerp(0.8, 1, pr(t, 0, 0.45, 'back')) + t * 0.012,
        o: pr(t, 0, 0.15),
      });
      put(w, { y: lerp(60, 0, pr(t, 0.45, 0.8)), o: pr(t, 0.45, 0.7) });
    };
  },
);
def(
  'zoom-hold',
  {
    cat: 'camera',
    cue: 'on a cut',
    hold: true,
    desc: 'Holds a closer framing on the face for a stretch, with a slow push',
    opts: { zoom: '1.12', push: '0.03' },
  },
  (c) => (t) => {
    const f = c.fbox,
      z = +c.o.zoom + (+c.o.push * t) / c.D;
    c.V.s *= z;
    c.V.ox = f.cx;
    c.V.oy = f.cy;
  },
);
const GR = {
  clean: 'contrast(1.04) saturate(1.05)',
  warm: 'sepia(.16) saturate(1.14) contrast(1.04)',
  cool: 'saturate(.9) hue-rotate(-6deg) contrast(1.06)',
  moody: 'contrast(1.14) brightness(.86) saturate(.82)',
  mono: 'grayscale(1) contrast(1.12)',
  soft: 'contrast(.94) brightness(1.06) saturate(.94)',
  film: 'contrast(1.08) saturate(.78) sepia(.14) brightness(.97)',
  vivid: 'saturate(1.35) contrast(1.06)',
};
def(
  'grade',
  {
    cat: 'camera',
    cue: 'whole reel',
    hold: true,
    desc: 'Colour look: clean, warm, cool, moody, mono, soft, film, vivid. Add grain 0 to 1',
    opts: { look: 'clean', grain: '0', vignette: '0' },
  },
  (c) => {
    const g = +c.o.grain
      ? el(
          c.front,
          `position:absolute;inset:0;background:${K.tex('grain')};mix-blend-mode:overlay;opacity:${c.o.grain}`,
        )
      : null;
    +c.o.vignette &&
      el(
        c.front,
        `position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 52%,rgba(0,0,0,${c.o.vignette}) 100%)`,
      );
    return (t) => {
      c.V.filter = (GR[c.o.look] || '') + ' ' + (c.V.filter || '');
      if (g)
        g.style.backgroundPosition = `${(Math.floor(t * 15) * 137) % 512}px ${(Math.floor(t * 15) * 91) % 512}px`;
    };
  },
);
