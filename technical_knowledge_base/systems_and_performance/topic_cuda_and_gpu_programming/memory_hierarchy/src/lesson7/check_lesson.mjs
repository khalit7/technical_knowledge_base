// The lesson in a browser: the steppers play by themselves in view, have one list item per step and stand still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 10.5 px (10 for the lane numbers of the live box), inside the drawing and not overlapping; the live box against the counts of the card (out/pattern.count.txt), all settings; the old widgets of the Advanced tab draw. usage: node lesson7/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const runs = fs.readFileSync(path.join(here, 'out/pattern.count.txt'), 'utf8').trim().split('\n').map(l => { const [, c, w, s] = l.split(' | ')[0].split(' ').map(Number); return { c, w, s, n: +l.match(/t_sectors\S* (\d+)/)[1] } });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async (where, tab = 't-read') => { const r = await p.evaluate(tab => { const out = [], t = document.getElementById(tab); if (/\bundefined\b|Infinity/.test(t.innerText) || /\bNaN\b|\bundefined\b|Infinity/.test([...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.rm-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < (f.id === 'rm-pieces' ? 10 : 10.5)) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }, tab); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['p', 't']) {
    await p.$eval('#rm-dr-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#rm-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start'));
    if (still) continue; const n = await p.$eval(`#rm-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#rm-sx-${k} li`, e => e.length); if (n !== li) say(`${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#rm-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#rm-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) } }
  if (!still) {
    for (const z of runs) { const v = await p.evaluate((c, w, s) => { for (const [i, x] of [['cols', c], ['wide', w], ['str', s]]) { const e = document.getElementById('rm-' + i); e.value = x; e.dispatchEvent(new Event('change')) } return [...document.querySelectorAll('#rm-res .v')].map(e => e.textContent) }, z.c, z.w, z.s);
      if (+v[0] !== z.n || +v[1] !== z.n || +v[2].replace(/,/g, '') !== 32 * z.n || !v[3].startsWith('128 ')) say(`live box ${z.c} ${z.w} ${z.s}: ${v}, counted ${z.n}`); await audit(`live box ${z.c} ${z.w} ${z.s}`) }
    if (shots) { await p.evaluate(() => { for (const [i, x] of [['cols', 1024], ['wide', 4], ['str', 2]]) { const e = document.getElementById('rm-' + i); e.value = x; e.dispatchEvent(new Event('change')) } }); await (await p.$('#rm-live')).screenshot({ path: `${shots}/live-${scheme}-${width}.png` }) }
    await p.click('button[data-t=t-adv]'); await wait(900); await audit('Advanced', 't-adv'); const empty = await p.evaluate(() => [...document.querySelectorAll('#t-adv .rd-chart,#t-adv .acc-chart,#t-adv .bars,#t-adv .stg-cv')].filter(e => e.offsetParent && !e.children.length).map(e => e.id)); if (empty.length) say('Advanced, empty: ' + empty);
    for (const q of ['t-sass', 't-more']) { await p.click(`button[data-t=${q}]`); await wait(300); await audit(q, q) } await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .card', e => e.map((x, i) => { x.dataset.k = i; return i }))) await (await p.$(`#t-read .card[data-k="${f}"]`)).screenshot({ path: `${shots}/card${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
