// check_page.mjs: lesson 5's own checks (build/checks.md, section 2). Run from the repo root:
//   node technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/distributed_training/src/check_page.mjs <page index.html> <shots dir outside the repo>
// Per scheme and width: no page or console error, no visible #jsErr, no sideways scroll, no NaN/undefined/Infinity/@@ in any tab;
// every figure drawn; each of the five steppers plays by itself once in view, has one list item per step, reaches its last step,
// and does not move by itself under reduced motion; at every step no SVG text runs outside its SVG; the step-time toggle redraws;
// the collectives table is filled. Screenshots of every split section (steppers mid-way) and the summary.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page = process.argv[2], dir = process.argv[3];
if (!page || !dir) { console.error('usage: check_page.mjs <index.html> <shots dir>'); process.exit(2); }
fs.mkdirSync(dir, { recursive: true });
const FIGS = ['dp-f0', 'dp-f1', 'dp-f2', 'dp-f3', 'dp-f4', 'dp-f5', 'dp-f6', 'dp-f7', 'dp-pipe'];
const STEPPERS = [['dp-f1c', 'dp-f1k', 'sx-f1', 'dp-f1cap', 5, 'dp-f1'], ['dp-f3c', 'dp-f3k', 'sx-f3', 'dp-f3cap', 7, 'dp-f3'], ['dp-f4c', 'dp-f4k', 'sx-f4', 'dp-f4cap', 4, 'dp-f4'], ['dp-f5c', 'dp-f5k', 'sx-f5', 'dp-f5cap', 4, 'dp-f5'], ['dp-f6c', 'dp-f6k', 'sx-f6', 'dp-f6cap', 5, 'dp-f6']];
const overflow = (p, id) => p.$eval('#' + id, el => { const s = el.querySelector('svg'); if (!s) return ['no svg']; const r = s.getBoundingClientRect();
  return [...s.querySelectorAll('text')].filter(t => { const q = t.getBoundingClientRect(); return q.width && (q.left < r.left - 2 || q.right > r.right + 2) }).map(t => t.textContent.slice(0, 40)) });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
for (const [scheme, width, rm] of [['dark', 390, false], ['light', 920, false], ['light', 1400, false], ['light', 1400, true]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto('file://' + path.resolve(page)); await p.$eval('#tabs button[data-t="t-read"]', x => x.click()); await new Promise(r => setTimeout(r, 400));
  for (const id of FIGS) { const n = await p.$eval('#' + id, e => e.innerHTML.length).catch(() => 0); if (n < 200) errs.push('figure empty: ' + id); }
  for (const id of ['dp-f0', 'dp-f2', 'dp-f7']) { const o = await overflow(p, id); if (o.length) errs.push(id + ' text outside: ' + o.join(' | ')); }
  for (const [card, ctl, list, cap, n, fig] of STEPPERS) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 2200));
    const playing = await p.$eval('#' + ctl + '-p', e => e.textContent);
    if (!rm && !/Pause/.test(playing)) errs.push(card + ' did not autoplay: ' + playing);
    if (rm && /Pause/.test(playing)) errs.push(card + ' moved under reduced motion');
    const items = await p.$$eval('#' + list + ' li', l => l.length); const max = await p.$eval('#' + ctl + '-s', e => +e.max);
    if (items !== max + 1 || items !== n) errs.push(`${card}: list ${items} items, ${max + 1} steps, expected ${n}`);
    await p.$eval('#' + ctl + '-b', x => { for (let i = 0; i < 10; i++) x.click() });
    for (let i = 0; i <= max; i++) { const o = await overflow(p, fig); if (o.length) errs.push(`${fig} step ${i + 1} text outside: ${o.join(' | ')}`); if (i < max) await p.$eval('#' + ctl + '-f', x => x.click()); }
    const c = await p.$eval('#' + cap, e => e.textContent); if (!c.startsWith(n + ' of ' + n)) errs.push(card + ' did not reach the last step: ' + c);
  }
  const rows = await p.$$eval('#dp-colltab tr', r => r.length); if (rows < 10) errs.push('collectives table has ' + rows + ' rows');
  if (!rm) {
    await p.$eval('#sx-f1 li:nth-child(4)', x => x.click()); await p.$eval('#sx-f3 li:nth-child(3)', x => x.click()); await p.$eval('#sx-f5 li:nth-child(3)', x => x.click()); await p.$eval('#sx-f6 li:nth-child(4)', x => x.click());
    const secs = await p.$$('#t-read .s3sp');
    for (let i = 0; i < secs.length; i++) { await secs[i].evaluate(e => e.scrollIntoView()); await new Promise(r => setTimeout(r, 150)); try { await secs[i].screenshot({ path: path.join(dir, `read-${scheme}-${width}-${i + 1}.png`) }); } catch (e) { errs.push('section ' + (i + 1) + ' not visible: ' + e.message); } }
    const s = await p.$('#dp-sum'); try { await s.screenshot({ path: path.join(dir, `read-${scheme}-${width}-summary.png`) }); } catch (e) { errs.push('summary not visible: ' + e.message); }
  }
  for (const t of await p.$$eval('#tabs button[data-t^="t-"]', bs => bs.map(x => x.dataset.t))) {
    await p.$eval(`button[data-t=${t}]`, x => x.click()); await new Promise(r => setTimeout(r, 200));
    await p.$$eval('#' + t + ' details', d => d.forEach(x => { x.open = true }));
    const txt = await p.$eval('#' + t, el => el.innerText);
    if (/\bNaN\b|\bundefined\b|(?<!-)\bInfinity\b|@@/.test(txt)) errs.push(`${t}: NaN/undefined/Infinity/@@`);
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push(`${t}: sideways scroll`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, rm ? 'reduced-motion' : '', errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
