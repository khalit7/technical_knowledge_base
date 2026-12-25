// The page in a browser at 390 px dark, 920 and 1400 px light, and 1400 under reduced motion: every control and step, page errors, bad text, sideways scroll, small SVG text, autoplay. Usage, from the repo root: node <this file> <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'], executablePath: process.env.CHROME_PATH || undefined }); let problems = 0;
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const set = (id, v) => p.evaluate((id, v) => { const s = document.getElementById(id); s.value = v; s.dispatchEvent(new Event('input')) }, id, v), val = id => p.evaluate(id => +document.getElementById(id).value, id), txt = id => p.evaluate(id => document.getElementById(id).innerText.replace(/\s+/g, ' '), id);
  const want = (t, w, tag) => { if (!t.includes(w)) probs.push(`${tag}: no "${w}" in "${t.slice(0, 160)}"`) };
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: [...v.querySelectorAll('svg text')].filter(x => { const q = x.getBoundingClientRect(), o = x.ownerSVGElement; return q.width && parseFloat(getComputedStyle(x).fontSize) * (o.getBoundingClientRect().width / (o.viewBox.baseVal.width || 1e9)) < 9.9 }).length, out: [...v.querySelectorAll('svg text')].filter(x => { const q = x.getBoundingClientRect(), o = x.ownerSVGElement.getBoundingClientRect(); return q.width && (q.right > o.right + 2 || q.left < o.left - 2) }).map(x => x.textContent) } });
    if (/\bNaN\b|\bundefined\b|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small); if (r.out.length) probs.push(tag + ' svg text cut: ' + r.out.slice(0, 3)) };
  const card = async (id, name) => (await p.$('#' + id)).screenshot({ path: `${shots}/${name}-${scheme}-${width}.png` });
  await p.evaluate(() => document.getElementById('tr-where-card').scrollIntoView({ block: 'center' })); await sleep(6200); const v = await val('tr-where-ctl-s'); if (reduced ? v !== 0 : v < 1) probs.push('the way of the mistake: autoplay at ' + v);
  if (!reduced) {
    const hs = []; for (let i = 0; i < 9; i++) { await set('tr-where-ctl-s', i); await scan('step ' + i); hs.push(await p.evaluate(() => Math.round(document.getElementById('tr-where-card').getBoundingClientRect().height))); if ([0, 3, 7].includes(i)) await card('tr-where-card', 'step-' + i) } console.log('  heights', hs.join(' ')); if (Math.max(...hs) - Math.min(...hs) > 2) probs.push('the card jumps: ' + hs); want(await txt('tr-where-fig'), 'hidden: the test was changed', 'last step');
    const n = await p.$$eval('#tr-list button', b => b.length); if (n !== 60) probs.push('tree rows ' + n); for (let i = 0; i < n; i++) { await p.evaluate(i => document.querySelectorAll('#tr-list button')[i].click(), i); if (i % 6 === 0 || i === 17) await scan('span ' + i) }
    await p.evaluate(() => document.querySelectorAll('#tr-list button')[4].click()); want(await txt('tr-det'), '3438 more characters', 'call 3'); await p.evaluate(() => document.querySelectorAll('#tr-list button')[4].focus()); await p.keyboard.press('ArrowDown'); want(await txt('tr-det'), 'Step 6', 'arrow key');
    await p.click('#tr-time-seg button[data-m=p]'); want(await txt('tr-time-cap'), '412 seconds', 'waits'); await scan('waits'); await (await p.$('#tr-time-fig')).screenshot({ path: `${shots}/waits-${scheme}-${width}.png` }); await p.click('#tr-time-seg button[data-m=a]');
    for (const [m, k] of [['without the prompt', '5 of 11'], ['patterns', '5 of 11'], ['allow-list', '1 of 11'], ['nothing', '11 of 11']]) { await p.click(`#tr-red-seg button[data-m="${m}"]`); want(await txt('tr-red-items'), k + ' still there', m); await scan('rule ' + m); if (m === 'allow-list') await card('tr-red', 'allow') }
    for (const id of ['tr-twenty', 'tr-time-fig', 'tr-tok', 'tr-share', 'tr-signs']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 300, id))) probs.push(id + ' empty');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(400); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); await scan('advanced');
    const empty = await p.evaluate(() => [...document.querySelectorAll('#t-adv .fobs-v')].filter(x => !x.textContent.trim()).map(x => x.dataset.v)); if (empty.length) probs.push('advanced, empty values: ' + empty.slice(0, 5));
    await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true });
    await p.click('button[data-t=t-ops]'); await sleep(400); await p.evaluate(() => document.querySelectorAll('#t-ops details').forEach(d => d.open = true)); const k = await p.$$eval('#ops-trpick button', b => b.length); if (k !== 3) probs.push('traces to pick ' + k); for (let i = 0; i < k; i++) { await p.evaluate(i => document.querySelectorAll('#ops-trpick button')[i].click(), i); await scan('trace ' + i) }
    for (const id of ['ops-tree', 'ops-cost', 'ops-evgrp', 'ops-trfind', 'ops-evfind', 'ops-costnote', 'ops-pr2a']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 60, id))) probs.push(id + ' empty'); const ev = await p.evaluate(() => [...document.querySelectorAll('#t-ops .ops-v')].filter(x => !x.textContent.trim()).map(x => x.dataset.v)); if (ev.length) probs.push('lab, empty values: ' + ev);
    await p.screenshot({ path: `${shots}/ops-${scheme}-${width}.png`, fullPage: true }); await p.click('button[data-t=t-more]'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
