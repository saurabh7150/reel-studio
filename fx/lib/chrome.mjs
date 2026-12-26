// Finds Chrome and starts it, with the graphics card when that works and is faster on this computer.
import { chromium } from 'playwright-core';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');

/** Machine settings written by `studio.py speed`: {gpu: true|false, jobs: 4}. */
export function settings() {
  try {
    return JSON.parse(fs.readFileSync(path.join(ROOT, '.studio.json'), 'utf8'));
  } catch {
    return {};
  }
}

export function chromePath() {
  const local = process.env.LOCALAPPDATA || '';
  const places = [
    process.env.CHROME,
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    local && path.join(local, 'Google/Chrome/Application/chrome.exe'),
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  ];
  const found = places.filter(Boolean).find((p) => fs.existsSync(p));
  if (!found) throw Error('Google Chrome was not found. Install it, or set CHROME to its full path.');
  return found;
}

const SOFTWARE = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const HARDWARE = ['--enable-gpu', '--ignore-gpu-blocklist'];
const ALWAYS = ['--no-sandbox', '--force-color-profile=srgb', '--disable-lcd-text'];

/** Start Chrome. gpu: true or false; left out, the choice saved by `studio.py speed` is used. */
export async function launch({ gpu = settings().gpu === true } = {}) {
  const executablePath = chromePath();
  if (gpu) {
    try {
      const b = await chromium.launch({ executablePath, args: [...ALWAYS, ...HARDWARE] });
      if (!/swiftshader|llvmpipe|software|basic render/i.test(await cardName(b))) return b;
      await b.close();
    } catch {
      // no usable graphics card: draw in software
    }
  }
  return chromium.launch({ executablePath, args: [...ALWAYS, ...SOFTWARE] });
}

/** Name of what draws the pictures, such as "ANGLE (Intel, ...)" or "SwiftShader". */
export async function cardName(browser) {
  const page = await browser.newPage();
  const name = await page.evaluate(() => {
    const g = document.createElement('canvas').getContext('webgl');
    if (!g) return 'software (no WebGL)';
    const x = g.getExtension('WEBGL_debug_renderer_info');
    return String(g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER));
  });
  await page.close();
  return name;
}
