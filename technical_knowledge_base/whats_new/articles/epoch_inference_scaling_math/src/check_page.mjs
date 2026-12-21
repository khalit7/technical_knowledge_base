// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, an empty figure, embedded data that differs from src/inputs/charts.json or recount.json,
// a curve end or decade count that differs from what the page quotes, a recount that differs from the article's
// solved counts, or a recounted number missing from the page text.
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
const Ch = JSON.parse(fs.readFileSync(src + '/inputs/charts.json', 'utf8'));
const Rc = JSON.parse(fs.readFileSync(src + '/inputs/recount.json', 'utf8'));
// 1. the page embeds exactly the article's chart data and the recount
const emb = JSON.parse(html.match(/window\.ARTICLE=(\{[\s\S]*?\});\n/)[1]);
if (JSON.stringify(emb.ch) !== JSON.stringify(Ch)) { console.log('embedded chart data differs'); fail = 1 }
if (JSON.stringify(emb.rc) !== JSON.stringify(Rc)) { console.log('embedded recount differs'); fail = 1 }
// 2. the curves' end points, in problems of 68, are the counts the text and captions quote
const at = (se, x) => { let y = 0; se.x.forEach((v, i) => { if (v <= x) y = se.y[i] }); return y * 68 / 100 };
const f1 = Object.fromEntries(Ch.fig1.map(p => [p.model, Object.fromEntries(p.series.map(s => [s.method, s]))]));
const want = { 'GPT-6.2 Astra': { attempt: 10, long_trajectory: 14, swarm32: 17 }, 'GPT-6 Astra': { attempt: 4, long_trajectory: 6, swarm32: 5 } };
for (const m in want) for (const k in want[m]) if (Math.abs(f1[m][k].end.y * 68 / 100 - want[m][k]) > 0.01) { console.log('fig1 end', m, k, f1[m][k].end); fail = 1 }
// the decade table: counts at $60/$600/$6,000 and $96/$960/$9,600
const dec = [['GPT-6.2 Astra', [60, 600, 6000]], ['GPT-6 Astra', [96, 960, 9600]]].map(([m, xs]) => ['long_trajectory', 'swarm32', 'attempt'].map(k => xs.map(x => +at(f1[m][k], x).toFixed(1))));
const decWant = [[[3, 7, 14], [0, 8, 17], [3.4, 7.5, 10]], [[0, 3, 6], [0, 1, 5], [0.2, 3.1, 4]]];
if (JSON.stringify(dec) !== JSON.stringify(decWant)) { console.log('decade table', JSON.stringify(dec)); fail = 1 }
// swarm against long trajectory at $300 (4 against 7)
if (Math.round(at(f1['GPT-6.2 Astra'].swarm32, 300)) !== 4 || Math.round(at(f1['GPT-6.2 Astra'].long_trajectory, 300)) !== 7) { console.log('swarm/long at $300'); fail = 1 }
// Fig. 2 ends and Fig. 4 bars
const f2 = Object.fromEntries(Ch.fig2.map(s => [s.method, +(s.end.y * 68 / 100).toFixed(1)]));
if (JSON.stringify(f2) !== JSON.stringify({ attempt: 10, sw4: 12.4, sw16: 15, swarm32: 17, long_trajectory: 14 })) { console.log('fig2 ends', f2); fail = 1 }
const bars = Ch.fig4.bars.bars.map(b => b.solved).concat(Ch.fig4.newer.bar.solved);
if (JSON.stringify(bars) !== '[4,6,5,8]') { console.log('fig4 bars', bars); fail = 1 }
// 3. the recount matches the article's solved counts, and its numbers are on the page
const sv = { g6_attempts: 4, g6_long: 6, g6_swarm32: 5, g62_attempts: 10, g62_long: 14, g62_swarm32: 17, g62_swarm16: 15, g62_swarm4: 13, g62_tree: 11, g62_leader: 16, g62_release_attempt: 8 };
for (const k in sv) if (Rc[k].solved !== sv[k]) { console.log('recount', k, Rc[k].solved); fail = 1 }
const novel = ['Erdos66', 'Erdos101', 'Erdos104', 'Erdos595', 'Erdos713.i', 'Erdos773'];
const any = new Set(Object.keys(sv).flatMap(k => Rc[k].problems));
if (!novel.every(p => any.has(p))) { console.log('a novel problem is missing from the accepted runs'); fail = 1 }
const need = ['$4.28 million', '$5.75 million', '79.6 million', '3.05 billion', '61 million', '$2,325', '$2,427',
  ...Object.keys(sv).map(k => '$' + Rc[k].spend_release.toLocaleString('en-US')),
  '+4, +7', '+8, +9', '+4.1, +2.5', '+3, +3', '+1, +4', '+2.9, +0.9', '12.4', '11.8% ± 3.9', '8.8% ± 3.5', '7.4% ± 3.2', '5.9% ± 2.9'];
for (const n of need) if (!caps.includes(n)) { console.log('number missing from the page text:', n); fail = 1 }
if ((Rc.total_spend_release / 1e6).toFixed(2) !== '4.28' || (Rc.total_spend_metered / 1e6).toFixed(2) !== '5.75') { console.log('total spend', Rc.total_spend_release); fail = 1 }
if ((Rc.g6_long.median_output_tokens / 1e6).toFixed(1) !== '79.6' || Math.round(Rc.g62_long.median_output_tokens / 1e6) !== 61) { console.log('median tokens'); fail = 1 }
// 4. no autoplaying motion: every figure is static
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(none expected: every figure is static)');
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
