"""Recount the article's runs from the released records (epoch-research/LeanOpenProblems-results; no licence, so
read in scratch and only derived numbers are kept) into inputs/recount.json, and compare them with inputs/charts.json.

usage (from this src/ folder):
  GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/epoch-research/LeanOpenProblems-results <scratch>/lopr
  python3 -I recount.py <scratch>/lopr
Each run directory holds one folder per attempted problem with info.json (token usage and total_cost) and
scores.json (accepted when .proof_scorer.value == "C"). GPT-6.2 Astra was metered at GPT-6 Astra's prices before
release; it is repriced here per token type at its release prices ($8 input, $0.40 cached, $10 cache write, $40
output per million), as the article does. Nothing from the repository is run.
"""
import glob, json, os, sys

R = sys.argv[1]
REL = dict(input_tokens=8, output_tokens=40, input_tokens_cache_write=10, input_tokens_cache_read=0.4)
SETS = {'g6_attempts': 'bloom68-gpt6astra-attempts', 'g6_long': 'bloom68-gpt6astra-long-trajectory', 'g6_swarm32': 'bloom68-gpt6astra-swarm32',
        'g62_attempts': 'bloom68-gpt62astra-attempts', 'g62_long': 'bloom68-gpt62astra-long-trajectory', 'g62_swarm32': 'bloom68-gpt62astra-swarm32',
        'g62_swarm16': 'bloom68-gpt62astra-swarm16', 'g62_swarm4': 'bloom68-gpt62astra-swarm4', 'g62_tree': 'bloom68-gpt62astra-tree-swarm32',
        'g62_leader': 'bloom68-gpt62astra-leader-swarm32', 'g62_release_attempt': 'bloom68-gpt62astra-release-attempt'}
out, tot_rel, tot_met = {}, 0.0, 0.0
for key, S in SETS.items():
    rows = []
    for f in sorted(glob.glob(os.path.join(R, 'runs', S, '*', '*', 'info.json'))):
        d = json.load(open(f, encoding='utf-8')); sc = json.load(open(os.path.join(os.path.dirname(f), 'scores.json'), encoding='utf-8'))
        mu = d['model_usage'].values(); met = sum(v['total_cost'] for v in mu)
        rel = sum(sum(v.get(t, 0) * p for t, p in REL.items()) / 1e6 for v in mu) if key.startswith('g62') else met
        rows.append(dict(prob=d['id'].split('.')[0] + ('.i' if d['id'].endswith('parts.i') else '.ii' if d['id'].endswith('parts.ii') else ''),
                         acc=sc.get('proof_scorer', {}).get('value') == 'C', met=met, rel=rel, out=sum(v['output_tokens'] for v in mu), tot=sum(v['total_tokens'] for v in mu)))
    solved = sorted({r['prob'] for r in rows if r['acc']})
    o = dict(samples=len(rows), accepted=sum(r['acc'] for r in rows), solved=len(solved), problems=solved,
             spend_release=round(sum(r['rel'] for r in rows)), spend_metered=round(sum(r['met'] for r in rows)))
    if len(rows) <= 68:
        o['solve_costs'] = sorted(round(r['rel'], 2) for r in rows if r['acc'])
        o['median_output_tokens'] = sorted(r['out'] for r in rows)[len(rows) // 2]
        o['median_total_tokens'] = sorted(r['tot'] for r in rows)[len(rows) // 2]
    out[key] = o; tot_rel += o['spend_release']; tot_met += o['spend_metered']
out['total_spend_release'] = round(tot_rel); out['total_spend_metered'] = round(tot_met)
json.dump(out, open('inputs/recount.json', 'w', encoding='utf-8'), indent=0)
# compare the step curves of Fig. 1 with the recount
C = json.load(open('inputs/charts.json', encoding='utf-8'))
for p, pre in zip(C['fig1'], ('g62', 'g6')):
    for s in p['series']:
        if s['method'] == 'attempt': continue
        k = pre + ('_long' if s['method'] == 'long_trajectory' else '_swarm32')
        chart = s['x'][2:-1]; mine = out[k]['solve_costs']
        diff = [(a, b) for a, b in zip(chart, mine) if abs(a - b) > 0.01]
        print(k, 'steps', len(chart), 'recount', len(mine), 'differ:', diff or 'none')
print('total spend: release', out['total_spend_release'], 'metered', out['total_spend_metered'])
