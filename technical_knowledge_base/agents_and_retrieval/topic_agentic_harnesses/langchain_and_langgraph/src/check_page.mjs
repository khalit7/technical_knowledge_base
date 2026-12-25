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
  for (const id of ['st-gap', 'st-node']) { await p.evaluate(id => document.getElementById(id + '-card').scrollIntoView({ block: 'center' }), id); await sleep(5200); const v = await val(id + '-ctl-s'); if (reduced ? v !== 0 : v < 1) probs.push(id + ': autoplay at ' + v) }
  await scan('start');
  if (!reduced) {
    for (const [id, last] of [['st-gap', 'The shop has two messages'], ['st-node', 'messages to the shop 1']]) { const hs = []; for (let i = 0; i < 6; i++) { await set(id + '-ctl-s', i); await scan(id + ' step ' + i); hs.push(await p.evaluate(id => Math.round(document.getElementById(id + '-card').getBoundingClientRect().height), id)); if ([2, 5].includes(i)) await card(id + '-card', id + i) } console.log('  heights', id, hs.join(' ')); if (Math.max(...hs) - Math.min(...hs) > 24) probs.push(id + ' jumps: ' + hs); want(await txt(id + '-card'), last, id + ' last step') }
    await p.click('#st-again-seg button[data-m=saved]'); want(await txt('st-again-cap'), '5 replies', 'again'); await scan('again saved'); await card('st-again', 'again-saved'); await p.click('#st-again-seg button[data-m=none]'); want(await txt('st-again-cap'), '8 replies', 'again');
    for (const [m, sent] of [['saved', '2 messages'], ['keyed', '1 message']]) { await p.click(`#st-kill-seg button[data-m=${m}]`); const n = await p.$$eval('#st-kill g[data-k]', g => g.length); if (n !== 16) probs.push('kill points ' + n); for (let i = 0; i < n; i++) { await p.evaluate(i => document.querySelectorAll('#st-kill g[data-k]')[i].onclick(), i); await scan(m + ' kill ' + i) } await p.evaluate(() => document.querySelector('#st-kill g[data-k="4:act"]').onclick()); want(await txt('st-kill'), 'The shop has ' + sent, m + ' step 4'); want(await txt('st-kill'), 'Done twice: message', m + ' step 4'); await card('st-kill', 'kill-' + m) }
    for (const id of ['st-five', 'st-night', 'st-graphfig', 'st-two']) { if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 300, id))) probs.push(id + ' empty'); await card(id, id) }
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    v0 = false; await p.click('button[data-t=t-adv]'); await sleep(400); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); await scan('advanced');
    const empty = await p.evaluate(() => ['flg-h-svg', 'flg-findings', 'flg-lc-pipe', 'flg-s-lists', 'flg-i-code'].filter(i => !document.getElementById(i).innerHTML.trim())); if (empty.length) probs.push('advanced, empty: ' + empty);
    await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true }); await p.click('button[data-t=t-more]'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
