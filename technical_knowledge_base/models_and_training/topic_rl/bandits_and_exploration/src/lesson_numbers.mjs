// Lesson 1 (Reading tab): every number the lesson quotes, computed with the course's world engine (../../src/world/world.js).
// node src/lesson_numbers.mjs          writes src/lesson_numbers.json and parts/26_js_bl_0data.js (the regret curves, about 5 s)
// node src/lesson_numbers.mjs --check  recomputes and compares with both files (exit 1 on a difference)
// Runs use the canonical doors experiment's seeds (numbers.json "doors": noise rng hs(1, 1, run), choices rng hs(1, 2, run)),
// so run r here is run r of that experiment. Single runs shown on the page are recomputed live by the page from the same engine.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
await import(path.join(HERE, '../../src/world/world.js'));
const W = globalThis.RLW, M = W.DOORS, BEST = 1, QSTAR = 1.0;
const run = (strategy, r, steps, o) => W.banditRun(M, steps, strategy, W.rng(W.hs(1, 1, r)), W.rng(W.hs(1, 2, r)), Object.assign({ keep: true }, o || {}));
const counts = (x, t) => { const N = [0, 0, 0]; for (let i = 0; i < t; i++) N[x.a[i]]++; return N };
const regretOf = N => N.reduce((s, n, a) => s + n * (QSTAR - M[a]), 0);
const out = { about: 'written by src/lesson_numbers.mjs from the course world engine; do not edit by hand' };

// ---- greedy, run 18: opens door 2 first (pays -0.03), then door 1, and never leaves door 1 ----
{ const x = run('greedy', 18, 1000);
  const d1 = []; for (let t = 0; t < 1000 && d1.length < 6; t++) if (x.a[t] === 0) d1.push(x.r[t]);
  const d1sixth = d1.pop();   // the sixth payout of door 1: the lesson's check in section 2
  const mean = [], alpha = []; let s = 0, q = 0;
  d1.forEach((r, i) => { s += r; mean.push(s / (i + 1)); q = q + 0.1 * (r - q); alpha.push(q) });
  // the incremental form step by step: old, target, 1/n, new
  const inc = []; let qq = 0; d1.forEach((r, i) => { const n = i + 1, nw = qq + (r - qq) / n; inc.push({ n, old: qq, target: r, alpha: 1 / n, new: nw }); qq = nw });
  const a01 = []; let qa = 0; d1.forEach((r, i) => { const nw = qa + 0.1 * (r - qa); a01.push({ n: i + 1, old: qa, target: r, new: nw }); qa = nw });
  const at20 = { Q: x.history[19], N: counts(x, 20) };
  out.greedy18 = { door1_sixth: d1sixth, check_sixth: mean[4] + (d1sixth - mean[4]) / 6, at20, acts_first_6: x.a.slice(0, 6).map(a => a + 1), rewards_first_6: x.r.slice(0, 6), door1_first5: d1, door1_running_mean: mean,
    incremental: inc, alpha01: a01, Q_after_1000: x.Q, N_after_1000: x.N, regret_1000: regretOf(x.N) } }

// ---- epsilon-greedy (0.1), run 7: on door 1 until step 85, when a random pick opens door 2 for the first time ----
{ const x = run('eps', 7, 1000);
  let first2 = -1; for (let t = 0; t < 1000; t++) if (x.a[t] === 1) { first2 = t + 1; break }
  const lead = []; for (let t = 0; t < 1000; t++) { const q = x.history[t]; let b = 0; for (let a = 1; a < 3; a++) if (q[a] > q[b]) b = a; lead.push(b) }
  let leadsFrom = -1; for (let t = 0; t < 1000; t++) { if (lead.slice(t).every(b => b === BEST)) { leadsFrom = t + 1; break } }
  const at = t => ({ t, Q: x.history[t - 1], N: counts(x, t) });
  let first3 = -1; for (let t = 0; t < 1000; t++) if (x.a[t] === 2) { first3 = t + 1; break }
  let lead3 = -1; for (let t = 0; t < 1000; t++) if (lead[t] === 2) { lead3 = t + 1; break }
  // which steps were random picks (replaying the choice stream exactly as world.js consumes it), up to step 120
  const randomPicks = (() => { const r = W.rng(W.hs(1, 2, 7)), out = []; for (let t = 1; t <= 120; t++) { const q = t > 1 ? x.history[t - 2] : [0, 0, 0]; let a, rnd = false;
    if (r() < 0.1) { a = Math.floor(r() * 3); rnd = true } else { const m = Math.max(...q), ties = [0, 1, 2].filter(b => q[b] === m); a = ties.length === 1 ? ties[0] : ties[Math.floor(r() * ties.length)] }
    if (a !== x.a[t - 1]) throw new Error('replay of run 7 differs at step ' + t); if (rnd) out.push([t, a + 1]) } return out })();
  out.eps7 = { first_door3_step: first3, door3_leads_from_step: lead3, random_picks_to_120: randomPicks, first_door2_step: first2, door2_payout_then: x.r[first2 - 1], door2_leads_from_step: leadsFrom,
    snapshots: [10, first2 - 1, first2, 100, 1000].map(at), acts_first_12: x.a.slice(0, 12).map(a => a + 1),
    explore_before: (() => { const N = counts(x, first2 - 1); return N })(), regret_1000: regretOf(x.N) } }

// ---- epsilon-greedy on run 18 (the greedy run of section 3), for comparison ----
{ const x = run('eps', 18, 1000); const f2 = x.a.indexOf(1) >= 0 ? x.a.indexOf(1) + 1 : null;
  out.eps18 = { N_after_1000: x.N, regret_1000: regretOf(x.N), first_door2_step: f2 } }

