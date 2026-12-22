// Checks of Topic: math (lesson 0 since 2026-12-22): the Reading tab's four steppers and the Notation decoder's attention animation play by themselves once
// scrolled into view, step to their last step, have one step-list item per step and never move under reduced motion;
// the Gradient lab's two replays (backprop tape, optimiser path) are widgets that never play by themselves and open on their last frame;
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
    // the Reading and the Gradient lab teach NaN (the overflow panel shows one on purpose), so there only undefined and Infinity count
    const r = await p.evaluate(t => ({ bad: (document.getElementById(t).innerText.match(t === 't-notation' ? /.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/g : /.{0,30}\b(undefined|Infinity)\b.{0,30}/g) || []), side: document.documentElement.scrollWidth > innerWidth, box: (b => b && !b.hidden ? b.textContent : '')(document.getElementById('jsErr')) }), t);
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
  { const r = await p.$$eval('#t-read a[href^="#"]:not([data-tab])', as => as.filter(a => !document.getElementById(a.getAttribute('href').slice(1))).map(a => a.getAttribute('href'))); if (r.length) problems.push(`${tag}: dead anchors ${r}`) }
  // the strip opens a part's card on the course map, from another tab too
  await tab(p, 't-adv'); await audit('advanced', 't-adv');
  await p.$eval('#m0-strip a[href="#m0-part-5"]', e => e.click()); await wait(400);
  { const y = await p.$eval('#m0-part-5', e => e.getBoundingClientRect().top); if (await p.$eval('#t-read', e => e.hidden) || y < -5 || y > 880) problems.push(`${tag}: strip link landed at ${y}`) }
  // Notation decoder: the attention animation (7 stretches), autoplay, both modes, list length, last step
  await tab(p, 't-notation');
  await p.evaluate(() => document.querySelector('#nd-pick button[data-eq="attn"]').click()); await wait(200);
  if (width === 1400) await splits('t-notation');
  await p.$eval('#nd-an', e => e.scrollIntoView({ block: 'center' })); await wait(1500);
  if (!/Pause/.test(await p.$eval('#nd-an-ctl-p', e => e.textContent))) problems.push(`${tag}: attention animation did not play when scrolled into view`);
  for (const m of ['u', 's']) {
    await p.$eval(`#nd-an-mode button[data-m="${m}"]`, e => e.click()); await wait(100);
    await p.$eval('#nd-an-ctl-b', e => e.click());
    const n = await p.$eval('#nd-an-ctl-s', e => +e.max + 1), lis = await p.$eval(`#sx-nd-${m}`, e => e.hidden ? -1 : e.children.length);
    if (lis !== n) problems.push(`${tag}: attention ${m} has ${n} steps but ${lis} visible items`);
    await p.evaluate(() => { const e = document.getElementById('nd-an-ctl-s'); e.value = 0; e.dispatchEvent(new Event('input')) });
    for (let k = 1; k < n; k++) { await p.$eval('#nd-an-ctl-f', e => e.click()); await wait(50);
      if (k === 4 && m === 's') { await wait(2600); await (await p.$('#nd-an')).screenshot({ path: `${shots}/x-nd-an-${scheme}-${width}.png` }) } }
    const on = await p.$eval(`#sx-nd-${m}`, e => [...e.children].findIndex(li => li.classList.contains('on'))); if (on !== n - 1) problems.push(`${tag}: attention ${m} list marks ${on}`);
  }
  await audit('notation', 't-notation');
  // Gradient lab: both replays are widgets, opening on their last frame
  await tab(p, 't-grad');
  if (width === 1400) await splits('t-grad');
  for (const [card, ctl] of [['gl-bpCard', 'gl-bpCtl'], ['gl-curvCard', 'gl-curvAnim']]) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const r = await p.evaluate(c => { const s = document.getElementById(c + '-s'); return [document.getElementById(c + '-p').textContent, +s.value, +s.max] }, ctl);
    if (/Pause/.test(r[0])) problems.push(`${tag}: ${card} played by itself`);
    if (r[1] !== r[2]) problems.push(`${tag}: ${card} opened on frame ${r[1]} of ${r[2]}`);
    if (width === 1400) await (await p.$('#' + card)).screenshot({ path: `${shots}/x-${card}-${scheme}-${width}.png` });
  }
  await audit('grad', 't-grad');
  if (errs.length) problems.push(`${tag}: errors ${errs.join(' | ')}`);
  console.log(tag, 'done'); await p.close();
}
{ // a link to an element inside another tab opens that tab
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 }); await p.goto(file + '#rd-eq'); await wait(600);
  const r = await p.evaluate(() => [document.getElementById('t-adv').hidden, document.getElementById('rd-eq').getBoundingClientRect().top]);
  if (r[0] || r[1] < -5 || r[1] > 400) problems.push(`#rd-eq opened at ${r}`); await p.close();
}
{ // reduced motion: nothing moves by itself
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto(file);
  await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto(file); await wait(300);
  await p.$eval('#m0-sc', e => e.scrollIntoView({ block: 'center' })); await wait(1500);
  if (/Pause/.test(await p.$eval('#m0-sk-p', e => e.textContent))) problems.push('reduced motion: a stepper moved by itself');
  await tab(p, 't-notation'); await p.evaluate(() => document.querySelector('#nd-pick button[data-eq="attn"]').click());
  await p.$eval('#nd-an', e => e.scrollIntoView({ block: 'center' })); await wait(1500);
  if (/Pause/.test(await p.$eval('#nd-an-ctl-p', e => e.textContent))) problems.push('reduced motion: attention animation moved by itself');
  await p.close();
}
await b.close();
console.log('problems', problems.length); problems.forEach(x => console.log(' -', x));
process.exit(problems.length ? 1 : 0);
