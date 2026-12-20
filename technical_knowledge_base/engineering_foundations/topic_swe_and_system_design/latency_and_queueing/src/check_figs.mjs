// node src/check_figs.mjs <page index.html> <shots dir outside the repo>
// Lesson 5's own checks: every control in every tab (390 dark, 920 light, 1400 light), page errors, NaN/undefined in
// the text, sideways scroll; the knee stepper autoplays in view, has one list item per step, and is stepped to its end;
// reduced motion: nothing moves by itself; a screenshot of every card (and the knee at steps 0, 3, 5).
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page_ = path.resolve(process.argv[2]), dir = process.argv[3];
if (!dir) { console.error('usage: node src/check_figs.mjs <index.html> <shots dir>'); process.exit(2); }
fs.mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
const shot = async (h, file, errs, what) => { try { await h.evaluate(e => e.scrollIntoView({ block: 'start' })); await new Promise(r => setTimeout(r, 150)); await h.screenshot({ path: file }); } catch (e) { errs.push(`screenshot ${what}: ${e.message.slice(0, 60)}`); } };
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json|ERR_NETWORK/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page_); await new Promise(r => setTimeout(r, 400)); await p.click('button[data-t=t-read]'); await new Promise(r => setTimeout(r, 300)); // the page remembers the last tab
  // knee stepper: autoplay once in view
  await p.$eval('#lq-knee-card', e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 1500));
  const playing = await p.$eval('#lq-knee-ctl .an-play', e => /Pause|Replay/.test(e.textContent)); console.log(scheme, width, 'knee button', await p.$eval('#lq-knee-ctl .an-play', e => e.textContent));
  const steps = await p.$$eval('#sx-lq-knee li', l => l.length), max = await p.$eval('#lq-knee-ctl input[type=range]', e => +e.max + 1);
  if (!playing) errs.push('knee does not autoplay'); if (steps !== max) errs.push(`knee list ${steps} vs steps ${max}`);
  for (const i of [0, 3, 5]) { await p.$eval(`#sx-lq-knee li:nth-child(${i + 1})`, e => e.click()); await new Promise(r => setTimeout(r, 200));
    const c = await p.$('#lq-knee-card'); await shot(c, `${dir}/knee-${i}-${scheme}-${width}.png`, errs, 'knee ' + i); }
  // fan-out widget
  for (const v of ['1', '100', '200']) await p.$eval('#lq-fan-n', (e, v) => { e.value = v; e.dispatchEvent(new Event('input')); }, v);
  await p.select('#lq-fan-p', '0.001'); await p.select('#lq-fan-p', '0.01');
  for (const id of ['lq-sys', 'lq-hist-card', 'lq-fan-card', 'lq-tl80', 'lq-tl90', 'lq-littlefig', 'lq-pool-card', 'lq-sumsys']) {
    const el = await p.$('#' + id); if (!el) { errs.push('missing #' + id); continue; }
    await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 150));
    const card = await el.evaluateHandle(e => e.closest('.card') || e); await shot(card, `${dir}/${id}-${scheme}-${width}.png`, errs, id);
  }
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.click(`button[data-t=${t}]`); await new Promise(r => setTimeout(r, 300));
    if (t === 't-adv') {
      for (const c of ['1', '4', '32']) for (const cv of ['0', '1', '4']) { await p.select('#lqx-c', c); await p.select('#lqx-cv', cv); }
      await p.$eval('#lqx-s', e => { e.value = '10'; e.dispatchEvent(new Event('input')); });
      await p.select('#lqx-c', '1'); await p.select('#lqx-cv', '0'); await p.$eval('#lqx-s', e => { e.value = '4.39'; e.dispatchEvent(new Event('input')); });
      const c = await p.$('#lqx-fig'); await shot(await c.evaluateHandle(e => e.closest('.card')), `${dir}/explorer-${scheme}-${width}.png`, errs, 'explorer');
    }
    const txt = await p.$eval('#' + t, el => el.innerText);
    if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt)) errs.push(`${t}: NaN/undefined`);
    if (/@[A-Z0-9]+@/.test(txt)) errs.push(`${t}: unfilled placeholder ${txt.match(/@[A-Z0-9]+@/)[0]}`);
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push(`${t}: sideways scroll`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
// reduced motion: the knee must not move by itself
{ const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.setViewport({ width: 1400, height: 900 });
  await p.goto('file://' + page_); await p.$eval('#lq-knee-card', e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 1500));
  const v = await p.$eval('#lq-knee-ctl input[type=range]', e => +e.value); console.log('reduced motion: knee at step', v, v === 0 ? 'ok' : 'MOVED'); if (v) bad++; await p.close(); }
await b.close(); console.log(bad ? `problems ${bad}` : 'problems 0'); process.exit(bad ? 1 : 0);
