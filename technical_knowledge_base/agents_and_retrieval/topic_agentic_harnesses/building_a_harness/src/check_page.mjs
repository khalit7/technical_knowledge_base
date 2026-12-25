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
  await p.evaluate(() => document.getElementById('lp-lap-card').scrollIntoView({ block: 'center' })); await sleep(5600); const v = await val('lp-lap-ctl-s'); if (reduced ? v !== 0 : v < 1) probs.push('laps: autoplay at ' + v);
  if (!reduced) {
    const hs = []; for (let i = 0; i < 7; i++) { await set('lp-lap-ctl-s', i); await scan('lap ' + i); hs.push(await p.evaluate(() => Math.round(document.getElementById('lp-lap-card').getBoundingClientRect().height))); if ([0, 3, 6].includes(i)) await (await p.$('#lp-lap-card')).screenshot({ path: `${shots}/lap-${i}-${scheme}-${width}.png` }) }
    if (new Set(hs).size > 1) probs.push('laps: the card changes its height: ' + hs);
    for (const [c, a, k] of [[1, '0', '0.4 million'], [10, '52', '6.4 million'], [30, '94', '26.5 million'], [60, '103', '42.9 million']]) { await set('lp-cut-s', c); const t = await txt('lp-cut-out'); want(t, ' ' + a + ' ', 'cut ' + c); want(t, k, 'cut ' + c); const sum = await p.evaluate(() => [...document.querySelectorAll('#lp-cut-key b')].reduce((s, b) => s + +b.textContent, 0)); if (sum !== 230) probs.push('cut ' + c + ' adds to ' + sum); await scan('cut ' + c) } await set('lp-cut-s', 30);
    if (await p.evaluate(() => document.querySelectorAll('#lp-tok-fig rect').length) !== 5) probs.push('token bars missing');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(600); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); await sleep(300); await scan('advanced');
    const empty = await p.evaluate(() => [...document.querySelectorAll('#t-adv [id^=hb]')].filter(x => /bars|svg|fig|vis|chart/.test(x.id) && x.innerHTML.length < 50).map(x => x.id)); if (empty.length) probs.push('empty: ' + empty);
    await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true }); await p.click('button[data-t=t-more]'); await scan('more');
  }
  for (const id of ['t-edit', 'hb-s6', 'hb-s9']) { await p.goto('about:blank'); await p.goto('file://' + page + '#' + id); await sleep(700); const y = await p.evaluate(id => { const e = document.getElementById(id), r = e.getBoundingClientRect(); return document.getElementById('t-adv').hidden ? 'hidden' : Math.round(r.top) }, id); if (y === 'hidden' || y < -40 || y > 450) probs.push('address #' + id + ' lands at ' + y) }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
