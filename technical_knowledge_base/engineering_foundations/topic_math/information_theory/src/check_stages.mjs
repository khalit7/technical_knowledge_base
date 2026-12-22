// The Reading tab's steppers play once in view, stop for the reader, draw every step from the list; none moves under reduced motion; every closed block
// opens; a hash inside another tab opens that tab; no error, NaN, undefined or sideways scroll. Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' }), N = JSON.parse(fs.readFileSync(path.join(here, 'out/numbers.json')));
// card, list, steps, text the last step must show
const S = [["su", "x-su", 4, /3\.473/], ["en", "x-en", 4, /1\.75/], ["ce", "x-ce", 3, /1\.658/], ["kl", "x-kl", 4, /0\.0001/], ["di", "x-di", 3, /0\.605/]];
const still = ["hsf", "ppf", "bbf", "flf"];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  const kl = await p.evaluate(() => window.XE_KL); // the figure's floor and shares against compute.py
  if (Math.abs(kl[0] - N.habit.H) > 1e-9 || kl[1].some((v, i) => Math.abs(v - N.model.terms[i]) > 1e-9)) bad('floor or shares differ from compute.py');
  for (const [k, l, n, last] of S) {
    const card = `#xe-${k}c`, ctl = `#xe-${k}k`, list = `#sx-${l}`;
    await p.$eval(card, e => e.scrollIntoView({ block: 'center' })); await wait(rm ? 700 : 1300);
    const playing = /Pause/.test(await p.$eval(ctl, e => e.textContent)); if (playing === !!rm) bad(`${card} ${rm ? 'plays under reduced motion' : 'did not play in view'}`);
    const seen = new Set(), len = await p.$eval(list, e => e.children.length); if (len !== n) bad(`${list} has ${len} items`);
    for (let i = 0; i < n; i++) {
      await p.evaluate((l, i) => document.querySelector(l).children[i].click(), list, i); await wait(80);
      seen.add(await p.$eval(card, (e, c) => { const x = e.cloneNode(true); x.querySelector(c)?.remove(); return x.innerHTML.replace(/mwc\d+/g, '') }, ctl));
      if (await p.$eval(list, l => [...l.children].findIndex(x => x.classList.contains('on'))) !== i) bad(`${list} does not mark step ${i}`);
      if (shots) await (await p.$(card)).screenshot({ path: `${shots}/${k}${i}-${scheme}-${width}${rm ? 'r' : ''}.png` });
    }
    if (/Pause/.test(await p.$eval(ctl, e => e.textContent))) bad(`${card} still plays after a click`);
    if (seen.size !== n) bad(`${card}: ${seen.size} pictures for ${n} steps`);
    if (!last.test(await p.$eval(card, e => e.textContent))) bad(`${card}: last step lacks ${last}`);
  }
  for (const f of still) { if (!(await p.$eval('#xe-' + f, e => e.querySelector('svg') && e.clientHeight > 80))) bad(f + ' is empty'); if (shots) await (await p.$('#xe-' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}${rm ? 'r' : ''}.png` }) }
  for (const t of ['t-read', 't-adv', 't-lab', 't-real', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(500);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
  }
  if (width === 920) for (const h of ['it-top', 'it-top-more', 'it-s1', 'it-s1-ent', 'it-s1-surf', 'it-s2', 'it-s2-more', 'it-s3', 'it-s3-loss', 'it-s4', 'it-s4-use', 'it-s5', 'it-s5-dist', 'it-s6', 'it-s6-real', 'it-s6-more', 'it-s7', 'it-s7-ac', 'it-s7-lad', 'it-s7-more', 'it-s8', 'it-s8-kl', 'it-s8-dpi', 'it-s9', 'it-nce-card', 'it-s9-more', 'it-s10', 'it-s10-more', 'it-s11', 'it-s11-bias', 'it-s11-mi', 'it-s11-check', 'it-s12', 'stg-hero', 'stg-ent', 'stg-kl', 'stg-mi']) { await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(300); if (!(await p.$eval('#t-adv', e => !e.hidden)) || Math.abs(await p.$eval('#' + h, e => e.getBoundingClientRect().top)) > 400 && !(await p.evaluate(() => innerHeight + scrollY > document.documentElement.scrollHeight - 5))) bad(`#${h} does not open its section`) }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
