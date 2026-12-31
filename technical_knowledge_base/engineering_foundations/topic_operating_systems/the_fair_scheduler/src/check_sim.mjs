// The page's simulator (parts/30_js_fair_core.js) against two Python references: simref.py (CFS 5.10, EEVDF 6.12) and lesson6/rules68.py (EEVDF 6.8, this PC's slice).
// usage, in src/: python3 simref.py simref_out.json && python3 lesson6/ref68.py > ref68_out.json && node check_sim.mjs
import fs from 'fs'; import vm from 'vm';
const ctx = { window: {} }; vm.createContext(ctx); vm.runInContext(fs.readFileSync('parts/30_js_fair_core.js', 'utf8'), ctx);
const F = ctx.window.FAIR, ref = JSON.parse(fs.readFileSync('simref_out.json', 'utf8')), r8 = JSON.parse(fs.readFileSync('ref68_out.json', 'utf8')); let bad = 0, n = 0;
const J = JSON.stringify, say = (k, ok, x) => { n++; if (!ok) bad++; console.log(ok ? 'same' : 'MISMATCH', k, ok ? '' : x) };
for (const key of Object.keys(ref)) { const [name, pol] = key.split('/'), sc = F.SCEN[name], r = F.simulate(pol, sc.tasks, sc.horizon), q = ref[key];
  say(key, J(r.segs) === J(q.segs) && J(r.cpu) === J(q.cpu) && J(r.waits) === J(q.waits) && r.switches === q.switches, J(r.segs).slice(0, 300)) }
for (const q of r8) { const r = F.simulate('v68', q.tasks, q.horizon, 4), a = r.segs.map(s => [s[0], s[2]]); say('6.8 ' + q.name, J(a) === J(q.picks), J(a).slice(0, 400) + '\n' + J(q.picks).slice(0, 400)) }
console.log(`check_sim: ${n - bad}/${n} scenarios identical`); process.exit(bad ? 1 : 0);
