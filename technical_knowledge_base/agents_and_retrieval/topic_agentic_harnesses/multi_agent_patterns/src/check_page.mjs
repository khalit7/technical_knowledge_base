// The lesson's own parts in a browser at 1400 and 920 px light, 390 px dark, and 1400 under reduced motion: every step of its three players, page errors, bad text, sideways scroll, small or cut SVG text, autoplay, links into Advanced. The older page and labs: check_stages.mjs. Usage, from the repo root: node <this file> <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const PLAY = [['sa-two', 4, 'first agent', 'thrown away'], ['sa-one', 3, 'writer 1', 'opinion'], ['sa-hand', 4, 'refused', 'one answer']];
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'], executablePath: process.env.CHROME_PATH || undefined }); let problems = 0;
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/^Fetch API cannot load file:\/\/\S*\/kb_index\.json\. URL scheme "file" is not supported\.$/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const set = (id, v) => p.evaluate((id, v) => { const s = document.getElementById(id); s.value = v; s.dispatchEvent(new Event('input')) }, id, v), val = id => p.evaluate(id => +document.getElementById(id).value, id), txt = id => p.evaluate(id => document.getElementById(id).textContent.replace(/\s+/g, ' '), id);
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: [...v.querySelectorAll('svg text')].filter(x => { const q = x.getBoundingClientRect(), o = x.ownerSVGElement; return q.width && parseFloat(getComputedStyle(x).fontSize) * (o.getBoundingClientRect().width / (o.viewBox.baseVal.width || 1e9)) < 9.9 }).length, out: [...v.querySelectorAll('svg text')].filter(x => { const q = x.getBoundingClientRect(), o = x.ownerSVGElement.getBoundingClientRect(); return q.width && (q.right > o.right + 2 || q.left < o.left - 2) }).map(x => x.textContent) } });
    if (/\bNaN\b|\bundefined\b|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small && tag !== 't-audit' && tag !== 'advanced') probs.push(tag + ' small svg text ' + r.small); if (r.out.length) probs.push(tag + ' svg text cut: ' + r.out.slice(0, 3)) };
  for (const [k, n, first, last] of PLAY) {
    await p.evaluate(k => document.getElementById(k + '-card').scrollIntoView({ block: 'center' }), k); await sleep(7200); const v = await val(k + '-ctl-s'); if (reduced ? v !== 0 : v < 1) probs.push(k + ': autoplay at ' + v);
    const hs = []; for (let i = 0; i < n; i++) { await set(k + '-ctl-s', i); await sleep(60); const t = await txt(k + '-fig'); if (i === 0 && !t.includes(first) || i === n - 1 && !t.includes(last)) probs.push(`${k} step ${i}: "${t.slice(0, 120)}"`); await scan(k + i); hs.push(await p.evaluate(k => Math.round(document.getElementById(k + '-card').getBoundingClientRect().height), k)); if (!reduced && width !== 920) await (await p.$('#' + k + '-card')).screenshot({ path: `${shots}/${k}-${i}-${width}.png` }) } console.log('  heights', k, hs.join(' '));
  }
  if (!reduced) {
    for (const id of await p.$$eval('[id^=sa-][id$=-bars]', x => x.map(e => e.id))) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 300, id))) probs.push(id + ' empty');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    if (width === 1400) { for (const w of [820, 920, 1024, 1180, 1400]) { await p.setViewport({ width: w, height: 900 }); await sleep(250); const x = await p.evaluate(() => [...document.querySelectorAll('#t-read pre')].filter(e => e.clientWidth && e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.slice(0, 40) + ' ' + e.scrollWidth + '>' + e.clientWidth)); if (x.length) probs.push('wide code at ' + w + ': ' + x.join(' | ')) } await p.setViewport({ width, height: 900 }); await sleep(250) }
    await p.click('button[data-t=t-adv]'); await sleep(400); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); await sleep(200); await scan('advanced'); await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, clip: { x: 0, y: 0, width, height: 7000 }, captureBeyondViewport: true });
    for (const t of ['t-audit', 't-more']) { await p.click(`button[data-t=${t}]`); await sleep(300); await scan(t) }
    await p.goto('file://' + page + '#rs7'); await p.reload(); await sleep(600); if (!(await p.evaluate(() => { const t = document.getElementById('t-adv'), r = document.getElementById('rs7').getBoundingClientRect(); return !t.hidden && r.top > -200 && r.top < 900 }))) probs.push('#rs7 does not open Advanced');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
