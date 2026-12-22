// Both steppers play once in view, stop for the reader and reach every step from the list; they do not move under reduced motion; every figure is drawn, its labels inside and not on each other;
// the filter's answers in the browser are those of the text; every closed block opens; no error, NaN, undefined or sideways scroll.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const FIG = ['cv-twof', 'cv-exf', 'cv-slf', 'cv-mvf', 'cv-twm', 'cv-shf', 'cv-psf', 'cv-acf', 'cv-phf', 'cv-rff', 'cv-trf', 'cv-lef', 'cv-enf'], STEP = [['cv-slc', 'cv-slk', 'cv-slf', 'sx-sl', 5], ['cv-rfc', 'cv-rfk', 'cv-rff', 'sx-rf', 4]];
for (const [scheme, width, calm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${calm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  const shot = async (sel, name) => { if (shots && !calm) await (await p.$(sel)).screenshot({ path: `${shots}/${name}-${scheme}-${width}.png` }) };
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: calm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', x => x.map(e => getComputedStyle(e).display))).some(d => d !== 'grid')) bad('a split is not two columns');
  const drawn = async f => {
    if (!await p.$(`#${f} svg`)) return bad(f + ' is empty');
    if (await p.$$eval(`#${f} svg text`, x => x.some(e => +e.getAttribute('font-size') < 11))) bad(f + ' has text under 11 px');
    const out = await p.$$eval(`#${f} svg`, x => x.flatMap(s => { const r = s.getBoundingClientRect(); return [...s.querySelectorAll('text')].filter(t => { const q = t.getBoundingClientRect(); return q.width && (q.left < r.left - 1.5 || q.right > r.right + 1.5 || q.bottom > r.bottom + 1.5 || q.top < r.top - 1.5) }).map(t => t.textContent) }));
    if (out.length) bad(`${f}: text outside the figure: ${out.join(' | ')}`);
    const hit = await p.$$eval(`#${f} svg`, x => x.flatMap(s => { const t = [...s.querySelectorAll('text')].map(e => [e.textContent, e.getBoundingClientRect()]).filter(a => a[1].width), o = []; for (let i = 0; i < t.length; i++) for (let j = i + 1; j < t.length; j++) { const a = t[i][1], b = t[j][1]; if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 4) o.push(t[i][0] + ' / ' + t[j][0]) } return o }));
    if (hit.length) bad(`${f}: labels overlap: ${hit.join(' | ')}`);
  };
  for (const f of FIG) await drawn(f);
  if (shots) for (const f of FIG) await shot('#' + f, f);
  for (const [card, ctl, fig, list, want] of STEP) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(calm ? 700 : 1500);
    if (/Pause/.test(await p.$eval(`#${ctl}-p`, e => e.textContent)) === !!calm) bad(`${card} ${calm ? 'plays under reduced motion' : 'did not play in view'}`);
    const seen = new Set(), n = await p.$eval('#' + list, e => e.children.length); if (n !== want) bad(list + ' has ' + n);
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.getElementById(l).children[i].click(), list, i); await wait(120); seen.add(await p.$eval(`#${card} svg`, e => e.outerHTML)); await drawn(fig);
      if (await p.$eval('#' + list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} ${i} not marked`); await shot('#' + card, `${list}-${i}`);
    }
    if (seen.size !== n) bad(`${seen.size} pictures for ${n} steps of ${list}`); if (/Pause/.test(await p.$eval(`#${ctl}-p`, e => e.textContent))) bad(card + ' still plays after a click');
  }
  const R = JSON.stringify(await p.evaluate(() => CV_R)); if ((await p.evaluate(() => CV_TWO.join())) !== '9,-1') bad('the two-map filter'); if (R !== '[[[4,-2,-1,0],[-2,6,-2,-1],[-1,-2,4,-1],[0,-1,-1,2]],[[0,-1,-2,6],[0,0,-1,-2],[0,0,0,-1],[0,0,0,0]]]') bad('maps in the browser: ' + R);
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => { d.open = true }) }, t); await wait(300);
    const q = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (q[0]) bad(`${t}: ${q[0]}`); if (q[1]) bad(`${t}: sideways scroll`);
    if (t !== 't-more' && shots && !calm) for (const s of await p.$$(`#${t} section`)) { const id = await s.evaluate(e => e.id), box = await s.evaluateHandle(e => e.closest('.s3sp') || e); await box.asElement().screenshot({ path: `${shots}/sec-${id}-${scheme}-${width}.png` }) }
  }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
