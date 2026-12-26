// The lesson's figures in a browser: both animations plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson11/check_lesson.mjs [folder for screenshots]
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
      for (const f of t.querySelectorAll('.h11-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b']) {
    await p.$eval('#h11-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#h11-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#h11-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#h11-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#h11-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#h11-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  // the live box: its model against every recorded row of steps, then the four tasks of the text by hand
  if (!still) { const rec = JSON.parse(fs.readFileSync(path.join(here, 'out/box.json'))), r = await p.evaluate(rec => { const bad = []; for (const [k, v] of Object.entries(rec)) { const m = H11BOX.run(k); if (m.balance !== v.balance || JSON.stringify(m.answers) !== JSON.stringify(v.answers)) bad.push(k) } return bad.concat(Object.keys(rec).length === 399 ? [] : ['not 399 rows']) }, rec); r.forEach(x => say('box ' + x));
    const go = async (o, re, press = 'send') => { for (const [k, v] of Object.entries(o)) await p.select('#h11-' + k, v); await p.click('#h11-' + press); const t = await p.$eval('#h11-box', e => e.innerText); if (!re.test(t)) say('box ' + JSON.stringify(o) + ' ' + t); await audit('box ' + JSON.stringify(o)) };
    await go({ k: 'none', n: '20', l: 'lost' }, /booked: 20/); await go({}, /booked: 40/); await go({}, /booked: 0/, 'reset'); await go({ k: 'order-7' }, /booked: 20/); await go({}, /booked: 20[\s\S]*books nothing/); await go({ n: '50', l: 'ok' }, /booked: 20[\s\S]*422/); await go({}, /booked: 20[\s\S]*nothing[\s\S]*forgotten/, 'wait'); await go({}, /booked: 70/);
    if (shots) await (await p.$('#h11-try')).screenshot({ path: `${shots}/box-${scheme}-${width}.png` });
    for (const [h, t] of [['rd-s7', 't-adv'], ['rd-s3', 't-adv'], ['t-more', 't-more'], ['h11-key', 't-read']]) { const q = await b.newPage(); await q.goto(file + '#' + h); await wait(300); if (await q.$eval('#' + t, e => e.hidden)) say(`#${h} does not open ${t}`); await q.close() }
    await p.bringToFront(); for (const t of ['t-adv', 't-more']) { await p.click(`button[data-t=${t}]`); await wait(300); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(t + ': sideways') } await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .h11-fig', e => e.map(x => x.id).filter(x => !/h11-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
