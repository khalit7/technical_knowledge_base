// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, an in-browser C(r) that disagrees with recompute.py, embedded data that differs from
// inputs/, or a prose number that recompute.json does not give. Generic loop from the weight_space_programming page.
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
      await p.$$eval(`#${t} input[type=range]`, (rs, v) => rs.forEach(r => { const lo = +r.min, hi = +r.max; r.value = v === 'min' ? lo : v === 'max' ? hi : v === 'mid' ? Math.round((lo + hi) / 2) : 6; r.dispatchEvent(new Event('input')) }), v);
    const bad = await p.$eval('#' + t, el => (el.innerText.match(/\bNaN\b|\bundefined\b|\bInfinity\b/) || [''])[0]);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    const small = await p.$$eval(`#${t} svg text`, ts => ts.filter(x => x.getClientRects().length && parseFloat(getComputedStyle(x).fontSize) < 11).length);
    if (bad || side || small) errs.push(`${t}: ${bad ? 'found ' + bad : ''} ${side ? 'sideways scroll' : ''} ${small ? small + ' svg labels under 11 px' : ''}`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push('jsErr: ' + box);
  if (scheme === 'dark') {
    // the live C(r) equals recompute.py's closed form at every rank the post measured (and 1, 8, 32)
    const RC = JSON.parse(fs.readFileSync(src + '/inputs/recompute.json', 'utf8'));
    const js = await p.evaluate(rs => rs.map(r => window.LSCAP.C(r)), RC.C_vproj.map(x => x.rank));
    RC.C_vproj.forEach((x, i) => { if (Math.abs(js[i] - x.mp) > 0.06) errs.push(`C(${x.rank}) js ${js[i]} != recompute ${x.mp}`) });
    // the slider opens on rank 128 and shows Figure 3's 23.9 KB
    await p.$eval('#ls-r', r => { r.value = 6; r.dispatchEvent(new Event('input')) });
    const out = await p.$eval('#ls-capout', e => e.innerText); if (!/23\.9 KB/.test(out) || !/0\.97/.test(out)) errs.push('rank 128 readout ' + out.replace(/\s+/g, ' '));
  }
  console.log(scheme, width, errs.length ? errs : 'clean'); if (errs.length) fail = 1; await p.close();
}
// data check outside the browser: the embedded data equals inputs/, and prose numbers match recompute.json
const html = fs.readFileSync(file, 'utf8');
const m = html.match(/window\.ARTICLE=(\{.*?\});\n/s); const A = JSON.parse(m[1]);
const RC = JSON.parse(fs.readFileSync(src + '/inputs/recompute.json', 'utf8')), F = JSON.parse(fs.readFileSync(src + '/inputs/figures.json', 'utf8'));
const same = JSON.stringify(A.lora.f7) === JSON.stringify(RC.fig7) && A.lora.f8.length === RC.fig8.length &&
  A.lora.f8.every((d, i) => d.pred === RC.fig8[i].pred && d.meas === RC.fig8[i].meas && d.bits === RC.fig8[i].bits) &&
  JSON.stringify(A.lora.synth.top_mlp) === JSON.stringify(F.fig8.top_mlp.synth_points);
const f2 = x => x.toFixed(2), r4 = RC.fig4, rf = RC.fig4_refit;
const prose = [
  ['5 of the 15 points', RC.fig8_within5 + ' of the 15 points'], ['too high for 13', 'too high for ' + RC.fig8_over],
  ['The median error is 12%', 'The median error is ' + Math.round(RC.fig8_median_abs_err) + '%'],
  ['in 6 of the 15 points', 'in ' + RC.fig8_outside_tested.length + ' of the 15 points'],
  ['378,194 bits', Math.round(RC.full_rank_bits).toLocaleString('en-GB') + ' bits'],
  ['2,153 bits per rank', Math.round(RC.slope_lowrank_bits).toLocaleString('en-GB') + ' bits per rank'],
  ['1.4014 for 512', RC.bpp_low_vproj + ' for 512'], ['1.3211 for 1024', RC.bpp_low_upproj + ' for 1024'],
  ['within 0.3% from rank 4 up and 0.42% at rank 1', 'within ' + RC.mp_vs_mc_max_abs_pct_r4up + '% from rank 4 up and ' + Math.abs(RC.mp_vs_mc_r1_pct) + '% at rank 1'],
  ['read 1.65, 2.10, 2.40, 2.55, 2.82 and 2.85', 'read ' + r4.slice(1).map(r => f2(r.bpp_16k)).join(', ').replace(/, ([^,]*)$/, ' and $1')],
  ['gives 1.76, 2.44, 2.55, 2.74, 3.22 and 3.31', 'gives ' + rf.map(r => f2(r.bpp_inf_refit)).join(', ').replace(/, ([^,]*)$/, ' and $1')],
  ['1.72 times per parameter observed, 1.87 extrapolated', RC.superadd_16k + ' times per parameter observed, ' + RC.superadd_inf + ' extrapolated'],
  ['7.5% above at rank 4', ((RC.fig3[0].ratio - 1) * 100).toFixed(1) + '% above at rank 4'],
];
for (const [onPage, fromData] of prose) if (onPage !== fromData || !html.includes(onPage)) { console.log('prose number', onPage, '| data says', fromData, '| on page', html.includes(onPage)); fail = 1 }
console.log('embedded data', same ? 'matches inputs/figures.json and recompute.json' : 'DIFFERS'); if (!same) fail = 1;
// reduced motion: nothing on this page moves by itself (no autoplay animations); confirm no RD.anim controls exist
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(none expected: the figures are static and the capacity curve is a widget)');
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
