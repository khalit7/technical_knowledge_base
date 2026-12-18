// Check ../index.html in a browser: every tab renders, the Reading figures are drawn, the controls work, no page errors,
// no NaN / undefined / Infinity in visible text, no sideways overflow of the page body; screenshots of every Reading section.
// Run from the repo root: node technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/the_whole_pipeline/src/check_page.mjs [shot dir]
import { createRequire } from 'module';
import path from 'path';
import fs from 'fs';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(here, '../../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const file = 'file://' + path.join(here, '..', 'index.html');
const shots = process.argv[2] || '';
if (shots) fs.mkdirSync(shots, { recursive: true });
const browser = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] });
let bad = 0;
const fail = (...a) => { bad++; console.log('BAD', ...a); };
for (const [w, scheme] of [[1400, 'light'], [920, 'light'], [390, 'dark']]) {
  const page = await browser.newPage();
  await page.setViewport({ width: w, height: 900 });
  await page.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }]);
  const errs = [];
  page.on('pageerror', e => errs.push(String(e)));
  page.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|URL scheme "file"|ERR_FILE_NOT_FOUND|Failed to load resource/.test(m.text())) errs.push(m.text()); });
  await page.goto(file, { waitUntil: 'load' });
  await new Promise(r => setTimeout(r, 400));
  await page.click('#tabs button[data-t="t-read"]');
  await new Promise(r => setTimeout(r, 300));
  const scan = async (label) => {
    const r = await page.evaluate(() => {
      const tab = [...document.querySelectorAll('.tab')].find(t => !t.hidden);
      const t = tab ? tab.innerText : '';
      const m = t.match(/.{0,40}(NaN|undefined|Infinity).{0,40}/);
      const err = document.getElementById('jsErr');
      const over = document.documentElement.scrollWidth - document.documentElement.clientWidth;
      return { m: m && m[0], err: err && !err.hidden ? err.textContent : '', over };
    });
    if (r.m) fail(w, label, 'text:', r.m);
    if (r.err) fail(w, label, 'jsErr:', r.err);
    if (r.over > 2) fail(w, label, 'page scrolls sideways by', r.over);
  };
  // Reading: the five figures and the chooser
  const figs = await page.evaluate(() => ['wp-f0', 'wp-f1', 'wp-f2', 'wp-f3', 'wp-f4'].map(id => { const e = document.getElementById(id); return [id, e ? e.innerHTML.length : -1, e ? e.getBoundingClientRect().width : 0]; }));
  for (const [id, n, fw] of figs) { if (n < 200) fail(w, id, 'empty'); }
  await page.evaluate(() => { const d = document.getElementById('wp-paths'); if (d) d.open = true; });
  const chips = await page.$$('#rd-chF button');
  if (chips.length !== 7) fail(w, 'chooser chips', chips.length);
  for (const b of chips) { await b.evaluate(x => x.click()); const t = await page.$eval('#rd-chD', e => e.textContent.length); if (t < 100) fail(w, 'chooser detail short'); }
  await scan('t-read');
  if (shots) {
    const ids = await page.$$eval('#t-read section[id]', s => s.map(x => x.id)); console.log(w, 'sections', ids.length);
    for (const id of ids) {
      const el = await page.$('#' + id);
      const box = await el.boundingBox();
      if (!box || box.height < 5) { console.log(w, id, 'no box', JSON.stringify(box)); continue; }
      // include the split's right column: shoot the enclosing split when there is one
      const host = await page.evaluateHandle(e => e.closest('.s3sp') || e, el);
      await host.asElement().screenshot({ path: path.join(shots, `read-${w}-${scheme}-${id}.png`) });
    }
  }
  // every other tab
  for (const t of ['t-recipes', 't-price', 't-scale', 't-adv', 't-more']) {
    await page.click(`#tabs button[data-t="${t}"]`);
    await new Promise(r => setTimeout(r, 300));
    const n = await page.$eval('#' + t, e => e.innerText.length);
    if (n < 500) fail(w, t, 'nearly empty', n);
    if (t === 't-adv') {
      const g = await page.$$eval('#rd-grid button', b => b.length);
      if (g !== 32) fail(w, 'grid cells', g);
      const gb = await page.$$('#rd-grid button');
      if (gb[5]) { await gb[5].evaluate(x => x.click()); const d = await page.$eval('#rd-gdet', e => e.textContent.length); if (d < 80) fail(w, 'grid detail'); }
      for (const id of ['rd-dtSvg', 'rd-rlMods']) { const l = await page.$eval('#' + id, e => e.innerHTML.length).catch(() => -1); if (l < 50) fail(w, id, 'empty'); }
    }
    await scan(t);
    if (shots && w !== 920) await page.screenshot({ path: path.join(shots, `${t}-${w}-${scheme}.png`) });
  }
  if (errs.length) fail(w, 'errors:', errs.slice(0, 3).join(' | '));
  console.log(w, scheme, 'figures', figs.map(f => f[0] + ':' + f[1]).join(' '));
  await page.close();
}
await browser.close();
console.log(bad ? `FAIL ${bad}` : 'ok');
process.exit(bad ? 1 : 0);
