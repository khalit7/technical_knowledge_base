#!/usr/bin/env python3
"""Write parts/40_js_l8_0data.js (window.L8) from l8_numbers.json, rlhf_walk.json and grpo_walk.json, rounded to what the figures draw. Run from src/ after l8_numbers.py, rlhf_walk.py and grpo_walk.py."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / 'l8_numbers.json').read_text())
R = lambda v, n=5: [round(x, n) for x in v] if isinstance(v, list) else round(v, n)
W = json.loads((HERE / 'rlhf_walk.json').read_text())   # rlhf_walk.py: one RLHF iteration
GW = json.loads((HERE / 'grpo_walk.json').read_text())   # grpo_walk.py: one GRPO iteration
t, le, k = d['train'], d['lenient'], d['kl_route']
out = {
    'toy_success': R(d['toy_success'], 5),
    'group': {key: d['group'][key] for key in ('routes', 'rewards', 'cells', 'lengths')},
    'adv': R(d['group']['adv']), 'mean': d['group']['mean'], 'std': R(d['group']['std']), 'rloo': R(d['group']['rloo']),
    'first_before': [0.1, 0.3, 0.1, 0.3, 0.2], 'first_after': R(d['first_token_after']), 'first_grad': R(d['first_token_grad_mean']),
    'train': {'runs': t['runs'], 'steps': t['steps'], 'K': t['K'], 'succ': R(t['succ_mean']), 'se': R(t['succ_se']),
              'uniform_blocks20': R(t['uniform_blocks20'], 3)},
    'lenient': {'true': R(le['true_mean']), 'true_se': R(le['true_se']), 'checker': R(le['lenient_mean']), 'checker_se': R(le['lenient_se'])},
    'kl': {'beta': k['beta'], 'tokens': k['tokens'], 'cells': k['cells'], 'reward': k['reward'],
           'p': R([r['p'] for r in k['rows']], 3), 'p_ref': [r['p_ref'] for r in k['rows']],
           'logratio': R([r['logratio'] for r in k['rows']], 3), 'penalty': R([r['penalty'] for r in k['rows']], 3),
           'returns': R(k['returns'], 3), 'values': R(k['values'], 3), 'adv': R(k['advantages'], 3), 'sum_logratio': R(k['sum_logratio'], 3), 'sum_penalty': R(k['sum_penalty'], 3)},
    'walk': {**{q: W[q] for q in ('tok', 'cell', 'n1', 'logp', 'ref', 'val', 'score', 'rew', 'adv', 'target', 'ratio', 'flat')}, 'success': R(W['success'], 4)},
    'gwalk': {q: GW[q] for q in ('routes', 'logp', 'ref', 'score', 'mean', 'std', 'adv', 'ratio', 'kl', 'flat', 'J')},
}
s = '// ---- Lesson 8 data, written by src/make_l8_data.py from src/l8_numbers.json (src/l8_numbers.py); do not edit by hand ----\n'
s += 'window.L8=' + json.dumps(out, separators=(',', ':')) + ';\n'
(HERE / 'parts' / '40_js_l8_0data.js').write_text(s)
print('wrote parts/40_js_l8_0data.js', len(s), 'bytes')
