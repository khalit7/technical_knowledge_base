// The lesson's figures in a browser: each of the two animations plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// every slider and button works; every question of "Grade it yourself" can be answered; the stage of Advanced A1 steps to its end;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson3/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.$eval('button[data-t=t-read]', e => e.click()); await wait(400);
  const shot = async (sel, name) => { if (shots && !still) await (await p.$(sel)).screenshot({ path: `${shots}/${name}-${scheme}-${width}.png` }) };
  const audit = async (where, tab = 't-read') => { const r = await p.evaluate(tab => { const out = [], t = document.getElementById(tab); if (/\bNaN\b|\bundefined\b|Infinity/.test(t.innerText + [...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.pr-fig')) { const s = f.querySelector('svg'); if (!s) { if (f.querySelector('.bmw-c')) continue; out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }, tab); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b']) {
    await p.$eval('#kx-dr-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#kx-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#kx-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#kx-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#kx-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); await shot('#kx-fig-' + k, k + (i + 1)) }
  }
  if (!still) {
    for (const v of [0, 35, 100]) for (const m of [2, 4, 10]) { await p.$eval('#kx-g-k', (e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })) }, v); await p.click(`#kx-g-n button[data-m="${m}"]`); await audit(`guess ${v} ${m}`);
      const s = await p.$eval('#kx-guess', e => e.textContent), want = v + (100 - v) / m, got = +/score: ([\d.]+)%/.exec(s)[1]; if (Math.abs(want - got) > .051) say(`guess ${v} ${m}: ${got}, not ${want}`) }
    for (const [sel, m] of [['#kx-r-m', 'free'], ['#kx-s-m', '1']]) { await p.click(`${sel} button[data-m="${m}"]`); await audit(sel + ' ' + m) }
    if (await p.$$eval('#kx-space li.on', e => e.map(x => x.textContent).join()) !== 'J. space7.00') say('the space is not marked'); await shot('#kx-read', 'readfree'); await shot('#kx-space', 'space');
    await p.$eval('button[data-t=t-grade]', e => e.click()); await wait(300); const q = await p.$$eval('#gr-items .it', e => e.length); if (q !== 7) say(q + ' questions to grade'); await p.$$eval('#gr-items .it', e => e.forEach(x => x.querySelector('.opts button').click())); await wait(200); if (!/7 of 7/.test(await p.$eval('#gr-card', e => e.textContent))) say('the scorecard does not count'); await audit('grade', 't-grade');
    await p.$eval('button[data-t=t-adv]', e => e.click()); await wait(500); await p.$eval('#stg-gr', e => e.scrollIntoView({ block: 'center' })); await wait(900); const L = await p.$$('#sx-gr li'); for (const l of L) { await l.evaluate(e => e.click()); await wait(700) } await audit('advanced', 't-adv'); await p.$eval("#sx-gr li:nth-child(2)", e => e.click()); await wait(1800); await shot('#stg-gr', 'stage');
    await p.$eval('button[data-t=t-more]', e => e.click()); await wait(300); await audit('more', 't-more'); await p.$eval('button[data-t=t-read]', e => e.click()); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .pr-fig', e => e.map(x => x.id).filter(x => !/kx-dr/.test(x)))) await shot('#' + f, f);
  if (shots && !still && width !== 920) for (const t of ['t-read', 't-adv', 't-grade']) { await p.$eval(`button[data-t=${t}]`, e => e.click()); await wait(500); await (await p.$('#' + t)).screenshot({ path: `${shots}/tab-${t}-${scheme}-${width}.png` }) }
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