// ---- UCB (c = 2), run 18: tries each door once, then at step 7 goes back to door 2, the worst estimate but the least evidence ----
{ const x = run('ucb', 18, 1000);
  const sc = t => { const Q = t > 1 ? x.history[t - 2] : [0, 0, 0], N = counts(x, t - 1), lt = Math.log(t);
    return { t, Q, N, bonus: N.map(n => n ? 2 * Math.sqrt(lt / n) : null), score: N.map((n, a) => n ? Q[a] + 2 * Math.sqrt(lt / n) : null), pick: x.a[t - 1] + 1, paid: x.r[t - 1] } };
  out.ucb18 = { acts_first_10: x.a.slice(0, 10).map(a => a + 1), rewards_first_10: x.r.slice(0, 10), step4: sc(4), step5: sc(5), step6: sc(6), step7: sc(7),
    step100: sc(100), step1000: sc(1000), N_after_1000: x.N, Q_after_1000: x.Q, regret_1000: regretOf(x.N) } }

// ---- expected regret, 2000 runs, 10,000 steps; and optimistic starts over 1000 steps ----
const RUNS = 2000, T = 10000, EVERY = 50, curves = {};
for (const [nm, st, o] of [['greedy', 'greedy', {}], ['eps', 'eps', { eps: 0.1 }], ['ucb', 'ucb', { c: 2 }]]) {
  const cum = new Float64Array(T);
  for (let r = 0; r < RUNS; r++) { const x = W.banditRun(M, T, st, W.rng(W.hs(1, 1, r)), W.rng(W.hs(1, 2, r)), o); let c = 0; for (let t = 0; t < T; t++) { c += QSTAR - M[x.a[t]]; cum[t] += c } }
  curves[nm] = [0]; for (let t = EVERY; t <= T; t += EVERY) curves[nm].push(Math.round(cum[t - 1] / RUNS * 100) / 100);
  out['regret_' + nm] = Object.fromEntries([100, 1000, 2000, 2500, 5000, 10000].map(t => ['T' + t, cum[t - 1] / RUNS]));
}
const opt = {};
for (const [nm, o] of [['q0_5_alpha_0.1', { q0: 5, alpha: 0.1 }], ['q0_5_mean', { q0: 5 }]]) {
  let cum = 0, best = 0, stuck = 0;
  for (let r = 0; r < RUNS; r++) { const x = W.banditRun(M, 1000, 'greedy', W.rng(W.hs(1, 1, r)), W.rng(W.hs(1, 2, r)), o); for (let t = 0; t < 1000; t++) { cum += QSTAR - M[x.a[t]]; if (x.a[t] === BEST) best++ }
    let most = 0; for (let a = 1; a < 3; a++) if (x.N[a] > x.N[most]) most = a; if (most !== BEST) stuck++ }
  opt[nm] = { regret_1000: cum / RUNS, percent_best_door: 100 * best / (RUNS * 1000), runs_most_pulled_not_best: stuck } }
{ let cum = 0; for (let r = 0; r < RUNS; r++) { const x = W.banditRun(M, T, 'greedy', W.rng(W.hs(1, 1, r)), W.rng(W.hs(1, 2, r)), { q0: 5, alpha: 0.1 }); for (let t = 0; t < T; t++) cum += QSTAR - M[x.a[t]] }
  opt['q0_5_alpha_0.1'].regret_10000 = cum / RUNS }
out.optimistic = opt;
// the greedy experiment's first choice over the 2000 runs: how often it is door 2, and how often door 2's first payout is below 0
{ let firstD2 = 0, d2neg = 0; for (let r = 0; r < RUNS; r++) { const x = W.banditRun(M, 2, 'greedy', W.rng(W.hs(1, 1, r)), W.rng(W.hs(1, 2, r)), {}); if (x.a[0] === BEST) { firstD2++; if (x.r[0] < 0) d2neg++ } }
  out.greedy_first = { runs: RUNS, first_pick_door2: firstD2, of_which_paid_below_0: d2neg } }

// the share of the 2,000 runs on door 2, per block of 50 steps, from the world's canonical numbers (numbers.json, doors)
const NJ = JSON.parse(fs.readFileSync(path.join(HERE, '../../src/world/numbers.json'), 'utf8')).doors;
const bestFrac = { greedy: NJ.greedy.best_frac_blocks_of_50, eps: NJ['epsilon_0.1'].best_frac_blocks_of_50, ucb: NJ.ucb_c2.best_frac_blocks_of_50 };
const data = '// written by src/lesson_numbers.mjs (the course world engine; bestFrac copied from src/world/numbers.json); do not edit by hand\n' +
  'window.BLD={every:' + EVERY + ',runs:' + RUNS + ',steps:' + T + ',regret:' + JSON.stringify(curves) + ',bestFrac:' + JSON.stringify(bestFrac) + '};\n';
const jf = path.join(HERE, 'lesson_numbers.json'), df = path.join(HERE, 'parts/26_js_bl_0data.js');
const js = JSON.stringify(out, null, 1) + '\n';
if (process.argv.includes('--check')) {
  const bad = []; if (fs.readFileSync(jf, 'utf8') !== js) bad.push('lesson_numbers.json differs'); if (fs.readFileSync(df, 'utf8') !== data) bad.push('26_js_bl_0data.js differs');
  console.log(bad.length ? bad.join('; ') : 'lesson numbers: both files equal a fresh run'); process.exit(bad.length ? 1 : 0) }
fs.writeFileSync(jf, js); fs.writeFileSync(df, data);
console.log('wrote', path.relative(process.cwd(), jf), 'and', path.relative(process.cwd(), df));
