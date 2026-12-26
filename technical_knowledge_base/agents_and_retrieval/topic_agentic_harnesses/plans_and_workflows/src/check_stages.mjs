// The 3D stages, step animations and replay widgets under the 2026-11-06 motion rules, at 1400 px light, 920 px light and 390 px dark:
// each stage and animation plays by itself once scrolled into view, steps to its last step and has one step-list item per step; each replay widget
// stays still in view (a widget the reader drives); nothing moves under reduced motion; every split is two columns at 1400 px; the Fig. 2 table
// equals the grid the scene draws; no errors, NaN, undefined, Infinity or sideways scroll in any tab.
// Stages: Reading stg-hero, stg-own, stg-dur. Animations: Reading #afread-who-card (RD.anim), Same agent #same-infCard (LABANIM, four frameworks).
// Widgets: #same-repCard, #orch-rp, #orch-df, #orch-mf. (The gateway replay #ops-gwf moved to lesson 18, gateways_and_routing.)
// Run from the repo root: node technical_knowledge_base/agents_and_retrieval/topic_agentic_frameworks/src/check_stages.mjs [shot folder outside the repo]
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import fs from 'node:fs';
const here = path.dirname(fileURLToPath(import.meta.url));
const R = createRequire(path.resolve(here, '../../../../../html_utils/package.json')); const puppeteer = R('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2];
if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
const problems = []; let actions = 0;
const TABS = ['t-read', 't-adv', 't-same', 't-orch', 't-ops', 't-more'];
const ANIM = [{ tab: 't-adv', card: 'afread-who-card', ctl: 'afread-who-ctl', list: 'sx-who', modes: [null] },
  { tab: 't-same', card: 'same-infCard', ctl: 'same-infCtl', list: 'sx-inf', modes: ['a2', 'a3', 'a4', 'a5'], sel: '#same-infSel' }];
// [tab, card, controls, the frame it opens on: 'last' (the whole run drawn) or 'first' (the Same agent replay, whose feed would print every call at once)]
const WIDGETS = [['t-same', 'same-repCard', 'same-repCtl', 'first'], ['t-orch', 'orch-rp', 'orch-rc', 'last'], ['t-orch', 'orch-df', 'orch-dc', 'last'], ['t-orch', 'orch-mf', 'orch-mc', 'last']];
const bad = async (p, label, sel) => { const t = await p.$eval(sel, e => e.innerText); if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(t)) problems.push(label + ' shows NaN/undefined') };
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/^Fetch API cannot load file:\/\/\S*\/kb_index\.json\. URL scheme "file" is not supported\.$/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto(file);
  for (const tab of TABS) {
    await p.$eval(`button[data-t=${tab}]`, e => e.click()); await wait(300);
    if (width === 1400) { const n = await p.$$eval(`#${tab} .s3sp`, xs => xs.filter(x => { const l = x.querySelector('.s3L'), r = x.querySelector('.s3R'); return !(l && r && r.getBoundingClientRect().left > l.getBoundingClientRect().right - 2) }).length);
      if (n) problems.push(`${width}: ${tab} has ${n} split sections that are not two columns`) }
    for (const id of await p.$$eval(`#${tab} .stg`, xs => xs.map(x => x.id))) {
      await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(2200);
      const fr = await p.$eval('#' + id, e => +e.dataset.frames || 0); if (!fr) problems.push(`${scheme} ${width}: ${id} did not play when scrolled into view`);
      const lis = await p.$eval('#' + id, h => { const l = h.closest('.s3sp').querySelector('ol.sx'); return l ? l.children.length : 0 });
      const n = +(await p.$eval(`#${id}-r`, e => e.max)) + 1; if (lis !== n) problems.push(`${scheme} ${width}: ${id} has ${n} steps and ${lis} list items`);
      for (let k = 0; k < n; k++) { await p.$eval(`#${id}-f`, e => e.click()); actions++ } await wait(1600);
      const shown = await p.$eval(`#${id} .stg-st`, e => e.textContent); if (shown !== `step ${n} of ${n}`) problems.push(`${scheme} ${width}: ${id} ended on "${shown}"`);
      if (shots && width !== 920) { const el = await p.$('#' + id); await el.screenshot({ path: path.join(shots, `${id}-last-${scheme}-${width}.png`) }) }
      const mid = Math.floor(n / 2); await p.evaluate((id, k) => document.getElementById(id).closest('.s3sp').querySelector('ol.sx').children[k].click(), id, mid); actions++; await wait(1700);
      await bad(p, `${scheme} ${width} ${id}`, `#${tab}`);
      if (shots && width !== 920) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(300); const el = await p.$('#' + id); await el.screenshot({ path: path.join(shots, `${id}-mid-${scheme}-${width}.png`) }) }
    }
    for (const a of ANIM.filter(o => o.tab === tab)) {
      for (const m of a.modes) {
        if (m) { await p.$eval(a.sel, (e, v) => { e.value = v; e.dispatchEvent(new Event('change')) }, m); actions++ }
        await p.$eval('#' + a.card, e => e.scrollIntoView({ block: 'center' })); await wait(900);
        const pl = await p.$eval(`#${a.ctl}-p`, e => e.textContent);
        if (!/Pause/.test(pl)) problems.push(`${scheme} ${width}: ${a.card} ${m || ''} did not play when scrolled into view`);
        const n = +(await p.$eval(`#${a.ctl}-s`, e => e.max)) + 1, lis = await p.$eval('#' + a.list, e => e.children.length);
        if (lis !== n) problems.push(`${scheme} ${width}: ${a.card} has ${n} steps and ${lis} list items`);
        for (let k = 0; k < n; k++) { await p.$eval(`#${a.ctl}-f`, e => e.click()); actions++ } await wait(300);
        if (+(await p.$eval(`#${a.ctl}-s`, e => e.value)) !== n - 1) problems.push(`${scheme} ${width}: ${a.card} did not reach its last step`);
        const onI = await p.$eval('#' + a.list, e => [...e.children].findIndex(li => li.classList.contains('on'))); if (onI !== n - 1) problems.push(`${scheme} ${width}: ${a.card} list marks ${onI}`);
        await p.evaluate((l, k) => document.getElementById(l).children[k].click(), a.list, Math.floor(n / 2)); await wait(700);
        if (await p.$eval(`#${a.ctl}-p`, e => /Pause/.test(e.textContent))) problems.push(`${scheme} ${width}: ${a.card} kept playing after a reader click`);
        await bad(p, `${scheme} ${width} ${a.card}`, `#${tab}`);
        if (shots && width !== 920 && (!m || m === 'a5')) { const el = await p.$('#' + a.card); await el.screenshot({ path: path.join(shots, `${a.card}-mid-${scheme}-${width}.png`) }) }
      }
    }
    for (const [t, card, ctl, open] of WIDGETS.filter(w => w[0] === tab)) {
      await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); const v0 = await p.$eval(`#${ctl}-s`, e => +e.value); await wait(2500);
      const v1 = await p.$eval(`#${ctl}-s`, e => +e.value), mx = await p.$eval(`#${ctl}-s`, e => +e.max);
      if (v1 !== v0 || await p.$eval(`#${ctl}-p`, e => /Pause/.test(e.textContent))) problems.push(`${scheme} ${width}: widget ${card} moved by itself`);
      if (v0 !== (open === 'last' ? mx : 0)) problems.push(`${scheme} ${width}: widget ${card} opens on step ${v0 + 1} of ${mx + 1}, not its ${open} frame`);
      if (await p.$eval('#' + card, c => !!c.closest('.s3sp')?.querySelector('ol.sx'))) problems.push(`${width}: widget ${card} has a step list`);
      await p.$eval(`#${ctl}-p`, e => e.click()); await wait(1500); await p.$eval(`#${ctl}-p`, e => e.click()); actions += 2;
      await bad(p, `${scheme} ${width} ${card}`, `#${tab}`);
    }
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) problems.push(`${scheme} ${width}: ${tab} sideways scroll`);
    await bad(p, `${scheme} ${width} ${tab}`, `#${tab}`);
  }
  if (width === 1400) { // the Fig. 2 table equals the grid the scene draws
    const diff = await p.evaluate(() => { const O = window.AFOWN, rows = [...document.querySelectorAll('#afread-own-t tbody tr')]; let d = 0;
      O.pieces.forEach((pc, j) => { const tds = [...rows[j].children]; if (tds[0].textContent !== pc) d++; O.pos.forEach((q, i) => { if (tds[i + 1].textContent !== q.c[j][1] || tds[i + 1].className !== q.c[j][0]) d++ }) }); return d });
    if (diff) problems.push(`Fig. 2 table differs from AFOWN in ${diff} cells`) }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  if (errs.length) problems.push(`${scheme} ${width}: ${errs.join(' | ')}`);
  await p.close();
}
{ // reduced motion: nothing moves by itself
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto(file);
  for (const tab of TABS) {
    await p.$eval(`button[data-t=${tab}]`, e => e.click()); await wait(300);
    for (const id of await p.$$eval(`#${tab} .stg`, xs => xs.map(x => x.id))) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
      if ((await p.$eval('#' + id, e => +e.dataset.frames || 0)) > 0 || (await p.$eval(`#${id} .stg-st`, e => e.textContent)) !== `step 1 of ${+(await p.$eval(`#${id}-r`, e => e.max)) + 1}`) problems.push(`reduced motion: ${id} moved by itself`) }
    for (const a of ANIM.filter(o => o.tab === tab)) { await p.$eval('#' + a.card, e => e.scrollIntoView({ block: 'center' })); await wait(5000);
      if ((await p.$eval(`#${a.ctl}-s`, e => +e.value)) !== 0 || await p.$eval(`#${a.ctl}-p`, e => /Pause/.test(e.textContent))) problems.push(`reduced motion: ${a.card} moved by itself`) }
  }
  await p.close();
}
await b.close();
console.log(`stages check: ${actions} actions, ${problems.length} problems`); problems.forEach(x => console.log('  ' + x));
process.exit(problems.length ? 1 : 0);
