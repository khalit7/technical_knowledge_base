// The Reading tab's steppers play once in view, stop for the reader, draw every step from the list; none moves under reduced motion; every closed block
// opens; a hash inside another tab opens that tab; no error, NaN, undefined or sideways scroll. Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' }), N = JSON.parse(fs.readFileSync(path.join(here, 'out/numbers.json')));
// card, list, steps, text the last step must show
const S = [['ad', 'ad', 5, /−28\.4/], ['gu', 'gu', 5, /2\.274/], ['sc', 'sc', 4, /2\.27/], ['wa', 'wa', 7, /36 is now at 10\.0/], ['kl', 'kl', 4, /1\.399/], ['gd', 'gd', 3, /13\.686/], ['fl', 'fl', 4, /average speed/]];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  const lv = await p.evaluate(() => ({ e: DF.guess(5.2, 8), w: DF.share(5.2, 8), paths: DF.paths, guided: DF.guided || null, v: DF.speed(5.2 / 9, 8 / 9), ends: DF.ends })), off = (a, b, t = 1e-6) => Math.abs(a - b) > t; // the browser against compute.py
  if (off(lv.e, N.one.noise) || off(lv.w[1], N.one.share[1]) || off(lv.v, N.flow.avg) || ['-90', '-45', '-12', '15', '36', '80'].some((k, i) => N.picture[k].some((v, j) => off(v, lv.paths[i][j], 1e-5)))) bad('the browser and compute.py differ');
  if (lv.ends.some(v => Math.min(Math.abs(v + 5), Math.abs(v - 10)) > .1) || lv.ends.filter(v => v > 0).length !== 2) bad('ends of the straight-road walk: ' + lv.ends);
  for (const [k, l, n, last] of S) {
    const card = `#df-${k}c`, ctl = `#df-${k}k`, list = `#sx-${l}`;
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
  for (const t of ['t-read', 't-adv', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(500);
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(/.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`);
  }
  await p.evaluate(() => document.querySelector('#tabs button[data-t="t-adv"]').click()); await wait(300); // the Advanced tab's controls
  for (const [m, t, re] of [['linear', 200, /0\.6590/], ['cosine', 500, /0\.4938/]]) { await p.evaluate((m, t) => { document.querySelector(`#vi-sch-seg button[data-m="${m}"]`).click(); const e = document.getElementById('vi-sch-t'); e.value = t; e.dispatchEvent(new Event('input')) }, m, t); if (!re.test(await p.$eval('#vi-sch-out', e => e.textContent))) bad('schedule widget: ' + await p.$eval('#vi-sch-out', e => e.textContent)) }
  if (shots) { let j = 0; for (const c of await p.$$('#t-adv .card')) await c.screenshot({ path: `${shots}/adv${j++}-${scheme}-${width}${rm ? 'r' : ''}.png` }) }
  for (const h of ['vi-top', 'vi-s1', 'vi-s3', 'vi-s5', 'vi-s6', 'vi-s7', 'vi-d-kl', 'vi-d-flow', 'vi-d-elbo', 'vi-d-fm', 'el-card', 'el-opt-card', 'vi-m-sys', 'vi-s9']) { await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(300); if (!(await p.$eval('#t-adv', e => !e.hidden)) || !(await p.$eval('#' + h, e => { const r = e.getBoundingClientRect(); return r.top > -20 && r.top < innerHeight && (e.tagName !== 'DETAILS' || e.open) }))) bad(`#${h} does not open its section`) }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
