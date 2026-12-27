// The lesson in a browser: the two animations play by themselves in view, have one list item per step and stand still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 11 px, inside the drawing and not overlapping; every button of the choosers; the live box's rule and its text against the launches of out/grid.txt. usage: node lesson2/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const grid = fs.readFileSync(path.join(here, 'out/grid.txt'), 'utf8').trim().split('\n').slice(1).map(l => l.split(' ').slice(0, 9).map(Number));
const rect = fs.readFileSync(path.join(here, 'out/small.txt'), 'utf8').split('== rectangle\n')[1].split('\n== ')[0].trim().split('\n').map(l => l.split(' ').map(Number));
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test(t.innerText + [...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.fk-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].filter(x => x.textContent).map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b']) {
    await p.$eval('#wt-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#wt-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#wt-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#wt-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#wt-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#wt-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (!still) {
    for (const id of ['wt-tseg', 'wt-iseg', 'wt-pre', 'wt-S']) { const n = await p.$$eval(`#${id} button`, e => e.length); for (let i = 1; i <= n; i++) { await p.$eval(`#${id} button:nth-child(${i})`, e => e.click()); await audit(id + ' ' + i) } }
    // the rule: every pair of table and thread block that was launched
    for (const [R, C, br, bc, gr, gc, threads, work, bad] of grid) { const v = await p.evaluate((...a) => WTR(...a, 0, 0), R, C, br, bc); if (v.gr !== gr || v.gc !== gc || v.threads !== threads || v.threads - v.idle !== work || v.bad !== bad) say(`rule ${R} x ${C} in ${br} x ${bc}`) }
    // and every thread of the 3 x 6 table: who owns the cell, which strangers come
    for (const [gy, gx, ty, tx, row, col, place] of rect) { if (row < 3 && col < 6) { const v = await p.evaluate((r, c) => WTR(3, 6, 2, 4, r, c), row, col); if ([v.by, v.bx, v.ty, v.tx, v.place].join() !== [gy, gx, ty, tx, place].join()) say(`cell ${row} ${col}`); const s = rect.filter(q => q[6] === place && !(q[4] === row && q[5] === col) && q[6] < 18).map(q => q[4] + ',' + q[5]).join(); if (s !== v.who.map(q => q.join()).join()) say(`strangers of ${row} ${col}`) } }
    const type = async (R, C, S, r, c) => { await p.evaluate((R, C, S, r, c) => { const f = (k, v) => { const e = document.getElementById('wt-' + k); e.value = v; e.dispatchEvent(new Event('input')) }; f('r', 0); f('c', 0); f('R', R); f('C', C); document.querySelector(`#wt-S button[data-m="${S}"]`).click(); f('r', r); f('c', c) }, R, C, S, r, c) };
    for (const [R, C, S, r, c, want] of [[64, 43, '16,16', 1, 0, ['0 across, 0 down', '0 across, 1 down', '320 without work', '315 strangers', 'row 0, column 43']], [1, 1000, '1,256', 0, 999, ['3 across, 0 down', '231 across, 0 down', '24 without work', 'no harm here']], [512, 1024, '8,32', 511, 1023, ['31 across, 63 down', '31 across, 7 down', '524,287']], [10, 3, '1,256', 9, 2, ['0 across, 9 down', '29']], [1, 1, '16,16', 0, 0, ['255 without work']], [3, 6, '2,4', 2, 1, ['4 strangers', 'row 1, column 7']]]) { await type(R, C, S, r, c); await audit(`live ${R} ${C} ${S}`); const t = await p.$eval('#wt-res', e => e.innerText); want.forEach(w => t.includes(w) || say(`live ${R} ${C} ${S}: no "${w}"`)); if (shots) await (await p.$('#wt-live')).screenshot({ path: `${shots}/live-${R}-${C}-${scheme}-${width}.png` }) }
    await p.click('button[data-t=t-more]'); await wait(200); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say('t-more: sideways'); await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .card', e => e.map((x, i) => { x.dataset.k = i; return i }))) await (await p.$(`#t-read .card[data-k="${f}"]`)).screenshot({ path: `${shots}/card${String(f).padStart(2, 0)}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
