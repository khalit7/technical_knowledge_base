// The figures of the Advanced and Coefficient paths tabs (the lesson's own: check_lesson.mjs). Screenshots of each visual for review, and a scripted pass over every control, animation and 3D stage step (script errors, NaN, undefined, Infinity); motion rules at the end.
// Run from the repo root: node technical_knowledge_base/models_and_training/topic_ml_fundamentals/regularisation/src/check_page.mjs [outdir]
import puppeteer from '../../../../../html_utils/node_modules/puppeteer/lib/esm/puppeteer/puppeteer.js';
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), page = path.join(here, '..', 'index.html');
const out = process.argv[2] || path.join(here, '..', '.shots'); fs.mkdirSync(out, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell' }); const errs = []; let bad = 0, scans = 0;
const wait = ms => new Promise(r => setTimeout(r, ms));
for (const [scheme, width] of [['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 1000 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }]);
  await p.goto('file://' + page); await wait(300); await p.click('button[data-t="t-adv"]'); await wait(200);
  const scan = async (sel, what) => { scans++; const t = await p.$eval(sel, e => e.innerText + ' ' + [...e.querySelectorAll('svg text')].map(x => x.textContent).join(' ') + ' ' + [...e.querySelectorAll('[style]')].map(x => x.getAttribute('style')).join(' ') + ' ' + [...e.querySelectorAll('path,line,circle,rect')].map(x => [...x.attributes].map(a => a.value).join(' ')).join(' '));
    if (/NaN|undefined|Infinity/.test(t)) { bad++; const m = t.match(/.{0,60}(NaN|undefined|Infinity).{0,60}/); console.log('BAD', what, m && m[0]) } };
  const shot = async (sel, name) => { const el = await p.$(sel); await el.scrollIntoView(); await wait(150); await el.screenshot({ path: path.join(out, name + '-' + scheme + '-' + width + '.png') }) };
  const slide = async (sel, v) => p.$eval(sel, (e, v) => { e.value = v; e.dispatchEvent(new Event('input')) }, v);
  const stepAll = async (card, ctl, groups) => {
    const combos = [[]]; for (const g of groups) { const bs = await p.$$(g + ' button'); const nx = []; for (const c of combos) for (let i = 0; i < bs.length; i++) nx.push(c.concat([[g, i]])); combos.splice(0, combos.length, ...nx) }
    for (const c of combos) { for (const [g, i] of c) { const bs = await p.$$(g + ' button'); await bs[i].click(); await wait(20) }
      const n = await p.$eval('#' + ctl + '-s', e => +e.max + 1);
      for (let k = 0; k < n; k++) { await slide('#' + ctl + '-s', k); await scan('#' + card, card + ' ' + JSON.stringify(c) + ' s' + k) } }
  };
  // reduced motion (emulated here): nothing moves by itself; every step slider stays where it opened
  { const v0 = await p.$$eval('.an-ctl input[type=range]', es => es.map(e => e.id + '=' + e.value)); await wait(1500);
    const v1 = await p.$$eval('.an-ctl input[type=range]', es => es.map(e => e.id + '=' + e.value)); if (v0.join() !== v1.join()) { bad++; console.log('BAD moved under reduced motion', v0, v1) } }
  // hero: both runs
  for (const v of ['none', 'drop']) { await p.click('#hr-m button[data-v="' + v + '"]'); await scan('#hr-card', 'hero ' + v); await shot('#hr-card', 'hr-' + v) }
  // held-out error (moved from the Coefficient paths tab)
  for (const v of [20, 40, 100, 400]) { await slide('#ho-m', v); await wait(400); await scan('#ho-card', 'ho ' + v) }
  await slide('#ho-m', 40); await wait(400); await shot('#ho-card', 'ho-40');
  // the three 3D stages (Figs. 2 to 4): every step (their motion is checked by check_stages.mjs)
  for (const id of ['stg-ge', 'stg-wd', 'stg-dr']) { const n = await p.$eval('#' + id + '-r', e => +e.max + 1);
    for (let k = 0; k < n; k++) { await slide('#' + id + '-r', k); await scan('#' + id, id + ' s' + k) } await scan('#sx-' + id.slice(4), 'list ' + id) }
  // geometry animation: every method x pair x step
  await stepAll('ge-card', 'ge-ctl', ['#ge-p', '#ge-m']);
  for (const [pr, m, k] of [['bp', 'lasso', 5], ['bp', 'ridge', 5], ['s12', 'lasso', 3], ['s12', 'gd', 4], ['bp', 'gd', 6], ['bp', 'enet', 6]]) {
    await p.click('#ge-p button[data-v="' + pr + '"]'); await p.click('#ge-m button[data-v="' + m + '"]'); await slide('#ge-ctl-s', k); await shot('#ge-card', 'ge-' + pr + '-' + m) }
  await stepAll('da-card', 'da-ctl', ['#da-m']);
  for (const [m, k] of [['inv', 3], ['orig', 7], ['bug', 7]]) { await p.click('#da-m button[data-v="' + m + '"]'); await slide('#da-ctl-s', k); await shot('#da-card', 'da-' + m) }
  for (const v of ['shift', 'rot', 'noise', 'cut', 'flip', 'mix', 'cutmix']) { await p.click('#au-t button[data-v="' + v + '"]'); await p.click('#au-draw'); await scan('#au-card', 'aug ' + v) }
  await slide('#au-l', 0.35); await scan('#au-card', 'aug lam'); await shot('#au-card', 'au-cutmix'); await p.click('#au-t button[data-v="mix"]'); await shot('#au-card', 'au-mix');
  for (const id of ['mnist', 'zhang', 'imnet', 'c100', 'noise']) { await p.click('#ef-s button[data-v="' + id + '"]'); await scan('#ef-card', 'ef ' + id); if (id === 'c100' || id === 'noise') await shot('#ef-card', 'ef-' + id) }
  // coefficient paths tab
  await p.click('button[data-t="t-path"]'); await wait(300);
  for (const m of ['lasso', 'ridge', 'enet']) for (const x of ['lam', 't']) { await p.click('#pa-m button[data-v="' + m + '"]'); await p.click('#pa-x button[data-v="' + x + '"]');
    for (const v of [0, 250, 560, 800, 1000]) { await slide('#pa-l', v); await scan('#pa-card', 'path ' + m + x + v) } }
  await slide('#pa-r', 0.2); await scan('#pa-card', 'path rho');
  await p.click('#pa-m button[data-v="lasso"]'); await p.click('#pa-x button[data-v="t"]'); await slide('#pa-l', 560); await shot('#pa-card', 'pa-lasso-t');
  await p.click('#pa-m button[data-v="ridge"]'); await p.click('#pa-x button[data-v="lam"]'); await shot('#pa-card', 'pa-ridge');
  // dropout ensemble (Advanced, A4)
  await p.click('button[data-t="t-adv"]'); await wait(300);
  const picks = await p.$$('#dr-pick button');
  for (let i = 0; i < picks.length; i++) { await picks[i].click(); await wait(30); for (const k of [0, 4, 15, 29]) { await slide('#dr-ctl-s', k); await scan('#dr-card', 'drop pick ' + i + ' s' + k) } }
  await (await p.$$('#dr-pick button'))[0].click(); await slide('#dr-ctl-s', 29); await shot('#dr-card', 'dr-amb');
  await p.$eval('#mc-dp', d => { d.open = true }); await wait(300); await scan('#mc-card', 'mc'); await shot('#mc-card', 'mc');
  if (scheme === 'light') { await p.click('#mc-run'); await wait(9000); await scan('#mc-card', 'mc live'); await shot('#mc-card', 'mc-live'); console.log('live run:', await p.$eval('#mc-st', e => e.textContent)) }
  await p.click('button[data-t="t-more"]'); await wait(200); await scan('#t-more', 'more');
  const errbox = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent); if (errbox) { errs.push('errbox: ' + errbox) }
  await p.close();
}
// normal motion (inverted 2026-11-10 from the old never-autoplay check): the step animation (da-card) plays by itself once in view;
// the two explorers (ge-card, dr-card) are widgets and never move by themselves
{ const p = await b.newPage(); await p.setViewport({ width: 920, height: 900 }); await p.goto('file://' + page); await wait(300);
  await p.click('button[data-t="t-adv"]'); await wait(200); // the page remembers the last tab opened above
  await p.$eval('#da-card', e => e.scrollIntoView({ block: 'center' })); await wait(1800);
  if (!/Pause/.test(await p.$eval('#da-ctl-p', e => e.getAttribute('aria-label') + e.textContent))) { bad++; console.log('BAD da-card did not play in view') }
  for (const id of ['ge-ctl', 'dr-ctl']) { const v0 = await p.$eval('#' + id + '-s', e => e.value); await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(1800);
    if ((await p.$eval('#' + id + '-s', e => e.value)) !== v0) { bad++; console.log('BAD explorer moved by itself', id) } }
  console.log('normal motion: the step animation plays in view, the explorers wait'); await p.close() }
await b.close();
console.log('scans', scans, 'bad', bad, 'errors', JSON.stringify(errs));
process.exit(bad || errs.length ? 1 : 0);
