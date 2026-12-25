// node src/check_controls.mjs <page index.html>   (run from the repository root)
// Clicks every segmented button, steps every animation to its last frame, toggles every checkbox and details block,
// at 390 px dark and 920 px light; fails on page errors, a visible #jsErr, sideways scroll or NaN/undefined/Infinity.
// Motion (2026-11-06): the interrupt stepper plays by itself once in view (never under reduced motion); the crash replay is a widget that never plays by itself
// and opens on its last event; Figs. 1 and 2 (2D step animations since 2026-11-19) are checked in check_stages.mjs. Screenshots the key cards into .shots/.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const file = path.resolve(process.argv[2]); const shots = path.join(path.dirname(file), '.shots'); fs.mkdirSync(shots, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
const CARDS = ['flg-h-card', 'flg-lc-pipe', 'flg-s-fig', 'flg-st-card', 'flg-c-card', 'flg-i-card', 'flg-ag-svg', 'flg-g-real'];
for (const [scheme, width, rm] of [['dark', 390, false], ['light', 920, false], ['light', 920, true]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_|ERR_FILE|Failed to load|CORS|Access to/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto('file://' + file); await p.click('button[data-t=t-adv]'); await new Promise(r => setTimeout(r, 300)); // the older page's figures live in Advanced since it became lesson 14
  // the interrupt stepper plays once in view (not under reduced motion); the crash widget never plays and rests on its last event
  {
    await p.$eval('#flg-i-ctl', el => el.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 2000));
    const t = await p.$eval('#flg-i-ctl-p', el => el.textContent), v = await p.$eval('#flg-i-ctl-s', el => el.value);
    if (rm ? (/Pause/.test(t) || v !== '0') : !/Pause/.test(t)) errs.push(`flg-i-ctl ${rm ? 'moved under reduced motion' : 'did not play in view'} (${t}, ${v})`);
    await p.$eval('#flg-c-ctl', el => el.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 2500));
    const c = await p.$eval('#flg-c-ctl-p', el => el.textContent), cv = await p.$eval('#flg-c-ctl-s', el => [el.value, el.max]);
    if (/Pause/.test(c) || cv[0] !== cv[1]) errs.push(`flg-c-ctl widget moved by itself or did not open on its last event (${c}, ${cv})`);
  }
  if (!rm) for (const t of await p.$$eval('#tabs button[data-t]', bs => bs.map(b => b.dataset.t))) {
    await p.click(`#tabs button[data-t=${t}]`);
    await p.evaluate(t => {
      const root = document.getElementById(t);
      root.querySelectorAll('details').forEach(d => d.open = true);
      root.querySelectorAll('input[type=checkbox]').forEach(c => c.click());
      const groups = [...root.querySelectorAll('.seg, .chips')];
      for (const g of groups) for (const btn of g.querySelectorAll('button')) {
        btn.click();
        root.querySelectorAll('.an-ctl input[type=range]').forEach(r => { r.value = r.max; r.dispatchEvent(new Event('input')); r.value = 1; r.dispatchEvent(new Event('input')); });
      }
      root.querySelectorAll('.an-ctl button').forEach(x => x.click());
      root.querySelectorAll('#flg-c-calls tr[data-i]').forEach(x => x.click());
    }, t);
    const txt = await p.$eval('#' + t, el => el.innerText);
    const m = txt.match(/\bNaN\b|\bundefined\b|\bInfinity\b/); const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    if (m || side) errs.push(`${t} ${scheme} ${width}: ${m ? m[0] : ''} ${side ? 'sideways' : ''}`);
  }
  if (!rm) { await p.click('button[data-t=t-adv]'); await p.evaluate(() => { document.querySelectorAll('#t-adv details').forEach(d => d.open = false); document.querySelector('#flg-s-pick button[data-m=fan_reducer]').click(); document.querySelector('#flg-c-mode button[data-m=A]').click(); });
    for (const id of CARDS) { const el = await p.$('#' + id); if (el) await el.screenshot({ path: path.join(shots, `card-${id}-${scheme}-${width}.png`) }); } }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, rm ? 'reduced-motion' : '', errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
