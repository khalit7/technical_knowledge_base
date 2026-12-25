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
  await p.evaluate(() => document.getElementById('tc-trip-card').scrollIntoView({ block: 'center' })); await sleep(5200); const v = await val('tc-trip-ctl-s'); if (reduced ? v !== 0 : v < 1) probs.push('round trip: autoplay at ' + v);
  if (width === 1400) { await p.evaluate(() => document.getElementById('tc-many').scrollIntoView()); await sleep(400); await p.evaluate(() => { const r = document.getElementById('tc-code').getBoundingClientRect(); scrollBy(0, r.top + r.height * .6 - 400) }); await sleep(500); want(await p.evaluate(() => document.querySelector('#rd-nav a.cur').textContent), '7', 'menu in the second half of section 7') }
  if (!reduced) {
    const hs = []; for (let i = 0; i < 8; i++) { await set('tc-trip-ctl-s', i); await scan('trip ' + i); hs.push(await p.evaluate(() => Math.round(document.getElementById('tc-trip-card').getBoundingClientRect().height))); if ([0, 2, 5, 7].includes(i)) await (await p.$('#tc-trip-card')).screenshot({ path: `${shots}/trip-${i}-${scheme}-${width}.png` }) } console.log('  heights', hs.join(' ')); want(await txt('tc-trip-fig'), '{rest}', 'last step');
    for (const [m, w] of [['name', 'there is no tool'], ['args', 'exactly these arguments'], ['none', 'goes to the person'], ['ok', 'Amounts of money']]) { await p.click(`#tc-gate-pick button[data-m=${m}]`); want(await txt('tc-gate'), w, 'gate ' + m); await scan('gate ' + m) }
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(300); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true));
    for (const m of ['bad', 'ok']) { await p.click(`#hb-wire-mode button[data-m=${m}]`); for (let i = 0; i < 7; i++) { await set('hb-wire-ctl-s', i); await scan('wire ' + m + i) } }
    for (const k of [1, 3, 5]) { await set('hbt-k', k); await scan('tokens ' + k) } for (const id of ['hb-bnd-bars', 'hb-par-bars', 'hb-strm-svg', 'hb-intr-body']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 200, id))) probs.push(id + ' empty');
    await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true }); await p.click('button[data-t=t-more]'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
