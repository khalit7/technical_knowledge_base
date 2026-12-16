// Lesson 0 (the Reading tab): every control at 1400 px light, 920 px light and 390 px dark, and every number the lesson quotes
// against the world engine. Clicks the toggles, the walk widget's buttons and every step of both step animations; fails on errors,
// NaN, undefined, Infinity, sideways scroll, a quoted number the engine does not give, or a widget number that differs from the engine.
// usage (repo root): node technical_knowledge_base/models_and_training/topic_rl/src/check_lesson0.mjs [shot folder outside the repo]
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import fs from 'node:fs'; import vm from 'node:vm';
const here = path.dirname(fileURLToPath(import.meta.url));
const R = createRequire(path.resolve(here, '../../../../html_utils/package.json')); const puppeteer = R('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2];
if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms));
const problems = [];

// 1. the numbers, from the engine (world.js run in Node) and numbers.json
const ctx = { Math, console }; ctx.globalThis = ctx; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.resolve(here, 'world/world.js'), 'utf8'), ctx); const W = ctx.RLW;
const NJ = JSON.parse(fs.readFileSync(path.resolve(here, 'world/numbers.json'), 'utf8'));
const g = W.stage1(), uni = W.uniform(g), Vs = W.valueIteration(g, 1).V, Vr = W.evalExact(g, uni, 1), Q = W.greedy(g, Vs, 1).Q, ix = n => W.cidx(g, n);
const r = W.rng(2), rets = [], avg = {}; let tot = 0;
for (let k = 1; k <= 10000; k++) { const G = W.returns(W.episode(g, uni, r), 1)[0]; rets.push(G); tot += G; avg[k] = tot / k }
const m = v => (v < 0 ? '−' : '') + Math.abs(v);
const fx = (v, d) => m(+v.toFixed(d));
const disc = n => { let s = 0, w = 1; for (let k = 0; k < n; k++) { s += w; w *= 0.9 } return -s };
const expect = {
  'first five returns': rets.slice(0, 5).map(m).join(', '),
  'avg 5': fx(avg[5], 1), 'avg 10': fx(avg[10], 1), 'avg 100': fx(avg[100], 2), 'avg 1000': fx(avg[1000], 2), 'avg 10000': fx(avg[10000], 2),
  'V random a1': fx(Vr[ix('a1')], 2), 'V random b1': fx(Vr[ix('b1')], 2), 'V random d3': fx(Vr[ix('d3')], 0), 'V random b4': fx(Vr[ix('b4')], 2), 'V* a1': m(Vs[ix('a1')]),
  'gamma 0.9 six': fx(disc(6), 5), 'gamma 0.9 seven': fx(disc(7), 6),
  'Q* a1': ['U', 'D', 'L', 'R'].map((a, i) => a + ' ' + m(Q[ix('a1')][i])).join(' '), 'Q* b2': ['U', 'D', 'L', 'R'].map((a, i) => a + ' ' + m(Q[ix('b2')][i])).join(' '),
  'walk 10': String(-rets[9]) + ' moves', 'prefix value': String(+(['U', 'D', 'L', 'R', 'END'].reduce((v, t, i) => v + [0.1, 0.3, 0.1, 0.3, 0.2][i] * W.walkRoute('R R R D D D R R R'.split(' ').concat([t])).reward, 0)).toFixed(4)), 'prefix cell': W.walkRoute('R R R D D D R R R'.split(' ')).cells.slice(-1)[0], 'toy success': String(+W.routeSuccess(W.routePolicy([0.1, 0.3, 0.1, 0.3, 0.2])).toFixed(4)),
};
// what the lesson's text must say for each (checked as substrings of the Reading tab's text)
const quotes = {
  'first five returns': ['−66, −8, −18, −53 and −6'], 'avg 5': ['5 walks it is −30.2'], 'avg 10': ['after 10, −72.3'], 'walk 10': ['the tenth walk alone took 399 moves'], 'prefix value': ['0.2 + 0.3 + 0.3 = 0.8'], 'prefix cell': ['It stands on d4'], 'avg 100': ['after 100, −62.93'], 'avg 1000': ['after 1,000, −60.48'],
  'avg 10000': ['after 10,000, −59.65'], 'V random a1': ['−59.43'], 'V random b1': ['b1 and a2 −57.43'], 'V random d3': ['only −30'], 'V random b4': ['−45.14'], 'V* a1': ['−6 at a1'],
  'gamma 0.9 six': ['−4.68559'], 'gamma 0.9 seven': ['−5.217031'], 'Q* a1': ['up −7', 'down −6', 'right −6'], 'Q* b2': ['Up to b1 (worth −5): −6. Down to b3 (−3): −4. Left to a2 (−5): −6. Right to c2 (−3): −4.'], 'toy success': ['about 0.0441'],
};
const want = { 'first five returns': '−66, −8, −18, −53, −6', 'avg 5': '−30.2', 'avg 10': '−72.3', 'avg 100': '−62.93', 'avg 1000': '−60.48', 'avg 10000': '−59.65', 'V random a1': '−59.43', 'V random b1': '−57.43', 'V random d3': '−30', 'V random b4': '−45.14', 'V* a1': '−6', 'gamma 0.9 six': '−4.68559', 'gamma 0.9 seven': '−5.217031', 'Q* a1': 'U −7 D −6 L −7 R −6', 'Q* b2': 'U −6 D −4 L −6 R −4', 'toy success': '0.0441', 'walk 10': '399 moves', 'prefix value': '0.8', 'prefix cell': 'd4' };
for (const k in want) if (expect[k] !== want[k]) problems.push(`engine gives ${k} = ${expect[k]}, the lesson says ${want[k]}`);
if (Math.abs(NJ.stage1.V_random.a1 - Vr[ix('a1')]) > 1e-9 || NJ.stage1.shortest_route_return['gamma_0.9'] !== +fx(disc(6), 5).replace('−', '-')) problems.push('engine and numbers.json disagree');
if (Math.abs(NJ.bridge.toy_policy_success_probability - W.routeSuccess(W.routePolicy([0.1, 0.3, 0.1, 0.3, 0.2]))) > 1e-12) problems.push('toy policy success differs from numbers.json');

