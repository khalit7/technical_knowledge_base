// The lesson's own figures (Reading tab) in a browser: every step, every button, page errors, bad text, sideways scroll, small or cut SVG text, autoplay, reduced motion. Usage: node <this file> <folder for screenshots>. The older page's figures: check_stages.mjs, check_controls.mjs.
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms)); let problems = 0;
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'], executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const set = (id, v) => p.evaluate((id, v) => { const s = document.getElementById(id); s.value = v; s.dispatchEvent(new Event('input')) }, id, v), val = id => p.evaluate(id => +document.getElementById(id).value, id), txt = id => p.evaluate(id => document.getElementById(id).innerText.replace(/\s+/g, ' '), id);
  const want = (t, w, tag) => { if (!t.includes(w)) probs.push(`${tag}: no "${w}" in "${t.slice(0, 160)}"`) };
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden), S = [...v.querySelectorAll('.cw-fig svg text')]; return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: S.filter(x => { const q = x.getBoundingClientRect(), o = x.ownerSVGElement; return q.width && parseFloat(getComputedStyle(x).fontSize) * (o.getBoundingClientRect().width / (o.viewBox.baseVal.width || 1e9)) < 9.9 }).length, out: S.filter(x => { const q = x.getBoundingClientRect(), o = x.ownerSVGElement.getBoundingClientRect(); return q.width && (q.right > o.right + 2 || q.left < o.left - 2) }).map(x => x.textContent) } });
    if (/\bNaN\b|\bundefined\b|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small); if (r.out.length) probs.push(tag + ' svg text cut: ' + r.out.slice(0, 3)) };
  for (const [card, ms] of [['cw-long', 2600], ['cw-blk', 5200]]) { await p.evaluate(c => document.getElementById(c).scrollIntoView({ block: 'center' }), card); await sleep(ms); const v = await val(card + '-ctl-s'); if (reduced ? v !== 0 : v < 1) probs.push(card + ': autoplay at ' + v) }
  if (!reduced) {
    for (const [card, n, last] of [['cw-long', 30, '329,508'], ['cw-blk', 4, '1,291']]) { const hs = new Set(); for (let i = 0; i < n; i++) { await set(card + '-ctl-s', i); await scan(card + ' ' + i); hs.add(await p.evaluate(c => Math.round(document.getElementById(c).getBoundingClientRect().height), card)); if (i === n - 1 || i === Math.floor(n * .6)) await (await p.$('#' + card)).screenshot({ path: `${shots}/${card}-${i}-${scheme}-${width}.png` }) } console.log('  heights', card, [...hs].join(' ')); want(await txt(card), last, card) }
    for (const m of ['front', 'end', 'fixed']) { await p.click(`#cw-clk-seg button[data-m=${m}]`); await scan('clock ' + m); want(await txt('cw-clk'), 's', m); await (await p.$('#cw-clk')).screenshot({ path: `${shots}/clock-${m}-${scheme}-${width}.png` }) } await p.click('#cw-clk-seg button[data-m=front]');
    for (const id of ['cw-two', 'cw-openfig', 'cw-fullfig', 'cw-padfig', 'cw-capfig']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 400, id))) probs.push(id + ' empty');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(400); await scan('advanced'); await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true }); await p.click('button[data-t=t-more]'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
