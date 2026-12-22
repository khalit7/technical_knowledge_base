// The steppers and 3D stages of Reading and Advanced play once in view, stop for the reader and reach every step from the list; none moves under reduced motion;
// the SVD comparison ends on the right numbers, the GPT-2 lab and the playground take every setting; every closed block opens; no error, NaN, undefined or sideways scroll.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const S = [['sv-cic', 'sv-cik-p', 'sx-sv-ci', 4, 'svg'], ['stg-hero', 'stg-hero-p', 'sx-hero', 5, 'canvas'], ['sv-ryc', 'sv-ryk-p', 'sx-sv-ry', 4, 'svg']];
const ADV = [['rd-svd-card', 'rd-svd-ctl-p', 'sx-svd', 2, 'svg'], ['stg-lr', 'stg-lr-p', 'sx-lr', 5, 'canvas']];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);   // the page remembers its last tab
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', x => x.map(e => getComputedStyle(e).display))).some(d => d !== 'grid')) bad('a split is not two columns');
  for (const [card, play, list, n, kind] of [...S, ...ADV]) {
    if (card === ADV[0][0]) { await p.click('#tabs button[data-t="t-adv"]'); await wait(400) }
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(rm ? 700 : 1500);
    const playing = /Pause/.test(await p.$eval('#' + play, e => e.textContent));
    if (playing === !!rm) bad(`${card} ${rm ? 'plays under reduced motion' : 'did not play in view'}`);
    const len = await p.$eval('#' + list, e => e.children.length); if (len !== n) bad(`${list} has ${len} items`);
    const seen = new Set();
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.getElementById(l).children[i].click(), list, i); await wait(kind === 'canvas' && !rm ? 1800 : 120);
      seen.add(await p.$eval(`#${card}`, (h, kind) => kind === 'canvas' ? h.querySelector('canvas').toDataURL() : [...h.querySelectorAll('svg')].map(e => e.outerHTML).join('').replace(/mwc\d+/g, ''), kind));
      if (await p.$eval('#' + list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} does not mark step ${i}`);
      if (shots && !rm) await (await p.$('#' + card)).screenshot({ path: `${shots}/${card}-${i}-${scheme}-${width}.png` });
    }
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
  }
  // Advanced: both matrices and all three routes to the last step; the GPT-2 lab at every matrix and several k; both adapters
  for (const mk of ['A', 'S']) for (const m of ['one', 'svd', 'eig']) {
    await p.click(`#rd-svd-mat button[data-m=${mk}]`); await p.click(`#rd-svd-seg button[data-m=${m}]`); await wait(80);
    const n = await p.$eval('#sx-svd', e => e.children.length); if (n !== (m === 'one' ? 2 : 4)) bad(`${mk} ${m}: ${n} steps`);
    await p.evaluate(() => document.querySelector('#sx-svd').lastElementChild.click()); await wait(900);
    const v = await p.$$eval('#rd-svd-cnt .stat .v', x => x.map(e => e.textContent)), want = m === 'eig' ? (mk === 'A' ? ['5', '3'] : ['6', '1']) : (mk === 'A' ? ['6.708', '2.236'] : ['6', '1']);
    if (Math.abs(+v[0] - (mk === 'A' ? 15 : 6)) > 1e-3 || ![+v[1], +v[2]].sort((a, b) => b - a).every((x, i) => Math.abs(x - +want[i]) < 2e-3)) bad(`${mk} ${m}: ${v}`);
    if (shots && !rm) await (await p.$('#rd-svd-card')).screenshot({ path: `${shots}/svd-${mk}-${m}-${scheme}-${width}.png` });
  }
  for (const m of ['W_Q', 'W_K', 'W_V', 'W_O', 'W_in', 'W_out']) { await p.click(`#lr-mat button[data-m=${m}]`); for (const k of [1, 64, 768]) { await p.$eval('#lr-k', (e, k) => { e.value = k; e.dispatchEvent(new Event('input')) }, k); const t = await p.$eval('#lr-card', e => e.innerText); if (/NaN|undefined/.test(t)) bad(`lab ${m} ${k}`) } }
  if (shots && !rm) for (const f of ['lr-card', 'rd-lora-svg', 'rd-ns-svg']) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  // the playground: every preset, the slider, the transpose, seven Newton-Schulz steps
  await p.click('#tabs button[data-t="t-play"]'); await wait(200);
  for (const size of ['2', '3']) { await p.click(`#pl-size button[data-m="${size}"]`);
    const ks = await p.$$eval('#pl-pres button', b => b.map(x => x.dataset.k));
    for (const k of ks) { await p.evaluate(k => [...document.querySelectorAll('#pl-pres button')].find(b => b.dataset.k === k).click(), k); await p.$eval('#pl-t', e => { e.value = 1.5; e.dispatchEvent(new Event('input')) });
      const t = await p.$eval('#t-play', e => e.innerText); if (/NaN|undefined/.test(t)) bad(`playground ${k}`); if (k.startsWith('G =') && !/6\.7082, 2\.2361/.test(t)) bad('playground G');
      if (shots && !rm && k.startsWith('G =')) await p.screenshot({ path: `${shots}/play-${scheme}-${width}.png` }) } }
  await p.click('#pl-size button[data-m="2"]'); for (let i = 0; i < 7; i++) await p.click('#pl-ns');
  if (!/1\.0000, (1\.0000|0\.9999)/.test(await p.$eval('#pl-nsnote', e => e.textContent))) bad('Newton-Schulz ends at ' + await p.$eval('#pl-nsnote', e => e.textContent));
  await p.click('#tabs button[data-t="t-read"]'); await wait(200);
  if (shots && !rm) for (const f of ['nof', 'spf', 'lof', 'vaf', 'cof']) await (await p.$('#sv-' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  for (const t of ['t-read', 't-adv', 't-play', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(300);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
    if (shots && !rm && width !== 920) await p.screenshot({ path: `${shots}/page-${t}-${scheme}-${width}.png`, fullPage: true });
  }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
