// Lesson 6: every number the Reading tab quotes, computed with the course's world engine (../../src/world/world.js)
// and this lesson's engine (parts/22_js_l6_engine.js, the same file the page runs).
// Writes lesson_numbers.json and parts/21_js_l6_0data.js (the curves the charts draw, averaged over 100 runs).
// Run from src/: node lesson_numbers.mjs        (--check: recompute and compare with the files, write nothing)
// Seeds: model walks rng(hs(6, 3, run)); Dyna's real moves rng(hs(6, 1, run)) and planning draws rng(hs(6, 2, run)); MCTS rng(hs(6, 4, run)); the self-played game: floor rng(hs(6, 5, 0)), searches rng(hs(6, 6, k)).
import fs from 'node:fs'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
vm.runInThisContext(fs.readFileSync(path.join(HERE, '../../src/world/world.js'), 'utf8'));
vm.runInThisContext(fs.readFileSync(path.join(HERE, 'parts/22_js_l6_engine.js'), 'utf8'));
const R = globalThis.RLW, E = globalThis.L6E, g = R.stage2(), g1 = R.stage1();
const nm = s => R.cname(g, s), ix = c => R.cidx(g, c), A = R.ACT;
const r4 = x => Math.round(x * 1e4) / 1e4, r2 = x => Math.round(x * 100) / 100;
const out = {};
const VI = R.valueIteration(g, 1), Vs = VI.V;
out.Vstar = Object.fromEntries(g.live.map(s => [nm(s), r4(Vs[s])]));
const h = R.valueIteration(g1, 1).V;                       // the guess: the dry room's values (minus the moves to d4)
out.guess = Object.fromEntries(g.live.map(s => [nm(s), h[s]]));

// ---- 1. the model learned from walks of the random policy ----
const m1 = {};
for (const k of [1, 3, 10, 100]) {
  const { M, eps } = E.modelFromWalks(g, k, R.rng(R.hs(6, 3, 0)));
  const c = M[0][3]; let tried = 0, moves = 0; for (const s of g.live) for (let a = 0; a < 4; a++) if (M[s][a].n) tried++;
  for (const e of eps) moves += e.a.length;
  m1[k] = { a1R_n: c.n, a1R: Object.fromEntries(Object.entries(c.next).map(([s, v]) => [nm(+s), v])), pairsTried: tried, moves, lengths: k <= 3 ? eps.map(e => e.a.length) : undefined };
}
out.model = m1;

// ---- 2. Dyna-Q: 100 runs, 30 episodes, n = 0, 5, 50 ----
const RUNS = 100, EP = 30, dy = {};
for (const n of [0, 5, 10, 50]) {
  const lens = new Array(EP).fill(0), va1 = new Array(EP).fill(0);
  for (let run = 0; run < RUNS; run++) { const x = E.dyna(g, n, EP, { rReal: R.rng(R.hs(6, 1, run)), rPlan: R.rng(R.hs(6, 2, run)), keep: true });
    for (let e = 0; e < EP; e++) { lens[e] += x.lens[e] / RUNS; va1[e] += x.snaps[e][0] / RUNS } }
  dy[n] = { lens: lens.map(r2), Va1: va1.map(r2), first10: Math.round(lens.slice(0, 10).reduce((a, b) => a + b, 0)), last10: r2(lens.slice(20).reduce((a, b) => a + b, 0) / 10) };
}
// the worked step: run 0, n = 5, the first real move of episode 3
{ const x = E.dyna(g, 5, 3, { rReal: R.rng(R.hs(6, 1, 0)), rPlan: R.rng(R.hs(6, 2, 0)), traceEp: 2 });
  const t = x.trace[0], f = u => ({ s: nm(u[0]), a: A[u[1]], to: nm(u[2]), r: u[3], maxNext: r4(u[4]), target: r4(u[5]), old: r4(u[6]), new: r4(u[7]) });
  dy.worked = { run: 0, n: 5, episode: 3, lensRun0: x.lens, real: f(t.real), plans: t.plans.map(u => Object.assign(f(u), { tries: u[8], landed: u[9] })), tried: t.tried }; }
