// Loads a plan and serves everything a page needs to draw it: engine, effects, fonts, frames, pictures.
import crypto from 'crypto';
import fs from 'fs';
import http from 'http';
import path from 'path';
import { fileURLToPath } from 'url';

const FX = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const FONTS = path.join(FX, 'node_modules/@fontsource');
const NICE = {
  'bebas-neue': 'Bebas Neue',
  'dm-serif-display': 'DM Serif Display',
  'press-start-2p': 'Press Start 2P',
  vt323: 'VT323',
  'jetbrains-mono': 'JetBrains Mono',
};
const RANGE = {
  devanagari: 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+25CC,U+A830-A839,U+A8E0-A8FF',
  'latin-ext': 'U+0100-02BA,U+20A0-20C0,U+1E00-1E9F',
  latin: 'U+0000-00FF,U+2000-206F,U+2122,U+2191,U+2193,U+2212',
};
const TYPES = {
  '.js': 'text/javascript',
  '.html': 'text/html',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
  '.woff2': 'font/woff2',
  '.css': 'text/css',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.wav': 'audio/wav',
  '.mp3': 'audio/mpeg',
  '.mp4': 'video/mp4',
  '.json': 'application/json',
};

/** One @font-face rule for each font file, so a page only downloads the letters it uses. */
function fontCss() {
  if (!fs.existsSync(FONTS)) throw Error('Fonts are missing. Run: python studio.py setup');
  let css = '';
  for (const folder of fs.readdirSync(FONTS)) {
    const nice =
      NICE[folder] ||
      folder
        .split('-')
        .map((s) => s[0].toUpperCase() + s.slice(1))
        .join(' ');
    for (const file of fs.readdirSync(`${FONTS}/${folder}/files`)) {
      const m = file.match(
        new RegExp(`^${folder}-(latin|latin-ext|devanagari)-(\\d+)-(normal|italic)\\.woff2$`),
      );
      if (!m) continue;
      css += `@font-face{font-family:'${nice}';font-weight:${m[2]};font-style:${m[3]};src:url(/f/${folder}/files/${file});unicode-range:${RANGE[m[1]]}}\n`;
    }
  }
  // heavy Hindi letters for the display fonts, whatever weight the style asks for
  for (const [name, folder] of [
    ['HFat', 'baloo-2'],
    ['HBold', 'mukta'],
  ])
    css += `@font-face{font-family:'${name}';font-weight:1 1000;src:url(/f/${folder}/files/${folder}-devanagari-800-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+20A8,U+25CC,U+A8E0-A8FF}\n`;
  return css;
}

const isPicture = (f) => /\.(jpe?g|png|webp)$/i.test(f);
function picturesIn(where) {
  if (!fs.existsSync(where)) throw Error(`The picture or folder "${where}" does not exist.`);
  if (!fs.statSync(where).isDirectory()) return [where];
  return fs
    .readdirSync(where)
    .sort()
    .map((x) => path.join(where, x))
    .filter(isPicture);
}

/** Read plan.json and fill in what it leaves out. Paths in a plan are relative to the plan file. */
export function readPlan(file) {
  const dir = path.dirname(path.resolve(file));
  const plan = JSON.parse(fs.readFileSync(file, 'utf8'));
  const work = plan.work ? path.resolve(dir, plan.work) : null;
  const clip = work ? JSON.parse(fs.readFileSync(path.join(work, 'clip.json'), 'utf8')) : null;
  const fps = plan.fps || clip?.fps || 30;
  const total = plan.duration || (clip ? clip.n / fps : Math.max(...plan.effects.map((e) => e.end)));
  const words =
    typeof plan.words === 'string'
      ? JSON.parse(fs.readFileSync(path.resolve(dir, plan.words), 'utf8'))
      : plan.words || [];
  for (const e of plan.effects) {
    e.start ??= 0;
    e.end ??= total;
    if (e.end <= e.start) throw Error(`${e.fx}: end must be after start`);
    // each effect gets the words whose middle falls in it, timed from its own start
    e.words ??= words
      .filter((w) => (w.s + w.e) / 2 >= e.start && (w.s + w.e) / 2 < e.end)
      .map((w) => ({ ...w, s: +(w.s - e.start).toFixed(3), e: +(w.e - e.start).toFixed(3) }));
  }
  const files = [];
  const images = {};
  for (const e of plan.effects)
    if (e.images && !images[e.images])
      images[e.images] = picturesIn(path.resolve(dir, e.images)).map((f) => '/img/' + (files.push(f) - 1));
  return { file, dir, plan, work, clip, fps, total, words, images, files };
}

export const effectModules = () =>
  fs
    .readdirSync(path.join(FX, 'web/fx'))
    .filter((x) => x.endsWith('.js'))
    .sort()
    .map((x) => '/fx/' + x);

/** What FX.init needs, for a page that draws this plan. */
export const pageData = (S, loop = false) => ({
  clip: S.clip,
  effects: S.plan.effects,
  people: S.plan.people,
  modules: effectModules(),
  images: S.images,
  loop,
});

/** Changes whenever the engine or any effect changes, so saved parts of a film are never stale. */
export function engineVersion() {
  const h = crypto.createHash('sha1');
  for (const d of ['web', 'web/fx'])
    for (const f of fs.readdirSync(path.join(FX, d)).sort())
      if (/\.(js|html)$/.test(f)) h.update(f).update(fs.readFileSync(path.join(FX, d, f)));
  return h.digest('hex').slice(0, 12);
}

/** Local web server for one plan. extra(url, req, res) may answer first; it returns true when it did. */
export async function serve(S, extra = null, port = 0) {
  const css = fontCss();
  const under = (base, rest) => {
    const f = path.normalize(path.join(base, rest));
    return f.startsWith(path.normalize(base)) ? f : null; // never outside its folder
  };
  const find = (u) => {
    if (u.startsWith('/work/')) return S.work && under(S.work, u.slice(6));
    if (u.startsWith('/f/')) return under(FONTS, u.slice(3));
    if (u.startsWith('/img/')) return S.files[+u.slice(5)];
    if (u.startsWith('/three-addons/')) return under(FX + '/node_modules/three/examples/jsm', u.slice(14));
    if (u.startsWith('/three/')) return under(FX + '/node_modules/three/build', u.slice(7));
    return under(FX + '/web', u.slice(1));
  };
  const server = http.createServer(async (req, res) => {
    const u = decodeURIComponent(req.url.split('?')[0]);
    if (extra && (await extra(u, req, res))) return;
    if (u === '/fonts.css') {
      res.setHeader('content-type', 'text/css');
      return res.end(css);
    }
    const f = find(u);
    fs.readFile(f || '', (err, body) => {
      if (err) {
        res.statusCode = 404;
        return res.end();
      }
      res.setHeader('content-type', TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream');
      res.setHeader('cache-control', 'max-age=999');
      res.end(body);
    });
  });
  await new Promise((ok) => server.listen(port, '127.0.0.1', ok));
  return { server, url: `http://127.0.0.1:${server.address().port}` };
}
