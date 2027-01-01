// The lesson's figures in a browser: the animation plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson5/check_lesson.mjs [folder for screenshots]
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
      for (const f of t.querySelectorAll('.pr-fig')) { const s = f.querySelector('svg'); if (!s) { if (f.querySelector('.bmw-c')) continue; out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'g']) {
    await p.$eval('#px-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#px-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#px-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#px-sx-${k === 'a' ? 'b' : k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#px-sx-${k === 'a' ? 'b' : k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#px-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (!still) {
    // the tools: the right rule, the game, the calculator, the solver
    await p.$eval('#px-fig-a', e => e.scrollIntoView({ block: 'center' })); await p.click('#px-a-rule button[data-m=a]'); await wait(200); await p.click('#px-sx-a li:nth-child(5)'); await wait(300); if (!/81 of 81/.test(await p.$eval('#px-dr-a', e => e.textContent))) say('rule A does not reach 81'); await audit('rule A');
    const g = await p.evaluate(() => { const G = PX_GAME, a = G.replay(18), d = G.direct(); return [a.n, a.won, G.replay(10).open, G.replay(11).open, String(G.replay(7).p) === String(G.replay(6).p), d.n, d.won] }); if (JSON.stringify(g) !== '[18,true,false,true,true,11,true]') say('game: ' + g);
    await p.$$eval('#t-read details', d => d.forEach(x => x.open = true)); await wait(400); await audit('all open');
    for (const [m, v] of [['hand', '77.5%'], ['two', '25.0%'], ['stop', '28.6%'], ['fast', '100.0%']]) { await p.click(`#px-rh-pre button[data-m=${m}]`); if (!(await p.$eval('#px-rh-out', e => e.textContent)).includes('game: ' + v)) say('calculator ' + m + ': ' + await p.$eval('#px-rh-out', e => e.textContent)) }
    for (let i = 0; i < 5; i++) await p.evaluate(i => document.querySelectorAll('#px-sv-task button')[i].click(), i), await wait(60), await audit('solver ' + (i + 1));
    await p.evaluate(() => { document.querySelectorAll('#px-sv-task button')[1].click() }); const sol = await p.evaluate(() => PXD.tasks.find(t => t.id === '3c9b0459').test[0].output);
    for (let i = 0; i < sol.length; i++) for (let j = 0; j < sol[0].length; j++) { await p.click(`#px-sv-pal button[data-c="${sol[i][j]}"]`); const q = await p.$eval('#px-sv-ed', e => { e.scrollIntoView({ block: 'center' }); const r = e.firstChild.getBoundingClientRect(); return [r.left, r.top, r.width, r.height] }); await p.mouse.click(q[0] + (j + .5) * q[2] / sol[0].length, q[1] + (i + .5) * q[3] / sol.length) }
    await p.click('#px-sv-sub'); if (!/Right on try 1/.test(await p.$eval('#px-sv-res', e => e.textContent))) say('solver: ' + await p.$eval('#px-sv-res', e => e.textContent));
    for (let i = 0; i < 4; i++) await p.click(`#px-pl-k button[data-k="${i}"]`); if (!/Moves: 4/.test(await p.$eval('#px-pl-s', e => e.textContent))) say('playing does not count');
    if (shots) for (const f of ['px-solver', 'px-play', 'px-rh-det']) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
    for (const t of ['t-adv', 't-more']) { await p.click(`button[data-t=${t}]`); await wait(500); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(t + ': sideways'); if (!await p.$eval('#jsErr', e => e.hidden)) say(t + ': error box') } await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .pr-fig', e => e.map(x => x.id).filter(x => !/px-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
