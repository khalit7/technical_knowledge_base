// Runs world.js in Node on the same inputs as world.py's canonical() and compares every number with numbers.json.
// usage (from anywhere): node check_world.mjs    -> prints the counts and "0 mismatches" when world.js and world.py agree.
// Deterministic results must agree to 1e-9; the seeded runs use the same mulberry32 stream and the same ln/cos, and are reported as exact when bit for bit equal.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
await import(path.join(HERE, 'world.js'));
const W = globalThis.RLW;
const N = JSON.parse(fs.readFileSync(path.join(HERE, 'numbers.json'), 'utf8'));
const { ACT, cname, cidx, hs } = W;

const namesV = (g, V) => { const o = {}; for (let s = 0; s < g.n; s++) if (!g.walls.has(s)) o[cname(g, s)] = V[s]; return o };
const arrows = (g, pi) => { const o = {}; for (const s of g.live) o[cname(g, s)] = [0, 1, 2, 3].filter(a => pi[s][a] > 0).map(a => ACT[a]).join(''); return o };
const J = {};
// ---- stage 1 ----
const g1 = W.stage1(), uni = W.uniform(g1);
const vstar = W.valueIteration(g1, 1);
const pe = W.policyEval(g1, uni, 1, { theta: 1e-6 }), peIp = W.policyEval(g1, uni, 1, { inPlace: true, theta: 1e-6 });
const vr = W.evalExact(g1, uni, 1);
let g09 = 0, gk = 1; for (let k = 0; k < 6; k++) { g09 = g09 + gk * -1; gk = gk * 0.9 }
const a1 = g1.start;
J.stage1 = {
  V_opt: namesV(g1, vstar.V),
  V_random_by_sweep: Object.fromEntries([0, 1, 2, 3, 10].map(k => [String(k), namesV(g1, pe.history[k])])),
  V_random: namesV(g1, vr),
  'random_eval_sweeps_to_1e-6': { synchronous: pe.sweeps, in_place: peIp.sweeps },
  shortest_route_return: { gamma_1: W.walkRoute(['R', 'R', 'R', 'D', 'D', 'D']).cells.length - 1 === 6 ? -6 : NaN, 'gamma_0.9': g09 },
  Q_opt_A1: Object.fromEntries([0, 1, 2, 3].map(a => [ACT[a], W.qBackup(g1, vstar.V, a1, a, 1)])),
  opt_arrows: arrows(g1, vstar.pi),
  random_backup_A1: { neighbours: Object.fromEntries([0, 1, 2, 3].map(a => [ACT[a], cname(g1, W.move(g1, a1, a))])), value: W.vBackup(g1, vr, uni, a1, 1) },
};
// ---- stage 2 ----
const g2 = W.stage2();
const pi2 = W.policyIteration(g2, 1), vi2 = W.valueIteration(g2, 1, 1e-6), pi1 = W.policyIteration(g1, 1), vi1 = W.valueIteration(g1, 1, 1e-6);
const vr2 = W.evalExact(g2, W.uniform(g2), 1);
const c3 = cidx(g2, 'C3'), bk = {};
for (let a = 0; a < 4; a++) bk[ACT[a]] = { outcomes: W.outcomes(g2, c3, a).map(o => [o[0], cname(g2, o[1]), o[2], pi2.V[o[1]]]), Q: W.qBackup(g2, pi2.V, c3, a, 1) };
const firstOpt = (g, hist, fin) => hist.findIndex(V => W.samePolicy(g, W.greedy(g, V, 1).pi, fin));
const firstV = (g, res) => res.history.findIndex(h => g.live.every(s => Math.abs(h.V[s] - res.V[s]) < 1e-9));
J.stage2 = {
  V_opt: namesV(g2, pi2.V), opt_arrows: arrows(g2, pi2.pi), V_random: namesV(g2, vr2),
  bellman_backup_C3: { actions: bk, V_opt_C3: pi2.V[c3] },
  counts: {
    stage1: { policy_iteration: pi1.iterations, policy_iteration_first_optimal: firstV(g1, pi1), value_iteration_sweeps: vi1.sweeps, value_iteration_first_greedy_optimal: firstOpt(g1, vi1.history, pi1.pi) },
    stage2: { policy_iteration: pi2.iterations, policy_iteration_first_optimal: firstV(g2, pi2), value_iteration_sweeps: vi2.sweeps, value_iteration_first_greedy_optimal: firstOpt(g2, vi2.history, pi2.pi) },
  },
};
// ---- stage 3 ----
const g3 = W.stage3(), rtd = {}; for (const s of g3.live) rtd[s] = s % 4 < 3 ? 3 : 1;
const pol3 = W.detPolicy(g3, rtd), true3 = W.evalExact(g3, pol3, 1);
const r3 = W.rng(2026), eps3 = []; for (let i = 0; i < 5; i++) eps3.push(W.episode(g3, pol3, r3));
const mc = W.mcPredict(g3, eps3, 1, 0.1), mcf = W.mcPredict(g3, eps3, 1, 0.1, true), td = W.td0(g3, eps3, 1, 0.1), ns = W.nstepTD(g3, eps3, 2, 1, 0.1);
const r3b = W.rng(2027), eps100 = []; for (let i = 0; i < 100; i++) eps100.push(W.episode(g3, pol3, r3b));
const mc100 = W.mcPredict(g3, eps100, 1, 0.1), td100 = W.td0(g3, eps100, 1, 0.1);
const rms = V => { let s2 = 0; for (const s of g3.live) s2 = s2 + (V[s] - true3[s]) * (V[s] - true3[s]); return W.sqrt(s2 / g3.live.length) };
const ups = h => h.map(e => e.updates.map(u => Object.fromEntries(Object.entries(u).map(([k, v]) => [k, k === 's' || k === 'next' ? cname(g3, v) : v]))));
J.stage3 = {
  seed: 2026, V_true: namesV(g3, true3),
  episodes: eps3.map(e => ({ cells: e.s.map(s => cname(g3, s)), actions: e.a.map(a => ACT[a]).join(''), went: e.d.map(a => ACT[a]).join(''), rewards: e.r })),
  mc_every_visit: { updates: ups(mc.history), V_after: mc.history.map(e => namesV(g3, e.V)) },
  mc_first_visit_V_after_5: namesV(g3, mcf.V),
  td0: { updates: ups(td.history), V_after: td.history.map(e => namesV(g3, e.V)) },
  nstep2_V_after_5: namesV(g3, ns.V),
  'lambda_return_ep1_lambda0.5_V_true': W.lambdaReturns(eps3[0], true3, 1, 0.5),
  after_100: { seed: 2027, mc_V: namesV(g3, mc100.V), td_V: namesV(g3, td100.V), mc_rms: rms(mc100.V), td_rms: rms(td100.V) },
};
// ---- stage 4 and the book's 12 x 4 cliff ----
const g4 = W.stage4(), R4 = 100, E4 = 500;
J.stage4 = { settings: { epsilon: 0.1, alpha: 0.5, gamma: 1, episodes: E4, runs: R4, Q0: 0 }, path_lengths: { 'edge (row 3)': 7, 'row 2': 9, 'row 1': 11 } };
for (const m of ['sarsa', 'q', 'expected_sarsa']) {
  const curve = new Array(E4).fill(0), paths = {}, rows = {}; let last = 0, allm = 0, falls = 0;
  for (let run = 0; run < R4; run++) {
    const o = W.tdControl(g4, m, E4, 0.5, 0.1, 1, hs(4, 1, run));
    for (let e = 0; e < E4; e++) curve[e] = curve[e] + o.sums[e];
    const p = W.greedyPath(g4, o.Q).join(' '); paths[p] = (paths[p] || 0) + 1;
    for (let e = E4 - 100; e < E4; e++) falls += o.falls[e];
    const gp = W.greedyPath(g4, o.Q), row = gp[gp.length - 1] !== 'F4' ? 'loops' : 'row ' + gp.find(c => c[0] === 'D')[1]; rows[row] = (rows[row] || 0) + 1;
  }
  for (let e = 0; e < E4; e++) curve[e] = curve[e] / R4;
  for (let e = 0; e < E4; e++) allm = allm + curve[e];
  for (let e = E4 - 100; e < E4; e++) last = last + curve[e];
  const blocks = []; for (let b = 0; b < E4; b += 10) { let x = 0; for (let e = b; e < b + 10; e++) x = x + curve[e]; blocks.push(x / 10) }
  J.stage4[m] = { mean_sum_rewards_all_500: allm / E4, mean_sum_rewards_last_100: last / 100, falls_per_episode_last_100: falls / (100 * R4), greedy_paths: paths, path_most_common: Object.entries(paths).sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0))[0][0].split(' '), greedy_path_row_at_column_D: rows, curve_blocks_of_10: blocks };
}
const g12 = W.stage4(12); J.book_check_cliff_12x4 = {};
for (const m of ['sarsa', 'q', 'expected_sarsa']) {
  let first = 0, late = 0;
  for (let run = 0; run < 50; run++) { const o = W.tdControl(g12, m, 500, 0.5, 0.1, 1, hs(12, 1, run)); for (let e = 0; e < 100; e++) first = first + o.sums[e]; for (let e = 100; e < 500; e++) late = late + o.sums[e] }
  J.book_check_cliff_12x4[m] = { mean_first_100: first / 5000, mean_101_500: late / 20000 };
}
// ---- the doors ----
J.doors = { means: W.DOORS, sd: 1, best_door: 2, settings: { steps: 1000, runs: 2000, Q0: 0 } };
for (const [nm, st, kw] of [['greedy', 'greedy', {}], ['epsilon_0.1', 'eps', { eps: 0.1 }], ['ucb_c2', 'ucb', { c: 2 }]]) {
  const o = W.banditExperiment(W.DOORS, 1000, 2000, st, 1, kw);
  let tot = 0, ot = 0, last = 0; for (let t = 0; t < 1000; t++) { tot = tot + o.avg[t]; ot += o.opt[t] } for (let t = 900; t < 1000; t++) last = last + o.avg[t];
  const bl = [], bo = []; for (let b = 0; b < 1000; b += 50) { let x = 0, y = 0; for (let t = b; t < b + 50; t++) { x = x + o.avg[t]; y += o.opt[t] } bl.push(x / 50); bo.push(y / (50 * 2000)) }
  J.doors[nm] = { mean_reward_per_step: tot / 1000, mean_reward_last_100: last / 100, percent_best_door: 100 * ot / (1000 * 2000), percent_best_at_step_1000: 100 * o.opt[999] / 2000,
    runs_most_pulled_not_best: o.notBestMost, reward_blocks_of_50: bl, best_frac_blocks_of_50: bo };
}
// ---- stage 5 ----
const g5 = W.stage5(), v5 = W.valueIteration(g5, 1);
J.stage5 = { cells: g5.live.length + 1, V_opt_A1: v5.V[g5.start], xy_A1: W.xy(g5, 0), xy_T20: W.xy(g5, 399) };
// ---- stage 6 ----
const g6 = W.stage6(), A = g6.start, E = cidx(g6, 'E1'), O = [...new Set(g6.live.map(s => W.obs(g6, s)))].sort();
let best = null;
for (let c = 0; c < 256; c++) {
  const combo = [Math.floor(c / 64) % 4, Math.floor(c / 16) % 4, Math.floor(c / 4) % 4, c % 4], tab = {}, key = {};
  O.forEach((o, i) => { tab[o] = [0, 1, 2, 3].map(a => a === combo[i] ? 1 : 0); key[o] = ACT[combo[i]] });
  const pi = W.obsPolicy(g6, tab), va = W.evalFrom(g6, pi, A), ve = W.evalFrom(g6, pi, E), avg = va > -Infinity && ve > -Infinity ? (va + ve) / 2 : -Infinity;
  if (best === null || avg > best[0]) best = [avg, key, va, ve];
}
const scan = [];
for (let k = 1; k < 100; k++) { const p = k / 100, pi = W.obsPolicy(g6, { UL: [0, 0, 0, 1], UR: [0, 0, 1, 0], U: [0, 1, 0, 0], UD: [0, 0, 1 - p, p] }); const va = W.evalFrom(g6, pi, A), ve = W.evalFrom(g6, pi, E); scan.push([p, va, ve, (va + ve) / 2]) }
let bs = scan[0]; for (const x of scan) if (x[3] > bs[3]) bs = x;
J.stage6 = { observations: Object.fromEntries(g6.live.map(s => [cname(g6, s), W.obs(g6, s)])),
  best_deterministic: { value: best[0], actions: best[1], V_A1: best[2], V_E1: best[3] },
  best_stochastic: { p_right_in_UD: bs[0], value: bs[3], V_A1: bs[1], V_E1: bs[2] },
  scan_points: Object.fromEntries(scan.filter(x => [0.1, 0.25, 0.5, 0.75, 0.9].includes(x[0])).map(x => [String(x[0]), x[3]])) };
