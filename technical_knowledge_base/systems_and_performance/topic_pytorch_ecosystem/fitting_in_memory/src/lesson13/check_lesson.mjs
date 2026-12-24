// The lesson's figures in a browser: both animations play by themselves in view, have one list item per step, step to their end, and stand still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson13/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test(t.innerText + [...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.fm-fig')) { if (!f.querySelector('svg')) out.push('empty ' + f.id); for (const s of f.querySelectorAll('svg')) { const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) } }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const q of ['a', 'b']) {
    await p.$eval('#fm-fig-' + q, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#fm-ctl-${q}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(q + (still ? ' moves by itself' : ' did not start'));
    if (still) continue;
    const n = await p.$eval(`#fm-ctl-${q}-s`, e => +e.max + 1), li = await p.$$eval(`#fm-sx-${q} li`, e => e.length); if (n !== li) say(`${q}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#fm-sx-${q} li:nth-child(${i + 1})`); await wait(450); await audit(q + ' step ' + (i + 1)); const [li2, fig] = await p.evaluate((q, i) => [document.querySelector(`#fm-sx-${q} li:nth-child(${i + 1})`).innerText, [...document.querySelectorAll(`#fm-dr-${q} text`)].map(t => t.textContent).find(t => / MB$/.test(t) && !/^MB/.test(t))], q, i); const v = fig.match(/([\d.]+) MB$/)[1]; if (!li2.includes(v) && !(q === 'a' && i === 1) && !(q === 'b' && i > 2)) say(`${q} step ${i + 1}: the figure says ${fig}, the list does not`); if (shots) await (await p.$('#fm-fig-' + q)).screenshot({ path: `${shots}/${q}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (!still) {
    if (width === 1400) { const g = JSON.parse(fs.readFileSync(path.join(here, 'card.json'))).grid || [], calc = JSON.parse(execFileSync('python3', ['-B', '-c', 'import json,sys;sys.path.insert(0,sys.argv[1]);import calc;print(json.dumps([calc.peak(*q) for q in json.loads(sys.argv[2])]))', here, JSON.stringify(g.map(q => [q.batch_size, q.block_size, q.d_model, q.n_layer, q.vocab_size, q.again]))])); const js = await p.evaluate(G => G.map(q => FMcalc({ B: q.batch_size, T: q.block_size, d: q.d_model, L: q.n_layer, V: q.vocab_size, ck: q.again })), g); js.forEach((v, i) => { if (Math.abs(v - calc[i]) > .01) say('the calculator differs from calc.py at ' + i) }) }
    await p.click('#tabs [data-t="t-lab"]'); await wait(300); for (const [k, v] of [['B', '64'], ['d', '1024'], ['V', '50257'], ['B', '1']]) { await p.select('#lab-' + k, v); await wait(80); const t = await p.$eval('#t-lab', e => e.innerText); if (/NaN|undefined/.test(t) || !/peak/.test(t)) say('lab ' + k) } if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say('lab: sideways scroll'); if (shots) await p.screenshot({ path: `${shots}/lab-${scheme}-${width}.png` }); await p.click('#tabs [data-t="t-read"]'); await wait(200);
    if (shots) for (const f of await p.$$eval('#t-read .fm-fig', e => e.map(x => x.id).filter(x => !/fm-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  }
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
