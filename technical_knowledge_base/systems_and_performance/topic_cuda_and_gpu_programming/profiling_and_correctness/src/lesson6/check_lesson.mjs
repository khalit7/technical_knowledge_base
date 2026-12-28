// The lesson in a browser: the stepper plays by itself in view, has one list item per step and stands still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 11 px, inside the drawing and not overlapping; the live box against sums done here, all buttons and both sliders. usage: node lesson6/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400); await p.$eval('#mk-roofbox', e => { e.open = true }); await wait(200);
  const audit = async (where, tab = 't-read') => { const r = await p.evaluate(tab => { const out = [], t = document.getElementById(tab); if (/\bundefined\b|Infinity/.test(t.innerText) || /\bNaN\b|\bundefined\b|Infinity/.test([...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.mk-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }, tab); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a']) {
  await p.$eval('#mk-fig-'+k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#mk-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(still ? 'moves by itself' : 'did not start');
  if (!still) {
    const n = await p.$eval(`#mk-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#mk-sx-${k} li`, e => e.length); if (n !== li) say(`${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#mk-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#mk-fig-'+k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  } }
  if (!still) {
    const N = 268435456, NU = Array.from({ length: 25 }, (_, i) => i === 22 ? N : Math.round(Number((10 ** (3 + i / 4)).toPrecision(2)))), num = t => +(t.match(/[\d,.]*\d/) || ['0'])[0].replace(/,/g, '');
    for (const by of [4, 8, 12, 16]) for (const c of [0, 6, 24, 37, 48]) for (const n of [0, 8, 14, 18, 20, 22, 24]) {
      const r = await p.evaluate((by, c, n) => { document.querySelector(`#mk-by button[data-m="${by}"]`).click(); for (const [id, v] of [['mk-ca', c], ['mk-nu', n]]) { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input')) } return { ca: document.getElementById('mk-cav').textContent, nu: document.getElementById('mk-nuv').textContent, v: ['s', 'b', 'c'].map(k => document.querySelector(`#mk-bill g[data-k="${k}"]`).textContent), say: document.querySelector('#mk-res .say').textContent } }, by, c, n);
      const id = `live box ${by} bytes, ${r.ca}, ${r.nu}`, ca = Math.round(2 ** (c / 4)), bytes = by * NU[n], b = bytes / (bytes < 88e6 ? 7e12 : 1.7e12) * 1e6, k = ca * NU[n] / 121e12 * 1e6, near = (t, w) => /^under/.test(t) ? w < .001 : Math.abs(num(t) - w) <= .51 * (w >= 100 ? 1 : w >= 10 ? .1 : w >= .01 ? .01 : .001) + 1e-9;
      if (num(r.ca) !== ca || num(r.nu) !== NU[n] || !near(r.v[1], b) || !near(r.v[2], k)) say(id + ': ' + r.v.join(' | '));
      const st = num(r.v[0]), top = Math.max(b, k); if (Math.abs(st - top) > .1 && !r.say.startsWith(st > top ? 'The start' : b >= k ? 'The bytes' : 'The calculations')) say(id + ': ' + r.say); if (r.v.filter(t => /the longest/.test(t)).length !== 1) say(id + ': one entry must be marked'); await audit(id) }
    for (const k of [0, 1, 2]) { await p.click(`#mk-b8 button[data-m="${k}"]`); await wait(80); await audit('bill ' + k); if (shots) await (await p.$('#mk-bill8')).screenshot({ path: `${shots}/bill8-${k}-${scheme}-${width}.png` }) }
    if (shots) await (await p.$('#mk-live')).screenshot({ path: `${shots}/live-${scheme}-${width}.png` });
    await p.click('button[data-t=t-adv]'); await wait(500); await audit('Advanced', 't-adv'); await p.click('button[data-t=t-more]'); await wait(300); await audit('More', 't-more'); await p.click('button[data-t=t-ncu]'); await wait(300); await audit('Report reader', 't-ncu'); await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .card', e => e.map((x, i) => { x.dataset.k = i; return i }))) await (await p.$(`#t-read .card[data-k="${f}"]`)).screenshot({ path: `${shots}/card${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
