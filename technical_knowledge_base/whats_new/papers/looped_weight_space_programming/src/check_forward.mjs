// The page's JavaScript forward pass (parts/30_js_lw_model.js) against our numpy one (maze_forward.py fixtures -> inputs/fwd_ref.json):
// on three of our random mazes, every search flag of every loop, the loop at which the state stops changing, the final readout
// and the final hidden state must agree. Also checks the Fig. 1 trace (inputs/trace_small.json) loop by loop.
// usage: node technical_knowledge_base/whats_new/papers/looped_weight_space_programming/src/check_forward.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import vm from 'node:vm';
const here = path.dirname(fileURLToPath(import.meta.url));
const ctx = { window: {}, Math, Float64Array, Int32Array, Uint8Array, Infinity };
ctx.window = ctx; vm.createContext(ctx);
const WJ = JSON.parse(fs.readFileSync(path.join(here, 'inputs/maze_weights.json')));
ctx.LWW = Object.fromEntries(Object.entries(WJ).filter(([k]) => !k.startsWith('_')));
vm.runInContext(fs.readFileSync(path.join(here, 'parts/30_js_lw_model.js'), 'utf8'), ctx);
const M = ctx.LWM; const REF = JSON.parse(fs.readFileSync(path.join(here, 'inputs/fwd_ref.json')));
let bad = 0;
for (const r of REF) {
  const S = M.create(r.grid); const flags = [];
  while (!S.fixed && S.loop < S.R) { M.step(S); if (S.fixed) break; let f = ''; for (let i = 0; i < S.n; i++) for (let j = 7; j < 15; j++) f += String(Math.round(S.h[i * 35 + j])); flags.push(f) }
  const same = flags.length === r.loops && flags.every((f, i) => f === r.flags[i]);
  const out = M.readout(S).join('\n') === r.answer.join('\n');
  let sum = 0; for (const v of S.h) sum += Math.abs(v);
  const head = r.state_head.map((v, i) => Math.abs(v - S.h[i])).reduce((a, b) => Math.max(a, b), 0);
  const bfs = M.bfs(r.grid); const bfsOk = bfs.answer.join('\n') === r.answer.join('\n') && bfs.D === r.D;
  const ok = same && out && Math.abs(sum - r.state_sum) < 1e-6 * r.state_sum && head === 0 && bfsOk;
  if (!ok) bad++;
  console.log(`${r.grid.length}x${r.grid[0].length} D=${r.D}: loops ${flags.length}/${r.loops}, flags ${same ? 'identical' : 'DIFFER'}, readout ${out ? 'identical' : 'DIFFERS'}, state sum diff ${Math.abs(sum - r.state_sum).toExponential(1)}, first-cells max diff ${head}, JS BFS ${bfsOk ? 'agrees' : 'DIFFERS'}`);
}
const T = JSON.parse(fs.readFileSync(path.join(here, 'inputs/trace_small.json')));
const S = M.create(T.grid); let tr = true;
for (let t = 1; t < T.states.length; t++) { M.step(S); for (let i = 0; i < S.n; i++) for (let j = 0; j < 8; j++) if (Math.round(S.h[i * 35 + 7 + j]) !== T.states[t][i][j]) tr = false }
M.step(S); if (!S.fixed) tr = false;
console.log('Fig. 1 trace:', tr ? 'identical, fixed after loop ' + (T.states.length - 1) : 'DIFFERS'); if (!tr) bad++;
console.log(bad ? 'check_forward: ' + bad + ' problems' : 'check_forward: 0 problems'); process.exit(bad ? 1 : 0);
