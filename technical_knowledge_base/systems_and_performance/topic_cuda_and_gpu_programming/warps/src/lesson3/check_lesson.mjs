// The lesson in a browser: the stepper plays by itself in view, has one list item per step and stands still under reduced motion; no errors, NaN, undefined, empty figures or sideways scroll;
// text in the drawings at least 11 px, inside the drawing and not overlapping; the live box against the runs (out/grid.count.txt, out/grid.txt), all 54 settings; the Advanced box against its rule. usage: node lesson3/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const rd = f => fs.readFileSync(path.join(here, 'out/' + f), 'utf8').trim().split('\n').map(l => l.split(' | ')), times = {}; rd('grid.txt').forEach(r => { if (r[1]) (times[r[0]] = times[r[0]] || []).push(+r[1]) });
const runs = rd('grid.count.txt').map(r => { const [, g, p, q] = r[0].split(' ').map(Number), [b, , , , s] = r[1].split(' ').map(Number); return { g, p, q, inst: +r[2] / (b * s / 32), lanes: +r[4], us: times[r[0]].sort((x, y) => x - y)[1] } });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
if (runs.length !== 54) problems.push('settings: ' + runs.length);
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async (where, tab = 't-read') => { const r = await p.evaluate(tab => { const out = [], t = document.getElementById(tab); if (/\bundefined\b|Infinity/.test(t.innerText) || /\bNaN\b|\bundefined\b|Infinity/.test([...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.wp-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }, tab); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['l', 'a']) {
  await p.$eval('#wp-fig-'+k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#wp-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(still ? 'moves by itself' : 'did not start');
  if (!still) {
    const n = await p.$eval(`#wp-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#wp-sx-${k} li`, e => e.length); if (n !== li) say(`${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.$eval(`#wp-sx-${k} li:nth-child(${i + 1})`, e => e.click()); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#wp-fig-'+k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  } }
  if (!still) {
    for (const i of [0, 31, 32, 200, 255]) { const s = await p.evaluate(i => { const e = document.getElementById('wp-th'); e.value = i; e.dispatchEvent(new Event('input')); return document.getElementById('wp-thsay').textContent }, i); if (!s.includes(`Warp ${i >> 5}, lane ${i % 32}.`)) say('thread ' + i + ': ' + s); await audit('thread ' + i) }
    for (const z of runs) { const big = await p.evaluate((g, p, q) => { const s = document.getElementById('wp-pat'); s.value = g; s.dispatchEvent(new Event('change')); document.querySelector(`#wp-la button[data-m="${p}"]`).click(); document.querySelector(`#wp-lb button[data-m="${q}"]`).click(); return [...document.querySelectorAll('#wp-res .v')].map(e => +e.textContent.replace(/[^\d.]/g, '')) }, z.g, z.p, z.q);
      const [steps, , share, inst, us] = big, id = `live box ${z.g} ${z.p} ${z.q}`; if (inst !== Math.round(z.inst) || us !== Math.round(z.us)) say(id + ': not the run'); if (z.inst - steps * 1.75 < 5 || z.inst - steps * 1.75 > 60) say(`${id}: rule ${steps} steps, counted ${z.inst}`); if (Math.abs(share - 100 * z.lanes / 32) > 4) say(`${id}: places ${share} %, counted ${100 * z.lanes / 32}`); await audit(id) }
    if (shots) await (await p.$('#wp-live')).screenshot({ path: `${shots}/live-${scheme}-${width}.png` });
    await p.click('button[data-t=t-adv]'); await wait(500); await audit('Advanced', 't-adv'); for (const [q, want] of [[0, '512 of 768'], [1, '512 of 512']]) { const s = await p.evaluate(q => { const e = document.getElementById('wa-q'); e.value = q; e.dispatchEvent(new Event('change')); return document.getElementById('wa-say').textContent }, q); if (!s.includes(want)) say('Advanced box: ' + s); await audit('Advanced box ' + q, 't-adv') }
    if (shots) await (await p.$('#wa-card')).screenshot({ path: `${shots}/adv-${scheme}-${width}.png` }); await p.click('button[data-t=t-more]'); await wait(300); await audit('More', 't-more'); await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .card', e => e.map((x, i) => { x.dataset.k = i; return i }))) await (await p.$(`#t-read .card[data-k="${f}"]`)).screenshot({ path: `${shots}/card${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
