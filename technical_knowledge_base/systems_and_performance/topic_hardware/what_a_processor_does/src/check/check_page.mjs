// Page checks for lesson 1, What a processor does (2026-12-18).
// The two steppers (the adder, the pipeline with its two modes) play by themselves once in view and stop at their last step, with one
// step-list item per step; a step-list click and the Next button move them; the pipeline's mode switch swaps the step list. Every figure
// draws; no JS error, NaN, undefined or sideways scroll in any tab at 1400 px light and 390 px dark; splits are two columns at 1400 px.
// The numbers in the prose and tables that come from the runs equal out/lesson_numbers.json (a list of exact strings below).
// Screenshots of each section go to the shots dir (keep it outside the repo).
// usage (from the repo root): node technical_knowledge_base/systems_and_performance/topic_hardware/what_a_processor_does/src/check/check_page.mjs <shots dir>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html');
const shots = process.argv[2];
if (!shots) { console.error('usage: check_page.mjs <shots dir outside the repo>'); process.exit(2); }
fs.mkdirSync(shots, { recursive: true });
const N = JSON.parse(fs.readFileSync(path.resolve(here, '../out/lesson_numbers.json'), 'utf8'));
const nums = N.n || N;
const fails = []; const fail = m => { fails.push(m); console.log('FAIL', m); };
const fmt0 = v => Math.round(v).toLocaleString('en-US');
// strings that must appear in the page text, each built from the lesson numbers
const must = [
  `${nums.cpu_chain_g} billion a second`, `${nums.gpu_thread_g} billion a second`, `${fmt0(nums.mm_cpu)} GFLOP/s`,
  `${nums.mm_gpu_fp32.toFixed(1)} TFLOP/s`, `${nums.gpu_clocks_per_step} ticks`, `${fmt0(nums.cpu8_per_clock)}`,
  `${fmt0(nums.gpu_whole_per_clock)}`, `${fmt0(nums.cpu8_peak_clk)} GFLOP/s`, `${fmt0(nums.cpu8_gflops)} GFLOP/s`,
  `${nums.cpu8_frac}%`, `${nums.gpu_whole_peak_clk} TFLOP/s`, `${nums.gpu_whole_tflops}`, `${nums.gpu_peak_datasheet} TFLOP/s`,
  `${fmt0(nums.cpu16_base)} GFLOP/s`, `${fmt0(nums.cpu16_boost)} GFLOP/s`, `${nums.cpu_vec_10}`, `${nums.cpu_vec_1}`,
  `${nums.gpu_sm.toFixed(1)}`, `${nums.gpu_warp8}`, `${fmt0(nums.mm_cpu_bf16)}`, `${nums.mm_gpu_bf16}`, `${fmt0(nums.mm_cpu_peak_clk)}`,
  `${fmt0(nums.cpu8_mhz)} MHz`, `${fmt0(nums.gpu_whole_mhz)} MHz`, `${fmt0(nums.cpu_chain_mhz)} MHz`, `${fmt0(nums.gpu_chain_mhz)} MHz`,
];
const STEPPERS = [
  { card: 'wp-addcard', ctl: 'wp-f1c', list: 'wp-f1s', n: 6 },
  { card: 'wp-pipecard', ctl: 'wp-f4c', list: 'wp-f4s1', n: 5, seg: 'wp-f4m', modes: [['4', 'wp-f4s4'], ['1', 'wp-f4s1']] },
];
const FIGS = ['wp-f0', 'wp-f1', 'wp-f2', 'wp-f3', 'wp-f4', 'wp-f4b', 'wp-f5', 'wp-f6', 'wp-f7', 'wp-ladder'];
const SECTIONS = ['wp-top', 'wp-tr', 'wp-clk', 'wp-flop', 'wp-pipe', 'wp-simd', 'wp-peak', 'wp-cvg', 'wp-sum'];

