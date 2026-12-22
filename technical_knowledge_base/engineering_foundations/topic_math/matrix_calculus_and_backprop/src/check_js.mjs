// Run the page's maths (parts/22b_js_core.js) and compare with expected.json (from recompute.py).
// usage: node src/check_js.mjs     exits 1 on any mismatch
import fs from 'node:fs'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const H = path.dirname(fileURLToPath(import.meta.url));
const ctx = { window: {}, Math, JSON, Array, Set, Object, Number, String }; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(H, 'parts/22b_js_core.js'), 'utf8'), ctx);
const M = ctx.window.MC, E = JSON.parse(fs.readFileSync(path.join(H, 'expected.json'), 'utf8'));
let n = 0, bad = 0;
const flat = a => Array.isArray(a) ? a.flat(3) : [a];
function cmp(name, a, b, tol = 1e-9) { n++; const x = flat(a), y = flat(b);
  const err = x.length !== y.length ? Infinity : Math.max(0, ...x.map((v, i) => Math.abs(v - y[i])));
  if (!(err <= tol)) { bad++; console.log('MISMATCH', name, err); } }
const cv = M.chainVals(9); cmp('chain h', cv.h, E.chain9.h); cmp('chain gw', cv.gw, E.chain9.gw); cmp('chain loss', cv.loss, E.chain9.loss);
for (const [key, v] of Object.entries(E.schedules)) { const [nn, mode, seg] = key.split('_'); const r = M.chainSchedule(+nn, mode, +seg);
  cmp('schedule ' + key, [r.peak, r.fw, r.rc, r.bw], [v.peak, v.fw, v.rc, v.bw], 0); }
console.log('check_js:', n, 'checks,', bad, 'mismatches');
process.exit(bad ? 1 : 0);
