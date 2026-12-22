// Every control of the Advanced tab (workbench, einsum card) at 390 dark and 920 light: no page error, no NaN or undefined, no sideways scroll, and the workbench always agrees with its check.
// usage (repo root): node <page>/src/adv/test_adv.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import fs from 'node:fs';
const H = path.dirname(fileURLToPath(import.meta.url)), page = path.join(H, '../../index.html'), shots = process.argv[2] || path.join(H, '../../.shots'); fs.mkdirSync(shots, { recursive: true });
const R = createRequire(path.resolve(H, '../../../../../../html_utils/package.json')); const puppeteer = R('puppeteer');
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }); let problems = 0;
const sleep = ms => new Promise(r => setTimeout(r, ms));
for (const [w, scheme] of [[390, 'dark'], [920, 'light']]) {
  const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width: w, height: 1000 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page); await sleep(500);
  const bad = async tag => { const t = await p.evaluate(() => [...document.querySelectorAll('.tab:not([hidden])')].map(e => e.innerText).join(' ').replace(/debugging a NaN|and a NaN|-\\infty/g, ''));
    const m = t.match(/\bNaN\b|\bundefined\b|\bInfinity\b/g); if (m) { problems++; console.log(w, tag, 'BAD TEXT', m.slice(0, 3)); } };
  const tab = async t => { await p.evaluate(t => document.querySelector('#tabs button[data-t="' + t + '"]').click(), t); await sleep(300); };
  const shot = async (sel, name) => { const el = await p.$(sel); if (el) { await el.scrollIntoView(); await sleep(150); await el.screenshot({ path: path.join(shots, name + '-' + w + '-' + scheme + '.png') }); } };
  await tab('t-adv');
  await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); await sleep(200);
  for (const l of ['linear', 'act', 'softmax', 'sce', 'layernorm', 'attn']) { await p.click('#wb-layer button[data-m="' + l + '"]'); await sleep(80);
    const acts = l === 'act' ? ['relu', 'tanh', 'sigmoid', 'gelu'] : [null];
    for (const a of acts) { if (a) await p.select('#wb-act', a);
      for (let r = 0; r < 4; r++) { await p.click('#wb-rand'); const wv = await p.evaluate(() => document.querySelector('#wb-sum .stat .d').textContent); if (!/agree/.test(wv)) { problems++; console.log(w, 'bench random disagree', l, a, wv); } }
      await bad('bench ' + l + (a || '')); }
    await p.click('#wb-reset'); }
  for (const h of ['1e-3', '1e-7', '1e-9', '1e-5']) { await p.select('#wb-h', h); await bad('h ' + h); }
  await shot('#mc-wb', 'bench');
  for (let i = 0; i < 6; i++) { await p.select('#mc-ein-sel', String(i)); await bad('einsum ' + i); }
  await p.evaluate(() => { const e = document.getElementById('mc-ein-sz'); e.value = 'b=4 h=2'; e.dispatchEvent(new Event('input')); }); await bad('einsum missing');
  for (const id of ['#mc-jac-card', '#mc-hvp-card', '#mc-ein-card']) await shot(id, id.slice(4));
  await tab('t-more'); await bad('more');
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  if (errs.length) { problems++; console.log(w, 'ERRORS', errs); }
  const sideways = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1); if (sideways) { problems++; console.log(w, 'sideways scroll'); }
  console.log(w, scheme, 'done'); await p.close();
}
await b.close(); console.log('test_page problems:', problems); process.exit(problems ? 1 : 0);
