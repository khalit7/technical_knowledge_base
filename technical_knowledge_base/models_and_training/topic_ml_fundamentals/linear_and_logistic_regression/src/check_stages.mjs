// The two steppers play once in view, stop for the reader and reach every step from the list; neither moves under reduced motion; the sliders, the button and the
// two case buttons give the numbers of the text; every figure is drawn; every closed block opens; no error, NaN, undefined or sideways scroll.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const S = [['ll-gdc', 'll-gdk-p', 'sx-gd', 5], ['ll-upc', 'll-upk-p', 'sx-up', 5]], FIG = ['ll-f1', 'll-gdf', 'll-wtf', 'll-twf', 'll-scf', 'll-sgf', 'll-upf', 'll-bdf', 'll-sff', 'll-wtf2', 'll-cof'];
for (const [scheme, width, calm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${calm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  const shot = async (sel, name) => { if (shots && !calm) await (await p.$(sel)).screenshot({ path: `${shots}/${name}-${scheme}-${width}.png` }) };
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: calm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', x => x.map(e => getComputedStyle(e).display))).some(d => d !== 'grid')) bad('a split is not two columns');
  for (const f of FIG) {
    if (!await p.$(`#${f} svg`)) bad(f + ' is empty');
    if (await p.$$eval(`#${f} svg text`, x => x.some(e => +e.getAttribute('font-size') < 11))) bad(f + ' has text under 11 px');
  }
  for (const [card, play, list, n] of S) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(calm ? 700 : 1500);
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent)) === !!calm) bad(`${card} ${calm ? 'plays under reduced motion' : 'did not play in view'}`);
    const len = await p.$eval('#' + list, e => e.children.length); if (len !== n) bad(`${list} has ${len} items`);
    const seen = new Set();
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.getElementById(l).children[i].click(), list, i); await wait(120);
      seen.add(await p.$eval(`#${card} svg`, e => e.outerHTML.replace(/mlc\d+/g, '')));
      if (await p.$eval('#' + list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} does not mark step ${i}`);
      await shot('#' + card, `${card}-${i}`);
    }
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
  }
  const mse = () => p.$eval('#ll-m1', e => e.textContent);
  const set = (w, c) => p.evaluate((w, c) => { for (const [i, v] of [['ll-w1', w], ['ll-b1', c]]) { const e = document.getElementById(i); e.value = v; e.dispatchEvent(new Event('input')) } }, w, c);
  if (await mse() !== '78') bad('sliders open at ' + await mse());
  for (const [w, c] of [[0, 40], [24, 40], [0, 0], [12, 12]]) {
    await set(w, c); const m = await mse(), q = [[1, 24], [2, 22], [3, 54], [4, 60]].reduce((s, [x, y]) => s + (y - w * x - c) ** 2, 0) / 4;
    if (Math.abs(+m - q) > 0.051) bad(`sliders ${w}, ${c}: ${m}`);
  }
  await p.evaluate(() => document.getElementById('ll-bb').click()); if (await mse() !== '49') bad('best line gives ' + await mse());
  const ring = () => p.$eval('#ll-cof svg', e => (e.outerHTML.match(/var\(--bad\)/g) || []).length);
  const r0 = await ring(); await shot('#ll-cof', 'co0'); await p.click('#ll-cob button[data-m="1"]'); const r = await ring(); if (r0 - r !== 1) bad(`case buttons: ${r0} and ${r} rings`); await shot('#ll-cof', 'co1');
  for (const f of FIG) await shot(`.card:has(#${f})`, f);
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => { d.open = true }) }, t); await wait(300);
    const q = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (q[0]) bad(`${t}: ${q[0]}`); if (q[1]) bad(`${t}: sideways scroll`);
    if (t === 't-adv' && !await p.$('#ll-nbf svg')) bad('naive Bayes figure is empty');
    if (t !== 't-more' && shots && !calm) for (const s of await p.$$(`#${t} section`)) {
      const id = await s.evaluate(e => e.id), box = await s.evaluateHandle(e => e.closest('.s3sp') || e);
      await box.asElement().screenshot({ path: `${shots}/sec-${id}-${scheme}-${width}.png` });
    }
  }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
