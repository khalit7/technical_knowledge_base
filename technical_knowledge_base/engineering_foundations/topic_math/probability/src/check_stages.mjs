// The Reading tab's steppers play once in view, stop for the reader, draw every step from the list; none moves under reduced motion; every closed block
// opens; a hash inside another tab opens that tab; no error, NaN, undefined or sideways scroll. Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' }), N = JSON.parse(fs.readFileSync(path.join(here, 'out/numbers.json')));
// card, list, steps, text the last step must show
const S = [['pr', 'pr', 5, /0\.2508/], ['ex', 'ex', 5, /1\.658/], ['va', 'va', 5, /0\.829/], ['jo', 'jo', 4, /4\/8/], ['co', 'co', 4, /2\/3/], ['by', 'by', 6, /0\.225/], ['di', 'de', 5, /0\.1499/], ['av', 'av', 4, /0\.151/]];
const still = ['rvf', 'inf', 'nof', 'lof'];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  const st = await p.evaluate(() => window.PZ_STREAM); // the browser's stream is the one in compute.py
  for (const k in N.stream.counts) if (JSON.stringify(st[k].c) !== JSON.stringify(N.stream.counts[k]) || Math.abs(st[k].m - N.stream.mean_loss[k]) > 1e-9) bad(`stream at ${k}`);
  for (const [k, l, n, last] of S) {
    const card = `#pz-${k}c`, ctl = `#pz-${k}k`, list = `#sx-${l}`;
    await p.$eval(card, e => e.scrollIntoView({ block: 'center' })); await wait(rm ? 700 : 1300);
    const playing = /Pause/.test(await p.$eval(ctl, e => e.textContent)); if (playing === !!rm) bad(`${card} ${rm ? 'plays under reduced motion' : 'did not play in view'}`);
    const seen = new Set(), len = await p.$eval(list, e => e.children.length); if (len !== n) bad(`${list} has ${len} items`);
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.querySelector(l).children[i].click(), list, i); await wait(80);
      seen.add(await p.$eval(card, (e, c) => { const x = e.cloneNode(true); x.querySelector(c)?.remove(); return x.innerHTML.replace(/mwc\d+/g, '') }, ctl));
      if (await p.$eval(list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} does not mark step ${i}`);
      if (shots) await (await p.$(card)).screenshot({ path: `${shots}/${k}${i}-${scheme}-${width}${rm ? 'r' : ''}.png` });
    }
    if (/Pause/.test(await p.$eval(ctl, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
    if (!last.test(await p.$eval(card, e => e.textContent))) bad(`${card}: last step lacks ${last}`);
  }
  for (const f of still) { if (!(await p.$eval('#pz-' + f, e => e.querySelector('svg') && e.clientHeight > 80))) bad(f + ' is empty'); if (shots) await (await p.$('#pz-' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}${rm ? 'r' : ''}.png` }) }
  await p.click('#tabs button[data-t="t-adv"]'); await wait(500); // the two clouds stand in A2
  if (!(await p.$eval('#pz-clf', e => e.querySelectorAll('circle').length > 900 && e.clientHeight > 80))) bad('clf is empty'); if (shots) await (await p.$('#pz-clc')).screenshot({ path: `${shots}/clf-${scheme}-${width}${rm ? 'r' : ''}.png` });
  for (const t of ['t-read', 't-adv', 't-dist', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(500);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.replace(/inf \/ inf = NaN|NaN, and the run is lost/g, '').match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
  }
  for (const h of ['rd-s3', 'rd-s6', 'rd-s7', 'rd-s8', 'rd-s10', 'rd-s11', 'rd-s12']) { await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(300); if (!(await p.$eval('#t-adv', e => !e.hidden)) || Math.abs(await p.$eval('#' + h, e => e.getBoundingClientRect().top)) > 400) bad(`#${h} does not open its section`) }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
