// The lesson (Reading tab): every live box runs and agrees with PostgreSQL's record except where the text says the two differ; every stepper plays
// when seen, has one list item per step and reaches its end; trays; no errors, NaN, undefined, sideways scroll or label outside its drawing.
// usage: node check_lesson.mjs [screenshot dir]   (needs html_utils' node_modules)
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../html_utils/package.json'))('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2], wait = ms => new Promise(r => setTimeout(r, ms)), bad = [];
const DIFFER = ['after', 'alias'];   // the row moves only in PostgreSQL; SQLite accepts a new name in WHERE
const STEPS = [['sq-c1', 'sq-k1', 'sx-1', 3], ['sq-c4', 'sq-k4', 'sx-4', 4], ['sq-c5', 'sq-k5', 'sx-5', 4], ['sq-c7', 'sq-k7', 'sx-7', 4], ['sq-c9', 'sq-k9', 'sx-9', 7]];
const b = await puppeteer.launch({ headless: 'shell' });
for (const [scheme, width] of [['light', 1400], ['dark', 390]]) {
  const p = await b.newPage(), errs = [], t = scheme + ' ' + width; p.on('pageerror', e => errs.push(e.message));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(file); await wait(400);
  for (const [c, k, l, n] of STEPS) {
    await p.$eval('#' + c, e => e.scrollIntoView({ block: 'center' })); await wait(700);
    if (!/Pause/.test(await p.$eval(`#${k}-p`, e => e.textContent))) bad.push(`${t}: ${c} did not play when seen`);
    if (await p.$eval('#' + l, e => e.children.length) !== n) bad.push(`${t}: ${l} is not ${n} long`);
    for (let i = 0; i < n; i++) await p.$eval(`#${k}-f`, e => e.click());
    if (await p.$eval('#' + l, e => [...e.children].findIndex(x => x.classList.contains('on'))) !== n - 1) bad.push(`${t}: ${l} did not reach its end`);
  }
  const trays = await p.evaluate(() => [...document.querySelectorAll('#sq-s3 button')].map(x => { x.click(); return x.dataset.m + ' ' + document.querySelector('#sq-f3 svg').getAttribute('aria-label').replace(/^.*?: /, '') }).join('; '));
  if (trays !== 'gt 4 true, 3 false, 1 unknown; le 3 true, 4 false, 1 unknown; eq 2 true, 5 false, 1 unknown; ne 5 true, 2 false, 1 unknown; en 0 true, 0 false, 8 unknown; is 1 true, 7 false, 0 unknown') bad.push(`${t}: trays ${trays}`);
  await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => { d.open = true }));
  const ids = await p.$$eval('.sq-box', xs => xs.map(x => { x.querySelector('.sq-go').click(); return x.dataset.q }));
  await p.waitForFunction(() => [...document.querySelectorAll('.sq-box .res')].every(e => e.textContent), { timeout: 60000 });
  const got = await p.$$eval('.sq-box .res', xs => xs.map(x => /gave the same/.test(x.textContent) ? 'same' : 'differ'));
  ids.forEach((id, i) => { if ((got[i] === 'differ') !== DIFFER.includes(id)) bad.push(`${t}: box ${id}: ${got[i]}`) });
  const r = await p.evaluate(() => ({ txt: /\b(NaN|undefined)\b/.test(document.getElementById('t-read').innerText), side: document.documentElement.scrollWidth > innerWidth,
    out: [...document.querySelectorAll('#t-read svg text')].filter(e => { const a = e.getBoundingClientRect(), s = e.closest('svg').getBoundingClientRect(); return a.width && (a.left < s.left - 1 || a.right > s.right + 1) }).map(e => e.textContent) }));
  if (r.txt || r.side || r.out.length || errs.length) bad.push(`${t}: ${JSON.stringify(r)} ${errs}`);
  if (shots) await p.screenshot({ path: `${shots}/lesson-${width}.png`, fullPage: true });
  console.log(t, ids.length, 'boxes,', got.filter(x => x === 'differ').length, 'differ as the text says'); await p.close();
}
await b.close(); console.log('problems', bad.length); bad.forEach(x => console.log(' -', x)); process.exit(bad.length ? 1 : 0);
