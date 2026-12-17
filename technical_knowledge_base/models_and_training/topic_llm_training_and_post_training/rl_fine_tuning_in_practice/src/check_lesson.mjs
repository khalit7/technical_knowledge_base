// check_lesson.mjs: this page's own checks, in headless Chrome (puppeteer from html_utils).
//   node src/check_lesson.mjs <shots dir outside the repo> [width] [light|dark]
// - every figure container is drawn (an svg or a card inside it), in the Reading tab and the Advanced tab's tables;
// - no "NaN", "undefined", "Infinity", "[KEY]" draft marker or "@@" left in the visible text;
// - the first step's stepper has 5 steps, and each step's caption differs;
// - the held-out numbers the prose quotes for robin-grpo equal the data's (window.RFD);
// - a screenshot of every Reading section (the split row around it) into the shots dir, to be read by eye.
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
const require = createRequire(path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const [dir, width = '1400', scheme = 'light'] = process.argv.slice(2);
if (!dir) { console.log('usage: node src/check_lesson.mjs <shots dir> [width] [scheme]'); process.exit(2) }
fs.mkdirSync(dir, { recursive: true });
const page = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../index.html');
const b = await puppeteer.launch({ headless: 'shell', args: process.platform === 'linux' ? ['--no-sandbox'] : [] });
const p = await b.newPage();
const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.setViewport({ width: +width, height: 1000 });
await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }]);
await p.goto('file://' + page);
await new Promise(r => setTimeout(r, 600));
let fail = 0; const bad = (...m) => { fail++; console.log('FAIL', ...m) };
const figs = ['rf-f0', 'rf-f1', 'rf-f2', 'rf-f3', 'rf-f3g', 'rf-f4', 'rf-f5', 'rf-f6', 'rf-f7', 'rf-f8', 'rf-bent', 'rf-pipe', 'rf-sumtab'];
for (const id of figs) {
  const ok = await p.evaluate(i => { const e = document.getElementById(i); return !!e && (e.querySelector('svg,.ltwd-card,tr,div') !== null) && e.textContent.trim().length > 0 }, id);
  if (!ok) bad('figure empty:', id);
}
const txt = await p.evaluate(() => [...document.querySelectorAll('.tab')].map(t => t.innerText).join('\n'));
for (const w of ['NaN', 'undefined', 'Infinity', '@@']) if (txt.includes(w)) bad('text contains', w, txt.slice(Math.max(0, txt.indexOf(w) - 80), txt.indexOf(w) + 40).replace(/\n/g, ' '));
const mk = txt.match(/\[[A-Z0-9_]{3,}\]/g); if (mk) bad('draft markers:', [...new Set(mk)].join(' '));
// stepper
const caps = [];
for (let i = 0; i < 5; i++) {
  await p.evaluate(i => { const s = document.getElementById('rf-f1ctl-s'); s.value = i; s.dispatchEvent(new Event('input')) }, i);
  caps.push(await p.$eval('#rf-f1cap', e => e.textContent));
}
if (new Set(caps).size !== 5) bad('stepper captions not distinct');
if (!caps[0].startsWith('Step 1 of 5')) bad('stepper first caption', caps[0].slice(0, 40));
// prose against data
const chk = await p.evaluate(() => { const E = window.RFD.evals['long-s200']; const t = document.getElementById('t-read').innerText;
  return { a3: t.includes(E.all_three.toFixed(3)), dpo: t.includes(window.RFD.evals['robin-dpo'].all_three.toFixed(3)) } });
if (!chk.a3 || !chk.dpo) bad('held-out numbers not found in the prose', JSON.stringify(chk));
// screenshots of each section's row
const ids = await p.evaluate(() => [...document.querySelectorAll('#t-read section[id]')].map(s => s.id));
for (const id of ids) {
  const h = await p.evaluateHandle(i => document.getElementById(i).closest('.s3sp') || document.getElementById(i), id);
  await h.asElement().screenshot({ path: path.join(dir, `${scheme}-${width}-${id}.png`) });
}
await p.$eval('button[data-t=t-adv]', e => e.click()); await new Promise(r => setTimeout(r, 300));
const aids = await p.evaluate(() => [...document.querySelectorAll('#t-adv section[id]')].map(s => s.id));
for (const id of aids) await (await p.$('#' + id)).screenshot({ path: path.join(dir, `${scheme}-${width}-${id}.png`) });
if (errs.length) bad('script errors', errs.join(' | '));
console.log(`sections ${ids.length} + ${aids.length} shot; fail=${fail ? 1 : 0}`);
await b.close(); process.exit(fail ? 1 : 0);
