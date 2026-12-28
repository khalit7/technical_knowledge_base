// Exercise every control of the page in both themes and three widths, and check what checkpage.sh does not:
// SVG text at least 11 px on screen, no NaN/undefined/Infinity in visible text, no errors, no sideways scroll, overlapping SVG labels;
// splits two columns at 1400 and stacked below 1100, the animation in the right column beside its step list;
// Fig. 1 (RD.anim) still before it is in view, playing once half in view, pausing off screen, stopping on a reader control,
// not moving under reduced motion, one list item per step; every closed block opened; Fig. 3's heads, Fig. 4's slider;
// the Run tab: every size, a full run checked against the page's own breadth-first search, noise and blend settings, the cell inspector;
// prose and step-list numbers against the trace and inputs/recompute.json.
// usage (from the repo root, with CHROME_PATH set): node technical_knowledge_base/whats_new/papers/looped_weight_space_programming/src/check_page.mjs <shots dir>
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
const TR = JSON.parse(fs.readFileSync(path.join(here, 'inputs/trace_small.json')));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined, args: ['--no-sandbox'] });
const problems = []; let actions = 0;
const wait = ms => new Promise(r => setTimeout(r, ms));
const ANIMS = [['lwWave', 'sx-wave', 7]];
for (const [scheme, width, rm] of [['light', 1400, false], ['light', 920, false], ['dark', 390, false], ['light', 1400, true]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  // the AI buddy's own fetch of kb_index.json is blocked under file:// (CORS, then net::ERR_FAILED); this page fetches nothing itself
  p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|net::ERR_FAILED/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(500);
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
        // text running past the svg's own right edge (clipped labels)
        ts.forEach(t => { const r = t.getBoundingClientRect(); if (r.right > sb.right + 1.5 || r.left < sb.left - 1.5) over.push('label outside its svg: ' + t.textContent.slice(0, 24)) });
      });
      const vis = [...document.querySelectorAll('.tab:not([hidden])')].map(x => x.innerText).join(' ');
      const bad = vis.match(/.{0,30}\b(NaN|undefined|Infinity|null|PENDING)\b.{0,30}/g) || [];
      const box = document.getElementById('jsErr');
      return { small: [...new Set(small)].slice(0, 6), over: [...new Set(over)].slice(0, 6), bad, side: document.documentElement.scrollWidth > innerWidth, eb: box && !box.hidden ? box.textContent : '' };
    });
    const tag = `${tag0} ${where}`;
    if (r.small.length) problems.push(`${tag}: text under 11px: ${r.small.join(' | ')}`);
    if (r.over.length) problems.push(`${tag}: overlapping or clipped labels: ${r.over.join(' | ')}`);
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
  await audit('read at load');
  for (const [id, list, n] of ANIMS) {
    const ok = await p.evaluate((id, list) => { const c = document.getElementById(id), sp = c.closest('.s3sp'); return !!sp && !!c.closest('.s3R') && !!sp.querySelector('.s3L #' + list) }, id, list);
    if (!ok) problems.push(`${tag0}: ${id} is not in the right column of the split that holds ${list}`);
    await p.evaluate(() => window.scrollTo(0, 0)); await wait(200);
    const items = await p.$eval('#' + list, e => e.children.length);
    if (items !== n) problems.push(`${tag0}: ${id} has ${n} steps but ${items} list items`);
    await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const t = await playTxt(id);
    if (rm && /Pause/.test(t)) problems.push(`${tag0}: ${id} plays under reduced motion`);
    if (!rm && !/Pause/.test(t)) problems.push(`${tag0}: ${id} did not start when half in view (button "${t}")`);
    if (!rm) {
      await wait(5200); if (await step(id) < 1) problems.push(`${tag0}: ${id} did not advance`); await shot(id, id + '-auto');
      await p.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); const s0 = await step(id); await wait(5500);
      if (await step(id) !== s0) problems.push(`${tag0}: ${id} kept stepping off screen`);
      await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(600);
    } else { await wait(5000); if (await step(id) !== 0) problems.push(`${tag0}: ${id} advanced under reduced motion`) }
    await clk('#' + id + 'Ctl-f'); const s1 = await step(id); await wait(5200);
    if (await step(id) !== s1) problems.push(`${tag0}: ${id} kept moving after a reader control`);
    for (let i = 0; i < n; i++) { await p.$eval('#' + list, (e, i) => e.children[i].click(), i); actions++; await wait(rm ? 80 : 700); await audit(`${id} step ${i + 1}`); if (width !== 920 && !rm) await shot(id, `${id}-s${i + 1}`) }
    const cur = await p.$eval('#' + list, e => [...e.children].findIndex(li => li.classList.contains('on')));
    if (cur !== n - 1) problems.push(`${tag0}: ${id} list marks item ${cur + 1} at the last step`);
    await clk('#' + id + 'Ctl-b'); await clk('#' + id + 'Ctl-p'); await wait(200); await clk('#' + id + 'Ctl-p');
    await p.$eval('#' + id + 'Ctl-v', e => { e.value = '2'; e.dispatchEvent(new Event('change')) }); actions++;
    await p.$eval('#' + id + 'Ctl-s', e => { e.value = '1'; e.dispatchEvent(new Event('input')) }); actions++;
    await audit(id + ' controls');
  }
  // Fig. 3 heads, Fig. 4 slider
  for (const h of [0, 1, 2, 3]) { await clk(`#lwLookH button[data-m="${h}"]`); await audit('Fig. 3 head ' + h) }
  const cap3 = await p.$eval('#lwLookCap', e => e.innerText); if (!/exactly 1/.test(cap3)) problems.push(`${tag0}: Fig. 3 target weight not exactly 1: ${cap3}`);
  if (!rm) await shot('lwLook', 'lwLook');
  for (const e of ['-0.8', '-0.45', '0', '0.45', '0.8']) { await p.$eval('#lwSnapE', (el, v) => { el.value = v; el.dispatchEvent(new Event('input')) }, e); actions++; await audit('Fig. 4 error ' + e) }
  const cap4 = await p.$eval('#lwSnapCap', e => e.innerText); if (!/pushes/.test(cap4)) problems.push(`${tag0}: Fig. 4 at 0.8 should leave the band: ${cap4}`);
  await p.$eval('#lwSnapE', el => { el.value = '0'; el.dispatchEvent(new Event('input')) });
  for (const id of ['lwHs', 'lwSnap', 'lwMaze', 'lwLad', 'lwGen', 'lwText', 'lwBench', 'lwAttr']) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(150); await audit(id); if (!rm) await shot(id, id) }
  await p.$$eval('#t-read details', ds => ds.forEach(d => d.open = true)); actions++;
  await audit('read, every block open');
  if (!rm) await shot('hero', 'card');
  if (width === 920) {
    const txt = await p.$eval('#t-read', e => e.innerText);
    // Fig. 1's step list quotes the trace's visited counts
    const l1 = await p.$eval('#sx-wave', e => e.innerText);
    const vis = t => TR.states[t].filter(f => f.slice(0, 3).some(x => x)).length;
    for (const t of [1, 4, 7]) if (!l1.includes(vis(t) + ' cells visited')) problems.push('Fig. 1 list lacks the visited count of loop ' + t + ': ' + vis(t));
    const c1 = await p.$eval('#lwWave', e => e.innerText); if (!c1.includes('D = 7') || TR.D !== 7) problems.push('Fig. 1 card and trace disagree on D');
    // Fig. 2's caption is computed from the live state: the distance it quotes is the trace's D
    const c2 = await p.$eval('#lwHsCap', e => e.innerText); if (!c2.includes('distance to G is ' + TR.D)) problems.push('Fig. 2 caption distance');
    // prose numbers against recompute.json
    const need = { ap_found: '12.9%', cost_min: '$1.19', cost_max: '$37.06', cost_out_share: '21%', ratio_928: '1,900', blend_gap: '1,000 times' };
    for (const [k, s] of Object.entries(need)) { const c = RC.checks.find(x => x.id === k); if (!c || !txt.includes(s)) problems.push('prose lacks ' + k + ' ' + s) }
    const m = RC.checks.find(x => x.id === 'ours_mazehard'); if (!m || !txt.includes(m.ours.toLocaleString('en-GB') + ' of 1,000 marked a shortest path')) problems.push('prose lacks the Maze-Hard reproduction');
    // Fig. 5 and Fig. 9 values come from Table 1 (via window.LW_FIG5, LW_FIG9)
    const F5 = await p.evaluate(() => window.LW_FIG5); for (const r of F5) if (r.v == null || isNaN(r.v)) problems.push('Fig. 5 row without a value: ' + r.n);
    const F9 = await p.evaluate(() => window.LW_FIG9); if (F9.length !== 14 || F9.some(d => d.w !== 100)) problems.push('Fig. 9 columns ' + F9.length);
  }
  // the Run tab
  await clk('#tabs button[data-t="t-run"]'); await wait(300); await audit('run open');
  for (const sd of ['10', '20', '30', '45', '64']) {
    await p.$eval('#lwRunSide', (e, v) => { e.value = v; e.dispatchEvent(new Event('change')) }, sd); actions++; await wait(100);
    await p.evaluate(() => LW_RUNAPI.runAll()); await wait(100);
    const r = await p.evaluate(() => window.LW_RUN);
    if (!r.ok || !r.fixed || r.off !== 0) problems.push(`${tag0}: run side ${sd}: ok ${r.ok} fixed ${r.fixed} offset ${r.off}`);
    await audit('run side ' + sd);
  }
  if (width === 1400 && !rm) await shot('lwRun', 'run-64');
  await p.$eval('#lwRunSide', e => { e.value = '30'; e.dispatchEvent(new Event('change')) }); actions++;
  await clk('#lwRunNew'); await clk('#lwRunStep'); await clk('#lwRunStep');
  const r2 = await p.evaluate(() => window.LW_RUN); if (r2.loop !== 2) problems.push(`${tag0}: +1 loop twice gave loop ${r2.loop}`);
  await clk('#lwRunPlay'); await wait(700); await clk('#lwRunPlay'); await clk('#lwRunReset');
  await p.$eval('#lwRunSpd', e => { e.value = '20'; e.dispatchEvent(new Event('change')) }); actions++;
  await p.evaluate(() => LW_RUNAPI.select(31)); actions++; await audit('run cell inspector');
  const cellTxt = await p.$eval('#lwRunCell', e => e.innerText); if (!/row 1, column 1/.test(cellTxt)) problems.push(`${tag0}: cell inspector text: ${cellTxt.slice(0, 60)}`);
  // noise below the margin keeps every flag exact; the blend runs on small mazes only
  await p.$eval('#lwRunNoise', e => { e.value = '0.01'; e.dispatchEvent(new Event('change')) }); actions++;
  await p.evaluate(() => LW_RUNAPI.runAll()); const rn = await p.evaluate(() => window.LW_RUN);
  if (!rn.ok) problems.push(`${tag0}: noise 0.01 broke the 30 x 30 maze`); await audit('run noise 0.01');
  await p.$eval('#lwRunNoise', e => { e.value = '0.1'; e.dispatchEvent(new Event('change')) }); actions++;
  await p.evaluate(() => LW_RUNAPI.runAll()); const rn2 = await p.evaluate(() => window.LW_RUN);
  if (rn2.ok && rn2.off === 0) problems.push(`${tag0}: noise 0.1 left every flag exact (unexpected)`); await audit('run noise 0.1');
  if (!rm && width === 1400) await shot('lwRun', 'run-noise');
  await p.$eval('#lwRunNoise', e => { e.value = '0'; e.dispatchEvent(new Event('change')) });
  await p.$eval('#lwRunBlend', e => { e.value = '1e-2'; e.dispatchEvent(new Event('change')) }); actions++;
  const msg = await p.$eval('#lwRunMsg', e => e.innerText); if (!/too slow beyond 20/.test(msg)) problems.push(`${tag0}: blend on 30 x 30 not refused: ${msg.slice(0, 60)}`);
  await p.$eval('#lwRunSide', e => { e.value = '10'; e.dispatchEvent(new Event('change')) }); actions++;
  for (const lam of ['1e-5', '1e-2']) { await p.$eval('#lwRunBlend', (e, v) => { e.value = v; e.dispatchEvent(new Event('change')) }, lam); actions++;
    await p.evaluate(() => LW_RUNAPI.runAll()); const rb = await p.evaluate(() => window.LW_RUN);
    if (lam === '1e-5' && !rb.ok) problems.push(`${tag0}: blend 1e-5 broke a 10 x 10 maze`); await audit('run blend ' + lam) }
  await p.$eval('#lwRunBlend', e => { e.value = '0'; e.dispatchEvent(new Event('change')) });
  await p.$$eval('#t-run details', ds => ds.forEach(d => d.open = true)); await audit('run, details open');
  // the tables tab: every table, sorted once
  await clk('#tabs button[data-t="t-tables"]'); await wait(200); await audit('tables open');
  const nt = await p.$$eval('#lwTsel option', o => o.length);
  for (let i = 0; i < nt; i++) { await p.$eval('#lwTsel', (e, i) => { e.selectedIndex = i; e.dispatchEvent(new Event('change')) }, i); actions++;
    const th = await p.$$('#lwTtab th.sortable'); if (th.length > 1) { await p.$eval('#lwTtab th.sortable:nth-of-type(2)', e => e.click()); actions++ } await audit('table ' + i) }
  const rcs = await p.$eval('#lwRcSum', e => e.innerText); if (!rcs.includes(RC.agree + ' of ' + RC.n)) problems.push('tables summary ' + rcs);
  if (!rm) await shot('t-tables', 'tables');
  await clk('#tabs button[data-t="t-more"]'); await wait(200); await audit('more open');
  await clk('#tabs button[data-t="t-read"]'); await wait(200);
  if (errs.length) problems.push(`${tag0}: ${errs.join(' | ')}`);
  await p.close();
}
await b.close();
console.log('check_page:', actions, 'actions;', problems.length ? problems.length + ' problems:\n' + problems.join('\n') : '0 problems');
process.exit(problems.length ? 1 : 0);
