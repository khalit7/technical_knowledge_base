// Exercise every control of the page in both themes and three widths, and check what checkpage.sh does not:
// SVG text at least 11 px on screen, no NaN/undefined/Infinity in visible text, no errors, no sideways scroll, overlapping labels;
// splits two columns at 1400 and stacked below 1100; every RD.anim figure still before it is in view, playing once half in view,
// pausing off screen, stopping on a reader control, not moving under reduced motion, one list item per step; every closed block opened;
// every mode of every figure drawn; the tables tab's tables and difference view; prose numbers against inputs/recompute.json.
// usage (from the repo root, with CHROME_PATH set): node technical_knowledge_base/whats_new/papers/artrl_rewriting_tasks_agentic_rl/src/check_page.mjs <shots dir>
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
const ANIMS = [['arLoop', 'sx-loop', 8], ['arTask', 'sx-task', 4]];
const MODES = [['arResM', 'arRes', ['size', 'nine', 'held', 'passk']]];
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
        ts.forEach(t => { const r = t.getBoundingClientRect(); if (r.right > sb.right + 1 || r.left < sb.left - 1) over.push('text outside its svg: ' + t.textContent.slice(0, 24)) });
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
      { await audit(`${card} ${m}`); if (!rm && width !== 920) await shot(card, `${card}-${m}`) }
    }
  }
  if (!rm && width !== 920) await shot('arHero', 'arHero');
  // back to the default mode of every two-mode figure before reading the prose
  for (const [bar, , ms] of MODES) { await clk(`#${bar} button[data-m="${ms[0]}"]`) }
  await p.$$eval('details', ds => ds.forEach(d => d.open = true)); actions++;
  await audit('read, every block open');
  if (width === 920) {
    const txt = await p.$eval('#t-read', e => e.innerText);
    const need = [['margin', 0, v => v.toFixed(1)], ['margin', 1, v => v.toFixed(1)], ['margin', 2, v => v.toFixed(1)], ['gain_art', 0, v => v.toFixed(1)], ['gain_fix', 0, v => v.toFixed(1)], ['gain_ratio', 0, v => v.toFixed(2)],
      ['se_lo', 0, v => v.toFixed(1)], ['se_hi', 0, v => v.toFixed(1)], ['m_002', null, v => v.toFixed(3)], ['m_02_val', null, v => v.toFixed(3)], ['agent_share', null, v => v.toFixed(1)], ['author_gaps', 1, v => v.toFixed(1)]];
    for (const [k, i, f] of need) { const v = i == null ? C[k].ours : C[k].ours[i]; if (!txt.includes(f(v))) problems.push('prose lacks ' + k + ' ' + f(v)) }
    for (const v of ['22.2%', '40.2%', '31.0%', '46.1%', '39.6%', '56.0%', '50.8%', '57.2%', '74.0%', '75.8%', '1,235']) if (!txt.includes(v)) problems.push('prose lacks ' + v);
  }
  await clk('#tabs button[data-t="t-tables"]'); await wait(200); await audit('tables open');
  const nt = await p.$$eval('#lpTsel option', o => o.length);
  if (nt !== RC.checks && nt < 10) problems.push(`${tag0}: only ${nt} tables in the tables tab`);
  for (let i = 0; i < nt; i++) for (const d of [false, true]) {
    await p.$eval('#lpTdelta', (e, d) => { e.checked = d; e.dispatchEvent(new Event('change')) }, d);
    await p.$eval('#lpTsel', (e, i) => { e.selectedIndex = i; e.dispatchEvent(new Event('change')) }, i); actions += 2; await audit('table ' + i + (d ? ' delta' : ''));
  }
  await p.$eval('#lpRcAll', e => { e.checked = false; e.dispatchEvent(new Event('change')) }); actions++;
  const shown = await p.$eval('#lpRcB', e => e.children.length);
  if (shown !== RC.agree + RC.explained + RC.differs) problems.push(`${tag0}: the recompute table shows ${shown} non-derived rows, expected ${RC.agree + RC.explained + RC.differs}`);
  await p.$eval('#lpRcAll', e => { e.checked = true; e.dispatchEvent(new Event('change')) }); actions++;
  const allRows = await p.$eval('#lpRcB', e => e.children.length);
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
