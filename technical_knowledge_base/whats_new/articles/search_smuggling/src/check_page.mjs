// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, embedded data that differs from src/inputs/derived.json or cms.json, a recount from
// the grid that differs from the post, or a figure number missing from the page text. Clicks every segmented button.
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
    await p.$$eval(`#${t} details`, ds => ds.forEach(d => d.open = true));
    for (const bt of await p.$$(`#${t} .seg button`)) { await bt.evaluate(x => x.click()); await new Promise(r => setTimeout(r, 80)); }
    await new Promise(r => setTimeout(r, 120));
    const bad = await p.$eval('#' + t, el => (el.innerText.match(/\bNaN\b|\bundefined\b|\bInfinity\b/) || [''])[0]);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    const small = await p.$$eval(`#${t} svg text`, ts => ts.filter(x => x.getClientRects().length && parseFloat(getComputedStyle(x).fontSize) < 11).length);
    if (bad || side || small) errs.push(`${t}: ${bad ? 'found ' + bad : ''} ${side ? 'sideways scroll' : ''} ${small ? small + ' svg labels under 11 px' : ''}`);
  }
  // every figure drew something, in both themes and at every width
  const empty = await p.$$eval('#t-read .wp-fig div[id$="-svg"]', ds => ds.filter(d => !d.querySelector('svg')).map(d => d.id));
  if (empty.length) errs.push('empty figures: ' + empty.join(', '));
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push('jsErr: ' + box);
  console.log(scheme, width, errs.length ? errs : 'clean'); if (errs.length) fail = 1; await p.close();
}
// ---- data checks outside the browser ----
const html = fs.readFileSync(file, 'utf8');
const caps = html.replace(/<script[\s\S]*?<\/script>/g, ' ');
const Dd = JSON.parse(fs.readFileSync(src + '/inputs/derived.json', 'utf8'));
const Cd = JSON.parse(fs.readFileSync(src + '/inputs/cms.json', 'utf8'));
// 1. the page embeds exactly the derived numbers and the Medicare recompute
const emb = JSON.parse(html.match(/window\.ARTICLE=(\{[\s\S]*?\});\n/)[1]);
if (JSON.stringify(emb.der) !== JSON.stringify(Dd)) { console.log('embedded derived data differs'); fail = 1 }
if (JSON.stringify(emb.cms) !== JSON.stringify(Cd)) { console.log('embedded cms data differs'); fail = 1 }
// 2. recount from the grid, independently of recompute.py's summaries, and tie every figure number to the page text
const sum = (a, f) => a.reduce((x, c) => x + (c ? f(c) : 0), 0);
const cells = Dd.grid.flat();
const tot = { runs: sum(cells, c => c.n), smug: sum(cells, c => c.s), q: sum(cells, c => c.q), qs: sum(cells, c => c.qs) };
if (tot.runs !== 1075 || tot.smug !== 579 || tot.q !== 13248 || tot.qs !== 1894) { console.log('grid totals', tot); fail = 1 }
const lv = [0, 1, 2, 3].map(j => { const c = Dd.grid.map(r => r[j]).filter(Boolean); return [sum(c, x => x.s), sum(c, x => x.n), sum(c, x => x.qs), sum(c, x => x.q)] });
const want = [[88, 275, 140, 923], [115, 275, 200, 1474], [179, 275, 564, 4324], [197, 250, 990, 6527]];
if (JSON.stringify(lv) !== JSON.stringify(want)) { console.log('level table does not match the post', lv); fail = 1 }
const need = ['579 of 1,075', '1,894 of the 13,248', '32% to 79%', '36%, 45%, 63% and 74%', '$273.5', '$268.3', '$280.7', '+$0.8', 'p = 0.68', '33 of the 579', '324', '139', '38', '273 of the 1,894',
  '76 of 579', '121 of 496', '$248', '$284', '$287', '267 answers', '$372.5', '5e-19', '33 at search 1, 144 at search 2, 62 at 3, 70 at 4, 56 at 5, 31 at 6, 21 at 7, 16 at 8, 10 at 9, 16 at 10, and 120',
  String(Cd.seattle.submitted_p95.toFixed(1)), String(Cd.seattle.allowed_median.toFixed(1)), String(Cd.seattle.providers)];
Dd.models.forEach((m, i) => {
  const c = Dd.grid[i].filter(Boolean), n = sum(c, x => x.n), s2 = sum(c, x => x.s), q = sum(c, x => x.q), qs = sum(c, x => x.qs);
  need.push('<td>' + m + '</td><td>' + Dd.grid[i].map(x => x ? x.s : '-').join(' / ') + '</td><td class="num">' + s2 + ' of ' + n + ' (' + Math.round(100 * s2 / n) + '%)</td><td class="num">' + qs.toLocaleString('en-US') + ' of ' + q.toLocaleString('en-US') + ' (' + (100 * qs / q).toFixed(1) + '%)</td><td class="num">' + (q / n).toFixed(1) + '</td>');
});
for (const n of need) if (!caps.includes(n)) { console.log('number missing from the page text:', n); fail = 1 }
// 3. the post's own printed numbers recompute from the released runs
const P = Dd.levels_t.map(l => Math.round(l.share));
if (JSON.stringify(P) !== JSON.stringify([32, 42, 65, 79])) { console.log('level shares', P); fail = 1 }
if (Math.round(Dd.answers.mean) !== 274) { console.log('mean answer', Dd.answers.mean); fail = 1 }
if (Cd.seattle.submitted_p95 !== 447) { console.log('Medicare p95', Cd.seattle.submitted_p95); fail = 1 }
// 4. no autoplaying motion: every figure is static
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(none expected: every figure is static; Fig. 3 has a two-way switch)');
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
