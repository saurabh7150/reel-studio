#!/usr/bin/env node
// Writes down where every paper card is, for the film look. The cards are then built and lit in Blender, see paperfilm/.
//   node film.mjs plan.json cards.json 0,1,2,...      numbers of the poses, 12 a second
//
// Goes in:   a plan with paper effects only
// Comes out: {"cards": {name: {shape, colour, thick, lift}}, "poses": {number: [[name, a, b, c, d, e, f, z, alpha], ...]}}
import fs from 'fs';
import { launch } from './lib/chrome.mjs';
import { pageData, readPlan, serve } from './lib/stage.mjs';

const [planFile, out, numbers] = process.argv.slice(2);
const S = readPlan(planFile);
const { server, url } = await serve(S);
const browser = await launch();
let failed = null;
try {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', (e) => (failed ??= e.message));
  await page.addInitScript(() => (window.FILMING = true));
  await page.goto(url + '/stage.html');
  await page.waitForFunction('window.ready');
  await page.evaluate((o) => FX.init(o), pageData(S));
  const cards = {},
    poses = {};
  for (const n of numbers.split(',').map(Number)) {
    // the middle of the pose, so that things start on the nearest pose and not on the next one
    const { made, list } = await page.evaluate((t) => FX.cards(t), (n + 0.5) / 12);
    Object.assign(cards, made);
    poses[n] = list;
  }
  fs.writeFileSync(out, JSON.stringify({ cards, poses }));
} catch (e) {
  failed ??= e.message;
} finally {
  await browser.close();
  server.close();
}
if (failed) {
  console.error('STOPPED: ' + failed.split('\n')[0]);
  process.exit(1);
}
