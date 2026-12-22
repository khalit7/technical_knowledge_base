// The Advanced tab: its figures show the numbers of numbers.json (src/recompute.py), its two 3D stages and Newton's stepper play in view and reach every step,
// the chord figure and the race answer to every button; no error. Usage (repo root): node <page>/src/check_adv.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const N = JSON.parse(fs.readFileSync(path.join(here, 'numbers.json'))), file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' }); let done = 0;
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(), errs = [], bad = m => problems.push(`${scheme} ${width}: ${m}`), near = (a, v, t, m) => { done++; if (!(Math.abs(+String(a).replace('−', '-') - v) <= t)) bad(`${m}: ${a} against ${v}`) };
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(file); await p.click('#tabs button[data-t="t-adv"]'); await wait(400);
  const txt = s => p.$eval(s, e => e.textContent), set = (id, v) => p.$eval(id, (e, v) => { e.value = v; e.dispatchEvent(new Event('input')) }, v), shot = async (s, n) => { if (shots) await (await p.$(s)).screenshot({ path: `${shots}/${n}-${scheme}-${width}.png` }) };
  if (width === 1400 && (await p.$$eval('#t-adv .s3sp', x => x.map(e => getComputedStyle(e).display))).some(d => d !== 'grid')) bad('a split is not two columns');
  await p.$eval('#rd-nw-card', e => e.scrollIntoView({ block: 'center' })); await wait(1500); if (!/Pause/.test(await txt('#rd-nw-ctl-p'))) bad('Newton does not play in view');
  if (await p.$$eval('#sx-nw > li', l => l.length) !== 6) bad('Newton list');
  for (const [i, s, k, g] of [[0, 0, 1, 1], [1, 0, 2, 2], [2, 0, 5, 5], [3, 0, 5, 30], [4, 8, 1, 1]]) { await set('#rd-nw-ctl-s', i); near(await txt('#rd-nw-nw'), N['newton_' + s][k], 1e-3, `Newton step ${i}`); near(await txt('#rd-nw-gw'), N['gd_' + s][g], 1e-3, `descent step ${i}`); await shot('#rd-nw-card', 'nw' + i) }
  for (const m of ['sq', 'abs', 'lse', 'sin']) { await p.$eval(`#rd-chord-f button[data-m=${m}]`, e => e.click()); let below = 0; for (let t = 0; t <= 1.001; t += .05) { await set('#rd-chord-t', t.toFixed(2)); if (/no: not convex/.test(await txt('#rd-chord-out'))) below++ } if ((below > 0) !== (m === 'sin')) bad(`chord ${m}: ${below} failures`); done++ }
  await shot('#rd-chord-card', 'chord');
  for (const m of ['it', 'fe']) { await p.$eval(`#rd-lrc-x button[data-m=${m}]`, e => e.click()); await shot('#rd-lrc-card', 'race-' + m) }
  const race = Object.fromEntries(await p.$$eval('#rd-lrc-tab td[data-k]', t => t.map(e => [e.dataset.k, e.textContent])));
  for (const k of ['gd_armijo', 'nesterov', 'adam', 'lbfgs', 'newton']) near(parseInt(race[k]), N['iterations_to_1e-6'][k], 0, 'race ' + k); if (!/not within/.test(race.gd) || !race.lbfgs.includes(N.lbfgs_evaluations + ' evaluations')) bad('race table ' + JSON.stringify(race));
  near(await txt('#rd-cvx-ch'), N.chord, 1e-3, 'chord text'); near(await txt('#rd-cvx-lm'), N.loss_mid, 1e-3, 'loss text');
  const j = await p.evaluate(() => [CO_CVX.chordMid, CO_CVX.lossMid, CO_LAG.lambda]); near(j[0], N.chord, 1e-3, 'chord'); near(j[1], N.loss_mid, 1e-3, 'loss'); near(j[2], N.circle[1], 1e-3, 'multiplier');
  for (const id of ['stg-cvx', 'stg-lag']) {
    await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(2200); if (!((await p.$eval('#' + id, e => +e.dataset.frames || 0)) > 0)) bad(id + ' does not play in view');
    const n = await p.$eval(`#${id}-r`, e => +e.max + 1), l = await p.$eval('#sx-' + id.slice(4), e => e.children.length); if (n !== 4 || l !== 4) bad(`${id}: ${n} steps, ${l} items`);
    for (let k = 0; k < n; k++) { await p.evaluate((id, k) => document.getElementById('sx-' + id.slice(4)).children[k].click(), id, k); await wait(2400); await shot('#' + id, id + k) }
  }
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) bad('sideways scroll'); if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log(done + ' numbers and answers checked, problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
