// The live box's model against the recorded runs (out/live.json), the puzzle (out/puzzle.json) and a second-by-second simulation:  node lesson4/check_model.mjs
import { readFileSync } from 'fs'; import { createRequire } from 'module';
const M = createRequire(import.meta.url)('../parts/45_js_dn_model.js'), J = n => JSON.parse(readFileSync(new URL('./out/' + n + '.json', import.meta.url))); let bad = 0, n = 0;
const same = (what, a, b) => { n++; if (JSON.stringify(a) !== JSON.stringify(b)) { bad++; console.log('DIFFERENT', what, JSON.stringify(a), JSON.stringify(b)) } };
for (const s of J('live')) same(s.name, M.memory(s).answers.map(a => [a.t, a.isNew ? 'new' : 'old', a.left]), s.answers);
{ const p = J('puzzle').asks, m = M.memory({ ttl: 60, move: 25, asks: [0, 20, 45, 65] }).answers; same('puzzle, addresses', m.map(a => a.isNew), p.map(a => a.address.endsWith('.77'))); if (p.some((a, i) => Math.abs(a.left - m[i].left) > 1)) { bad++; console.log('puzzle: seconds left differ by more than 1') } }
let seed = 1; const rnd = k => (seed = seed * 48271 % 2147483647) % k;
for (let i = 0; i < 2000; i++) { const o = { ttl: 5 + rnd(116), move: rnd(121), asks: [...new Set([...Array(1 + rnd(9))].map(() => rnd(150)))].sort((a, b) => a - b) }, want = []; let left = 0, val = false;   // left counts down once a second
  for (let t = 0; t <= 150; t++) { if (o.asks.includes(t)) { if (!left) { left = o.ttl; val = t >= o.move } want.push([t, val, left]) } if (left) left-- } same('random ' + JSON.stringify(o), M.memory(o).answers.map(a => [a.t, a.isNew, a.left]), want) }
console.log(n + ' cases, ' + bad + ' different'); process.exit(bad ? 1 : 0);
