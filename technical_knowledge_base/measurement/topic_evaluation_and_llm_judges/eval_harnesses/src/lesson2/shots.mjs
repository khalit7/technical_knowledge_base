// node <page>/src/lesson2/shots.mjs <page index.html> <shots dir>: screenshots every Reading-tab figure card at 1400 px light and
// 390 px dark, and fails on page errors, NaN/undefined in the Reading text, or sideways scroll. Run from the repo root.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const [page, dir] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
for (const [scheme, width] of [['light', 1400], ['dark', 390], ['light', 920]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 1000 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + path.resolve(page)); await new Promise(r => setTimeout(r, 600));
  const ids = await p.$$eval('#t-read .ev-fig[id]', es => es.map(e => e.id));
  for (const id of ids) {
    const card = await p.$(`#${id}`); const c = await card.evaluateHandle(e => e.closest('.card'));
    await c.evaluate(e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 150));
    if (width !== 920) await c.screenshot({ path: path.join(dir, `${id}-${scheme}-${width}.png`) });
    const empty = await card.evaluate(e => !e.querySelector('svg') && !e.textContent.trim());
    if (empty) errs.push(`${id} empty`);
  }
  const txt = await p.$eval('#t-read', e => e.innerText);
  if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt)) errs.push('NaN/undefined in Reading');
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push('sideways scroll');
  console.log(scheme, width, ids.length, 'figures', errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
