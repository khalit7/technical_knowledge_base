// The page in a browser at 390 px dark, 920 px in both and 1400 px light: every tab, the walk of Fig. 2, the switch of Fig. 3, page errors, bad text,
// sideways scroll, small SVG text, autoplay when in view, nothing moving under reduced motion, both 3D stages of the Advanced tab drawn, links to ids on this page.
// Usage, from the repo root: node <this file> <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); let problems = 0;
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['dark', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const val = () => p.evaluate(() => +document.getElementById('dz-f2k-s').value), put = v => p.evaluate(v => { const s = document.getElementById('dz-f2k-s'); s.value = v; s.dispatchEvent(new Event('input')) }, v);
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: [...v.querySelectorAll('svg text')].filter(x => { const q = x.getBoundingClientRect(); return q.width && x.ownerSVGElement.viewBox.baseVal.width && parseFloat(getComputedStyle(x).fontSize) * (x.ownerSVGElement.getBoundingClientRect().width / x.ownerSVGElement.viewBox.baseVal.width) < 10.5 }).length } });
    if (/\bNaN\b|\bundefined\b|\[object|@@/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small && tag !== 't-map') probs.push(tag + ' small svg text ' + r.small) };
  await p.evaluate(() => document.getElementById('dz-f2c').scrollIntoView({ block: 'center' })); await sleep(8000); const v = await val(); if (reduced ? v !== 0 : v < 1) probs.push('Fig. 2 ' + (reduced ? 'moves under reduced motion' : 'does not play in view') + ' at ' + v);
  if (!reduced) {
    const txt = id => p.evaluate(id => document.getElementById(id).innerText, id), shot = (id, n) => p.evaluateHandle(id => document.getElementById(id).closest('.card'), id).then(h => h.screenshot({ path: `${shots}/${n}-${scheme}-${width}.png` }));
    if (await p.evaluate(() => document.getElementById('sx-dz2').children.length) !== 6 || await p.evaluate(() => +document.getElementById('dz-f2k-s').max) !== 5) probs.push('Fig. 2: steps and list differ');
    const hs = []; for (let i = 0; i < 6; i++) { await put(i); await scan('walk ' + i); hs.push(await p.evaluate(() => Math.round(document.getElementById('dz-f2').getBoundingClientRect().height))); if (i === 1 || i === 4) await shot('dz-f2', 'f2-' + i) } console.log('  Fig. 2 heights', hs.join(' '));
    for (const m of ['188', '112', '300']) { await p.click(`#dz-f3s button[data-m="${m}"]`); await scan('Fig. 3 ' + m); await shot('dz-f3', 'f3-' + m); const y = await p.evaluate(() => [...document.querySelectorAll('#dz-f3 circle')].length); if (y !== 11) probs.push('Fig. 3 dots ' + y) }
    if (await p.evaluate(() => [...document.querySelectorAll('#dz-f3s button')].map(b => b.getAttribute('aria-pressed')).join()) !== 'true,false,false') probs.push('Fig. 3: aria-pressed');
    await p.evaluate(() => scrollTo(0, 1e6)); await sleep(500); if (await p.evaluate(() => { const l = [...document.querySelectorAll('#dz-nav a')]; return l.filter(a => a.classList.contains('cur')).length !== 1 || !l.at(-1).classList.contains('cur') })) probs.push('at the bottom the last section is not lit');
    await shot('dz-f1', 'f1');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    for (const t of ['t-adv', 't-map', 't-more']) { await p.click(`button[data-t=${t}]`); await sleep(1200); await scan(t); if (t === 't-map') { const n = await p.evaluate(() => document.querySelectorAll('#map-cards > *').length); if (n < 40) probs.push('atlas cards ' + n) } await p.screenshot({ path: `${shots}/${t}-${scheme}-${width}.png`, fullPage: true }) }
    const dead = await p.evaluate(() => [...document.querySelectorAll('a[href^="#"]')].map(a => a.getAttribute('href').slice(1)).filter(h => h && !document.getElementById(h))); if (dead.length) probs.push('dead links ' + dead.join(' '));
    await p.evaluate(() => { location.hash = '#map-s-lb' }); await sleep(400); if (await p.evaluate(() => document.getElementById('t-map').hidden)) probs.push('a link to a section of the Tool map does not open its tab');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
