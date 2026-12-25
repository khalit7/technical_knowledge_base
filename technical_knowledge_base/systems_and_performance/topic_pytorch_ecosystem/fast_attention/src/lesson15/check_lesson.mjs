// The lesson's figures in a browser: each of the two animations plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson15/check_lesson.mjs [folder for screenshots]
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
      for (const f of t.querySelectorAll('.fa-fig')) { if (!f.querySelector('svg')) out.push('empty ' + f.id); for (const s of f.querySelectorAll('svg')) { const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) } }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b']) {
    await p.$eval('#fa-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#fa-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#fa-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#fa-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#fa-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#fa-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (shots && !still) for (const f of await p.$$eval('#t-read .fa-fig', e => e.map(x => x.id).filter(x => !/fa-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  if (!still) {                          // the tile card in Advanced: never plays by itself, counts as PyTorch does, for every rule, window and kernel
    await p.$eval('[data-t=t-adv]', e => e.click()); await wait(300); await p.$eval('#fa-tc-card', e => e.scrollIntoView({ block: 'center' })); await wait(700); if (/Pause/.test(await p.$eval('#fa-tc-ctl-p', e => e.textContent))) say('tile card plays by itself');
    for (const T of ['256', '1024', '4096']) for (const r of ['causal', 'near', 'texts', 'beginning']) { await p.click(`#fa-tc-T [data-m="${T}"]`); await p.click(`#fa-tc-rule [data-m=${r}]`);
      for (const m of ['tensor', 'flex']) { await p.click(`#fa-tc-mode [data-m=${m}]`); const [c, n, x] = await p.evaluate(() => ['check', 'n', 'cap'].map(k => document.getElementById('fa-tc-' + k).innerText)); if (!/^Same counts/.test(c) || /NaN|undefined/.test(c + n + x)) say(`tile card ${T} ${r} ${m}: ${c}`) } }
    await p.click('#fa-tc-mode [data-m=tensor]'); await p.click('#fa-tc-T [data-m="1024"]'); await p.click('#fa-tc-rule [data-m=texts]'); await p.click('#fa-tc-ctl-p'); await wait(900); await p.click('#fa-tc-ctl-p'); if (/ 0 of | 64 of /.test(await p.$eval('#fa-tc-cap', e => e.innerText))) say('tile card does not play');
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say('Advanced: sideways scroll'); if (shots) await (await p.$('#fa-tc-card')).screenshot({ path: `${shots}/tiles-${scheme}-${width}.png` });
    await p.$eval('[data-t=t-read]', e => e.click()); await wait(200);   // the page remembers the open tab for the next visit
  }
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
