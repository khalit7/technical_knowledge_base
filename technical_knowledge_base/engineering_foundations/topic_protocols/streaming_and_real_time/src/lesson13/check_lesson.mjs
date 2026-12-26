// The lesson's figures in a browser: each of the two animations plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion; no errors, NaN, undefined,
// empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. The live box gives, for every single cut and every pair of cuts, what the Python readers give
// (lesson13/box.py), by calling its functions and, for some cuts, by tapping. usage: node lesson13/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2], box = JSON.parse(fs.readFileSync(here + '/out/box.json')); if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test(t.innerText + [...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.st-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b']) {
    await p.$eval('#st-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#st-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#st-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#st-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#st-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#st-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (!still) {
    const r = await p.evaluate(() => { const B = window.ST_BOX, ok = JSON.stringify(['The', ' blue', '']), one = []; let bad = 0, pairs = 0; for (let i = 1; i < B.n; i++) { one.push(B.wrong([i])); if (JSON.stringify(B.right([i])) !== ok) bad++; for (let k = i + 1; k < B.n; k++) { pairs++; if (JSON.stringify(B.right([i, k])) !== ok) bad++ } } return { one, bad, pairs, n: B.n } });
    if (r.bad || r.pairs !== box.pairs || r.n !== box.text.length) say(`live box, right reader: ${r.bad} wrong of ${r.pairs}`); if (JSON.stringify(r.one) !== JSON.stringify(box.one)) say('live box: the naive reader differs from Python');
    for (const [c, want] of [['48', 'all three'], ['34', 'crashed'], ['28', 'one event lost'], ['', 'No cut']]) { await p.$eval('#st-live', e => e.scrollIntoView({ block: 'center' })); await p.click(`#st-pre button[data-c="${c}"]`); const t = await p.$eval('#st-res', e => e.innerText); if (!t.includes(want)) say(`live box, ready-made ${c}: ${t}`); if (shots) await (await p.$('#st-live')).screenshot({ path: `${shots}/live${c}-${scheme}-${width}.png` }) }
    await p.click('#st-txt button[data-i="60"]'); await p.click('#st-txt button[data-i="120"]'); if ((await p.$$('#st-txt .cut')).length !== 2 || !(await p.$eval('#st-res', e => e.innerText)).includes('3 reads: 60 + 60 + 11')) say('live box: tapping'); await audit('live box');
    await p.click('button[data-t=t-adv]'); await wait(300); const adv = await p.evaluate(() => [document.documentElement.scrollWidth > innerWidth, [...document.querySelectorAll('#t-adv .svgbox, #t-adv .fw')].filter(e => !e.querySelector('svg')).map(e => e.id)]); if (adv[0]) say('Advanced: sideways'); if (adv[1].length) say('Advanced, empty: ' + adv[1]); await p.click('button[data-t=t-read]'); await wait(200)
  }
  if (shots && !still) for (const f of await p.$$eval('#t-read .st-fig', e => e.map(x => x.id).filter(x => !/st-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  await p.close();
}
{ const p = await b.newPage(); for (const [h, t] of [['rd-s5', 't-adv'], ['st-hold', 't-read'], ['t-more', 't-more']]) { await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(300); if (await p.$eval('#' + t, e => e.hidden)) problems.push('#' + h + ' does not open ' + t) } await p.close() }
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
