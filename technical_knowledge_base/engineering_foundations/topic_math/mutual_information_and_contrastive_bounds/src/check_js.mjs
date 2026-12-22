// Check the Advanced tab's JavaScript maths (parts/22_js_core.js) against src/recompute.py (inputs/numbers.json).
// usage: node src/check_js.mjs   (run python3 src/recompute.py first)
import fs from 'node:fs'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), ctx = { window: {}, Math, Float64Array, Map, Infinity };
vm.createContext(ctx); vm.runInContext(fs.readFileSync(path.join(here, 'parts', '22_js_core.js'), 'utf8'), ctx);
const IT = ctx.window.IT, N = JSON.parse(fs.readFileSync(path.join(here, 'inputs', 'numbers.json'), 'utf8')); let ok = 0, bad = 0;
const near = (name, js, py, tol) => { const a = [].concat(js), b = [].concat(py), good = a.length === b.length && a.every((v, i) => Math.abs(v - b[i]) <= (tol ?? 6e-4)); if (good) ok++; else { bad++; console.log('MISMATCH', name, JSON.stringify(js), JSON.stringify(py)) } };
const r = (v, d) => Math.round(v * 10 ** d) / 10 ** d, p = IT.softmax([2, 1, 0]);
near('nce3_loss', -Math.log(p[0]), N.nce3_loss); near('nce3_bound', Math.log(3) + Math.log(p[0]), N.nce3_bound);
near('mi_HXY', IT.H([0.4, 0.1, 0.1, 0.4], 2), N.mi_HXY); near('mi_kl_form', IT.KL([0.4, 0.1, 0.1, 0.4], [0.25, 0.25, 0.25, 0.25], 2), N.mi_kl_form); near('mi_xsq', IT.H([2 / 3, 1 / 3], 2), N.mi_xsq);
near('dpi_IXY', 1 - IT.H([0.9, 0.1], 2), N.dpi_IXY); near('dpi_IXZ', 1 - IT.H([0.18, 0.82], 2), N.dpi_IXZ);
// RNG and Monte Carlo: identical generator, so identical draws
near('rng_check', [r(IT.mulberry32(7)(), 10), r(IT.gauss(IT.mulberry32(7)), 10)], N.rng_check, 1e-10);
N.nce_rho.forEach((rho, i) => near('nce_est_rho' + rho, N.nce_N.map(n => r(IT.infonce(rho, n, 2048, 7), 4)), N.nce_est[i], 2e-4));
near('mib_est', N.mib_N.map(n => r(IT.miSim(10, n, 200, 13), 4)), N.mib_est, 2e-4);
console.log('check_js: ok', ok, 'mismatch', bad); process.exit(bad ? 1 : 0);
