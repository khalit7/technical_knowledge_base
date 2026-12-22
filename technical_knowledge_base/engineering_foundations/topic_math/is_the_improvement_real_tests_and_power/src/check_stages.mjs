// The Reading tab's steppers play once in view, stop for the reader, draw every step from the list; none moves under reduced motion; every closed block
// opens; a hash inside another tab opens that tab; no error, NaN, undefined or sideways scroll. Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' }), N = JSON.parse(fs.readFileSync(path.join(here, 'out/numbers.json')));
// card, list, steps, text the last step must show
const S = [["nu", "nu", 5, /0\.081/], ["pv", "pv", 4, /36%/], ["pa", "pa", 3, /0\.417/], ["be", "be", 3, /80 of 100/], ["po", "po", 4, /97%/], ["cl", "cl", 3, /64 of 109/], ["ma", "ma", 4, /0\.068/], ["pe", "pe", 3, /25\.3%/], ["mt", "mt", 3, /0\.66/], ["ab", "ab", 3, /0\.0278/]];
const still = ["ivf"];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  const st = await p.evaluate(() => [Object.entries(TSD.dist).filter(([k]) => Math.abs(k) > 6).reduce((a, [, v]) => a + v, 0), Object.entries(TSD.thousand).filter(([k]) => Math.abs(k) > 6).reduce((a, [, v]) => a + v, 0), TSD.sets[0].filter((m, i) => m > TSD.sets[1][i]).length]);
  if (Math.abs(st[0] - N.twenty.p_flip) > 1e-5 || st[1] !== N.twenty.far_of_1000 || st[2] !== N.sets.found) bad('the figures and compute.py disagree: ' + st);
  for (const [k, l, n, last] of S) {
    const card = `#ts-${k}c`, ctl = `#ts-${k}k`, list = `#sx-${l}`;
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
  for (const f of still) { if (!(await p.$eval('#ts-' + f, e => e.querySelector('svg') && e.clientHeight > 80))) bad(f + ' is empty'); if (shots) await (await p.$('#ts-' + f)).screenshot({ path: `${shots}/${f}-${scheme}-${width}${rm ? 'r' : ''}.png` }) }
  for (const t of ['t-read', 't-adv', 't-lab', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(500);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.replace("come out as NaN", "").match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
  }
  for (const h of ['rd-s7', 'rd-s7b', 'rd-s8', 'rd-s8b', 'rd-s9']) { await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(300); if (!(await p.$eval('#t-adv', e => !e.hidden)) || Math.abs(await p.$eval('#' + h, e => e.getBoundingClientRect().top)) > 400) bad(`#${h} does not open its section`) }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
