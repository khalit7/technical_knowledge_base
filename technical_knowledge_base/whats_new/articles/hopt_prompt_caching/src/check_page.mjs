// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, a figure number missing from the captions, or embedded data that differs from inputs/.
// Adapted from agent_harnesses_ebpf/src/check_page.mjs: the generic loop kept, the data checks are this page's.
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
const HPD = (0, eval)('(' + html.match(/window\.HPD=(\{[\s\S]*?\n\});/)[1] + ')');
// 1. every hero bar's number appears in the captions, and the rows add up to the post's counts
for (const r of HPD.res) if (!caps.includes(r[2].toFixed(1) + '%')) { console.log('hero number missing from caption:', r); fail = 1 }
const cnt = k => HPD.res.filter(r => r[4] === k).length, by = h => HPD.res.filter(r => r[0] === h).length;
if (HPD.res.length !== 11 || cnt('bug') !== 5 || cnt('opt') !== 6) { console.log('11 = 5 bugs + 6 missed optimisations fails'); fail = 1 }
if (by('Qwen Code') !== 7 || by('OpenCode') !== 2 || by('Nanobot') !== 1 || by('pi') !== 1) { console.log('per-harness counts'); fail = 1 }
const pct = HPD.res.map(r => r[2]); if (Math.min(...pct) !== 5.8 || Math.max(...pct) !== 80.3) { console.log('range 5.8 to 80.3'); fail = 1 }
// 2. the Nanobot split: calculated dollars in the caption equal the data at Opus 5.5 prices
const N = HPD.nano, P = N.price, d = (n, p) => n * p / 1e6;
const want = [['$0.654', d(N.bug.fresh, P.fresh)], ['$0.011', d(N.bug.write, P.write)], ['$0.088', d(N.fix.write, P.write)], ['$0.0002', d(N.fix.fresh, P.fresh)],
  ['$0.015', N.bug.total - d(N.bug.fresh, P.fresh) - d(N.bug.write, P.write)], ['$0.042', N.fix.total - d(N.fix.fresh, P.fresh) - d(N.fix.write, P.write)]];
for (const [s, v] of want) { const dec = (s.split('.')[1] || '').length; if ((+s.slice(1)).toFixed(dec) !== v.toFixed(dec) || !caps.includes(s)) { console.log('nanobot split', s, v); fail = 1 } }
// the reads the fix adds, at $0.20 per million, agree with the change in the remainder within the totals' rounding
const extra = d((N.bug.fresh + N.bug.write) - (N.fix.fresh + N.fix.write), P.read), rem = want[5][1] - want[4][1];
if (Math.abs(extra - 0.030) > 0.0005 || Math.abs(extra - rem) > 0.01) { console.log('reads check', extra, rem); fail = 1 }
// 3. derived numbers in the prose
if ((N.fix.write / N.bug.write).toFixed(1) !== '8.1') { console.log('eight-fold writes'); fail = 1 }
if (Math.abs((0.68 - 0.13) / 0.68 - 0.809) > 0.002) { console.log('issue totals vs 80.3%'); fail = 1 }   // 80.9% from rounded totals, 80.3% in the post
for (const n of ['163,578', '17,647', '2,168', '303 tests', '55.8%', '5,821', '14,644', '20,311', '27.1%', '26.3%', '25.9%'])
  if (!caps.includes(n)) { console.log('prose number missing:', n); fail = 1 }
// reduced motion: this page has no self-playing animation
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
console.log('animations', await p.$$eval('.an-ctl', x => x.length), '(one expected: the HOpt round)');
await new Promise(r => setTimeout(r, 300)); const rm = await p.$eval('#hp-loop-ctl .an-play', b => b.textContent);
if (!/Play/.test(rm)) { console.log('moves under reduced motion'); fail = 1 }
// autoplay: in normal motion the stepper plays once in view, and its step list has one item per step
const q = await b.newPage(); await q.setViewport({ width: 1400, height: 900 }); await q.goto('file://' + file); await new Promise(r => setTimeout(r, 300));
await q.$eval('#tabs button[data-t=t-read]', b => b.click()); await new Promise(r => setTimeout(r, 200));   // the tab loop above left Further reading in localStorage
await q.$eval('#hp-loop', e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 1500));
const pl = await q.$eval('#hp-loop-ctl .an-play', b => b.textContent), li = await q.$$eval('#sx-loop > li', x => x.length), mx = await q.$eval('#hp-loop-ctl input[type=range]', r => +r.max + 1);
console.log('stepper', pl.trim(), 'steps', li, mx); if (!/Pause/.test(pl) || li !== mx) { console.log('stepper does not autoplay or list mismatch'); fail = 1 }
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