out.dyna = dy;
// the floor of the curves: epsilon-greedy (epsilon 0.1) on the true Q*, its expected moves from a1 (exact evaluation)
{ const G = R.greedy(g, Vs, 1).pi, pe = new Array(g.n).fill(null);
  for (const s of g.live) pe[s] = G[s].map(p => 0.9 * p + 0.1 / 4);
  out.epsGreedyQstarMoves = r2(-R.evalExact(g, pe, 1)[0]); }

// ---- 3. forward search at c1 (and a1) with the guess at the leaves ----
const sr = {};
for (const cell of ['c1', 'a1']) { sr[cell] = [];
  for (let d = 0; d <= 6; d++) { const x = E.search(g, ix(cell), d, h); sr[cell].push({ d, V: r4(x.V), Q: x.Q ? x.Q.map(r4) : null, leaves: E.leaves(g, ix(cell), d) }) } }
sr.QstarC1 = [0, 1, 2, 3].map(a => r4(R.qBackup(g, Vs, ix('c1'), a, 1)));
out.search = sr;

// ---- 4. MCTS at c1: one run kept in full (seed 0), and 200 runs for the decision ----
{ const m = E.mcts(g, ix('c1'), 200, h, { c: 2, r: R.rng(R.hs(6, 4, 0)), keep: true });
  const dep = n => { let d = 0; for (const e of n.A) for (const k in e.kids) d = Math.max(d, 1 + dep(e.kids[k])); return d };   // moves from the root to the deepest node
  out.mctsDepth200 = dep(m.root);
  const at = k => ({ N: m.trace[k - 1].rootN, Q: m.trace[k - 1].rootQ.map(q => q == null ? null : r4(q)), nodes: m.trace[k - 1].nodes });
  const sims = m.trace.slice(0, 6).map(t => ({ path: t.steps.map(s => ({ s: nm(s.s), a: A[s.a], to: nm(s.to), slip: s.d !== s.a, ucb: s.ucb.map(u => u === Infinity ? null : r4(u)) })), newCell: t.newCell == null ? null : nm(t.newCell), leafV: t.leafV, G: r4(t.G), phase: t.phase }));
  const rate = sims => { const cnt = [0, 0, 0, 0]; let nodes = 0; for (let s = 0; s < 200; s++) { const x = E.mcts(g, ix('c1'), sims, h, { c: 2, r: R.rng(R.hs(6, 4, s)) }); nodes += x.nodes; const N = x.root.A.map(e => e.N); cnt[N.indexOf(Math.max(...N))]++ } return { mostVisited: cnt, meanNodes: Math.round(nodes / 200) } };
  out.mcts = { c: 2, sims: 200, run0: { at4: at(4), at5: at(5), at10: at(10), at50: at(50), at200: at(200), first: sims, tree: E.treeData(m.root, 1) }, rate200: rate(200), rate2000: rate(2000) };
  const N = out.mcts.run0.at200.N, tot = N.reduce((a, b) => a + b, 0); out.mcts.run0.pi = N.map(x => r4(x / tot)); }

// ---- 5. one self-played game on the room, as AlphaZero would store it: section 4's search (200 simulations, a fresh tree) picks every move, the most
// visited is played, the slippery floor moves the agent; each position keeps (position, visit shares pi, z = minus the moves still taken to d4) ----
{ const floor = R.rng(R.hs(6, 5, 0)), rows = []; let s = ix('c1');
  for (let k = 0; ; k++) { const N = E.mcts(g, s, 200, h, { c: 2, r: R.rng(k === 0 ? R.hs(6, 4, 0) : R.hs(6, 6, k)) }).root.A.map(e => e.N), a = N.indexOf(Math.max(...N)), x = R.step(g, s, a, floor);
    rows.push({ s: nm(s), pi: N.map(n => r4(n / 200)), a: A[a], to: nm(x.s) }); s = x.s; if (x.done) break }
  rows.forEach((r, i) => { r.z = i - rows.length }); out.selfplay = rows; }

