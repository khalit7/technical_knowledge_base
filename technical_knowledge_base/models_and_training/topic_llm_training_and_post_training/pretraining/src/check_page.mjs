// Lesson 7's own check (run from the repository root after the build: node <page>/src/check_page.mjs).
// In 1400 px light and 390 px dark: no script error, the error box hidden, every figure container drawn (an <svg> or
// filled HTML), no NaN / undefined / Infinity in any tab's text, no sideways scroll; the recipe stepper's three modes
// and the Table 11 predict and benchmark buttons answer; the Advanced widgets (objectives, T5 bars, toy cells) draw.
import puppeteer from '../../../../../html_utils/node_modules/puppeteer/lib/esm/puppeteer/puppeteer.js';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const page = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../index.html');
const FIGS = ['pt-f0', 'pt-f1a', 'pt-f1b', 'pt-f2', 'rn-plot', 'pt-f4a', 'pt-f4b', 'as-bars', 'pt-f5a', 'pt-f5b', 'pt-f6', 'pt-f7', 'pt-pipe'];
const ADV = ['ob-row', 't5-bars', 'ty-grid', 'ty-plot'];
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] });
let bad = 0;
const fail = m => { bad++; console.log('FAIL', m); };
for (const [w, sch] of [[1400, 'light'], [390, 'dark']]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|Fetch API/.test(m.text())) errs.push(m.text()); });
  await p.setViewport({ width: w, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: sch }]);
  await p.goto('file://' + page); await new Promise(r => setTimeout(r, 800));
  for (const id of FIGS) {
    const ok = await p.evaluate(id => { const e = document.getElementById(id); return !!e && (e.querySelector('svg') || e.textContent.trim().length > 20); }, id);
    if (!ok) fail(`${w}: figure ${id} empty`);
  }
  for (const m of ['olmo2', 'smol', 'gpt3']) {
    await p.evaluate(m => document.querySelector(`#rn-mode button[data-m="${m}"]`).click(), m);
    const vis = await p.evaluate(m => !document.getElementById('sx-rn-' + m).hidden, m);
    if (!vis) fail(`${w}: recipe mode ${m} does not show its step list`);
  }
  await p.evaluate(() => document.querySelector('#as-q button[data-a="none"]').click());
  if (await p.evaluate(() => document.getElementById('as-rev').hidden)) fail(`${w}: Table 11 predict does not reveal`);
  const modes = await p.$$eval('#as-mode button', bs => bs.length);
  if (modes < 4) fail(`${w}: Table 11 has ${modes} benchmark buttons`);
  const scan = async tab => {
    await p.evaluate(t => document.querySelector(`button[data-t="${t}"]`).click(), tab); await new Promise(r => setTimeout(r, 600));
    const t = await p.evaluate(t => document.getElementById(t).innerText, tab);
    const m = t.match(/.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/); if (m) fail(`${w} ${tab}: "${m[0]}"`);
    const sx = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    if (sx > 2) fail(`${w} ${tab}: sideways scroll ${sx}px`);
  };
  for (const t of ['t-read', 't-adv', 't-speed', 't-more']) await scan(t);
  await p.evaluate(() => document.querySelector('button[data-t="t-adv"]').click()); await new Promise(r => setTimeout(r, 600));
  for (const id of ADV) {
    const ok = await p.evaluate(id => { const e = document.getElementById(id); return !!e && (e.querySelector('svg') || e.textContent.trim().length > 5); }, id);
    if (!ok) fail(`${w}: Advanced ${id} empty`);
  }
  if (await p.evaluate(() => !document.getElementById('jsErr').hidden)) fail(`${w}: error box shown`);
  if (errs.length) fail(`${w}: errors ${errs.join(' | ').slice(0, 300)}`);
  console.log(`${w} ${sch}: done`);
  await p.close();
}
await b.close();
console.log(bad ? `${bad} problems` : 'check_page: 0 problems');
process.exit(bad ? 1 : 0);
