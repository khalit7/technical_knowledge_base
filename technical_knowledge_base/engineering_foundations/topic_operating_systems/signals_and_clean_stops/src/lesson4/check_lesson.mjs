// The lesson's figures in a browser: each of the two animations plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson4/check_lesson.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['dark', 390, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' reduced motion' : ''}`, say = t => problems.push(tag + ': ' + t);
  p.on('pageerror', e => say(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) say(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(400);
  const audit = async where => { const r = await p.evaluate(() => { const out = [], t = document.getElementById('t-read'); if (/\bNaN\b|\bundefined\b|Infinity/.test(t.innerText + [...t.querySelectorAll('svg')].map(s => s.outerHTML).join(''))) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll'); const ids = [...document.querySelectorAll('[id]')].map(e => e.id), twice = ids.filter((x, i) => ids.indexOf(x) !== i); if (twice.length) out.push('id twice: ' + twice); if (!document.getElementById('jsErr').hidden) out.push('error box');
      for (const f of t.querySelectorAll('.sg-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a', 'b']) {
    await p.$eval('#sg-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#sg-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#sg-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#sg-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#sg-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#sg-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  // the live figures: every choice draws without a fault; the grace sliders agree with the sum
  if (!still) {
    for (const g of ['sg-os', 'sg-who']) for (const m of await p.$$eval(`#${g} button`, e => e.map(x => x.dataset.m))) { await p.click(`#${g} button[data-m="${m}"]`); await wait(80); await audit(g + ' ' + m); if (!(await p.$eval(`#${g} button.on`, e => e.dataset.m) === m)) say(g + ' stuck'); (globalThis.seen ||= {})[`${tag} ${g} ` + await p.$eval(g === 'sg-os' ? '#sg-onefig svg' : '#sg-groupfig svg', e => e.outerHTML)] ? say(g + ' ' + m + ': same drawing as another choice') : globalThis.seen[`${tag} ${g} ` + await p.$eval(g === 'sg-os' ? '#sg-onefig svg' : '#sg-groupfig svg', e => e.outerHTML)] = 1; if (shots) await (await p.$(g === 'sg-os' ? '#sg-onefig' : '#sg-groupfig')).screenshot({ path: `${shots}/${g}-${m}-${scheme}-${width}.png` }) }
    for (const [s, c, g] of [[8, 5, 10], [8, 5, 20], [0, 1, 1], [60, 60, 90], [20, 15, 30], [3, 7, 10], [0, 60, 90], [60, 1, 1]]) { const w = await p.evaluate((s, c, g) => { for (const [k, v] of [['s', s], ['c', c], ['g', g]]) { const e = document.getElementById('sg-g' + k); e.value = v; e.dispatchEvent(new Event('input')) } return document.getElementById('sg-gsay').innerText }, s, c, g); if (!w.includes(`${s} + ${c} = ${s + c} s`) || (s + c < g) !== /complete\./.test(w.split('The job')[0]) && s + c !== g) say(`grace ${s} ${c} ${g}: ${w}`); await audit(`grace ${s} ${c} ${g}`) }
    for (const t of ['t-adv', 't-more']) { await p.click(`button[data-t=${t}]`); await wait(500); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(t + ': sideways'); if (!await p.$eval('#jsErr', e => e.hidden)) say(t + ': error box') } await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .sg-fig', e => e.map(x => x.id).filter(x => !/sg-dr|onefig|groupfig/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
