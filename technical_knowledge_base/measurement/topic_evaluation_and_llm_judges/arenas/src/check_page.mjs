// Lesson 8's page checks: every figure drawn, the three steppers autoplay once in view, step through to their last step with
// one list item per step, never move under reduced motion; no page error, NaN, undefined or sideways scroll; the splits are
// two columns at 1400 px. Screenshots of every figure (each stepper at every step) go to the shots folder given.
// usage (from the repo root): node technical_knowledge_base/measurement/topic_evaluation_and_llm_judges/arenas/src/check_page.mjs <shots dir>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2];
if (!shots) { console.error('give a shots folder'); process.exit(2); }
fs.mkdirSync(shots, { recursive: true });
const FIGS = ['ar-matf', 'ar-lrf', 'ar-cif', 'ar-tief', 'ar-stylef', 'ar-closef'];
const STEPPERS = [['ar-hand-card', 'sx-arhand', 6], ['ar-elo-card', 'sx-arelo', 5], ['ar-bon-card', 'sx-arbon', 5]];
const wait = ms => new Promise(r => setTimeout(r, ms));
const problems = [];
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, motion] of [['light', 1400, 'no-preference'], ['light', 920, 'no-preference'], ['dark', 390, 'no-preference'], ['light', 1400, 'reduce']]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|kb_buddy|net::/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: motion }]);
  await p.goto(file); await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto(file); await wait(500);
  const tag = `${scheme}-${width}${motion === 'reduce' ? '-rm' : ''}`;
  for (const [card, list, n] of STEPPERS) {
    await p.evaluate(id => document.getElementById(id).scrollIntoView({ block: 'center' }), card); await wait(2500);
    const playing = await p.evaluate(id => /Pause/.test(document.getElementById(id).querySelector('.an-play').textContent), card);
    if (motion === 'reduce' && playing) problems.push(`${tag} ${card}: plays under reduced motion`);
    if (motion !== 'reduce' && !playing) {
      const at = await p.evaluate(l => [...document.getElementById(l).children].findIndex(li => li.classList.contains('on')), list);
      if (at < 1) problems.push(`${tag} ${card}: did not autoplay`);
    }
    const items = await p.evaluate(l => document.getElementById(l).children.length, list);
    if (items !== n) problems.push(`${tag} ${card}: ${items} list items, expected ${n}`);
    if (motion === 'reduce') continue;
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.getElementById(l).children[i].click(), list, i); await wait(250);
      if (scheme === 'light' && width === 920) continue;
      const c = await p.$('#' + card); await c.screenshot({ path: path.join(shots, `${card}-${tag}-s${i + 1}.png`) });
    }
  }
  if (motion !== 'reduce') for (const id of FIGS) {
    const c = await p.evaluateHandle(id => document.getElementById(id).closest('.card'), id);
    await p.evaluate(id => document.getElementById(id).scrollIntoView({ block: 'center' }), id); await wait(200);
    const empty = await p.evaluate(id => !document.getElementById(id).querySelector('svg'), id); if (empty) problems.push(`${tag} ${id}: no svg`);
    if (!(scheme === 'light' && width === 920)) await c.asElement().screenshot({ path: path.join(shots, `${id}-${tag}.png`) });
  }
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.click(`#tabs button[data-t="${t}"]`); await wait(400);
    const r = await p.evaluate(t => { const c = document.getElementById(t).cloneNode(true); c.querySelectorAll('pre,code').forEach(x => x.remove());
      return { bad: (c.innerText.match(/.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/g) || []), side: document.documentElement.scrollWidth > innerWidth,
        box: (b => b && !b.hidden ? b.textContent : '')(document.getElementById('jsErr')) } }, t);
    if (r.bad.length) problems.push(`${tag} ${t}: ${r.bad.join(' | ')}`); if (r.side) problems.push(`${tag} ${t}: sideways scroll`); if (r.box) problems.push(`${tag} ${t}: error box ${r.box}`);
    if (t === 't-adv' && motion !== 'reduce' && !(scheme === 'light' && width === 920)) await p.screenshot({ path: path.join(shots, `adv-${tag}.png`), fullPage: false });
  }
  if (width === 1400 && motion !== 'reduce') {
    await p.click('#tabs button[data-t="t-read"]'); await wait(300);
    const cols = await p.evaluate(() => [...document.querySelectorAll('#t-read .s3sp')].map(s => getComputedStyle(s).display + ':' + getComputedStyle(s).gridTemplateColumns.split(' ').length));
    if (cols.some(c => !/grid:2/.test(c))) problems.push(`${tag}: a split is not two columns: ${cols.join(', ')}`);
  }
  if (errs.length) problems.push(`${tag}: ${errs.join(' | ')}`);
  console.log(tag, 'done'); await p.close();
}
await b.close();
console.log(problems.length ? problems.join('\n') : 'problems 0');