// ---- the bridge ----
const toy = W.routePolicy([0.1, 0.3, 0.1, 0.3, 0.2]), short = ['R', 'R', 'R', 'D', 'D', 'D', 'END'];
let seed = 1, grp, rw;
for (;;) { const r = W.rng(hs(8, 1, seed)); grp = [0, 1, 2, 3].map(() => W.sampleRoute(toy, r)); rw = grp.map(x => W.walkRoute(x.tokens).reward); const t = rw[0] + rw[1] + rw[2] + rw[3]; if (t > 0 && t < 4) break; seed++ }
const ga = W.groupAdv(rw);
J.bridge = { shortest_route: short, shortest_route_cells: W.walkRoute(short).cells, shortest_route_reward: W.walkRoute(short).reward,
  toy_policy: { U: 0.1, D: 0.3, L: 0.1, R: 0.3, END: 0.2 }, toy_policy_success_probability: W.routeSuccess(toy),
  group: { seed: 'hs(8, 1, ' + seed + '): the first seed from 1 whose group of 4 has mixed rewards', routes: grp.map(x => x.tokens.join(' ')), logprobs: grp.map(x => x.logprob), cells: grp.map(x => W.walkRoute(x.tokens).cells), rewards: rw, mean: ga.mean, std: ga.std, advantages: ga.adv },
  grpo_1000: W.groupAdv([1, 0, 0, 0]).adv };

