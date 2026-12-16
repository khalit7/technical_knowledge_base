// The lesson (Reading tab): every figure at every step, at 1400 px light and 390 px dark; no script errors, no NaN,
// undefined or Infinity, no sideways scroll; every stepper plays by itself once scrolled into view; and the page's
// big room (built from the world engine with the walls in lowercase) agrees with big_room_dqn.py: 354 free cells, V*(a1) = -60.
// Run from the repo root: node technical_knowledge_base/models_and_training/topic_rl/value_based_deep_rl/src/checks/check_lesson.mjs <shot folder outside the repo>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const out = process.argv[2]; if (!out) { console.log('usage: check_lesson.mjs <shot folder outside the repo>'); process.exit(2) }
fs.mkdirSync(out, { recursive: true });
const file = 'file://' + path.resolve(here, '../../index.html'), wait = ms => new Promise(r => setTimeout(r, ms));
const cards = [['l4-f1', 'sx-f1'], ['l4-f2', 'sx-f2'], ['l4-f3', 'sx-f3'], ['l4-f4', null], ['l4-f5', null], ['l4-f6', 'sx-f6'], ['l4-f6b', null], ['vb-ed', null], ['l4-f7', 'sx-f7'], ['l4-gpi', null]];
const b = await puppeteer.launch({ headless: 'shell', args: process.platform === 'linux' ? ['--no-sandbox'] : [] });
const errs = [];
for (const [width, scheme] of [[1400, 'light'], [390, 'dark']]) {
  const p = await b.newPage();
  p.on('pageerror', e => errs.push(scheme + ': ' + e.message));
  p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|Fetch API/.test(m.text())) errs.push(scheme + ': ' + m.text()) });
  await p.setViewport({ width, height: 1000 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto(file); await wait(400);
  const room = await p.evaluate(() => ({ live: L4X.G.live.length, a1: L4X.Vs[RLW.cidx(L4X.G, 'a1')], data: L4D.cells.length, s5: RLW.stage5().live.length }));
  if (room.live !== 354 || room.a1 !== -60 || room.data !== 354 || room.s5 !== 354) errs.push('room mismatch ' + JSON.stringify(room));
  // autoplay: each stepper, scrolled into view, starts by itself
  for (const [id, list] of cards) { if (!list) continue;
    await p.evaluate(id => document.getElementById(id).scrollIntoView({ block: 'center' }), id); await wait(1400);
    const on = await p.evaluate(l => [...document.getElementById(l).children].findIndex(li => li.classList.contains('on')), list);
    const playing = await p.evaluate(id => { const c = document.getElementById(id).closest('.card'); const b = c && c.querySelector('[aria-label=Pause]'); return !!b }, id);
    if (!playing && on <= 0) errs.push(`${scheme}: ${id} did not start in view`) }
  for (const [id, list] of cards) {
    const card = await p.evaluateHandle(id => document.getElementById(id).closest('.card') || document.getElementById(id), id);
    const n = list ? await p.$$eval('#' + list + ' > li', l => l.length) : 1;
    for (let i = 0; i < n; i++) {
      if (list) await p.$eval('#' + list + ' > li:nth-child(' + (i + 1) + ')', li => li.click());
      await card.evaluate(e => e.scrollIntoView({ block: 'center' })); await wait(200);
      const t = await card.evaluate(e => e.innerText); const m = t.match(/.{0,30}(NaN|undefined|Infinity).{0,30}/); if (m) errs.push(`${scheme} ${id} step ${i}: ${m[0]}`);
      await card.screenshot({ path: `${out}/${id}-${i}-${width}-${scheme}.png` }) } }
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push(scheme + ': sideways scroll');
  const box = await p.evaluate(() => { const d = document.getElementById('jsErr'); return d && !d.hidden ? d.textContent : '' }); if (box) errs.push('errbox: ' + box);
  await p.close() }
console.log(errs.length ? 'problems ' + errs.length + '\n - ' + errs.join('\n - ') : 'lesson figures: no problems');
await b.close();
