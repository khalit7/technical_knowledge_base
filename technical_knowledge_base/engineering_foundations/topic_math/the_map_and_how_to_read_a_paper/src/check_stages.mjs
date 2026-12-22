// The Reading tab's steppers play once in view, stop for the reader, draw every step from the list; none moves under reduced motion; every closed block opens; the slider
// moves its figure; a hash inside another tab opens that tab; no error, NaN, undefined or sideways scroll. Usage (repo root): node <page>/src/check_stages.mjs [shots dir]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), problems = [], b = await puppeteer.launch({ headless: 'shell' }), N = JSON.parse(fs.readFileSync(path.join(here, 'out/numbers.json')));
const S = [['mo', 8, /./], ['ce', 4, /0 \+ 2\.408 = 2\.408/], ['cu', 3, /0\.090 ± 0\.029/], ['wa', 3, /Newton: 1 jump/]];
for (const [scheme, width, rm] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, true]]) {
  const p = await b.newPage(), errs = [], tag = `${scheme} ${width}${rm ? ' reduced' : ''}`, bad = m => problems.push(`${tag}: ${m}`);
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }]);
  await p.goto(file); await p.click('#tabs button[data-t="t-read"]'); await wait(400);
  const L = await p.evaluate(() => window.MP_LIVE), c = N.curv; // the browser's numbers against compute.py
  for (const [n, a, want, tol] of [['KL at 0.5', L.kl5, 0.0117, 6e-5], ['bowl at 0.5', L.half5, 0.0102, 6e-5], ['best sat', L.best1, 0.212, 6e-4], ['best objective', L.obj1, 0.144, 6e-4], ['q(1-q)', L.v2, 0.0819, 6e-5]]) if (Math.abs(a - want) > tol) bad(`${n}: ${a}`);
  for (const [k, n, last] of S) {
    const card = `#mp-${k}c`, ctl = `#mp-${k}k`, list = `#sx-${k}`;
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
  for (const [v, t] of [[0, /1\.000/], [2, /0\.9995|1\.000/], [10, /0\.422/], [20, /0\.212/], [40, /0\.1/]]) { await p.$eval('#mp-rls', (e, v) => { e.value = v; e.dispatchEvent(new Event('input')) }, v); const o = await p.$eval('#mp-rln', e => e.textContent); if (!t.test(o)) bad(`slider ${v}: ${o}`); if (shots) await (await p.$('#mp-rlc')).screenshot({ path: `${shots}/rl${v}-${scheme}-${width}${rm ? 'r' : ''}.png` }) }
  for (const t of ['t-read', 't-notation', 't-adv', 't-grad', 't-more']) {
    await p.evaluate(t => { document.querySelector(`#tabs button[data-t="${t}"]`).click(); document.querySelectorAll(`#${t} details`).forEach(d => d.open = true) }, t); await wait(500);
    // NaN and inf are taught in words on this page, so there: no undefined anywhere, and no NaN in a drawing of the Reading tab
    const r = await p.evaluate(t => [(document.getElementById(t).innerText.match(t === 't-more' ? /.{0,20}\b(NaN|undefined|Infinity)\b.{0,20}/g : /.{0,20}\b(undefined|Infinity)\b.{0,20}/g) || []).join('|'), document.documentElement.scrollWidth > innerWidth, [...document.querySelectorAll('#t-read .pz-fig, #t-notation svg')].filter(e => /NaN|undefined|Infinity/.test(e.innerHTML)).length, (b => b && !b.hidden ? b.textContent : '')(document.getElementById('jsErr'))], t);
    if (r[0]) bad(`${t}: ${r[0]}`); if (r[1]) bad(`${t}: sideways scroll`); if (r[2]) bad(`${r[2]} drawings with NaN`); if (r[3]) bad(`${t}: error box ${r[3]}`);
    if (shots && !rm) await p.screenshot({ path: `${shots}/full-${t}-${width}.png`, fullPage: true });
  }
  // Notation decoder: the attention animation, both modes (from the root's checks)
  await p.evaluate(() => { document.querySelector('#tabs button[data-t="t-notation"]').click(); document.querySelector('#nd-pick button[data-eq="attn"]').click() }); await wait(300);
  await p.$eval('#nd-an', e => e.scrollIntoView({ block: 'center' })); await wait(1500);
  if (/Pause/.test(await p.$eval('#nd-an-ctl-p', e => e.textContent)) === !!rm) bad('attention animation: autoplay');
  for (const m of ['u', 's']) {
    await p.$eval(`#nd-an-mode button[data-m="${m}"]`, e => e.click()); await wait(100); await p.$eval('#nd-an-ctl-b', e => e.click());
    const n = await p.$eval('#nd-an-ctl-s', e => +e.max + 1), lis = await p.$eval(`#sx-nd-${m}`, e => e.hidden ? -1 : e.children.length); if (lis !== n) bad(`attention ${m}: ${n} steps, ${lis} items`);
    await p.evaluate(() => { const e = document.getElementById('nd-an-ctl-s'); e.value = 0; e.dispatchEvent(new Event('input')) });
    for (let k = 1; k < n; k++) { await p.$eval('#nd-an-ctl-f', e => e.click()); await wait(50) }
    const on = await p.$eval(`#sx-nd-${m}`, e => [...e.children].findIndex(l => l.classList.contains('on'))); if (on !== n - 1) bad(`attention ${m} marks ${on}`);
  }
  // Gradient lab: both replays are widgets that open on their last frame and never play by themselves
  await p.evaluate(() => document.querySelector('#tabs button[data-t="t-grad"]').click()); await wait(300);
  for (const [card, ctl] of [['gl-bpCard', 'gl-bpCtl'], ['gl-curvCard', 'gl-curvAnim']]) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1000);
    const r = await p.evaluate(c => { const s = document.getElementById(c + '-s'); return [document.getElementById(c + '-p').textContent, +s.value, +s.max] }, ctl);
    if (/Pause/.test(r[0])) bad(card + ' played by itself'); if (r[1] !== r[2]) bad(`${card} opened on frame ${r[1]} of ${r[2]}`);
  }
  for (const [h, t] of [['mp-ce', 't-read'], ['mp-r3', 't-read'], ['nd-eq-elbo', 't-notation'], ['nd-conv', 't-notation'], ['rd-step', 't-adv'], ['rd-eq', 't-adv'], ['rd-hats', 't-adv'], ['rd-gloss', 't-adv'], ['gl-bugs', 't-grad'], ['gl-curv', 't-grad']]) { await p.goto('about:blank'); await p.goto(file + '#' + h); await wait(400); if (!(await p.$('#' + h))) { bad('no #' + h); continue } if (!(await p.$eval('#' + t, e => !e.hidden)) || Math.abs(await p.$eval('#' + h, e => e.getBoundingClientRect().top)) > 400 && !(await p.evaluate(() => scrollY + innerHeight > document.documentElement.scrollHeight - 5))) bad(`#${h} does not open its section`) }
  if (errs.length) bad(errs.join(' | ')); await p.close();
}
await b.close(); console.log('problems ' + problems.length); problems.forEach(x => console.log(' - ' + x)); process.exit(problems.length ? 1 : 0);
