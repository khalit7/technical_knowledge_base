// The lesson (Reading tab): every live box runs and agrees with PostgreSQL's record except where the text says the two differ; every stepper plays
// when seen, has one list item per step and reaches its end; the tie; the injection inputs; the Advanced boxes and the exercises' solutions; no errors, NaN, undefined, sideways scroll or label outside its drawing.
// usage: node check_lesson.mjs [screenshot dir]   (needs html_utils' node_modules)
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../html_utils/package.json'))('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2], wait = ms => new Promise(r => setTimeout(r, ms)), bad = [];
const DIFFER = ['top_nulls'];   // PostgreSQL sorts NULL as the largest value, SQLite as the smallest
const STEPS = [['sw-c1', 'sw-k1', 'sx-1', 5], ['sw-c3', 'sw-k3', 'sx-3', 4], ['sw-c4', 'sw-k4', 'sx-4', 4], ['sw-c6', 'sw-k6', 'sx-6', 3], ['sw-c7', 'sw-k7', 'sx-7', 4]];
const b = await puppeteer.launch({ headless: 'shell' });
for (const [scheme, width] of [['light', 1400], ['dark', 390]]) {
  const p = await b.newPage(), errs = [], t = scheme + ' ' + width; p.on('pageerror', e => errs.push(e.message));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(file + '#t-read'); await wait(400);
  for (const [c, k, l, n] of STEPS) {
    await p.$eval('#' + c, e => e.scrollIntoView({ block: 'center' })); await wait(700);
    if (!/Pause/.test(await p.$eval(`#${k}-p`, e => e.textContent))) bad.push(`${t}: ${c} did not play when seen`);
    if (await p.$eval('#' + l, e => e.children.length) !== n) bad.push(`${t}: ${l} is not ${n} long`);
    for (let i = 0; i < n; i++) await p.$eval(`#${k}-f`, e => e.click());
    if (await p.$eval('#' + l, e => [...e.children].findIndex(x => x.classList.contains('on'))) !== n - 1) bad.push(`${t}: ${l} did not reach its end`);
  }
  const kept = await p.evaluate(() => [...document.querySelectorAll('#sw-s2 button')].map(x => { x.click(); return document.querySelector('#sw-f2 svg').getAttribute('aria-label') }).join('; '));
  if (kept !== 'RANK: 5 messages have place 1; ROW_NUMBER: 4 messages have place 1') bad.push(`${t}: ranks ${kept}`);
  await p.$eval('#sw-f8', e => e.scrollIntoView({ block: 'center' })); const inj = [];
  for (let i = 0; i < 3; i++) { await p.$$eval('#sw-s8 button', (x, i) => x[i].click(), i); await wait(500); inj.push(await p.$eval('#sw-f8', e => [...e.querySelectorAll('.sw-two>div')].map(d => d.querySelector('.sw-er') ? 'error' : [...d.querySelectorAll('.sw-n')].pop().textContent).join(' / '))) }
  if (inj.join('; ') !== '1 row / 1 row; 5 rows / no rows; error / no rows') bad.push(`${t}: injection ${inj.join('; ')}`);
  await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => { d.open = true }));
  const ids = await p.$$eval('.sw-box .sw-go', xs => xs.map(g => { g.click(); return g.closest('.sw-box').dataset.q }));
  await p.waitForFunction(() => [...document.querySelectorAll('.sw-box .res')].every(e => e.textContent), { timeout: 60000 });
  const got = await p.$$eval('.sw-box .res', xs => xs.map(x => /gave the same/.test(x.textContent) ? 'same' : 'differ'));
  ids.forEach((id, i) => { if ((got[i] === 'differ') !== DIFFER.includes(id)) bad.push(`${t}: box ${id}: ${got[i]}`) });
  const r = await p.evaluate(() => ({ txt: /\b(NaN|undefined)\b/.test(document.getElementById('t-read').innerText), side: document.documentElement.scrollWidth > innerWidth,
    out: [...document.querySelectorAll('#t-read svg text')].filter(e => { const a = e.getBoundingClientRect(), s = e.closest('svg').getBoundingClientRect(); return a.width && (a.left < s.left - 1 || a.right > s.right + 1) }).map(e => e.textContent) }));
  if (r.txt || r.side || r.out.length || errs.length) bad.push(`${t}: ${JSON.stringify(r)} ${errs}`);
  if (shots) await p.screenshot({ path: `${shots}/lesson-${width}.png`, fullPage: true });
  // the Advanced boxes against the PostgreSQL record, and every exercise's own solution through the page's grader
  await p.click('#tabs button[data-t="t-adv"]'); for (const e of await p.$$('#t-adv details')) await e.evaluate(d => { d.open = true });
  const adv = await p.evaluate(async () => { await SM.start(); const o = {}; for (const d of document.querySelectorAll('#t-adv .rq[data-ex]')) { const b = d.querySelector('.rq-run'); if (b) { b.click(); await new Promise(r => setTimeout(r, 60)) } o[d.dataset.ex] = b ? (/disagree/.test(d.querySelector('.rq-cmp').textContent) ? 'differ' : 'same') : 'recorded' } return o });
  const ex = await p.evaluate(() => EXLAB.X.map(x => [x.no, EXLAB.grade(EXLAB.lastRows(EXLAB.runAll(x.sol)), x.exp, x.ordered).ok]));
  if (ex.length !== 15 || ex.some(e => !e[1])) bad.push(`${t}: exercises ${JSON.stringify(ex)}`);
  if (Object.keys(adv).length !== 13) bad.push(`${t}: Advanced boxes ${Object.keys(adv).length}`); if (width > 1000) console.log(JSON.stringify(adv));
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth) || errs.length) bad.push(`${t}: Advanced ${errs}`);
  if (shots) await p.screenshot({ path: `${shots}/adv-${width}.png`, fullPage: true });
  console.log(t, ids.length, 'boxes,', got.filter(x => x === 'differ').length, 'differ as the text says'); await p.close();
}
await b.close(); console.log('problems', bad.length); bad.forEach(x => console.log(' -', x)); process.exit(bad.length ? 1 : 0);
