// node <page>/src/check_controls.mjs <page>/index.html [shot dir]
// From the repo root. Clicks every control of the Reading tab at 390 px dark and 920 px light, steps every stepper to
// its end, fails on page errors, NaN/undefined/Infinity, sideways scroll or a visible error box; optionally screenshots every figure and card.
// Since 2026-11-07 the steppers are 3D stages that play by themselves once in view (the 2026-11-06 rule); check_stages.mjs checks that they
// do, that they stop off screen and that nothing moves under reduced motion (the never-autoplay check that stood here was inverted there).
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page = path.resolve(process.argv[2]); const shots = process.argv[3];
if (shots) fs.mkdirSync(shots, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page + '#t-adv');
  await p.evaluate(() => { try { localStorage.clear() } catch (e) {} });
  await p.reload();
  await p.evaluate(async () => {
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    document.querySelectorAll('#t-adv details').forEach(d => d.open = true);
    for (const s of document.querySelectorAll('#t-adv select')) for (let i = 0; i < s.options.length; i++) { s.selectedIndex = i; s.dispatchEvent(new Event('change')); }
    for (const seg of document.querySelectorAll('#t-adv .seg, #t-adv .s3chips')) for (const btn of seg.querySelectorAll('button')) {
      btn.click(); await sleep(20);
      const sp = seg.closest('.s3sp'), ctl = (sp || seg.parentElement).querySelector('.an-ctl'); const f = ctl && ctl.querySelector('button[aria-label="Next step"]');
      const r = ctl && ctl.querySelector('input[type=range]');
      if (f) for (let i = 0; i <= +r.max; i++) f.click();
    }
    for (const ctl of document.querySelectorAll('#t-adv .an-ctl')) { const f = ctl.querySelector('button[aria-label="Next step"]'), r = ctl.querySelector('input[type=range]');
      for (let i = 0; i <= +r.max; i++) f.click(); ctl.querySelector('button[aria-label="Previous step"]').click(); }
    document.querySelectorAll('#t-adv .pr .opts button').forEach(x => x.click());
    document.querySelectorAll('#rd-cm td.cell').forEach(td => td.click());
    document.getElementById('rd-cm-all').click();
  });
  const txt = await p.$eval('#t-adv', el => el.innerText);
  const m = txt.match(/\bNaN\b|\bundefined\b|\bInfinity\b/); if (m) errs.push('text has ' + m[0]);
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push('sideways scroll');
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  if (shots) {
    const els = await p.$$('#t-adv .fig, #t-adv .card, #t-adv .stg');
    let i = 0; for (const el of els) { await el.scrollIntoView(); await el.screenshot({ path: path.join(shots, `${scheme}-${width}-${String(i++).padStart(2, '0')}.png`) }); }
  }
  console.log(scheme, width, errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
