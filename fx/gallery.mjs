#!/usr/bin/env node
// node gallery.mjs workdir out.mp4 [seconds each] : one labelled film of every effect
import fs from 'fs';
import { execFileSync } from 'child_process';
import path from 'path';
import { fileURLToPath } from 'url';
const H = path.dirname(fileURLToPath(import.meta.url)),
  [w, out, sec = '2'] = process.argv.slice(2),
  D = +sec;
const L = JSON.parse(execFileSync('node', [H + '/catalog.mjs', '--json'], { maxBuffer: 1e8 }));
const P = path.join(path.dirname(path.resolve(out)), '.gallery.json'),
  words = 'Aapka phone roz ek *reel* bana sakta hai, bina crew ke. Bas *20* minute, aur *idea* aapka'
    .split(' ')
    .map((x, i) => ({ w: x, s: 0.05 + i * 0.26, e: 0.28 + i * 0.26 }));
fs.writeFileSync(
  P,
  JSON.stringify({
    work: path.resolve(w),
    duration: L.length * D,
    audio: 'none',
    effects: L.flatMap((e, i) => [
      { fx: e.id, start: i * D, end: i * D + D, words },
      {
        fx: 'gallery-label',
        start: i * D,
        end: i * D + D,
        opts: { text: e.id, cat: `${i + 1} · ${e.group}` },
      },
    ]),
  }),
);
execFileSync('node', [H + '/render.mjs', P, out, '--scale', '.5', '--loop', '--crf', '23'], {
  stdio: 'inherit',
});
fs.unlinkSync(P);
