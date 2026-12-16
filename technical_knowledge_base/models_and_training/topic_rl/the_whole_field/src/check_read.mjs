// The Reading tab's widgets at 1400 px light, 920 px light and 390 px dark: every walk and estimate button, the λ slider at 0, 0.5 and 1,
// every path through the decision tree; no errors, NaN, undefined or Infinity, no sideways scroll, no SVG label under 11 px; each split two columns at 1400 px.
// The widget's table is checked against the engine (window.WFX) for every walk, both estimates and three λ. Screenshots of every card into the shots folder.
// usage (from the repo root): node technical_knowledge_base/models_and_training/topic_rl/the_whole_field/src/check_read.mjs <shot folder outside the repo>
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import fs from 'node:fs';
const here = path.dirname(fileURLToPath(import.meta.url));
const R = createRequire(path.resolve(here, '../../../../../html_utils/package.json')); const puppeteer = R('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2];
if (!shots) { console.log('usage: check_read.mjs <shot folder>'); process.exit(2) }
fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
const problems = []; let actions = 0;
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} });
  await p.goto(file); await wait(400);
  const tag = `${scheme} ${width}`;
  if (width === 1400) { const n = await p.$$eval('#t-read .s3sp', xs => xs.filter(x => { const l = x.querySelector('.s3L'), r = x.querySelector('.s3R'); return !(l && r && r.getBoundingClientRect().left > l.getBoundingClientRect().right - 2) }).length); if (n) problems.push(`${tag}: ${n} splits not two columns`) }
  // the one-walk widget: every combination, the table against the engine
  for (const est of ['true', 'zero']) {
    await p.$eval(`#wf-one-est button[data-m=${est}]`, e => e.click()); actions++;
    for (let k = 0; k < 5; k++) {
      await p.$eval(`#wf-one-walk button[data-m="${k}"]`, e => e.click()); actions++;
      for (const lam of ['0', '0.5', '1']) {
        await p.$eval('#wf-one-lam', (e, v) => { e.value = v; e.dispatchEvent(new Event('input')) }, lam); actions++;
        const r = await p.evaluate((k, est, lam) => { const X = window.WFX, V = est === 'true' ? X.Vt : X.Vt.map(() => 0), t = X.targets(X.walks[k], V, +lam);
          const cells = [...document.querySelectorAll('#wf-one-tab tbody tr td.n')].map(td => +td.textContent.replace('−', '-').replace('+', ''));
          const want = [t.td, t.n2, t.n3, t.lam, t.mc, t.dp, t.adv, t.delta, t.gae];
          return cells.length === 9 && want.every((v, i) => Math.abs(v - cells[i]) < 0.006) ? '' : JSON.stringify({ cells, want }) }, k, est, lam);
        if (r) problems.push(`${tag}: walk ${k + 1} ${est} λ ${lam}: table differs from the engine ${r}`);
        if (lam === '1') { const mc = await p.evaluate(() => { const c = [...document.querySelectorAll('#wf-one-tab tbody tr td.n')].map(td => td.textContent); return c[3] === c[4] }); if (!mc) problems.push(`${tag}: λ = 1 is not Monte Carlo`) }
        if (lam === '0') { const td = await p.evaluate(() => { const c = [...document.querySelectorAll('#wf-one-tab tbody tr td.n')].map(td => td.textContent); return c[3] === c[0] }); if (!td) problems.push(`${tag}: λ = 0 is not TD(0)`) }
      }
    }
  }
  await p.$eval('#wf-one-est button[data-m=true]', e => e.click()); await p.$eval('#wf-one-walk button[data-m="0"]', e => e.click()); await p.$eval('#wf-one-lam', e => { e.value = '0.5'; e.dispatchEvent(new Event('input')) });
  // the decision tree: every path to a leaf
  const leaves = new Set();
  async function walk(depth) { if (depth > 12) return;
    const n = await p.$$eval('#wf-tree button[data-k]', bs => bs.length);
    if (!n) { leaves.add(await p.$eval('#wf-tree .leaf b', e => e.textContent)); return }
    for (let i = 0; i < n; i++) { await p.$$eval('#wf-tree button[data-k]', (bs, i) => bs[i].click(), i); actions++; await walk(depth + 1); await p.$eval('#wf-tree button[data-back]', e => e.click()); actions++ } }
  await walk(0); if (leaves.size !== 13) problems.push(`${tag}: tree reached ${leaves.size} leaves, expected 13`);
  // text checks, small SVG text, sideways scroll
  const t = await p.$eval('#t-read', e => e.innerText); const m = t.match(/.{0,40}\b(NaN|undefined|Infinity)\b.{0,40}/); if (m) problems.push(`${tag}: "${m[0]}"`);
  const small = await p.$$eval('#t-read svg text', ts => ts.filter(x => x.getBoundingClientRect().height > 0 && parseFloat(getComputedStyle(x).fontSize) * (x.ownerSVGElement.getBoundingClientRect().width / (x.ownerSVGElement.viewBox.baseVal.width || 1)) < 10.9).map(x => x.textContent).slice(0, 5));
  if (small.length) problems.push(`${tag}: SVG text under 11 px: ${small.join(' | ')}`);
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)) problems.push(`${tag}: sideways scroll`);
  // screenshots of each card
  if (width !== 920 || true) for (const id of ['wf-mapc', 'wf-uvc', 'wf-onec', 'wf-gpic', 'wf-tree', 'wf-axt', 'wf-conft', 'wf-lcards', 'wf-spine']) {
    const el = await p.$('#' + id); if (!el) { problems.push('missing #' + id); continue }
    await p.$eval('#' + id, e => e.scrollIntoView({ block: 'start' })); await wait(250);
    await el.screenshot({ path: path.join(shots, `rd-${id}-${scheme}-${width}.png`) }) }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  if (errs.length) problems.push(`${tag}: ${errs.join(' | ')}`);
  await p.close();
}
await b.close();
console.log(`read check: ${actions} actions, ${problems.length} problems`); problems.forEach(x => console.log('  ' + x));
process.exit(problems.length ? 1 : 0);
