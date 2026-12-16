// check_page.mjs: lesson 6's own checks (build/checks.md, section 2). Run from the repo root:
//   node technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/model_parallelism/src/check_page.mjs <page index.html> <shots dir outside the repo>
// Per scheme and width: no page or console error, no visible #jsErr, no sideways scroll, no NaN/undefined/Infinity in any tab;
// every figure drawn; each of the four steppers plays by itself once in view, has one list item per step and reaches its
// last step, and does not move by itself under reduced motion; every toggle and slider redraws without error; the page's
// pipeline simulator (window.MPSIM) gives exactly src/out/pipe_sim.json's idle shares and peaks. Screenshots of every split
// section (steppers mid-way) and the summary.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page = process.argv[2], dir = process.argv[3];
if (!page || !dir) { console.error('usage: check_page.mjs <index.html> <shots dir>'); process.exit(2); }
fs.mkdirSync(dir, { recursive: true });
const SIM = JSON.parse(fs.readFileSync(path.join(path.dirname(page), 'src/out/pipe_sim.json'), 'utf8')).cases;
const FIGS = ['mp-f0', 'mp-f1', 'mp-f2', 'mp-f3', 'mp-f4', 'mp-f4b', 'mp-f4cb', 'mp-f5', 'mp-f6', 'mp-f7', 'mp-pipe'];
const STEPPERS = [['mp-f1c', 'mp-f1k', 'sx-f1', 'mp-f1cap', 5], ['mp-f4c0', 'mp-f4k', 'sx-f4', 'mp-f4cap', 5], ['mp-f5c', 'mp-f5k', 'sx-f5', 'mp-f5cap', 4], ['mp-f6c', 'mp-f6k', 'sx-f6', 'mp-f6cap', 5]];
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
for (const [scheme, width, rm] of [['dark', 390, false], ['light', 920, false], ['light', 1400, false], ['light', 1400, true]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto('file://' + path.resolve(page)); await p.$eval('#tabs button[data-t="t-read"]', x => x.click()); await new Promise(r => setTimeout(r, 400));
  for (const id of FIGS) { const n = await p.$eval('#' + id, e => e.innerHTML.length).catch(() => 0); if (n < 200) errs.push('figure empty: ' + id); }
  // the simulator against pipe_sim.py
  if (width === 1400 && !rm) {
    const diffs = await p.evaluate(cases => cases.filter(c => { const r = window.MPSIM(c.p, c.m, c.v, c.sched); return Math.abs(r.idle - c.idle_share) > 1e-9 || r.peak.some((x, i) => Math.abs(x - c.peak_held[i]) > 1e-9) }).map(c => `${c.sched} p${c.p} m${c.m} v${c.v}`), SIM);
    if (diffs.length) errs.push('simulator differs from pipe_sim.json: ' + diffs.join(', ')); else console.log('simulator matches pipe_sim.json on', SIM.length, 'cases');
  }
  for (const [card, ctl, list, cap, n] of STEPPERS) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 2200));
    const playing = await p.$eval('#' + ctl + '-p', e => e.textContent);
    if (!rm && !/Pause/.test(playing)) errs.push(card + ' did not autoplay: ' + playing);
    if (rm && /Pause/.test(playing)) errs.push(card + ' moved under reduced motion');
    const items = await p.$$eval('#' + list + ' li', l => l.length); const max = await p.$eval('#' + ctl + '-s', e => +e.max);
    if (items !== max + 1 || items !== n) errs.push(`${card}: list ${items} items, ${max + 1} steps, expected ${n}`);
    for (let i = 0; i < max; i++) await p.$eval('#' + ctl + '-f', x => x.click());
    const c = await p.$eval('#' + cap, e => e.textContent); if (!c.startsWith(n + ' of ' + n)) errs.push(card + ' did not reach the last step: ' + c);
  }
  // toggles and sliders
  for (const seg of ['mp-f2m', 'mp-f5m']) for (const k of await p.$$eval('#' + seg + ' button', bs => bs.map((_, i) => i))) {
    await p.$$eval('#' + seg + ' button', (bs, i) => bs[i].click(), k); await new Promise(r => setTimeout(r, 60)); }
  await p.$$eval('#mp-f2m button', bs => bs[1].click());
  for (const [id, v] of [['mp-p', 8], ['mp-m', 20], ['mp-v', 2]]) await p.$eval('#' + id, (e, v) => { e.value = v; e.dispatchEvent(new Event('input')) }, v);
  const c4 = await p.$eval('#mp-f4ccap', e => e.textContent); if (!/GPipe and 1F1B 26%, interleaved 15%/.test(c4)) errs.push('widget caption: ' + c4);
  for (const [id, v] of [['mp-p', 16], ['mp-m', 16], ['mp-v', 1]]) await p.$eval('#' + id, (e, v) => { e.value = v; e.dispatchEvent(new Event('input')) }, v);
  if (!rm) {
    await p.$eval('#sx-f1 li:nth-child(4)', x => x.click()); await p.$eval('#sx-f4 li:nth-child(3)', x => x.click()); await p.$eval('#sx-f5 li:nth-child(4)', x => x.click()); await p.$eval('#sx-f6 li:nth-child(2)', x => x.click());
    const secs = await p.$$('#t-read .s3sp');
    for (let i = 0; i < secs.length; i++) { await secs[i].evaluate(e => e.scrollIntoView()); await new Promise(r => setTimeout(r, 150)); try { await secs[i].screenshot({ path: path.join(dir, `read-${scheme}-${width}-${i + 1}.png`) }); } catch (e) { errs.push('section ' + (i + 1) + ' not visible: ' + e.message); } }
    const s = await p.$('#mp-sum'); try { await s.screenshot({ path: path.join(dir, `read-${scheme}-${width}-summary.png`) }); } catch (e) { errs.push('summary not visible: ' + e.message); }
  }
  for (const t of await p.$$eval('#tabs button[data-t^="t-"]', bs => bs.map(x => x.dataset.t))) {
    await p.$eval(`button[data-t=${t}]`, x => x.click()); await new Promise(r => setTimeout(r, 200));
    await p.$$eval('#' + t + ' details', d => d.forEach(x => { x.open = true }));
    const txt = await p.$eval('#' + t, el => el.innerText);
    if (/\bNaN\b|\bundefined\b|\bInfinity\b|@@/.test(txt)) errs.push(`${t}: NaN/undefined/Infinity/@@`);
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push(`${t}: sideways scroll`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, rm ? 'reduced-motion' : '', errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
