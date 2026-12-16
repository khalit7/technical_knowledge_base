// check_page.mjs: lesson 1's own checks (build/checks.md, section 2). Run from the repo root:
//   node technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/the_training_step/src/check_page.mjs <page index.html> <shots dir outside the repo>
// Per scheme and width: no page or console error, no visible #jsErr, no sideways scroll, no NaN/undefined/Infinity in any tab;
// every figure drawn (non-empty); the whole-step stepper plays by itself once in view, its list has one item per step,
// it reaches its last step; under reduced motion it does not move by itself. Screenshots of every split section.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page = process.argv[2], dir = process.argv[3];
if (!page || !dir) { console.error('usage: check_page.mjs <index.html> <shots dir>'); process.exit(2); }
fs.mkdirSync(dir, { recursive: true });
const FIGS = ['ts-f2', 'ts-f2m', 'ts-f3', 'ts-f4', 'ts-f5', 'ts-f6', 'ts-f7', 'ts-f8', 'ts-pipe'];
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
for (const [scheme, width, rm] of [['dark', 390, false], ['light', 920, false], ['light', 1400, false], ['light', 1400, true]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json/.test(m.text()) && errs.push(m.text()));   // the buddy's search index is fetched only on the site
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto('file://' + path.resolve(page)); await p.$eval('#tabs button[data-t="t-read"]', x => x.click()); await new Promise(r => setTimeout(r, 400));   // the page remembers the last tab
  for (const id of FIGS) { const n = await p.$eval('#' + id, e => e.innerHTML.length).catch(() => 0); if (n < 200) errs.push('figure empty: ' + id); }
  // the stepper
  const card = await p.$('#ts-all-card'); await card.evaluate(e => e.scrollIntoView({ block: 'center' }));
  await new Promise(r => setTimeout(r, 2200));
  const playing = await p.$eval('#ts-all-ctl-p', e => e.textContent);
  if (!rm && !/Pause/.test(playing)) errs.push('stepper did not autoplay: ' + playing);
  if (rm && /Pause/.test(playing)) errs.push('stepper moved under reduced motion');
  const items = await p.$$eval('#sx-all li', l => l.length); const max = await p.$eval('#ts-all-ctl-s', e => +e.max);
  if (items !== max + 1) errs.push(`stepper list ${items} items, ${max + 1} steps`);
  for (let i = 0; i < max; i++) await p.$eval('#ts-all-ctl-f', x => x.click());
  const cap = await p.$eval('#ts-all-cap', e => e.textContent); if (!/^8 of 8/.test(cap)) errs.push('stepper did not reach the last step: ' + cap);
  if (!rm) { // screenshots: each split section, mid-step for the stepper
    await p.$eval('#sx-all li:nth-child(4)', x => x.click());
    const secs = await p.$$('#t-read .s3sp');
    for (let i = 0; i < secs.length; i++) { await secs[i].evaluate(e => e.scrollIntoView()); await new Promise(r => setTimeout(r, 150)); try { await secs[i].screenshot({ path: path.join(dir, `read-${scheme}-${width}-${i + 1}.png`) }); } catch (e) { errs.push('section ' + (i + 1) + ' not visible: ' + e.message); } }
    const s = await p.$('#ts-sum'); try { await s.screenshot({ path: path.join(dir, `read-${scheme}-${width}-summary.png`) }); } catch (e) { errs.push('summary not visible: ' + e.message); }
  }
  for (const t of await p.$$eval('#tabs button[data-t^="t-"]', bs => bs.map(x => x.dataset.t))) {
    await p.$eval(`button[data-t=${t}]`, x => x.click()); await new Promise(r => setTimeout(r, 200));
    for (const sel of await p.$$eval('#' + t + ' details', d => d.map((_, i) => i))) await p.$$eval('#' + t + ' details', (d, i) => { d[i].open = true }, sel);
    const txt = await p.$eval('#' + t, el => el.innerText);
    if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt)) errs.push(`${t}: NaN/undefined/Infinity`);
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push(`${t}: sideways scroll`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, rm ? 'reduced-motion' : '', errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
