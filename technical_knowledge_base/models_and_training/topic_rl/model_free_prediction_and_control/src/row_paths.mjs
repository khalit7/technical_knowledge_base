// Lesson 3, section 7: expected return from a4 of acting epsilon-greedily (epsilon 0.1) around a safe path along row k of the cliff,
// for k = 1, 2, 3. Each cell's preferred move leads to that row, along it to column f, then down to the goal. Exact evaluation, no sampling.
import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
await import(path.resolve(here, '../../src/world/world.js'));
const { epsPolicy } = await import(path.resolve(here, 'lesson_numbers.mjs'));
const W = globalThis.RLW, g = W.stage4(), U = 0, D = 1, R = 3;
export function rowPath(k, eps = 0.1) {
  const Q = [];
  for (let s = 0; s < g.n; s++) {
    const r = Math.floor(s / g.w), c = s % g.w; // row 1 is the top (cidx: a1 is cell 0)
    const row = r + 1, col = c; let a;
    if (col === g.w - 1) a = D; else if (row === k) a = R; else if (row < k) a = D; else a = U;
    Q.push([0, 1, 2, 3].map(x => x === a ? 1 : 0));
  }
  return W.evalExact(g, epsPolicy(g, Q, eps), 1)[g.start];
}
if (process.argv[1] === fileURLToPath(import.meta.url)) for (const k of [1, 2, 3]) console.log(`row ${k}: ${rowPath(k).toFixed(2)}`);
