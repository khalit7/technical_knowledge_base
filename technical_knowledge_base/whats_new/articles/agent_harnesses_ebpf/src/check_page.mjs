// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, a figure number missing from the captions, or embedded data that differs from inputs/.
// Adapted from the reference article folder: the generic loop kept, the data checks are this page's.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const file = path.resolve(process.argv[2]); const src = path.dirname(file) + '/src';
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let fail = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_buddy|ERR_FILE_NOT_FOUND/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + file); await new Promise(r => setTimeout(r, 300));
  for (const t of await p.$$eval('#tabs button[data-t]', bs => bs.map(b => b.dataset.t))) {
    await p.$eval(`#tabs button[data-t=${t}]`, b => b.click()); await new Promise(r => setTimeout(r, 200));
    await p.$$eval(`#${t} .seg button`, bs => bs.forEach(b => b.click()));
    await p.$$eval(`#${t} details`, ds => ds.forEach(d => d.open = true));
    for (const v of ['min', 'mid', 'max'])
      await p.$$eval(`#${t} input[type=range]`, (rs, v) => rs.forEach(r => { const lo = +r.min, hi = +r.max; r.value = v === 'min' ? lo : v === 'max' ? hi : (lo + hi) / 2; r.dispatchEvent(new Event('input')) }), v);
    const bad = await p.$eval('#' + t, el => (el.innerText.match(/\bNaN\b|\bundefined\b|\bInfinity\b/) || [''])[0]);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    const small = await p.$$eval(`#${t} svg text`, ts => ts.filter(x => x.getClientRects().length && parseFloat(getComputedStyle(x).fontSize) < 11).length);
    if (bad || side || small) errs.push(`${t}: ${bad ? 'found ' + bad : ''} ${side ? 'sideways scroll' : ''} ${small ? small + ' svg labels under 11 px' : ''}`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push('jsErr: ' + box);
  console.log(scheme, width, errs.length ? errs : 'clean'); if (errs.length) fail = 1; await p.close();
}
// --- data checks outside the browser ---
const html = fs.readFileSync(file, 'utf8');
const caps = html.replace(/<script[\s\S]*?<\/script>/g, ' ');
// 1. every number the figures draw also appears in the page's captions or prose
const need = ['2,625 of 2,625 bad accepted', '0 of 1,829 good rejected', '7 of 8 and 0 of 8', '2 of 8 and 4 of 8', '6 of 2,625 and 2 of 1,829',
  '0 of 108 and 0 of 50', '0 of 60 and 10 of 30', '0 of 60 and 29 of 30', '0 of 2,625 and 0 of 1,829',
  '22 calls, compactions after calls 8, 10, 12, 17, 19 and 21, peak 88,724 tokens, 0/150 tests',
  '128 calls, compactions after calls 10, 14, 18, 28, 29, 36, 43, 55, 63 and 87, peak 97,262 tokens, 147/150 tests',
  '$0.188 and $0.167', '$0.143 and $0.096', '$0.284 (0/3, cold cache) and $0.201', '$0.012 and $0.015', '$0.240 and $0.141', '$0.436 and $0.554'];
for (const n of need) if (!caps.includes(n)) { console.log('figure number missing from captions:', n); fail = 1 }
// 2. the figure data the page ships equals the post's own figure data kept in src/inputs/
const EBD = JSON.parse(html.match(/window\.EBD=(\{[\s\S]*?\});\n/)[1].replace(/\/\/[^\n]*\n/g, '\n').replace(/(\w+):/g, '"$1":').replace(/'/g, '"'));
const saw = JSON.parse(html.match(/window\.ARTICLE=(\{[\s\S]*?\});\n/)[1]).saw;
const inp = JSON.parse(fs.readFileSync(src + '/inputs/sawtooth.json', 'utf8'));
if (JSON.stringify(saw) !== JSON.stringify(inp)) { console.log('sawtooth data differs from inputs/sawtooth.json'); fail = 1 }
const peaks = [Math.max(...saw.def.s), Math.max(...saw.ext.s)];
if (peaks[0] !== 88724 || peaks[1] !== 97262) { console.log('sawtooth peaks', peaks); fail = 1 }
if (saw.def.s.length !== 22 || saw.ext.s.length !== 128) { console.log('sawtooth lengths', saw.def.s.length, saw.ext.s.length); fail = 1 }
// 3. the guardrail rows: the verifier is the only check with no bad edit accepted and no good edit rejected over all 4,454
const full = EBD.guard.filter(g => g[2] === 2625);
const exact = full.filter(g => g[1] === 0 && g[3] === 0).map(g => g[0]);
if (exact.length !== 2 || !exact.includes('ext verifier') || !exact.includes('Regression suites A and B')) { console.log('exact-on-all rows', exact); fail = 1 }
if (full.find(g => g[0] === 'Crash rollback')[1] !== 2625) { console.log('crash rollback count'); fail = 1 }
if (EBD.guard.reduce((a, g) => a + (g[2] === 2625 ? 0 : 1), 0) !== 5) { console.log('sampled rows'); fail = 1 }
// 4. derived numbers in the prose
const near = (a, b, e) => Math.abs(a - b) <= e;
if (!near(2625 + 1829, 4454, 0)) { console.log('edit split'); fail = 1 }                       // 4,454 edits = 2,625 bad + 1,829 valid
if (!near(Math.round(23 / 25 * 100), 92, 0) || !near(Math.round(13 / 25 * 100), 52, 0)) { console.log('92/52 as runs of 25'); fail = 1 }
if (!near(104276 / 500961, 0.208, 0.001)) { console.log('admitted share'); fail = 1 }
if (!near(0.436 / 0.30 - 1, 0.454, 0.005) || !near(0.554 / 0.30 - 1, 0.847, 0.005)) { console.log('Exo overspend 45% and 85%'); fail = 1 }
if (!near(0.00882 / 0.0029, 3.04, 0.01)) { console.log('more-itertools ratio'); fail = 1 }     // the effort table's cheapest level is by cost
// reduced motion: this page has no self-playing animation
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(none expected: every figure is static)');
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
