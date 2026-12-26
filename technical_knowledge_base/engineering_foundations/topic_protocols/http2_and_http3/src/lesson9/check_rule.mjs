// The live box's rule (45_js_h9_rule.js) against the recorded runs of 8, 12 and 20 questions: the sorted times, one by one.  node lesson9/check_rule.mjs
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), m = { exports: {} }; new Function('module', fs.readFileSync(path.join(here, '../parts/45_js_h9_rule.js'), 'utf8'))(m);
const J = n => JSON.parse(fs.readFileSync(path.join(here, 'out', n + '.json'))), S = J('sizes'), P = J('puzzle'), num = a => a.sort((x, y) => x - y), med = a => num(a)[a.length >> 1];
const C = [];
for (const [k, R] of Object.entries(S)) { const [way, n, lose] = k.split('|'); if (n >= 8 && n <= 20) C.push([way === 'h1' ? 'six' : way, +n, lose, R.map(r => num(r[1]))]) }
for (const [k, R] of Object.entries(P)) { const [way, lose] = k.split(', '); C.push([{ 'h1 six': 'six', 'h1 twenty': 'each' }[way] || way, 20, { none: 'none', 1: 'first', 10: 'middle' }[lose], R.map(r => num(r.done))]) }
let bad = 0, worst = 0;
for (const [way, n, lose, R] of C) { const x = num(m.exports.rule(way, n, lose).map(a => a.to)), d = Math.max(...x.map((v, i) => Math.abs(med(R.map(r => r[i])) - v))); worst = Math.max(worst, d); if (d > 20) { bad++; console.log('differs', way, n, lose, d, x.join(' '), R[0].join(' ')) } }
console.log(C.length, 'kinds of runs, largest difference', worst, 'ms, problems', bad); process.exit(bad ? 1 : 0);
