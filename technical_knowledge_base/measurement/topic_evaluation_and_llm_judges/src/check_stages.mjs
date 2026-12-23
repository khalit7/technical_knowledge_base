// The Reading tab is lesson 0 (since 2026-12-22): its seven figures are drawn, the example buttons work, the five splits are two columns
// at 1400 px; no errors, NaN, undefined or sideways scroll in Reading and Further reading at 1400 light, 920 light and 390 dark.
// The Advanced tab (the Fig. 1 stage and Fig. 2 animation) and the Judge atlas moved to Designing an eval on 2026-12-23, with their checks.
// usage (from the repo root): node technical_knowledge_base/measurement/topic_evaluation_and_llm_judges/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2] || path.resolve(here, '../.shots');
fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
const problems = [];
const tab = async (p, t) => { await p.click(`#tabs button[data-t="${t}"]`); await wait(500) };
const bad = /.{0,30}\b(NaN|Infinity)\b.{0,30}|.{0,30}\bundefined\b.{0,30}/g;
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) errs.push(m.text()) });  // the AI buddy's index cannot load from file:// (site only)
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto(file); await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto(file); await wait(400);
  const tag = `${scheme} ${width}`;
  const audit = async (where, t) => {
    const r = await p.evaluate((t, src) => { const c = document.getElementById(t).cloneNode(true); c.querySelectorAll('pre,code').forEach(x => x.remove());
      return { bad: (c.innerText || c.textContent).match(new RegExp(src, 'g')) || [], side: document.documentElement.scrollWidth > innerWidth, box: (b => b && !b.hidden ? b.textContent : '')(document.getElementById('jsErr')) } }, t, bad.source);
    if (r.bad.length) problems.push(`${tag} ${where}: ${r.bad.join(' | ')}`); if (r.side) problems.push(`${tag} ${where}: sideways scroll`); if (r.box) problems.push(`${tag} ${where}: error box ${r.box}`);
  };
  if (width === 1400) { const c = await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display)); if (c.length !== 5 || c.some(d => d !== 'grid')) problems.push(`${tag}: reading splits not two columns (${c})`) }
  for (const f of ['ev-anat', 'ev-chain', 'ev-three', 'ev-validf', 'ev-ex', 'ev-relf', 'ev-gh']) { const h = await p.$eval('#' + f, e => e.innerHTML.length); if (h < 200) problems.push(`${tag}: figure ${f} empty`) }
  for (const m of ['ffail', 'fpass']) { await p.click(`#ev-exc button[data-m="${m}"]`); await wait(100); const t = await p.$eval('#ev-ex', e => e.textContent); if (!/Word rule/.test(t)) problems.push(`${tag}: example ${m} not drawn`) }
  await p.$$eval('#t-read details', ds => ds.forEach(d => d.open = true)); await audit('reading', 't-read');
  if (width !== 920) await (await p.$('#t-read')).screenshot({ path: `${shots}/x-read-${scheme}-${width}.png` });
  await tab(p, 't-more'); await audit('t-more', 't-more');
  if (errs.length) problems.push(`${tag}: errors ${errs.join(' | ')}`);
  console.log(tag, 'done'); await p.close();
}
await b.close();
console.log('problems', problems.length); problems.forEach(x => console.log(' -', x));
process.exit(problems.length ? 1 : 0);
