// The Launch calculator's rules against (1) the launches in which the kernel counted the thread blocks on its SM (out/fits.txt) and (2) NVIDIA's cuda_occupancy.h for four cards (out/rules.txt). usage: node lesson9/check_calc.mjs
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = fs.readFileSync(here + '/../parts/52_js_calc.js', 'utf8'), w = {}; vm.runInNewContext(src.slice(0, src.indexOf('})();') + 5), { window: w, Math });
const { CARDS, fit } = w.RBCALC; let bad = 0, n1 = 0, n2 = 0;
for (const l of fs.readFileSync(here + '/out/fits.txt', 'utf8').split('\n')) { const m = l.match(/^(\d+) registers, (\d+) threads, (\d+) bytes \| NVIDIA's function (-?\d+) \| seen at once: \d+ to (\d+)/); if (!m) continue; n1++; const f = fit(CARDS[0], +m[1], +m[3], +m[2]).n; if (f !== +m[5]) { bad++; console.log('launch', l, 'calculator', f) } }
for (const l of fs.readFileSync(here + '/out/rules.txt', 'utf8').trim().split('\n')) { const [cc, r, s, t, n] = l.split(' ').map(Number); n2++; const f = fit(CARDS.find(c => c.cc === cc), r, s, t).n; if (f !== n) { if (bad++ < 10) console.log('header', l, 'calculator', f) } }
console.log(`launches ${n1}, cases of the header ${n2}, different ${bad}`); process.exit(bad || !n1 || !n2 ? 1 : 0);
