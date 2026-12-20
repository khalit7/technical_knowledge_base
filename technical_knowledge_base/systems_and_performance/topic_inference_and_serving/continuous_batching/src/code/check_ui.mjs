// Lesson 3's controls: each schedule toggle redraws its figure and caption; every figure drew; no script errors
// (the buddy's file:// fetches excepted). usage: node src/code/check_ui.mjs [shots dir outside the repo, optional]
import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), repo = path.resolve(here, '../../../../../..');
const puppeteer = (await import(path.join(repo, 'html_utils/node_modules/puppeteer/lib/esm/puppeteer/puppeteer.js'))).default;
const shots = process.argv[2], sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] }); let bad = 0;
for (const [w, sc] of [[1400, 'light'], [390, 'dark']]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index|file:/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width: w, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: sc }]);
  await p.goto('file://' + path.resolve(here, '../../index.html')); await sleep(600);
  for (const id of ['cb-desk', 'cb-dec-svg', 'cb-s1-svg', 'cb-s2-svg', 'cb-s3-svg', 'cb-sw1', 'cb-sw2', 'cb-sec-svg', 'cb-flop-svg', 'cb-cap-svg', 'cb-tl']) {
    const n = await p.$eval('#' + id, e => e.innerHTML.length).catch(() => 0); if (n < 200) { console.log(w, 'EMPTY', id); bad++ } }
  for (const fig of ['cb-s1', 'cb-s2', 'cb-s3']) {
    const seen = new Set();
    for (const m of ['static', 'dynamic', 'continuous']) {
      await p.evaluate((f, m) => document.querySelector(`#${f}-modes button[data-m="${m}"]`).click(), fig, m); await sleep(100);
      const st = await p.evaluate(f => document.getElementById(f + '-svg').innerHTML + '|' + document.getElementById(f + '-cap').textContent, fig);
      if (!st.includes(m === 'static' ? 'Static:' : m === 'dynamic' ? 'Dynamic:' : 'Continuous:')) { console.log(w, fig, m, 'caption wrong'); bad++ }
      seen.add(st) }
    if (seen.size !== 3) { console.log(w, fig, 'toggle does not redraw'); bad++ } }
  if (shots) for (const t of ['t-read', 't-adv']) {
    await p.evaluate(t => document.querySelector(`[data-t="${t}"]`).click(), t); await sleep(500);
    await p.screenshot({ path: `${shots}/${w}_${t}.png`, fullPage: true }) }
  if (errs.length) { console.log(w, 'errors', errs.slice(0, 3)); bad++ }
}
await b.close(); console.log('check_ui:', bad ? bad + ' problems' : 'ok'); process.exit(bad ? 1 : 0);
