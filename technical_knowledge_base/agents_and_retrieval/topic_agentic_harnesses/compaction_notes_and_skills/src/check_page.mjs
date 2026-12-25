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
    if (!tag.startsWith('hcp-sum-seg') /* a recorded summary says 'undefined' */ && /\bNaN\b|\bundefined\b|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small); if (r.out.length) probs.push(tag + ' svg text cut: ' + r.out.slice(0, 3)) };
  await p.evaluate(() => document.getElementById('cm-cp-card').scrollIntoView({ block: 'center' })); await sleep(5600); const v = await val('cm-cp-ctl-s'); if (reduced ? v !== 0 : v < 1) probs.push('compaction: autoplay at ' + v);
  for (const id of ['cm-fig-drop', 'cm-fig-notes', 'cm-fig-fresh', 'cm-cp-fig', 'cm-fig-saw']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 400, id))) probs.push(id + ' empty');
  if (!reduced) {
    const hs = []; for (let i = 0; i < 5; i++) { await set('cm-cp-ctl-s', i); await scan('compaction ' + i); hs.push(await p.evaluate(() => Math.round(document.getElementById('cm-cp-card').getBoundingClientRect().height))); if (width !== 920) await (await p.$('#cm-cp-card')).screenshot({ path: `${shots}/comp-${i}-${scheme}-${width}.png` }) } console.log('  heights', hs.join(' ')); want(await txt('cm-cp-fig'), 'the summary', 'last step');
    await p.evaluate(() => document.getElementById('cm-when').scrollIntoView()); await sleep(500); want(await p.evaluate(() => document.querySelector('#rd-nav a.cur').textContent), '6', 'menu at section 6');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(400); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); await sleep(200); await scan('advanced');
    for (const id of ['hc-cp-ctl-s', 'hc-mem-ctl-s']) { const m = await p.evaluate(id => +document.getElementById(id).max, id); for (let i = 0; i <= m; i++) { await set(id, i); await scan(id + i) } }
    for (const seg of ['hc-cp-seg', 'hcp-sum-seg', 'hcp-ans-seg']) { const n = await p.evaluate(id => document.querySelectorAll('#' + id + ' button').length, seg); if (!n) probs.push(seg + ' no buttons'); for (let i = 0; i < n; i++) { await p.evaluate((id, i) => document.querySelectorAll('#' + id + ' button')[i].click(), seg, i); await scan(seg + i) } }
    const opts = await p.evaluate(() => [...document.querySelectorAll('#hcp-sel option')].map(o => o.value)); if (!opts.length) probs.push('no sessions'); for (const o of opts) { await p.select('#hcp-sel', o); await scan('session ' + o) }
    await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true }); await p.click('button[data-t=t-more]'); if ((await p.evaluate(() => document.getElementById('t-more').offsetHeight)) < 300) probs.push('Further reading empty'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
