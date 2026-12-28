// The lesson in a browser: the two steppers play by themselves in view, have one list item per step and stand still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 11 px, inside the drawing and not overlapping; the live box against sums done here for every setting. usage: node lesson22/check_lesson.mjs [folder for screenshots]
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
      for (const f of t.querySelectorAll('.gr-fig')) { const S = [...f.querySelectorAll('svg')]; if (!S.length) { out.push('empty ' + f.id); continue } for (const s of S) { const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) } }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  if (shots && !still) for (const id of ['hero','q1','q2','q3','b2','live','e1','o1','p1','p2','n1']) await (await p.$('#gr-' + id)).screenshot({ path: `${shots}/${id}-${scheme}-${width}.png` });
  for (const k of ['rec', 'trap']) {
    await p.$eval('#gr-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#gr-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start'));
    if (still) continue; const n = await p.$eval(`#gr-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#gr-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#gr-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#gr-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) } }
  if (!still) for (const k of [1, 2, 65, 200]) for (const w of ['0.6', '2.85', '10', '100', '1000']) for (const o of ['1.4', '5.6']) {
    // the rule done here kernel by kernel: the next kernel starts when the pause is over and its order has been given
    let t = 0, ord = 0; for (let i = 0; i < k; i++) { ord += +o; t = Math.max(t + +w + 1.5, ord) } let g = 0; for (let i = 0; i < k; i++) g += +w + .2;
    const r = await p.evaluate(v => { for (const [id, x] of v) { const e = document.getElementById(id); e.value = x; e.dispatchEvent(new Event('input')) } return document.getElementById('gr-lsay').textContent }, [['gr-lk', k], ['gr-lw', w], ['gr-lp', o]]), m = [...r.matchAll(/ = ([\d,.]+) µs/g)].map(x => +x[1].replace(/,/g, ''));
    const slow = Math.max(t, k * +o); if (m.length !== 2 || Math.abs(m[0] - slow) > slow * .01 + +w + 1.6 || Math.abs(m[1] - g) > .51) say(`live ${k} ${w} ${o}: ${r} | here ${slow} ${g}`); await audit(`live ${k} ${w} ${o}`) }
  await p.close() }
await b.close(); const u = [...new Set(problems)]; console.log(u.slice(0, 40).join('\n')); console.log(u.length ? u.length + ' problems' : 'ok'); process.exit(u.length ? 1 : 0);
