// The page in a browser at 390 px dark, 920 and 1400 px light, 1400 dark, and 1400 under reduced motion: the walk of section 1, the figures, the chooser (every answer), every width from 820 to 1400,
// page errors, bad text, sideways scroll, small, cut or overlapping SVG text, autoplay, dead links, an old address (#rd-3) opening its tab. Usage, from the repo root: node <this file> <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'], executablePath: process.env.CHROME_PATH || undefined }); let problems = 0;
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['dark', 1400], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const set = v => p.evaluate(v => { const s = document.getElementById('da-map-ctl-s'); s.value = v; s.dispatchEvent(new Event('input')) }, v), val = () => p.evaluate(() => +document.getElementById('da-map-ctl-s').value);
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden), T = [...v.querySelectorAll('svg text')], q = x => x.getBoundingClientRect(); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: v.id !== 't-read' ? 0 : T.filter(x => { const o = x.ownerSVGElement; return q(x).width && parseFloat(getComputedStyle(x).fontSize) * (q(o).width / (o.viewBox.baseVal.width || 1e9)) < 10.4 }).length, out: v.id !== 't-read' ? [] : T.filter(x => { const o = q(x.ownerSVGElement); return q(x).width && (q(x).right > o.right + 2 || q(x).left < o.left - 2) }).map(x => x.textContent),
    hit: v.id !== 't-read' ? [] : [...v.querySelectorAll('svg')].flatMap(s => { const L = [...s.querySelectorAll('text')].filter(x => q(x).width), h = []; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = q(L[i]), c = q(L[j]); if (Math.min(a.right, c.right) - Math.max(a.left, c.left) > 1 && Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top) > 4) h.push(L[i].textContent + ' / ' + L[j].textContent) } return h }) } });
    if (/\bNaN\b|\bundefined\b|\[object|@@[A-Z]/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small); if (r.out.length) probs.push(tag + ' svg text cut: ' + r.out.slice(0, 4)); if (r.hit.length) probs.push(tag + ' labels overlap: ' + r.hit.slice(0, 4)) };
  const card = async (id, name) => { const h = await p.evaluateHandle(id => document.getElementById(id).closest('.card'), id); await h.screenshot({ path: `${shots}/${name}-${scheme}-${width}.png` }) };
  await p.evaluate(() => document.getElementById('da-map-card').scrollIntoView({ block: 'center' })); await sleep(6500); const v = await val(); if (reduced ? v !== 0 : (width > 500 && v < 1)) probs.push('walk: autoplay at ' + v);
  await scan('start');
  if (!reduced) {
    if (await p.$$eval('#sx-map>li', l => l.length) !== 8) probs.push('walk: list');
    const hs = []; for (let i = 0; i < 8; i++) { await set(i); await scan('walk ' + i); hs.push(await p.evaluate(() => Math.round(document.getElementById('da-map-card').getBoundingClientRect().height))); if ([2, 7].includes(i)) await card('da-mapfig', 'map' + i) } if (Math.max(...hs) - Math.min(...hs) > 4) probs.push('walk jumps: ' + hs);
    await p.evaluate(() => { document.getElementById('da-two').open = true }); await sleep(500); await scan('box open'); for (const id of ['da-dots', 'da-forms', 'da-pol', 'da-mh', 'da-qs']) await card(id, id); await p.evaluate(() => { document.getElementById('da-two').open = false });
    if (await p.$$eval('#da-dots circle', c => c.length) !== 10) probs.push('dots: ' + await p.$$eval('#da-dots circle', c => c.length));
    for (const [j, want] of [['a', 'A free loop'], ['b', 'A wall round the commands, and take the dangerous tool away'], ['c', 'Nobody to ask']]) { await p.click(`#da-pre button[data-j=${j}]`); const t = await p.$eval('#da-out', e => e.innerText); if (!t.includes(want)) probs.push('chooser ' + j + ' lacks ' + want); if (await p.$eval(`#da-pre button[data-j=${j}]`, e => e.getAttribute('aria-pressed')) !== 'true') probs.push('chooser: button ' + j); await card('da-qs', 'choose-' + j) }
    const n = await p.evaluate(() => { let n = 0, bad = 0; for (const j of 'phn') for (const s of 'ofl') for (const t of 'crx') for (const w of 'us') for (const q of 'yz') for (const m of 'mg') { const [a, b] = DA_RULES({ j, s, t, w, p: q, n: m }); n++; if (a.length < 4 || b.length < 4 || a.concat(b).some(x => !x || /undefined/.test(x))) bad++ } return [n, bad] }); if (n[0] !== 216 || n[1]) probs.push('chooser rules ' + n);
    for (const w of width === 1400 && scheme === 'light' ? [820, 920, 1024, 1180, 1400] : []) { await p.setViewport({ width: w, height: 900 }); await sleep(350); await scan('width ' + w); const o = await p.evaluate(() => [...document.querySelectorAll('#t-read .tw,#t-read pre,#t-read table')].filter(e => e.scrollWidth > e.clientWidth + 2).map(e => e.className + ' ' + e.scrollWidth + '>' + e.clientWidth)); if (o.length) probs.push('width ' + w + ' cut: ' + o) }
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    for (const t of ['t-adv', 't-runs', 't-more']) { await p.click(`button[data-t=${t}]`); await sleep(900); await scan(t); if (t === 't-adv') await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, clip: { x: 0, y: 0, width, height: 9000 } }) }
    const dead = await p.evaluate(() => [...document.querySelectorAll('a[href^="#"]')].map(a => a.getAttribute('href').slice(1)).filter(h => h && !document.getElementById(h))); if (dead.length) probs.push('dead links ' + dead.join(' '));
    await p.click('button[data-t=t-read]'); await p.evaluate(() => { location.hash = '#rd-3' }); await sleep(500); if (await p.evaluate(() => document.getElementById('t-adv').hidden)) probs.push('the old address #rd-3 does not open Advanced');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
