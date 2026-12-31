// The lesson's figures in a browser: both animations plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson18/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test(t.innerText + [...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); const ids = [...document.querySelectorAll('[id]')].map(e => e.id), twice = ids.filter((x, i) => ids.indexOf(x) !== i); if (twice.length) out.push('id twice: ' + twice); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.cn-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b']) {
    await p.$eval('#lb-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#lb-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#lb-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#lb-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#lb-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#lb-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  // the live figures: every choice draws without a fault
  if (!still) {
    const seen = new Set(), ks = ['user', 'limits', 'files', 'network', 'time']; for (let g = 0; g < 32; g++) { const flip = (g ^ (g >> 1)) ^ ((g + 1) ^ ((g + 1) >> 1)); await wait(30); await audit('walls ' + g); seen.add(await p.$eval('#lb-live', e => e.innerHTML)); if (shots && g < 3) await (await p.$('#lb-live')).screenshot({ path: `${shots}/live${g}-${scheme}-${width}.png` }); if (g < 31) await p.click(`#lb-walls-ctl button[data-k="${ks[Math.log2(flip)]}"]`) }
    if (seen.size < 24) say('walls: only ' + seen.size + ' different drawings');
    if ((await p.$$eval('.lb-chips', e => e.map(x => x.querySelectorAll('span').length))).some(n => n !== 10)) say('chips missing');
    for (const t of ['t-adv', 't-more']) { await p.click(`button[data-t=${t}]`); await wait(500); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(t + ': sideways'); if (!await p.$eval('#jsErr', e => e.hidden)) say(t + ': error box') } await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .cn-fig', e => e.map(x => x.id).filter(x => !/lb-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
