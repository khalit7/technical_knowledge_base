// node <page>/src/check_page.mjs <page index.html> <shots dir outside the repo>   (from the repo root)
// Lesson 1's own checks: at 390 dark, 920 light and 1400 light: page errors, NaN/undefined/unfilled tokens in every tab,
// sideways scroll; both steppers (concurrency, shutdown) autoplay once in view, have one list item per step and are stepped
// to their end; every closed block opened; a screenshot of every figure card; reduced motion: nothing moves by itself.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page_ = path.resolve(process.argv[2]), dir = process.argv[3];
if (!dir) { console.error('usage: node src/check_page.mjs <index.html> <shots dir>'); process.exit(2); }
fs.mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
const wait = ms => new Promise(r => setTimeout(r, ms));
let bad = 0;
const shot = async (h, file, errs, what) => { try { await h.evaluate(e => e.scrollIntoView({ block: 'start' })); await wait(150); await h.screenshot({ path: file }); } catch (e) { errs.push(`screenshot ${what}: ${e.message.slice(0, 60)}`); } };
const STEP = [['conc', 'api-conc-card', 'api-conc-ctl', 'sx-api-conc'], ['shut', 'api-shut-card', 'api-shut-ctl', 'sx-api-shut']];
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json|ERR_NETWORK|kb_buddy/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page_); await wait(400); await p.click('button[data-t=t-read]'); await wait(300);
  for (const [n, card, ctl, list] of STEP) {
    if (!(await p.$('#' + card))) { errs.push('missing #' + card); continue; }
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const btn = await p.$eval(`#${ctl} .an-play`, e => e.textContent).catch(() => '');
    if (!/Pause|Replay/.test(btn)) errs.push(`${n} does not autoplay (${btn})`);
    const steps = await p.$$eval(`#${list} li`, l => l.length), max = await p.$eval(`#${ctl} input[type=range]`, e => +e.max + 1).catch(() => -1);
    if (max < 0) { errs.push(`${n}: no controls`); continue; }
    if (steps !== max) errs.push(`${n}: list ${steps} vs steps ${max}`);
    for (let i = 0; i < max; i++) { await p.$eval(`#${list} li:nth-child(${i + 1})`, e => e.click()); await wait(200);
      await shot(await p.$('#' + card), `${dir}/${n}-${i}-${scheme}-${width}.png`, errs, `${n} ${i}`); }
  }
  for (const id of ['api-sys', 'api-pipe', 'api-srvfig', 'api-loopfig', 'api-blockfig', 'api-cpufig', 'api-streamfig', 'api-contfig', 'api-sumsys']) {
    const el = await p.$('#' + id); if (!el) { errs.push('missing #' + id); continue; }
    const empty = await el.evaluate(e => !e.querySelector('svg,canvas')); if (empty) errs.push(`#${id} drew nothing`);
    await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await wait(150);
    await shot(await el.evaluateHandle(e => e.closest('.card') || e), `${dir}/${id}-${scheme}-${width}.png`, errs, id);
  }
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.click(`button[data-t=${t}]`); await wait(300);
    await p.$$eval(`#${t} details`, d => d.forEach(x => x.open = true)); await wait(100);
    const txt = await p.$eval('#' + t, el => el.innerText);
    if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt)) errs.push(`${t}: NaN/undefined`);
    if (/@[A-Z][A-Z0-9_]+@/.test(txt)) errs.push(`${t}: unfilled token ${txt.match(/@[A-Z][A-Z0-9_]+@/)[0]}`);
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)) errs.push(`${t}: sideways scroll`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
{ const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.setViewport({ width: 1400, height: 900 });
  await p.goto('file://' + page_); await wait(300); await p.click('button[data-t=t-read]');
  for (const [n, card, ctl] of STEP) { if (!(await p.$('#' + card))) continue; await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const v = await p.$eval(`#${ctl} input[type=range]`, e => +e.value).catch(() => 0); console.log('reduced motion:', n, 'at step', v, v === 0 ? 'ok' : 'MOVED'); if (v) bad++; }
  await p.close(); }
await b.close(); console.log(bad ? `problems ${bad}` : 'problems 0'); process.exit(bad ? 1 : 0);
