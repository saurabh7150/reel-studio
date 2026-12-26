#!/usr/bin/env node
// One still of each effect you name, on one sheet, to choose by eye.
//   node sheet.mjs PROJECT/work|- out.jpg id[@seconds],id... [words.json]
// "-" draws without footage. A whole group can be named too: statement, money, captions, hook ...
import fs from 'fs';
import os from 'os';
import path from 'path';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const EACH = 3; // seconds given to an effect
const [work, out, ids, wordsFile] = process.argv.slice(2);

function stop(message) {
  console.error('STOPPED: ' + message);
  if (process.env.STUDIO_RESULT)
    fs.writeFileSync(process.env.STUDIO_RESULT, JSON.stringify({ ok: false, error: message }));
  process.exit(2);
}
if (!ids) stop('usage: studio.py sheet PROJECT/work|- out.jpg effect[@seconds],effect,...');

const known = JSON.parse(fs.readFileSync(path.join(HERE, 'effects.json'), 'utf8'));
const list = ids.split(',').flatMap((x) => {
  const [id, at] = x.trim().split('@');
  if (known.some((e) => e.id === id)) return [{ id, at: +at || 1.9 }];
  const group = known.filter((e) => e.group === id || e.kind === id);
  if (!group.length) stop(`No effect or group called "${id}"`);
  return group.map((e) => ({ id: e.id, at: 1.9 }));
});
const words = wordsFile
  ? JSON.parse(fs.readFileSync(wordsFile, 'utf8'))
  : 'Yeh *idea* aaj se kaam karega'.split(' ').map((w, i) => ({ w, s: i * 0.3, e: i * 0.3 + 0.27 }));

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'sheet-'));
try {
  const plan = {
    ...(work === '-' ? {} : { work: path.resolve(work) }),
    duration: list.length * EACH,
    effects: list.map((e, i) => ({ fx: e.id, start: i * EACH, end: (i + 1) * EACH, words })),
  };
  fs.writeFileSync(path.join(tmp, 'plan.json'), JSON.stringify(plan));
  const times = list.map((e, i) => (i * EACH + Math.min(e.at, EACH - 0.05)).toFixed(2));
  const render = [path.join(HERE, 'render.mjs'), path.join(tmp, 'plan.json'), tmp];
  execFileSync('node', [...render, '--still', times.join(','), '--scale', '.35'], { stdio: 'inherit' });
  const across = Math.min(8, list.length);
  const place = times.map((_, i) => `${(i % across) * 384}_${Math.floor(i / across) * 680}`).join('|');
  const join =
    times.map((_, i) => `[${i}]`).join('') + `xstack=inputs=${times.length}:layout=${place}:fill=white`;
  const inputs = times.flatMap((t) => ['-i', path.join(tmp, `t${t}.jpg`)]);
  execFileSync('ffmpeg', [
    '-v',
    'error',
    '-y',
    ...inputs,
    '-filter_complex',
    times.length > 1 ? join : 'null',
    out,
  ]);
} finally {
  fs.rmSync(tmp, { recursive: true, force: true });
}
console.log(`${out}: ${list.map((e) => e.id).join(', ')} (left to right, 8 in a row)`);
if (process.env.STUDIO_RESULT)
  fs.writeFileSync(
    process.env.STUDIO_RESULT,
    JSON.stringify({ ok: true, files: { sheet: out }, order: list.map((e) => e.id) }),
  );
