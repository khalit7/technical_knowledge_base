// The Advanced tab: the page's JavaScript numbers against expected.json (recompute.py), numbers written in the text, every control, the 3D stage and the coin
// play once in view and stop under reduced motion, no error or NaN, no sideways scroll. Usage (repo root): node <page>/src/check_adv.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const E = JSON.parse(fs.readFileSync(path.join(here, 'expected.json'))), file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = []; let checks = 0;
const text = fs.readFileSync(path.resolve(here, '../index.html'), 'utf8').replace(/<script[\s\S]*?<\/script>/g, '').replace(/<annotation[^>]*>[\s\S]*?<\/annotation>/g, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
const must = [E.bce_spam_pos, E.bce_spam_neg, E.gauss_nll, E.laplace_nll, E.pois_nll, E.pois_model_part, E.gnll_var025.toFixed(3), E.ps_log_07, E.ps_log_09, E.ps_log_05, E.unb_var, E.ridge_mle, E.ridge_map, E.map_logit_coin, E.coin3_tails_bayes, E.coin_neg_log_evidence, '0.160', ...E.bigram_add1, ...E.temps['2'].p, ...E.temps['0.5'].p, '0.011', '0.022', '0.015', '0.013', '0.250'];
for (const v of must) { checks++; const s = String(v).replace('-', ''); if (!text.includes(s)) problems.push('not in the text: ' + s) }
const b = await puppeteer.launch({ headless: 'shell' });
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  const near = (a, b, m, t = 1e-4) => { checks++; const A = [a].flat(3), B = [b].flat(3); if (A.length !== B.length || A.some((v, i) => !(Math.abs(+v - +B[i]) <= t))) bad(`${m}: page ${a}, expected ${b}`) };
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-adv"]'); await wait(400);
  const ds = (s, k) => p.$eval(s, (e, k) => e.dataset[k], k), click = s => p.$eval(s, e => e.click()), set = (s, v) => p.$eval(s, (e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })) }, v);
  await p.$eval('#stg-map', e => e.scrollIntoView({ block: 'center' })); await wait(2200); if ((+(await ds('#stg-map', 'frames')) > 0) === !!rm) bad('stage autoplay');
  await p.$eval('#rd-coin-card', e => e.scrollIntoView({ block: 'center' })); await wait(1500); if (/Pause/.test(await p.$eval('#rd-coin-ctl-p', e => e.textContent)) === !!rm) bad('coin autoplay');
  const g = await p.evaluate(() => window.PM_MAP); near([g.mle, g.map, g.mean, g.nllMap, g.nllMean], [E.map3d.mle, E.map3d.map, E.map3d.mean, E.map3d.nll_sat_map, E.map3d.nll_sat_mean], 'stage numbers', 6e-4);
  await click('#stg-map-b'); const n = await p.$eval('#stg-map-r', e => +e.max + 1); if (n !== await p.$eval('#sx-map', e => e.children.length)) bad('stage steps against list');
  for (let k = 0; k < n; k++) { await p.evaluate(k => document.querySelector('#sx-map').children[k].click(), k); await wait(k === 3 && shots ? 2200 : 120); if (k === 3 && shots) await (await p.$('#stg-map')).screenshot({ path: `${shots}/map-${scheme}-${width}.png` }) }
  for (const m of ['mle', 'bayes']) { await click(`#rd-coin-seg button[data-m="${m}"]`); const STR = [0, 3, 4, 8, 12]; if (await p.$eval('#sx-coin-' + m, e => e.hidden || e.children.length !== 5)) bad('coin list ' + m);
    for (let k = 0; k < 5; k++) { await set('#rd-coin-ctl-s', k); const s = E.coin_steps[STR[k]]; if (m === 'bayes') near([await ds('#rd-coin-svg', 'mean'), await ds('#rd-coin-svg', 'lo'), await ds('#rd-coin-svg', 'hi'), await ds('#rd-coin-svg', 'cb')], [s.mean, s.lo, s.hi, s.cum_bayes], 'coin step ' + k) } }
  const TS = Object.keys(E.temps).sort((a, b) => a - b); for (let i = 0; i < TS.length; i++) { await set('#rd-temp-t', i); near((await ds('#rd-temp', 'p')).split(','), E.temps[TS[i]].p, 'temperature ' + TS[i]); near(await ds('#rd-temp', 'h'), E.temps[TS[i]].H, 'entropy ' + TS[i]) } await set('#rd-temp-t', 4);
  for (const k of Object.keys(E.calib)) { await click(`#cal-seg button[data-m="${k}"]`); await set('#cal-t', 10); near([await ds('#cal-svg', 'ece'), await ds('#cal-svg', 'nll')], [E.calib[k].T1.ece, E.calib[k].T1.nll], 'calibration ' + k); if (await ds('#cal-svg', 'bestT') !== E.calib[k].bestT) bad('best T ' + k); for (const v of [0, 30, 10]) await set('#cal-t', v) }
  for (const c of ['rd-temp-card', 'rd-cal-card', 'rd-coin-card']) if (shots) await (await p.$('#' + c)).screenshot({ path: `${shots}/${c}-${scheme}-${width}.png` });
  await p.$$eval('#t-adv details', d => d.forEach(x => x.open = true)); await wait(300);
  const r = await p.evaluate(() => [(document.getElementById('t-adv').innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth, document.getElementById('jsErr').hidden]);
  if (r[0]) bad(r[0]); if (r[1]) bad('sideways scroll'); if (!r[2]) bad('error box'); if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log(checks + ' checks, problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
