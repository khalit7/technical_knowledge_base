// Every control in every tab at 390 px dark and 920 px light: no errors, NaN, undefined or sideways scroll.
// Screenshots go to ../../.shots/ui-<width>-<tab>.png. Run from the repo root: node <this file>
import { createRequire } from 'module';
const require = createRequire(new URL('../../../../../../html_utils/package.json', import.meta.url));
const puppeteer = require('puppeteer');
const url = new URL('../../index.html', import.meta.url).href;
const shots = new URL('../../.shots/', import.meta.url).pathname;
const fs = require('fs'); fs.mkdirSync(shots, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell' });
let problems = 0;
for (const [w, scheme] of [[390, 'dark'], [920, 'light']]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) errs.push(m.text()) });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }]);
  await p.setViewport({ width: w, height: 900 });
  await p.goto(url); await new Promise(r => setTimeout(r, 500));
  for (const t of ['t-read', 't-adv', 't-compile', 't-tc', 't-more']) {
    await p.evaluate(t => document.querySelector(`#tabs button[data-t="${t}"]`).click(), t); await new Promise(r => setTimeout(r, 250));
    const n = await p.evaluate(async t => {
      const tab = document.getElementById(t); let clicks = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
      for (const d of tab.querySelectorAll('details')) d.open = true;
      for (const s of tab.querySelectorAll('select')) { for (let i = 0; i < s.options.length; i++) { s.selectedIndex = i; s.dispatchEvent(new Event('change', { bubbles: true })); clicks++; await sleep(5) } s.selectedIndex = 0; s.dispatchEvent(new Event('change', { bubbles: true })) }
      for (const c of tab.querySelectorAll('input[type=checkbox]')) { c.click(); await sleep(5); c.click(); clicks += 2 }
      for (const btn of tab.querySelectorAll('button')) { if (btn.disabled || btn.offsetParent === null) continue; if (/Play|Pause/.test(btn.textContent)) continue; btn.click(); clicks++; await sleep(3) }
      for (const r of tab.querySelectorAll('input[type=range]')) { r.value = r.max; r.dispatchEvent(new Event('input', { bubbles: true })); r.value = Math.floor(r.max / 2); r.dispatchEvent(new Event('input', { bubbles: true })); clicks += 2 }
      if (t === 't-tc') { const ps = [...document.querySelectorAll('#tc-prog button')].map(b => b.dataset.m);
        for (const pm of ps) { document.querySelector(`#tc-prog button[data-m="${pm}"]`).click(); clicks++;
          const ss = [...document.querySelectorAll('#tc-stage button:not([disabled])')].map(b => b.dataset.m);
          for (const sm of ss) { document.querySelector(`#tc-stage button[data-m="${sm}"]`).click(); clicks++; await sleep(3) } } }
      if (t === 't-adv') { const f = document.getElementById('run-fat'); f.value = 'custom'; f.dispatchEvent(new Event('change', { bubbles: true }));
        for (const c of [...document.querySelectorAll('#run-chips button')].map(b => b.dataset.c)) { document.querySelector(`#run-chips button[data-c="${c}"]`).click(); clicks++; await sleep(2) } }
      for (const d of tab.querySelectorAll('details')) d.open = true;
      for (const x of tab.querySelectorAll('[role=button],.cs-anat span,tr[data-i]')) { if (!x.isConnected || (x.offsetParent === null && !(x instanceof SVGElement))) continue; x.dispatchEvent(new MouseEvent('click', { bubbles: true })); clicks++; if (clicks > 900) break }
      return clicks }, t);
    await new Promise(r => setTimeout(r, 200));
    const st = await p.evaluate(t => { const tab = document.getElementById(t); const txt = tab.innerText; return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, nan: (txt.match(/\bNaN\b/g) || []).length, und: (txt.match(/\bundefined\b/g) || []).length } }, t);
    await p.screenshot({ path: `${shots}ui-${w}-${t}.png`, fullPage: false });
    const bad = st.sw > st.cw || st.nan || st.und;
    if (bad) problems++;
    console.log(`${w} ${scheme} ${t}: ${n} controls exercised; scroll ${st.sw}/${st.cw}; NaN ${st.nan}; undefined ${st.und}${bad ? '  <-- PROBLEM' : ''}`);
  }
  const box = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent);
  if (errs.length || box) { problems++; console.log('errors', errs, box) }
  await p.close();
}
// motion (2026-11-06 rule, replacing the old never-autoplay check): under reduced motion no stepper moves by itself; with normal motion
// the explained step animations play once in view while the two reader-driven tools (the driver's search, the scoreboard replay) never do.
// The 3D stages have their own checks in check_stages.mjs.
for (const reduce of [true, false]) { const p = await b.newPage(); await p.setViewport({ width: 920, height: 900 });
  if (reduce) await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
  await p.goto(url); await new Promise(r => setTimeout(r, 400));
  await p.evaluate(() => document.querySelector('#tabs button[data-t="t-adv"]').click()); await new Promise(r => setTimeout(r, 300));  // the page reopens on the last tab used
  await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true));
  const ids = await p.$$eval('#t-adv .an-ctl[id]', es => es.map(e => e.id));
  const tools = ['run-ctl', 'sx-ctl'], played = [];
  for (const id of ids) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 1300));
    if (await p.$eval(`#${id}-p`, e => e.getAttribute('aria-label') === 'Pause').catch(() => false)) played.push(id); }
  const bad = reduce ? played : ids.filter(id => tools.includes(id) ? played.includes(id) : !played.includes(id));
  console.log(`motion check (${reduce ? 'reduced motion' : 'normal motion'}): ${ids.length} steppers, ${played.length} played${bad.length ? '; wrong: ' + bad : ''}`); if (bad.length) problems++;
  await p.close(); }
await b.close();
console.log(problems ? `PROBLEMS: ${problems}` : 'ui: all clear');
process.exit(problems ? 1 : 0);
