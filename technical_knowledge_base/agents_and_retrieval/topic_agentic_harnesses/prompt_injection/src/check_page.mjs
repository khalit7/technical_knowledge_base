// The page in a browser at 1400 and 920 px light, 390 px dark, and 1400 under reduced motion: every control and step, page errors, bad text, sideways scroll, small or cut SVG text, autoplay. usage: node <this file> <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell' }); let problems = 0;
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); const mine = [...v.querySelectorAll('svg text')].filter(x => x.closest('.pi-fig'));
      return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: mine.filter(x => +x.getAttribute('font-size') < 12).length, out: mine.filter(x => { const a = x.getBoundingClientRect(), s = x.ownerSVGElement.getBoundingClientRect(); return a.width && (a.left < s.left - 1 || a.right > s.right + 1 || a.bottom > s.bottom + 1) }).map(x => x.textContent) } });
    if (/\bNaN\b|\bundefined\b|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small); if (r.out.length) probs.push(tag + ' svg text cut: ' + r.out.slice(0, 3)) };
  const at = () => p.$eval('#pi-plan-ctl-s', e => +e.value);
  await p.evaluate(() => document.getElementById('pi-plan-card').scrollIntoView({ block: 'center' })); await sleep(5200); const v = await at(); if (reduced ? v !== 0 : v < 1) probs.push('autoplay at ' + v);
  if (!reduced) {
    for (let i = 0; i < 5; i++) { await p.evaluate(i => document.querySelectorAll('#sx-piplan>li')[i].click(), i); if (await at() !== i) probs.push('step list ' + i); await scan('step ' + i); await (await p.$('#pi-plan-card')).screenshot({ path: `${shots}/plan-${i}-${scheme}-${width}.png` }) }
    for (let k = 0; k < 8; k++) { for (let i = 0; i < 3; i++) if (await p.$eval(`#pi-legs-pick button[data-i="${i}"]`, x => x.classList.contains('on')) !== !!(k >> i & 1)) await p.evaluate(i => document.querySelectorAll('#pi-legs-pick button')[i].click(), i); const o = await p.$eval('#pi-legs-fig', x => x.innerText + x.textContent); if (o.includes('theft possible') !== (k === 7)) probs.push('legs ' + k); await scan('legs ' + k) }
    for (const id of ['pi-win', 'pi-two', 'pi-way', 'pi-adapt', 'pi-price', 'pi-legs-out']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 200, id))) probs.push(id + ' empty');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(400); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); for (const id of ['hsec-tri-svg', 'hsec-stream-svg', 'hsec-pin-svg', 'hsec-dns-svg']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 200, id))) probs.push(id + ' empty'); for (let i = 0; i < 4; i++) { await p.evaluate(i => document.querySelectorAll('#hsec-tri-tog input')[i].click(), i); await scan('controls ' + i) } for (let i = 0; i < 4; i++) { await p.evaluate(i => document.querySelectorAll('#sx-pin>li')[i].click(), i); await scan('pin ' + i) } await scan('advanced'); await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true });
    await p.click('button[data-t=t-more]'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
// no line of code runs out of view: every pre, all tabs and asides open
for (const width of [820, 920, 1024, 1180, 1400]) {
  const p = await b.newPage(); await p.setViewport({ width, height: 900 }); await p.goto('file://' + page); await sleep(400); let n = 0; const bad = [];
  for (const t of ['t-read', 't-adv', 't-more']) { await p.click(`button[data-t=${t}]`); await sleep(200); const r = await p.evaluate(t => { const v = document.getElementById(t); v.querySelectorAll('details').forEach(d => d.open = true); return [...v.querySelectorAll('pre')].filter(x => x.clientWidth).map(x => [x.scrollWidth - x.clientWidth, x.textContent.slice(0, 50)]) }, t); n += r.length; bad.push(...r.filter(x => x[0] > 1).map(x => t + ' ' + x.join(' '))) }
  console.log('pre at', width, ':', n, 'looked at, too wide', bad.length); bad.forEach(x => console.log('  ' + x)); problems += bad.length + (n ? 0 : 1); await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
