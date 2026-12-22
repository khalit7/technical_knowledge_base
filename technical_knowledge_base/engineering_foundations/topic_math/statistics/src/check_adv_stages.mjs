// The Advanced tab (the page's first version). The 2026-11-06 rollout checks: every 3D stage and every 2D animation plays by itself once scrolled into view, steps to its last step,
// has one step-list item per step, never moves under reduced motion; no errors, NaN, undefined or sideways scroll; split layout at 1400 px.
// usage (from the repo root or src/): node src/check_adv_stages.mjs [shots dir]   (needs html_utils' node_modules)
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../../html_utils/package.json'));
// (Statistics for ML; adapted from Information theory for ML. The other Reading figures are static or one-control widgets: check_page.mjs covers them)
const puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2] || path.resolve(here, '../.shots');
const STAGES = ['stg-hero', 'stg-bs'];
// [card, controls, {mode: step list}, mode buttons, data attribute]
const ANIMS = [['rd-clt-card', 'rd-clt-ctl', { tiny: 'sx-clt-tiny', exponential: 'sx-clt-exponential', lognormal: 'sx-clt-lognormal', pareto15: 'sx-clt-pareto15' }, 'rd-clt-seg', 'm'],
  ['rd-ci-card', 'rd-ci-ctl', { normal30: 'sx-ci-normal30', tiny30: 'sx-ci-tiny30', lognormal5: 'sx-ci-lognormal5' }, 'rd-ci-seg', 'm']];
