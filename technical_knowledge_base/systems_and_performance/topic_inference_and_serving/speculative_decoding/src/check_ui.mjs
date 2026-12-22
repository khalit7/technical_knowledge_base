// Every tab at 390 px dark and 1400 px light: every aside opened, every figure drawn (an SVG with marks), no page errors,
// no NaN/undefined/Infinity/null in visible text, no sideways scroll, the error box hidden; then each figure redrawn after a
// resize; then the rounds animation of section 2 stepped through for both answers. Usage: node src/check_ui.mjs
import {createRequire} from 'module'; import path from 'path'; import {fileURLToPath} from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(here, '..', '..', '..', '..', '..', 'html_utils', 'package.json'));
const puppeteer = require('puppeteer');
const file = 'file://' + path.join(here, '..', 'index.html');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const FIGS = ['l10-puz', 'l10-pass', 'l10-hand', 'l10-real', 'l10-yk', 'l10-ms', 'l10-served', 'l10-head', 'l10-ek', 'l10-xc', 'l10-xe', 'l10-one'];
let fails = 0;
const b = await puppeteer.launch({headless: 'shell', executablePath: process.env.CHROME_PATH || undefined});
for (const [w, scheme] of [[390, 'dark'], [1400, 'light']]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index|Fetch API|kb_buddy|net::/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({width: w, height: 900}); await p.emulateMediaFeatures([{name: 'prefers-color-scheme', value: scheme}]);
  await p.goto(file); await sleep(800);
  const bad = async label => {
    const t = await p.evaluate(() => [...document.querySelectorAll('.tab:not([hidden])')].map(e => e.innerText).join(' '));
    const m = t.match(/\bNaN\b|\bundefined\b|Infinity|\bnull\b|@@/g);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    const box = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent).catch(() => '');
    if (m || sw > 0 || errs.length || box) { fails++; console.log('FAIL', w, scheme, label, m, 'sideways', sw, errs.slice(0, 3), box); errs.length = 0; }
  };
  for (const tab of ['t-read', 't-adv', 't-sddr', 't-more']) {
    await p.click(`#tabs button[data-t="${tab}"]`); await sleep(400);
    await p.$$eval(`#${tab} details`, d => d.forEach(x => { x.open = true; x.dispatchEvent(new Event('toggle')); })); await sleep(300);
    await bad(tab);
  }
  await p.click('#tabs button[data-t="t-read"]'); await sleep(400);
  for (const id of FIGS) {
    const n = await p.$eval('#' + id, e => { const s = e.querySelector('svg'); return s ? s.querySelectorAll('rect,path,line,circle,text').length : 0; }).catch(() => -1);
    if (n < 5) { fails++; console.log('FAIL', w, scheme, id, 'marks', n); }
  }
  for (const m of ['chat', 'edit']) {
    await p.click(`#l10-rmode button[data-m="${m}"]`); await sleep(200);
    const seen = new Set();
    for (let i = 0; i < 13; i++) {
      seen.add(await p.$eval('#l10-rcap', e => e.textContent));
      await p.evaluate(() => { const b = [...document.querySelectorAll('#l10-rctl button')].find(x => x.title === 'Next step'); b && b.click(); });
      await sleep(120);
    }
    if (seen.size < 11) { fails++; console.log('FAIL', w, m, 'rounds animation showed only', seen.size, 'captions'); }
  }
  if (await p.$$eval('#l10-lk .l10-strip', e => e.length) < 8) { fails++; console.log('FAIL lookup rounds'); }
  await p.setViewport({width: w === 390 ? 1400 : 390, height: 900}); await sleep(600);
  for (const id of FIGS) {
    const n = await p.$eval('#' + id, e => (e.querySelector('svg') || {querySelectorAll: () => []}).querySelectorAll('text').length).catch(() => -1);
    if (n < 2) { fails++; console.log('FAIL after resize', w, id, n); }
  }
  await bad('after resize');
  await p.close();
}
await b.close();
console.log(fails ? `FAIL ${fails}` : 'UI OK');
process.exit(fails ? 1 : 0);
