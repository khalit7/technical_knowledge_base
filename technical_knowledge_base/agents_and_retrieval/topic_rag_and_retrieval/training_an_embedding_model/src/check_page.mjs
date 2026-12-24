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
const ANIM = [['te-st', 'te-stk', 8, 'sx-test', 'AdamW']];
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
    const txt = id => p.evaluate(id => document.getElementById(id).innerText.replace(/\s+/g, ' '), id), want = async (id, s, tag) => { const x = await txt(id); if (!x.includes(s)) probs.push(tag + ': no ' + s + ' in ' + x) };
    await want('te-prf', '0.891', 'before and after'); await want('te-tbf', '0.426', 'table');
    const tau = v => p.evaluate(v => { const s = document.getElementById('te-tau'); s.value = v; s.dispatchEvent(new Event('input')) }, v);
    await tau(35); await want('te-taf', '1.779', 'tau 0.05'); for (const v of [0, 50, 100]) { await tau(v); await scan('tau ' + v) } await want('te-taf', '1.350', 'tau 1'); await p.click('#te-tauc button[data-m=ideal]'); await want('te-taf', '48%', 'perfect row at 1'); await tau(35); await p.click('#te-tauc button[data-m=real]');
    await set('te-stk', 3); await want('te-stf', '78%', 'step 4'); await set('te-stk', 6); await want('te-stf', '0.484', 'step 7'); await set('te-stk', 0);
    for (const [c, m, f, s] of [['te-lkc', 'clean', 'te-lkf', ''], ['te-lkc', 'all', 'te-lkf', ''], ['te-cvc', 'n', 'te-cvf', ''], ['te-cvc', 'new', 'te-cvf', ''], ['te-gdc', '8', 'te-gdf', '0.103'], ['te-gdc', '32', 'te-gdf', '0.352'], ['te-hdc', '8', 'te-hdf', '1.333'], ['te-hdc', '4', 'te-hdf', '96%']]) { await p.click(`#${c} button[data-m="${m}"]`); await want(f, s, c + ' ' + m); await scan(c + ' ' + m); await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${m}-${scheme}-${width}.png` }) }
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(200); await scan('advanced'); await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true }); await p.click('button[data-t=t-more]'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
