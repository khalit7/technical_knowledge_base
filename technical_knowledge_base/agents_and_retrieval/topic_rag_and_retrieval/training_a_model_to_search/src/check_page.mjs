// The page in a browser at 1400 px light, 390 px dark and 920 px light: every control, every step, page errors, bad text, sideways scroll, small SVG text,
// one step-list item per step, autoplay when in view, nothing moving under reduced motion. Usage, from the repo root: node <this file> <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms)), b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }); let problems = 0;
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const val = () => p.evaluate(() => +document.getElementById('ts-stk-s').value), set = v => p.evaluate(v => { const s = document.getElementById('ts-stk-s'); s.value = v; s.dispatchEvent(new Event('input')) }, v), txt = id => p.evaluate(id => document.getElementById(id).innerText.replace(/\s+/g, ' '), id);
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: [...v.querySelectorAll('svg text')].filter(x => { const o = x.ownerSVGElement, q = o.getBoundingClientRect(); return q.width && parseFloat(getComputedStyle(x).fontSize) * q.width / (o.viewBox.baseVal.width || 1e9) < 10.5 && o.viewBox.baseVal.width }).length } });
    if (/\bNaN\b|\bundefined\b|Infinity|\[object|@@|TODO/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small) };
  if (reduced || width === 1400) { await p.evaluate(() => document.getElementById('ts-st').scrollIntoView({ block: 'center' })); await sleep(7500); const v = await val(); if (reduced ? v !== 0 : v < 1) probs.push('autoplay: at step ' + v) }
  if (!reduced) {
    const n = await p.evaluate(() => [document.getElementById('sx-tsst').children.length, +document.getElementById('ts-stk-s').max + 1]); if (n[0] !== 6 || n[1] !== 6) probs.push('step list ' + n);
    const hs = []; for (let i = 0; i < 6; i++) { await set(i); await scan('step ' + i); hs.push(await p.evaluate(() => Math.round(document.getElementById('ts-st').getBoundingClientRect().height))); await (await p.$('#ts-st')).screenshot({ path: `${shots}/step${i}-${scheme}-${width}.png` }) } if (Math.max(...hs) - Math.min(...hs) > 2) console.log('  height changes', hs.join(' '));
    for (const [c, m] of [['ts-pzc', '250'], ['ts-pzc', '20'], ['ts-czc', '150'], ['ts-czc', '20']]) { await p.click(`#${c} button[data-m="${m}"]`); await scan(c + m); const f = c.replace(/c$/, 'f'); if (!(await txt(f)).includes('run 2')) probs.push(f + ' without run 2'); await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${m}-${scheme}-${width}.png` }) }
    for (const id of ['ts-rof', 'ts-maf', 'ts-puf', 'ts-baf', 'ts-gaf']) await (await p.$('#' + id)).screenshot({ path: `${shots}/${id}-${scheme}-${width}.png` });
    for (const [id, s] of [['ts-maf', '813'], ['ts-gaf', '229'], ['ts-baf', '0.539'], ['ts-rof', '1812']]) if (!(await txt(id)).includes(s)) probs.push(id + ' without ' + s);
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(200); await scan('advanced'); await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true }); await p.click('button[data-t=t-more]'); await sleep(100); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', probs.length ? probs.join('; ') : 'ok'); problems += probs.length; await p.close();
}
await b.close(); console.log(problems ? problems + ' problems' : 'all fine'); process.exit(problems ? 1 : 0);
