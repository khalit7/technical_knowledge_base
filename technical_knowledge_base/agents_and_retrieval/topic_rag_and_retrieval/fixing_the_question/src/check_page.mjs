// Lesson 12's Reading and Advanced tabs in a browser at 390 px dark, 920 px and 1400 px light: every step, page errors, bad text, sideways scroll, small SVG text,
// one step-list item per step, autoplay in view, nothing moving under reduced motion.   Usage: node check_page.mjs <folder for screenshots>
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../html_utils/package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms)), b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }); let problems = 0;
const ANIM = [['fq-cv', 'fq-cvk', 5, 'sx-fqcv', '26 March 1973'], ['fq-sp', 'fq-spk', 4, 'sx-fqsp', 'among the six'], ['fq-hy', 'fq-hyk', 5, 'sx-fqhy', 'real abstracts only']], FIGS = ['fq-f0', 'fq-f1', 'fq-f1b', 'fq-cvf', 'fq-f2', 'fq-f3', 'fq-spf', 'fq-hyf', 'fq-f5', 'fq-f6', 'fq-f7', 'fq-f8'];
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.goto('file://' + page); await p.click('button[data-t=t-read]'); await sleep(500); if (probs.length) { console.log(probs); process.exit(1) }
  const val = k => p.evaluate(k => +document.getElementById(k + '-s').value, k), set = (k, v) => p.evaluate((k, v) => { const s = document.getElementById(k + '-s'); s.value = v; s.dispatchEvent(new Event('input')) }, k, v);
  const scan = async tag => { const r = await p.evaluate(() => { const v = document.getElementById('t-read'); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: [...v.querySelectorAll('svg text')].filter(x => x.getBoundingClientRect().width && parseFloat(getComputedStyle(x).fontSize) < 10.5).length, box: !document.getElementById('jsErr').hidden } });
    if (/\bNaN\b|\bundefined\b|Infinity|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small); if (r.box) probs.push(tag + ' error box') };
  const empty = await p.evaluate(F => F.filter(i => document.getElementById(i).getBoundingClientRect().height < 30), FIGS); if (empty.length) { probs.push('empty figures ' + empty) }
  if (width === 1400) for (const [c, k] of ANIM) { await p.evaluate(c => document.getElementById(c).scrollIntoView({ block: 'center' }), c); await sleep(7000); const v = await val(k); if (reduced ? v !== 0 : v < 1) probs.push(c + (reduced ? ' moves under reduced motion' : ' does not play in view') + ' at ' + v) }
  if (!reduced) {
    for (const [c, k, n, list, end] of ANIM) { const [li, max] = await p.evaluate((l, k) => [document.getElementById(l).children.length, +document.getElementById(k + '-s').max], list, k); if (li !== n || max !== n - 1) probs.push(`${c}: ${li} items, ${max + 1} steps`); const hs = [];
      for (let i = 0; i < n; i++) { await set(k, i); await scan(c + ' ' + i); hs.push(await p.evaluate(c => Math.round(document.getElementById(c).getBoundingClientRect().height), c)); if (i === 2 || i === n - 1) await (await p.$('#' + c)).screenshot({ path: `${shots}/${c}-${i}-${scheme}-${width}.png` }) }
      if (Math.max(...hs) - Math.min(...hs) > 2) probs.push(`${c} height changes ${hs.join(' ')}`); if (!(await p.evaluate(c => document.getElementById(c).innerText.replace(/\s+/g, ' '), c)).includes(end)) probs.push(c + ' ends without ' + end) }
    await p.evaluate(() => scrollTo(0, 0)); const H = await p.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0, i = 0; y < H; y += 2400, i++) await p.screenshot({ path: `${shots}/read-${scheme}-${width}-${String(i).padStart(2, '0')}.png`, clip: { x: 0, y, width, height: Math.min(2400, H - y) }, captureBeyondViewport: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open') }
  if (!reduced && width !== 920) { await p.evaluate(() => { for (const b of document.getElementById('fq-f7m').children) { b.click(); if (!/of 281 papers/.test(document.getElementById('fq-f7').innerText)) throw Error('filter figure ' + b.dataset.m) } });
    await p.click('button[data-t=t-adv]'); await sleep(200); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); const a = await p.evaluate(() => { const x = document.getElementById('t-adv'); return [/\bNaN\b|\bundefined\b|nan\b/.test(x.innerText), document.documentElement.scrollWidth - document.documentElement.clientWidth] }); if (a[0]) probs.push('Advanced: bad text'); if (a[1] > 1) probs.push('Advanced: sideways ' + a[1]);
    await (await p.$('#t-adv')).screenshot({ path: `${shots}/adv-${scheme}-${width}.png` }) }
  console.log(scheme, width, reduced ? 'reduced' : '', probs.length ? probs : 'ok'); problems += probs.length; await p.close();
}
await b.close(); console.log(problems ? problems + ' problems' : 'all ok'); process.exit(problems ? 1 : 0);
