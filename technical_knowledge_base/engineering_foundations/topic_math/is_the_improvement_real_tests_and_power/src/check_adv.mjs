// The Advanced tab (A1 to A3) and the Power lab against expected.json (recompute.py): numbers in the text, every control, no NaN, no error; cards go to the shots dir.
// Usage (repo root): node <page>/src/check_adv.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const E = JSON.parse(fs.readFileSync(path.join(here, 'expected.json'))), file = path.resolve(here, '../index.html'), html = fs.readFileSync(file, 'utf8'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
let fails = 0, checks = 0; const ok = (c, m) => { checks++; if (!c) { fails++; console.log('FAIL', m) } }, f = (v, d) => (+v).toFixed(d), wait = ms => new Promise(r => setTimeout(r, ms));
const adv = html.slice(html.indexOf('id="rd-s7"'), html.indexOf('id="t-lab"')), text = adv.replace(/<annotation[^>]*>[\s\S]*?<\/annotation>/g, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ') + [...adv.matchAll(/<annotation encoding="application\/x-tex">([\s\S]*?)<\/annotation>/g)].map(m => m[1]).join(' ');
for (const s of [f(E.coin_one, 3), f(E.coin_two, 3), f(E.mcn1_chi, 2), f(E.mcn1_p, 2), f(E.mcn2_p, 3), f(E.mcn2_cc, 2), f(E.mcn2_cc_p, 3), f(E.mcn2_exact, 3), f(E.chi_crit, 2), f(E.paired_se, 4), f(E.paired_hw, 3), f(E.unpaired_hw196, 3), f(E.z80, 4), f(E.n_power, 1), f(100 * E.power_n30_d05, 1), f(100 * E.power_n32_d05, 1), f(100 * E.power_n10_d05, 1),
  f(E.perm_mean, 4), f(E.perm_p, 4), f(E.perm_t, 3), f(E.perm_t_p, 3), f(E.fwer20, 2), f(E.bonf20, 4), f(E.ab_zsum2, 3), Math.ceil(E.ab_n_per_arm_raw).toLocaleString('en'), Math.ceil(E.ab_n_per_arm_half_raw).toLocaleString('en'), f(100 * E.peek['10'], 1), f(100 * E.peek['100'], 1), f(100 * E.bf_post_h0, 1), `${E.mc_raw}, ${E.mc_bonf} and ${E.mc_bh} discoveries`]) ok(text.includes(s), 'text number ' + s);
const b = await puppeteer.launch({ headless: 'shell' });
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(), errs = [], tag = scheme + '-' + width; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto('file://' + file); await p.click('#tabs button[data-t="t-adv"]'); await wait(400);
  const txt = s => p.$eval(s, e => e.textContent), click = s => p.$eval(s, e => e.click()), shot = async (s, n) => { if (shots) await (await p.$(s)).screenshot({ path: `${shots}/${n}-${tag}.png` }) };
  for (const [n, want] of [[4], [10, E.power_n10_d05], [30, E.power_n30_d05], [32, E.power_n32_d05], [100, E.power_n100_d05]]) { await p.$eval('#rd-pow-n', (e, n) => { e.value = n; e.dispatchEvent(new Event('input', { bubbles: true })) }, n); const t = await txt('#rd-pow-cnt'); ok(!/NaN|undefined/.test(t) && (want == null || t.includes(f(100 * want, 1) + '%')), 'power at ' + n + ': ' + t) }
  ok((await txt('#rd-perm-svg')).includes(E.perm_count + ' of 256'), 'sign flips'); ok((await txt('#rd-peek-tab')).includes(f(100 * E.peek['10'], 1) + '%'), 'peeking table');
  for (const id of ['rd-null', 'rd-pow', 'rd-perm', 'rd-bh']) { ok(await p.$eval(`#${id}-svg`, e => !!e.querySelector('svg')), id); await shot(`#${id}-card`, id) } await shot('#rd-mcn-card', 'rd-mcn');
  await click('#tabs button[data-t="t-lab"]');
  for (const d of ['normal', 'tiny', 'exponential', 'lognormal', 't3', 'pareto25']) { await click(`#lab-dist button[data-m="${d}"]`); for (const n of [5, 10, 20, 30, 50, 100, 200]) { await click(`#lab-n button[data-m="${n}"]`); ok(!/NaN|undefined/.test(await txt('#lab-card')), `lab ${d} ${n}`) } }
  await click('#lab-dist button[data-m="lognormal"]'); await click('#lab-n button[data-m="5"]'); const t = await txt('#lab-tab'); ok(t.includes(f(100 * E.grid_lognormal_5_t, 1) + '%') && t.includes(f(100 * E.grid_lognormal_5_bca, 1) + '%'), 'lab lognormal 5');
  for (const m of ['z', 'pct', 'z', 'pct']) await click(`#lab-meth input[value="${m}"]`); await shot('#lab-card', 'lab'); ok(!errs.length, tag + ' ' + errs.join(' | ')); await p.close();
}
await b.close(); console.log('checks', checks, 'fails', fails); process.exit(fails ? 1 : 0);
