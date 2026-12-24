// The page in a browser at 390 px dark, 920 px and 1400 px light: every control, every step, page errors, bad text, sideways scroll, small SVG text,
// one step-list item per step, autoplay when in view, nothing moving under reduced motion, and the figures' final numbers.
// Usage, from the repo root: node <this file> <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }); let problems = 0;
const AL = JSON.parse(fs.readFileSync(path.join(here, 'alce_example.json'), 'utf8')).steps, ALN = AL.length, ALEND = AL[ALN - 1].precision;
const ANIM = [['ga-fm', 'ga-fmk', 4, 'sx-gafm', 'Contradicted'], ['ga-al', 'ga-alk', ALN, 'sx-gaal', ALEND]];
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const val = k => p.evaluate(k => +document.getElementById(k + '-s').value, k), set = (k, v) => p.evaluate((k, v) => { const s = document.getElementById(k + '-s'); s.value = v; s.dispatchEvent(new Event('input')) }, k, v);
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: [...v.querySelectorAll('svg text')].filter(x => { const q = x.getBoundingClientRect(); return q.width && parseFloat(getComputedStyle(x).fontSize) * (x.ownerSVGElement.getBoundingClientRect().width / (x.ownerSVGElement.viewBox.baseVal.width || 1e9)) < 10.5 && x.ownerSVGElement.viewBox.baseVal.width }).length } });
    if (/\bNaN\b|\bundefined\b|Infinity|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small) };
  if (reduced || width === 1400) for (const [c, k] of ANIM) { await p.evaluate(c => document.getElementById(c).scrollIntoView({ block: 'center' }), c); await sleep(6500); const v = await val(k); if (reduced ? v !== 0 : v < 1) probs.push(c + (reduced ? ' moves under reduced motion' : ' does not play in view') + ' at ' + v) }
  if (!reduced) {
    for (const [c, k, n, list, end] of ANIM) { const li = await p.evaluate(l => document.getElementById(l).children.length, list), max = await val(k).then(() => p.evaluate(k => +document.getElementById(k + '-s').max, k)); if (li !== n || max !== n - 1) probs.push(`${c}: ${li} items, ${max + 1} steps`);
      const hs = []; for (let i = 0; i < n; i++) { await set(k, i); await scan(c + ' ' + i); hs.push(await p.evaluate(c => Math.round(document.getElementById(c).getBoundingClientRect().height), c)); if (i === Math.floor(n * .6) || i === n - 1) await (await p.$('#' + c)).screenshot({ path: `${shots}/${c}-${i}-${scheme}-${width}.png` }) }
      if (Math.max(...hs) - Math.min(...hs) > 2) console.log('  height changes', c, hs.join(' ')); if (!(await p.evaluate(c => document.getElementById(c).innerText, c)).includes(end)) probs.push(c + ' ends without ' + end) }
    const txt = id => p.evaluate(id => document.getElementById(id).innerText, id), shot = (id, n) => p.evaluateHandle(id => document.getElementById(id).closest('.card'), id).then(h => h.screenshot({ path: `${shots}/${n}-${scheme}-${width}.png` }));
    for (const [seg, fig, ms] of [['ga-os', 'ga-f4', ['3', '5', '10']], ['ga-ks', 'ga-f3', ['112', '188']], ['ga-dss', 'ga-f7', ['both', 'dates', 'dates, newer counts', 'plain']], ['ga-chs', 'ga-f8', ['1', '5', '10', '3']]]) { const seen = new Set(); for (const m of ms) { await p.click(`#${seg} button[data-m="${m}"]`); seen.add(await txt(fig)); await scan(seg + ' ' + m); await shot(fig, fig + '-' + m.replace(/\W+/g, '_')) } if (seen.size !== ms.length) probs.push(seg + ' does not change its figure') }
    for (const [v, want] of [[0, 'must decide'], [.5, 'may decline'], [2, 'strict']]) { await p.evaluate(v => { const s = document.getElementById('ga-pr'); s.value = v; s.dispatchEvent(new Event('input')) }, v); if (!(await txt('ga-f5b')).includes('Best at this price: ' + want)) probs.push('price ' + v + ': ' + (await txt('ga-f5b')).slice(-60)); await scan('price') } await shot('ga-f5b', 'price');
    for (const f of ['ga-f0', 'ga-f1']) await shot(f, f);
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(200); await scan('advanced'); await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true }); await p.click('button[data-t=t-more]'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
