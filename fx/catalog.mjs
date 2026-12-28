#!/usr/bin/env node
// Lists every effect.
//   node catalog.mjs [word]        readable list, or only those that match
//   node catalog.mjs --json        full data: options with kind, limits and default
//   node catalog.mjs --write       save fx/effects.json and docs/EFFECTS.md (run after changing an effect)
import fs from 'fs';
import os from 'os';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';

const FX = path.dirname(fileURLToPath(import.meta.url));

/** Run the effect files against a small stand-in engine that only collects their descriptions. */
async function collect() {
  globalThis.window = {};
  globalThis.document = { getElementById: () => ({}), createElement: () => ({}) };
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'effects-'));
  try {
    fs.mkdirSync(tmp + '/fx');
    fs.writeFileSync(tmp + '/package.json', '{"type":"module"}');
    fs.writeFileSync(
      tmp + '/engine.js',
      'export const reg=[];export const def=(id,m)=>reg.push({id,...m,file:globalThis.effectFile});',
    );
    for (const f of fs.readdirSync(FX + '/web'))
      if (f.endsWith('.js') && f !== 'engine.js') fs.copyFileSync(`${FX}/web/${f}`, `${tmp}/${f}`);
    for (const f of fs.readdirSync(FX + '/web/fx').sort()) {
      globalThis.effectFile = 'fx/web/fx/' + f;
      fs.copyFileSync(`${FX}/web/fx/${f}`, `${tmp}/fx/${f}`);
      await import(pathToFileURL(`${tmp}/fx/${f}`).href);
    }
    const { reg } = await import(pathToFileURL(tmp + '/engine.js').href);
    return reg.filter((e) => !e.hidden);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

const { describeOption } = await import('./lib/options.mjs');
const facts = JSON.parse(fs.readFileSync(FX + '/facts.json', 'utf8'));
const effects = (await collect())
  .sort((a, b) => a.cat.localeCompare(b.cat) || a.id.localeCompare(b.id))
  .map((e) => ({
    id: e.id,
    group: e.cat,
    say: e.cue || '',
    does: e.desc,
    // kind: caption follows the words, camera changes the shot, backdrop fills the frame, graphic is the rest
    kind:
      e.kind ||
      (e.cat === 'captions' ? 'caption' : e.hold || ['punch-zoom'].includes(e.id) ? 'camera' : 'graphic'),
    needs_footage: facts.needs_footage.includes(e.id),
    uses_cutout: facts.uses_cutout.includes(e.id),
    ...(e.film ? { film: true } : {}), // can be built from real cards, see paperfilm/
    file: e.file,
    options: Object.fromEntries(
      Object.entries(e.opts || {}).map(([k, v]) => [k, describeOption(e.id, k, v)]),
    ),
  }));

function markdown() {
  const out = [
    '# Effects and caption styles',
    '',
    `${effects.length} in all. Made by \`node fx/catalog.mjs --write\`; don't edit by hand.`,
    '',
    'Search instead of reading it all: `python studio.py effects money`. Exact options with limits: `python studio.py describe tight-type`.',
    '',
    '`footage` = empty without a filmed clip. `cut-out` = uses the person cut out of the background, which takes longer to prepare.',
  ];
  let group = '';
  for (const e of effects) {
    if (e.group !== group) {
      group = e.group;
      out.push('', `## ${group[0].toUpperCase() + group.slice(1)}`, '');
      out.push('| Effect | Say this | What it does | Options | Needs |', '|---|---|---|---|---|');
    }
    const needs = [e.needs_footage && 'footage', e.uses_cutout && 'cut-out'].filter(Boolean).join(', ');
    const options = Object.keys(e.options)
      .map((k) => '`' + k + '`')
      .join(' ');
    out.push(`| \`${e.id}\` | ${e.say} | ${e.does} | ${options} | ${needs} |`);
  }
  return out.join('\n') + '\n';
}

const arg = process.argv[2];
if (arg === '--json') console.log(JSON.stringify(effects, null, 1));
else if (arg === '--write') {
  fs.writeFileSync(FX + '/effects.json', JSON.stringify(effects, null, 1) + '\n');
  fs.writeFileSync(FX + '/../docs/EFFECTS.md', markdown());
  console.log(`${effects.length} effects -> fx/effects.json, docs/EFFECTS.md`);
} else {
  const words = (arg || '').toLowerCase().split(/\s+/);
  const hits = effects.filter((e) => words.every((w) => JSON.stringify(e).toLowerCase().includes(w)));
  for (const e of hits) {
    const options = Object.entries(e.options).map(([k, o]) => `${k}=${JSON.stringify(o.default)}`);
    console.log(`${e.id.padEnd(20)} [${e.group}] ${e.does}\n${''.padEnd(20)} ${options.join('  ')}`);
  }
  if (!hits.length)
    console.log(`Nothing matches "${arg}". Try one simple word: money, list, phone, paper, number.`);
}
