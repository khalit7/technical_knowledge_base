// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, embedded data that differs from src/inputs/derived.json, a recomputed number that differs
// from the post, or a figure number missing from the page text. Clicks every segmented button.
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
// 1. the page embeds exactly the recomputed numbers
const emb = JSON.parse(html.match(/window\.ARTICLE=(\{[\s\S]*?\});\n/)[1]);
if (JSON.stringify(emb.der) !== JSON.stringify(Dd)) { console.log('embedded derived data differs'); fail = 1 }
// 2. the post's own printed numbers recompute from the public data
const RT = Dd.rteb, G = Dd.gdpx, E = Dd.epoch, S = Dd.deepswe;
const want = [[RT.docs, 1998], [RT.docs_with_duplicate, 1856], [RT.max_credited_per_query, 1], [RT.q63_copy_identical, true], [RT.ndcg_rank2.toFixed(3), '0.631'],
  [S.chars, 4561], [S.code_spans, 122], [JSON.stringify(G.opus_scores), '[0,1,0.034327]'], [G.opus_mean.toFixed(3), '0.345'], [Math.max(...G.argon_minutes) <= 480, true],
  [E.article_list.Flawed + E.article_list.Verified, 19]];
want.forEach(([g, w], i) => { if (g !== w) { console.log('recompute', i, 'got', g, 'want', w); fail = 1 } });
// 3. every figure number appears in the page text (captions, steps or prose)
const need = ['1,856 of the 1,998', '855 groups: 789 pairs, 60 of four, 5 of six, 1 of eight', '0.631', '4,561 characters, 122', '0, 1.0 and 0.034', '0.345', '479.8, 479.5 and 476.6 minutes',
  '16 Flawed, 10 Verified, 10 Not enough info', '12 Flawed, 7 Verified', String(E.total) + ' reviews', '0.148', '1/log2(3)'];
for (const n of need) if (!caps.includes(n)) { console.log('number missing from the page text:', n); fail = 1 }
// 4. no autoplaying motion: every figure is static
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(none expected: every figure is static)');
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
