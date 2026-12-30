#!/usr/bin/env node
// Draws a plan. Usually started through `python studio.py render`, which also checks the plan and makes missing cut-outs.
//   node render.mjs plan.json film.mp4                    the film
//   node render.mjs plan.json folder/ --still 1.2,3.4     pictures only
//   node render.mjs plan.json --needs                     which frames need the person cut out (JSON)
//   node render.mjs plan.json --layout                    where the words of each effect sit (JSON)
//   node render.mjs - --speed                             time this computer with and without its graphics card (JSON)
// Options: --scale 0.5  --jobs 4  --crf 17  --preset medium  --gpu on|off  --fresh  --loop
//
// The film is drawn in parts of two seconds. Each part is saved under a name made from everything that is in it,
// so a second run after a small change, or after a stop, only draws the parts that differ.
import { execFileSync, spawn } from 'child_process';
import crypto from 'crypto';
import fs from 'fs';
import os from 'os';
import path from 'path';
import { cardName, launch, settings } from './lib/chrome.mjs';
import { engineVersion, pageData, readPlan, serve } from './lib/stage.mjs';

const args = process.argv.slice(2);
const has = (name) => args.includes('--' + name);
const flag = (name, otherwise) => {
  const i = args.indexOf('--' + name);
  return i < 0 ? otherwise : args[i + 1];
};
const [planFile, second] = args;
const out = second && !second.startsWith('--') ? second : null;
const PART = 60; // frames in one part
const SIZE = { x: 0, y: 0, width: 1080, height: 1920 };
const say = (s) => process.stderr.write(s);

/** What is known about each effect: options, and whether it needs footage. */
const EFFECTS = new Map(
  JSON.parse(fs.readFileSync(new URL('./effects.json', import.meta.url), 'utf8')).map((e) => [e.id, e]),
);

/** Open a page with the plan loaded. The first one also reports sample text that was never replaced. */
let warned = false;
async function openPage(browser, url, S, scale) {
  const context = await browser.newContext({
    viewport: { width: 1080, height: 1920 },
    deviceScaleFactor: scale,
  });
  const page = await context.newPage();
  page.on('pageerror', (e) => console.error('PAGE', e.message));
  page.on('console', (m) => m.type() === 'error' && !/404/.test(m.text()) && console.error('PAGE', m.text()));
  await page.goto(url + '/stage.html');
  await page.waitForFunction('window.ready');
  const r = await page.evaluate((o) => FX.init(o), pageData(S, has('loop')));
  if (!warned && r.defaults.length)
    console.error('SAMPLE TEXT STILL IN USE (replace before publishing): ' + r.defaults.join(' ; '));
  warned = true;
  page.scale = scale;
  page.session = await context.newCDPSession(page);
  return page;
}

/** One frame as JPEG bytes. */
async function picture(page, t, quality = 96) {
  const same = await page.evaluate(async (t) => (await FX.draw(t), FX.same), t);
  if (same && page.shot) return page.shot;
  const shot = await page.session.send('Page.captureScreenshot', {
    format: 'jpeg',
    quality,
    optimizeForSpeed: true,
    clip: { ...SIZE, scale: page.scale }, // without this the picture is always full size
  });
  return (page.shot = Buffer.from(shot.data, 'base64'));
}

async function stills(S, url, browser, scale) {
  fs.mkdirSync(out, { recursive: true });
  const page = await openPage(browser, url, S, scale);
  for (const t of flag('still').split(',').map(Number)) {
    await page.evaluate((t) => FX.draw(t), t);
    await page.screenshot({
      clip: SIZE,
      path: path.join(out, `t${t.toFixed(2)}.jpg`),
      type: 'jpeg',
      quality: 92,
    });
  }
  await reportMissing([page]);
}

async function reportMissing(pages) {
  const missing = new Set();
  for (const p of pages) for (const f of await p.evaluate(() => [...FX.missing])) missing.add(f);
  if (missing.size)
    console.error(
      `CUT-OUT MISSING on ${missing.size} frames: use "python studio.py render", which makes the cut-outs an effect needs`,
    );
}

