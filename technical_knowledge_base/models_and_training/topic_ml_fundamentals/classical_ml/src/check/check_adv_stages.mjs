// The 2026-11-06 rollout checks for Classical ML (2026-11-10), adapted from Activation functions' check_stages.mjs.
// Three 3D stages (Fig. 1 a tree grown depth by depth, Fig. 2 one tree, a forest and boosting, Fig. 3 the SVM score as a height; PCA, clustering and
// the isolation forest went to lesson 6, without_labels, on 2026-12-22) play by themselves once scrolled into view, step to their
// last step with one step-list item per step in every mode, stop redrawing off screen and never move under reduced motion; the search figure is a
// widget (no autoplay, no step list) that opens on its last trial. No errors, NaN, undefined or sideways scroll; splits are two columns at 1400 px
// and one below 1100 px. The numbers written in the step lists as static text (data-tr, data-en, data-sv spans) equal what the
// scenes compute from the page's data, and some are compared with scikit-learn's numbers in inputs/recompute.json or recomputed here.
// usage (from the repo root): node technical_knowledge_base/models_and_training/topic_ml_fundamentals/classical_ml/src/check/check_adv_stages.mjs [shots dir]
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(here, '../../../../../../html_utils/package.json'));
const puppeteer = require('puppeteer');
const html = path.resolve(here, '../../index.html'), file = 'file://' + html, shots = process.argv[2] || path.resolve(here, '../../.shots');
const REF = JSON.parse(fs.readFileSync(path.resolve(here, '../inputs/recompute.json'), 'utf8'));
fs.mkdirSync(shots, { recursive: true });
// 3D stages and their modes: [mode button selector or '', step list]
const STAGES = [['stg-tr', [['', 'sx-tr']]],
  ['stg-en', [['', 'sx-en-rf'], ['#enM [data-m="gb"]', 'sx-en-gb'], ['#enM [data-m="tree"]', 'sx-en-tree'], ['#enM [data-m="rf"]', 'sx-en-rf']]],
  ['stg-sv', [['', 'sx-svl'], ['#svM [data-k="svmr"]', 'sx-svr'], ['#svM [data-k="svml"]', 'sx-svl']]]];
