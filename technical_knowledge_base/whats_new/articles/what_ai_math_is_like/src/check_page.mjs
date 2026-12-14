// Check every control of the page, both themes and three widths, and the numbers it embeds and quotes.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, an empty figure, embedded data that differs from src/inputs/derived.json, the in-page NTT
// disagreeing with recompute.py, a calculator readout that does not recompute, a quoted number missing from the text,
// an animation that does not autoplay in view or that moves under reduced motion.
// Adapted from the reference article folder: the generic loop kept, the data and motion checks are this page's.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const file = path.resolve(process.argv[2]); const src = path.dirname(file) + '/src';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined, args: ['--no-sandbox'] });
let fail = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_buddy|ERR_FILE_NOT_FOUND|net::/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + file); await sleep(300);
  for (const t of await p.$$eval('#tabs button[data-t]', bs => bs.map(b => b.dataset.t))) {
    await p.$eval(`#tabs button[data-t=${t}]`, b => b.click()); await sleep(200);
    await p.$$eval(`#${t} details`, ds => ds.forEach(d => d.open = true));
    // every control: animation buttons, step-list items, mode switches, the slider at its ends and middle
    await p.$$eval(`#${t} .an-ctl button, #${t} ol.sx > li, #${t} .seg button`, bs => bs.forEach(b => b.click()));
    await p.$$eval(`#${t} input[type=range]`, rs => rs.forEach(r => { for (const v of [r.min, r.max, (+r.min + +r.max) >> 1]) { r.value = v; r.dispatchEvent(new Event('input')) } }));
    await p.$$eval(`#${t} .seg button:first-child`, bs => bs.forEach(b => b.click()));
    await sleep(150);
    const bad = await p.$eval('#' + t, el => (el.innerText.match(/\bNaN\b|\bundefined\b|\bInfinity\b/) || [''])[0]);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    const small = await p.$$eval(`#${t} svg text`, ts => ts.filter(x => x.getClientRects().length && parseFloat(getComputedStyle(x).fontSize) < 11).length);
    if (bad || side || small) errs.push(`${t}: ${bad ? 'found ' + bad : ''} ${side ? 'sideways scroll' : ''} ${small ? small + ' svg labels under 11 px' : ''}`);
  }
  await p.$eval('#tabs button[data-t=t-read]', b => b.click()); await sleep(100);
  const empty = await p.$$eval('#t-read .wp-fig div[id$="-svg"]', ds => ds.filter(d => !d.querySelector('svg')).map(d => d.id));
  if (empty.length) errs.push('empty figures: ' + empty.join(', '));
  if (!(await p.evaluate(() => window.WM_NTT_OK))) errs.push('in-page NTT differs from recompute.py');
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push('jsErr: ' + box);
  console.log(scheme, width, errs.length ? errs : 'clean'); if (errs.length) fail = 1; await p.close();
}
// ---- data checks ----
const html = fs.readFileSync(file, 'utf8');
const text = html.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, '').replace(/&times;/g, '×').replace(/&minus;/g, '−');
const Dd = JSON.parse(fs.readFileSync(src + '/inputs/derived.json', 'utf8'));
const emb = JSON.parse(html.match(/window\.ARTICLE=(\{[\s\S]*?\});\n/)[1]).der;
for (const k of ['ntt', 'rec', 'baby_x', 'main_x', 'best', 'h22']) if (JSON.stringify(emb[k]) !== JSON.stringify(Dd[k])) { console.log('embedded data differs:', k); fail = 1 }
if (emb.gad.length !== Dd.gad.length || emb.gad.some((r, i) => r.baby_saved !== Dd.gad[i].baby_saved || r.main_lost !== Dd.gad[i].main_lost)) { console.log('embedded gadget counts differ'); fail = 1 }
// numbers the prose and captions quote, from derived.json
const need = ['7006652', '32, 52, 61, 60, 34, 16, 5, 0', '10, 329, 298, 126, 2, 271, 43, 301', '26, 24, 298, 322, 2, 83, 43, 277', '226', '295',
  'h = 10', 'h = 22', '10,648', '11,249,136,760,400', '3,206', '8.71', '4.04', '4.18', '2−31.15', '6.13', '2−46', '42.7', '85.3'];
const lit = { '10,648': String(Dd.h22.m).replace(/\B(?=(\d{3})+(?!\d))/g, ','), '11,249,136,760,400': String(Dd.h22.W).replace(/\B(?=(\d{3})+(?!\d))/g, ','), '3,206': String(Dd.h22.axes_digits).replace(/\B(?=(\d{3})+(?!\d))/g, ',') };
for (const [k, v] of Object.entries(lit)) if (k !== v) { console.log('quoted', k, 'but derived', v); fail = 1 }
if (Dd.h22.frac !== '8.71e-10' || Dd.best.frac !== '4.04e-9' || Dd.best.kappa !== '4.18e-10' || Dd.best.log2kappa !== '-31.15' || Dd.gal[0].log2log2n !== '6.13e54' || Dd.ecc.gain !== '42.7') { console.log('derived numbers changed: update the prose'); fail = 1 }
for (const n of need) if (!text.includes(n)) { console.log('number missing from the page text:', n); fail = 1 }
// the calculator against the same leading terms, computed here independently
{ const p = await b.newPage(); await p.goto('file://' + file); await sleep(200);
  const g = await p.evaluate(() => [[1, 0], [3, 2], [4, 2], [5, 4], [6, 4]].map(([k, r]) => window.WM_CALC.gain('mul', k, 30, r)));
  const s = 30, lg = Math.log2, kar = Math.pow(2, (2 - lg(3)) * s), ss = lg(s);
  const want = [Math.round(kar).toLocaleString('en-US') + ' faster', Math.round(Math.pow(4, 5) / ss).toLocaleString('en-US') + ' slower', ss.toFixed(1) + ' faster', '1 + 5.5×10^−55', Math.sqrt(s).toFixed(1) + ' faster'];
  if (JSON.stringify(g) !== JSON.stringify(want)) { console.log('calculator readouts', g, 'expected', want); fail = 1 }
  for (const q of ['5,600', '4.9', '209', '1,024', '5.5', '323 million']) if (!text.includes(q)) { console.log('calculator number missing from prose:', q); fail = 1 }
  await p.close(); }
// ---- motion: each animation autoplays once in view, none moves under reduced motion ----
for (const rm of ['no-preference', 'reduce']) {
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: rm }]);
  await p.goto('file://' + file); await sleep(300);
  for (const id of await p.$$eval('#t-read .an-ctl', cs => cs.map(c => c.id))) {
    await p.$eval('#' + id, c => c.closest('figure').scrollIntoView({ block: 'center' })); await sleep(1500);
    const playing = await p.$eval('#' + id + '-p', b => /Pause/.test(b.textContent));
    if (rm === 'reduce' && playing) { console.log(id, 'moves under reduced motion'); fail = 1 }
    if (rm !== 'reduce' && !playing) { console.log(id, 'does not autoplay in view'); fail = 1 }
    const n = await p.$eval('#' + id + '-s', s => +s.max + 1), li = await p.$eval('#' + id, c => { const f = c.closest('.s3sp'); const ol = f && f.querySelector('ol.sx'); return ol ? ol.children.length : 0 });
    if (n !== li) { console.log(id, 'steps', n, 'but step list items', li); fail = 1 }
  }
  console.log('motion', rm, 'checked'); await p.close();
}
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
