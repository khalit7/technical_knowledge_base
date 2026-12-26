// The rule in the page (45_js_fl_rule.js) against lesson3/rule.py, and against the recorded runs.  node lesson3/check_rule.mjs
import { createRequire } from 'node:module'; import { execFileSync } from 'node:child_process'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), tmp = fs.readFileSync(path.join(here, '../parts/45_js_fl_rule.js'), 'utf8'), m = { exports: {} }; new Function('module', tmp)(m); const rule = m.exports.rule; let bad = 0;
const C = []; for (const s of [1e3, 1e5, 5e6, 2e8, 5e10]) for (const t of [.001, .01, .08, .3]) for (const l of [10, 50, 1000, 10000]) for (const w of [16384, 65536, 1048576, 3e8]) C.push([s, t, l * 125000, w]);
const P = JSON.parse(execFileSync('python3', ['-B', '-c', 'import json,sys\nsys.path.insert(0,sys.argv[1])\nfrom rule import seconds\nprint(json.dumps([seconds(*c) for c in json.loads(sys.argv[2])]))', here, JSON.stringify(C)]));
C.forEach((c, i) => { if (Math.abs(rule(...c).s - P[i]) > 1e-6 * P[i]) { bad++; console.log('differs from rule.py', c, rule(...c).s, P[i]) } });
const med = a => a.sort((x, y) => x - y)[a.length >> 1], S = JSON.parse(fs.readFileSync(path.join(here, 'out/sizes.json')));
for (const r of S) { const x = rule(5e6, r.trip / 1000, r.line * 125000, r.room).s, y = med(r.seconds), d = (y / x - 1) * 100; console.log(`trip ${r.trip} ms, ${r.line} Mbit/s, window ${r.room}: rule ${x.toFixed(2)} s, measured ${y.toFixed(2)} s, ${d.toFixed(0)}%`); if (d < -1 || d > 11) bad++ }
for (const [c, by] of [[[5e6, .08, 6.25e6, 65536], 'window'], [[5e6, .08, 6.25e6, 3e6], 'line'], [[1e5, .08, 6.25e6, 3e6], 'trips'], [[1e3, .08, 6.25e6, 65536], 'trips'], [[5e10, .08, 1.25e9, 3e6], 'window']]) if (rule(...c).by !== by) { bad++; console.log('named wrongly', c, rule(...c)) }
console.log(C.length, 'cases, problems', bad); process.exit(bad ? 1 : 0);