// ---- small checks of the functions the numbers above do not use ----
const tq = W.tdControl(g4, 'q', 3, 0.5, 0.1, 1, 7, { keep: true });
const rt = W.routePolicy([0.1, 0.3, 0.1, 0.3, 0.2], { '': [0, 0, 0, 1, 0], R: [0, 0.5, 0, 0.5, 0] }), rr = W.rng(99);
J.engine_checks = {
  'offline_lambda0.5_stage3_V_after_5': namesV(g3, W.offlineLambda(g3, eps3, 1, 0.5, 0.1).V),
  in_place_random_V_sweep_3: namesV(g1, peIp.history[3]),
  'bandit_eps_constant_alpha_0.1_run0_Q': W.banditRun(W.DOORS, 1000, 'eps', W.rng(hs(1, 1, 0)), W.rng(hs(1, 2, 0)), { alpha: 0.1 }).Q,
  route_table_policy_samples: [0, 1, 2].map(() => W.sampleRoute(rt, rr).tokens.join(' ')),
  q_keep_seed7: { steps_per_episode: tq.episodes.map(e => e.steps.length), lens: tq.lens, first_transition: tq.episodes[0].steps[0], Q_A3_after_3: tq.episodes[2].Q[cidx(g4, 'A3')] },
};

// ---- compare ----
const TEXT = new Set(['about', 'rule', 'note', 'settings', 'seed_of_run', 'estimate', 'noise', 'others', 'scan', 'deterministic_never_ends', 'V_random_exact_fraction']);
const SEEDED = /^numbers\.(stage3|stage4|book_check_cliff_12x4|doors|bridge|engine_checks)\./;
let nNum = 0, nExact = 0, nOther = 0, bad = [];
function walk(p, j, at) {
  if (typeof p === 'number') { nNum++; if (typeof j !== 'number') { bad.push(at + ': missing in world.js'); return }
    if (p === j) { nExact++; return }
    if (process.env.SHOW) console.log('inexact ' + at + ' ' + (p - j));
    if (SEEDED.test(at)) bad.push(at + ': seeded, not bit for bit: py ' + p + ' js ' + j);
    else if (!(Math.abs(p - j) <= 1e-9 * Math.max(1, Math.abs(p)))) bad.push(at + ': py ' + p + ' js ' + j);
    return }
  if (typeof p === 'string') { nOther++; if (p !== j) bad.push(at + ': py ' + JSON.stringify(p) + ' js ' + JSON.stringify(j)); return }
  if (Array.isArray(p)) { if (!Array.isArray(j) || j.length !== p.length) { bad.push(at + ': array length'); return } p.forEach((x, i) => walk(x, j[i], at + '[' + i + ']')); return }
  if (p && typeof p === 'object') {
    if (!j || typeof j !== 'object') { bad.push(at + ': missing object in world.js'); return }
    for (const k of Object.keys(p)) { if (TEXT.has(k) && (typeof p[k] === 'string' || k === 'V_random_exact_fraction')) continue; walk(p[k], j[k], at + '.' + k) }
    for (const k of Object.keys(j)) if (!(k in p)) bad.push(at + '.' + k + ': only in world.js');
    return }
  nOther++; if (p !== j) bad.push(at + ': ' + p + ' vs ' + j);
}
walk(N, J, 'numbers');
// the exact fractions of the random-policy values, against world.js's float solve
for (const [k, f] of Object.entries(N.stage1.V_random_exact_fraction)) { const [a, b] = f.split('/').map(Number); nNum++; if (Math.abs(a / (b || 1) - J.stage1.V_random[k]) > 1e-9) bad.push('fraction ' + k) }
bad.slice(0, 30).forEach(b => console.log('MISMATCH ' + b));
console.log(nNum + ' numbers compared (' + nExact + ' bit for bit equal), ' + nOther + ' other values; ' + bad.length + ' mismatches');
process.exit(bad.length ? 1 : 0);
