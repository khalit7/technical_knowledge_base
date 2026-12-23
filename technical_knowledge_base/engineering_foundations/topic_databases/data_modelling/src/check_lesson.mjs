// The lesson (Reading tab): every live box runs and agrees with PostgreSQL's record except where the page's SQLite words or orders things differently; every stepper plays
// when seen, has one list item per step and reaches its end; the switch of the three accidents; the Advanced boxes; no errors, NaN, undefined, sideways scroll or label outside its drawing.
// usage: node check_lesson.mjs [screenshot dir]   (needs html_utils' node_modules)
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../html_utils/package.json'))('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2], wait = ms => new Promise(r => setTimeout(r, ms)), bad = [];
const DIFFER = [];
const STEPS = [['dm-c2', 'dm-k2', 'sx-2', 5], ['dm-c8', 'dm-k8', 'sx-8', 5], ['dm-c9', 'dm-k9', 'sx-9', 5]];
const b = await puppeteer.launch({ headless: 'shell' });
for (const [scheme, width] of [['light', 1400], ['dark', 390]]) {
  const p = await b.newPage(), errs = [], t = scheme + ' ' + width; p.on('pageerror', e => errs.push(e.message));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(file + '#t-read'); await wait(400);
  for (const [c, k, l, n] of STEPS) {
    await p.$eval('#' + c, e => e.scrollIntoView({ block: 'center' })); await wait(700);
    if (!/Pause/.test(await p.$eval(`#${k}-p`, e => e.textContent))) bad.push(`${t}: ${c} did not play when seen`);
    if (await p.$eval('#' + l, e => e.children.length) !== n) bad.push(`${t}: ${l} is not ${n} long`);
    await p.$eval(`#${k}-p`, e => e.click()); for (let i = 0; i < n; i++) await p.$eval(`#${k}-b`, e => e.click());
    for (let i = 0; i < n; i++) { if (shots) { await wait(80); await (await p.$('#' + c)).screenshot({ path: `${shots}/${c}-${width}-${i + 1}.png` }) } if (i < n - 1) await p.$eval(`#${k}-f`, e => e.click()) }
    if (await p.$eval('#' + l, e => [...e.children].findIndex(x => x.classList.contains('on'))) !== n - 1) bad.push(`${t}: ${l} did not reach its end`);
  }
  for (const i of [0, 1, 2]) { await p.$$eval('#dm-s1 button', (x, i) => x[i].click(), i); if (shots) await (await p.$('#dm-c1')).screenshot({ path: `${shots}/dm-c1-${width}-${i + 1}.png` }) }
  if (await p.$eval('#dm-f1 svg', e => e.getAttribute('aria-label')) !== 'Delete: the only row with Lucia is gone') bad.push(`${t}: the switch of section 1`);
  if (shots) for (const f of ['dm-f0', 'dm-f3', 'dm-f4', 'dm-f5', 'dm-f6', 'dm-f7']) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${width}.png` });
  await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => { d.open = true }));
  const ids = await p.$$eval('.dm-box .dm-go', xs => xs.map(g => { g.click(); return g.closest('.dm-box').dataset.q }));
  await p.waitForFunction(() => [...document.querySelectorAll('.dm-box .res')].every(e => e.textContent), { timeout: 60000 });
  const got = await p.$$eval('.dm-box .res', xs => xs.map(x => /gave the same/.test(x.textContent) ? 'same' : 'differ: ' + x.textContent.slice(0, 260)));
  ids.forEach((id, i) => { if (got[i].startsWith('differ') !== DIFFER.includes(id)) bad.push(`${t}: box ${id}: ${got[i]}`) });
  const r = await p.evaluate(() => ({ txt: /\b(NaN|undefined)\b/.test(document.getElementById('t-read').innerText), side: document.documentElement.scrollWidth > innerWidth,
    out: [...document.querySelectorAll('#t-read svg text')].filter(e => { const a = e.getBoundingClientRect(), s = e.closest('svg').getBoundingClientRect(); return a.width && (a.left < s.left - 1 || a.right > s.right + 1) }).map(e => e.textContent) }));
  if (r.txt || r.side || r.out.length || errs.length) bad.push(`${t}: ${JSON.stringify(r)} ${errs}`);
  if (shots) await p.screenshot({ path: `${shots}/lesson-${width}.png`, fullPage: true });
  await p.click('#tabs button[data-t="t-adv"]'); for (const e of await p.$$('#t-adv details')) await e.evaluate(d => { d.open = true });
  const adv = await p.evaluate(async () => { await SM.start(); const o = {}; for (const d of document.querySelectorAll('#t-adv .rq[data-ex]')) { const b = d.querySelector('.rq-run'); if (b) { b.click(); await new Promise(r => setTimeout(r, 60)) } o[d.dataset.ex] = b ? (/disagree/.test(d.querySelector('.rq-cmp').textContent) ? 'differ' : 'same') : 'recorded' } return o });
  if (Object.keys(adv).length !== 13) bad.push(`${t}: Advanced boxes ${Object.keys(adv).length}`); if (width > 1000) console.log(JSON.stringify(adv));
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth || /\b(NaN|undefined)\b/.test(document.getElementById('t-adv').innerText)) || errs.length) bad.push(`${t}: Advanced ${errs}`);
  if (shots) await p.screenshot({ path: `${shots}/adv-${width}.png`, fullPage: true });
  await p.click('#tabs button[data-t="t-alter"]'); await wait(200); const rows = await p.evaluate(() => document.querySelectorAll('#al-table tr').length - 1 + document.querySelectorAll('#al-cards .card').length + (document.querySelector('#al-table').hidden ? 1 : 0));
  if (rows !== 25) bad.push(`${t}: ALTER table has ${rows} changes`); if (await p.evaluate(() => [...document.querySelectorAll('#al-table tr')].slice(1).some(r => !r.lastChild.textContent))) bad.push(`${t}: a change without its safe way`);
  console.log(t, ids.length, 'boxes'); await p.close();
}
await b.close(); console.log('problems', bad.length); bad.forEach(x => console.log(' -', x)); process.exit(bad.length ? 1 : 0);
