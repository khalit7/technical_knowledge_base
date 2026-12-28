// The lesson in a browser: the three steppers play by themselves in view, have one list item per step and stand still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 11 px, inside the drawing and not overlapping; the live box against sums done here for every setting. usage: node lesson21/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bundefined\b|Infinity/.test(t.innerText) || /\bNaN\b|\bundefined\b|Infinity/.test([...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.qs-fig')) { const S = [...f.querySelectorAll('svg')]; if (!S.length) { out.push('empty ' + f.id); continue } for (const s of S) { const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) } }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  if (shots && !still) for (const id of ['race', 'w1', 'hero', 'p1', 'p2', 'live', 'm1', 'm2', 's1', 'q9']) await (await p.$('#qs-' + id)).screenshot({ path: `${shots}/${id}-${scheme}-${width}.png` });
  for (let i = 1; i < 3; i++) { await p.$eval(`#qs-race-seg button[data-m="${i}"]`, e => e.click()); await audit('race ' + (i + 1)); if (shots && !still) await (await p.$('#qs-fig-race2')).screenshot({ path: `${shots}/race${i + 1}-${scheme}-${width}.png` }) }
  for (const k of ['pin', 'ev', 'pool']) {
    await p.$eval('#qs-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#qs-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start'));
    if (still) continue; const n = await p.$eval(`#qs-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#qs-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#qs-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#qs-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) } }
  if (!still) for (const n of [1, 2, 3, 7, 10]) for (let c = 1; c <= 12; c++) for (let k = 1; k <= 12; k++) {
    // the schedule done here order by order: a copy waits for the copy before it and for the kernel two batches back, a kernel for the kernel before it and its own copy
    let ce = 0; const E = []; for (let i = 0; i < n; i++) { ce = Math.max(ce, i > 1 ? E[i - 2] : 0) + c; E.push(Math.max(i ? E[i - 1] : 0, ce) + k) }
    const r = await p.evaluate(v => { for (const [id, x] of v) { const e = document.getElementById(id); e.value = x; e.dispatchEvent(new Event('input')) } return document.getElementById('qs-lsay').textContent }, [['qs-lc', c], ['qs-lk', k], ['qs-lb', n]]), one = n * (c + k), two = E[n - 1];
    if (!r.includes(`= ${one}. Two`) || !r.includes(`= ${two}. Saved: ${one - two} µs`)) say(`live ${c} ${k} ${n}: ${r}`); if (c % 5 === 1 && k % 5 === 1) await audit(`live ${c} ${k} ${n}`) }
  await p.close() }
await b.close(); const u = [...new Set(problems)]; console.log(u.slice(0, 40).join('\n')); console.log(u.length ? u.length + ' problems' : 'ok'); process.exit(u.length ? 1 : 0);
