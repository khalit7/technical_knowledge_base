// The lesson (Reading tab): the stepper plays once in view, stop for the reader and reach every step from the list; it does not move under reduced motion;
// every choice button changes its figure; every figure is drawn; every closed block opens; no error, NaN, undefined or sideways scroll;
// a link to an id of the older page opens the Advanced tab. The older figures: check_stages.mjs.
// Usage (repo root): node <page>/src/check_lesson.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const S = [['rg-drc', 'rg-drk-p', 'sx-rg', 5]], FIG = ['rg-lcf', 'rg-msf', 'rg-esf', 'rg-pulf', 'rg-gef', 'rg-tdf', 'rg-drf', 'rg-auf', 'rg-sbf'];
const CHOICE = [['rg-esb', 'rg-esf'], ['rg-geb', 'rg-gef']];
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
  // every choice button redraws its figure, with a different picture each time
  for (const [bar, f] of CHOICE) {
    const seen = new Set(), n = await p.$$eval(`#${bar} button`, x => x.length);
    for (let i = 0; i < n; i++) { await p.evaluate((b, i) => document.querySelectorAll(`#${b} button`)[i].click(), bar, i); seen.add(await p.$eval('#' + f, e => e.innerHTML.replace(/mlc\d+/g, ''))); await shot(`.card:has(#${f})`, `${f}-${i}`) }
    if (seen.size !== n) bad(`${bar}: ${seen.size} pictures for ${n} buttons`);
  }
  // the slider of the two pulls: every value gives a finite picture, and 0.1 gives the text's numbers
  for (const v of [0, 5, 15, 30, 45, 60]) { const t = await p.evaluate(v => { const e = document.getElementById('rg-lam'); e.value = v; e.dispatchEvent(new Event('input')); return document.getElementById('rg-pulf').innerHTML + document.getElementById('rg-pulc').textContent }, v); if (/NaN|undefined|Infinity/.test(t)) bad('slider ' + v); if (v === 30 && !(t.includes('1.818') && t.includes('0.182'))) bad('slider at 0.1 is not the text') }
  await p.evaluate(() => { const e = document.getElementById('rg-lam'); e.value = 30; e.dispatchEvent(new Event('input')) });
  for (const f of FIG) await shot(`.card:has(#${f})`, f);
  for (const t of ['t-read', 't-adv', 't-path', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => { d.open = true }) }, t); await wait(300);
    const q = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (q[0]) bad(`${t}: ${q[0]}`); if (q[1]) bad(`${t}: sideways scroll`);
    if (t !== 't-more' && shots && !calm) for (const s of await p.$$(`#${t} section`)) {
      const id = await s.evaluate(e => e.id), box = await s.evaluateHandle(e => e.closest('.s3sp') || e);
      await box.asElement().screenshot({ path: `${shots}/sec-${id}-${scheme}-${width}.png` });
    }
  }
  for (const h of ['s-top', 's-what', 's-what2', 's-pen', 'stg-ge', 'ge-card', 's-wd', 'stg-wd', 's-drop', 'stg-dr', 'dr-card', 'da-card', 'mc-card', 's-aug', 'au-card', 's-es', 's-buy', 'ef-card', 's-modern', 's-dd', 'dd-card', 's-wf', 'wf-card', 's-wf2', 's-now', 's-mist', 'hr-card', 'ho-card']) { await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(120); const r = await p.evaluate(h => { const e = document.getElementById(h); return !!e && !document.getElementById('t-adv').hidden && Math.abs(e.getBoundingClientRect().top) < innerHeight }, h); if (!r) bad('#' + h + ' does not open Advanced there') }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
