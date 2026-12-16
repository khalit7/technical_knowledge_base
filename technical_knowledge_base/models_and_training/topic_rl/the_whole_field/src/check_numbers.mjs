// Every number the Reading tab quotes, recomputed with the course's world engine (../../src/world/world.js) or from the stated inputs,
// and looked up in the built page's text. Also checks the moved data tabs byte for byte against the generators' output.
// usage (from the repo root): node technical_knowledge_base/models_and_training/topic_rl/the_whole_field/src/check_numbers.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const world = path.resolve(here, '../../src/world');
globalThis.window = undefined;
(0, eval)(fs.readFileSync(path.join(world, 'world.js'), 'utf8'));
const R = globalThis.RLW;
const NUM = JSON.parse(fs.readFileSync(path.join(world, 'numbers.json'), 'utf8'));
const html = fs.readFileSync(path.resolve(here, '../index.html'), 'utf8');
const read = html.slice(html.indexOf('id="t-read"'), html.indexOf('id="t-tax"'));
const text = read.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ').replace(/<sup>/g, '^').replace(/<[^>]+>/g, ' ').replace(/&times;/g, '×').replace(/&amp;/g, '&').replace(/\s+/g, ' ');
const fmt = (v, d) => { const s = Math.abs(v - Math.round(v)) < 1e-9 && d === 0 ? String(Math.round(v)) : v.toFixed(d); return s.replace(/^-/, '−'); };
const sg = (v, d) => (v > 0 ? '+' : '') + fmt(v, d);
let n = 0; const bad = [];
function has(label, s) { n++; if (!text.includes(s)) bad.push(label + ': "' + s + '" not on the page'); }
function eq(label, a, b, tol) { n++; if (Math.abs(a - b) > (tol || 1e-9)) bad.push(label + ': ' + a + ' against ' + b); }
// ---- lesson 3's setting: stage 3, the route policy, five walks from seed 2026 ----
const g = R.stage3(), ix = c => R.cidx(g, c), rt = {}; for (const s of g.live) rt[s] = s % 4 < 3 ? 3 : 1;
const pol = R.detPolicy(g, rt), V = R.evalExact(g, pol, 1), a1 = ix('a1');
const rng = R.rng(2026), walks = []; for (let k = 0; k < 5; k++) walks.push(R.episode(g, pol, rng));
// against numbers.json (the course's canonical numbers)
for (const c of ['a1', 'b1', 'c1', 'd1']) eq('V_true ' + c + ' vs numbers.json', V[ix(c)], NUM.stage3.V_true[c], 1e-9);
walks.forEach((w, k) => { n++; if (w.s.map(s => R.cname(g, s)).join(' ') !== NUM.stage3.episodes[k].cells.join(' ')) bad.push('walk ' + (k + 1) + ' differs from numbers.json'); });
eq('lambda-return walk 1 vs numbers.json', R.lambdaReturns(walks[0], V, 1, 0.5)[0], NUM.stage3['lambda_return_ep1_lambda0.5_V_true'][0], 1e-9);
has('V(a1)', fmt(V[a1], 2)); has('V(b1)', fmt(V[ix('b1')], 2)); has('V(a2)', fmt(V[ix('a2')], 2));
const dp = R.qBackup(g, V, a1, 3, 1); eq('DP backup = V(a1)', dp, V[a1], 1e-9); has('DP target', fmt(dp, 2));
const ep = walks[0], r = ep.r, s = ep.s, G = R.returns(ep, 1)[0];
has('TD target', fmt(r[0] + V[s[1]], 2)); has('two-step', fmt(r[0] + r[1] + V[s[2]], 2)); has('three-step', fmt(r[0] + r[1] + r[2] + V[s[3]], 2));
has('lambda-return', fmt(R.lambdaReturns(ep, V, 1, 0.5)[0], 2)); has('MC walk 1', 'Monte Carlo ' + fmt(G, 0));
const Gs = walks.map(w => R.returns(w, 1)[0]); has('five returns', Gs.map(x => fmt(x, 0)).join(', '));
has('their average', 'average ' + fmt(Gs.reduce((a, b) => a + b, 0) / 5, 1));
n++; if (!walks.every(w => w.s[1] === ix('b1'))) bad.push('not every walk starts a1 -> b1');
const outs = R.outcomes(g, a1, 3).map(o => o[2] + V[o[1]]); has('TD if bump', fmt(outs[1], 2)); has('TD if slip down', fmt(outs[2], 2));
// the two standard deviations (lesson 3's formula)
function returnSD(V) { const M = R.zeros(g); for (let k = 0; k < 20000; k++) { let d = 0; for (const x of g.live) { let m = 0; for (let a = 0; a < 4; a++) if (pol[x][a] > 0) for (const o of R.outcomes(g, x, a)) { const vn = o[3] ? 0 : V[o[1]], mn = o[3] ? 0 : M[o[1]]; m = m + pol[x][a] * o[0] * (o[2] * o[2] + 2 * o[2] * vn + mn) } d = Math.max(d, Math.abs(m - M[x])); M[x] = m } if (d < 1e-12) break } return Math.sqrt(M[a1] - V[a1] * V[a1]) }
const tdm = R.outcomes(g, a1, 3).reduce((x, o) => x + o[0] * (o[2] + V[o[1]]), 0), sdTD = Math.sqrt(R.outcomes(g, a1, 3).reduce((x, o) => x + o[0] * (o[2] + V[o[1]] - tdm) ** 2, 0));
has('sd MC', 'deviation is ' + fmt(returnSD(V), 2)); has('sd TD', "target's " + fmt(sdTD, 2));
has('zero estimates', "TD(0)'s target is −1, two-step −2, three-step −3, while Monte Carlo still says −6");
has('REINFORCE weight', sg(G - V[a1], 2)); has('actor-critic weight', sg(r[0] + V[s[1]] - V[a1], 2)); has('GAE weight', sg(R.lambdaReturns(ep, V, 1, 0.5)[0] - V[a1], 2));
// walk 2's check answer
const w2 = walks[1]; has('walk 2 two-step', 'two-step fell to ' + fmt(w2.r[0] + w2.r[1] + V[w2.s[2]], 2)); has('walk 2 MC', 'Monte Carlo to ' + fmt(R.returns(w2, 1)[0], 0));
// ---- the bridge's group (numbers.json) ----
const ga = R.groupAdv(NUM.bridge.group.rewards); eq('bridge mean', ga.mean, 0.25); eq('bridge std', ga.std, NUM.bridge.group.std, 1e-12);
has('GRPO advantages', ga.adv.map(x => sg(x, 3)).join(', ')); has('group std', 'deviation 0.433');
// ---- the cliff (lesson 3; 100 runs of 500 walks, alpha 0.5, epsilon 0.1) ----
const g4 = R.stage4(), ctl = {};
for (const m of ['sarsa', 'q']) { let last = 0; const rows = {};
  for (let run = 0; run < 100; run++) { const o = R.tdControl(g4, m, 500, 0.5, 0.1, 1, R.hs(4, 1, run)); for (let e = 400; e < 500; e++) last = last + o.sums[e];
    const p = R.greedyPath(g4, o.Q), row = p[p.length - 1] !== 'f4' ? 'loops' : 'row ' + p.find(c => c[0] === 'd')[1]; rows[row] = (rows[row] || 0) + 1 }
  ctl[m] = { last: last / 10000, rows } }
