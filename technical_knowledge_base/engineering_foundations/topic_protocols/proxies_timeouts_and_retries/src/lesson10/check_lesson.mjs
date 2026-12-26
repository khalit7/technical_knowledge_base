// The lesson's figures in a browser: the animation plays by itself in view, has one list item per step, steps to its end, and stands still under reduced motion;
// no errors, NaN, undefined, empty figures or sideways scroll; text in the drawings at least 11 px, inside the drawing and not overlapping. usage: node lesson10/check_lesson.mjs [folder for screenshots]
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
      for (const f of t.querySelectorAll('.pr-fig')) { const s = f.querySelector('svg'); if (!s) { out.push('empty ' + f.id); continue } const R = s.getBoundingClientRect(), T = [...s.querySelectorAll('text')].map(x => [x.getBoundingClientRect(), x.textContent, +x.getAttribute('font-size')]);
        T.forEach(([r, x, z], i) => { if (z < 11) out.push(f.id + ' small text ' + x); if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2) out.push(f.id + ' text outside: ' + x); T.slice(i + 1).forEach(([q, y]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) out.push(f.id + ' overlap: ' + x + ' / ' + y) }) }) }
      return out }); r.forEach(x => say(where + ': ' + x)) };
  await audit('at load');
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', xs => xs.map(x => getComputedStyle(x).display))).some(d => d !== 'grid')) say('a split is not two columns');
  for (const k of ['a']) {
    await p.$eval('#pr-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(700); const t = await p.$eval(`#pr-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!still) say(k + (still ? ' moves by itself' : ' did not start')); if (still) continue;
    const n = await p.$eval(`#pr-ctl-${k}-s`, e => +e.max + 1), li = await p.$$eval(`#pr-sx-${k} li`, e => e.length); if (n !== li) say(`${k}: ${n} steps, ${li} list items`);
    for (let i = 0; i < n; i++) { await p.click(`#pr-sx-${k} li:nth-child(${i + 1})`); await wait(550); await audit(k + ' step ' + (i + 1)); if (shots) await (await p.$('#pr-fig-' + k)).screenshot({ path: `${shots}/${k}${i + 1}-${scheme}-${width}.png` }) }
  }
  // the live box: its rule against the world for every recorded setting; then every choice once in the page
  if (!still) { const box = JSON.parse(fs.readFileSync(path.join(here, 'out/box.json'))), seen = c => c.end === 'my limit' ? 'program' : c.done ? null : c.html && c.status === 504 ? 'front' : c.error || c.json ? 'app' : 'front';
    const r = await p.evaluate(B => B.map(c => PRB.rule(c)), box); let same = 0; r.forEach(([t, who], i) => { if (who === seen(box[i]) && Math.abs(t - box[i].s) <= 3) same++ }); if (same !== box.length || box.length !== 1152) say(`live box: ${same} of ${box.length} agree with the world`);
    for (const k of ['program', 'front', 'app', 'think', 'write', 'send']) for (const v of await p.$$eval(`select[data-k=${k}] option`, e => e.map(o => o.value))) { await p.select(`select[data-k=${k}]`, v); await wait(30); await audit(`box ${k} ${v}`) }
    if (shots) await (await p.$('#pr-box')).screenshot({ path: `${shots}/box-${scheme}-${width}.png` });
    await p.click('button[data-t=t-adv]'); await wait(200); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say('Advanced: sideways'); await p.click('button[data-t=t-read]'); await wait(200) }
  if (shots && !still) for (const f of await p.$$eval('#t-read .pr-fig', e => e.map(x => x.id).filter(x => !/pr-dr/.test(x)))) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  await p.close();
}
await b.close(); [...new Set(problems)].forEach(x => console.log(x)); console.log('problems', new Set(problems).size); process.exit(problems.length ? 1 : 0);
