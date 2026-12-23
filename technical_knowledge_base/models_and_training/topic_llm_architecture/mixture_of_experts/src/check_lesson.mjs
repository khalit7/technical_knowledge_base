// check_lesson.mjs: the Reading tab (lesson 8). In 1400 light, 920 light and 390 dark: no page error, no visible error box, no NaN, undefined,
// Infinity or PENDING in the tab text, no sideways scroll; splits two columns at 1400 px and one below 1100; every figure drawn (an svg in each
// .l8-fig); the router stepper plays by itself once in view, has one list item per step, and is stepped to its last step (screenshots of every
// step at 1400 light, the middle one at 390 dark); under reduced motion it never moves by itself. Shots go to the folder given (outside the repo).
// usage (from the repo root): node <page>/src/check_lesson.mjs <shots dir>
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')); const puppeteer = require('puppeteer');
const shots = process.argv[2]; if (!shots) { console.log('usage: check_lesson.mjs <shots dir>'); process.exit(2) } fs.mkdirSync(shots, { recursive: true });
const file = 'file://' + path.resolve(here, '../index.html'), wait = ms => new Promise(r => setTimeout(r, ms)), problems = [];
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
try {
  for (const [scheme, width, rm] of [['light', 1400, 0], ['light', 920, 0], ['dark', 390, 0], ['light', 1400, 1]]) {
    const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`;
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Fetch API cannot load file:/.test(m.text())) errs.push(m.text()) });   // the buddy's search index is not served from file:
    await p.setViewport({ width, height: 900 });
    await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
    await p.goto(file); await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto(file); await wait(500);
    const r = await p.evaluate(() => { const t = document.getElementById('t-read'), c = t.cloneNode(true); c.querySelectorAll('pre,code').forEach(x => x.remove());
      return { bad: c.innerText.match(/.{0,30}\b(NaN|undefined|Infinity|PENDING)\b.{0,30}/g) || [], side: document.documentElement.scrollWidth > innerWidth,
        box: (b => b && !b.hidden ? b.textContent : '')(document.getElementById('jsErr')), cols: [...t.querySelectorAll('.s3sp')].map(x => getComputedStyle(x).display),
        empty: [...t.querySelectorAll('.l8-fig')].filter(f => !f.querySelector('svg')).map(f => f.id) } });
    if (r.bad.length) problems.push(`${tag}: ${r.bad.join(' | ')}`); if (r.side) problems.push(`${tag}: sideways scroll`); if (r.box) problems.push(`${tag}: error box ${r.box}`);
    if (r.empty.length) problems.push(`${tag}: figures not drawn: ${r.empty}`);
    if (width === 1400 && r.cols.some(c => c !== 'grid')) problems.push(`${tag}: a split is not two columns`);
    if (width < 1100 && r.cols.some(c => c === 'grid')) problems.push(`${tag}: a split is two columns below 1100 px`);
    await p.$eval('#l8-rt-card', e => e.scrollIntoView({ block: 'center' })); await wait(rm ? 6000 : 5600);
    const i = await p.$eval('#l8-rt-ctl-s', e => +e.value);
    if (rm && i !== 0) problems.push(`${tag}: the stepper moved under reduced motion`);
    if (!rm && i < 1) problems.push(`${tag}: the stepper did not play in view`);
    const n = await p.$eval('#l8-rt-ctl-s', e => +e.max + 1), lis = await p.$eval('#sx-l8-rt', e => e.children.length);
    if (n !== lis) problems.push(`${tag}: stepper has ${n} steps, list ${lis}`);
    if (!rm) for (let k = 0; k < n; k++) {
      await p.evaluate(k => { const e = document.getElementById('l8-rt-ctl-s'); e.value = k; e.dispatchEvent(new Event('input')) }, k); await wait(250);
      if (width === 1400 || (width === 390 && k === 3)) await (await p.$('#l8-rt-card')).screenshot({ path: `${shots}/rt-s${k + 1}-${scheme}-${width}.png` });
    }
    if (!rm) for (const id of ['l8-scale', 'l8-load', 'l8-cut', 'l8-cmp', 'l8-ol']) { const h = await p.$('#' + id); if (h) { await h.scrollIntoView(); await wait(150); await h.screenshot({ path: `${shots}/${id}-${scheme}-${width}.png` }) } }
    const bad2 = await p.evaluate(() => (document.getElementById('t-read').innerText.match(/\b(NaN|undefined)\b/g) || []).length);
    if (bad2) problems.push(`${tag}: NaN/undefined after stepping`);
    errs.forEach(e => problems.push(`${tag}: ${e}`)); await p.close();
  }
} finally { await b.close() }
console.log(problems.length ? problems.join('\n') : 'problems 0'); process.exit(problems.length ? 1 : 0);
