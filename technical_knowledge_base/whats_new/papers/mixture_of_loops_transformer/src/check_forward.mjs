// The page's toy U-MoLT (parts/22_js_toy_model.js) against the numpy reference (molt_toy.py -> inputs/toy_ref.json):
// every logit of every loop (loop KV and the loop-residual twin) and of MoL decoding, three seeds and weight scales.
// Also: in the JS model, position t equals the MoL answer exactly (bit for bit) from loop t+1 on, never earlier.
// usage: node src/check_forward.mjs   (prints max differences; exits 1 on any problem)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
(0, eval)(fs.readFileSync(path.join(here, 'parts/22_js_toy_model.js'), 'utf8'));
const M = globalThis.MOLT, REF = JSON.parse(fs.readFileSync(path.join(here, 'inputs/toy_ref.json')));
let worst = 0, problems = [];
const cmp = (a, b) => { let m = 0; a.forEach((row, t) => row.forEach((v, i) => { m = Math.max(m, Math.abs(v - b[t][i])) })); return m };
for (const r of REF) {
  const m = M.build(r.seed, r.scale);
  if (JSON.stringify(m.toks) !== JSON.stringify(r.toks)) problems.push(`seed ${r.seed}: tokens differ`);
  for (const mode of ['kv', 'res']) { const U = M.unroll(m, mode, r[mode].length); U.forEach((u, i) => { worst = Math.max(worst, cmp(u, r[mode][i])) }) }
  const ml = M.mol(m); worst = Math.max(worst, cmp(ml, r.mol));
  const U = M.unroll(m, 'kv', m.toks.length + 4);
  ml.forEach((v, t) => { const first = U.findIndex(u => u[t].every((x, i) => x === v[i])) + 1;
    if (first !== t + 1) problems.push(`seed ${r.seed}: position ${t} first exact at loop ${first}`);
    if (U.slice(first - 1).some(u => !u[t].every((x, i) => x === v[i]))) problems.push(`seed ${r.seed}: position ${t} not stable`) });
}
if (worst > 1e-9) problems.push('max logit difference ' + worst);
console.log('check_forward: max |JS - numpy| over all logits', worst.toExponential(2), problems.length ? problems.join('; ') : '; 0 problems');
process.exit(problems.length ? 1 : 0);
