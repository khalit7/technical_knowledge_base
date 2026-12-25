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
  await p.evaluate(() => document.getElementById('ed-ex-card').scrollIntoView({ block: 'center' })); await sleep(5200); const v = await val('ed-ex-ctl-s'); if (reduced ? v !== 0 : v < 1) probs.push('replacement: autoplay at ' + v);
  if (!reduced) {
    const hs = []; for (let i = 0; i < 8; i++) { await set('ed-ex-ctl-s', i); await scan('replacement ' + i); hs.push(await p.evaluate(() => Math.round(document.getElementById('ed-ex-card').getBoundingClientRect().height))); if ([0, 3, 7].includes(i)) await (await p.$('#ed-ex-card')).screenshot({ path: `${shots}/ex-${i}-${scheme}-${width}.png` }) } console.log('  heights', hs.join(' ')); want(await txt('ed-ex-fig'), '{rest:02d}', 'last step');
    for (const [m, w] of [['exact', 'old:'], ['patch', '-17,3'], ['shell', 'sed -i'], ['whole', 'write_file']]) { await p.click(`#ed-four-pick button[data-m=${m}]`); want(await txt('ed-four'), w, 'form ' + m); await scan('form ' + m) }
    for (const id of ['ed-grow', 'ed-shift', 'ed-worth']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 200, id))) probs.push(id + ' empty');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    if (width === 1400) { await p.evaluate(() => document.querySelectorAll('.top, header.fixed').forEach(x => x.remove())); for (const id of await p.evaluate(() => [...document.querySelectorAll('#t-read section')].map(s => s.id))) { const box = await p.evaluateHandle(id => { const s = document.getElementById(id); return s.closest('.s3sp') || s }, id); await box.asElement().screenshot({ path: `${shots}/sec-${id}.png` }) } }
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(600); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); await scan('advanced');
    for (const id of ['hb-ef-bars', 'atl-efcode', 'stg-edit', 'stg-lad']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 100, id))) probs.push(id + ' empty');
    for (const id of ['stg-edit', 'stg-lad']) { await p.evaluate(id => document.getElementById(id).scrollIntoView({ block: 'center' }), id); await sleep(1500); await (await p.$('#' + id)).screenshot({ path: `${shots}/${id}-${scheme}-${width}.png` }) }
    for (const b of await p.$$('#atl-efb button')) { await b.click(); await scan('older formats') }
    await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true });
    await p.click('button[data-t=t-edit]'); await sleep(400); await scan('bench'); if (!(await p.evaluate(() => document.getElementById('hbe-mx').innerHTML.length > 500))) probs.push('bench empty'); await p.screenshot({ path: `${shots}/bench-${scheme}-${width}.png`, fullPage: true });
    await p.click('button[data-t=t-more]'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
