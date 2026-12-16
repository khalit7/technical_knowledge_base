// The lesson's prose numbers against the course's world engine: each number is recomputed here and must appear,
// formatted as the page writes it, in the Reading tab's text (the lesson). Run from the repo root:
// node technical_knowledge_base/models_and_training/topic_rl/model_free_prediction_and_control/src/check_lesson.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { numbers } from './lesson_numbers.mjs';
import { rowPath as RP } from './row_paths.mjs'; import { settle } from './sarsa_settle.mjs';
const here = path.dirname(fileURLToPath(import.meta.url));
const W = globalThis.RLW, N = numbers();
const html = fs.readFileSync(path.resolve(here, '../index.html'), 'utf8');
const read = html.slice(html.indexOf('id="t-read"'), html.indexOf('id="t-adv"'))
  .replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, '').replace(/&nbsp;|\s+/g, ' ');
const f = (x, d) => (x < 0 ? '−' : '') + Math.abs(x).toFixed(d);
// Part 1: as the page computes it (23_js_ml_figs.js)
const g3 = W.stage3(), c = n => W.cidx(g3, n), rt = {};
for (const s of g3.live) rt[s] = s % 4 < 3 ? 3 : 1;
const pol = W.detPolicy(g3, rt), Vt = W.evalExact(g3, pol, 1);
const r1 = W.rng(2026), walks = []; for (let k = 0; k < 5; k++) walks.push(W.episode(g3, pol, r1));
const mc = W.mcPredict(g3, walks, 1, 0.1), td = W.td0(g3, walks, 1, 0.1), ns2 = W.nstepTD(g3, walks, 2, 1, 0.1);
const r2 = W.rng(2027), w100 = []; for (let k = 0; k < 100; k++) w100.push(W.episode(g3, pol, r2));
const mc100 = W.mcPredict(g3, w100, 1, 0.1, false, mc.V), td100 = W.td0(g3, w100, 1, 0.1, td.V);
const rets = walks.map(e => W.returns(e, 1)[0]), e1 = walks[0], T1 = e1.r.length, G = [];
for (let n = 1; n <= T1; n++) { let x = 0; for (let i = 0; i < n; i++) x += e1.r[i]; if (n < T1) x += Vt[e1.s[n]]; G.push(x) }
const lr = W.lambdaReturns(e1, Vt, 1, 0.5)[0], e2 = walks[1], twoStep2 = e2.r[0] + e2.r[1] + Vt[e2.s[2]];
// Part 2: the 100 runs of 500 walks
const g4 = W.stage4(), ctl = {};
for (const m of ['sarsa', 'q']) {
  const rows = {}, paths = {}; let last = 0, falls = 0;
  for (let run = 0; run < 100; run++) {
    const o = W.tdControl(g4, m, 500, 0.5, 0.1, 1, W.hs(4, 1, run));
    for (let e = 400; e < 500; e++) { last += o.sums[e]; falls += o.falls[e] }
    const p = W.greedyPath(g4, o.Q), row = p[p.length - 1] !== 'f4' ? 'loops' : 'row ' + p.find(x => x[0] === 'd')[1];
    rows[row] = (rows[row] || 0) + 1; paths[p.join(' ')] = (paths[p.join(' ')] || 0) + 1;
  }
  const top = Object.entries(paths).sort((a, b) => b[1] - a[1])[0];
  ctl[m] = { rows, top, last: last / 10000, falls: falls / 10000 };
}
const qS = N.Qb3[3], qDown = N.Qc3[1], sarsaNew = qS + 0.5 * (-1 + qDown - qS);
const want = [
  ['walk 1 MC a1', `a1: 0 + 0.1 × (${f(rets[0], 0)} − 0) = ${f(mc.history[0].V[c('a1')], 1)}`],
  ['walk 2 MC a1', `= ${f(mc.history[1].V[c('a1')], 2)}`], ['walk 2 b1', f(mc.history[1].V[c('b1')], 3)],
  ['returns', rets.map(x => f(x, 0)).join(', ').replace(/, ([^,]*)$/, ' and $1')],
  ['mean of returns', f(rets.reduce((a, b) => a + b) / 5, 1)],
  ['MC 5 walks a1', `a1 ${f(mc.V[c('a1')], 2)}`], ['MC 5 walks d1', `d1 ${f(mc.V[c('d1')], 2)}`],
  ['true a1', f(Vt[c('a1')], 2)], ['true d1', f(Vt[c('d1')], 2)],
  ['about 40%', `about ${Math.round(100 * N.shareAfter5)}%`],
  ['TD walk 2 a1', `= ${f(td.history[1].updates[0].new, 1)}`],
  ['TD 5 walks a1', `a1 ${f(td.V[c('a1')], 2)}`], ['TD 5 walks d1', `d1 ${f(td.V[c('d1')], 2)}`],
  ['sd MC', N.sdMC.toFixed(2)], ['sd TD', N.sdTD.toFixed(2)],
  ['TD target 1', f(N.tdTargets[0], 2)],
  ['TD target 2', f(N.tdTargets[1], 2)], ['TD target 3', f(N.tdTargets[2], 2)],
  ['biased target', f(-1 + td.history[0].V[c('b1')], 1)],
  ['MC 100 more', f(mc100.V[c('a1')], 2)], ['TD 100 more', f(td100.V[c('a1')], 2)],
  ...G.map((x, i) => ['G(' + (i + 1) + ')', f(x, 2).replace(/\.00$/, '')]),
  ['lambda 0.5', f(lr, 2)], ['2-step a1', f(ns2.V[c('a1')], 2)], ['2-step walk 2', f(twoStep2, 2)],
  ['Q*(c3, down)', f(qDown, 0)], ['Q*(b3, right)', f(qS, 0)], ['SARSA target', f(-1 + qDown, 0)], ['SARSA new', f(sarsaNew, 1)],
  ['eps-greedy on Q*', f(N.epsOnQstar, 2)],
  ['Q edge runs', `in all ${ctl.q.rows['row 3']} runs`],
  ['SARSA rows', `row 1 in ${ctl.sarsa.rows['row 1']} runs, row 2 in ${ctl.sarsa.rows['row 2']} and row 3 in ${ctl.sarsa.rows['row 3']}; in ${ctl.sarsa.rows.loops} runs it loops`],
  ['SARSA top path', `in ${ctl.sarsa.top[1]} runs, is ${ctl.sarsa.top[0]}`],
  ['SARSA last 100', `SARSA ${f(ctl.sarsa.last, 1)} per walk`], ['Q last 100', `Q-learning ${f(ctl.q.last, 1)}`],
  ['Q falls', `${ctl.q.falls.toFixed(2)} times per walk`], ['SARSA falls', `SARSA ${ctl.sarsa.falls.toFixed(2)}.`],
  ['path probability', N.pPath.toFixed(3)], ['walk weight', N.rho.toFixed(2)], ['step ratio', (1 / 0.925).toFixed(2)],
  ['weighted return', f(-7 * N.rho, 2)], ['uniform', N.uniformWeight.toLocaleString('en-US')], ['eps 0.2 weight', N.rhoEps02.toFixed(2)],
  ['MC wobble', `= ${N.ewmaSD.toFixed(2)}`], ['stochastic pi ratio', `0.9625 / 0.925 = ${(0.9625/0.925).toFixed(2)}`], ['MC wobble simulated', `about ${N.simSD.toFixed(2)} in a simulation`], ['TD(lambda) online a1', `= ${f(N.onlineA1, 3)}`], ['lambda-return a1 from 0', `0.1 × (${f(N.lamRetA1, 2)} − 0)`],
  ['online equals offline here', Math.abs(N.onlineA1 - N.offlineA1) < 1e-12 ? 'exactly what the λ-return update gives' : 'MISMATCH'],
  ['MC 105 walks', f(N.mc105, 2)], ['TD 105 walks', f(N.td105, 2)],
  ['true route values', `Vπ(b1) = ${f(N.VtRoute.b1, 2)}, Vπ(c1) = ${f(N.VtRoute.c1, 2)}, Vπ(d1) = ${f(N.VtRoute.d1, 2)}, Vπ(d2) = ${f(N.VtRoute.d2, 2)} and Vπ(d3) = ${f(N.VtRoute.d3, 2)}`],
  ['row paths', `row 2 earns ${f(RP(2), 2)} per walk on average, along row 1 ${f(RP(1), 2)} (two moves longer) and along the edge ${f(RP(3), 2)}`],
  ['SARSA settles on row 2', `all ${settle()['row 2']} of 20 seeded runs settle on row 2`],
  ['route value a2', `Vπ(a2) = −1 + (${f(N.VtRoute.a2, 2)})`], ['V* a1 coincidence', `−1 + (${f(N.VtRoute.b1, 2)}) = ${f(-1 + N.VtRoute.b1, 2)};`], ['MC last two walks', `from −7.37 down to ${f(N.mc105, 2)}`], ['TD d3 five walks', `d3 has −0.41 of its ${f(N.VtRoute.d3, 2)}`],
  ['V* a1 equals -1 + V(b1) to 2 dp', f(N.Vstar_a1, 2) === f(-1 + N.VtRoute.b1, 2) ? 'happens to equal lesson 2' : 'MISMATCH'],
  ['off path share', (1 - N.pPath).toFixed(3)],
];
let bad = 0;
for (const [name, s] of want) if (!read.includes(s)) { bad++; console.log(`MISSING ${name}: "${s}"`) }
console.log(`lesson numbers: ${want.length} checked against the world engine, ${bad} problems`);
process.exit(bad ? 1 : 0);