// 2. the page
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let actions = 0;
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', x => x.type() === 'error' && !/kb_index\.json|kb_buddy/.test(x.text()) && errs.push(x.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto(file); await p.$eval('button[data-t=t-read]', e => e.click()); await wait(300);
  const text = await p.$eval('#t-read', e => e.textContent.replace(/\s+/g, ' '));
  if (width === 1400) for (const k in quotes) for (const q of quotes[k]) if (!text.includes(q)) problems.push(`the lesson does not say "${q}" (${k})`);
  const bad = async label => { const t = await p.$eval('#t-read', e => e.innerText); if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(t)) problems.push(`${scheme} ${width} ${label}: NaN/undefined`);
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) problems.push(`${scheme} ${width} ${label}: sideways scroll`) };
  const shot = async (sel, name) => { if (!shots) return; await p.$eval(sel, e => e.scrollIntoView({ block: 'start' })); await p.evaluate(() => scrollBy(0, -60)); await wait(500); await p.screenshot({ path: path.join(shots, `${name}-${scheme}-${width}.png`) }) };
  // splits are two columns at 1400
  if (width === 1400) { const n = await p.$$eval('#t-read .s3sp', xs => xs.filter(x => { const l = x.querySelector('.s3L'), r = x.querySelector('.s3R'); return !(l && r && r.getBoundingClientRect().left > l.getBoundingClientRect().right - 2) }).length); if (n) problems.push(`${n} Reading splits not two columns at 1400`) }
  await shot('#l0-start', 'l0-start'); await shot('#l0-diff', 'l0-diff');
  // the two step animations: autoplay, one list item per step, last step
  for (const [card, ctl, list] of [['l0-loopc', 'l0-loopk', 'sx-l0-loop'], ['l0-llmc', 'l0-llmk', 'sx-l0-llm']]) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1200);
    if (!(await p.$eval(`#${ctl}-p`, e => /Pause/.test(e.textContent)))) problems.push(`${scheme} ${width}: ${card} did not autoplay`);
    const n = +(await p.$eval(`#${ctl}-s`, e => e.max)) + 1, lis = await p.$eval('#' + list, e => e.children.length); if (n !== lis) problems.push(`${card}: ${n} steps, ${lis} list items`);
    for (let k = 0; k < n; k++) { await p.$eval(`#${ctl}-f`, e => e.click()); actions++; await bad(`${card} step ${k}`) }
    if (+(await p.$eval(`#${ctl}-s`, e => e.value)) !== n - 1) problems.push(`${card} did not reach its last step`);
    await p.evaluate(l => document.getElementById(l).children[2].click(), list); actions++; await wait(300);
    await shot('#' + (card === 'l0-loopc' ? 'l0-loop' : 'l0-llm'), card + '-step3');
  }
  for (const [seg, sec] of [['l0-retg', 'l0-ret'], ['l0-polg', 'l0-pol'], ['l0-valg', 'l0-val2']]) {
    const bs = await p.$$(`#${seg} button`); for (let i = bs.length - 1; i >= 0; i--) { await bs[i].click(); actions++; await bad(seg + ' ' + i); if (i === 1) await shot('#' + sec, sec + '-b') } await shot('#' + sec, sec + '-a') }
  // the walk widget: the first five returns and the averages the text quotes
  await p.$eval('#l0-w0', e => e.click());
  for (let k = 0; k < 5; k++) await p.$eval('#l0-w1', e => e.click());
  let st = await p.$eval('#l0-walks', e => e.innerText.replace(/\s+/g, ' ')), rr = await p.$eval('#l0-walkr', e => e.innerText);
  if (!rr.includes('−66, −8, −18, −53, −6')) problems.push(`${scheme} ${width}: widget returns "${rr}"`);
  if (!st.includes('−30.20')) problems.push(`${scheme} ${width}: widget average after 5 "${st}"`);
  await p.$eval('#l0-w10', e => e.click()); await p.$eval('#l0-w0', e => e.click()); await p.$eval('#l0-w10', e => e.click());
  st = await p.$eval('#l0-walks', e => e.innerText.replace(/\s+/g, ' ')); if (!st.includes('−72.30')) problems.push(`${scheme} ${width}: widget average after 10 "${st}"`);
  await shot('#l0-val', 'l0-val-10');
  for (let k = 0; k < 10; k++) await p.$eval('#l0-w1k', e => e.click()); actions += 15;
  st = await p.$eval('#l0-walks', e => e.innerText.replace(/\s+/g, ' ')); if (!st.includes('10010')) problems.push(`${scheme} ${width}: widget walk count "${st}"`);
  await bad('walk widget'); await shot('#l0-val', 'l0-val-10k');
  await shot('#l0-q', 'l0-q'); await shot('#l0-end', 'l0-end'); await shot('#l0-course', 'l0-course');
  // links to tabs from the lesson
  const tl = await p.$$eval('#t-read a[data-tab]', a => a.map(x => x.dataset.tab));
  for (let i = 0; i < tl.length; i++) { await p.evaluate(i => document.querySelectorAll('#t-read a[data-tab]')[i].click(), i); await wait(60);
    const on = await p.evaluate(() => document.querySelector('#tabs button[aria-selected="true"]').dataset.t); if (on !== tl[i]) problems.push('tab link did not switch: ' + tl[i]); await p.$eval('button[data-t=t-read]', e => e.click()); await wait(60) }
  for (const t of ['t-adv', 't-field']) { await p.$eval(`button[data-t=${t}]`, e => e.click()); await wait(300); if (shots) await p.screenshot({ path: path.join(shots, `${t}-top-${scheme}-${width}.png`) });
    if (t === 't-adv') { for (const bt of await p.$$('#ad-gg button')) { await bt.click(); actions++ } await p.$eval('#ad-gamma', e => e.scrollIntoView()); await wait(200); if (shots) await p.screenshot({ path: path.join(shots, `t-adv-gamma-${scheme}-${width}.png`) });
      const t2 = await p.$eval('#t-adv', e => e.innerText); if (/\bNaN\b|\bundefined\b|\bInfinity\b/.test(t2)) problems.push('t-adv NaN') } }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  if (errs.length) problems.push(`${scheme} ${width}: ${errs.slice(0, 4).join(' | ')}`);
  await p.close();
}
await b.close();
console.log(`lesson 0 check: ${Object.keys(want).length} engine numbers, ${Object.values(quotes).flat().length} quotes, ${actions} actions, ${problems.length} problems`); problems.forEach(x => console.log('  ' + x));
process.exit(problems.length ? 1 : 0);
