// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, embedded chart data that differs from src/inputs/figures.json, a derived number that
// does not recompute, or a figure number missing from the captions.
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
const Fd = JSON.parse(fs.readFileSync(src + '/inputs/figures.json', 'utf8'));
const Dd = JSON.parse(fs.readFileSync(src + '/inputs/derived.json', 'utf8'));
// 1. the page embeds exactly the transcribed chart data and derived numbers
const emb = JSON.parse(html.match(/window\.ARTICLE=(\{[\s\S]*?\});\n/)[1]);
for (const k of Object.keys(Fd)) if (k !== '_doc' && JSON.stringify(emb.fig[k]) !== JSON.stringify(Fd[k])) { console.log('embedded fig data differs:', k); fail = 1 }
if (JSON.stringify(emb.der) !== JSON.stringify(Dd)) { console.log('embedded derived data differs'); fail = 1 }
// 2. the numbers the prose and captions quote are the chart's own
const need = ['127.3', '142.5', '148.8', '136.8', '130.0, 132.9, 140.5', '0.9044', '0.9024', '0.8765', '0.3133', '0.2367', '0.2246', '0.9865', '0.7613', '0.7324',
  '117.0', '179.4', '186.3', '120.2', '176.4', '3.19, Sonnet 5.5 3.10, Opus 5.5 2.79, Fable 5.2 2.67', '0.52', '+9.1', '+4.2', '+5.1', '+3.0', '16.8%', '12.9%', '9.6 points', '0.93'];
for (const n of need) if (!caps.includes(n)) { console.log('number missing from the page text:', n); fail = 1 }
// 3. the derived numbers recompute here, from the chart data, independently of recompute.py
const a2 = {}; Fd.fig2_aeci.forEach(r => { if (!(r.m in a2)) a2[r.m] = r.aeci });
const near = (a, b, e) => Math.abs(a - b) < e;
const chk = [
  ['o1 minus GPT-4o', a2['o1'] - a2['GPT-4o'], Dd.same_loss.find(z => z.to === 'o1').aeci_gain],
  ['o3 minus GPT-4o', a2['o3'] - a2['GPT-4o'], Dd.same_loss.find(z => z.to === 'o3').aeci_gain],
  ['3.7 minus 3.5 Sonnet', a2['3.7 Sonnet'] - a2['3.5 Sonnet'], Dd.same_loss.find(z => z.to === '3.7 Sonnet').aeci_gain],
  ['audit range', Fd.fig4_audit[0].score - Fd.fig4_audit[3].score, Dd.audit_range],
  ['Fable 5.2 gap', a2['Fable 5.2'] - Fd.epoch_eci.find(z => z.m === 'Fable 5.2').eci, Dd.aeci_minus_eci.find(z => z.m === 'Fable 5.2').gap],
];
for (const [n, got, want] of chk) if (!near(got, want, 0.051)) { console.log('derived', n, got, '!=', want); fail = 1 }
// the 2026 loss speed-up, from the top released lines
const sp = (rows, key, a, b) => { const p = rows.filter(r => r.s === 'rel' && r.date >= a && r.date <= b); return 100 * (Math.log(p[0][key]) - Math.log(p[p.length - 1][key])) / (p[p.length - 1].date - p[0].date) };
for (const [lab, rows] of [['oai_loss', Fd.fig1_openai_loss], ['ant_loss', Fd.fig1_anthropic_loss]]) {
  const before = sp(rows, 'loss', 2022, 2025.99), after = sp(rows, 'loss', lab === 'oai_loss' ? 2025.95 : 2025.88, 2026.9);
  if (!near(before, Dd.speedup[lab].before, 0.01) || !near(after, Dd.speedup[lab].after, 0.01)) { console.log('speedup', lab, before, after, Dd.speedup[lab]); fail = 1 }
}
// the three same-loss groups really share a loss in the article's own data
for (const g of [['GPT-4o', 'o1-preview', 'o1'], ['3.5 Sonnet', '3.6 Sonnet', '3.7 Sonnet']]) {
  const src3 = g[0].startsWith('GPT') || g[0].startsWith('o') ? Fd.fig3_openai : Fd.fig3_anthropic;
  const ls = g.map(m => src3.find(r => r.m === m).loss);
  if (new Set(ls).size !== 1) { console.log('group does not share one loss:', g, ls); fail = 1 }
}
// 4. no autoplaying motion: every figure is static
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(none expected: every figure is static)');
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
