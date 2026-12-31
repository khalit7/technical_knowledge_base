// The lesson's figures in a browser: the animation plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson20/check_lesson.mjs [folder for screenshots]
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
      for (const f of t.querySelectorAll('.gd-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a']) {
    await p.$eval('#gd-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#gd-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#gd-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#gd-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#gd-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#gd-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (!still) {
    for (const t of ['t-adv', 't-more']) { await p.click(`button[data-t=${t}]`); await wait(500); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(t + ': sideways'); if (!await p.$eval('#jsErr', e => e.hidden)) say(t + ': error box') } await p.click('button[data-t=t-read]'); await wait(200) }
  if (width === 1400) { // the version checker: every combination gives a verdict; the examples of the text agree with it
    const r = await p.evaluate(() => { const ids = ['vc-drv', 'vc-rt', 'vc-gpu', 'vc-code', 'vc-compat'], S = ids.map(i => document.getElementById(i)), out = []; let n = 0;
      const set = v => { v.forEach((x, i) => { S[i].value = x; S[i].dispatchEvent(new Event('change')) }); return document.getElementById('vc-out').innerText };
      const rec = (k, v) => { if (k === S.length) { n++; const t = set(v); if (!/^(Runs|Does not run)/.test(t) || /undefined|null|NaN/.test(t)) out.push(v + ': ' + t); return } for (const o of [...S[k].options]) rec(k + 1, [...v, o.value]) }; rec(0, []);
      for (const [v, w] of [[['590', '12.6', 'consumer', 'sass', 'no'], 'Runs. Case 1'], [['590', '12.6', 'consumer', 'none', 'no'], 'Does not run. Case 1. The driver is new enough, but'], [['590', '13.2', 'consumer', 'sass', 'no'], 'Runs, with limits. Case 2'], [['590', '13.2', 'consumer', 'ptx', 'no'], 'Does not run. Case 2'], [['570', '13.2', 'consumer', 'sass', 'no'], 'Does not run. Case 3'], [['535', '12.8', 'consumer', 'sass', 'no'], 'Runs, with limits. Case 2'], [['570', '12.6', 'dc', 'sass', 'no'], 'Runs. Case 1'], [['570', '13.0', 'dc', 'sass', 'yes'], 'Runs. The package'], [['570', '13.5', 'dc', 'sass', 'yes'], 'Does not run. Remove the package'], [['590', '12.6', 'consumer', 'sass', 'yes'], 'Does not run. Remove the package'], [['590', '13.5', 'dc', 'sass', 'yes'], 'Does not run. Remove the package']]) if (!set(v).startsWith(w)) out.push(v + ' is not ' + w + ': ' + set(v));
      set(['590', '13.2', 'consumer', 'sass', 'no']); return [n, out] }); console.log('version checker combinations', r[0]); r[1].forEach(x => say(x)) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .gd-fig', e => e.map(x => x.id).filter(x => !/gd-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
