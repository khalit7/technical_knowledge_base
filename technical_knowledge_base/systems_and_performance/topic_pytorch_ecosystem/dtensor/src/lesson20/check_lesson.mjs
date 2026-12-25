// The lesson's figures in a browser: each of the five animations plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson20/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.evaluate(() => localStorage.clear()); await p.reload(); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test(t.innerText + [...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.dt-fig')) { if (!f.querySelector('svg')) out.push('empty ' + f.id); for (const s of f.querySelectorAll('svg')) { const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) } }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b', 'd', 'c', 'e']) {
    await p.$eval('#dt-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#dt-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#dt-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#dt-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#dt-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#dt-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (shots && !still) for (const f of await p.$$eval('#t-read .dt-fig', e => e.map(x => x.id).filter(x => !/dt-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  // the parts taken over from lesson 18: tables filled, explorers react
  for (const [tab, act] of [['t-adv', async () => { await p.select('#dp-a', 'ZBVZeroBubble'); await p.click('#dpt-sp-seg [data-m=sp]'); await p.click('#dp-play') }], ['t-dpt-mesh', async () => { for (const k of await p.$$eval('#dm-lay button', e => e.map(x => x.dataset.m))) { await p.click(`#dm-lay [data-m=${k}]`); await p.click('#dm-grid [data-r="1"]'); if (!(await p.$eval('#dm-coll', e => e.rows.length > 2)) || !(await p.$eval('#dm-kv', e => /MB/.test(e.innerText)))) say('mesh ' + k + ' empty') } }]]) {
    await p.click(`#tabs [data-t=${tab}]`); await wait(300); await p.$$eval(`#${tab} details`, d => d.forEach(x => { x.open = true })); await act(); await wait(300);
    (await p.evaluate(t => { const e = document.getElementById(t), out = [...e.querySelectorAll('[id^=dpt-],[id^=dp-],[id^=dm-]')].filter(x => !/^(INPUT|SELECT)$/.test(x.tagName) && !x.innerHTML.trim() && x.id !== 'dm-foot').map(x => 'empty ' + x.id); if (/\bNaN\b|\bundefined\b/.test(e.innerText)) out.push(t + ' NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push(t + ' sideways'); return out }, tab)).forEach(say);
  }
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
