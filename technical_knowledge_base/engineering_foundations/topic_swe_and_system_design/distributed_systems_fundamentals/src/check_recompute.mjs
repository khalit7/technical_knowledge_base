// Compare the page's JavaScript (the history checker) with recompute_out.json from recompute.py.
// Run from this folder: python3 recompute.py && node check_recompute.mjs
import fs from 'fs'; import vm from 'vm'; import path from 'path'; import { fileURLToPath } from 'url';
const H = path.dirname(fileURLToPath(import.meta.url));
const R = JSON.parse(fs.readFileSync(path.join(H, 'recompute_out.json'), 'utf8'));
const ctx = { window: {}, Math, Uint32Array, Int16Array, Array, Set, Object, Error, Infinity, console, document: { getElementById: () => null } };
ctx.RD = { onRender() {}, onResize() {}, onRenderAdv() {}, onResizeAdv() {}, width: () => 400, svg: () => '', t: () => '' }; vm.createContext(ctx);
for (const f of ['32_js_hist.js']) vm.runInContext(fs.readFileSync(path.join(H, 'parts', f), 'utf8'), ctx);
let bad = 0, n = 0;
const eq = (a, b, w) => { n++; if (JSON.stringify(a) !== JSON.stringify(b)) { bad++; console.log('MISMATCH', w, JSON.stringify(a), JSON.stringify(b)) } };
const Hs = ctx.window.DSF_H;
for (const h of R.defs.HIST) { const j = Hs.HIST.find(x => x.id === h.id);
  eq(j.ops.map(o => ({ p: o.p, s: o.s, e: o.e, f: o.f, v: o.v })), h.ops, 'history ' + h.id);
  eq(!!Hs.check(j.ops, true), R.hist[h.id].lin, 'lin ' + h.id); eq(!!Hs.check(j.ops, false), R.hist[h.id].seq, 'seq ' + h.id) }
if (R.measured_table_mismatches.length) { bad++; console.log('measured table', R.measured_table_mismatches) }
console.log(`checks=${n} mismatches=${bad}`); process.exit(bad ? 1 : 0);
