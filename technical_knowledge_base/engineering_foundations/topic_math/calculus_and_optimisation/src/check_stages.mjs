// The Reading tab's three steppers play once in view, stop for the reader and reach every step from the list; none moves under reduced motion;
// the sharpness figure answers to every step size; every closed block opens; no error, NaN, undefined or sideways scroll.
// Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' });
const S = [['gd-lic', 'gd-lik-p', 'sx-gd-li', 5, 'svg'], ['gd-hec', 'gd-hek-p', 'sx-gd-he', 4, 'svg'], ['gd-coc', 'gd-cok-p', 'sx-gd-co', 4, 'svg']];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);   // the page remembers its last tab
  if (width === 1400 && (await p.$$eval('#t-read .s3sp', x => x.map(e => getComputedStyle(e).display))).some(d => d !== 'grid')) bad('a split is not two columns');
  for (const [card, play, list, n, kind] of S) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(rm ? 700 : 1500);
    const playing = /Pause/.test(await p.$eval('#' + play, e => e.textContent));
    if (playing === !!rm) bad(`${card} ${rm ? 'plays under reduced motion' : 'did not play in view'}`);
    const len = await p.$eval('#' + list, e => e.children.length); if (len !== n) bad(`${list} has ${len} items`);
    const seen = new Set();
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.getElementById(l).children[i].click(), list, i); await wait(kind === 'canvas' && !rm ? 1800 : 120);
      seen.add(await p.$eval(`#${card} ${kind}`, e => e.tagName === 'CANVAS' ? e.toDataURL() : e.outerHTML.replace(/mwc\d+/g, '')));
      if (await p.$eval('#' + list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} does not mark step ${i}`);
      if (shots && !rm) await (await p.$('#' + card)).screenshot({ path: `${shots}/${card}-${i}-${scheme}-${width}.png` });
    }
    if (/Pause/.test(await p.$eval('#' + play, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
  }
  for (const [e, v] of [['0.02', '100'], ['0.05', '40'], ['0.1', '20'], ['0.3', '6.667'], ['0.2', '10']]) { await p.$eval(`#rd-eos-seg button[data-m="${e}"]`, x => x.click()); const t = await p.$eval('#rd-eos-out', x => x.textContent); if (!t.includes(v)) bad(`sharpness, step ${e}: ${t}`) }
  if (shots && !rm) for (const f of ['gd-stc', 'gd-sec', 'gd-tac', 'gd-toc', 'gd-moc', 'gd-hvc', 'rd-eos-card']) await (await p.$('#' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}.png` });
  for (const t of ['t-read', 't-adv', 't-lab', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(300);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN(?!, the step)|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
    if (shots && !rm && width !== 920) await p.screenshot({ path: `${shots}/page-${t}-${scheme}-${width}.png`, fullPage: true });
  }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
