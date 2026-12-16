// Exercise every control on the page in headless Chrome and look for NaN, undefined, Infinity or script errors.
// Run from the repo root: node technical_knowledge_base/models_and_training/topic_rl/dynamic_programming/src/check_controls.mjs
import puppeteer from '../../../../../html_utils/node_modules/puppeteer/lib/esm/puppeteer/puppeteer.js';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const file = path.resolve(here, '../index.html');
const shots = path.resolve(here, '../.shots');
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0, checks = 0;
for (const [scheme, width] of [['light', 920], ['dark', 390]]) {
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }]);
  await p.goto('file://' + file);
  await p.$eval('button[data-t=t-read]', e => e.click());
  const scan = async (sel, tag) => {
    checks++;
    const t = await p.$eval(sel, e => e.innerText + ' ' + e.innerHTML);
    const m = t.match(/NaN|undefined|Infinity/);
    if (m) { bad++; console.log('BAD', scheme, tag, m[0], t.slice(Math.max(0, t.indexOf(m[0]) - 80), t.indexOf(m[0]) + 40)) }
  };
  const scrub = async (ctl, card, tag) => {
    const n = await p.$eval('#' + ctl + '-s', e => +e.max + 1);
    for (let i = 0; i < n; i += Math.max(1, Math.floor(n / 40))) { await p.$eval('#' + ctl + '-s', (e, i) => { e.value = i; e.dispatchEvent(new Event('input')) }, i); await scan('#' + card, tag + ' ' + i) }
    await p.$eval('#' + ctl + '-s', (e, i) => { e.value = i; e.dispatchEvent(new Event('input')) }, n - 1); await scan('#' + card, tag + ' last');
    for (const k of ['p', 'p', 'f', 'b']) await p.$eval('#' + ctl + '-' + k, e => e.click());
    await p.select('#' + ctl + '-v', '2');
    return n;
  };
  // Reading (the lesson): its six step-list figures and the small GPI copy
  for (const k of [2, 3, 4, 5, 6, 7]) await scrub('dl-f' + k + 'n', 'dl-f' + k + 'k', 'lesson fig ' + k);
  await scan('#dl-f1', 'lesson fig 1'); await scan('#dl-gpi-s', 'lesson small gpi');
  await p.$$eval('#t-read details', ds => ds.forEach(d => d.open = true)); await scan('#t-read', 'reading, all details open');
  // Advanced (the former Reading): student widgets
  await p.$eval('button[data-t=t-adv]', e => e.click());
  for (const m of ['mrp', 'unif', 'opt']) {
    await p.$eval('#rd-smM button[data-m="' + m + '"]', e => e.click());
    for (const g of [0, 50, 90, 100]) { await p.$eval('#rd-smG', (e, g) => { e.value = g; e.dispatchEvent(new Event('input')) }, g);
      for (let i = 0; i < 7; i++) { await p.$$eval('#rd-smP .rd-smN', (gs, i) => { const x = gs.find(n => +n.dataset.i === i); if (x) x.dispatchEvent(new MouseEvent('click', { bubbles: true })) }, i); await scan('#rd-sm', 'student ' + m + ' ' + g + ' ' + i) } }
  }
  for (const g of ['0.5', '0.9', '1']) { await p.select('#rd-mcG', g); for (const id of ['rd-mc1', 'rd-mc10', 'rd-mc100']) await p.$eval('#' + id, e => e.click()); await scan('#rd-mc', 'mc ' + g) }
  await p.$eval('#rd-mcR', e => e.click()); await scan('#rd-mc', 'mc reset');
  // corridor, every mode
  for (const m of ['sync', 'cba', 'abc', 'pe']) { await p.$eval('#dp-coM button[data-m="' + m + '"]', e => e.click()); await scrub('dp-coC', 'dp-co', 'corridor ' + m);
    if (width === 920) { await p.$eval('#dp-coC-s', e => { e.value = 3; e.dispatchEvent(new Event('input')) }); const el = await p.$('#dp-co'); await el.screenshot({ path: path.join(shots, `corr-${m}-${scheme}-${width}.png`) }) } }
  // contraction and curse
  for (const g of [50, 75, 90, 95, 99, 100]) { await p.$eval('#dp-ctG', (e, g) => { e.value = g; e.dispatchEvent(new Event('input')) }, g); await scan('#dp-ct', 'contraction ' + g) }
  if (true) { const el = await p.$('#dp-ct'); await el.screenshot({ path: path.join(shots, `contr-${scheme}-${width}.png`) }) }
  for (const [d, v, m] of [[1, 2, 2], [10, 10, 4], [20, 20, 20], [3, 5, 2]]) { for (const [k, x] of [['D', d], ['V', v], ['M', m]]) await p.$eval('#dp-cu' + k, (e, x) => { e.value = x; e.dispatchEvent(new Event('input')) }, x); await scan('#dp-cu', 'curse ' + d + ' ' + v + ' ' + m) }
  // the 3D stages: step each through every step (and every mode), reading the text beside it
  const stage = async (id, sel, tag) => { const n = await p.$eval('#' + id + '-r', e => +e.max + 1);
    for (let i = 0; i < n; i++) { await p.$eval('#' + id + '-f', e => e.click()); await scan(sel, tag + ' ' + i) } await p.$eval('#' + id + '-b', e => e.click()); return n };
  for (const m of ['vi', 'ql']) { await p.$eval('#rd-gwM button[data-m="' + m + '"]', e => e.click()); await stage('stg-gw', '#rd-gwN', 'gw ' + m) }
  await stage('stg-pe', '#dp-eval', 'policy evaluation');
  // the gambler (closed block), the depth blocks
  await p.$eval('#dp-gm', d => { d.open = true; d.dispatchEvent(new Event('toggle')) });
  for (const ph of ['0.25', '0.4', '0.45', '0.5', '0.55']) { await p.select('#dp-gmS', ph); await scan('#dp-gm', 'gambler ' + ph) }
  await p.$$eval('#t-adv details', ds => ds.forEach(d => d.open = true)); await scan('#t-adv', 'advanced, all details open');
  // Sweep lab
  await p.$eval('button[data-t=t-lab]', e => e.click());
  const meths = await p.$$eval('#sw-ma option', os => os.map(o => o.value));
  for (const w of ['sb44', 'silver', 'aima', 'maze']) {
    await p.select('#sw-w', w);
    const pairs = width === 920 ? meths.map((m, i) => [m, meths[(i + 1) % meths.length]]) : [['pi', 'vi'], ['ps', 'vi_rev'], ['pe', 'mpi3']];
    for (const [a, c] of pairs) { await p.select('#sw-ma', a); await p.select('#sw-mb', c); await scrub('sw-ctl', 't-lab', `lab ${w} ${a}/${c}`) }
    for (const th of ['0.01', '0.000001']) { await p.select('#sw-th', th); await scrub('sw-ctl', 't-lab', `lab ${w} th ${th}`) }
    await p.select('#sw-th', '0.0001');
    for (const g of [50, 90, 100]) { await p.$eval('#sw-g', (e, g) => { e.value = g; e.dispatchEvent(new Event('change')) }, g); await p.$eval('#sw-ctl-s', e => { e.value = 2; e.dispatchEvent(new Event('input')) }); await scan('#t-lab', `lab ${w} g ${g}`) }
    await p.$eval('#sw-ga .cell', e => e.dispatchEvent(new MouseEvent('click', { bubbles: true })));
    const cells = await p.$$('#sw-ga .cell'); if (cells.length > 5) await cells[5].click(); await scan('#sw-bk', 'backup ' + w);
    await p.select('#sw-ma', 'pi'); await p.select('#sw-mb', 'vi'); await p.$eval('#sw-ctl-s', e => { e.value = 3; e.dispatchEvent(new Event('input')) });
    const el = await p.$('#sw-cards'); await el.screenshot({ path: path.join(shots, `lab-${w}-${scheme}-${width}.png`) });
  }
  await p.$eval('button[data-t=t-more]', e => e.click()); await scan('#t-more', 'more');
  const err = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent);
  if (err || errs.length) { bad++; console.log('ERRORS', scheme, err, errs) }
  const side = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
  if (side) { bad++; console.log('SIDEWAYS SCROLL', scheme, width) }
  await p.close();
}
// autoplay (Khalid, 2026-11-06): under normal motion every animation and stage plays by itself once scrolled into view, and a mode switch replays it; the Sweep lab, a long replay the reader drives, never does
{ const p = await b.newPage(); await p.setViewport({ width: 920, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'no-preference' }]);
  await p.goto('file://' + file);
  const plays = async c => (await p.$eval('#' + c + '-p', e => e.getAttribute('aria-label'))) === 'Pause' || (await p.$eval('#' + c + '-s', e => +e.value)) > 0;
  for (const t of ['t-read', 't-adv', 't-lab']) { await p.$eval('button[data-t=' + t + ']', e => e.click());
    for (const c of await p.$$eval('#' + t + ' .an-ctl[id]', es => es.map(e => e.id))) { await p.$eval('#' + c, e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 2500));
      checks++; if (c === 'sw-ctl') { // the Sweep lab is a widget (long replay, outcome the point): it opens on frame 3 and never plays by itself
        if ((await p.$eval('#sw-ctl-p', e => e.getAttribute('aria-label'))) !== 'Play' || (await p.$eval('#sw-ctl-s', e => +e.value)) !== 3) { bad++; console.log('LAB MOVED BY ITSELF') } continue }
      if (!(await plays(c))) { bad++; console.log('DID NOT PLAY', c) } }
    for (const id of await p.$$eval('#' + t + ' .stg', es => es.map(e => e.id))) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 2000));
      checks++; if (!(await p.$eval('#' + id, e => +e.dataset.frames || 0))) { bad++; console.log('DID NOT PLAY', id) } } }
  await p.$eval('button[data-t=t-adv]', e => e.click());
  await p.$eval('#dp-coC-f', e => { e.scrollIntoView({ block: 'center' }); e.click() }); await p.$eval('#dp-coM button[data-m="cba"]', e => e.click()); await new Promise(r => setTimeout(r, 2500));
  checks++; if (!(await plays('dp-coC'))) { bad++; console.log('DID NOT REPLAY after mode switch', 'dp-coC') }
  await p.close(); }
await b.close();
console.log(`controls check: ${checks} scans, ${bad} problems`);
process.exit(bad ? 1 : 0);
