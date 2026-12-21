// node <page>/src/check_figs.mjs <page index.html> <shots dir outside the repo>   (run from the repo root)
// Lesson 6's own checks, at 390 dark, 920 light and 1400 light: every mode button of every Reading figure and every
// planner slider, the Load-test lab's presets; page errors, NaN/undefined/Infinity and unfilled @TOKENS@ in every tab's
// text, empty figures, sideways scroll; a screenshot of every Reading card in each of its modes.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page_ = path.resolve(process.argv[2]), dir = process.argv[3];
if (!dir) { console.error('usage: node src/check_figs.mjs <index.html> <shots dir>'); process.exit(2); }
fs.mkdirSync(dir, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined, args: ['--no-sandbox'] });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let bad = 0;
const FIGS = ['cp-sys', 'cp-cofig', 'cp-stfig', 'cp-flame', 'cp-lbfig', 'cp-lbstrip', 'cp-cafig', 'cp-pkfig', 'cp-plfig', 'cp-sumfig'];
const MODES = { 'cp-co-mode': 'cp-cofig', 'cp-fl-mode': 'cp-flame', 'cp-lb-mode': 'cp-lbfig', 'cp-ca-mode': 'cp-cafig' };
const shot = async (p, id, file, errs) => { try { const h = await p.$('#' + id); const c = await h.evaluateHandle(e => e.closest('.card') || e);
  await c.evaluate(e => e.scrollIntoView({ block: 'start' })); await sleep(150); await c.screenshot({ path: file }); } catch (e) { errs.push(`screenshot ${id}: ${e.message.slice(0, 60)}`); } };
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json|ERR_NETWORK|ERR_FILE_NOT_FOUND/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page_); await sleep(400); await p.$eval('button[data-t=t-read]', e => e.click()); await sleep(300);
  for (const id of FIGS) {
    const n = await p.$eval('#' + id, e => e.querySelectorAll('svg *').length).catch(() => -1);
    if (n < 5) errs.push(`#${id} empty (${n})`);
  }
  for (const [seg, fig] of Object.entries(MODES)) {
    const ms = await p.$$eval(`#${seg} button`, l => l.map(b => b.dataset.m));
    for (const m of ms) { await p.$eval(`#${seg} button[data-m="${m}"]`, e => e.click()); await sleep(120);
      const n = await p.$eval('#' + fig, e => e.querySelectorAll('svg *').length); if (n < 5) errs.push(`#${fig} empty in mode ${m}`);
      await shot(p, fig, `${dir}/${fig}-${m}-${scheme}-${width}.png`, errs); }
    await p.$eval(`#${seg} button`, e => e.click());
  }
  // flame graph hover
  await p.$eval('#cp-flame', e => { const r = e.getBoundingClientRect(); e.dispatchEvent(new MouseEvent('mousemove', { clientX: r.left + r.width * 0.3, clientY: r.bottom - 30, bubbles: true })); });
  if (!/% of/.test(await p.$eval('#cp-fl-hover', e => e.textContent))) errs.push('flame hover shows nothing');
  // planner sliders: extremes
  if (!(await p.$('#cp-pl-msgs_day'))) errs.push('planner has no sliders'); else for (const id of ['msgs_day', 'peak', 'target', 'growth', 'lead']) for (const end of ['min', 'max']) {
    await p.$eval(`#cp-pl-${id}`, (e, end) => { e.value = e[end]; e.dispatchEvent(new Event('input')); }, end); await sleep(30); }
  await p.evaluate(() => { for (const e of document.querySelectorAll('#cp-pl-in input')) { e.value = e.defaultValue; e.dispatchEvent(new Event('input')); } });
  const out = await p.$eval('#cp-pl-out', e => e.textContent).catch(() => ''); if (!/GPUs/.test(out)) errs.push('planner output empty');
  for (const id of ['cp-sys', 'cp-stfig', 'cp-lbstrip', 'cp-pkfig', 'cp-plfig', 'cp-sumfig']) await shot(p, id, `${dir}/${id}-${scheme}-${width}.png`, errs);
  for (const t of ['t-read', 't-adv', 't-lab', 't-more']) {
    await p.$eval(`button[data-t=${t}]`, e => e.click()); await sleep(400);
    if (t === 't-lab') { const chips = await p.$$('#lab-pre button'); for (const c of chips.slice(0, 3)) { await c.click(); await sleep(400); } }
    const txt = await p.$eval('#' + t, el => el.innerText);
    if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(txt)) errs.push(`${t}: NaN/undefined`);
    if (/@[A-Z][A-Z0-9_]+@/.test(txt)) errs.push(`${t}: unfilled placeholder ${txt.match(/@[A-Z][A-Z0-9_]+@/)[0]}`);
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)) errs.push(`${t}: sideways scroll`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); console.log(bad ? `problems ${bad}` : 'problems 0'); process.exit(bad ? 1 : 0);
