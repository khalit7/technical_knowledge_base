// The lesson in a browser: the two animations play by themselves in view, have one list item per step and stand still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 11 px, inside the drawing and not overlapping; the live box in every setting against sums done here and out/chain.txt; the Kernel lab's data equal to the root's file. usage: node lesson13/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const root = JSON.stringify(JSON.parse(fs.readFileSync(path.resolve(here, '../../../src/lab/out/data.json'), 'utf8')));
const chain = {}; for (const m of fs.readFileSync(path.join(here, 'out/chain.txt'), 'utf8').matchAll(/^(\d+) numbers, (\d) kernels \| apart ([\d.]+) \| joined ([\d.]+) \| joined, all written ([\d.]+)/gm)) (chain[m[1] + ' ' + m[2]] ??= []).push(m.slice(3).map(Number));
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  if (JSON.stringify(await p.evaluate(() => LABD)) !== root) say('the lab data are not the root\'s data.json');
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test([...t.querySelectorAll('svg')].map(s => s.outerHTML).join('') + document.getElementById('fu-try').innerText)) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.fu-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  if (width === 1400) { if ((await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns') }
  for (const k of ['a', 'b']) {
    await p.$eval('#fu-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#fu-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#fu-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#fu-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#fu-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#fu-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (!still) {
    for (const [ni, n] of [131072, 16777216, 268435456].entries()) for (let k = 2; k <= 6; k++) for (const keep of [false, true]) {
      await p.select('#fu-n', String(ni)); await p.select('#fu-k', String(k - 2)); if (await p.$eval('#fu-keep', e => e.checked) !== keep) await p.$eval('#fu-keep', e => e.click());
      const text = await p.$eval('#fu-big', e => e.innerText), mid = i => chain[n + ' ' + k].map(r => r[i]).sort((x, y) => x - y)[1], f = v => v >= 100 ? Math.round(v).toLocaleString('en-US') : v.toFixed(1), one = keep ? k + 1 : 2, us = t => ni === 2 ? f(t * n * 4 / 1.7e6) : f(t * n * 4 / 7e6);
      for (const v of [`${2 * k} → ${one}`, `${f(mid(0))} → ${f(mid(keep ? 2 : 1))}`, us(2 * k), us(one)]) if (!text.includes(v)) say(`live ${n} ${k} ${keep}: ${v} missing in ${text}`);
      if (shots && k === 6) await (await p.$('.fu-live')).screenshot({ path: `${shots}/live-${ni}-${keep}-${scheme}-${width}.png` }) }
    await audit('live');
    for (const id of ['t-adv', 't-lab', 't-more']) { await p.click(`button[data-t=${id}]`); await wait(600); const r = await p.evaluate(id => { const t = document.getElementById(id); return [document.documentElement.scrollWidth > innerWidth, [...t.querySelectorAll('.lab-plot')].filter(x => x.offsetParent && !x.innerHTML.trim()).map(x => x.id).join(), /\bNaN\b|\bundefined\b/.test(t.innerText), !document.getElementById('jsErr').hidden] }, id); if (r[0]) say(id + ': sideways'); if (r[1]) say(id + ': empty ' + r[1]); if (r[2] || r[3]) say(id + ': error'); if (shots) await p.screenshot({ path: `${shots}/${id}-${scheme}-${width}.png`, fullPage: true }) }
    await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .card', e => e.map((x, i) => { x.dataset.k = i; return i }))) await (await p.$(`#t-read .card[data-k="${f}"]`)).screenshot({ path: `${shots}/card${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