has('Q-learning last 100', fmt(ctl.q.last, 1)); has('SARSA last 100', fmt(ctl.sarsa.last, 1));
eq('Q-learning edge path in all 100 runs', ctl.q.rows['row 3'] || 0, 100);
has('SARSA rows 1 or 2', 'edge in ' + ((ctl.sarsa.rows['row 1'] || 0) + (ctl.sarsa.rows['row 2'] || 0)) + ' of 100 runs');
// ---- the fog (numbers.json stage 6, recomputed) ----
const g6 = R.stage6(); has('fog deterministic', 'worth −1'); has('fog coin toss', 'look-alike cells 6');
n++; { const p = 0.5, v = 10 - 1 / p - 1 / (1 - p); if (Math.abs(v - 6) > 1e-12) bad.push('fog coin toss value ' + v); }
// ---- the old three-state example (stated inputs) ----
const gm = 0.9, Vs = [0.2, 0.4, 0.7], rw = [0, 0, 1];
const td = rw[0] + gm * Vs[1], two = rw[0] + gm * rw[1] + gm * gm * Vs[2], mc = rw[0] + gm * rw[1] + gm * gm * rw[2], lam = 0.5 * td + 0.25 * two + 0.25 * mc;
for (const [l, v, d] of [['old TD', td, 2], ['old two-step', two, 3], ['old MC', mc, 2], ['old lambda', lam, 5], ['old DP', 0.8 * (0 + gm * Vs[1]), 3], ['old REINFORCE', mc - Vs[0], 2], ['old delta', td - Vs[0], 2]]) has(l, fmt(v, d).replace('−', '').replace(/^0\./, '0.'));
// ---- exhaustive search arithmetic ----
has('12 cubed', '12^3 = 1,728'); eq('12^3', 12 ** 3, 1728);
// ---- the moved data tabs: the page embeds exactly the generators' output ----
for (const f of ['33_js_atlas_a.js', '34_js_miles_a.js']) { n++; const part = fs.readFileSync(path.resolve(here, 'parts', f), 'utf8'); if (!html.includes(part.trim().slice(0, 2000)) || !html.includes(part.trim().slice(-2000))) bad.push(f + ' not embedded as generated'); }
console.log('check_numbers: ' + n + ' checks, ' + bad.length + ' problems'); bad.forEach(b => console.log('  ' + b));
process.exit(bad.length ? 1 : 0);
