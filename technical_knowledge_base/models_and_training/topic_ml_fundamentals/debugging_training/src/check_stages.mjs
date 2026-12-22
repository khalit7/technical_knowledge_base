// Every figure of the Reading tab is drawn; the four fault buttons and the four views of run C (section 8) work and nothing plays by itself; every closed box opens;
// a link to a place inside the closed box of the tab "When training goes wrong" opens it with its charts; no error, NaN, undefined or sideways scroll.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const url = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] }), bad = [], wait = ms => new Promise(r => setTimeout(r, ms));
for (const [w, scheme] of [[1400, 'light'], [920, 'light'], [390, 'dark']]) {
  const p = await b.newPage(), at = w + ' ' + scheme + ': '; p.on('pageerror', e => bad.push(at + e.message));
  await p.setViewport({ width: w, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(url); await wait(500);
  const F = ['twf', 'okf', 'lbf', 'obf', 'cvf', 'inf', 'lkf', 'prf', 'trf', 'csf'];
  const state = () => p.evaluate(F => F.map(f => { const e = document.getElementById('dt-' + f), s = e && e.querySelector('svg'); return !s ? f + ' empty' : /NaN|undefined|Infinity/.test(s.outerHTML) ? f + ' NaN' : s.getBoundingClientRect().width > e.clientWidth + 1 ? f + ' too wide' : '' }).filter(Boolean), F);
  bad.push(...(await state()).map(s => at + s));
  const shot = async (sel, n) => { if (shots) { const e = await p.$(sel); await e.screenshot({ path: path.join(shots, `${n}-${w}.png`) }) } };
  if (shots) for (const s of ['start', 'first', 'data', 'batch', 'curve', 'inside', 'result', 'one', 'case', 'bugs', 'build', 'end', 'part']) { const e = await p.evaluateHandle(s => { const x = document.getElementById('dt-' + s); return x.closest('.s3sp') || x }, s); await e.screenshot({ path: path.join(shots, `${s}-${w}.png`) }) }
  const h0 = await p.$eval('#dt-csf', e => e.innerHTML); await p.$eval('#dt-csf', e => e.scrollIntoView()); await wait(1500); if (h0 !== await p.$eval('#dt-csf', e => e.innerHTML)) bad.push(at + 'run C moved by itself');
  for (const m of ['small', 'sorted', 'noz', 'big']) { await p.$eval(`#dt-cvb [data-m=${m}]`, e => e.click()); await wait(40); bad.push(...(await state()).map(s => at + m + ' ' + s)); await shot('#dt-cvf', 'cv-' + m) }
  const caps = new Set();
  for (const m of [0, 3, 5, 6]) { await p.$eval(`#dt-csb [data-m="${m}"]`, e => e.click()); await wait(80); caps.add(await p.$eval('#dt-csc', e => e.textContent)); bad.push(...(await state()).map(s => at + 'run C ' + m + ' ' + s)); await shot('#dt-csf', 'case-' + m) }
  if (caps.size !== 4) bad.push(at + 'captions of run C: ' + caps.size);
  const open = await p.evaluate(() => document.getElementById('dt-steps').innerText);                 // the whole case is on the main line, not in closed boxes
  for (const t of ['Check 1', 'Check 2', 'Check 3', 'Check 4', '5.69', 'broadcasting', '1,166', '0.479 to 0.303']) if (!open.includes(t)) bad.push(at + 'run C hides ' + t);
  const nums = await p.evaluate(() => [...document.querySelectorAll('#t-read h2 .num')].map(e => e.textContent).join());
  if (nums !== '1,2,3,4,5,6,7,8') bad.push(at + 'section numbers: ' + nums);
  await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await wait(100);
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)) bad.push(at + 'sideways scroll');
  await p.goto('about:blank'); await p.goto(url + '#dg-h-spike'); await wait(600);
  const s = await p.evaluate(() => [document.getElementById('dg-big').open, !!document.querySelector('#dg-sw svg'), !!document.querySelector('#dg-spp svg'), Math.max(0, ...[...document.querySelectorAll('#dg-sw svg')].map(x => x.getBoundingClientRect().width))]);
  if (!s[0] || !s[1] || !s[2] || s[3] < 200) bad.push(at + 'link to the spikes: ' + s); await p.close()
}
await b.close(); console.log(bad.length ? bad.join('\n') : 'figures, buttons, run C, boxes and links: all right'); process.exit(bad.length ? 1 : 0);
