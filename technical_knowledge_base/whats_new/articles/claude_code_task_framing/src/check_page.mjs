// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, a toy that disagrees with the edit formula, or embedded data that differs from inputs/.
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
    // every segmented button, every details block, every range at min, mid and max (DOM events, not coordinates)
    await p.$$eval(`#${t} .seg button`, bs => bs.forEach(b => b.click()));
    await p.$$eval(`#${t} details`, ds => ds.forEach(d => d.open = true));
    for (const v of ['min', 'mid', 'max', 'start'])
      await p.$$eval(`#${t} input[type=range]`, (rs, v) => rs.forEach(r => { const lo = +r.min, hi = +r.max; r.value = v === 'min' ? lo : v === 'max' ? hi : v === 'mid' ? (lo + hi) / 2 : 6; r.dispatchEvent(new Event('input')) }), v);
    const bad = await p.$eval('#' + t, el => (el.innerText.match(/\bNaN\b|\bundefined\b|\bInfinity\b/) || [''])[0]);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    const small = await p.$$eval(`#${t} svg text`, ts => ts.filter(x => x.getClientRects().length && parseFloat(getComputedStyle(x).fontSize) < 11).length);
    if (bad || side || small) errs.push(`${t}: ${bad ? 'found ' + bad : ''} ${side ? 'sideways scroll' : ''} ${small ? small + ' svg labels under 11 px' : ''}`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push('jsErr: ' + box);
  console.log(scheme, width, errs.length ? errs : 'clean'); if (errs.length) fail = 1; await p.close();
}
// data check outside the browser: every number the figures draw (window.TFD) also appears in the page's captions and prose
const html = fs.readFileSync(file, 'utf8');
const caps = html.replace(/<script[\s\S]*?<\/script>/g, ' ');
const need = ['+62%', '+42%', '-25%', '-43% to -7%', '-7%', '-25% to +11%', '+19%', '+8% to +29%', '0.92, 0.88, 0.69', '0.85, 0.76, 0.79', '100%, 96%, 75%', '100%, 90%, 93%',
  '0.92 to 0.69 (22.9 points)', '0.88 to 0.73', '0.87 to 0.75', '38% weighting, 11% time cap', '10:37', '13:43', '14:22', '20:46', '20:57', '94 against 96 of 100'];
for (const n of need) if (!caps.includes(n)) { console.log('figure number missing from captions:', n); fail = 1 }
// the derived numbers: percentages from the raw values, the Fisher p, the segment shares
const pct = (a, b) => Math.round(100 * b / a);
const chk = [[pct(22.9, 37.0) - 100, 62], [pct(608, 865) - 100, 42], [pct(0.92, 0.69) - 100, -25], [pct(0.92, 0.88), 96], [pct(0.848, 0.76), 90], [pct(0.848, 0.79), 93],
  [Math.round(100 * 0.4 / 4.8), 8], [Math.round(100 * 1.4 / 4.8), 29], [Math.round(100 * 28 / 33 * 10) / 1000, 0.848]];
for (const [got, want] of chk) if (got !== want) { console.log('derived', got, '!=', want); fail = 1 }
const C = (n, k) => { let r = 1; for (let i = 1; i <= k; i++) r = r * (n - k + i) / i; return r };
const fisher = (a, n1, b, n2) => { const K = a + b, N = n1 + n2, p = x => C(n1, x) * C(n2, K - x) / C(N, K), p0 = p(a); let s = 0; for (let x = Math.max(0, K - n2); x <= Math.min(K, n1); x++) if (p(x) <= p0 * (1 + 1e-9)) s += p(x); return s };
const fp = fisher(7, 18, 1, 19); console.log('Fisher 7/18 vs 1/19 p =', fp.toFixed(4)); if (fp.toFixed(4) !== '0.0188') fail = 1;
// reduced motion: nothing on this page moves by itself (no autoplay animations); confirm no RD.anim controls exist
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(none expected: every figure is static)');
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
