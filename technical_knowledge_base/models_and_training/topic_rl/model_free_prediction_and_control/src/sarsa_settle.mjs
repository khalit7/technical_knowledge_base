// Lesson 3, section 7 aside: where SARSA settles with a small step size and many walks (alpha 0.02, 20,000 walks, epsilon 0.1, 20 seeded runs):
// the row in which each run's greedy path crosses column d.
import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
await import(path.resolve(here, '../../src/world/world.js'));
const W = globalThis.RLW, g = W.stage4();
export function settle(runs = 20) {
  const rows = {};
  for (let k = 0; k < runs; k++) {
    const res = W.tdControl(g, 'sarsa', 20000, 0.02, 0.1, 1, W.hs(4, 2, k));
    const p = W.greedyPath(g, res.Q), d = (Array.isArray(p) ? p : p.path).find(c => c[0] === 'd');
    const key = d ? 'row ' + d[1] : 'loops'; rows[key] = (rows[key] || 0) + 1;
  }
  return rows;
}
if (process.argv[1] === fileURLToPath(import.meta.url)) console.log(settle());
