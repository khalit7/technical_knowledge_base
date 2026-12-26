// node src/check_controls.mjs <page index.html>   (run from the repository root)
// Clicks every button, sets every select and range in every tab at 390 px dark and 920 px light; fails on page or
// console errors, a visible #jsErr, sideways scroll, or NaN/undefined/Infinity in the tab text. Then checks the motion rules:
// the route stepper plays once in view (2026-11-06), the Mechanisms replay widget never moves by itself.
import { createRequire } from 'node:module'; import path from 'node:path';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let bad = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_|ERR_FILE|Failed to load|CORS|Access to/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + path.resolve(process.argv[2]));
  for (const t of await p.$$eval('#tabs button[data-t]', bs => bs.map(b => b.dataset.t))) {
    await p.click(`#tabs button[data-t=${t}]`); await sleep(150);
    await p.evaluate(t => { const r = document.getElementById(t); r.querySelectorAll('details').forEach(d => d.open = true); }, t);
    const n = await p.$$eval(`#${t} button`, bs => bs.length);
    for (let i = 0; i < n; i++) await p.evaluate((t, i) => { const x = document.querySelectorAll(`#${t} button`)[i]; if (x && x.offsetParent) x.click(); }, t, i);
    await p.evaluate(t => {
      document.querySelectorAll(`#${t} select`).forEach(s => { for (const o of s.options) { s.value = o.value; s.dispatchEvent(new Event('change', { bubbles: true })); } });
      document.querySelectorAll(`#${t} input[type=range]`).forEach(r => { for (const v of [r.min, r.max]) { r.value = v; r.dispatchEvent(new Event('input', { bubbles: true })); } });
      document.querySelectorAll(`#${t} table.hm td.v`).forEach(c => c.click());
    }, t);
    await sleep(100);
    const txt = await p.$eval('#' + t, el => el.innerText);
    const nan = /\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    if (nan || side) errs.push(`${t}: ${nan ? 'NaN/undefined ' : ''}${side ? 'sideways' : ''}`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
// motion (2026-11-06): the route stepper plays by itself once scrolled into view; the Mechanisms tab's request replay is a widget and never does
{
  const p = await b.newPage(); await p.setViewport({ width: 920, height: 900 });
  await p.goto('file://' + path.resolve(process.argv[2]));
  await p.click('button[data-t=t-adv]');
  await p.$eval('#ftyped-an-card', el => el.scrollIntoView({ block: 'center' })); await sleep(5000);
  const s1 = await p.$eval('#ftyped-an-ctl-s', el => el.value);
  await p.click('button[data-t=t-mech]'); await p.$eval('#ftyped-x-card', el => el.scrollIntoView()); await sleep(3000);
  const s3 = await p.$eval('#ftyped-x-ctl-s', el => el.value);
  const good = s1 !== '0' && s3 === '0';
  console.log('motion:', good ? 'ok' : `wrong (route stepper at ${s1}, replay widget at ${s3})`); if (!good) bad++;
  await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
