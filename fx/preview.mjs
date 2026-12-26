// Preview server: node preview.mjs plan.json --python PATH [--port 8770]
// Shows the reel in the browser and saves changes to plan.json and its words file. Started by editor/preview.py.
import { spawn } from 'child_process';
import fs from 'fs';
import os from 'os';
import path from 'path';
import { fileURLToPath } from 'url';
import { pageData, readPlan, serve } from './lib/stage.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const flag = (name, other) => (args.includes('--' + name) ? args[args.indexOf('--' + name) + 1] : other);
const file = path.resolve(args[0]);
const project = path.dirname(file);
const python = flag('python', 'python3');
const read = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));
const EFFECTS = new Map(read(path.join(HERE, 'effects.json')).map((e) => [e.id, e]));
const PAGES = { '/': 'index.html', '/preview/style.css': 'style.css', '/preview/app.js': 'app.js' };
const KIND = { html: 'text/html', css: 'text/css', js: 'text/javascript' };
let checks = [];
let job = null; // the film being drawn

/** Run core/film.py and give back what it reports. */
function film(what) {
  const result = path.join(os.tmpdir(), `studio-${process.pid}-${Date.now()}.json`);
  const child = spawn(python, [path.join(HERE, '../core/film.py'), what, project], {
    env: { ...process.env, STUDIO_RESULT: result, PYTHONIOENCODING: 'utf-8' },
    stdio: ['ignore', 'ignore', 'inherit'],
  });
  return new Promise((ok) =>
    child.on('close', () => {
      const answer = fs.existsSync(result)
        ? read(result)
        : { ok: false, error: 'It stopped without a report' };
      fs.rmSync(result, { force: true });
      ok(answer);
    }),
  );
}
const body = (req) =>
  new Promise((ok, no) => {
    let text = '';
    req.on('data', (d) => {
      text += d;
      if (text.length > 2e7) no(Error('too much'));
    });
    req.on('end', () => ok(JSON.parse(text || '{}')));
  });
const wordsFile = (plan) => (typeof plan.words === 'string' ? path.resolve(project, plan.words) : null);

const ROUTES = {
  'GET plan'() {
    const S = readPlan(file);
    const plan = read(file);
    for (const e of plan.effects) {
      e.start ??= 0;
      e.end ??= S.total;
    }
    const used = Object.fromEntries(plan.effects.map((e) => [e.fx, EFFECTS.get(e.fx)]));
    const { effects, ...page } = pageData(S);
    return {
      name: path.basename(project),
      plan,
      words: S.words,
      total: S.total,
      effects: used,
      page,
      problems: checks,
    };
  },
  async 'POST save'(req) {
    const { effects, words } = await body(req);
    if (!Array.isArray(effects) || !Array.isArray(words)) throw Error('nothing to save');
    const plan = read(file);
    const first = path.join(project, 'plan-before.json');
    if (!fs.existsSync(first)) fs.copyFileSync(file, first); // the version before the first change
    plan.effects = effects;
    const f = wordsFile(plan);
    if (f) fs.writeFileSync(f, JSON.stringify(words));
    else if (words.length) plan.words = words;
    fs.writeFileSync(file, JSON.stringify(plan, null, 1));
    checks = (await film('validate')).problems || [];
    await film('sound');
    return { problems: checks };
  },
  async 'POST render'() {
    if (job?.running) return job;
    job = { running: true, began: Date.now() };
    film('render').then((r) => {
      const failed = (r.checks || []).filter((c) => !c.ok).map((c) => `${c.name} ${c.value}`);
      job = { running: false, ok: r.ok, file: r.files?.film, message: r.ok ? 'The film is ready' : r.error || 'Look at: ' + failed.join(', ') };
    }); // prettier-ignore
    return job;
  },
  'GET render': () =>
    job ? { ...job, seconds: Math.round((Date.now() - job.began) / 1000) } : { running: false },
};
function send(res, f, type) {
  if (!f || !fs.existsSync(f)) {
    res.statusCode = 404;
    return res.end('{}');
  }
  res.setHeader('content-type', type);
  res.setHeader('cache-control', 'no-store');
  fs.createReadStream(f).pipe(res);
}

const S = readPlan(file);
const { server, url } = await serve(
  S,
  async (u, req, res) => {
    // only this computer's own page may talk to the server
    if (!/^(127\.0\.0\.1|localhost)(:\d+)?$/.test(req.headers.host || '')) {
      res.statusCode = 403;
      res.end();
      return true;
    }
    if (PAGES[u]) {
      send(res, path.join(HERE, 'preview', PAGES[u]), KIND[PAGES[u].split('.')[1]]);
      return true;
    }
    if (!u.startsWith('/api/')) return false;
    if (u === '/api/sound') {
      const plan = read(file);
      const own = plan.audio && path.resolve(project, plan.audio);
      send(res, own && fs.existsSync(own) ? own : S.clip?.src, 'audio/wav');
      return true;
    }
    if (u === '/api/film') {
      send(res, path.join(project, 'reel.mp4'), 'video/mp4');
      return true;
    }
    res.setHeader('content-type', 'application/json');
    try {
      const route = ROUTES[`${req.method} ${u.slice(5)}`];
      if (!route) throw Error('no such page');
      if (req.method === 'POST' && req.headers['x-studio'] !== '1') throw Error('not allowed');
      res.end(JSON.stringify(await route(req)));
    } catch (e) {
      res.statusCode = 400;
      res.end(JSON.stringify({ error: e.message }));
    }
    return true;
  },
  +flag('port', 8770),
).catch(async (e) => {
  if (e.code !== 'EADDRINUSE') throw e;
  console.error(`Port ${flag('port', 8770)} is busy; try --port 8771`);
  process.exit(1);
});
checks = (await film('validate')).problems || [];
console.log(`PREVIEW ${url}`);
