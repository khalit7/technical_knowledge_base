// The Reading tab of lesson 12 in a browser: every stepper steps to its end, one list item per step, plays once in view, stands still under reduced
// motion; no error, NaN, or sideways scroll; the figures' last frames show the measured numbers. Run from the repo root:
//   node <this file> [shots dir outside the repo]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const END = { before: ['Cooking rice', 'Brown rice'], stale: ['Cooking rice', 'Brown rice'], ticket: ['Brown rice'], lru: ['Karim', 'miss', 'Lucia goes'] };
const wait = ms => new Promise(r => setTimeout(r, ms)), b = await puppeteer.launch({ headless: 'shell' }), bad = [];
for (const [scheme, width, reduce] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${reduce ? ' reduced' : ''}`; p.on('pageerror', e => bad.push(tag + ' ' + e.message));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduce ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await wait(500);
  for (const [k, end] of Object.entries(END)) {
    await p.$eval('#cx-fig-' + k, e => e.scrollIntoView({ block: 'center' })); await wait(900);
    const t = await p.$eval(`#cx-ctl-${k}-p`, e => e.textContent); if (/Pause/.test(t) === !!reduce) bad.push(`${tag} ${k}: button says ${t}`);
    await p.$eval(`#cx-ctl-${k}-b`, e => e.click()); await p.$eval(`#cx-ctl-${k}-s`, e => { e.value = 0; e.dispatchEvent(new Event('input')) });
    const n = await p.$eval(`#cx-ctl-${k}-s`, e => +e.max + 1), li = await p.$eval('#cx-sx-' + k, e => e.children.length); if (n !== li) bad.push(`${tag} ${k}: ${n} steps, ${li} items`);
    for (let i = 1; i < n; i++) { await p.$eval(`#cx-ctl-${k}-f`, e => e.click()); await wait(50); if (shots && !reduce && i === Math.floor(n / 2)) await (await p.$('#cx-fig-' + k)).screenshot({ path: `${shots}/${k}-mid-${width}.png` }) }
    await wait(400); const txt = await p.$eval('#cx-fig-' + k, e => e.innerText); for (const x of end) if (!txt.includes(x)) bad.push(`${tag} ${k}: end lacks ${x}`);
    if (/NaN|undefined/.test(txt)) bad.push(`${tag} ${k}: bad text`); if (shots && !reduce) await (await p.$('#cx-fig-' + k)).screenshot({ path: `${shots}/${k}-end-${width}.png` });
  }
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) bad.push(tag + ': sideways scroll');
  if (await p.evaluate(() => { const e = document.getElementById('jsErr'); return !e.hidden })) bad.push(tag + ': error box');
  for (const k of ['cx-puz', 'cx-skew', 'cx-path', 'cx-hitfig', 'cx-dr-lfu', 'cx-stfig', 'cx-flfig']) if (!await p.$(`#${k} svg`)) bad.push(`${tag}: ${k} is empty`);
  if (shots && !reduce && width !== 920) for (const id of await p.$$eval('#t-read section', x => x.map(e => e.id))) { const e = await p.evaluateHandle(i => { const s = document.getElementById(i); return s.closest('.s3sp') || s }, id); await e.screenshot({ path: `${shots}/s-${id}-${width}.png` }) }
  await p.close();
}
await b.close(); console.log('problems', bad.length); bad.forEach(x => console.log(' -', x)); process.exit(bad.length ? 1 : 0);
