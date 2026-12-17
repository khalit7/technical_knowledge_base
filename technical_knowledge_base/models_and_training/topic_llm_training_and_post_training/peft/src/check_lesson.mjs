// Lesson 9's own checks: every tab in light 1400 px and dark 390 px; no script errors, no NaN, undefined or unfilled [[key]]
// in the text; every Reading figure (#lo-f1 to #lo-f8, #lo-pipe) and every Advanced figure (#fam, #hero, #hm, #bd, #dr, #sl)
// drawn; the rank chips of figure 2 redraw it; no sideways scroll. Then a few numbers recomputed here independently of make_data.py:
// LoRA's count on robin (73,728 per unit of rank), the merge check's identical answers, and the guest's QLoRA base.
// usage (from the repo root): node technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/peft/src/check_lesson.mjs
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
const require = createRequire(path.resolve('html_utils/package.json'));
const puppeteer = require('puppeteer');
const here = path.dirname(new URL(import.meta.url).pathname);
const file = path.resolve(here, '../index.html');
const problems = [];
const b = await puppeteer.launch({ headless: 'shell', args: process.platform === 'linux' ? ['--no-sandbox'] : [] });
for (const [scheme, width] of [['light', 1400], ['dark', 390]]) {
  const p = await b.newPage();
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|Fetch API cannot load file/.test(m.text())) errs.push(m.text()); });
  await p.goto('file://' + file, { waitUntil: 'load' });
  await new Promise(r => setTimeout(r, 600));
  for (const tab of ['t-read', 't-adv', 't-count', 't-more']) {
    await p.evaluate(t => { const b = document.querySelector('#tabs [data-t="' + t + '"]'); if (b) b.click(); }, tab);
    await new Promise(r => setTimeout(r, 500));
    const r = await p.evaluate(t => {
      const el = document.getElementById(t); if (!el) return { missing: true };
      const txt = el.innerText;
      return { nan: /\bNaN\b|\bundefined\b/.test(txt), key: (txt.match(/\[\[\w+\]\]/g) || []).slice(0, 5), wide: document.documentElement.scrollWidth > innerWidth + 1 };
    }, tab);
    if (r.missing) problems.push(`${scheme} ${tab}: tab missing`);
    if (r.nan) problems.push(`${scheme} ${tab}: NaN or undefined in text`);
    if (r.key && r.key.length) problems.push(`${scheme} ${tab}: unfilled ${r.key.join(' ')}`);
    if (r.wide) problems.push(`${scheme} ${tab}: sideways scroll`);
    const figs = { 't-read': ['lo-f1', 'lo-f2', 'lo-f3a', 'lo-f3b', 'lo-f4', 'lo-f5', 'lo-f6', 'lo-f8', 'lo-pipe', 'slB'], 't-adv': ['fam', 'hero', 'hm', 'bdP', 'drP'] }[tab] || [];
    for (const id of figs) {
      const ok = await p.evaluate(id => { const e = document.getElementById(id); return !!e && (e.children.length > 0) && e.getBoundingClientRect().height > 20; }, id);
      if (!ok) problems.push(`${scheme} ${tab}: figure #${id} not drawn`);
    }
    if (tab === 't-read') {
      const before = await p.evaluate(() => document.getElementById('lo-f2').innerHTML.length);
      await p.evaluate(() => document.querySelector('#lo-f2r [data-r="1"]').click());
      const lab = await p.evaluate(() => document.getElementById('lo-f2').innerText);
      if (!/1,024 trained numbers/.test(lab)) problems.push(`${scheme}: rank chip 1 did not redraw figure 2 (${before})`);
      await p.evaluate(() => document.querySelector('#lo-f2r [data-r="16"]').click());
    }
  }
  if (errs.length) problems.push(`${scheme}: errors ${errs.slice(0, 3).join(' | ')}`);
  await p.close();
}
await b.close();
// independent recomputes
const J = f => JSON.parse(fs.readFileSync(path.join(here, 'out', f)));
const perRank = 8 * (4 * (512 + 512) + 2 * (512 + 2048));
if (perRank !== 73728) problems.push('per-rank count');
const r16 = J('r16_lr3e-3.json');
if (r16.trainable !== 16 * perRank + 3 * 512) problems.push(`r16 trainable ${r16.trainable} != ${16 * perRank + 1536}`);
const mc = J('mergecheck_r16_lr3e-3.json');
if (!(mc.max_logit_diff_fp32 < 1e-3 && mc.argmax_agree_fp32 === 1)) problems.push('merge check: fp32 forms differ');
const g = J('guest_mem.json').rows.find(r => r.mode === 'qlora' && r.batch === 1);
const nf4 = (494032768 - 151936 * 896) * 4.127 / 8 / 1e9 + 151936 * 896 * 2 / 1e9;
if (Math.abs(nf4 - g.weights_loaded_gb) > 0.02) problems.push(`QLoRA base ${g.weights_loaded_gb} GB against ${nf4.toFixed(3)} computed (norms aside)`);
const html = fs.readFileSync(file, 'utf8');
if (!html.includes(String(mc.answers_identical) + ' of the 800')) problems.push('merge check count not on the page');
console.log(problems.length ? 'PROBLEMS\n' + problems.join('\n') : 'check_lesson: all checks passed');
process.exit(problems.length ? 1 : 0);
