// The Reading tab: the three steppers play once in view, stop for the reader and reach every step from the list, and stay still under reduced motion; the sliders and
// buttons give the numbers of the text; the lab gives the counts its text names; every figure is drawn; every closed block opens; links from other pages to ids inside
// the Advanced tab open that tab; no error, NaN, undefined or sideways scroll. The Advanced tab's own figures: check_adv.mjs.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const S = [['ev-fc', 'ev-fck-p', 'sx-fc', 5], ['ev-rc', 'ev-rck-p', 'sx-rc', 6], ['ev-pc', 'ev-pck-p', 'sx-pc', 5]], FIG = ['ev-acf1', 'ev-acf2', 'ev-fcf', 'ev-tf', 'ev-cof', 'ev-rcf', 'ev-pcf', 'ev-apf', 'ev-wtf', 'ev-raf1', 'ev-raf2', 'ev-caf', 'ev-rgf', 'ev-lif', 'ev-maf'];
for (const [scheme, width, calm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${calm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  const shot = async (sel, name) => { if (shots && !calm) await (await p.$(sel)).screenshot({ path: `${shots}/${name}-${scheme}-${width}.png` }) };
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: calm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', x => x.map(e => getComputedStyle(e).display))).some(d => d !== 'grid')) bad('a split is not two columns');
  for (const f of FIG) {
    if (!await p.$(`#${f} svg`)) bad(f + ' is empty');
    if (await p.$$eval(`#${f} svg text`, x => x.some(e => +e.getAttribute('font-size') < 12))) bad(f + ' has text under 12 px');
    const out = await p.$eval(`#${f} svg`, s => { const r = s.getBoundingClientRect(); return [...s.querySelectorAll('text')].filter(t => { const q = t.getBoundingClientRect(); return q.width && (q.left < r.left - 1 || q.right > r.right + 1) }).map(t => t.textContent) }); if (out.length) bad(`${f}: text outside the drawing: ${out}`);
  }
  for (const [card, play, list, n] of S) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(calm ? 700 : 1500);
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent)) === !!calm) bad(`${card} ${calm ? 'plays under reduced motion' : 'did not play in view'}`);
    const len = await p.$eval('#' + list, e => e.children.length); if (len !== n) bad(`${list} has ${len} items`);
    const seen = new Set();
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.getElementById(l).children[i].click(), list, i); await wait(120);
      seen.add(await p.$eval(`#${card} svg`, e => e.outerHTML));
      if (await p.$eval('#' + list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} does not mark step ${i}`);
      await shot('#' + card, `${card}-${i}`);
    }
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
  }
  const txt = s => p.$eval(s, e => e.innerText.replace(/\s+/g, ' ')), set = (id, v) => p.evaluate((id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input')) }, id, v);
  const want = async (s, ...w) => { const t = await txt(s); for (const x of w) if (!t.includes(x)) bad(`${s} lacks "${x}": ${t}`) };
  await want('#ev-tb', '3, 1, 0, 4', '7 of 8', '0.75', '0.857'); await set('ev-t', 2.5); await want('#ev-tb', '2, 0, 1, 5', '7 of 8', '0.667', '0.8'); await shot('#ev-tf', 'threshold'); await set('ev-t', 6); await want('#ev-tb', 'not defined');
  // the threshold slider against a count of its own
  const z = { Nadia: [5, 1], Lena: [3, 1], Hugo: [2, 0], Omar: [1, 1], Rosa: [-2, 0], Ines: [-3, 0], Victor: [-4, 0], Tom: [-5, 0] };
  for (let t = -6; t <= 6; t += .5) { await set('ev-t', t); const c = [0, 0, 0, 0]; for (const [s, u] of Object.values(z)) c[s > t ? (u ? 0 : 1) : (u ? 2 : 3)]++; await want('#ev-tb', c.join(', ')) }
  await want('#ev-rgn', '0.833'); await p.click('#ev-rgb button[data-m="1"]'); await want('#ev-rgn', '79.6', '167.4', '−0.11'); await shot('#ev-rgf', 'fifth');
  await want('#ev-lib', '2 ÷ 2', '2 ÷ 3'); await set('ev-k', 4); await want('#ev-lib', '0.75', '3 ÷ 3'); await set('ev-k', 8); await want('#ev-lib', '0.375');
  await want('#th-CM', '379', '105', '65', '323'); await want('#th-S', '80.5%', '0.783');
  await p.evaluate(() => document.querySelector('#th-D [data-d="rare"]').click()); await want('#th-CM', '35', '105'); await want('#th-S', '75.7%', '90.5%', '0.250');
  await p.evaluate(() => document.querySelector('#th-Pre [data-th="f1"]').click()); await want('#th-CM', '28', '8'); await want('#th-S', '94.7%', '0.778', '0.622'); await want('#th-Tv', '0.789');
  await p.$$eval('#t-read details', x => x.forEach(d => { d.open = true })); await wait(300); await shot('#rd-hero', 'lab');
  for (const f of ['th-R', 'th-P', 'th-H']) if (!await p.$(`#${f} svg`)) bad(f + ' is empty');
  const r = await p.evaluate(() => ({ bad: (document.getElementById('t-read').innerText.match(/.{0,30}\b(NaN|Infinity|undefined)\b.{0,30}/g) || []), side: document.documentElement.scrollWidth > innerWidth, box: !document.getElementById('jsErr').hidden }));
  if (r.bad.length) bad(r.bad.join(' | ')); if (r.side) bad('sideways scroll'); if (r.box) bad('error box');
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
for (const id of ['stg-thr', 'stg-rk', 'stg-px', 'rd-s6', 'ev-rare']) {      // links from other pages
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 }); await p.goto(file + '#' + id); await wait(700);
  const r = await p.evaluate(id => { const e = document.getElementById(id), q = e && e.getBoundingClientRect(); return e ? [e.closest('.tab').hidden, q.top, q.height] : null }, id);
  if (!r || r[0] || r[1] < -60 || r[1] > 400 || !r[2]) problems.push(`#${id} does not open in view: ${r}`); await p.close();
}
await b.close(); console.log('problems', problems.length); problems.forEach(x => console.log(' -', x)); process.exit(problems.length ? 1 : 0);
