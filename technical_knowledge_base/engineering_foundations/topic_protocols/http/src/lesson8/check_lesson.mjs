// The lesson's figures in a browser: both animations plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson8/check_lesson.mjs [folder for screenshots]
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
      for (const f of t.querySelectorAll('.h8-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b']) {
    await p.$eval('#h8-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#h8-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#h8-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#h8-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#h8-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#h8-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  // the live box: every combination draws without an error, its bytes follow the rules of box_client.py, and silence is said for exactly the ones without an answer
  if (!still) { const r = await p.evaluate(() => { const bad = [], B = H8BOX; for (const k of B.keys) { const [m, q, kind, b, e, i] = k.split('|'), w = B.words({ m, p: q, k: kind, b, e, i }, B.answer(k)); if (!w[1] || /undefined/.test(w[1])) bad.push(k); if (/Silence/.test(w[1]) !== !B.answer(k).length) bad.push('silence ' + k) } return bad }); r.forEach(x => say('box ' + x));
    const set = (id, v) => p.select('#h8-' + id, v), res = () => p.$eval('#h8-res', e => e.innerText), go = async (o, re) => { for (const [k, v] of Object.entries(o)) await set(k, v); const t = await res(); if (!re.test(t)) say('box ' + JSON.stringify(o) + ' ' + t); await audit('box ' + JSON.stringify(o)) };
    await go({ m: 'GET', p: '/v1/chats/2', b: 'none', e: 'open' }, /Silence/); await go({ e: 'right' }, /"Sky"/); await go({ m: 'POST', p: '/v1/chats', b: 'title', k: 'form' }, /415/); await go({ k: 'json' }, /201/); await go({ m: 'PUT', p: '/v1/chats/2', i: 'old' }, /412/); await go({ i: 'yes' }, /200/); await go({ e: 'long' }, /Silence/); await go({ m: 'POST', p: '/v1/messages', b: 'question', e: 'short' }, /400[\s\S]*400/); await go({ m: 'DELETE', p: '/v1/messages', e: 'right' }, /405/);
    if (shots) await (await p.$('#h8-try')).screenshot({ path: `${shots}/box-${scheme}-${width}.png` });
    for (const [h, t] of [['rd-s7', 't-adv'], ['rd-s3', 't-adv'], ['t-wire', 't-wire'], ['wi-s-hol', 't-wire'], ['h8-two', 't-read']]) { const q = await b.newPage(); await q.goto(file + '#' + h); await wait(300); if (await q.$eval('#' + t, e => e.hidden)) say(`#${h} does not open ${t}`); await q.close() }
    await p.bringToFront(); for (const t of ['t-adv', 't-wire', 't-more']) { await p.click(`button[data-t=${t}]`); await wait(300); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(t + ': sideways') } await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .h8-fig', e => e.map(x => x.id).filter(x => !/h8-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