/** A name for one part that changes when anything visible in it changes. */
function partName(S, from, to, look) {
  const a = from / S.fps;
  const b = to / S.fps;
  const effects = S.plan.effects.filter((e) => e.start < b && e.end > a);
  const time = (f) => (fs.existsSync(f) ? fs.statSync(f).mtimeMs : 0);
  const footage = S.clip && [
    S.clip.src,
    S.clip.start,
    S.clip.person,
    time(path.join(S.work, 'clip.json')),
    // a cut-out that is made later must refresh the parts that use it
    Array.from({ length: to - from }, (_, i) =>
      time(path.join(S.work, 'm', String(from + i + 1).padStart(5, '0') + '.png')) ? 1 : 0,
    ).join(''),
  ];
  const pictures = effects.flatMap((e) => (e.images ? S.images[e.images] : []));
  const files = pictures.map((u) => S.files[+u.slice(5)]).map((f) => [f, time(f)]);
  return crypto
    .createHash('sha1')
    .update(JSON.stringify([look, from, to, S.fps, effects, footage, files, S.plan.people]))
    .digest('hex')
    .slice(0, 16);
}

/** ffmpeg that turns JPEG pictures on its input into one part of the film. */
function encoder(S, file) {
  const colour = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'];
  const ff = spawn(
    'ffmpeg',
    [
      ...['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(S.fps), '-i', '-'],
      ...['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', ...colour],
      ...['-c:v', 'libx264', '-preset', flag('preset', 'medium'), '-crf', flag('crf', '17')],
      ...['-threads', '2', '-video_track_timescale', '90000', '-f', 'mp4', file],
    ],
    { stdio: ['pipe', 'inherit', 'inherit'] },
  );
  ff.stdin.on('error', () => {});
  const closed = new Promise((ok, no) => {
    ff.on('error', no);
    ff.on('close', (code) => (code ? no(Error('ffmpeg stopped with code ' + code)) : ok()));
  });
  return {
    async add(bytes) {
      if (!ff.stdin.write(bytes))
        await Promise.race([new Promise((ok) => ff.stdin.once('drain', ok)), closed]);
    },
    async finish() {
      ff.stdin.end();
      await closed;
    },
  };
}

/** Sound for the film: the plan's own file, or the sound of the clip. */
function soundArgs(S) {
  const src = S.plan.audio ? path.resolve(S.dir, S.plan.audio) : S.clip?.src;
  if (!src || !fs.existsSync(src)) return null;
  const streams = execFileSync('ffprobe', [
    ...['-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', src],
  ]);
  if (!streams.toString().trim()) return null;
  return [...(S.plan.audio ? [] : ['-ss', String(S.clip.start || 0)]), '-i', src];
}

async function film(S, url, browser, scale, jobs) {
  const count = Math.round(S.total * S.fps);
  const cache = path.join(path.dirname(path.resolve(out)), '.parts');
  fs.mkdirSync(cache, { recursive: true });
  const look = [engineVersion(), scale, flag('crf', '17'), flag('preset', 'medium'), has('loop')];
  const parts = [];
  for (let from = 0; from < count; from += PART) {
    const to = Math.min(count, from + PART);
    parts.push({ from, to, file: path.join(cache, partName(S, from, to, look) + '.mp4') });
  }
  if (has('fresh')) for (const p of parts) fs.rmSync(p.file, { force: true });
  const todo = parts.filter((p) => !fs.existsSync(p.file));
  let done = count - todo.reduce((n, p) => n + p.to - p.from, 0);
  if (done) say(`${done} of ${count} frames are saved from before\n`);
  const pages = [];
  const queue = [...todo];
  async function work() {
    let page;
    while (queue.length) {
      const part = queue.shift();
      for (let attempt = 1; ; attempt++) {
        try {
          if (!page) pages.push((page = await openPage(browser, url, S, scale)));
          const half = part.file + '.part';
          const enc = encoder(S, half);
          for (let i = part.from; i < part.to; i++) await enc.add(await picture(page, i / S.fps));
          await enc.finish();
          fs.renameSync(half, part.file); // only whole parts get their final name
          break;
        } catch (e) {
          if (attempt > 1) throw e;
          say(`\ntrying frames ${part.from} to ${part.to} again: ${e.message.split('\n')[0]}\n`);
          if (page) pages.splice(pages.indexOf(page), 1);
          page = null;
        }
      }
      done += part.to - part.from;
      if (process.stderr.isTTY) say(`\r${done}/${count}`);
    }
  }
  await Promise.all(Array.from({ length: Math.min(jobs, queue.length) }, work));
  await reportMissing(pages);

  // join the parts without encoding again, and add the sound
  const list = path.join(cache, 'list.txt');
  fs.writeFileSync(list, parts.map((p) => `file '${path.basename(p.file)}'\n`).join(''));
  const sound = soundArgs(S);
  execFileSync(
    'ffmpeg',
    [
      ...['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, ...(sound || [])],
      ...(sound ? ['-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '320k'] : ['-map', '0:v']),
      ...['-c:v', 'copy', '-t', String(count / S.fps), '-movflags', '+faststart', out],
    ],
    { stdio: 'inherit' },
  );
  // keep only the parts of this version
  const keep = new Set([...parts.map((p) => path.basename(p.file)), 'list.txt']);
  for (const f of fs.readdirSync(cache))
    if (!keep.has(f) && /^[0-9a-f]{16}\.mp4(\.part)?$/.test(f)) fs.rmSync(path.join(cache, f));
  say(`${process.stderr.isTTY ? '\r' : ''}${count} frames -> ${out}\n`);
}

/** Time a typical busy scene in several ways and return the fastest. */
async function speedTest() {
  const effects = [
    { fx: 'glass-pill', start: 0, end: 9 },
    { fx: 'golden-slam', start: 0, end: 9 },
    { fx: 'cap-basic', start: 0, end: 9, words: [{ w: 'speed', s: 0, e: 9 }] },
  ];
  const S = { plan: { effects }, clip: null, work: null, images: {}, files: [], fps: 30, total: 9, dir: '.' };
  warned = true;
  const { server, url } = await serve(S);
  const results = [];
  for (const gpu of [false, true]) {
    const browser = await launch({ gpu });
    const card = await cardName(browser);
    if (gpu && /swiftshader|software|llvmpipe|basic render/i.test(card)) {
      await browser.close();
      continue; // same as the first test
    }
    for (const jobs of [2, 4, 6, 8].filter((n) => n <= Math.max(2, os.cpus().length))) {
      const pages = await Promise.all(Array.from({ length: jobs }, () => openPage(browser, url, S, 1)));
      const t0 = performance.now();
      let next = 0;
      await Promise.all(
        pages.map(async (p) => {
          while (next < 48) await picture(p, next++ / 30);
        }),
      );
      results.push({ gpu, card, jobs, fps: +(48000 / (performance.now() - t0)).toFixed(1) });
      for (const p of pages) await p.context().close();
    }
    await browser.close();
  }
  server.close();
  console.log(JSON.stringify({ best: results.reduce((a, b) => (b.fps > a.fps ? b : a)), results }));
}

async function main() {
  if (has('speed')) return speedTest();
  const S = readPlan(planFile);
  for (const e of S.plan.effects)
    if (!S.clip && EFFECTS.get(e.fx)?.needs_footage && !e.images)
      console.error(`NEEDS A CLIP: ${e.fx} works on filmed footage; without it the frame is mostly empty`);
  const gpu = flag('gpu', null);
  const { server, url } = await serve(S);
  const browser = await launch(gpu ? { gpu: gpu === 'on' } : {});
  try {
    const scale = +flag('scale', 1);
    if (has('needs')) {
      warned = true;
      const page = await openPage(browser, url, S, 0.25);
      const needs = await page.evaluate(([total, fps]) => FX.needs(total, fps), [S.total, S.fps]);
      console.log(JSON.stringify(needs));
    } else if (has('layout')) {
      warned = true;
      const page = await openPage(browser, url, S, 0.25);
      console.log(JSON.stringify(await page.evaluate(() => FX.layout())));
    } else if (flag('still', null)) await stills(S, url, browser, scale);
    else {
      const jobs = +flag('jobs', settings().jobs || Math.min(4, os.cpus().length));
      await film(S, url, browser, scale, jobs);
    }
  } finally {
    await browser.close();
    server.close();
  }
}

main().then(
  () => process.exit(0),
  (e) => {
    console.error('STOPPED: ' + (e.message || e).split('\n')[0]);
    process.exit(1);
  },
);