// ---- 6. model error: plan in a model learned from 3 walks (run 0), and over 100 models ----
{ const { M } = E.modelFromWalks(g, 3, R.rng(R.hs(6, 3, 0))), P = E.planInModel(E.learnedGrid(g, M), 1), Vr = R.evalExact(g, P.piT, 1);
  out.err = { run0: Object.fromEntries(g.live.map(s => [nm(s), { plan: [0, 1, 2, 3].filter(a => P.piT[s][a] > 0).map(a => A[a]).join(''), Vhat: r4(P.V[s]), Vreal: r4(Vr[s]), n: M[s][P.act[s]].n, landed: Object.fromEntries(Object.entries(M[s][P.act[s]].next).map(([k, v]) => [nm(+k), v])) }])) };
  out.err.byWalks = {};
  for (const k of [3, 10, 100]) { let pred = 0, real = 0, opt = 0;
    for (let run = 0; run < 100; run++) { const { M } = E.modelFromWalks(g, k, R.rng(R.hs(6, 3, run))), P = E.planInModel(E.learnedGrid(g, M), 1), V = R.evalExact(g, P.piT, 1);
      pred += P.V[0] / 100; real += V[0] / 100; if (P.V[0] > V[0] + 1e-9) opt++ }
    out.err.byWalks[k] = { pred: r2(pred), real: r2(real), optimistic: opt } }
  // compounding: where the route policy (right, then down in column d) is after t moves, model against the real room
  const act = {}; for (const s of g.live) act[s] = s % 4 < 3 ? 3 : 1;
  out.err.tv = {};
  for (const k of [3, 10, 100]) { const e = new Array(13).fill(0);
    for (let run = 0; run < 100; run++) { const { M } = E.modelFromWalks(g, k, R.rng(R.hs(6, 3, run))), T = E.cellDist(g, act, 0, 12), Mh = E.cellDist(g, act, 0, 12, M);
      for (let t = 0; t <= 12; t++) e[t] += E.tv(T[t], Mh[t]) / 100 }
    out.err.tv[k] = e.map(r4) }
  const T = E.cellDist(g, act, 0, 12); out.err.routeDoneBy = T.map(d => r4(d[ix('d4')])); }

// ---- In an LLM: best-of-N with a perfect checker on the route-as-tokens bridge ----
{ const p = R.routeSuccess(R.routePolicy([0.1, 0.3, 0.1, 0.3, 0.2])); out.bestOfN = { p: r4(p), N: Object.fromEntries([1, 4, 16, 64].map(n => [n, r4(1 - Math.pow(1 - p, n))])) } }

const json = JSON.stringify(out, null, 1) + '\n';
const data = '// written by src/lesson_numbers.mjs; do not edit by hand. The curves the Reading tab\'s charts draw (means over 100 runs).\n' +
  'window.L6D=' + JSON.stringify({ dyna: { 0: out.dyna[0].lens, 5: out.dyna[5].lens, 50: out.dyna[50].lens }, tv: out.err.tv }) + ';\n';
const fj = path.join(HERE, 'lesson_numbers.json'), fd = path.join(HERE, 'parts/21_js_l6_0data.js');
if (process.argv.includes('--check')) {
  const ok = fs.readFileSync(fj, 'utf8') === json && fs.readFileSync(fd, 'utf8') === data;
  console.log(ok ? 'lesson_numbers: equal' : 'lesson_numbers: DIFFERENT'); process.exit(ok ? 0 : 1);
}
fs.writeFileSync(fj, json); fs.writeFileSync(fd, data);
console.log('wrote lesson_numbers.json and parts/21_js_l6_0data.js');
