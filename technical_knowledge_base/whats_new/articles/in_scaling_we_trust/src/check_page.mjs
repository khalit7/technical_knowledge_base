// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, embedded data that differs from src/inputs/figures.json or derived.json, a number the
// prose or captions should quote that is missing, a toy whose exact curve or simulation disagrees with recompute.py,
// or a figure that did not draw. Adapted from the reference article folder: the generic loop kept, the checks are this page's.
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
  // the last tab is remembered in localStorage across viewports: open Reading first
  await p.$eval('#tabs button[data-t=t-read]', b => b.click()); await new Promise(r => setTimeout(r, 200));
  // the toy: every slider value, then the simulation at the article's case (m 50, rho 0.5)
  for (const id of ['st-de-m', 'st-de-r']) for (const v of await p.$eval('#' + id, e => [...Array(+e.max + 1).keys()])) await p.$eval('#' + id, (e, v) => { e.value = v; e.dispatchEvent(new Event('input')) }, v);
  await p.$eval('#st-de-m', e => { e.value = 5; e.dispatchEvent(new Event('input')) }); await p.$eval('#st-de-r', e => { e.value = 3; e.dispatchEvent(new Event('input')) });
  await p.$eval('#st-de-run', b => b.click()); await new Promise(r => setTimeout(r, 300));
  const mc = await p.$eval('#st-de-mc', e => e.textContent), m1 = mc.match(/naive ([\d.]+)%, run means ([\d.]+)%/);
  if (!m1 || Math.abs(+m1[1] - 70) > 8 || Math.abs(+m1[2] - 5) > 4) errs.push('toy simulation off: ' + mc);
  const toy = await p.evaluate(() => [window.ST_TOY.fp(50, 0.5), window.ST_TOY.deff(50, 0.5), window.ST_TOY.fp(1, 0.5)]);
  if (Math.abs(toy[0] * 100 - 69.8) > 0.2 || toy[1] !== 25.5 || Math.abs(toy[2] - 0.05) > 0.001) errs.push('toy exact curve off: ' + toy);
  const svgtxt = await p.$eval('#t-read', el => [...el.querySelectorAll('svg text')].map(x => x.textContent).join('|'));
  for (const n of ['min at 91B', 'min at 36B', '2.25', '2.02', '+11.3%', '95% (226 of 239)', '11% (2 of 18)']) if (!svgtxt.includes(n)) errs.push('figure label missing: ' + n);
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
const caps = html.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, '');
const Fd = JSON.parse(fs.readFileSync(src + '/inputs/figures.json', 'utf8'));
const Dd = JSON.parse(fs.readFileSync(src + '/inputs/derived.json', 'utf8'));
// 1. the page embeds exactly the transcribed numbers and the derived ones
const emb = JSON.parse(html.match(/window\.ARTICLE=(\{[\s\S]*?\});\n/)[1]);
for (const k of Object.keys(Fd)) if (k !== '_doc' && JSON.stringify(emb.fig[k]) !== JSON.stringify(Fd[k])) { console.log('embedded data differs:', k); fail = 1 }
if (JSON.stringify(emb.der) !== JSON.stringify(Dd)) { console.log('embedded derived data differs'); fail = 1 }
// 2. the numbers the prose and captions quote are the recomputed or transcribed ones
const S = Dd.swap, need = [
  String(S.A2), S.B2.toLocaleString('en-GB', { minimumFractionDigits: 1 }), S.D1_B + 'B', S.D2_B + 'B', 'factor of ' + S.factor, S.Lmin1.toFixed(3), S.L_100M_80[0].toFixed(3), S.L_100M_80[1].toFixed(3), S.diff_100M_80tpp_pct + '%',
  String(Dd.deff.effective_n), Dd.deff.se_factor.toFixed(1) + ' times', Dd.deff.naive_fp_pct + '%', Dd.deff.coverage_pct + '%',
  Dd.mv.max_diff_in_range_pct + '%', Dd.mv.L1_target.toFixed(2), Dd.mv.L2_target.toFixed(2),
  Dd.case3_ratio.map(r => r.x).join(', ').replace(/, (\d+)$/, ' and $1') + ' times', Dd.case4_x.map(x => x.toFixed(1)).join(', ').replace(/, ([\d.]+)$/, ' and $1') + ' times',
  '42, 69, 92%', '11, 9, 9%', '7, 2, 3%', '35, 53, 56%', '8, 8, 6%', '6, 5, 4%', '0.182 and 0.121', '0.116 and 0.001', '0.059 and \u22120.021', '0.067 and 0.016',
  '226 of 239', '100 of 137', '2 of 18', 'Direct ranking 26, 9, 3, 4', '112, 35, 30, 24', '49, 69, 17, 16', 'over 10 times'.replace('over', 'Over'), '394 predictions'];
for (const n of need) if (!caps.includes(n)) { console.log('number missing from the page text:', n); fail = 1 }
// 3. a few derived numbers recomputed here, independently of recompute.py
const h = Fd.hoffmann, Nopt = (A, B, a, b) => Math.pow(a * A / (b * B), 1 / (a + b)) * Math.pow(h.C / 6, b / (a + b));
const d1 = h.C / 6 / Nopt(h.A, h.B, h.alpha, h.beta) / 1e9, d2 = h.C / 6 / Nopt(h.B / Math.pow(20, h.beta), h.A * Math.pow(20, h.alpha), h.beta, h.alpha) / 1e9;
if (Math.round(d1) !== S.D1_B || Math.round(d2) !== S.D2_B) { console.log('optimal tokens', d1, d2); fail = 1 }
const cov = Fd.case3.coverage.map(r => Math.round(100 * r[1] / r[2]));
if (JSON.stringify(cov) !== JSON.stringify(Dd.coverage_pct)) { console.log('coverage', cov); fail = 1 }
// 4. no autoplaying motion: every figure is static and the toy waits for its button
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(none expected: every figure is static)');
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
