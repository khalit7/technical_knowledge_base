// The Reading tab's steppers play once in view, stop for the reader, draw every step from the list; none moves under reduced motion; every closed block
// opens; a hash inside another tab opens that tab; no error, NaN, undefined or sideways scroll. Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' }), N = JSON.parse(fs.readFileSync(path.join(here, 'out/numbers.json')));
// card, list, steps, text the last step must show
const S = [['la', 'la', 4, /1\/8 \+ 3\/8 = 1\/2/], ['po', 'po', 4, /3 to 1/], ['em', 'em', 6, /0\.743/], ['el', 'el', 4, /−0\.766, gap 0\.072/], ['sp', 'sp', 3, /0\.368/], ['cl', 'cl', 6, /−31\.837/], ['nu', 'nu', 4, /N\(0\.9, 0\.3\)/], ['mv', 'mv', 4, /a gap is left/], ['va', 'va', 6, /both networks/]];
const still = [];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  const lv = await p.evaluate(() => { const L = window.LV_LIVE, r = L.run; return { em: r.slice(0, 11).map(o => [o.g[0], o.tb[0][2], o.tb[1][2]]), bd: [.5, .6, .75, .9].map(L.bound), b9: L.belief([2, 2]) } }); // the browser's EM and bound against compute.py
  if (N.rounds.some((o, i) => Math.abs(o[1][0] - lv.em[i][0]) + Math.abs(o[2][0][2] - lv.em[i][1]) + Math.abs(o[2][1][2] - lv.em[i][2]) > 1e-9) || ['0.5', '0.6', '0.75', '0.9'].some((k, i) => Math.abs(N.bound[k] - lv.bd[i]) > 1e-12) || Math.abs(lv.b9 - .9) > 1e-12) bad('the browser and compute.py differ');
  for (const [k, l, n, last] of S) {
    const card = `#lv-${k}c`, ctl = `#lv-${k}k`, list = `#sx-${l}`;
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
  await p.$eval('#lv-els', e => { e.value = 30; e.dispatchEvent(new Event('input')) }); if (!/Guess 0\.30?: bound −1\.139/.test(await p.$eval('#lv-eln', e => e.textContent))) bad('free guess: ' + await p.$eval('#lv-eln', e => e.textContent));
  for (const f of still) { if (!(await p.$eval('#lv-' + f, e => e.querySelector('svg') && e.clientHeight > 80))) bad(f + ' is empty'); if (shots) await (await p.$('#lv-' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}${rm ? 'r' : ''}.png` }) }
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(500);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
  }
  await p.evaluate(() => document.querySelector('#tabs button[data-t="t-adv"]').click()); await wait(300); // the Advanced tab's controls
  const m = await p.evaluate(() => { const a = VI.modelA(1.5, .25, .5, .25), b = VI.modelB(2, .25, VIN.B.best_m, VIN.B.best_sd ** 2), c = VI.cavi(VIN.cavi.data, 0, 1, 1, 1, 12); return [a.elbo, a.gap, b.logpx, b.gap, c.h.at(-1).lamN, c.h.at(-1).Et, VI.klStd([1, -.5], [.5, 2])] });
  [N.A.q.elbo, N.A.q.gap, N.B.logpx, N.B.best_gap, N.cavi.hist.at(-1)[0], N.cavi.E_tau[0], 1.75].forEach((v, i) => { if (Math.abs(v - m[i]) > 1e-4) bad(`Advanced number ${i}: ${m[i]} against ${v}`) });
  const seg = async (id, v) => p.evaluate((id, v) => document.querySelector(`#${id} button[data-m="${v}"]`).click(), id, v), press = id => p.evaluate(id => document.getElementById(id).click(), id), out = () => p.$eval('#el-out', e => e.textContent);
  await seg('el-model', 'A'); await press('el-best'); await wait(100); if (!/−?-?1\.93/.test(await out())) bad('best q of model A: ' + await out());
  for (const est of ['rep', 'sf']) { await seg('el-model', 'A'); await seg('el-est', est); await press('el-run'); await wait(2600); const t = await p.evaluate(() => [VI_ELBO.trace.pts.length, VI_ELBO.trace.pts.at(-1)]); if (t[0] !== 300 || t[1] < -2.05) bad(`${est}: ${t}`); if (width === 1400 && !rm) console.log(est, t.join(' ')) }
  await seg('el-model', 'B'); await press('el-best'); await wait(400); if (!/0\.71/.test(await out())) bad('best q of model B: ' + await out());
  if (shots) { let j = 0; for (const c of await p.$$('#t-adv .card')) await c.screenshot({ path: `${shots}/adv${j++}-${scheme}-${width}${rm ? 'r' : ''}.png` }) }
  for (const h of ['vi-s1', 'vi-s2', 'vi-s3', 'vi-s4', 'vi-s6', 'vi-d-kl', 'el-card', 'vi-s8']) { await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(300); if (!(await p.$eval('#t-adv', e => !e.hidden)) || Math.abs(await p.$eval('#' + h, e => e.getBoundingClientRect().top)) > 400) bad(`#${h} does not open its section`) }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
