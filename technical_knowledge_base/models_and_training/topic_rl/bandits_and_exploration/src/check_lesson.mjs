// The lesson's prose against the engine: every number the Reading tab quotes from a run is formatted here from src/lesson_numbers.json
// (written by lesson_numbers.mjs from the course world) and must appear in the built Reading tab's text. Run lesson_numbers.mjs --check first.
// usage: node src/check_lesson.mjs   (from the page folder or anywhere)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const L = JSON.parse(fs.readFileSync(path.join(here, 'lesson_numbers.json'), 'utf8'));
const html = fs.readFileSync(path.join(here, '../index.html'), 'utf8');
const read = html.slice(html.indexOf('id="t-read"'), html.indexOf('id="t-adv"'))
  .replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ');
const f = (v, d = 2) => { const s = Math.abs(v).toFixed(d); return (v < 0 && +s !== 0 ? '−' : '') + s };
const c = v => Math.round(v).toLocaleString('en-GB');
const g = L.greedy18, e = L.eps7, u = L.ucb18, RG = L.regret_greedy, RE = L.regret_eps, RU = L.regret_ucb, O = L.optimistic;
const want = [
  // section 1 and 2: door 1's first five payouts in run 18, their average, the incremental steps, constant alpha
  ...g.door1_first5.map(v => f(v)), f(g.door1_running_mean[4]), f(g.door1_first5.reduce((a, b) => a + b, 0)),
  ...g.incremental.map(s => f(s.new)), ...g.alpha01.map(s => f(s.new)), f(g.door1_sixth), f(g.check_sixth),
  // section 3: greedy, run 18
  f(g.rewards_first_6[0]), f(g.at20.Q[0]), String(g.at20.N[0]), f(g.Q_after_1000[0]), String(g.N_after_1000[0]), String(g.regret_1000),
  // section 4: epsilon-greedy, run 7
  f(e.door2_payout_then), String(e.first_door2_step), ...e.snapshots.flatMap(s => s.Q.map(q => f(q))).filter(x => x !== '0.00'), String(e.regret_1000),
  // section 5: regret
  f(RG.T1000, 1).replace(/\.\d$/, ''), c(RG.T10000), f(RE.T1000, 1), c(RE.T10000),
  // section 6: optimistic starts and UCB on run 18
  f(O['q0_5_alpha_0.1'].regret_1000, 1), f(O['q0_5_alpha_0.1'].regret_10000, 1), c(O.q0_5_mean.regret_1000),
  f(u.step4.bonus[0], 3), ...u.step4.score.map(v => f(v, 3)), f(u.step4.paid), ...u.step7.bonus.map(v => f(v)), ...u.step7.score.map(v => f(v)), f(u.step7.paid),
  ...u.step100.score.map(v => f(v)), ...u.step100.bonus.map(v => f(v)), ...u.step1000.score.map(v => f(v, 4)), ...u.step1000.bonus.map(v => f(v)),
  ...u.step5.score.map(v => f(v, 3)), f(u.step5.bonus[0], 3), f(u.step5.bonus[1], 3), f(u.step5.paid), ...u.step6.score.map(v => f(v)), f(u.step6.paid),
  String(L.eps18.N_after_1000[1]), String(L.eps18.regret_1000),
  f(RU.T1000, 1), f(RU.T2000, 1), f(RU.T10000, 1), f(RE.T2000, 1),
];
let bad = 0; for (const w of want) if (!read.includes(w)) { bad++; console.log('NOT ON THE READING TAB: ' + w) }
// the regret worked examples add up
const gaps = [0.6, 0, 0.3], reg = N => N.reduce((a, n, i) => a + n * gaps[i], 0);
for (const [n, N, r] of [['greedy 18', g.N_after_1000, g.regret_1000], ['eps 7', [51, 860, 89], e.regret_1000]]) if (Math.abs(reg(N) - r) > 1e-9) { bad++; console.log('regret of ' + n + ' does not add up') }
console.log(`check_lesson: ${want.length} numbers, problems ${bad}`); process.exit(bad ? 1 : 0);
