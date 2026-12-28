// The lesson in a browser: the animation plays by itself in view, has one list item per step and stands still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 11 px, inside the drawing and not overlapping; the live box in every setting against sums done here and out/times.txt; the other tabs open without errors. usage: node lesson18/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const times = {}; for (const m of fs.readFileSync(path.join(here, 'out/times.txt'), 'utf8').matchAll(/^softmax (\d+) \| Triton, (\d+) rows? \| ([\d.]+)$/gm)) (times[m[1] + ' ' + m[2]] ??= []).push(+m[3]);
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test([...t.querySelectorAll('svg')].map(s => s.outerHTML).join('') + document.getElementById('tt-try').innerText)) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.tt-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  if (width === 1400) { if ((await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns') }
  for (const k of ['a']) {
    await p.$eval('#tt-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#tt-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#tt-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#tt-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#tt-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#tt-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (!still) {
    for (const [ni, n] of [2097152, 2048].entries()) for (const [qi, q] of [1, 2, 4, 8, 16, 32, 64].entries()) {
      await p.select('#tt-n', String(ni)); await p.select('#tt-q', String(qi));
      const text = await p.$eval('#tt-big', e => e.innerText), f = v => v >= 100 ? Math.round(v).toLocaleString('en-US') : v >= .1 ? v.toFixed(1) : 'under 0.1', t = times[n + ' ' + q].sort((x, y) => x - y)[1];
      for (const v of [(n / q).toLocaleString('en-US'), f(n / q / 2180), f(n * 512 / 1.7e6), f(t)]) if (!text.includes(v)) say(`live ${n} ${q}: ${v} missing in ${text}`);
      if (shots && (q === 1 || q === 8)) await (await p.$('.tt-live')).screenshot({ path: `${shots}/live-${n}-${q}-${scheme}-${width}.png` }) }
    await audit('live');
    for (const id of ['t-adv', 't-ir', 't-cfg', 't-more']) { await p.click(`button[data-t=${id}]`); await wait(600); const r = await p.evaluate(id => { const t = document.getElementById(id); return [document.documentElement.scrollWidth > innerWidth, [...t.querySelectorAll('.tgviz')].filter(x => x.offsetParent && !x.innerHTML.trim()).map(x => x.id).join(), /\bNaN\b|\bundefined\b/.test(t.innerText), !document.getElementById('jsErr').hidden] }, id); if (r[0]) say(id + ': sideways'); if (r[1]) say(id + ': empty ' + r[1]); if (r[2] || r[3]) say(id + ': error'); if (shots) await p.screenshot({ path: `${shots}/${id}-${scheme}-${width}.png`, fullPage: true }) }
    await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .card', e => e.map((x, i) => { x.dataset.k = i; return i }))) await (await p.$(`#t-read .card[data-k="${f}"]`)).screenshot({ path: `${shots}/card${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
