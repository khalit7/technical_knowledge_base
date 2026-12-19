// Lesson 11's own browser check: every figure draws at 1400 light and 390 dark, the controls change what they should,
// the slider's readout matches src/out/l11_numbers.json, and no JS error. Screenshots of each figure go to the out dir.
// usage (from the repo root): node <page>/src/check/check_page.mjs <out dir outside the repo>
import { createRequire } from 'module'; import path from 'path'; import fs from 'fs'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url)), page = path.resolve(here, '../..'), root = path.resolve(page, '../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils/package.json'))('puppeteer');
const out = process.argv[2]; if (!out) { console.error('usage: check_page.mjs <out dir>'); process.exit(2); }
fs.mkdirSync(out, { recursive: true });
const N = JSON.parse(fs.readFileSync(path.join(page, 'src/out/l11_numbers.json'), 'utf8'));
const figs = ['l11-open', 'l11-dens', 'l11-wmap', 'l11-ymap', 'l11-ycurve', 'l11-ret', 'l11-pk', 'l11-hb', 'l11-chain', 'l11-gtr', 'l11-gmem', 'l11-flow', 'l11-zoom'];
let bad = 0; const fail = m => { bad++; console.log('FAIL', m); };
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] }); const sleep = ms => new Promise(r => setTimeout(r, ms));
for (const [w, scheme] of [[1400, 'light'], [390, 'dark']]) {
  const ctx = await b.createBrowserContext(); const p = await ctx.newPage(); await p.setViewport({ width: w, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto('file://' + path.join(page, 'index.html')); await sleep(600);
  for (const id of figs) {
    if (!(await p.$(`#${id} svg`))) { fail(`${w} ${id} has no svg`); continue; }
    const card = (await p.evaluateHandle(i => document.getElementById(i).closest('.card') || document.getElementById(i), id)).asElement();
    try { await card.screenshot({ path: `${out}/${w}_${scheme}_${id}.png` }); } catch (e) { fail(`${w} ${id} not visible`); }
  }
  // wafer modes: whole-die counts in the caption
  for (const [m, n] of [['100', N.by_area.find(r => r.mm2 === 100).gross], ['858', N.reticle_rect.gross], ['750', N.gb202.gross]]) {
    await p.click(`#l11-wm-modes button[data-m="${m}"]`); const c = await p.$eval('#l11-wmap-cap', e => e.textContent);
    if (!c.includes(`: ${n} whole dies`)) fail(`${w} wafer mode ${m}: caption "${c.slice(0, 80)}"`);
  }
  // slider readout against the script's draw and model
  for (const [a, k] of [[750, '750'], [100, '100']]) {
    await p.$eval('#l11-ys', (e, v) => { e.value = v; e.dispatchEvent(new Event('input')); }, String(a));
    const t = await p.$eval('#l11-yread', e => e.textContent), d = N.draw[k];
    if (!t.includes(`${d.gross} whole dies`) || !t.includes(`${d.hit} hit`)) fail(`${w} slider ${a}: "${t}" against ${JSON.stringify(d)}`);
    const row = N.by_area.find(r => r.mm2 === a);
    if (!t.includes((100 * row.murphy).toFixed(1) + '%') || !t.includes('$' + Math.round(row.usd_per_good))) fail(`${w} slider ${a} model: "${t}"`);
    await (await p.$('#l11-ymap')).screenshot({ path: `${out}/${w}_${scheme}_ymap_${a}.png` });
  }
  for (const [g, n] of [['l11-pk-modes', 3], ['l11-hb-modes', 3]]) for (let i = 0; i < n; i++) {
    await p.click(`#${g} button[data-m="${i}"]`); const fig = g.replace('-modes', '');
    await (await p.$('#' + fig)).screenshot({ path: `${out}/${w}_${scheme}_${fig}_${i}.png` });
  }
  await p.evaluate(() => document.querySelector('[data-t="t-adv"]').click()); await sleep(400);
  const rows = await p.$$eval('#ad-yield-t tr', r => r.length); if (rows !== N.by_area.length + 1) fail(`${w} A1 table rows ${rows}`);
  if (!(await p.$('#ad-ydies svg'))) fail(`${w} ad-ydies has no svg`);
  else await (await p.$('#ad-ydies')).screenshot({ path: `${out}/${w}_${scheme}_ad-ydies.png` });
  if (errs.length) fail(`${w} page errors: ${errs.join(' | ')}`);
  const box = await p.evaluate(() => { const e = document.getElementById('jsErr'); return e && !e.hidden ? e.textContent : ''; }); if (box) fail(`${w} errbox: ${box}`);
  await ctx.close();
}
await b.close(); console.log(bad ? `check_page: ${bad} problems` : 'check_page: 0 problems'); process.exit(bad ? 1 : 0);
