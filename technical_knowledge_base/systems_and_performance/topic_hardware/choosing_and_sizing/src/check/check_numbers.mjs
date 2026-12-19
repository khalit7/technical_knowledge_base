// Lesson 13: the page's sizing formulas (23_js_cs.js) against sizing.py's out/expected.json, and the Reading tab's prose numbers.
// usage: node src/check/check_numbers.mjs   (after bash src/build.sh)
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { createRequire } from 'module';
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, '..'), page = path.join(src, '..', 'index.html');
const require = createRequire(path.join(src, '..', '..', '..', '..', '..', 'html_utils', 'package.json'));
const puppeteer = require('puppeteer');
const E = JSON.parse(fs.readFileSync(path.join(src, 'out', 'expected.json'), 'utf8'));
let fails = 0, n = 0; const ok = (c, m) => { n++; if (!c) { fails++; console.log('FAIL', m) } };
const near = (a, b, tol = 1e-3) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] }); const p = await b.newPage();
const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto('file://' + page); await new Promise(r => setTimeout(r, 600));
const js = await p.evaluate(E => {
  const g = {}; Object.keys(E.goodput).forEach(k => { const r = window.CS_MODEL.goodput(+k); g[k] = { good: r.good, T: r.T, mu: r.mu } });
  const s = {}; Object.keys(E.presets).forEach(k => { s[k] = window.CS_SIZE(Object.assign({ fail: true }, E.presets[k])) });
  const c = {}; Object.keys(E.spre).forEach(k => { const q = E.spre[k]; c[k] = window.CS_SERVE({ bw: q.bw, w: q.w, kv: q.kv, batch: q.batch, mbu: q.mbu, load: q.load, price: q.price }) });
  return { g, s, c, text: document.getElementById('t-read').innerText };
}, E);
for (const k in E.goodput) { ok(near(js.g[k].good, E.goodput[k].good), 'goodput ' + k); ok(near(js.g[k].T, E.goodput[k].T_min), 'interval ' + k); ok(near(js.g[k].mu, E.goodput[k].mtbf_min), 'mtbf ' + k) }
for (const k in E.sized) { ok(near(js.s[k].gpuh, E.sized[k].gpuh), 'GPU-hours ' + k); ok(near(js.s[k].cost, E.sized[k].cost), 'cost ' + k); ok(near(js.s[k].days, E.sized[k].days), 'days ' + k) }
for (const k in E.served_c) { ok(near(js.c[k].tps, E.served_c[k].tps), 'tokens/s ' + k); ok(js.c[k].gpus === E.served_c[k].gpus, 'GPUs ' + k); ok(near(js.c[k].usdm, E.served_c[k].usd_per_m), '$/M ' + k) }
// prose numbers, each computed here from expected.json, must appear in the Reading tab's text
const f = (v, d) => (+v).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
const W = Object.fromEntries(E.work.map(w => [w.id, w])), N = E.norm;
const want = [
  f(W.dec1.t_mem_ms, 2) + ' ms', ' 288 times', f(W.dec64.ai, 0), f(W.dec512.ai, 0) + ' against ' + E.ridges.h100, f(W.pre.ai, 0).replace(/,?\d{3}$/, m => m), '3,290', '11 times',
  f(N.peel[0].ratio, 0) + ' times', f(N.peel[1].ratio, 2) + ' times', f(N.peel[3].ratio, 2) + ' times', f(N.peel[4].ratio, 2) + ' times', f(N.per_w_chip, 2), f(N.per_w_sys, 2), f(N.per_usd_hgx_b200, 2) + ' times', f(N.bw_ratio, 2) + ' times',
  '44.8 against 48.1', 'about 27%', f(E.served.guest_b64.gpus, 0) + ' RTX 5090s', f(E.served.guest_b1.gpus, 0), '$' + f(E.served_c.l8h100.usd_per_m, 2), f(E.served_c.l8h100b.tps, 0), '$' + f(E.served_c.l8h100b.usd_per_m, 2),
  '292.6', '215.6', f(E.prices[0].tbs_per_usd, 2) + ' TB/s per $/h', E.chips405.h100 + ' H100s', E.chips405.b300 + ' B300s', '72.55%', f(E.rate, 2) + ' failures per 1,000',
  f(100 * E.goodput['185'].good, 1) + '% kept at 185', f(100 * E.goodput['2048'].good, 2) + '% kept', f(100 * E.mbu64_ds, 1) + '% of the datasheet', f(100 * E.mbu64, 1) + '% of the measured 1,684',
  f(E.bench.kernels_b64, 0) + ' small kernels', f(E.bench.kernels, 0) + ' kernels at 4.66', E.chips405_b300max + ' at Blackwell Ultra',
  f(E.sized.llama405.gpuh / 1e6, 1) + ' million GPU-hours of training', f(E.sized.llama405.gpuh / E.sized.llama405.good / 1e6, 1) + ' million billed', f(E.l405_meta90.gpuh_billed / 1e6, 1) + ' million GPU-hours, ',
  f(E.l405_meta90.days, 1) + ' days on 16,384', '$' + f(E.l405_meta90.cost / 1e6, 1) + 'M at $4.59', f(E.sized.llama405.days, 1) + ' days and $' + f(E.sized.llama405.cost / 1e6, 1) + 'M',
  f(E.sized.ft_h100.days * 24, 1) + ' hours on 8 H100s', f(E.sized.ft_b200.days * 24, 1) + ' hours on 8 B200s', '$' + f(E.sized.ft_h100.cost, 0) + ' against $' + f(E.sized.ft_b200.cost, 0), f(8030261248 * 16 / 1e9, 1) + ' GB',
];
for (const w of want) ok(js.text.includes(w), 'prose has "' + w + '"');
ok(Math.abs(E.served_c.guest64m.tps - 22670) < 1, 'the measured-MBU preset reproduces the measured 22,670 tokens/s'); ok(E.served_c.guest64m.gpus === E.served.guest_b64.gpus, 'the measured-MBU preset gives the measured GPU count');
ok(E.l405_meta90.gpuh_billed < E.l405_meta90.card_gpuh && E.l405_meta90.gpuh_model > E.l405_meta90.card_gpuh, 'at 90% the 405B bills less than the card, at the model more');
ok(!/\bNaN\b|\bundefined\b|\bInfinity\b(?! Fabric| Cache)/.test(js.text), 'no NaN, undefined or Infinity in the Reading tab');
ok(errs.length === 0, 'page errors: ' + errs.join(' | '));
await b.close();
console.log('lesson 13 numbers: checked', n, 'failures', fails); process.exit(fails ? 1 : 0);