// stage id: [mode buttons container, data attribute, modes]
const MODES = { 'stg-bs': ['rd-bs-seg', 'm', ['tiny30', 'lognormal10']] };
const WIDGETS = [];
import fs from 'node:fs';
const NUM = JSON.parse(fs.readFileSync(path.resolve(here, 'inputs/stage.json'), 'utf8')), E = JSON.parse(fs.readFileSync(path.resolve(here, 'expected.json'), 'utf8'));
const wait = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell' });
const problems = [];
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto(file); await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto(file); await p.click('#tabs button[data-t="t-adv"]'); await wait(400);
  const tag = `${scheme} ${width}`;
  const audit = async where => {
    const r = await p.evaluate(() => ({ bad: (document.getElementById('t-adv').innerText.match(/.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/g) || []), side: document.documentElement.scrollWidth > innerWidth, box: (b => b && !b.hidden ? b.textContent : '')(document.getElementById('jsErr')) }));
    if (r.bad.length) problems.push(`${tag} ${where}: ${r.bad.join(' | ')}`); if (r.side) problems.push(`${tag} ${where}: sideways scroll`); if (r.box) problems.push(`${tag} ${where}: error box ${r.box}`);
  };
  if (width === 1400) { // the stages draw the numbers mk_stage.py and recompute.py write (inputs/stage.json, expected.json)
    const g = await p.evaluate(() => ({ h: window.ST_HERO, b: window.ST_BOOT }));
    const near = (n, a, b, t = 6e-4) => { const A = [].concat(a), B = [].concat(b); if (A.length !== B.length || A.some((v, i) => Math.abs(v - B[i]) > t)) problems.push(`stage numbers ${n}: ${A} against ${B}`) };
    near('hero sample means', g.h.means, NUM.hero.means); near('hero SE', g.h.se, E.tiny_se30, 6e-4); near('hero sample mean', g.h.mean, E.boot_tiny30.mean); near('hero interval', g.h.ci, E.boot_tiny30.ci.t);
    for (const k of ['tiny30', 'lognormal10']) { near('boot means ' + k, g.b[k].means, NUM.boot[k].res.map(r => r.mean)); near('boot left out ' + k, g.b[k].left, NUM.boot[k].res.map(r => r.left_out)); near('boot sample mean ' + k, g.b[k].mean, E['boot_' + k].mean) }
    // the step lists quote these numbers: every one must be in the list text
    const lt = await p.evaluate(() => ({ hero: document.getElementById('sx-hero').textContent, bs: document.getElementById('sx-bs').textContent, ln: document.getElementById('sx-bs-ln').textContent }));
    const has = (where, t, xs) => xs.forEach(x => { if (!t.includes(x)) problems.push(`step list ${where} lacks ${x}`) });
    has('hero', lt.hero, [g.h.means[0].toFixed(3), Math.min(...g.h.means).toFixed(3), Math.max(...g.h.means).toFixed(3), g.h.se.toFixed(3), g.h.mean.toFixed(3), g.h.ci[0].toFixed(3), g.h.ci[1].toFixed(3)]);
    has('bs', lt.bs, [...g.b.tiny30.means.map(v => v.toFixed(3)), String(g.b.tiny30.left[0]), E.boot_tiny30.boot_sd.toFixed(3), E.boot_tiny30.true_sd.toFixed(3)]);
    has('bs-ln', lt.ln, [...g.b.lognormal10.means.map(v => v.toFixed(3)), String(g.b.lognormal10.left[0]), E.boot_lognormal10.boot_sd.toFixed(3), E.boot_lognormal10.true_sd.toFixed(3)]);
  }
  if (width === 1400) { // two columns where a section has a visual
    const cols = await p.$$eval('.s3sp', xs => xs.map(x => getComputedStyle(x).display));
    if (cols.some(c => c !== 'grid')) problems.push(`${tag}: a split is not two columns`);
  }
  if (width === 1400) { await p.click('#tabs button[data-t="t-lab"]'); await wait(300); const c = await p.$$eval('#t-lab .s3sp', xs => xs.map(x => getComputedStyle(x).display)); if (!c.length || c.some(d => d !== 'grid')) problems.push(`${tag}: lab split not two columns`); await p.screenshot({ path: `${shots}/x-tab-t-lab-${scheme}-${width}.png` }); await p.click('#tabs button[data-t="t-adv"]'); await wait(300); }
  // autoplay on view
  for (const id of STAGES) {
    await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(2200);
    if (!((await p.$eval('#' + id, e => +e.dataset.frames || 0)) > 0)) problems.push(`${tag}: ${id} did not play when scrolled into view`);
  }
  for (const [card, ctl] of ANIMS) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const t = await p.$eval(`#${ctl}-p`, e => e.textContent); if (!/Pause/.test(t)) problems.push(`${tag}: ${card} did not play when scrolled into view (${t})`);
  }
  // widgets never play by itself
  for (const [card, ctl, tab] of WIDGETS) {
    await p.click(`#tabs button[data-t="${tab}"]`); await wait(300);
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(2000);
    const t = await p.$eval(`#${ctl}-p`, e => e.textContent); if (/Pause/.test(t)) problems.push(`${tag}: widget ${card} played by itself`);
    if (width === 1400) { const c = await p.$$eval(`#${tab} .s3sp`, xs => xs.map(x => getComputedStyle(x).display)); if (c.some(d => d !== 'grid')) problems.push(`${tag}: ${tab} split not two columns`); }
    await p.screenshot({ path: `${shots}/x-tab-${tab}-${scheme}-${width}.png` });
  }
  await p.click('#tabs button[data-t="t-adv"]'); await wait(300);
  // flows stop off screen: draws do not rise while every stage is out of view
  await p.evaluate(() => window.scrollTo(0, document.getElementById('rd-s14').getBoundingClientRect().top + scrollY)); await wait(800);
  const d0 = await p.$$eval('.stg', xs => xs.map(x => +x.dataset.draws || 0)); await wait(1200);
  const d1 = await p.$$eval('.stg', xs => xs.map(x => +x.dataset.draws || 0));
  if (d1.some((v, i) => v !== d0[i])) problems.push(`${tag}: a stage redrew while off screen (${d0} -> ${d1})`);
  // step every stage to its last step, in every mode; list length; screenshot mid-way
  for (const id of STAGES) {
    const md = MODES[id], modes = md ? md[2] : [null];
    for (const m of modes) {
      if (m) await p.$eval(`#${md[0]} button[data-${md[1]}="${m}"]`, e => e.click());
      await p.$eval(`#${id}-b`, e => e.click()); // a control: stops autoplay
      await p.evaluate(id => { const e = document.getElementById(id + '-r'); e.value = 0; e.dispatchEvent(new Event('input')) }, id);
      const n = await p.$eval(`#${id}-r`, e => +e.max + 1);
      const lis = await p.$eval('#' + id, h => { const l = h.closest('.s3sp').querySelector('ol.sx:not([hidden])'); return l ? l.children.length : 0 });
      if (lis !== n) problems.push(`${tag}: ${id} has ${n} steps but ${lis} items`);
      for (let k = 1; k < n; k++) {
        await p.$eval(`#${id}-f`, e => e.click()); await wait(80);
        if (k === Math.floor(n / 2) && (!m || m === modes[modes.length - 1])) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(2800); const el = await p.$('#' + id); await el.screenshot({ path: `${shots}/x-${id}-${scheme}-${width}.png` }) }
      }
      await wait(2800);
      const sh = await p.$eval(`#${id} .stg-st`, e => e.textContent); if (sh !== `step ${n} of ${n}`) problems.push(`${tag}: ${id} ${m || ''} ended on ${sh}`);
      await audit(`${id} ${m || ''} last step`);
      for (let k = 0; k < n; k++) await p.evaluate((id, k) => document.getElementById(id).closest('.s3sp').querySelector('ol.sx:not([hidden])').children[k].click(), id, k);
    }
  }
  for (const [card, ctl, lists, seg, at] of ANIMS) {
    for (const [m, lid] of Object.entries(lists)) {
      if (seg) { await p.$eval(`#${seg} button[data-${at}="${m}"]`, e => e.click()); await wait(100); }
      await p.$eval(`#${ctl}-b`, e => e.click());
      await p.evaluate(ctl => { const e = document.getElementById(ctl + '-s'); e.value = 0; e.dispatchEvent(new Event('input')) }, ctl);
      const n = await p.$eval(`#${ctl}-s`, e => +e.max + 1), lis = await p.$eval('#' + lid, e => e.hidden ? -1 : e.children.length);
      if (lis !== n) problems.push(`${tag}: ${card} ${m} has ${n} steps but list ${lid} shows ${lis}`);
      for (let k = 1; k < n; k++) { await p.$eval(`#${ctl}-f`, e => e.click()); await wait(60);
        if (k === Math.floor(n / 2)) { await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); const el = await p.$('#' + card); await el.screenshot({ path: `${shots}/x-${card}-${m}-${scheme}-${width}.png` }) } }
      const on = await p.$eval('#' + lid, e => [...e.children].findIndex(li => li.classList.contains('on'))); if (on !== n - 1) problems.push(`${tag}: ${card} ${m} list marks ${on}, not the last step`);
      await audit(`${card} ${m}`);
    }
  }
  // Fig. 5: the count of intervals that caught the truth at the end of each stretch is the number its step-list item quotes (t multiplier)
  for (const m of ['normal30', 'tiny30', 'lognormal5']) {
    await p.$eval(`#rd-ci-seg button[data-m="${m}"]`, e => e.click()); await p.$eval('#rd-ci-meth button[data-m="t"]', e => e.click());
    for (let k = 1; k < 6; k++) {
      await p.evaluate(k => { const e = document.getElementById('rd-ci-ctl-s'); e.value = k; e.dispatchEvent(new Event('input')) }, k);
      const r = await p.evaluate((m, k) => [document.querySelector('#rd-ci-cnt .stat:nth-child(2) .v').textContent, document.getElementById('sx-ci-' + m).children[k].textContent], m, k);
      if (!new RegExp('\\b' + r[0] + '\\b').test(r[1])) problems.push(`${tag}: Fig. 5 ${m} step ${k + 1} shows ${r[0]} caught, list says "${r[1].slice(0, 60)}"`);
    }
  }
  await audit('end');
  if (errs.length) problems.push(`${tag}: errors ${errs.join(' | ')}`);
  console.log(tag, 'done'); await p.close();
}
{ // reduced motion: nothing moves by itself
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto(file); await p.click('#tabs button[data-t="t-adv"]'); await wait(400);
  for (const id of STAGES) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const r = await p.$eval('#' + id, e => [+e.dataset.frames || 0, e.querySelector('.stg-st').textContent]); if (r[0] > 0 || r[1] !== 'step 1 of ' + r[1].split(' of ')[1]) problems.push(`reduced motion: ${id} moved by itself (${r})`) }
  for (const [card, ctl] of ANIMS) { await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const r = await p.$eval(`#${ctl}-p`, e => e.textContent); if (/Pause/.test(r)) problems.push(`reduced motion: ${card} moved by itself`) }
  await p.close();
}
await b.close();
console.log('problems', problems.length); problems.forEach(x => console.log(' -', x));
process.exit(problems.length ? 1 : 0);
