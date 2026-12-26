// The lesson in a browser at 390 px dark, 920 and 1400 px light, and 1400 under reduced motion: every control and step, page errors, bad text, sideways scroll, small or cut SVG text, autoplay. Usage, from the repo root: node <this file> <folder for screenshots>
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
  const want = (t, w, tag) => { if (!t.includes(w)) probs.push(`${tag}: no "${w}" in "${t.slice(0, 200)}"`) };
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden), T = [...v.querySelectorAll('svg text')], q = x => x.getBoundingClientRect(); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: T.filter(x => { const o = x.ownerSVGElement; return q(x).width && parseFloat(getComputedStyle(x).fontSize) * (q(o).width / (o.viewBox.baseVal.width || 1e9)) < 9.9 }).length, out: T.filter(x => { const o = q(x.ownerSVGElement); return q(x).width && (q(x).right > o.right + 2 || q(x).left < o.left - 2) }).map(x => x.textContent),
      hit: v.id !== 't-read' ? [] : [...v.querySelectorAll('svg')].flatMap(s => { const L = [...s.querySelectorAll('text')].filter(x => q(x).width), h = []; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = q(L[i]), c = q(L[j]); if (Math.min(a.right, c.right) - Math.max(a.left, c.left) > 1 && Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top) > 4) h.push(L[i].textContent + ' / ' + L[j].textContent) } return h }) } });
    if (/\bNaN\b|\bundefined\b|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (v0 && r.small) probs.push(tag + ' small svg text ' + r.small); if (v0 && r.out.length) probs.push(tag + ' svg text cut: ' + r.out.slice(0, 3)); if (r.hit.length) probs.push(tag + ' labels overlap: ' + r.hit.slice(0, 4)) };
  let v0 = true; const card = async (id, name) => (await p.$('#' + id)).screenshot({ path: `${shots}/${name}-${scheme}-${width}.png` });
  for (const id of ['sd-wire']) { await p.evaluate(id => document.getElementById(id + '-card').scrollIntoView({ block: 'center' }), id); await sleep(6400); const v = await val(id + '-ctl-s'); if (reduced ? v !== 0 : (width > 500 && v < 1)) probs.push(id + ': autoplay at ' + v) }
  await scan('start');
  if (!reduced) {
    const hs = []; for (let i = 0; i < 6; i++) { await set('sd-wire-ctl-s', i); await scan('wire step ' + i); hs.push(await p.evaluate(() => Math.round(document.getElementById('sd-wire-card').getBoundingClientRect().height))); if ([2, 5].includes(i)) await card('sd-wire-card', 'wire' + i) } console.log('  heights', hs.join(' ')); if (Math.max(...hs) - Math.min(...hs) > 4) probs.push('wire jumps: ' + hs);
    if (await p.$$eval('#sx-wire>li', l => l.length) !== 6) probs.push('wire: list');
    await p.evaluate(() => { document.getElementById('sd-early-box').open = true }); await sleep(400); { const o = await p.evaluate(() => { const e = document.getElementById('sd-savefig'); return e.scrollWidth - e.clientWidth }); if (o > 1) probs.push('sd-savefig too wide in its box: ' + o) }
    for (const id of ['sd-toolfig', 'sd-frontfig', 'sd-turnfig', 'sd-succfig', 'sd-savefig']) { if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 300, id))) probs.push(id + ' empty'); await card(id, id) }
    for (const w of width === 1400 ? [820, 920, 1024, 1180, 1400] : []) { await p.setViewport({ width: w, height: 900 }); await sleep(150); const cut = await p.evaluate(() => [...document.querySelectorAll('#t-read pre')].filter(x => x.offsetParent && x.scrollWidth > x.clientWidth + 1).map(x => x.textContent.slice(0, 40))); if (cut.length) probs.push('code cut at ' + w + ': ' + cut) } await p.setViewport({ width, height: 900 }); await sleep(200);
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    v0 = false; await p.click('button[data-t=t-adv]'); await sleep(400); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); await scan('advanced');
    const empty = await p.evaluate(() => ['fsdk-rewind', 'fsdk-struct', 'fsdk-ba-card', 'fsdk-tk-card', 'fsdk-s5-card', 'fsdk-cost-card', 'fsdk-conn-card', 'fw-card'].filter(i => !document.getElementById(i).innerHTML.trim())); if (empty.length) probs.push('advanced, empty: ' + empty);
    await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, clip: { x: 0, y: 0, width, height: 9000 } }).catch(() => {}); for (const t of ['t-opts', 't-runs', 't-more']) { await p.click(`button[data-t=${t}]`); await sleep(200); await scan(t) }
    await p.goto('file://' + page + '#s-perm'); await p.reload(); await sleep(700); if (!(await p.evaluate(() => { const e = document.getElementById('s-perm'); return e.offsetParent !== null && Math.abs(e.getBoundingClientRect().top) < 260 }))) probs.push('the old address #s-perm does not open Advanced');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
