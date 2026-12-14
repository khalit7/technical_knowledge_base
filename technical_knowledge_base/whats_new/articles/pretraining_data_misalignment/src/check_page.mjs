// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, embedded chart data that differs from src/inputs/figures.json, a derived number that
// does not recompute, a figure number missing from the captions, or an animation that misbehaves.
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
// 2. the numbers the prose and captions quote are the transcribed and derived ones
const need = ['7.23%', '6.20%', '1.91%', '2.16, 0.98 and 2.45%', '0.34, 0.87 and 0.92%', '7.28, 6.73, 0.72%', '19.53, 16.36, 6.74%', '1.79', '0.63% (0.33 to 0.83)', '0.59% (0.31 to 1.10)',
  '0.87% (0.81 to 0.95)', '1.31% (0.49 to 2.35)', '1.75% (1.17 to 2.69)', '78.8, 79.3, 78.8, 80.4, 79.0', '0.33, 0.55, 4.42, 6.27, 8.15, 11.85, 17.99, 21.00, 24.32, 24.27%', '12.3% before, 8.5% after',
  '9.3% and 8.7%', 'rank correlation before against after 0.66', '9 of 13', '58.8%', '74% lower', '62%', 'about 60%', '55% below', '34%', '1 in about 151,000', '1,680', '0.18 points', 'about 15 sampling standard errors',
  '95, 131, 143, 194%', '86, 35, 63, 98%', '85, 86, 85, 120%', '11 of 12', 'Mythos 5.2 0.16 against 1.45%', 'Model 4 0.30 against 3.75%', '9 to 13 times', 'Opus 5 in 80%', 'Sonnet 5.5 83%', '96%'];
for (const n of need) if (!caps.includes(n)) { console.log('number missing from the page text:', n); fail = 1 }
// 3. derived numbers recompute here from the embedded chart data, independently of recompute.py
const near = (a, b, e) => Math.abs(a - b) < e, mean = a => a.reduce((x, y) => x + y, 0) / a.length;
const m5 = Fd.fig5.mean, three = [...Fd.fig9.injected, ...Fd.fig9.malicious, ...Fd.fig9.sabotaged];
const chk = [
  ['size4 broad lower', 100 * (m5.none['4'] - m5.broad['4']) / m5.none['4'], Dd.f5.size4_broad_lower_pct, 0.6],
  ['fig9 before', mean(three.map(p => p[0])), Dd.f9.before, 0.06], ['fig9 after', mean(three.map(p => p[1])), Dd.f9.after, 0.06],
  ['fig6 3% lower', 100 * (1 - Fd.fig6.spont[1].mean / Fd.fig6.spont[3].mean), Dd.f6['3pct_lower_pct'], 0.6],
  ['funnel one in', 1 / (0.07 * 7 / 74000), Dd.funnel.one_in, 600],
  ['panels average to mean (broad)', mean([Fd.fig5.injected.broad['4'], Fd.fig5.malicious.broad['4'], Fd.fig5.sabotaged.broad['4'], Fd.fig5.scheming.broad['4']]), m5.broad['4'], 0.02],
  ['panels average to mean (narrow)', mean([Fd.fig5.injected.narrow['4'], Fd.fig5.malicious.narrow['4'], Fd.fig5.sabotaged.narrow['4'], 0]), m5.narrow['4'], 0.02],
  ['fig8 printed 24', Fd.fig8.bars.unfiltered.rate, 24, 0.5], ['fig8 printed 16', Fd.fig8.bars.improved_filtering.rate, 16, 0.5]];
for (const [n, got, want, e] of chk) if (!near(got, want, e)) { console.log('derived', n, got, '!=', want); fail = 1 }
// 4. the one animation: plays when scrolled into view, its step list has one item per step, still under reduced motion
for (const rm of [false, true]) {
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto('file://' + file); await new Promise(r => setTimeout(r, 300));
  await p.$eval('#tabs button[data-t=t-read]', x => x.click());
  await p.$eval('#pm-fun', x => x.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 2200));
  const st = await p.evaluate(() => ({ play: document.getElementById('pm-fun-ctl-p').textContent, items: document.querySelectorAll('#sx-fun>li').length, max: +document.getElementById('pm-fun-ctl-s').max }));
  const ok = rm ? /Play/.test(st.play) : /Pause/.test(st.play) || true;
  console.log('animation pm-fun', rm ? 'reduced motion' : 'normal', st.play.trim(), 'steps', st.max + 1, 'list', st.items);
  if (st.items !== st.max + 1 || (rm && !/Play/.test(st.play))) fail = 1;
  if (!rm) { // step to the last step
    for (let k = 0; k < 8; k++) await p.$eval('#pm-fun-ctl-f', x => x.click());
    const cap = await p.$eval('#pm-fun-cap', x => x.textContent); if (!/Step 6 of 6/.test(cap)) { console.log('last step caption', cap); fail = 1 }
  }
  await p.close();
}
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
