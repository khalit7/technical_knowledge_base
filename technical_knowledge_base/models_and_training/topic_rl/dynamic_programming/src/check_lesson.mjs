// The lesson's prose numbers against the course's world engine: each number is recomputed here and must appear,
// formatted as the page writes it, in the Reading tab's text (the lesson). Run from the repo root:
// node technical_knowledge_base/models_and_training/topic_rl/dynamic_programming/src/check_lesson.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
await import(path.resolve(here, '../../src/world/world.js'));
const W = globalThis.RLW;
const html = fs.readFileSync(path.resolve(here, '../index.html'), 'utf8');
const read = html.slice(html.indexOf('id="t-read"'), html.indexOf('id="t-adv"'))
  .replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, '').replace(/&nbsp;|\s+/g, ' ');
const f = (x, d) => (x < 0 ? '−' : '') + Math.abs(x).toFixed(d);
const g1 = W.stage1(), g2 = W.stage2(), c1 = n => W.cidx(g1, n), c2 = n => W.cidx(g2, n);
const U = W.uniform(g1), Vr = W.evalExact(g1, U, 1), pe = W.policyEval(g1, U, 1, { theta: 1e-6 });
const vi1 = W.valueIteration(g1, 1, 1e-6), vi2 = W.valueIteration(g2, 1, 1e-6), pi1 = W.policyIteration(g1, 1), pi2 = W.policyIteration(g2, 1);
const Vs = vi2.V, Qs = W.greedy(g2, Vs, 1).Q, Qr = W.greedy(g1, Vr, 1).Q, Vr2 = W.evalExact(g2, W.uniform(g2), 1);
const want = [
  ['random V(a1)', f(Vr[c1('a1')], 2)], ['random V(a2)', `V(a2) = V(b1) = ${f(Vr[c1('a2')], 2)}`], ['Q random a1 up', f(Qr[c1('a1')][0], 2)],
  ['Q random a1 down', f(Qr[c1('a1')][1], 2)], ['sweeps to 1e-6', `Sweep ${pe.sweeps}`], ['sweep 2 d3', f(pe.history[2][c1('d3')], 2)],
  ['sweep 3 d3', `= ${f(pe.history[3][c1('d3')], 2)}; c4 the same`], ['sweep 3 c3', `c3 ${f(pe.history[3][c1('c3')], 2)}`],
  ['sweep 10 a1', `a1 ${f(pe.history[10][c1('a1')], 2)}`], ['sweep 100 a1', `a1 ${f(pe.history[100][c1('a1')], 2)}`],
  ['Q random b1 right', f(Qr[c1('b1')][3], 2)], ['Q random b1 down', f(Qr[c1('b1')][1], 2)],
  ['PI evaluations, room', `This is policy iteration: ${['', 'one', 'two', 'three'][pi1.iterations]} evaluations`],
  ['PI evaluations, slippery', `policy iteration needs ${pi2.iterations} evaluations`],
  ['VI sweeps, room', `${['', '', '', '', '', '', '', 'Seven'][vi1.sweeps]} sweeps here`], ['VI sweeps, slippery', `${vi2.sweeps} sweeps until`],
  ['V*(a1) slippery', f(Vs[c2('a1')], 2)], ['V*(c3) slippery', `= ${f(Vs[c2('c3')], 2)}.`], ['-1 + V*(c4)', `0.8 (${f(-1 + Vs[c2('c4')], 2)})`],
  ['-1 + V*(b3)', `0.1 (${f(-1 + Vs[c2('b3')], 2)})`], ['Q* c3 up', `up and left ${f(Qs[c2('c3')][0], 2)}`], ['Q* b1 right', `right is worth ${f(Qs[c2('b1')][3], 2)}`],
  ['Q* b1 down', `down ${f(Qs[c2('b1')][1], 2)}`], ['VI slippery a1 after 6', `a1 still says ${f(vi2.history[6][c2('a1')], 2)}`],
  ['random V same on both floors', `V(a1) = ${f(Vr2[c2('a1')], 2)} on both floors`],
  ['bridge toy policy', `about ${String(+W.routeSuccess(W.routePolicy([0.1, 0.3, 0.1, 0.3, 0.2])).toFixed(4))}`],
  ['PI sweeps from 0', (() => { const h = pi1.history, ps = [U, h[0].pi, h[1].pi].map(p => W.policyEval(g1, p, 1, { theta: 1e-6 }).sweeps); return `${ps.join(" + ")} = ${ps.reduce((a, b) => a + b)} sweeps` })()],
  ['chain a2 down', `Q(a2, down) = −1 + V(a3) = ${f(Qr[c1('a2')][1], 2)}`], ['chain two swaps', `−1 + (${f(Qr[c1('a2')][1], 2)}) = ${f(-1 + Qr[c1('a2')][1], 2)}`],
];
let bad = 0;
if (Math.abs(Vr2[c2('a1')] - Vr[c1('a1')]) > 1e-9) { bad++; console.log('random policy values differ between floors') }
for (const [name, s] of want) if (!read.includes(s)) { bad++; console.log(`MISSING ${name}: "${s}"`) }
console.log(`lesson numbers: ${want.length} checked against the world engine, ${bad} problems`);
process.exit(bad ? 1 : 0);
