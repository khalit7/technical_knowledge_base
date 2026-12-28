// Run the page's simulator code (parts/31_js_sim_1core.js) on every latency case in out/expected.json
// (written by reference.py) and compare. Usage: node code/check_js.mjs
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.dirname(here);
const window = {};
new Function('window', fs.readFileSync(path.join(root, '..', 'parts', '31_js_sim_1core.js'), 'utf8'))(window);
const C = window.SIMC;
const ex = JSON.parse(fs.readFileSync(path.join(root, 'out', 'expected.json'), 'utf8'));
let n = 0, bad = 0;
function eq(a, b, where) {
  n++;
  const ok = (typeof a === 'number' && typeof b === 'number') ? Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b)) : JSON.stringify(a) === JSON.stringify(b);
  if (!ok) { bad++; if (bad < 10) console.log('MISMATCH', where, a, b); }
}
function cmp(got, want, where) { for (const k of Object.keys(want)) eq(got[k], want[k], where + '.' + k); }
// the models of divergence, coalescing, banks, occupancy and tiling left the page; expected.json still holds them for reference.py
for (const [key, want] of Object.entries(ex.latency)) {
  const p = key.split('/');
  if (p[0] === 'trace') cmp(C.latencySim(+p[1], +p[2], +p[3], 1, 200, 60), want, key);
  else cmp(C.latencySim(+p[0], +p[1], +p[2], +p[3]), want, key);
}
console.log(`check_js: ${n} values compared, ${bad} mismatches`);
process.exit(bad ? 1 : 0);
