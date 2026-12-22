// The lesson's own figures and controls (Reading tab) in headless Chrome, light 1400 and 920, dark 390: every button, every step, step lists as long as their figures,
// figures play once in view and stand still under reduced motion, links to older ids open their tab, no NaN, no errors, no sideways scroll.
// usage, from the repo root: node <page>/src/check_lesson.mjs
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../html_utils/package.json'))('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), wait = ms => new Promise(r => setTimeout(r, ms)), bad = []; let acts = 0;
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] });
const FIGS = ['sm-cnf', 'sm-emf', 'sm-laf', 'sm-flf', 'sm-slf', 'sm-gaf', 'sm-s2f', 'sm-dof', 'sm-nkf', 'sm-nlf', 'sm-cpf', 'sm-lkf', 'sm-waf', 'sm-puf', 'sm-orf'], ANIMS = [['sm-lac', 'sm-lak', 'sx-lanes'], ['sm-gac', 'sm-gak', null], ['sm-lkc', 'sm-lkk', 'sx-look']];
for (const [scheme, width, rm] of [['light', 1400, 'no-preference'], ['light', 920, 'reduce'], ['dark', 390, 'reduce']]) {
  const p = await b.newPage(), tag = scheme + ' ' + width; p.on('pageerror', e => bad.push(tag + ' ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) bad.push(tag + ' ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm }]); await p.goto(file); await wait(500);
  const scan = async what => { const r = await p.evaluate(F => { const t = document.getElementById('t-read').innerText, o = []; if (/\b(NaN|undefined|Infinity)\b/.test(t)) o.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) o.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) o.push('error box');
    for (const id of F) { const e = document.getElementById(id); if (!e || !e.innerHTML) { o.push(id + ' empty'); continue } if (/NaN|undefined/.test(e.innerHTML)) o.push(id + ' NaN');
      const s = e.querySelector('svg'); if (s) { const R = s.getBoundingClientRect(); for (const t of s.querySelectorAll('text')) { const q = t.getBoundingClientRect(); if (q.width && (q.left < R.left - 1.5 || q.right > R.right + 1.5 || q.bottom > R.bottom + 2)) o.push(id + ' text outside: ' + t.textContent) } } } return o }, FIGS); r.forEach(x => bad.push(tag + ' ' + what + ': ' + x)) };
  await scan('open');
  for (const [card, ctl, list] of ANIMS) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(900); const lab = await p.$eval(`#${ctl}-p`, e => e.getAttribute('aria-label')); if ((rm === 'reduce') === (lab === 'Pause')) bad.push(`${tag} ${card}: autoplay is ${lab}`);
    const n = await p.$eval(`#${ctl}-s`, e => +e.max + 1); if (list) { const l = await p.$eval('#' + list, e => e.children.length); if (l !== n) bad.push(`${tag} ${card}: ${n} steps, ${l} items`) }
    for (let k = 0; k < n; k++) { await p.evaluate((c, k) => { const e = document.getElementById(c + '-s'); e.value = k; e.dispatchEvent(new Event('input')) }, ctl, k); acts++; await scan(`${card} step ${k}`) } }
  for (const g of ['sm-cnp', 'sm-cnb', 'sm-dob', 'sm-wab', 'sm-pub']) for (const v of await p.$$eval(`#${g} button`, x => x.map(e => e.dataset.m))) { await p.evaluate((g, v) => [...document.querySelectorAll(`#${g} button`)].find(e => e.dataset.m === v).click(), g, v); acts++; await scan(`${g} ${v}`) }
  await p.$$eval('#t-read details', x => x.forEach(e => e.open = true)); await scan('all open'); await p.close() }
for (const [id, tab] of [['stg-rnn', 't-adv'], ['stg-lstm', 't-adv'], ['stg-s2s', 't-read'], ['stg-wave', 't-adv'], ['rd-end', 't-adv'], ['rd-emb', 't-adv'], ['sm-lstm', 't-read'], ['t-vec', 't-vec'], ['sm-runs', 't-adv']]) { const p = await b.newPage(); await p.goto(file + '#' + id); await wait(300); const t = await p.$eval('.tab:not([hidden])', e => e.id); if (t !== tab) bad.push(`#${id} opens ${t}, not ${tab}`); const shut = await p.evaluate(id => { const e = document.getElementById(id), d = e.closest('details'), c = e.querySelector('canvas'); return !!(d && !d.open) || !!(c && !c.clientWidth) }, id); if (shut) bad.push(`#${id} stays closed or empty`); acts++; await p.close() }
await b.close(); console.log('actions', acts, 'problems', bad.length); [...new Set(bad)].slice(0, 30).forEach(x => console.log(' -', x)); process.exit(bad.length ? 1 : 0);
