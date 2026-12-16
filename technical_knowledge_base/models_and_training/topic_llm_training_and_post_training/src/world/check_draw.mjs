// check_draw.mjs: world_draw.js against the Python reference (run: node check_draw.mjs; check_world.py runs it too).
// 1. The word rule: LTWD.wordsUsed must give the same verdicts as common.words_used on every gold Instruct story
//    (instruct.jsonl, compared with splits.json's gold rates) and on every evaluation sample (samples_<ckpt>.jsonl,
//    compared per prompt with runs/eval_<ckpt>.json).
// 2. The ladder's parameter counts in world_draw.js equal numbers.json.
// 3. Every figure draws at 390 and 1400 px without throwing, and no SVG is wider than its width.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const data = process.env.LLMT_DATA || path.join(os.homedir(), 'kb_data/llm_training');
eval(fs.readFileSync(path.join(here, 'world_draw.js'), 'utf8'));
const D = globalThis.LTWD; let bad = 0, n = 0;
const fail = (m) => { bad++; console.log('MISMATCH', m); };
const jl = (p) => fs.readFileSync(p, 'utf8').split('\n').filter(Boolean).map(JSON.parse);
// 1a. gold stories
const sp = JSON.parse(fs.readFileSync(path.join(here, 'runs/splits.json'), 'utf8'));
const ins = path.join(data, 'data/instruct.jsonl');
if (fs.existsSync(ins)) {
  let u = 0, a = 0; const ex = jl(ins);
  for (const e of ex) { const v = D.wordsUsed(e.words, e.story); u += v.filter(Boolean).length / 3; a += v.every(Boolean) ? 1 : 0; }
  n += 2;
  if (Math.abs(Math.round(u / ex.length * 1e4) / 1e4 - sp.gold_word_use) > 1e-9) fail('gold word use ' + u / ex.length + ' vs ' + sp.gold_word_use);
  if (Math.abs(Math.round(a / ex.length * 1e4) / 1e4 - sp.gold_all_three) > 1e-9) fail('gold all three ' + a / ex.length + ' vs ' + sp.gold_all_three);
} else console.log('skip: no', ins);
// 1b. evaluation samples
for (const f of fs.readdirSync(path.join(here, 'runs')).filter(f => f.startsWith('eval_'))) {
  const ck = f.slice(5, -5), ev = JSON.parse(fs.readFileSync(path.join(here, 'runs', f), 'utf8')), sf = path.join(data, 'data/samples_' + ck + '.jsonl');
  if (!fs.existsSync(sf)) { console.log('skip: no', sf); continue; }
  const per = new Array(ev.n_prompts).fill(0), per3 = new Array(ev.n_prompts).fill(0);
  for (const s of jl(sf)) { const v = D.wordsUsed(s.words, s.text); per[s.prompt] += v.filter(Boolean).length; per3[s.prompt] += v.every(Boolean) ? 1 : 0; }
  for (let i = 0; i < per.length; i++) { n += 2; if (per[i] !== ev.per_prompt_words_used[i]) fail(ck + ' prompt ' + i + ' words'); if (per3[i] !== ev.per_prompt_all_three[i]) fail(ck + ' prompt ' + i + ' all three'); }
}
// 2. ladder
const nums = JSON.parse(fs.readFileSync(path.join(here, 'numbers.json'), 'utf8'));
for (const s of D.LADDER) { n++; if (nums.ladder[s.name].params !== s.params) fail('ladder ' + s.name + ' ' + s.params + ' vs ' + nums.ladder[s.name].params); }
// 3. figures draw and fit
const F = JSON.parse(fs.readFileSync(path.join(here, 'figdata.js'), 'utf8').replace(/^window\.LTW_FIG=/, '').replace(/;\s*$/, ''));
for (const w of [390, 1400]) {
  const svgs = [D.pipeline({ width: w, hl: 'sft' }), D.ladder({ width: w, hl: 'robin' }),
    D.lossCurves({ width: w, runs: [{ name: 'train', points: F.curves['robin-base'].train }], logX: true, logY: true })];
  for (const s of svgs) { n++; const m = s.match(/width="([\d.]+)"/); if (!m || +m[1] > w + 0.5) fail('figure wider than ' + w + ': ' + (m && m[1])); }
  n++; if (!D.tokenStrip({ tokens: F.tokens.prompt }).includes('ltwd-tok')) fail('token strip');
  n++; if (!D.sampleCard({ words: ['dog', 'ball', 'happy'], text: 'The dog was happy with his ball.' }).includes('✓ happy')) fail('sample card');
}
console.log((bad ? 'FAIL' : 'OK') + ': ' + n + ' checks, ' + bad + ' mismatches');
process.exit(bad ? 1 : 0);