for (const [w, scheme] of [[1400, 'light'], [390, 'dark']]) {
  // a fresh browser per size: a second page in the same headless browser can report itself hidden, which pauses the steppers
  const browser = await puppeteer.launch({ headless: true, args: ['--no-sandbox'] });
  const p = await browser.newPage();
  await p.setViewport({ width: w, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|ERR_FAILED/.test(m.text())) errs.push(m.text()); }); // the AI buddy's knowledge-base index cannot load from file://
  await p.goto(file, { waitUntil: 'load' }); await new Promise(r => setTimeout(r, 600));
  const tag = `${w}-${scheme}`;
  // figures drawn, no NaN or undefined, no sideways scroll
  const st = await p.evaluate(figs => ({
    empty: figs.filter(id => { const e = document.getElementById(id); return !e || e.innerHTML.length < 50; }),
    bad: /NaN|undefined/.test(document.getElementById('t-read').innerText),
    jsErr: !document.getElementById('jsErr').hidden ? document.getElementById('jsErr').textContent : '',
    over: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    text: document.getElementById('t-read').textContent.replace(/\s+/g, ' '),
    cols: [...document.querySelectorAll('#t-read .s3sp')].map(s => getComputedStyle(s).display),
  }), FIGS);
  if (st.empty.length) fail(`${tag}: empty figures ${st.empty}`);
  if (st.bad) fail(`${tag}: NaN or undefined in the Reading tab`);
  if (st.jsErr) fail(`${tag}: jsErr ${st.jsErr}`);
  if (st.over > 1) fail(`${tag}: sideways scroll ${st.over}px`);
  if (w === 1400 && st.cols.some(d => d !== 'grid')) fail(`${tag}: a split is not two columns`);
  if (w === 1400) for (const s of must) if (!st.text.includes(s)) fail(`number not in the page text: "${s}"`);
  // svg text inside its svg (no label leaves the figure)
  const outside = await p.evaluate(figs => {
    const out = [];
    for (const id of figs) { const el = document.getElementById(id); if (!el) continue;
      for (const sv of el.querySelectorAll('svg')) { const b = sv.getBoundingClientRect();
        for (const t of sv.querySelectorAll('text')) { const r = t.getBoundingClientRect(); if (!r.width) continue;
          if (r.left < b.left - 2 || r.right > b.right + 2 || r.top < b.top - 2 || r.bottom > b.bottom + 2) out.push(id + ': ' + t.textContent); } } }
    return out; }, FIGS);
  outside.forEach(o => fail(`${tag}: text outside its figure ${o}`));
  // steppers: autoplay in view, end at the last step, list and controls
  for (const s of STEPPERS) {
    await p.evaluate(id => document.getElementById(id).scrollIntoView({ block: 'center' }), s.card);
    const val = () => p.evaluate(id => +document.getElementById(id + '-s').value, s.ctl);
    let moved = false;
    for (let i = 0; i < 30; i++) { await new Promise(r => setTimeout(r, 1000)); const v = await val(); if (v > 0) moved = true; if (v === s.n - 1) break; }
    const v = await val(); if (!moved || v !== s.n - 1) fail(`${tag}: ${s.card} did not autoplay to its last step (at ${v})`);
    const items = await p.evaluate(id => document.getElementById(id).children.length, s.list);
    if (items !== s.n) fail(`${tag}: ${s.list} has ${items} items for ${s.n} steps`);
    await p.evaluate(id => document.getElementById(id).children[1].click(), s.list);
    if (await val() !== 1) fail(`${tag}: ${s.list} click did not move to step 2`);
    await p.click('#' + s.ctl + '-f'); if (await val() !== 2) fail(`${tag}: ${s.ctl} Next did not step`);
    await new Promise(r => setTimeout(r, 4500)); if (await val() !== 2) fail(`${tag}: ${s.card} moved after the reader took a control`);
    if (s.seg) for (const [m, list] of s.modes) {
      await p.evaluate((seg, m) => document.querySelector('#' + seg + ' button[data-m="' + m + '"]').click(), s.seg, m);
      const vis = await p.evaluate(l => !document.getElementById(l).hidden, list);
      if (!vis) fail(`${tag}: mode ${m} did not show ${list}`);
      await p.evaluate(id => document.getElementById(id).scrollIntoView({ block: 'center' }), s.card);
      await new Promise(r => setTimeout(r, 400));
      await p.click('#' + s.ctl + '-f'); await p.click('#' + s.ctl + '-f');
      const cap = await p.evaluate(() => document.getElementById('wp-f4cap').textContent);
      if (!cap) fail(`${tag}: no caption in mode ${m}`);
    }
  }
  // screenshots of each section
  for (const id of SECTIONS) {
    await p.evaluate(id => { const e = document.getElementById(id); const sp = e.closest('.s3sp') || e; sp.scrollIntoView({ block: 'start' }); }, id);
    await new Promise(r => setTimeout(r, 300));
    const el = await p.evaluateHandle(id => document.getElementById(id).closest('.s3sp') || document.getElementById(id), id);
    await el.screenshot({ path: path.join(shots, `read-${id}-${tag}.png`) });
  }
  // other tabs: no error, no sideways scroll
  for (const t of ['t-adv', 't-more']) {
    await p.click(`#tabs button[data-t="${t}"]`); await new Promise(r => setTimeout(r, 300));
    const o = await p.evaluate(t => ({ over: document.documentElement.scrollWidth - document.documentElement.clientWidth, bad: /NaN|undefined/.test(document.getElementById(t).innerText) }), t);
    if (o.over > 1) fail(`${tag}: ${t} sideways scroll ${o.over}px`);
    if (o.bad) fail(`${tag}: NaN or undefined in ${t}`);
    await p.screenshot({ path: path.join(shots, `${t}-${tag}.png`), fullPage: true });
  }
  errs.forEach(e => fail(`${tag}: console ${e}`));
  await browser.close();
}
console.log(fails.length ? `${fails.length} problems` : 'check_page: 0 problems');
process.exit(fails.length ? 1 : 0);
