// Exercise every control of the page in both themes and three widths, and check what checkpage.sh does not:
// SVG text at least 11 px on screen, no NaN/undefined/Infinity in visible text, no errors, no sideways scroll, overlapping SVG labels;
// splits two columns at 1400 and stacked below 1100; Fig. 1 (RD.anim) still before it is in view, playing once half in view,
// pausing off screen, stopping on a reader control, not moving under reduced motion, one list item per step; every closed block opened;
// Fig. 2 (the toy) in every mode, its staircase t+1 and MoL gap; prose numbers against inputs/recompute.json.
// usage (from the repo root, with CHROME_PATH set): node technical_knowledge_base/whats_new/papers/mixture_of_loops_transformer/src/check_page.mjs <shots dir>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const R = createRequire(path.resolve(here, '../../../../../html_utils/package.json'));
const puppeteer = R('puppeteer');
const shots = process.argv[2]; if (!shots) { console.error('usage: node check_page.mjs <shots dir>'); process.exit(2) }
fs.mkdirSync(shots, { recursive: true });
const file = 'file://' + path.resolve(here, '../index.html') + '#t-read';
const RC = JSON.parse(fs.readFileSync(path.join(here, 'inputs/recompute.json')));
const C = {}; RC.checks.forEach(c => C[c.id] = c);
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined, args: ['--no-sandbox'] });
const problems = [], cors = []; let actions = 0;
const wait = ms => new Promise(r => setTimeout(r, ms));
const ANIMS = [['mlVis', 'sx-vis', 4]];
for (const [scheme, width, rm] of [['light', 1400, false], ['light', 920, false], ['dark', 390, false], ['light', 1400, true]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() !== 'error') return; if (/kb_index\.json|net::ERR_FAILED/.test(m.text())) cors.push(m.text().slice(0, 60)); else errs.push(m.text()) });
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const tag0 = `${scheme} ${width}${rm ? ' reduced-motion' : ''}`;
  const audit = async where => {
    const r = await p.evaluate(() => {
      const small = [], over = [];
      document.querySelectorAll('.tab:not([hidden]) svg').forEach(svg => {
        const ts = [...svg.querySelectorAll('text')].filter(t => t.getBoundingClientRect().width > 0 && t.getAttribute('opacity') !== '0');
        ts.forEach(t => { const m = svg.getScreenCTM(); const fs = parseFloat(getComputedStyle(t).fontSize) * (m ? m.a : 1); if (fs < 10.95) small.push(t.textContent.slice(0, 30) + ' ' + fs.toFixed(1)) });
        for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
          const a = ts[i].getBoundingClientRect(), c = ts[j].getBoundingClientRect();
          const ox = Math.min(a.right, c.right) - Math.max(a.left, c.left), oy = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
          if (ox > 3 && oy > 4) over.push(ts[i].textContent.slice(0, 20) + ' / ' + ts[j].textContent.slice(0, 20));
        }
        const sb = svg.getBoundingClientRect(), host = svg.parentElement.getBoundingClientRect();
        if (sb.right > host.right + 1) over.push('svg wider than its box: ' + (svg.getAttribute('aria-label') || '').slice(0, 30));
      });
      const vis = [...document.querySelectorAll('.tab:not([hidden])')].map(x => x.innerText).join(' ');
      const bad = vis.match(/.{0,30}\b(NaN|undefined|Infinity|null)\b.{0,30}/g) || [];
      const box = document.getElementById('jsErr');
      return { small: [...new Set(small)].slice(0, 6), over: [...new Set(over)].slice(0, 6), bad, side: document.documentElement.scrollWidth > innerWidth, eb: box && !box.hidden ? box.textContent : '' };
    });
    const tag = `${tag0} ${where}`;
    if (r.small.length) problems.push(`${tag}: text under 11px: ${r.small.join(' | ')}`);
    if (r.over.length) problems.push(`${tag}: overlapping labels: ${r.over.join(' | ')}`);
    if (r.bad.length) problems.push(`${tag}: ${r.bad.join(' | ')}`);
    if (r.side) problems.push(`${tag}: sideways scroll`);
    if (r.eb) problems.push(`${tag}: error box: ${r.eb}`);
  };
  const clk = async sel => { await p.$eval(sel, e => e.click()); actions++; await wait(80) };
  const shot = async (id, name) => { const el = await p.$('#' + id); if (el) await el.screenshot({ path: path.join(shots, `${name}-${scheme}-${width}${rm ? '-rm' : ''}.png`) }) };
  const step = id => p.$eval('#' + id + 'Ctl-s', e => +e.value);
  const playTxt = id => p.$eval('#' + id + 'Ctl-p', e => e.textContent);
  const lay = await p.evaluate(() => [...document.querySelectorAll('#t-read .s3sp')].map(s => getComputedStyle(s).display));
  if (width === 1400 && lay.some(d => d !== 'grid')) problems.push(`${tag0}: ${lay.filter(d => d !== 'grid').length} splits not two columns`);
  if (width < 1100 && lay.some(d => d === 'grid')) problems.push(`${tag0}: a split is two columns below 1100`);
  for (const [id, list, n] of ANIMS) {
    const ok = await p.evaluate((id, list) => { const c = document.getElementById(id), sp = c.closest('.s3sp'); return !!sp && !!c.closest('.s3R') && !!sp.querySelector('.s3L #' + list) }, id, list);
    if (!ok) problems.push(`${tag0}: ${id} is not in the right column of the split that holds ${list}`);
    const items = await p.$eval('#' + list, e => e.children.length);
    if (items !== n) problems.push(`${tag0}: ${id} has ${n} steps but ${items} list items`);
    // the hero is in view at load at 1400 and 920; scroll away first so the off-screen rule is tested from a known state
    await p.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); await wait(300);
    const s0 = await step(id); await wait(5200);
    if (await step(id) !== s0) problems.push(`${tag0}: ${id} stepped while off screen`);
    await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const t = await playTxt(id);
    if (rm && /Pause/.test(t)) problems.push(`${tag0}: ${id} plays under reduced motion`);
    if (!rm && !/Pause/.test(t) && (await step(id)) < n - 1) problems.push(`${tag0}: ${id} did not play when half in view (button "${t}")`);
    if (!rm) { await wait(5400); if (await step(id) < 1) problems.push(`${tag0}: ${id} did not advance`); await shot(id, id + '-auto') }
    else { await wait(5000); if (await step(id) !== s0) problems.push(`${tag0}: ${id} advanced under reduced motion`) }
    await clk('#' + id + 'Ctl-b'); const s1 = await step(id); await wait(5400);
    if (await step(id) !== s1) problems.push(`${tag0}: ${id} kept moving after a reader control`);
    for (let i = 0; i < n; i++) { await p.$eval('#' + list, (e, i) => e.children[i].click(), i); actions++; await wait(rm ? 80 : 500); await audit(`${id} step ${i + 1}`); if (!rm) await shot(id, `${id}-s${i + 1}`) }
    const cur = await p.$eval('#' + list, e => [...e.children].findIndex(li => li.classList.contains('on')));
    if (cur !== n - 1) problems.push(`${tag0}: ${id} list marks item ${cur + 1} at the last step`);
    await clk('#' + id + 'Ctl-f'); await clk('#' + id + 'Ctl-p'); await wait(200); await clk('#' + id + 'Ctl-p');
    await p.$eval('#' + id + 'Ctl-v', e => { e.value = '2'; e.dispatchEvent(new Event('change')) }); actions++;
    await p.$eval('#' + id + 'Ctl-s', e => { e.value = '1'; e.dispatchEvent(new Event('input')) }); actions++;
    await audit(id + ' controls');
  }
  // Fig. 2: every mode and scale, a new seed; the loop KV staircase is t+1 at every setting
  for (const m of ['kv', 'res']) for (const s of ['0.5', '1', '2']) {
    await clk(`#mlToyM button[data-m="${m}"]`); await clk(`#mlToyS button[data-m="${s}"]`); await wait(60);
    const L = await p.evaluate(() => window.ML_TOY_LAST);
    if (m === 'kv' && (!L.settled.every((v, t) => v === t + 1) || L.molGap > 1e-12)) problems.push(`${tag0}: toy kv scale ${s}: staircase ${L.settled} gap ${L.molGap}`);
    if (m === 'res' && L.zeros > 0) problems.push(`${tag0}: toy res scale ${s}: ${L.zeros} zeros`);
    await audit(`toy ${m} ${s}`); if (!rm && width !== 920) await shot('mlToy', `mlToy-${m}-${s}`);
  }
  await clk('#mlToyM button[data-m="kv"]'); await clk('#mlToySeed'); { const L = await p.evaluate(() => window.ML_TOY_LAST); if (!L.settled.every((v, t) => v === t + 1)) problems.push(`${tag0}: toy new seed staircase ${L.settled}`) }
  await clk('#mlToyM button[data-m="kv"]'); await clk('#mlToyS button[data-m="1"]');
  for (const m of ['0', '1']) { await clk(`#mlLatP button[data-m="${m}"]`); await audit('Fig. 3 ' + m); if (!rm) await shot('mlLat', 'mlLat-' + m) }
  for (const m of ['acc', 'tok']) { await clk(`#mlScM button[data-m="${m}"]`); await audit('Fig. 5 ' + m); if (!rm) await shot('mlSc', 'mlSc-' + m) }
  for (const id of ['mlAbl', 'hero']) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(150); await audit(id); if (!rm) await shot(id, id) }
  await p.$$eval('details', ds => ds.forEach(d => d.open = true)); actions++;
  await audit('read, every block open');
  if (width === 920) {
    const txt = await p.$eval('#t-read', e => e.innerText);
    const need = [['copa_share_700', v => v + '%'], ['gain_700_wo_copa', v => v.toFixed(2)], ['gain_3b_wo_copa', v => v.toFixed(2)], ['compute_to_match', v => v.toFixed(2) + '×'],
      ['flop_equal_tokens', v => v + 'B'], ['best_decodable', v => v.toFixed(3)], ['loop_gain_vs_best', v => v.toFixed(3)], ['qwen_gain_ct1', v => v.toFixed(3)], ['mol_seq_4096', v => v.toFixed(1)]];
    for (const [k, f] of need) if (!txt.includes(f(C[k].ours))) problems.push('prose lacks ' + k + ' ' + f(C[k].ours));
    for (const k of ['t2_d1_2', 't2_d2_3', 't2_d2_5', 'ppl_gain_3b']) if (!txt.includes(C[k].ours.toFixed(k === 'ppl_gain_3b' ? 2 : 3))) problems.push('prose lacks ' + k);
    for (const k of ['t6_red_h1_MoLT-KV', 't6_red_h2_U-MoLT']) if (!txt.includes(C[k].ours.toFixed(1) + '%')) problems.push('prose lacks ' + k);
    for (const v of [...C.reproj_vs_self.ours, ...C.reproj_vs_shared.ours, ...C.kv_sparse_gain.ours]) if (!txt.includes(v.toFixed(3))) problems.push('prose lacks ablation range ' + v);
    if (!txt.includes(RC.agree + ' printed values')) problems.push('prose lacks the recompute count ' + RC.agree);
  }
  await clk('#tabs button[data-t="t-tables"]'); await wait(200); await audit('tables open');
  const nt = await p.$$eval('#mlTsel option', o => o.length);
  for (let i = 0; i < nt; i++) for (const d of [false, true]) {
    await p.$eval('#mlTdelta', (e, d) => { e.checked = d; e.dispatchEvent(new Event('change')) }, d);
    await p.$eval('#mlTsel', (e, i) => { e.selectedIndex = i; e.dispatchEvent(new Event('change')) }, i); actions += 2; await audit('table ' + i + (d ? ' delta' : ''));
  }
  if (!rm) await shot('t-tables', 'tables');
  await clk('#tabs button[data-t="t-more"]'); await wait(200); await audit('more open');
  await clk('#tabs button[data-t="t-read"]'); await wait(200);
  if (errs.length) problems.push(`${tag0}: ${errs.join(' | ')}`);
  await p.close();
}
await b.close();
console.log('check_page:', actions, 'actions;', problems.length ? problems.length + ' problems:\n' + problems.join('\n') : '0 problems', '; ignored kb_index.json CORS console lines:', cors.length);
process.exit(problems.length ? 1 : 0);
