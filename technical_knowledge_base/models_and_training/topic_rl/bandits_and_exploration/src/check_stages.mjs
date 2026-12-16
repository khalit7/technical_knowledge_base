// Lesson 1 figures in a browser: every stepper on the Reading tab plays by itself once in view, has one list item per step, reaches its last step,
// does not move under reduced motion; no script error, NaN or sideways scroll on the Reading and Advanced tabs; the split is two columns at 1400 px.
// Screenshots of every Reading figure at every step (and of the Advanced tab's stages mid-way) go to the folder given as the first argument.
// usage (from the repo root): node technical_knowledge_base/models_and_training/topic_rl/bandits_and_exploration/src/check_stages.mjs <shots dir outside the repo>
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const R = createRequire(path.resolve(here, '../../../../../html_utils/package.json')); const puppeteer = R('puppeteer');
const out = process.argv[2]; if (!out) { console.log('usage: check_stages.mjs <shots dir>'); process.exit(2) } fs.mkdirSync(out, { recursive: true });
const file = 'file://' + path.resolve(here, '../index.html');
const wait = ms => new Promise(r => setTimeout(r, ms));
const STEPPERS = [['bl-f2k', 'sx-f2', 7], ['bl-f3k', 'sx-f3', 6], ['bl-f4k', 'sx-f4', 6], ['bl-f6k', 'sx-f6', 7]];
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let problems = 0, actions = 0; const bad = m => { problems++; console.log('PROBLEM ' + m) };
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); const tag = scheme + '-' + width;
  p.on('pageerror', e => bad(tag + ' pageerror ' + e.message));
  p.on('console', m => { if (m.type() === 'error' && !/kb_index|Failed to load resource|net::ERR/.test(m.text())) bad(tag + ' console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto(file, { waitUntil: 'load' }); await wait(400);
  await p.click('button[data-t=t-read]'); await wait(300);
  if (width >= 1100) { const cols = await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display)); if (cols.some(d => d !== 'grid')) bad(tag + ' a split is not two columns') }
  for (const [card, list, n] of STEPPERS) {
    const li = await p.$$eval('#' + list + ' > li', x => x.length); if (li !== n) bad(`${tag} ${list} has ${li} items, expected ${n}`);
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1800);
    const playing = await p.$eval('#' + card + ' .an-play', e => /Pause/.test(e.textContent)); if (!playing) bad(`${tag} ${card} does not play by itself`);
    const max = await p.$eval('#' + card + ' input[type=range]', e => +e.max); if (max !== n - 1) bad(`${tag} ${card} has ${max + 1} steps, expected ${n}`);
    for (let i = 0; i < n; i++) { await p.$eval(`#${list} > li:nth-child(${i + 1})`, e => e.click()); actions++; await wait(120);
      const cur = await p.$eval('#' + card + ' input[type=range]', e => +e.value); if (cur !== i) bad(`${tag} ${card} list item ${i + 1} went to step ${cur + 1}`);
      if (scheme === 'light' && width === 920 || i === Math.floor(n / 2) || i === n - 1) { const el = await p.$('#' + card); await el.screenshot({ path: path.join(out, `${card}-${tag}-s${i + 1}.png`) }) } }
  }
  for (const id of ['bl-f1', 'bl-f4b', 'bl-f5', 'bl-f6b']) { const el = await p.$('#' + id); const card = await el.evaluateHandle(e => e.closest('.card')); await card.asElement().screenshot({ path: path.join(out, `${id}-${tag}.png`) }) }
  for (const t of ['t-read', 't-adv']) { await p.click(`button[data-t=${t}]`); await wait(500); actions++;
    const txt = await p.$eval('#' + t, e => e.innerText); if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt)) bad(`${tag} ${t} shows NaN/undefined`);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1); if (side) bad(`${tag} ${t} scrolls sideways`) }
  // the Advanced tab's 3D stages and 2D widgets draw there
  for (const id of await p.$$eval('#t-adv .stg', xs => xs.map(x => x.id))) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(2500);
    const fr = await p.$eval('#' + id, e => +(e.dataset.frames || 0)); if (!fr) bad(`${tag} Advanced stage ${id} did not draw`);
    const el = await p.$('#' + id); await el.screenshot({ path: path.join(out, `adv-${id}-${tag}.png`) }) }
  for (const id of ['wt-P', 'bd-A', 'bd-R', 'ab-S', 'ab-R']) { const el = await p.$('#' + id); if (!el) continue; const svg = await p.$eval('#' + id, e => e.querySelector('svg,canvas') ? 1 : 0); if (!svg) bad(`${tag} Advanced ${id} empty`) }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) bad(tag + ' error box: ' + box);
  await p.close();
}
// reduced motion: nothing moves by itself
{ const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
  await p.goto(file, { waitUntil: 'load' }); await p.click('button[data-t=t-read]'); await wait(300);
  for (const [card] of STEPPERS) { await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const v = await p.$eval('#' + card + ' input[type=range]', e => +e.value); if (v !== 0) bad(`reduced motion: ${card} moved by itself`) }
  await p.close() }
await b.close();
console.log(`check_stages: ${actions} actions, problems ${problems}`); process.exit(problems ? 1 : 0);
