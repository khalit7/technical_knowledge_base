// node src/check_figs.mjs <page index.html> <shots dir outside the repo>
// Lesson 2's own checks: every control in every tab (390 dark, 920 light, 1400 light), page errors, NaN/undefined in
// the text, unfilled @TOKENS@, sideways scroll; the lost-update stepper autoplays in view, has one list item per step,
// and is stepped through; every migration mode is drawn; reduced motion: nothing moves by itself; a screenshot of every card.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page_ = path.resolve(process.argv[2]), dir = process.argv[3];
if (!dir) { console.error('usage: node src/check_figs.mjs <index.html> <shots dir>'); process.exit(2); }
fs.mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
const wait = ms => new Promise(r => setTimeout(r, ms));
const shot = async (h, file, errs, what) => { try { await h.evaluate(e => e.scrollIntoView({ block: 'start' })); await wait(150); await h.screenshot({ path: file }); } catch (e) { errs.push(`screenshot ${what}: ${e.message.slice(0, 60)}`); } };
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json|ERR_NETWORK|ERR_FILE/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page_); await wait(400); await p.click('button[data-t=t-read]'); await wait(300);
  await p.$eval('#dbs-lu-card', e => e.scrollIntoView({ block: 'center' })); await wait(1500);
  const btn = await p.$eval('#dbs-lu-ctl .an-play', e => e.textContent); if (!/Pause|Replay/.test(btn)) errs.push('lost update does not autoplay');
  const steps = await p.$$eval('#sx-dbs-lu li', l => l.length), max = await p.$eval('#dbs-lu-ctl input[type=range]', e => +e.max + 1);
  if (steps !== max) errs.push(`lost update list ${steps} vs steps ${max}`);
  for (let i = 0; i < steps; i++) { await p.$eval(`#sx-dbs-lu li:nth-child(${i + 1})`, e => e.click()); await wait(120);
    if ([0, 4, 6, 8].includes(i) && width !== 920) await shot(await p.$('#dbs-lu-card'), `${dir}/lu-${i}-${scheme}-${width}.png`, errs, 'lu ' + i); }
  const modes = await p.$$('#dbs-mig-modes button');
  for (let k = 0; k < modes.length; k++) { const m = (await p.$$('#dbs-mig-modes button'))[k]; await m.click(); await wait(80); const v = await m.evaluate(e => e.dataset.v);
    if (['queue', 'queue_timeout', 'add_volatile', 'index'].includes(v) && width !== 920) await shot(await p.$('#dbs-mig-card'), `${dir}/mig-${v}-${scheme}-${width}.png`, errs, 'mig ' + v); }
  if (!modes.length) errs.push('no migration modes');
  for (const id of ['dbs-sys', 'dbs-schema', 'dbs-idxfig', 'dbs-atomfig', 'dbs-pool-card', 'dbs-hold-card', 'dbs-sumsys']) {
    const el = await p.$('#' + id); if (!el) { errs.push('missing #' + id); continue; }
    if (!(await el.evaluate(e => e.innerHTML.length))) errs.push('empty #' + id);
    await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await wait(150);
    const card = await el.evaluateHandle(e => e.closest('.card') || e); await shot(card, `${dir}/${id}-${scheme}-${width}.png`, errs, id);
  }
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.click(`button[data-t=${t}]`); await wait(300);
    const txt = await p.$eval('#' + t, el => el.innerText);
    if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt)) errs.push(`${t}: NaN/undefined`);
    if (/@[A-Z][A-Z0-9_]+@/.test(txt)) errs.push(`${t}: unfilled placeholder ${txt.match(/@[A-Z][A-Z0-9_]+@/)[0]}`);
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push(`${t}: sideways scroll`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
{ const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.setViewport({ width: 1400, height: 900 });
  await p.goto('file://' + page_); await p.$eval('#dbs-lu-card', e => e.scrollIntoView({ block: 'center' })); await wait(1500);
  const v = await p.$eval('#dbs-lu-ctl input[type=range]', e => +e.value); console.log('reduced motion: stepper at step', v, v === 0 ? 'ok' : 'MOVED'); if (v) bad++; await p.close(); }
await b.close(); console.log(bad ? `problems ${bad}` : 'problems 0'); process.exit(bad ? 1 : 0);
