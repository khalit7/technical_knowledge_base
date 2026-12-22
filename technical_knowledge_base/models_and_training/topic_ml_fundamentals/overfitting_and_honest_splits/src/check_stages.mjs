// The stepper plays once in view, stops for the reader and reaches every step from the list; it does not move under reduced motion; every figure is drawn; the split buttons and the
// Advanced controls work and give the numbers of the text; every closed block opens; no error, NaN, undefined or sideways scroll.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const FIG = ['os-pathf', 'os-dialf', 'os-onef', 'os-bvf', 'os-coinf', 'os-setf', 'os-cvf', 'os-lcf1', 'os-lcf2', 'os-morf', 'os-leakf', 'os-spf', 'os-timef', 'os-gsmf'];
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
  await p.$eval('#os-cvc', e => e.scrollIntoView({ block: 'center' })); await wait(calm ? 700 : 1500);
  if (/Pause/.test(await p.$eval('#os-cvk-p', e => e.textContent)) === !!calm) bad(`stepper ${calm ? 'plays under reduced motion' : 'did not play in view'}`);
  const seen = new Set(), n = await p.$eval('#sx-cv', e => e.children.length); if (n !== 7) bad('step list has ' + n);
  for (let i = 0; i < n; i++) {
    await p.evaluate(i => document.getElementById('sx-cv').children[i].click(), i); await wait(120); seen.add(await p.$eval('#os-cvc svg', e => e.outerHTML)); await drawn('os-cvf');
    if (await p.$eval('#sx-cv', l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`step ${i} not marked`); await shot('#os-cvc', 'cv-' + i);
  }
  if (seen.size !== n) bad(`${seen.size} pictures for ${n} steps`); if (/Pause/.test(await p.$eval('#os-cvk-p', e => e.textContent))) bad('still plays after a click');
  for (const m of [1, 2, 0]) { await p.click(`#os-spb button[data-m="${m}"]`); const k = await p.$eval('#os-spf svg', e => e.querySelectorAll('circle[stroke]').length - 1); if (k !== 6) bad(`split ${m}: ${k} held out`); await drawn('os-spf'); await shot('#os-spf', 'sp' + m) }
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => { d.open = true }) }, t); await wait(300);
    if (t === 't-adv') {
      for (const f of ['os-ddf', 'os-wff', 'os-wfs']) await drawn(f);
      const v = () => p.$eval('#os-wfn .v', e => e.textContent); if (!/^285,/.test(await v())) bad('weak features open at ' + await v());
      await p.click('#os-wfl button[data-m="0.1"]'); if (!/^6\.8/.test(await v())) bad('penalty 0.1: ' + await v()); await p.click('#os-wfl button[data-m="0"]');
      for (const k of ['decay05', 'decay1', 'even']) await p.click(`#os-wfb button[data-m="${k}"]`);
      for (const x of [1, 100, 40]) await p.evaluate(x => { const e = document.getElementById('os-wfp'); e.value = x; e.dispatchEvent(new Event('input')) }, x);
      await p.click('#os-ddb button[data-m="err"]'); await drawn('os-ddf'); await p.click('#os-ddb button[data-m="mse"]');
    }
    const q = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (q[0]) bad(`${t}: ${q[0]}`); if (q[1]) bad(`${t}: sideways scroll`);
    if (t !== 't-more' && shots && !calm) for (const s of await p.$$(`#${t} section`)) { const id = await s.evaluate(e => e.id), box = await s.evaluateHandle(e => e.closest('.s3sp') || e); await box.asElement().screenshot({ path: `${shots}/sec-${id}-${scheme}-${width}.png` }) }
  }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
