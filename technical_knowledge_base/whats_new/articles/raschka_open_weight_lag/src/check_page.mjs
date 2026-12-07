// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, embedded lags that differ from src/inputs/lags.json, or a figure number missing from
// the captions. Adapted from the reference article folder: the generic loop kept, the data checks are this page's.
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
    const empty = await p.$$eval(`#${t} figure div[id$="-svg"]`, ds => ds.filter(d => !d.querySelector('svg')).map(d => d.id));
    if (bad || side || small || empty.length) errs.push(`${t}: ${bad ? 'found ' + bad : ''} ${side ? 'sideways scroll' : ''} ${small ? small + ' svg labels under 11 px' : ''} ${empty.length ? 'empty figures ' + empty : ''}`);
  }
  // the Reading tab again, so the next page in this browser profile does not open on Further reading
  await p.$eval('#tabs button[data-t=t-read]', b => b.click());
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push('jsErr: ' + box);
  console.log(scheme, width, errs.length ? errs : 'clean'); if (errs.length) fail = 1; await p.close();
}
// data check outside the browser: the page ships exactly recompute.py's output, and every lag it draws is in the prose
const html = fs.readFileSync(file, 'utf8');
const L = JSON.parse(fs.readFileSync(src + '/inputs/lags.json', 'utf8'));
const shipped = JSON.parse(html.match(/window\.ARTICLE=(\{.*?\});/s)[1]).lags;
if (JSON.stringify(shipped) !== JSON.stringify(L)) { console.log('embedded lags differ from inputs/lags.json'); fail = 1 }
const caps = html.replace(/<script[\s\S]*?<\/script>/g, ' ');
for (const r of L.rows) {
  for (const n of [r.n, String(r.lag), r.m]) if (!caps.includes(n)) { console.log('missing from the page text:', r.n, n); fail = 1 }
}
for (const n of ['93 days', '177 days', '153 days', '222 days', '84 days', '46 days', '64 to 175', '130 days'])
  if (!caps.includes(n)) { console.log('figure or prose number missing:', n); fail = 1 }
// the derived numbers: every lag is the difference of the two dates, and the alternatives are too
const day = s => Date.UTC(...s.split('-').map((v, i) => i === 1 ? +v - 1 : +v)) / 864e5;
for (const r of L.rows) if (day(r.w) - day(r.md) !== r.lag) { console.log('lag does not match its dates', r.n); fail = 1 }
for (const a of L.alt) if (day(a[4]) - day(a[3]) !== a[2]) { console.log('alternative lag does not match its dates', a[0], a[1]); fail = 1 }
if (L.asof['Amazon Ergo'] - L.asof['Kimi K3.1 Pro'] !== L.cn_us_gap) { console.log('China/US gap wrong'); fail = 1 }
console.log('lags recomputed from dates: ok, median', L.median, 'China/US gap', L.cn_us_gap, 'days');
// reduced motion: nothing on this page moves by itself (every figure is static)
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(none expected: every figure is static)');
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
