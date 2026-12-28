// The lesson in a browser: the three animations play by themselves in view, have one list item per step and stand still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 11 px, inside the drawing and not overlapping; the sliders against sums done here; the closed boxes open. usage: node lesson20/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test([...t.querySelectorAll('svg')].map(s => s.outerHTML).join('') + document.getElementById('yk-live').innerText)) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.yk-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b', 'c']) {
    await p.$eval('#yk-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#yk-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#yk-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#yk-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#yk-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#yk-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (!still) {
    const P = [.15, .4, .2, .25], fmt = v => String(+(v.toFixed(4))).replace(/^-0$/, '0').replace('-', '−');
    for (const g of [[1, 1, 1, 1], [-4, 4, -4, 4], [0, 0.5, 0, 0], [4, -4, 4, -4], [2, -1, 3, 1]]) { for (let i = 0; i < 4; i++) await p.$eval('#yk-g' + i, (e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })) }, g[i]);
      const m = P.reduce((a, x, i) => a + x * g[i], 0), text = await p.$eval('#yk-live-fig', e => e.textContent); P.forEach((x, i) => { if (!text.includes(fmt(x * (g[i] - m)))) say(`sliders ${g}: ${fmt(x * (g[i] - m))} missing in ${text}`) }); await audit('sliders ' + g) }
    await p.$$eval('#t-read details', d => d.forEach(x => { x.open = true })); await wait(200); await audit('all boxes open'); await p.$$eval('#t-read details', d => d.forEach(x => { x.open = false }));
    for (const id of ['t-adv', 't-more']) { await p.click(`button[data-t=${id}]`); await wait(400); const r = await p.evaluate(id => [document.documentElement.scrollWidth > innerWidth, /\bNaN\b|\bundefined\b/.test(document.getElementById(id).innerText), !document.getElementById('jsErr').hidden], id); if (r.some(Boolean)) say(id + ': ' + r); if (shots) await p.screenshot({ path: `${shots}/${id}-${scheme}-${width}.png`, fullPage: true }) }
    await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .card', e => e.map((x, i) => { x.dataset.k = i; return i }))) await (await p.$(`#t-read .card[data-k="${f}"]`)).screenshot({ path: `${shots}/card${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
