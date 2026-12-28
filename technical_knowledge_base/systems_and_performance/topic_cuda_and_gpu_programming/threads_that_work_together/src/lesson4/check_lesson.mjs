// The lesson in a browser: the two animations play by themselves in view, have one list item per step and stand still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 11 px, inside the drawing and not overlapping; the live box against orders.py (out/orders.txt): every possible order of every way is clicked through in its own code, and one of each on the page. usage: node lesson4/check_lesson.mjs [folder for screenshots]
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
      for (const f of t.querySelectorAll('.ag-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await p.$eval('#ag-break', e => { e.open = true }); await wait(200); await audit('at load');
  if (width === 1400) { if ((await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns') }
  for (const k of ['a', 'b', 'c']) {
    await p.$eval('#ag-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#ag-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#ag-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#ag-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#ag-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#ag-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  if (!still) {
    const seen = await p.evaluate(() => Object.fromEntries(['plain', 'atomic', 'nobarrier', 'barrier'].map(w => { const c = {}; let k = 0; (function go(s) { const m = AGB.may(s); if (!m.length) { k++; c[s.mem[0]] = (c[s.mem[0]] || 0) + 1; return } m.forEach(t => go(AGB.step(s, t))) })(AGB.start(w)); const v = Object.keys(c).map(Number); return [w, [k, c[42] || 0, Math.min(...v), Math.max(...v)].join(' ')] })));
    for (const [w, want] of Object.entries({ plain: '2520 24 3 42', atomic: '24 24 42 42', nobarrier: '420 80 22 130', barrier: '48 48 42 42' })) if (seen[w] !== want) say(`live box ${w}: ${seen[w]}, orders.py: ${want}`);
    // on the page: always the first or always the last thread that may go
    for (const w of ['plain', 'atomic', 'nobarrier', 'barrier']) for (const last of [0, 1]) { await p.$eval(`#ag-way button[data-m=${w}]`, e => e.click()); for (let i = 0; i < 12; i++) { const bs = await p.$$('#ag-go button:not([disabled])'); if (!bs.length) break; await bs[last ? bs.length - 1 : 0].evaluate(e => e.click()); await audit(`live ${w} ${i}`); if (shots && i === 3 && !last) await (await p.$('#ag-live')).screenshot({ path: `${shots}/live-${w}-mid-${scheme}-${width}.png` }) } const t = await p.$eval('#ag-say', e => e.innerText); if (!/End: /.test(t) || (/atomic|^barrier/.test(w) && !/42, right/.test(t))) say(`live ${w}: ${t}`); if (shots) await (await p.$('#ag-live')).screenshot({ path: `${shots}/live-${w}-${last}-${scheme}-${width}.png` }) }
    await p.$eval("#ag-rand", e => e.click()); await wait(8500); if (!/End: 42, right/.test(await p.$eval('#ag-say', e => e.innerText))) say('random order did not end');
    for (const id of ['t-adv', 't-more']) { await p.click(`button[data-t=${id}]`); await wait(500); const r = await p.evaluate(id => { const t = document.getElementById(id), e = [...t.querySelectorAll('.rd-fig,.pl-fig')].filter(x => x.offsetParent && !x.innerHTML.trim()).map(x => x.id); return [document.documentElement.scrollWidth > innerWidth, e.join(), /\bNaN\b|\bundefined\b(?! behaviour)/.test(t.innerText), !document.getElementById('jsErr').hidden] }, id); if (r[0]) say(id + ': sideways'); if (r[1]) say(id + ': empty ' + r[1]); if (r[2] || r[3]) say(id + ': error') }
    await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .card', e => e.map((x, i) => { x.dataset.k = i; return i }))) await (await p.$(`#t-read .card[data-k="${f}"]`)).screenshot({ path: `${shots}/card${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
