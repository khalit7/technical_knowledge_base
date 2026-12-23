// Exercise every figure and control of the Reading tab at 1400 light and 390 dark: no page errors, no NaN/undefined/
// Infinity in visible text, no sideways scroll, SVG text at least 10.5 px on screen, every figure drawn; step both
// steppers through every step and toggle the confusion-matrix mode. Screenshots of every card (steppers mid-way and at
// the end) go to the folder given as the argument (outside the repo).
// usage (from the repo root): node technical_knowledge_base/measurement/topic_evaluation_and_llm_judges/building_a_judge/src/check_l7.mjs <out dir>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html');
const out = process.argv[2]; if (!out) { console.error('usage: check_l7.mjs <out dir>'); process.exit(2); }
fs.mkdirSync(out, { recursive: true });
const figs = ['l7-goldf', 'l7-cmf', 'l7-toldf', 'l7-askf', 'l7-juryf', 'l7-rgf', 'l7-bef'];
const b = await puppeteer.launch({ headless: 'shell' });
const problems = [];
for (const [scheme, width] of [['light', 1400], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 1000 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }]);
  await p.goto(file, { waitUntil: 'load' });
  await p.evaluate(() => { document.querySelector('#tabs button[data-t="t-read"]').click(); });
  const audit = async where => {
    const r = await p.evaluate(figs => {
      const small = [];
      document.querySelectorAll('.tab:not([hidden]) svg text').forEach(t => {
        const m = t.ownerSVGElement && t.ownerSVGElement.getScreenCTM(); if (!m) return;
        const fs = parseFloat(getComputedStyle(t).fontSize) * m.a;
        if (fs < 10.45 && t.getBoundingClientRect().width > 0) small.push(t.textContent.slice(0, 20) + ' ' + fs.toFixed(1));
      });
      const vis = [...document.querySelectorAll('.tab:not([hidden])')].map(x => x.innerText).join(' ');
      const bad = vis.match(/.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/g) || [];
      const empty = figs.filter(id => { const e = document.getElementById(id); return !e || !e.querySelector('svg') });
      return { small, bad, empty, side: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1 };
    }, figs);
    if (r.small.length) problems.push(`${scheme}${width} ${where}: small svg text ${r.small.slice(0, 3).join(' | ')}`);
    if (r.bad.length) problems.push(`${scheme}${width} ${where}: ${r.bad.slice(0, 3).join(' | ')}`);
    if (r.empty.length) problems.push(`${scheme}${width} ${where}: empty figures ${r.empty.join(', ')}`);
    if (r.side) problems.push(`${scheme}${width} ${where}: sideways scroll`);
  };
  await audit('load');
  const shot = async (sel, name) => {
    const e = await p.$(sel); if (!e) { problems.push(`${scheme}${width}: missing ${sel}`); return; }
    await p.evaluate(s => document.querySelector(s).scrollIntoView({ block: 'center' }), sel);
    const bb = await e.boundingBox(); if (!bb || bb.width < 2) { problems.push(`${scheme}${width}: ${sel} not visible`); return; }
    const sy = await p.evaluate(() => scrollY);
    await p.screenshot({ path: path.join(out, `${name}-${scheme}-${width}.png`), clip: { x: bb.x, y: Math.max(0, bb.y + sy), width: bb.width, height: Math.min(bb.height, 1000) } });
  };
  for (const [ctl, n, card] of [['l7-gold-ctl', 5, '#l7-gold-card'], ['l7-rg-ctl', 5, '#l7-rg-card']]) {
    for (let i = 0; i < n; i++) {
      await p.evaluate((ctl, i) => { const s = document.getElementById(ctl + '-s'); s.value = i; s.dispatchEvent(new Event('input')); }, ctl, i);
      await audit(`${ctl} step ${i}`);
      if (i === 2 || i === n - 1) await shot(card, `${ctl}-s${i}`);
    }
  }
  for (const m of ['q', 'c']) { await p.evaluate(m => document.querySelector(`#l7-cm-mode button[data-m="${m}"]`).click(), m); await audit('cm ' + m); await shot('#l7-cmf', 'cm-' + m); }
  for (const id of ['l7-toldf', 'l7-askf', 'l7-juryf', 'l7-bef']) await shot('#' + id, id);
  for (const tab of ['t-adv', 't-more']) { await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); scrollTo(0, 0); }, tab); await audit(tab); await p.screenshot({ path: path.join(out, `${tab}-${scheme}-${width}.png`) }); }
  if (errs.length) problems.push(`${scheme}${width}: errors ${errs.slice(0, 3).join(' | ')}`);
  await p.close();
}
await b.close();
console.log(problems.length ? 'problems ' + problems.length + '\n - ' + problems.join('\n - ') : 'check_l7: all figures and controls fine');
process.exit(problems.length ? 1 : 0);
