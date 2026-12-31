// check_l19.mjs: lesson 19's own page check. Opens every tab at 1400 px light and 390 px dark, reports script errors (the
// page's error box and the console), checks that every Reading figure and the older page's drawings in Advanced drew something,
// steps the shuffle-buffer stepper through every step (one step-list item per step), scans the tabs' text for NaN, undefined
// and Infinity, and saves element screenshots of the Reading figures.
// usage: node src/check_l19.mjs <index.html> <shots dir>   (exit 1 on a problem)
import { createRequire } from 'module'; import path from 'path'; import fs from 'fs';
const { chromium } = createRequire(process.env.HOME + '/tech_knowledge_base/html_utils/package.json')('playwright');
const [page, shots] = process.argv.slice(2); if (!page || !shots) { console.error('usage: node check_l19.mjs <index.html> <shots dir>'); process.exit(2); }
fs.mkdirSync(shots, { recursive: true });
const FIGS = ['ft-shards', 'ft-deal', 'ft-loss', 'ft-perm-fig', 'ft-buf-fig', 'ft-buf-strips', 'ft-bucket-fig', 'ft-stream-fig', 'ft-rs-fig', 'ft-el-fig'];
const need = { 't-read': FIGS.map(f => `#${f} svg, #${f} .ft-pend`), 't-adv': ['#stg-shard canvas', '#stg-buf canvas', '#sl-s-strip svg', '#sl-pf svg', '#sl-r-plot svg', '#sl-restbl tr'], 't-more': [] };
// an unfilled [[key]] must never reach the page (data arrays in the scripts contain "[[" legitimately, so only [[identifier]])
{ const left = fs.readFileSync(page, 'utf8').match(/\[\[[A-Za-z][A-Za-z0-9_]*\]\]/g); if (left) { console.log('UNFILLED', [...new Set(left)].join(' ')); process.exitCode = 1; } else console.log('placeholders: none left'); }
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] }); let bad = 0;
for (const [scheme, width] of [['light', 1400], ['dark', 390]]) {
  const p = await b.newPage({ viewport: { width, height: 1000 }, colorScheme: scheme }); const errs = [];
  p.on('pageerror', e => errs.push('pageerror ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|ERR_FAILED|net::/.test(m.text())) errs.push('console ' + m.text()) });
  await p.goto('file://' + path.resolve(page)); await p.waitForTimeout(1500);
  for (const t of Object.keys(need)) {
    await p.click(`#tabs button[data-t="${t}"]`); await p.waitForTimeout(1500);
    for (const s of need[t]) { const ok = await p.$$eval(s, es => es.some(e => e.offsetParent !== null || e.closest('details:not([open])'))).catch(() => false); if (!ok) { bad++; console.log(scheme, width, 'MISSING', t, s) } }
    const txt = await p.$eval('#' + t, e => e.innerText);
    const m = txt.match(/.{0,40}\b(NaN|undefined|Infinity)\b.{0,40}/); if (m) { bad++; console.log(scheme, width, t, 'BAD TEXT:', m[0]) }
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1); if (side) { bad++; console.log(scheme, width, t, 'SIDEWAYS SCROLL') }
  }
  await p.click('#tabs button[data-t="t-read"]'); await p.waitForTimeout(500);
  const n = await p.$$eval('#sx-ftbuf li', l => l.length);
  for (let i = 0; i < n; i++) { await p.click(`#sx-ftbuf li:nth-child(${i + 1})`); await p.waitForTimeout(120);
    const cap = await p.$eval('#ft-buf-cap', e => e.textContent); if (!cap.trim()) { bad++; console.log('empty caption at step', i) }
    if (width === 1400 && (i === 3 || i === n - 1)) await p.locator('#ft-buf-card').screenshot({ path: `${shots}/buf_step${i}_${scheme}.png` }); }
  const max = await p.$eval('#ft-buf-ctl-s', e => +e.max); if (max !== n - 1) { bad++; console.log('stepper has', max + 1, 'steps but the list has', n) }
  // the switch to the half-flush buffer: its own step list, one item per step
  await p.click('#ft-buf-mode button[data-m="hf"]'); await p.waitForTimeout(200);
  const vis = await p.$eval('#sx-ftbuf2', e => !e.hidden && document.getElementById('sx-ftbuf').hidden); if (!vis) { bad++; console.log('mode switch did not swap the step lists') }
  const n2 = await p.$$eval('#sx-ftbuf2 li', l => l.length), max2 = await p.$eval('#ft-buf-ctl-s', e => +e.max);
  if (max2 !== n2 - 1) { bad++; console.log('half-flush stepper has', max2 + 1, 'steps but the list has', n2) }
  for (let i = 0; i < n2; i++) { await p.click(`#sx-ftbuf2 li:nth-child(${i + 1})`); await p.waitForTimeout(120);
    if (width === 1400 && (i === 3 || i === 4)) await p.locator('#ft-buf-card').screenshot({ path: `${shots}/half_step${i}_${scheme}.png` }); }
  await p.click('#ft-buf-mode button[data-m="cl"]'); await p.waitForTimeout(100);
  if (width === 1400) for (const f of FIGS) await p.locator('#' + f).screenshot({ path: `${shots}/${f}_${scheme}.png` }).catch(e => console.log('shot', f, e.message));
  const box = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent).catch(() => '');
  if (box) { bad++; console.log('ERROR BOX', box.slice(0, 800)) }
  if (errs.length) { bad++; console.log(errs.slice(0, 20).join('\n')) }
  console.log(scheme, width, 'steps', n, n2, errs.length ? 'errors' : 'clean'); await p.close();
}
if (process.exitCode) bad++;
console.log(bad ? 'check_l19: FAILED' : 'check_l19: ok'); await b.close(); process.exit(bad ? 1 : 0);
