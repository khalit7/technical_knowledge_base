// Runs the page's own JS (parts/22_js_qsim.js) in node and compares with recompute_out.json (Python mirror).
// Run from src/: python3 recompute.py && node check_sim.mjs
import fs from 'node:fs';
const R = JSON.parse(fs.readFileSync('recompute_out.json', 'utf8'));
globalThis.window = globalThis; globalThis.document = { getElementById: () => null };
eval(fs.readFileSync('parts/22_js_qsim.js', 'utf8'));
let bad = 0;
const keys = ['admitted', 'completed', 'rejected', 'redeliveries', 'duplicates', 'dedup', 'dlq', 'crashes', 'left', 'effects', 'L', 'X', 'Wmean', 'maxAge'];
for (const [name, v] of Object.entries(R.qsim)) {
  const js = window.QSIM.run(v.params).st;
  for (const k of keys) { const a = js[k], b = v.st[k]; if (Math.abs(a - b) > 1e-4 * Math.max(1, Math.abs(b))) { bad++; console.log(name, k, 'js', a, 'py', b) } }
}
console.log(bad ? 'MISMATCHES ' + bad : 'JS simulator matches recompute.py exactly (' + Object.keys(R.qsim).length + ' presets; Kafka murmur2 moved to lesson 8 with A10)');
process.exit(bad ? 1 : 0);
