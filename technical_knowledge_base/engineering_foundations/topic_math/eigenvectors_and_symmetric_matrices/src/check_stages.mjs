// The Reading tab's four steppers and its 3D stage play once in view, stop for the reader and reach every step from the list; none moves under reduced motion;
// the slider for lambda gives the numbers of the text; every closed block opens; no error, NaN, undefined or sideways scroll.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const S = [['eg-chc', 'eg-chk-p', 'sx-eg-ch', 5, 'svg'], ['eg-vcc', 'eg-vck-p', 'sx-eg-vc', 5, 'svg'], ['eg-dgc', 'eg-dgk-p', 'sx-eg-dg', 5, 'svg'], ['eg-spc', 'eg-spk-p', 'sx-eg-sp', 4, 'svg'], ['stg-eg-pd', 'stg-eg-pd-p', 'sx-eg-pd', 4, 'canvas']];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);   // the page remembers its last tab
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', x => x.map(e => getComputedStyle(e).display))).some(d => d !== 'grid')) bad('a split is not two columns');
  for (const [card, play, list, n, kind] of S) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(rm ? 700 : 1500);
    const playing = /Pause/.test(await p.$eval('#' + play, e => e.textContent));
    if (playing === !!rm) bad(`${card} ${rm ? 'plays under reduced motion' : 'did not play in view'}`);
    const len = await p.$eval('#' + list, e => e.children.length); if (len !== n) bad(`${list} has ${len} items`);
    const seen = new Set();
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.getElementById(l).children[i].click(), list, i); await wait(kind === 'canvas' && !rm ? 1800 : 120);
      seen.add(await p.$eval(`#${card} ${kind}`, e => e.tagName === 'CANVAS' ? e.toDataURL() : e.outerHTML.replace(/mwc\d+/g, '')));
      if (await p.$eval('#' + list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} does not mark step ${i}`);
      if (shots && !rm) await (await p.$('#' + card)).screenshot({ path: `${shots}/${card}-${i}-${scheme}-${width}.png` });
    }
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
  }
  const lam = () => p.$eval('#eg-lmc', e => e.textContent), set = v => p.evaluate(v => { const e = document.getElementById('eg-lm'); e.value = v; e.dispatchEvent(new Event('input')) }, v);
  if (!/= −0\.375\./.test(await lam())) bad('slider opens at ' + await lam());
  if (shots && !rm) await (await p.$('#eg-lmf')).screenshot({ path: `${shots}/lam-start-${scheme}-${width}.png` });
  for (const [v, w] of [['-0.75', '0.875'], ['0', '−0.25'], ['1.5', '0.875'], ['1', '0'], ['-0.25', '0']]) {
    if (w === '0') await p.click(v === '1' ? '#eg-lm1' : '#eg-lm2'); else await set(v);
    const t = await lam(); if (!t.includes('= ' + w + '.') || (w === '0') !== /flat/.test(t) || /NaN|undefined/.test(t)) bad(`lambda ${v}: ${t}`);
    if (shots && !rm) await (await p.$('#eg-lmf')).screenshot({ path: `${shots}/lam${v}-${scheme}-${width}.png` });
  }
  if (shots && !rm) for (const f of ['pwf', 'cvf', 'paf', 'mpf']) await (await p.$('#eg-' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(300);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
    if (shots && !rm && width !== 920) await p.screenshot({ path: `${shots}/page-${t}-${scheme}-${width}.png`, fullPage: true });
  }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
