// Whole-page check: every tab, every control clicked, at 390 px dark and 920 px light; page errors, NaN, undefined; the 2D animations play in view;
// sideways scroll; animation utilisation against window.GA.hide; screenshots per tab and per Reading section.
// usage: node <page>/src/check/check_page.mjs [shots dir]   (puppeteer from html_utils/node_modules)
import { createRequire } from 'module';
import path from 'path';
import fs from 'fs';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(here, '../../../../../..');
const require = createRequire(path.join(repo, 'html_utils', 'package.json'));
const puppeteer = require('puppeteer');
const pageFile = path.resolve(here, '../../index.html');
const shots = process.argv[2] || path.resolve(here, '../../.shots/own');
fs.mkdirSync(shots, { recursive: true });
const browser = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] });
let bad = 0;
const sleep = ms => new Promise(r => setTimeout(r, ms));
for (const [scheme, w] of [['dark', 390], ['light', 920]]) {
  const p = await browser.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('console', m => { if (m.type() === 'error' && !/kb_index|Failed to load resource/.test(m.text())) errs.push(m.text()); });  // the buddy's index fetch fails on file:// only
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.setViewport({ width: w, height: 900 });
  await p.goto('file://' + pageFile);
  await p.evaluate(() => { try { localStorage.clear() } catch (e) {} });
  // since 2026-11-06 an animation plays by itself once at least half in view: scroll each 2D card into view and check it plays
  // (the 3D stages and reduced motion are checked by check_stages.mjs)
  for (const [card, ctl, tb] of [['l2-hide-card', 'l2-hide-ctl', 't-read'], ['ga-hideCard', 'ga-hideCtl', 't-adv'], ['ga-tcCard', 'ga-tcCtl', 't-adv']]) {
    await p.evaluate(t => document.querySelector('#tabs button[data-t="' + t + '"]').click(), tb); await sleep(250);
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await sleep(1500);
    const lab = await p.$eval(`#${ctl}-p`, e => e.getAttribute('aria-label'));
    if (lab !== 'Pause') { bad++; console.log(scheme, w, card, 'did not play when scrolled into view'); } else console.log(scheme, w, card, 'plays in view ok');
  }
  for (const tab of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => document.querySelector('#tabs button[data-t="' + t + '"]').click(), tab);
    await sleep(250);
    const n = await p.evaluate(async (t) => {
      const root = document.getElementById(t); let c = 0;
      for (const s of root.querySelectorAll('section,.card,.fl-card')) { s.scrollIntoView(); await new Promise(r => setTimeout(r, 40)); }
      for (const b of [...root.querySelectorAll('button')]) { if (b.offsetParent === null) continue; b.scrollIntoView({ block: 'center' }); b.click(); c++; await new Promise(r => setTimeout(r, 20)); }
      for (const r of root.querySelectorAll('input[type=range]')) { for (const v of [r.min, r.max, Math.round((+r.min + +r.max) / 2)]) { r.value = v; r.dispatchEvent(new Event('input', { bubbles: true })); c++; } }
      for (const s of root.querySelectorAll('select')) { for (const o of s.options) { s.value = o.value; s.dispatchEvent(new Event('change', { bubbles: true })); c++; await new Promise(r => setTimeout(r, 20)); } }
      for (const x of root.querySelectorAll('input[type=checkbox]')) { x.click(); x.click(); c += 2; }
      for (const d of root.querySelectorAll('details')) { d.open = true; }
      return c;
    }, tab);
    const txt = await p.evaluate(t => document.getElementById(t).innerText, tab);
    const html = await p.evaluate(t => document.getElementById(t).innerHTML, tab);
    const nan = /\bNaN\b|\bundefined\b|Infinity(?! Cache| Fabric)/.test(txt) || /NaN|undefined/.test(html.replace(/[^>]*</g, '<'));
    const sw = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    if (nan || sw > 1) { bad++; console.log(scheme, w, tab, 'NaN/undefined:', nan, 'sideways:', sw); }
    console.log(scheme, w, tab, 'controls', n, 'ok');
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.screenshot({ path: path.join(shots, `${scheme}_${w}_${tab}.png`), fullPage: tab === 't-more' });
  }
  // the lesson's own figures: the scheduler stepper against src/lesson_numbers.py, and the peak widget at the datasheet clock
  await p.evaluate(() => document.querySelector('#tabs button[data-t="t-read"]').click());
  const l2 = await p.evaluate(async () => {
    const out = [];
    window.L2.hide.forEach((h, i) => { const r = window.L2_HIDE.R[i]; out.push(['l2 hide ' + i, Math.round(r.steady * 1000) / 10, Math.round(h.util_steady * 1000) / 10]); r.at.forEach((v, k) => out.push(['l2 hide ' + i + ' at ' + window.L2_HIDE.FR[k], v, h.issued_by[String(window.L2_HIDE.FR[k])]])); });
    const sl = document.getElementById('l2-peak-clk');
    for (const [m, ref] of [['fp32', 104.8], ['bf16', 209.5], ['fp16acc16', 419]]) { document.querySelector('#l2-peak-fmt button[data-m="' + m + '"]').click(); sl.value = 2407; sl.dispatchEvent(new Event('input', { bubbles: true }));
      out.push(['l2 peak ' + m, parseFloat(document.getElementById('l2-peak-eq').innerText.match(/= ([\d.]+) TFLOP/)[1]), ref]); }
    return out;
  });
  for (const c of l2) { const ok = Math.abs(c[1] - c[2]) < 0.051; if (!ok) bad++; console.log(scheme, 'check', c[0], 'page', c[1], 'reference', c[2], ok ? 'ok' : 'MISMATCH'); }
  // the Advanced tab's animations' end states (the old Reading tab)
  await p.evaluate(() => document.querySelector('#tabs button[data-t="t-adv"]').click());
  const checks = await p.evaluate(async () => {
    const out = [];
    const seg = (id, m) => document.querySelector('#' + id + ' button[data-m="' + m + '"]').click();
    for (const m of ['0', '1', '2']) {
      seg('ga-hideSeg', m); const s = document.getElementById('ga-hideCtl-s'); s.value = s.max; s.dispatchEvent(new Event('input', { bubbles: true }));
      const t = document.getElementById('ga-hideOut').innerText; const v = parseFloat(t.split('Steady state')[1].match(/([\d.]+)%/)[1]);
      out.push(['hide ' + m, v, Math.round(window.GA.hide[+m].util_steady * 1000) / 10]);
    }
    for (const m of ['amp', 'hop', 'bw']) {
      seg('ga-tcSeg', m); const s = document.getElementById('ga-tcCtl-s'); s.value = 4; s.dispatchEvent(new Event('input', { bubbles: true }));
      const t = document.getElementById('ga-tcOut').innerText; const v = parseInt(t.split('\n').find(l => /^[\d,]+$/.test(l.trim())).replace(/,/g, ''));
      out.push(['tc ' + m, v, { amp: window.GA.tile.ampere_instr, hop: window.GA.tile.hopper_instr, bw: window.GA.tile.blackwell_instr }[m]]);
    }
    return out;
  });
  for (const c of checks) { const ok = Math.abs(c[1] - c[2]) < 0.051; if (!ok) bad++; console.log(scheme, 'check', c[0], 'page', c[1], 'reference', c[2], ok ? 'ok' : 'MISMATCH'); }
  await p.evaluate(() => document.querySelector('#tabs button[data-t="t-read"]').click()); await sleep(250);
  const secs = await p.evaluate(() => [...document.querySelectorAll('#t-read section')].map(s => s.id));
  for (const id of secs) {
    const el = await p.$('#' + id);
    await el.scrollIntoView(); await sleep(150);
    await el.screenshot({ path: path.join(shots, `${scheme}_${w}_${id}.png`) });
  }
  if (errs.length) { bad++; console.log(scheme, 'errors:', errs.slice(0, 5)); }
  const jsErr = await p.evaluate(() => { const d = document.getElementById('jsErr'); return d && !d.hidden ? d.textContent : ''; });
  if (jsErr) { bad++; console.log('jsErr:', jsErr); }
  await p.close();
}
await browser.close();
console.log(bad ? `FAIL ${bad}` : 'ALL OK');
process.exit(bad ? 1 : 0);
