// The lesson's figures in a browser: the animation plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson19/check_lesson.mjs [folder for screenshots]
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
      for (const f of t.querySelectorAll('.h19-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a']) {
    await p.$eval('#h19-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#h19-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#h19-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#h19-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#h19-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#h19-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  // the live box: walk into every state and use every choice there; what is shown against the record
  if (!still) { const rec = JSON.parse(fs.readFileSync(path.join(here, 'out/box.json'))), W = { INPUT_REQUIRED: ['new:Paint the sky.'], WORKING: ['new:Paint the sky at noon.'], AUTH_REQUIRED: ['new:Paint the sky at noon and put it in my album.'], COMPLETED: ['new:Paint the sky at noon.', 'wait'], FAILED: ['new:Paint the sky at dawn.'], REJECTED: ['new:Delete all pictures.'], CANCELED: ['new:Paint the sky.', 'CancelTask'] };
    const go = async k => { await p.select('#h19-m', k); if (await p.$eval('#h19-m', e => e.value) !== k) say('box: no choice ' + k); await p.click('#h19-send') }, state = () => p.evaluate(() => H19BOX.state());
    for (const [s, way] of Object.entries(W)) { const keys = [];
      for (let i = 0; i < 20; i++) { await p.click('#h19-reset'); for (const k of way) await go(k); if ((await state())[0] !== s) say(`box: ${s} not reached`); if (!keys.length) keys.push(...(await p.evaluate(() => H19BOX.opts().map(o => o[0]))).filter(k => !k.startsWith('new:'))); const k = keys[i]; if (!k) break;
        await go(k); const txt = await p.$eval('#h19-box', e => e.innerText), now = await state(); await audit(`box ${s} ${k}`); if (k === 'wait' || k === 'yes') { if (now[0] !== 'COMPLETED' || now[1] !== 3) say(`box ${s} ${k}: ${now}`); continue }
        const R = rec.known[s][k], after = rec.known[s][k + ' after'], bad = R.find(e => e.error), pieces = (after.artifacts || []).reduce((n, a) => n + a.parts.length, 0);
        if (now[0] !== after.status.state.slice(11) || now[1] !== pieces) say(`box ${s} ${k}: shows ${now}, recorded ${after.status.state} ${pieces}`); if (bad ? !txt.includes(bad.error.code) || !/Not allowed/.test(txt) : /Not allowed/.test(txt)) say(`box ${s} ${k}: wrong verdict`) } }
    if (shots) await (await p.$('.h19-live')).screenshot({ path: `${shots}/box-${scheme}-${width}.png` });
    for (const [h, t] of [['s1', 't-adv'], ['s10', 't-adv'], ['s15', 't-adv'], ['s-top', 't-adv'], ['t-more', 't-more'], ['h19-states', 't-read']]) { const q = await b.newPage(); await q.goto(file + '#' + h); await wait(300); if (await q.$eval('#' + t, e => e.hidden)) say(`#${h} does not open ${t}`); await q.close() }
    await p.bringToFront(); for (const t of ['t-adv', 't-more']) { await p.click(`button[data-t=${t}]`); await wait(300); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(t + ': sideways') } await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .h19-fig', e => e.map(x => x.id).filter(x => !/none/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
