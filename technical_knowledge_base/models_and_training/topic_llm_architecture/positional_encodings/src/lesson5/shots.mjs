// node src/lesson5/shots.mjs <page index.html> <shots dir>: the lesson's figures at 1400 light and 390 dark, the RoPE stepper at every step,
// page errors, NaN/undefined in the Reading tab, sideways scroll. Puppeteer from html_utils.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const [page, dir] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
const ids = ['l5-pair', 'l5-probe', 'l5-clock', 'l5-alibi-fig', 'l5-loss', 'l5-robin', 'l5-gshare', 'l5-heads'];
for (const [scheme, width] of [['light', 1400], ['dark', 390], ['light', 920]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.setViewport({ width, height: 1000 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + path.resolve(page)); await p.click('button[data-t=t-read]'); await new Promise(r => setTimeout(r, 400));
  for (const id of ids) { const e = await p.$('#' + id); if (!e) { errs.push('missing ' + id); continue; } await e.evaluate(x => x.closest('.card').scrollIntoView()); await new Promise(r => setTimeout(r, 150)); const c = await e.evaluate(x => x.closest('.card')); await (await e.evaluateHandle(x => x.closest('.card'))).screenshot({ path: `${dir}/${id}-${scheme}-${width}.png` }); }
  for (let i = 0; i < 5; i++) { await p.evaluate(i => document.querySelectorAll('#sx-l5-rope li')[i].click(), i); await new Promise(r => setTimeout(r, 200)); if (width !== 920) await (await p.$('#l5-rope-card')).screenshot({ path: `${dir}/rope-${i}-${scheme}-${width}.png` }); }
  for (const t of ['t-adv', 't-spec', 't-more', 't-read']) { await p.click(`button[data-t=${t}]`); await new Promise(r => setTimeout(r, 300)); }
  const bad = await p.$eval('#t-read', el => /\bNaN\b|\bundefined\b|\bInfinity\b/.test(el.innerText));
  const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent);
  console.log(scheme, width, errs, bad ? 'NaN/undefined' : '', side ? 'SIDEWAYS' : '', box);
  await p.close();
}
await b.close();