const KINDS = ['tr', 'en', 'sv'];
const wait = ms => new Promise(r => setTimeout(r, ms));
const problems = [];
const raw = fs.readFileSync(html, 'utf8'), staticSpans = {};
for (const m of raw.matchAll(/<span data-(tr|en|sv)="([\w.]+)">(.*?)<\/span>/g)) staticSpans[m[1] + ':' + m[2]] = m[3].replace(/<[^>]+>/g, '');
if (Object.keys(staticSpans).length < 60) problems.push(`only ${Object.keys(staticSpans).length} data spans found in the step lists`);
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto(file); await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto(file); await wait(400); await p.click('#tabs button[data-t="t-adv"]'); await wait(400);   // since 2026-12-22 these drawings are in the Advanced tab
  const tag = `${scheme} ${width}`, shoot = width === 1400 || width === 390;
  const audit = async (where, tab = 't-adv') => {
    const r = await p.evaluate(tab => { const c = document.getElementById(tab).cloneNode(true); c.querySelectorAll('pre,code').forEach(x => x.remove());
      const t = c.innerText;
      return { bad: (t.match(/.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/g) || []), side: document.documentElement.scrollWidth > innerWidth, box: (b => b && !b.hidden ? b.textContent : '')(document.getElementById('jsErr')) } }, tab);
    if (r.bad.length) problems.push(`${tag} ${where}: ${r.bad.join(' | ')}`); if (r.side) problems.push(`${tag} ${where}: sideways scroll`); if (r.box) problems.push(`${tag} ${where}: error box ${r.box}`);
  };
  const cols = await p.$$eval('#t-adv .s3sp', xs => xs.map(x => getComputedStyle(x).display));
  if (width === 1400 && (cols.length < 8 || cols.some(c => c !== 'grid'))) problems.push(`${tag}: a split is not two columns (${cols})`);
  if (width < 1100 && cols.some(c => c === 'grid')) problems.push(`${tag}: a split is two columns below 1100 px`);
  if (width === 1400) {
    const over = await p.$$eval('.tab .s3R', xs => xs.map(x => { const r = x.getBoundingClientRect(), k = x.firstElementChild && x.firstElementChild.getBoundingClientRect(); return k && r.width && (k.right > r.right + 1 || k.left < r.left - 1) ? x.innerHTML.slice(0, 40) : '' }).filter(Boolean));
    over.forEach(o => problems.push(`${tag}: right-column content wider than its column: ${o}`));
    const live = await p.evaluate(K => Object.fromEntries([...document.querySelectorAll(K.map(k => '[data-' + k + ']').join(','))].map(e => { const k = K.find(x => e.dataset[x] != null); return [k + ':' + e.dataset[k], e.textContent] })), KINDS);
    for (const [k, v] of Object.entries(live)) if (staticSpans[k] == null) problems.push(`span ${k} missing from the static page`); else if (staticSpans[k] !== v) problems.push(`span ${k}: static "${staticSpans[k]}" but the data gives "${v}"`);
    // against scikit-learn (recompute.py) and independent recomputes
    const r = await p.evaluate(REF => { const out = [], q = s => (document.querySelector(s) || {}).textContent, pc = v => (100 * v).toFixed(1) + '%';
      // tree depths: scikit-learn's accuracies and leaf counts
      [[1, 1], [2, 2], [3, 3], [4, 4], [6, 5]].forEach(([dep, i]) => { const t = REF.tree_depth.find(x => x.depth === dep); if (pc(t.test) !== q(`[data-tr="te${i}"]`)) out.push(`tree depth ${dep} test ${q(`[data-tr="te${i}"]`)} vs sklearn ${pc(t.test)}`); if (q(`[data-tr="l${i}"]`) != null && String(t.leaves) !== q(`[data-tr="l${i}"]`)) out.push(`tree depth ${dep} leaves`) });
      if (pc(REF.cancer_majority_test) !== q('[data-tr="te0"]')) out.push('depth 0 test accuracy');
      // mcycle: one tree and boosting equal scikit-learn's held-out errors
      [['tree', 0, '1'], ['tree', 1, '2'], ['tree', 2, '4'], ['gb', 0, '1'], ['gb', 1, '2'], ['gb', 2, '5'], ['gb', 3, '20']].forEach(([m, i, k]) => { const v = REF.mcycle[m][k][1].toFixed(0); if (v !== q(`[data-en="${m}${i}b"]`)) out.push(`mcycle ${m} ${k}: ${q(`[data-en="${m}${i}b"]`)} vs sklearn ${v}`) });
      // SVM: support vectors within 2 of libsvm's, margins within 0.02, accuracies equal at C = 1 (libsvm's borderline points differ, README)
      [['l', 'linear', [0.01, 0.1, 1, 100]], ['r', 'rbf', [0.01, 0.1, 1, 100]]].forEach(([s, k, C]) => C.forEach((c, i) => { const ref = REF.svm_moons[k + '_' + c];
        if (Math.abs(ref.nsv - +q(`[data-sv="${s}${i}n"]`)) > 2) out.push(`svm ${k} C ${c}: ${q(`[data-sv="${s}${i}n"]`)} support vectors vs ${ref.nsv}`);
        if (ref.margin && Math.abs(ref.margin - +q(`[data-sv="${s}${i}m"]`)) > .02) out.push(`svm ${k} C ${c}: margin`);
        const tr = q(`[data-sv="${s}${i}tr"]`); if (tr && tr !== pc(ref.train)) out.push(`svm ${k} C ${c}: training ${tr} vs ${pc(ref.train)}`) }));
      return out }, REF);
    r.forEach(x => problems.push(`${tag}: ${x}`));
  }
  // every stage and animation plays once scrolled into view; the search widget does not
  for (const [id] of STAGES) {
    await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(2400);
    if (!((await p.$eval('#' + id, e => +e.dataset.frames || 0)) > 0)) problems.push(`${tag}: ${id} did not play when scrolled into view`);
    if (shoot) await (await p.$('#' + id)).screenshot({ path: `${shots}/x-${id}-autoplay-${scheme}-${width}.png` });
  }
  { await p.$eval('#rd-hpc', e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const r = await p.evaluate(() => [document.getElementById('rd-hpC-p').getAttribute('aria-label'), +document.getElementById('rd-hpC-s').value, +document.getElementById('rd-hpC-s').max]);
    if (r[0] !== 'Play') problems.push(`${tag}: the search widget played by itself`); if (r[1] !== r[2]) problems.push(`${tag}: the search widget does not open on its last trial (${r[1]} of ${r[2]})`) }
  await p.evaluate(() => window.scrollTo(0, 0)); await wait(800);
  const d0 = await p.$$eval('.stg', xs => xs.map(x => +x.dataset.draws || 0)); await wait(1200);
  const d1 = await p.$$eval('.stg', xs => xs.map(x => +x.dataset.draws || 0));
  if (d1.some((v, i) => v !== d0[i])) problems.push(`${tag}: a stage redrew while off screen (${d0} -> ${d1})`);
  const stepAll = async (id, lid, label) => {
    await p.$eval(`#${id}-b`, e => e.click());
    await p.evaluate(id => { const e = document.getElementById(id + '-r'); e.value = 0; e.dispatchEvent(new Event('input')) }, id);
    const n = await p.$eval(`#${id}-r`, e => +e.max + 1), lis = await p.$eval('#' + lid, e => e.children.length);
    if (lis !== n) problems.push(`${tag}: ${id}${label} has ${n} steps but list ${lid} shows ${lis}`);
    if (await p.$eval('#' + lid, e => e.hidden)) problems.push(`${tag}: ${lid} hidden while its mode is on`);
    await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' }));
    for (let k = 0; k < n; k++) {
      if (k) await p.$eval(`#${id}-f`, e => e.click());
      if (shoot && k === Math.floor(n / 2)) { await wait(650); await (await p.$('#' + id)).screenshot({ path: `${shots}/x-${id}${label}-s${k + 1}-midtween-${scheme}-${width}.png` }); await wait(1200); await (await p.$('#' + id)).screenshot({ path: `${shots}/x-${id}${label}-s${k + 1}-${scheme}-${width}.png` }) }
      else await wait(width === 1400 ? 450 : 200);
    }
    await wait(1800);
    const sh = await p.$eval(`#${id} .stg-st`, e => e.textContent); if (sh !== `step ${n} of ${n}`) problems.push(`${tag}: ${id}${label} ended on ${sh}`);
    await audit(`${id}${label} last step`);
    for (let k = 0; k < n; k++) await p.evaluate((lid, k) => document.getElementById(lid).children[k].click(), lid, k);
    const cur = await p.$eval('#' + lid, e => [...e.children].findIndex(li => li.classList.contains('on')));
    if (cur !== n - 1) problems.push(`${tag}: ${id}${label} list does not mark the last step`);
  };
  for (const [id, modes] of STAGES) for (const [btn, lid] of modes) {
    if (btn) { await p.evaluate(s => document.querySelector(s).click(), btn); await wait(200) }
    // a mode switch replays the stage from step 1 (the one exception to stopping for good)
    if (btn && width === 1400) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(600); if ((await p.$eval(`#${id}-p`, e => e.getAttribute('aria-label'))) !== 'Pause') problems.push(`${tag}: ${id} did not replay after ${btn}`) }
    await stepAll(id, lid, btn ? '-' + lid.split('-').pop() : '');
  }
  for (const m of ['random', 'bo', 'grid']) { await p.evaluate(m => document.querySelector(`#rd-hpM [data-m="${m}"]`).click(), m); for (const v of ['0', '1', '2', '3']) { await p.select('#rd-hpS', v); await wait(60) } }
  await audit('search controls');
  for (const t of ['t-lab', 't-more']) { await p.click(`#tabs button[data-t="${t}"]`); await wait(300); await audit(t, t) }
  await p.click('#tabs button[data-t="t-adv"]');
  if (errs.length) problems.push(`${tag}: errors ${errs.join(' | ')}`);
  console.log(tag, 'done'); await p.close();
}
{ // reduced motion: nothing moves by itself
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto(file); await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto(file);
  for (const [id] of STAGES) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    const r = await p.$eval('#' + id, e => [+e.dataset.frames || 0, e.querySelector('.stg-st').textContent]); if (r[0] > 0 || !/^step 1 of/.test(r[1])) problems.push(`reduced motion: ${id} moved by itself (${r})`) }
  const d0 = await p.$$eval('.stg', xs => xs.map(x => +x.dataset.draws || 0)); await wait(1200); const d1 = await p.$$eval('.stg', xs => xs.map(x => +x.dataset.draws || 0));
  if (d1.some((v, i) => v !== d0[i])) problems.push(`reduced motion: a stage kept redrawing (${d0} -> ${d1})`);
  await p.close();
}
await b.close();
console.log('problems', problems.length); problems.forEach(x => console.log(' -', x));
process.exit(problems.length ? 1 : 0);
