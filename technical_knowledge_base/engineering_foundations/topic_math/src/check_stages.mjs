// Checks of Topic: math (lesson 0): the Reading tab's four steppers play by themselves once scrolled into view, step to their last step,
// have one step-list item per step and never move under reduced motion; old addresses (#t-notation, #t-grad, #rd-eq, now on lesson 22) open the lesson;
// splits are two columns at 1400 px; no errors, NaN, undefined or sideways scroll.
// usage (from the repo root): node technical_knowledge_base/engineering_foundations/topic_math/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2] || path.resolve(here, '../.shots');
fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
const problems = [];
const tab = async (p, t) => { await p.click(`#tabs button[data-t="${t}"]`); await wait(400) };
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto(file); await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto(file); await wait(400);
  const tag = `${scheme} ${width}`;
  const audit = async (where, t) => {
    // the Reading teaches NaN, so there only undefined and Infinity count
    const r = await p.evaluate(t => ({ bad: (document.getElementById(t).innerText.match(t === 't-read' ? /.{0,30}\b(undefined|Infinity)\b.{0,30}/g : /.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/g) || []), side: document.documentElement.scrollWidth > innerWidth, box: (b => b && !b.hidden ? b.textContent : '')(document.getElementById('jsErr')) }), t);
    if (r.bad.length) problems.push(`${tag} ${where}: ${r.bad.join(' | ')}`); if (r.side) problems.push(`${tag} ${where}: sideways scroll`); if (r.box) problems.push(`${tag} ${where}: error box ${r.box}`);
  };
  const splits = async t => { const c = await p.$$eval(`#${t} .s3sp`, xs => xs.filter(x => x.offsetParent !== null).map(x => getComputedStyle(x).display)); if (!c.length || c.some(d => d !== 'grid')) problems.push(`${tag}: ${t} splits not two columns (${c})`) };
  if (width === 1400) await splits('t-read');
  // lesson 0's steppers: autoplay on view, one list item per step, every step drawn, the last step reached
  for (const [k, n, last] of [['s', 4, /-2|−2/], ['q', 4, /11\.107/], ['u', 5, /1\.773/], ['p', 8, /2\.408/]]) {
    const card = '#m0-' + k + 'c', ctl = '#m0-' + k + 'k', list = '#sx-m0-' + k;
    await p.$eval(card, e => e.scrollIntoView({ block: 'center' })); await wait(1300);
    if (!/Pause/.test(await p.$eval(ctl + '-p', e => e.textContent))) problems.push(`${tag}: ${card} did not play when scrolled into view`);
    await p.$eval(ctl + '-b', e => e.click());
    const m = await p.$eval(ctl + '-s', e => +e.max + 1), li = await p.$eval(list, e => e.children.length);
    if (m !== n || li !== n) problems.push(`${tag}: ${card} has ${m} steps, ${li} items, expected ${n}`);
    const seen = new Set();
    for (let i = 0; i < n; i++) { await p.evaluate((l, i) => document.querySelector(l).children[i].click(), list, i); await wait(60);
      seen.add(await p.$eval('#m0-' + k + 'f', e => e.innerHTML));
      const on = await p.$eval(list, l => [...l.children].findIndex(x => x.classList.contains('on'))); if (on !== i) problems.push(`${tag}: ${card} list marks ${on} at step ${i}`);
      if (i === Math.floor(n / 2)) await (await p.$(card)).screenshot({ path: `${shots}/x-m0-${k}-${scheme}-${width}.png` }) }
    if (seen.size !== n) problems.push(`${tag}: ${card} draws ${seen.size} different pictures for ${n} steps`);
    if (!last.test(await p.$eval('#m0-' + k + 'f', e => e.textContent))) problems.push(`${tag}: ${card} last step lacks ${last}`);
  }
  for (const id of ['m0-lf', 'm0-gf', 'm0-hf', 'm0-rf', 'm0-b1', 'm0-b2', 'm0-b3']) { const r = await p.$eval('#' + id, e => { const s = e.querySelector('svg'); return s ? [s.getBoundingClientRect().width, e.clientWidth, /NaN|undefined/.test(s.outerHTML)] : null }); if (!r || r[0] < 200 || r[0] > r[1] + 1 || r[2]) problems.push(`${tag}: ${id} ${r}`) }
  await audit('lesson', 't-read');
  if (/ᵀ|gradient/.test(await p.$eval('#m0-pf', e => e.textContent))) problems.push(`${tag}: the parts figure shows a transpose or the word gradient (MWD.model's title changed)`);
  { const r = await p.$$eval('a[data-tab]', as => as.filter(a => { const t = document.getElementById(a.dataset.tab), o = a.dataset.to && document.getElementById(a.dataset.to); return !t || (a.dataset.to && (!o || !t.contains(o))) }).map(a => a.dataset.tab + ' ' + a.dataset.to)); if (r.length) problems.push(`${tag}: tab links that lead nowhere: ${r}`) }
  { const c = await p.$eval('#m0-last', e => ({ a: (e.querySelector('a') || {}).href || '', t: e.innerText })); if (!c.a.endsWith('43e5c17b0d0d81429709eaafec95f03e') || !/33 min/.test(c.t)) problems.push(`${tag}: lesson 22's card ${JSON.stringify(c)}`) }
  { const r = await p.$$eval('#t-read a[href^="#"]:not([data-tab])', as => as.filter(a => !document.getElementById(a.getAttribute('href').slice(1))).map(a => a.getAttribute('href'))); if (r.length) problems.push(`${tag}: dead anchors ${r}`) }
  // the strip opens a part's card on the course map, from another tab too
  await tab(p, 't-more'); await audit('further reading', 't-more');
  await p.$eval('#m0-strip a[href="#m0-part-5"]', e => e.click()); await wait(400);
  { const y = await p.$eval('#m0-part-5', e => e.getBoundingClientRect().top); if (await p.$eval('#t-read', e => e.hidden) || y < -5 || y > 880) problems.push(`${tag}: strip link landed at ${y}`) }
  if (errs.length) problems.push(`${tag}: errors ${errs.join(' | ')}`);
  console.log(tag, 'done'); await p.close();
}
for (const width of [1400, 390]) for (const h of ['t-notation', 't-grad', 'rd-eq', 't-adv']) { // an old address opens lesson 0 at its top, also when Further reading was the last tab, and one line says where the tabs went
  const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); await p.setViewport({ width, height: 900 });
  await p.goto(file); await p.evaluate(() => { try { localStorage.setItem('math-tab', 't-more') } catch (e) { } }); await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(400);
  const r = await p.evaluate(() => { const a = document.querySelector('.sub a[href*="43e5c17b0d0d81429709eaafec95f03e"]'), y = a && a.getBoundingClientRect(); return { read: !document.getElementById('t-read').hidden, line: !!a && /Notation decoder and the Gradient lab are on the last page/.test(a.parentElement.textContent) && y.top > 0 && y.bottom < innerHeight, box: !document.getElementById('jsErr').hidden } });
  if (!r.read || !r.line || r.box || errs.length) problems.push(`${width} #${h}: ${JSON.stringify(r)} ${errs}`); await p.close();
}
{ // any other address keeps the last tab (only the addresses of the tabs that left are special)
  const p = await b.newPage(); await p.goto(file); await p.evaluate(() => { try { localStorage.setItem('math-tab', 't-more') } catch (e) { } }); await p.goto('about:blank'); await p.goto(file + '#no-such-place'); await wait(400);
  if (await p.$eval('#t-more', e => e.hidden)) problems.push('#no-such-place lost the last tab'); await p.close();
}
{ // a link to an element of the lesson still goes there
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 }); await p.goto(file + '#m0-course'); await wait(600);
  const y = await p.$eval('#m0-course', e => e.getBoundingClientRect().top); if (y < -5 || y > 400) problems.push(`#m0-course opened at ${y}`); await p.close();
}
{ // reduced motion: nothing moves by itself
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto(file);
  await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto(file); await wait(300);
  await p.$eval('#m0-sc', e => e.scrollIntoView({ block: 'center' })); await wait(1500);
  if (/Pause/.test(await p.$eval('#m0-sk-p', e => e.textContent))) problems.push('reduced motion: a stepper moved by itself');
  await p.close();
}
await b.close();
console.log('problems', problems.length); problems.forEach(x => console.log(' -', x));
process.exit(problems.length ? 1 : 0);
