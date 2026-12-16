// Lesson 0's Reading tab (2026-12-16): every figure drawn (non-empty, from window.L0D and the world's LTWD), every control
// (prompt and seed buttons, the 16 answers of the worked GRPO group) changes its card, the numbers the figures print equal L0D's,
// and no errors, NaN, undefined or sideways scroll at 1400 light, 920 light and 390 dark. A resize redraws without errors.
// usage (from anywhere): node <page>/src/check_lesson.mjs
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html');
const wait = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell' });
let bad = 0;
const FIGS = ['l0-f1', 'l0-f2t', 'l0-f2', 'l0-f3t', 'l0-f3', 'l0-f3b', 'l0-f4a', 'l0-f4b', 'l0-f4c', 'l0-f5d', 'l0-f5', 'l0-f6p', 'l0-f6b', 'l0-f6a', 'l0-f6c', 'l0-f7p', 'l0-f7t', 'l0-f8'];
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(), errs = [], problems = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Fetch API cannot load file:.*kb_index\.json/.test(m.text())) errs.push(m.text()) });   // the shared AI buddy looks for the site's kb_index.json, which a file:// page cannot fetch
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto(file); await wait(500);
  const audit = async where => { const r = await p.evaluate(() => { const c = document.getElementById('t-read').cloneNode(true); c.querySelectorAll('pre,code').forEach(x => x.remove());
      return { bad: c.innerText.match(/.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/g) || [], side: document.documentElement.scrollWidth > innerWidth } });
    if (r.bad.length) problems.push(where + ': ' + r.bad.join(' | ')); if (r.side) problems.push(where + ': sideways scroll') };
  const empty = await p.evaluate(ids => ids.filter(id => { const e = document.getElementById(id); return !e || !e.innerHTML.trim() }), FIGS);
  if (empty.length) problems.push('empty figures: ' + empty.join(', '));
  const card = id => p.$eval('#' + id, e => e.innerText);
  for (const [seg, out] of [['l0-f2p', 'l0-f2'], ['l0-f2s', 'l0-f2'], ['l0-f3s', 'l0-f3'], ['l0-f6s', 'l0-f6a']]) {
    const n = await p.$$eval(`#${seg} button`, a => a.length), seen = new Set();
    for (let i = 0; i < n; i++) { await p.evaluate((s, i) => document.querySelectorAll(`#${s} button`)[i].click(), seg, i); await wait(30); seen.add(await card(out)); await audit(`${seg} ${i}`) }
    if (seen.size !== n) problems.push(`${seg}: ${n} buttons gave ${seen.size} different cards`);
  }
  // the worked group: 16 answers, 11 rewarded, advantages +0.65 and -1.44
  const g = await p.evaluate(() => { const bs = [...document.querySelectorAll('#l0-f5d button')]; return { n: bs.length, ones: bs.filter(x => x.classList.contains('r1')).length, t: bs.map(x => x.textContent).join(' ') } });
  if (g.n !== 16 || g.ones !== 11 || !g.t.includes('+0.65') || !g.t.includes('−1.44')) problems.push('worked group: ' + JSON.stringify(g));
  const seen = new Set(); for (let i = 0; i < 16; i++) { await p.evaluate(i => document.querySelectorAll('#l0-f5d button')[i].click(), i); await wait(20); seen.add(await card('l0-f5')) }
  if (seen.size < 15) problems.push(`worked group: 16 answers gave ${seen.size} different cards`);
  // the printed numbers equal L0D
  const nums = await p.evaluate(() => { const D = window.L0D, t = document.getElementById('t-read').innerText, miss = [];
    D.order.forEach(k => { const v = D.table[k].all_three.toFixed(3); if (!t.includes(v)) miss.push(k + ' all three ' + v); const h = D.table[k].heldout_loss.toFixed(3); if (!t.includes(h)) miss.push(k + ' loss ' + h) });
    if (!t.includes(D.cheap.lora_trainable.toLocaleString('en-US'))) miss.push('LoRA count'); return miss });
  if (nums.length) problems.push('numbers not shown: ' + nums.join(', '));
  await p.setViewport({ width: width === 1400 ? 1200 : width, height: 900 }); await wait(400); await audit('after resize');
  await audit('Reading'); if (errs.length) problems.push('errors ' + errs.join(' | '));
  console.log(`${scheme} ${width}: problems ${problems.length}`); problems.forEach(x => console.log('  ' + x)); bad += problems.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
