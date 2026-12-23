// Layout and figure checks for lesson 3 (Metrics). The page has no animations or 3D stages: every figure is a static
// drawing or table. Checks, at 1400 light, 920 light and 390 dark: no script errors, no NaN or undefined in figure text,
// no sideways scroll; every figure (.ev-fig in the Reading tab) is drawn; the splits are two columns at 1400 px and one
// below 1100 px; nothing on the page redraws by itself (the svgs are unchanged after 2 s) and no element animates
// under prefers-reduced-motion.
// usage (from the repo root): node technical_knowledge_base/measurement/topic_evaluation_and_llm_judges/metrics/src/check_stages.mjs <shots dir outside the repo>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2];
if (!shots) { console.error('usage: check_stages.mjs <shots dir outside the repo>'); process.exit(2) }
fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms));
const problems = [];
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined, args: process.platform === 'linux' ? ['--no-sandbox'] : [] });
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }]);
  await p.goto(file); await wait(600);
  for (const tab of ['t-read', 't-adv']) {
    await p.$eval(`button[data-t=${tab}]`, x => x.click()); await wait(400);
    const r = await p.evaluate(tab => {
      const root = document.getElementById(tab);
      const figs = [...root.querySelectorAll('.ev-fig')].map(f => ({ id: f.id, drawn: f.querySelector('svg, .m3-toks') !== null, text: f.textContent }));
      const splits = [...root.querySelectorAll('.s3sp')].map(s => { const L = s.querySelector('.s3L'), R = s.querySelector('.s3R');
        if (!L || !R) return 'full'; const a = L.getBoundingClientRect(), c = R.getBoundingClientRect(); return c.left >= a.right - 1 ? 'two' : 'one' });
      const tables = [...root.querySelectorAll('[id^=a3-] table')].length;
      return { figs, splits, tables, side: document.documentElement.scrollWidth > innerWidth, svg: [...root.querySelectorAll('svg')].map(s => s.outerHTML).join('') };
    }, tab);
    for (const f of r.figs) { if (!f.drawn) problems.push(`${width} ${tab} ${f.id} not drawn`); if (/NaN|undefined/.test(f.text)) problems.push(`${width} ${tab} ${f.id} NaN or undefined`) }
    const want = width >= 1100 ? 'two' : 'one';
    r.splits.forEach((s, i) => { if (s !== 'full' && s !== want) problems.push(`${width} ${tab} split ${i}: ${s}, want ${want}`) });
    if (tab === 't-adv' && r.tables < 5) problems.push(`${width} t-adv: ${r.tables} tables drawn, want 5`);
    if (r.side) problems.push(`${width} ${tab} sideways scroll`);
    await wait(2000);
    const again = await p.evaluate(tab => [...document.getElementById(tab).querySelectorAll('svg')].map(s => s.outerHTML).join(''), tab);
    if (again !== r.svg) problems.push(`${width} ${tab}: figures redrew by themselves`);
    const anim = await p.evaluate(() => document.getAnimations().length);
    if (anim) problems.push(`${width} ${tab}: ${anim} running animations under reduced motion`);
    console.log(scheme, width, tab, 'figures', r.figs.length, 'splits', r.splits.join(','), 'tables', r.tables);
  }
  await p.screenshot({ path: path.join(shots, `m3-${width}-${scheme}.png`) });
  errs.forEach(e => problems.push(`${width}: ${e}`)); await p.close();
}
await b.close();
console.log(problems.length ? problems.join('\n') : '', '\nproblems', problems.length);
