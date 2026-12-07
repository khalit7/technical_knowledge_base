// Exercise every control of the page in both themes and three widths, and check what checkpage.sh does not:
// SVG text at least 11 px on screen, no NaN/undefined/Infinity in visible text, no errors, no sideways scroll, overlapping labels;
// splits two columns at 1400 and stacked below 1100; every RD.anim figure still before it is in view, playing once half in view,
// pausing off screen, stopping on a reader control, not moving under reduced motion, one list item per step; every closed block opened;
// every mode of every figure drawn; the tables tab's tables and difference view; prose numbers against inputs/recompute.json.
// usage (from the repo root, with CHROME_PATH set): node technical_knowledge_base/whats_new/papers/minimax_sparse_attention_2/src/check_page.mjs <shots dir>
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
const ANIMS = [['msTok', 'sx-tok-msa2', 5], ['msScore', 'sx-score', 4], ['msPool', 'sx-pool', 4], ['msLook', 'sx-look-naive', 4]];
const MODES = [['msTokM', 'msTok', ['msa2', 'msa']], ['msLookM', 'msLook', ['naive', 'look']], ['msPreM', 'msPre', ['raw', 'comp']], ['msKerM', 'msKer', ['pub', 'tok']], ['msRoofP', 'msRoof', ['msa', 'mqa', 'shared', 'msa2']]];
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
        const ts = [...svg.querySelectorAll('text')].filter(t => t.getBoundingClientRect().width > 0 && t.getAttribute('opacity') !== '0' && +(t.getAttribute('opacity') || 1) > 0.3);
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
      const bad = vis.match(/.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/g) || [];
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
  const clk = async sel => { await p.$eval(sel, e => e.click()); actions++; await wait(90) };
  const shot = async (id, name) => { const el = await p.$('#' + id); if (el) await el.screenshot({ path: path.join(shots, `${name}-${scheme}-${width}${rm ? '-rm' : ''}.png`) }) };
  const step = id => p.$eval('#' + id + 'Ctl-s', e => +e.value);
  const playTxt = id => p.$eval('#' + id + 'Ctl-p', e => e.textContent);
  const lay = await p.evaluate(() => [...document.querySelectorAll('#t-read .s3sp')].map(s => getComputedStyle(s).display));
  if (width === 1400 && lay.some(d => d !== 'grid')) problems.push(`${tag0}: ${lay.filter(d => d !== 'grid').length} of ${lay.length} splits not two columns`);
  if (width < 1100 && lay.some(d => d === 'grid')) problems.push(`${tag0}: a split is two columns below 1100`);
  for (const [id, list, n] of ANIMS) {
    const ok = await p.evaluate((id, list) => { const c = document.getElementById(id), sp = c.closest('.s3sp'); return !!sp && !!c.closest('.s3R') && !!sp.querySelector('.s3L #' + list) }, id, list);
    if (!ok) problems.push(`${tag0}: ${id} is not in the right column of the split that holds ${list}`);
    const items = await p.$eval('#' + list, e => e.children.length);
    if (items !== n) problems.push(`${tag0}: ${id} has ${n} steps but ${items} list items`);
    await p.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); await wait(300);
    const s0 = await step(id); await wait(5200);
    if (await step(id) !== s0) problems.push(`${tag0}: ${id} stepped while off screen`);
    await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const t = await playTxt(id);
    if (rm && /Pause/.test(t)) problems.push(`${tag0}: ${id} plays under reduced motion`);
    if (!rm && !/Pause/.test(t) && (await step(id)) < n - 1) problems.push(`${tag0}: ${id} did not play when half in view (button "${t}")`);
    if (!rm) { await wait(5000); if (await step(id) < 1) problems.push(`${tag0}: ${id} did not advance`) }
    else { await wait(4800); if (await step(id) !== s0) problems.push(`${tag0}: ${id} advanced under reduced motion`) }
    await clk('#' + id + 'Ctl-b'); const s1 = await step(id); await wait(5200);
    if (await step(id) !== s1) problems.push(`${tag0}: ${id} kept moving after a reader control`);
    for (let i = 0; i < n; i++) { await p.$eval('#' + list, (e, i) => e.children[i].click(), i); actions++; await wait(rm ? 70 : 420); await audit(`${id} step ${i + 1}`); if (!rm) await shot(id, `${id}-s${i + 1}`) }
    const cur = await p.$eval('#' + list, e => [...e.children].findIndex(li => li.classList.contains('on')));
    if (cur !== n - 1) problems.push(`${tag0}: ${id} list marks item ${cur + 1} at the last step`);
    await clk('#' + id + 'Ctl-f'); await clk('#' + id + 'Ctl-p'); await wait(200); await clk('#' + id + 'Ctl-p');
    await p.$eval('#' + id + 'Ctl-v', e => { e.value = '2'; e.dispatchEvent(new Event('change')) }); actions++;
    await p.$eval('#' + id + 'Ctl-s', e => { e.value = '1'; e.dispatchEvent(new Event('input')) }); actions++;
    await audit(id + ' controls');
  }
  // every mode of every figure, and the second step list of the two-mode figures
  for (const [bar, card, ms] of MODES) {
    for (const m of ms) {
      await clk(`#${bar} button[data-m="${m}"]`); await wait(250);
      if (bar === 'msTokM' || bar === 'msLookM') {
        const key = bar === 'msTokM' ? 'sx-tok-' : 'sx-look-';
        const shown = await p.$eval('#' + key + m, e => !e.hidden);
        const other = await p.$eval('#' + key + ms.find(x => x !== m), e => e.hidden);
        if (!shown || !other) problems.push(`${tag0}: ${bar} ${m} did not swap the step list`);
        const items = await p.$eval('#' + key + m, e => e.children.length);
        const n = bar === 'msTokM' ? 5 : 4;
        if (items !== n) problems.push(`${tag0}: ${key}${m} has ${items} items, expected ${n}`);
        for (let i = 0; i < n; i++) { await p.$eval('#' + key + m, (e, i) => e.children[i].click(), i); actions++; await wait(rm ? 60 : 320); await audit(`${card} ${m} step ${i + 1}`); if (!rm && width !== 920) await shot(card, `${card}-${m}-s${i + 1}`) }
      } else { await audit(`${card} ${m}`); if (!rm && width !== 920) await shot(card, `${card}-${m}`) }
    }
  }
  // Fig. 2's own controls
  for (const [g, d, sh, rf] of [[0, '64', false, false], [7, '512', true, true], [3, '256', true, false]]) {
    await p.$eval('#msRoofG', (e, g) => { e.value = String(g); e.dispatchEvent(new Event('input')) }, g); actions++;
    await p.$eval('#msRoofD', (e, d) => { e.value = d; e.dispatchEvent(new Event('change')) }, d); actions++;
    await p.$eval('#msRoofS', (e, v) => { e.checked = v; e.dispatchEvent(new Event('change')) }, sh); actions++;
    await p.$eval('#msRoofR', (e, v) => { e.checked = v; e.dispatchEvent(new Event('change')) }, rf); actions++;
    await wait(120); await audit(`msRoof G=${2 ** g} d=${d}`);
  }
  await clk('#msRoofP button[data-m="msa2"]');
  const roof = await p.$eval('#msRoofOut', e => e.innerText.replace(/\s+/g, ' '));
  for (const v of [String(C.ai_msa2.ours), String(C.ai_msa2_fp8.ours), String(C.fexp_msa2.ours), '256 numbers']) if (!roof.includes(v)) problems.push(`${tag0}: Fig. 2 at the MSA2 preset lacks ${v} (shows ${roof})`);
  if (!rm && width !== 920) await shot('msRoof', 'msRoof-msa2');
  // back to the default mode of every two-mode figure before reading the prose
  for (const [bar, , ms] of MODES) { await clk(`#${bar} button[data-m="${ms[0]}"]`) }
  if (await p.$eval('#sx-tok-msa2', e => e.hidden)) problems.push(`${tag0}: the default step list did not come back`);
  await p.$$eval('details', ds => ds.forEach(d => d.open = true)); actions++;
  await audit('read, every block open');
  if (width === 920) {
    const txt = await p.$eval('#t-read', e => e.innerText);
    const need = [['main_ratio', v => String(v)], ['model_ratio', v => v.toFixed(2)], ['fwd_ratio', v => v.toFixed(1)], ['time_pre', v => v.toFixed(2)], ['time_dec', v => v.toFixed(2)],
      ['time_bwd', v => v.toFixed(2)], ['ai_ratio', v => String(v)], ['fexp_ratio', v => v.toFixed(2)], ['ai_msa2_fp8', v => String(v)], ['atomic_frac', v => v.toFixed(3)],
      ['t6_comp_idx', v => v.toFixed(1)], ['t6_comp_share', v => v.toFixed(1)], ['t6_slope', v => v.toFixed(3)], ['t6_maxres', v => v.toFixed(2)], ['t11_recovered', v => v.toFixed(1)],
      ['t12_rec_mk', v => v.toFixed(1)], ['t12_rec_macro', v => v.toFixed(1)], ['m4_main_bytes', v => v.toFixed(1)], ['m4_main_1m', v => v.toFixed(1)]];
    for (const [k, f] of need) if (!txt.includes(f(C[k].ours))) problems.push('prose lacks ' + k + ' ' + f(C[k].ours));
    if (!txt.includes(String(C.ruler_swing.ours[0]))) problems.push('prose lacks the RULER swing ' + C.ruler_swing.ours[0]);
    for (const v of ['1,152', '65,536', '4 KiB', '138.0 ms', '2,048']) if (!txt.includes(v)) problems.push('prose lacks ' + v);
    if (!txt.includes('234.9M') || !txt.includes('67.1M')) problems.push('prose lacks the per-token FLOPs');
  }
  await clk('#tabs button[data-t="t-tables"]'); await wait(200); await audit('tables open');
  const nt = await p.$$eval('#msTsel option', o => o.length);
  if (nt !== RC.checks && nt < 10) problems.push(`${tag0}: only ${nt} tables in the tables tab`);
  for (let i = 0; i < nt; i++) for (const d of [false, true]) {
    await p.$eval('#msTdelta', (e, d) => { e.checked = d; e.dispatchEvent(new Event('change')) }, d);
    await p.$eval('#msTsel', (e, i) => { e.selectedIndex = i; e.dispatchEvent(new Event('change')) }, i); actions += 2; await audit('table ' + i + (d ? ' delta' : ''));
  }
  await p.$eval('#msRcAll', e => { e.checked = false; e.dispatchEvent(new Event('change')) }); actions++;
  const shown = await p.$eval('#msRcB', e => e.children.length);
  if (shown !== RC.agree + RC.explained + RC.differs) problems.push(`${tag0}: the recompute table shows ${shown} non-derived rows, expected ${RC.agree + RC.explained + RC.differs}`);
  await p.$eval('#msRcAll', e => { e.checked = true; e.dispatchEvent(new Event('change')) }); actions++;
  const allRows = await p.$eval('#msRcB', e => e.children.length);
  if (allRows !== RC.n) problems.push(`${tag0}: the recompute table shows ${allRows} rows, expected ${RC.n}`);
  if (!rm) await shot('t-tables', 'tables');
  await clk('#tabs button[data-t="t-more"]'); await wait(200); await audit('more open');
  await clk('#tabs button[data-t="t-read"]'); await wait(200);
  if (errs.length) problems.push(`${tag0}: ${errs.join(' | ')}`);
  await p.close();
}
await b.close();
console.log('check_page:', actions, 'actions;', problems.length ? problems.length + ' problems:\n' + problems.join('\n') : '0 problems', '; ignored kb_index.json CORS console lines:', cors.length);
process.exit(problems.length ? 1 : 0);
