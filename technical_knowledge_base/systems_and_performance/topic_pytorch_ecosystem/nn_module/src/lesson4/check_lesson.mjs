// The lesson's figures in a browser: the animation plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion; every choice of "Try it" is opened;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson4/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test(t.innerText + [...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.mo-fig')) { if (!f.querySelector('svg')) out.push('empty ' + f.id); for (const s of f.querySelectorAll('svg')) { const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) } }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  await p.$eval('#mo-fig-a', e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval('#mo-ctl-a-p', e => e.textContent); if (/Pause/.test(t) === !!still) say(still ? 'moves by itself' : 'did not start');
  if (!still) {
    const n = await p.$eval('#mo-ctl-a-s', e => +e.max + 1), li = await p.$$eval('#mo-sx-a li', e => e.length); if (n !== li) say(`${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#mo-sx-a li:nth-child(${i + 1})`); await wait(450); await audit('step ' + (i + 1)); if (shots) await (await p.$('#mo-fig-a')).screenshot({ path: `${shots}/a${i + 1}-${scheme}-${width}.png` }) }
    const L = await p.evaluate(() => window.MOL.LAB);
    for (const k of Object.keys(L)) { await p.select('#mo-kind', k); if (await p.$$eval('#mo-lab-out p', e => e.some(x => x.textContent !== '?'))) say('try it shows the answer at once: ' + k); await p.click('#mo-show');
      const a = await p.$$eval('#mo-lab-out > div', e => e.map(x => x.className)), r = L[k], none = r.tensors === 0, want = [none ? 'none' : r.params.length ? 'yes' : 'bad', none ? 'none' : r.moves ? 'yes' : 'bad', none ? 'none' : r.state.length ? 'yes' : 'bad', r.switched === null ? 'none' : r.switched ? 'yes' : 'bad']; if (a.join() !== want.join()) say('try it: ' + k + ' ' + a);
      if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth || /NaN|undefined/.test(document.getElementById('mo-lab').innerText))) say('try it: ' + k) }
    if (shots) { await p.select('#mo-kind', '[nn.Linear(2, 2)]'); await p.click('#mo-show'); await (await p.$('#mo-lab')).screenshot({ path: `${shots}/lab-${scheme}-${width}.png` }) }
    if (shots) for (const f of await p.$$eval('#t-read .mo-fig', e => e.map(x => x.id).filter(x => !/mo-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  }
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
