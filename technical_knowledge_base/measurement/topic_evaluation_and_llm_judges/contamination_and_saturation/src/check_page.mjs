// The lesson's browser check: at 1400 px light and 390 px dark, open every tab, open every closed aside,
// report page errors, NaN/undefined/Infinity in visible text, sideways scroll and empty figures; screenshot each figure
// to a folder outside the repo (argument 1). Then compare numbers the figures print with src/lesson4/out/lesson4.json.
// usage (from this folder): node check_page.mjs <screenshot folder outside the repo>
import { createRequire } from 'module';
import path from 'path'; import fs from 'fs'; import { fileURLToPath } from 'url';
const require = createRequire(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const here = path.dirname(fileURLToPath(import.meta.url));
const file = 'file://' + path.resolve(here, '../index.html');
const shots = process.argv[2]; if (!shots) { console.log('usage: node check_page.mjs <screenshot folder outside the repo>'); process.exit(2) }
fs.mkdirSync(shots, { recursive: true });
const R = JSON.parse(fs.readFileSync(path.resolve(here, 'lesson4/out/lesson4.json'), 'utf8'));
const browser = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] });
let bad = 0;
for (const [w, scheme] of [[1400, 'light'], [390, 'dark']]) {
  const page = await browser.newPage();
  await page.setViewport({ width: w, height: 900 });
  await page.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  const errs = [];
  page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|kb_buddy|favicon/.test(m.text())) errs.push(m.text()) });
  await page.goto(file, { waitUntil: 'load' });
  const tabs = await page.$$eval('#tabs button', bs => bs.map(b => b.dataset.t));
  for (const t of tabs) {
    await page.click(`#tabs button[data-t="${t}"]`); await new Promise(r => setTimeout(r, 300));
    await page.$$eval(`#${t} details`, ds => ds.forEach(d => d.open = true));
    await new Promise(r => setTimeout(r, 200));
    const res = await page.evaluate(t => {
      const tab = document.getElementById(t), txt = tab.innerText;
      const bads = (txt.match(/[^\n]{0,30}\b(NaN|undefined|Infinity)\b[^\n]{0,30}/g) || []);
      const side = document.documentElement.scrollWidth > window.innerWidth + 1;
      const empty = [...tab.querySelectorAll('.ev-fig')].filter(f => !f.innerHTML.trim()).map(f => f.id);
      return { bads, side, empty, figs: [...tab.querySelectorAll('.ev-fig')].map(f => f.id) };
    }, t);
    if (res.bads.length || res.side || res.empty.length) { bad++; console.log('BAD', w, t, JSON.stringify(res)) }
    for (const id of res.figs) {
      const el = await page.$('#' + id); const card = await el.evaluateHandle(e => e.closest('.card') || e);
      await card.asElement().screenshot({ path: path.join(shots, `${w}_${scheme}_${id}.png`) });
    }
  }
  if (errs.length) { bad++; console.log('errors', w, errs) }
  // numbers the figures print against lesson4.json
  if (w === 1400) {
    await page.click('#tabs button[data-t="t-read"]'); await new Promise(r => setTimeout(r, 300));
    const figText = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#t-read .ev-fig')].map(f => [f.id, f.textContent])));
    const want = {
      'ec-open': [R.hard['l7-robin-contam'].heldout[0], R.hard['l7-robin-data'].heldout[0]].map(v => v.toFixed(3)),
      'ecf-loss': [R.loss['l7-robin-contam'].heldout.story_loss[0], R.loss['l7-robin-contam'].probe.story_loss[0], R.loss['l7-robin-both'].heldout.story_loss[0], R.loss['l7-robin-both'].probe.story_loss[0]].map(v => v.toFixed(3)),
      'ecf-fresh': ['l7-robin-contam', 'l7-robin-both', 'l7-robin-data'].flatMap(m => ['heldout', 'probe'].flatMap(s => [R.hard[m][s][0], R.words[m][s][0]])).map(v => v.toFixed(3)),
      'ecf-sat': [R.gold.rate.toFixed(3)],
      'ecf-labels': Object.values(R.redux.error_types).filter((v, i) => Object.keys(R.redux.error_types)[i] !== 'ok').map(String),
    };
    for (const [id, vals] of Object.entries(want)) for (const v of vals) { const ok = (figText[id] || '').includes(v); if (!ok) bad++; console.log((ok ? 'ok  ' : 'BAD ') + id + ' shows ' + v) }
  }
  await page.close();
}
await browser.close();
console.log(bad ? `problems ${bad}` : 'problems 0');
process.exit(bad ? 1 : 0);
