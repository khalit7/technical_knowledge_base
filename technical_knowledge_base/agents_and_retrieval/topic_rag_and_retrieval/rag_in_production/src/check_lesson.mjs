// The lesson (Reading tab) in a browser at 1400 px light, 390 px dark and 920 px light, and at 1400 px under reduced motion: every button of the figures, every step,
// page errors, bad text, sideways scroll, small SVG text, one step-list item per step, autoplay in view, and the figures' key numbers.
// Usage: node src/check_lesson.mjs <folder for screenshots, outside the repository>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }); let problems = 0;
const ANIM = [['kr-sy', 'kr-syk', 6, 'sx-krsy', 'All stored hashes match'], ['kr-md', 'kr-mdk', 5, 'sx-krmd0', '168 when the new one does'], ['kr-dl', 'kr-dlk', 5, 'sx-krdl', '4 of 8'], ['kr-in', 'kr-ink', 4, 'sx-krin', 'Le congélateur']];
const SEG = [['kr-cpm', 'kr-cpf', ['45 days', '45 days', '20 days']], ['kr-acm', 'kr-acf', ['61,400', 'I cannot help', '61,400', 'do not provide']], ['kr-stm', 'kr-stf', ['60 of 60', '0 of 40', '20 of 40', '1 of 60']]];
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const val = k => p.evaluate(k => +document.getElementById(k + '-s').value, k), set = (k, v) => p.evaluate((k, v) => { const s = document.getElementById(k + '-s'); s.value = v; s.dispatchEvent(new Event('input')) }, k, v), text = i => p.evaluate(i => document.getElementById(i).innerText.replace(/\s+/g, ' '), i);
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: [...v.querySelectorAll('svg text')].filter(x => { const q = x.getBoundingClientRect(), o = x.ownerSVGElement; return q.width && o.viewBox.baseVal.width && parseFloat(getComputedStyle(x).fontSize) * o.getBoundingClientRect().width / o.viewBox.baseVal.width < 11.5 }).length } });
    if (/\bNaN\b|\bundefined\b|Infinity|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small) };
  if (reduced || width === 1400) for (const [c, k] of ANIM) { await p.evaluate(c => document.getElementById(c).scrollIntoView({ block: 'center' }), c); await sleep(6200); const v = await val(k); if (reduced ? v !== 0 : v < 1) probs.push(c + (reduced ? ' moves under reduced motion' : ' does not play in view') + ' at ' + v) }
  if (!reduced) {
    const steps = async (c, k, n, list, end, tag) => { const li = await p.evaluate(l => document.getElementById(l).children.length, list), max = await p.evaluate(k => +document.getElementById(k + '-s').max, k); if (li !== n || max !== n - 1) probs.push(`${c}: ${li} items, ${max + 1} steps`);
      const hs = []; for (let i = 0; i < n; i++) { await set(k, i); await scan(c + ' ' + i); hs.push(await p.evaluate(c => Math.round(document.getElementById(c).getBoundingClientRect().height), c)); if (i === 2 || i === n - 1) await (await p.$('#' + c)).screenshot({ path: `${shots}/${c}${tag}-${i}-${scheme}-${width}.png` }) }
      if (Math.max(...hs) - Math.min(...hs) > 24) console.log('  height changes', c, tag, hs.join(' ')); if (!(await text(c)).includes(end)) probs.push(c + ' ends without ' + end) };
    for (const [c, k, n, list, end] of ANIM) await steps(c, k, n, list, end, '');
    await p.click('#kr-mdm button[data-m="1"]'); await steps('kr-md', 'kr-mdk', 5, 'sx-krmd1', '168 of 188', '-b'); await p.click('#kr-mdm button[data-m="0"]');
    for (const [s, f, want] of SEG) { const n = await p.$$eval(`#${s} button`, x => x.length); for (let m = 0; m < n; m++) { await p.click(`#${s} button[data-m="${m}"]`); await scan(s + ' ' + m); if (!(await text(f)).includes(want[m])) probs.push(`${s} ${m} without ${want[m]}`) } }
    if (width !== 390) { const loose = await p.evaluate(() => [...document.querySelectorAll('#t-read .s3sp')].filter(x => getComputedStyle(x).display !== 'grid').length); if (width === 1400 && loose) probs.push('splits not two columns ' + loose) }
    for (const [i, id] of ['kr-start', 'kr-copies', 'kr-sync', 'kr-window', 'kr-model', 'kr-del', 'kr-acl', 'kr-inj', 'kr-set', 'kr-end'].entries()) { const h = await p.evaluateHandle(id => { const s = document.getElementById(id); return s.closest('.s3sp') || s }, id); await h.screenshot({ path: `${shots}/s${i}-${scheme}-${width}.png` }) }
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
