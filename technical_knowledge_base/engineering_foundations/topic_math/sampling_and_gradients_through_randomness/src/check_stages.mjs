// The Reading tab's steppers play once in view, stop for the reader, draw every step from the list; none moves under reduced motion; every closed block
// opens; a hash inside another tab opens that tab; no error, NaN, undefined or sideways scroll. Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' }), N = JSON.parse(fs.readFileSync(path.join(here, 'out/numbers.json')));
// card, list, steps, text the last step must show
const S = [['dr', 'dr', 7, /0\.666/], ['gu', 'gu', 5, /0\.664/], ['mc', 'mc', 4, /0\.0904/], ['is', 'is', 4, /0\.463/], ['sf', 'sf', 4, /0\.082/], ['ba', 'ba', 3, /0\.235/], ['re', 're', 5, /5\.5/], ['so', 'so', 5, /0\.0876/], ['mk', 'mk', 6, /0\.661/]];
const still = [];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  const lv = await p.evaluate(() => { const L = window.SG_LIVE, f = (w, n) => L.frac(w, n); return { stack: f(L.words, 100000), gumbel: f(L.gw, 100000), habit: f(L.hab, 100000), metro: f(L.met, 100000), S: L.S } }); // the browser's draws against compute.py
  if (['stack', 'gumbel', 'habit', 'metro'].some(k => lv[k].some((v, i) => Math.abs(v - N[k]['100000'][i]) > 1e-9)) || lv.S.flat().some((v, i) => Math.abs(v - N.score.flat()[i]) > 1e-9)) bad('draws differ from compute.py');
  for (const [k, l, n, last] of S) {
    const card = `#sg-${k}c`, ctl = `#sg-${k}k`, list = `#sx-${l}`;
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
  for (const f of still) { if (!(await p.$eval('#sg-' + f, e => e.querySelector('svg') && e.clientHeight > 80))) bad(f + ' is empty'); if (shots) await (await p.$('#sg-' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}${rm ? 'r' : ''}.png` }) }
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(500);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
  }
  await p.evaluate(() => document.querySelector('#tabs button[data-t="t-adv"]').click()); await wait(300); // the Advanced tab's controls
  await p.click('#rd-smp-seg button[data-m="gum"]'); await wait(100); await p.evaluate(() => document.querySelector('#sx-smp-gum').lastElementChild.click()); await wait(100);
  const fq = (await p.$eval('#rd-smp-svg', e => e.dataset.freq)).split(',').map(Number); if ([.665, .245, .09].some((v, i) => Math.abs(v - fq[i]) > .015)) bad('sampler frequencies ' + fq);
  const seen = []; for (const m of ['path', 'score', 'base']) for (const n of ['1', '32']) { await p.click(`#sa-est button[data-m="${m}"]`); await p.select('#sa-ns', n); await wait(50); seen.push(await p.evaluate(() => [SG_OPT.mode, SG_OPT.n, SG_OPT.sd])) }
  if (!(seen[0][2] < seen[2][2] && seen[1][2] < seen[0][2] && seen[3][2] < seen[2][2] && seen[5][2] < seen[4][2])) bad('optimiser spreads ' + JSON.stringify(seen)); if (width === 1400 && !rm) console.log(JSON.stringify(seen));
  if (shots) { let j = 0; for (const c of await p.$$('#t-adv .card')) await c.screenshot({ path: `${shots}/adv${j++}-${scheme}-${width}${rm ? 'r' : ''}.png` }) }
  for (const h of ['rd-s10', 'rd-s11', 'vi-s5', 'sa-mh']) { await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(300); if (!(await p.$eval('#t-adv', e => !e.hidden)) || Math.abs(await p.$eval('#' + h, e => e.getBoundingClientRect().top)) > 400) bad(`#${h} does not open its section`) }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
