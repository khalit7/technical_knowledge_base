// The Reading tab: the stepper of section 4 plays once in view, stops for the reader and reaches every step from the list, and stays still under reduced motion;
// the sliders and buttons give the numbers of the text; every figure is drawn, with no text under 12 px or outside; every closed block opens; links from other pages
// to ids inside the Advanced tab open that tab; no error, NaN, undefined or sideways scroll. The Advanced tab's own figures: check_adv_stages.mjs.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const S = [['lo-ol', 'lo-olk-p', 'sx-ol', 4]], FIG = ['lo-mf1', 'lo-mf2', 'lo-pf1', 'lo-pf2', 'lo-gf1', 'lo-gf2', 'lo-olf', 'lo-hf1', 'lo-hf2', 'lo-hf3', 'lo-cf1', 'lo-cf2', 'lo-wf1', 'lo-wf2', 'lo-wf3', 'lo-sf1', 'lo-sf2', 'lo-if1', 'lo-rf1'];
for (const [scheme, width, calm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${calm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  const shot = async (sel, name) => { if (shots && !calm) await (await p.$(sel)).screenshot({ path: `${shots}/${name}-${scheme}-${width}.png` }) };
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: calm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', x => x.map(e => getComputedStyle(e).display))).some(d => d !== 'grid')) bad('a split is not two columns');
  const drawn = async when => {
    for (const f of FIG) {
      if (!await p.$(`#${f} svg`)) { bad(f + ' is empty'); continue }
      if (await p.$$eval(`#${f} svg text`, x => x.some(e => +e.getAttribute('font-size') < 12))) bad(f + ' has text under 12 px');
      const out = await p.$eval(`#${f} svg`, s => { const r = s.getBoundingClientRect(); return [...s.querySelectorAll('text')].filter(t => { const q = t.getBoundingClientRect(); return q.width && (q.left < r.left - 1 || q.right > r.right + 1) }).map(t => t.textContent) });
      if (out.length) bad(`${f} ${when}: text outside the drawing: ${out}`);
    }
  };
  await drawn('at load');
  for (const [card, play, list, n] of S) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(calm ? 700 : 1500);
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent)) === !!calm) bad(`${card} ${calm ? 'plays under reduced motion' : 'did not play in view'}`);
    const len = await p.$eval('#' + list, e => e.children.length); if (len !== n) bad(`${list} has ${len} items`);
    const seen = new Set();
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.getElementById(l).children[i].click(), list, i); await wait(700);
      seen.add(await p.$eval(`#${card} svg`, e => e.outerHTML));
      if (await p.$eval('#' + list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} does not mark step ${i}`);
      await shot('#' + card, `${card}-${i}`); await drawn('step ' + i);
    }
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
  }
  const txt = s => p.$eval(s, e => (e.innerText || [...e.querySelectorAll('text')].map(t => t.textContent).join(' ')).replace(/\s+/g, ' ')), set = (id, v) => p.evaluate((id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input')) }, id, v);
  const want = async (s, ...w) => { const t = await txt(s); for (const x of w) if (!t.includes(x)) bad(`${s} lacks "${x}": ${t}`) };
  await want('#lo-pb', '49, +14', '7, +1'); await set('lo-e', -11); await want('#lo-pb', '121, −22', '11, −1'); await set('lo-e', 0); await want('#lo-pb', '0, 0'); await set('lo-e', 7);
  await want('#lo-gb', '2 up, 2 down', '+650'); await set('lo-g', 119); await want('#lo-gb', '1 up, 4 down', '−3', 'pulls 0 2 ×');
  await want('#lo-gf1', '126.4'); await want('#lo-gf2', '25,199'); await set('lo-g', 180); await drawn('guess 180'); await set('lo-g', 54); await want('#lo-gf1', '89.8');
  await want('#lo-cb', '0.0025', '0.998', '0.005'); await set('lo-z', -2.5); await want('#lo-cb', '0.076', '0.924', '0.13'); await set('lo-z', 3); await want('#lo-cb', '0.953', '0.047', '0.004'); await set('lo-z', -6);
  await want('#lo-wf1', '0.523'); await set('lo-w', 1); await want('#lo-wf1', '0.18'); await drawn('weight 1'); await set('lo-w', 10); await drawn('weight 10'); await set('lo-w', 5);
  await want('#lo-rb', '−1', '1.313', '0.731'); await p.click('#lo-rs'); await want('#lo-rf1', '1.731', '1.269'); await want('#lo-rb', '0.462', '0.489'); await shot('#lo-rf1', 'pair');
  for (let i = 0; i < 9; i++) { await p.click('#lo-rs'); await drawn('pair ' + i) } await p.click('#lo-r0'); await want('#lo-rb', '1.313');
  if (shots && !calm) { const c = await p.$$('#t-read .card'); for (let i = 0; i < c.length; i++) await c[i].screenshot({ path: `${shots}/card${i}-${scheme}-${width}.png` }) }
  await p.$$eval('#t-read details', x => x.forEach(d => { d.open = true })); await wait(300);
  const r = await p.evaluate(() => ({ bad: (document.getElementById('t-read').innerText.match(/.{0,30}\b(NaN|Infinity|undefined)\b.{0,30}/g) || []), side: document.documentElement.scrollWidth > innerWidth, box: !document.getElementById('jsErr').hidden }));
  if (r.bad.length) bad(r.bad.join(' | ')); if (r.side) bad('sideways scroll'); if (r.box) bad('error box');
  if (shots && !calm) await p.screenshot({ path: `${shots}/full-${scheme}-${width}.png`, fullPage: true });
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
for (const id of ['s-logit', 's-logit-b', 'stg-zl', 'stg-ce', 'stg-bt', 'stg-ol', 's-rank', 's-marg', 's-lev', 's-cls', 't-fit']) {      // links from other pages and from the lesson
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 }); await p.goto(file + '#' + id); await wait(700);
  const r = await p.evaluate(id => { const e = document.getElementById(id), q = e && e.getBoundingClientRect(); return e ? [(e.closest('.tab') || e).hidden, q.top, q.height] : null }, id);
  if (!r || r[0] || r[1] < -60 || r[1] > 400 || !r[2]) problems.push(`#${id} does not open in view: ${r}`); await p.close();
}
{
  const p = await b.newPage(); await p.goto(file); const n = await p.$$eval('#t-read a[data-to]', a => a.filter(x => !document.getElementById(x.dataset.to)).map(x => x.dataset.to)); if (n.length) problems.push('links to nowhere: ' + n);
  const t = await p.$$eval('#t-adv h2, #t-adv summary', x => x.map(e => e.textContent.replace(/\s+/g, ' ').trim()));
  for (const w of ['Ranking losses: only the order counts', 'One axis for every classification loss: the margin', 'The level of the logits', 'Real logits from three small models']) if (!t.some(x => x.includes(w))) problems.push('Advanced has no title ' + w);
  await p.close();
}
await b.close(); console.log('problems', problems.length); problems.forEach(x => console.log(' -', x)); process.exit(problems.length ? 1 : 0);
