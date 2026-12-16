// check_page.mjs: lesson 2's own checks (build/checks.md, section 2). Run from the repo root:
//   node technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/reading_a_training_run/src/check_page.mjs <page index.html> <shots dir outside the repo>
// Per scheme and width: no page or console error, no visible #jsErr, no sideways scroll, no NaN/undefined/Infinity in any tab
// (every aside and gallery answer opened); every figure drawn (non-empty); every toggle button clicked; screenshots of every
// split section of the Reading tab, the summary, and the gallery tab.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page = process.argv[2], dir = process.argv[3];
if (!page || !dir) { console.error('usage: check_page.mjs <index.html> <shots dir>'); process.exit(2); }
fs.mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + path.resolve(page)); await p.$eval('#tabs button[data-t="t-read"]', x => x.click()); await new Promise(r => setTimeout(r, 500));
  const FIGS = ['rt-f0', 'rt-f1', 'rt-f2', 'rt-f3', 'rt-f3w', 'rt-f4', 'rt-f5', 'rt-f6', 'rt-f7', 'rt-f8', 'rt-pipe'];
  const figs = await p.$$eval(FIGS.map(i => '#' + i).join(','), l => l.map(e => [e.id, e.innerHTML.length]));
  for (const [id, n] of figs) if (n < 200) errs.push('figure empty: ' + id);
  for (const btn of await p.$$('#rt-f6b button')) { await btn.click(); await new Promise(r => setTimeout(r, 50)); await btn.click(); }
  const secs = await p.$$('#t-read .s3sp');
  for (let i = 0; i < secs.length; i++) { await secs[i].evaluate(e => e.scrollIntoView()); await new Promise(r => setTimeout(r, 120)); try { await secs[i].screenshot({ path: path.join(dir, `read-${scheme}-${width}-${i + 1}.png`) }); } catch (e) { errs.push('section ' + (i + 1) + ': ' + e.message); } }
  const s = await p.$('#rt-sum'); if (s) { try { await s.screenshot({ path: path.join(dir, `read-${scheme}-${width}-summary.png`) }); } catch (e) { errs.push('summary: ' + e.message); } }
  for (const t of await p.$$eval('#tabs button[data-t^="t-"]', bs => bs.map(x => x.dataset.t))) {
    await p.$eval(`button[data-t=${t}]`, x => x.click()); await new Promise(r => setTimeout(r, 300));
    await p.$$eval('#' + t + ' details', d => d.forEach(x => { x.open = true }));
    if (t === 't-lab') { const g = await p.$('#t-lab'); try { await g.screenshot({ path: path.join(dir, `lab-${scheme}-${width}.png`) }); } catch (e) { errs.push('lab shot: ' + e.message); }
      const empty = await p.$$eval('#t-lab .rt-gfig', l => l.filter(e => e.innerHTML.length < 200).length); if (empty) errs.push(empty + ' gallery figures empty'); }
    if (t === 't-adv') { const g = await p.$('#t-adv'); try { await g.screenshot({ path: path.join(dir, `adv-${scheme}-${width}.png`) }); } catch (e) { errs.push('adv shot: ' + e.message); } }
    const txt = await p.$eval('#' + t, el => el.innerText);
    if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt)) errs.push(`${t}: NaN/undefined/Infinity`);
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) errs.push(`${t}: sideways scroll`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
