// The Reading tab's seven steppers play once in view, stop for the reader, draw every step from the list; none moves under reduced motion; the log-axes
// buttons and the power-law buttons (Advanced) draw three and two charts; every closed block opens; no error, NaN, undefined or sideways scroll. Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
// card, steps, text the last step must show
const S = [['fn', 'fn', 5, /−2/], ['lp', 'lp', 4, /1\.4/], ['gr', 'gr', 5, /2\.718/], ['sf', 'sf', 5, /0\.665/], ['st', 'st', 5, /762\.26/], ['e1', 'e1', 5, /./], ['e2', 'e2', 5, /1\.000/]];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);   // the page remembers its last tab
  for (const [k, l, n, last] of S) {
    const card = `#fx-${k}c`, ctl = `#fx-${k}k`, list = `#sx-${l}`;
    await p.$eval(card, e => e.scrollIntoView({ block: 'center' })); await wait(rm ? 700 : 1300);
    const playing = /Pause/.test(await p.$eval(ctl, e => e.textContent));
    if (playing === !!rm) bad(`${card} ${rm ? 'plays under reduced motion' : 'did not play in view'}`);
    const seen = new Set(), len = await p.$eval(list, e => e.children.length); if (len !== n) bad(`${list} has ${len} items`);
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.querySelector(l).children[i].click(), list, i); await wait(80);
      seen.add(await p.$eval(card, (e, c) => { const x = e.cloneNode(true); x.querySelector(c)?.remove(); return x.innerHTML }, ctl));
      if (await p.$eval(list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} does not mark step ${i}`);
      if (shots && i === n >> 1) await (await p.$(card)).screenshot({ path: `${shots}/${k}-${scheme}-${width}.png` });
    }
    if (/Pause/.test(await p.$eval(ctl, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
    if (!last.test(await p.$eval(card, e => e.textContent))) bad(`${card}: last step lacks ${last}`);
  }
  const views = new Set(); for (let i = 0; i < 3; i++) { await p.evaluate(i => document.querySelector(`#fx-axb button[data-m="${i}"]`).click(), i); await wait(60); views.add(await p.$eval('#fx-axf', e => e.innerHTML)) }
  if (views.size !== 3) bad(`log axes: ${views.size} views`);
  await p.click('#tabs button[data-t="t-adv"]'); await wait(200); const kv = new Set(); for (const i of [0, 1]) { await p.evaluate(i => document.querySelector(`#fx-kpb button[data-m="${i}"]`).click(), i); await wait(60); kv.add(await p.$eval('#fx-kpf', e => e.innerHTML)); if (shots) await (await p.$('#fx-kpc')).screenshot({ path: `${shots}/kp${i}-${scheme}-${width}.png` }) }
  if (kv.size !== 2 || [...kv].some(x => !/svg/.test(x))) bad('power law: not two charts');
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(300);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
  }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
