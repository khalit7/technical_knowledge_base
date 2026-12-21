// node src/code/shots.mjs <page index.html> <shots dir> [id ...]: screenshot each figure card (the .card around each id) at
// 1400 px light and 390 px dark, after scrolling it into view. One browser, closed at the end.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const [page, dir, ...ids] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width] of [['light', 1400], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.setViewport({ width, height: 1000 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + path.resolve(page)); await new Promise(r => setTimeout(r, 600));
  const all = ids.length ? ids : await p.$$eval('#t-read [id^="sl-"]', es => es.filter(e => e.closest('.card') && !e.querySelector('[id^="sl-"]')).map(e => e.id));
  for (const id of all) {
    const el = await p.$('#' + id); if (!el) { errs.push('missing ' + id); continue; }
    const card = await el.evaluateHandle(e => e.closest('.card') || e);
    await card.evaluate(e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 400));
    await card.screenshot({ path: path.join(dir, `${id}-${scheme}-${width}.png`) });
  }
  console.log(scheme, width, errs.length ? errs : 'clean'); await p.close();
}
await b.close();
