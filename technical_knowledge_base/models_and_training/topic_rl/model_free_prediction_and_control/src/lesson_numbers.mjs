// Exact numbers quoted in the lesson (Reading tab) that need the model, computed with the course's world engine.
// Run from the repo root: node technical_knowledge_base/models_and_training/topic_rl/model_free_prediction_and_control/src/lesson_numbers.mjs
// Imported by check_lesson.mjs (numbers()).
import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
await import(path.resolve(here, '../../src/world/world.js'));
const W = globalThis.RLW;

// the standard deviation of the return from s under policy pi: E[G^2] solved by sweeps (the chain is absorbing), then sd = sqrt(E[G^2] - V^2)
export function returnSD(g, pi, V, s) {
  const M = W.zeros(g);
  for (let k = 0; k < 20000; k++) {
    let d = 0;
    for (const x of g.live) {
      let m = 0;
      for (let a = 0; a < 4; a++) if (pi[x][a] > 0) for (const o of W.outcomes(g, x, a)) {
        const [p, n, r, done] = o, vn = done ? 0 : V[n], mn = done ? 0 : M[n];
        m += pi[x][a] * p * (r * r + 2 * r * vn + mn);
      }
      d = Math.max(d, Math.abs(m - M[x])); M[x] = m;
    }
    if (d < 1e-12) break;
  }
  return Math.sqrt(M[s] - V[s] * V[s]);
}
// an epsilon-greedy policy on Q (ties split evenly in the greedy part)
export function epsPolicy(g, Q, eps) {
  const pi = new Array(g.n).fill(null);
  for (const s of g.live) {
    const q = Q[s], b = Math.max(...q), ties = [0, 1, 2, 3].filter(a => q[a] >= b - 1e-9);
    pi[s] = [0, 1, 2, 3].map(a => eps / 4 + (ties.includes(a) ? (1 - eps) / ties.length : 0));
  }
  return pi;
}

export function numbers() {
  // Part 1: the route policy on the slippery floor
  const g3 = W.stage3(), i3 = n => W.cidx(g3, n), rt = {};
  for (const s of g3.live) rt[s] = s % 4 < 3 ? 3 : 1;
  const pol = W.detPolicy(g3, rt), Vt = W.evalExact(g3, pol, 1), a1 = i3('a1');
  const sdMC = returnSD(g3, pol, Vt, a1);
  const outs = W.outcomes(g3, a1, 3).map(o => ({ p: o[0], v: o[2] + Vt[o[1]] }));
  const mean = outs.reduce((x, o) => x + o.p * o.v, 0), sdTD = Math.sqrt(outs.reduce((x, o) => x + o.p * (o.v - mean) ** 2, 0));
  // Part 2: the cliff
  const g4 = W.stage4(), i4 = n => W.cidx(g4, n), vi = W.valueIteration(g4, 1, 1e-12), Qs = W.greedy(g4, vi.V, 1).Q;
  const epsOnQstar = W.evalExact(g4, epsPolicy(g4, Qs, 0.1), 1)[g4.start];
  const pb = 0.925, pPath = pb ** 7;
  // section 3: the wobble of a constant-alpha Monte Carlo estimate (exponentially weighted average of independent returns)
  const ewmaSD = sdMC * Math.sqrt(0.1 / 1.9);
  // section 3: the same wobble simulated (seed 2028, 20,000 walks, every-visit updates of a1 with alpha 0.1, the first 200 walks dropped):
  // a wall bump in a1 gives a1 a second, correlated update in the same walk, so the SD is above the formula's
  let simSD; { const r = W.rng(2028); let v = Vt[a1], n = 0, m = 0, q = 0;
    for (let k = 0; k < 20000; k++) { const e = W.episode(g3, pol, r); let G = 0; const Gs = [];
      for (let t = e.r.length - 1; t >= 0; t--) { G += e.r[t]; if (e.s[t] === a1) Gs.push(G); }
      for (const x of Gs.reverse()) v += 0.1 * (x - v);
      if (k >= 200) { n++; const d = v - m; m += d / n; q += d * (v - m); } }
    simSD = Math.sqrt(q / (n - 1)); }
  // section 3: 100 more seeded walks (seed 2027), continuing from the five-walk estimates (the world's numbers.json lists the run from zero)
  const r1 = W.rng(2026), walks = []; for (let k = 0; k < 5; k++) walks.push(W.episode(g3, pol, r1));
  const mc5 = W.mcPredict(g3, walks, 1, 0.1), td5 = W.td0(g3, walks, 1, 0.1);
  const r2 = W.rng(2027), w100 = []; for (let k = 0; k < 100; k++) w100.push(W.episode(g3, pol, r2));
  const mc105 = W.mcPredict(g3, w100, 1, 0.1, false, mc5.V).V[a1], td105 = W.td0(g3, w100, 1, 0.1, td5.V).V[a1];
  // section 4: online TD(lambda) with accumulating traces on walk 1 from estimates of 0 (lambda 0.5, alpha 0.1), against the offline lambda-return update
  const lam = 0.5, al = 0.1, V = W.zeros(g3), z = W.zeros(g3), e = walks[0];
  for (let t = 0; t < e.r.length; t++) {
    const s = e.s[t], n = e.s[t + 1], last = e.done && t === e.r.length - 1, d = e.r[t] + (last ? 0 : V[n]) - V[s];
    for (let i = 0; i < z.length; i++) z[i] *= lam; z[s] += 1;
    for (let i = 0; i < V.length; i++) V[i] += al * d * z[i];
  }
  const onlineA1 = V[a1], offlineA1 = W.offlineLambda(g3, [e], 1, lam, al).V[a1], lamRetA1 = W.lambdaReturns(e, W.zeros(g3), 1, lam)[0];
  return {
    VtRoute: Object.fromEntries(['b1', 'c1', 'd1', 'd2', 'd3', 'a2'].map(c => [c, Vt[i3(c)]])),
    Vstar_a1: W.valueIteration(g3, 1, 1e-12).V[a1],
    ewmaSD, simSD, mc105, td105, onlineA1, offlineA1, lamRetA1,
    Vt_a1: Vt[a1], Vt_d1: Vt[i3('d1')], sdMC, sdTD, tdTargets: outs.map(o => o.v), shareAfter5: 1 - 0.9 ** 5,
    Vstar_a4: vi.V[g4.start], Qc3: Qs[i4('c3')], Qb3: Qs[i4('b3')], epsOnQstar,
    pPath, rho: 1 / pPath, uniformWeight: 4 ** 7, rhoEps02: 1 / 0.85 ** 7,
  };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const n = numbers(), r = x => Array.isArray(x) ? x.map(v => +v.toFixed(4)) : +x.toFixed(4);
  for (const k in n) console.log(k.padEnd(14), JSON.stringify(r(n[k])));
}
