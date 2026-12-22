// Runs the page's maths (parts/22_js_core.js) in Node and compares it with recompute.py (inputs/numbers.json).
// (The two-moons sampler checks moved with the networks to Diffusion from zero, src/runs/check_moons.mjs, 2026-10-26.)
// Usage: node src/check_js.mjs   (from anywhere)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const H = path.dirname(fileURLToPath(import.meta.url));
globalThis.window = globalThis; globalThis.atob = s => Buffer.from(s, 'base64').toString('latin1');
eval(fs.readFileSync(path.join(H, 'parts/22_js_core.js'), 'utf8'));
const N = JSON.parse(fs.readFileSync(path.join(H, 'inputs/numbers.json')));
let ok = 0, bad = 0;
const cmp = (name, js, py, tol) => { const d = Math.abs(js - py); if (d <= (tol || 1e-4)) ok++; else { bad++; console.log('MISMATCH', name, js, py) } };
// schedules
for (const t of ['1', '100', '200', '500', '1000']) cmp('lin abar ' + t, VI.abar('linear', +t), N.sched.lin[t], 1e-6);
for (const t of ['1', '200', '500', '999']) cmp('cos abar ' + t, VI.abar('cosine', +t), N.sched.cos[t], 1e-6);
cmp('root abar200', VI.abar('linear', 200), N.root.abar200);
console.log('check_js: ok', ok, 'mismatches', bad); process.exit(bad ? 1 : 0);
