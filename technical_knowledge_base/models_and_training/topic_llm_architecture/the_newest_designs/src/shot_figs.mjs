// node src/shot_figs.mjs <page index.html> <shots dir>: screenshots every figure card of the Reading tab (1400 light, 390 dark), and the Advanced
// seeds table; fails on a page error, a visible error box, sideways scroll or NaN/undefined in the tab text.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const [page, dir] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }); let bad = 0;
for (const [scheme, width] of [['light', 1400], ['dark', 390], ['light', 920]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.setViewport({ width, height: 1000 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + path.resolve(page)); await new Promise(r => setTimeout(r, 400));
  await p.click('button[data-t=t-read]'); await new Promise(r => setTimeout(r, 300));
  const cards = await p.$$('#t-read .card');
  for (let i = 0; i < cards.length; i++) { if (!(await cards[i].boundingBox())) { errs.push('card ' + i + ' not visible: ' + (await cards[i].evaluate(e => e.textContent.slice(0, 60)))); continue; } await cards[i].scrollIntoView(); await cards[i].screenshot({ path: `${dir}/card${i}-${scheme}-${width}.png` }); }
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.click(`button[data-t=${t}]`); await new Promise(r => setTimeout(r, 200));
    const txt = await p.$eval('#' + t, el => el.innerText); if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt)) errs.push(t + ' NaN/undefined');
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push(t + ' sideways');
    if (t === 't-adv') { const tb = await p.$('#nd-adv-seeds'); if (tb) await tb.screenshot({ path: `${dir}/advseeds-${scheme}-${width}.png` }); }
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, cards.length, 'cards', errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
