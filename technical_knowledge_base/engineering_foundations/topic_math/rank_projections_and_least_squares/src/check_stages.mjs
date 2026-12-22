// The Reading tab's three 3D stages and its stepper play once in view, stop for the reader and reach every step from the list; none moves under reduced motion;
// the two sliders and the five ridge buttons give the numbers of the text; every closed block opens; no error, NaN, undefined or sideways scroll.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const S = [['stg-rk-sp', 'stg-rk-sp-p', 'sx-rk-sp', 5, 'canvas'], ['stg-rk-in', 'stg-rk-in-p', 'sx-rk-in', 3, 'canvas'], ['stg-rk-pj', 'stg-rk-pj-p', 'sx-rk-pj', 4, 'canvas'], ['rk-nmc', 'rk-nmk-p', 'sx-rk-nm', 4, 'svg']];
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
      if (shots) await (await p.$('#' + card)).screenshot({ path: `${shots}/${card}-${i}-${scheme}-${width}.png` });
    }
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
  }
  const read = () => p.evaluate(() => ['rk-lsq', 'rk-ls1', 'rk-ls2'].map(i => document.getElementById(i).textContent).join(' '));
  if (await read() !== '0.36 −2.4 −1.2') bad('sliders open at ' + await read());
  if (shots) await (await p.$('#rk-lsf')).screenshot({ path: `${shots}/ls0-${scheme}-${width}.png` });
  for (const [a, c] of [['0', '1'], ['1', '0'], ['1', '1'], ['0', '0']]) { await p.evaluate((a, c) => { for (const [i, v] of [['rk-w1', a], ['rk-w2', c]]) { const e = document.getElementById(i); e.value = v; e.dispatchEvent(new Event('input')) } }, a, c); if (/NaN|undefined/.test(await read())) bad('sliders: ' + await read()); if (shots) await (await p.$('#rk-lsf')).screenshot({ path: `${shots}/ls${a}${c}-${scheme}-${width}.png` }) }
  await p.evaluate(() => document.getElementById('rk-lsb').click()); if (await read() !== '0.06 0 0') bad('least-squares button gives ' + await read());
  if (shots) await (await p.$('#rk-lsf')).screenshot({ path: `${shots}/ls-fit-${scheme}-${width}.png` });
  const want = { 0: '(−1, 2)', 1: '(−0.250, 1.250)', 9: '(0.350, 0.650)', 99: '(0.482, 0.512)', 15201: '(0.250, 0.250)' };
  for (const [a, w] of Object.entries(want)) { await p.evaluate(a => document.querySelector(`#rk-rgb button[data-m="${a}"]`).click(), a); const c = await p.$eval('#rk-rgc', e => e.textContent), f = await p.$eval('#rk-rgf', e => e.textContent.replace(/(\d\.\d\d?)(?=[,)])/g, v => (+v).toFixed(3))); if (!c.includes(w) || !f.includes(w)) bad(`ridge ${a}: ${c} | ${f}`); if (shots) await (await p.$('#rk-rgf')).screenshot({ path: `${shots}/rg${a}-${scheme}-${width}.png` }) }
  if (shots) await (await p.$('#rk-rkf')).screenshot({ path: `${shots}/rank-${scheme}-${width}.png` });
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(300);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
  }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
