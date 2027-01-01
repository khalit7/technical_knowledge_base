"""Cuts the few rows this lesson uses out of two downloaded files. usage: python -I extract.py <v3.json of ARC Prize> <saved page of the Terminal-Bench 4.1 board>
Sources: https://arcprize.org/media/data/leaderboard/v3.json (generated 2026-12-21) and https://www.tbench.ai/leaderboard/terminal-bench/4.1, both read 2027-01-01."""
import json, os, re, sys
OUT = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'inputs')
want = ('GPT-6 Astra', 'GPT-6.3 Astra', 'Claude Opus 5.6')
E = [e for e in json.load(open(sys.argv[1]))['evaluations'] if re.split(r' - | \(', e['modelDisplayName'])[0] in want]
json.dump([dict(name=e['modelDisplayName'], score=round(100 * e['score'], 2), cost=round(e['cost'])) for e in E], open(f'{OUT}/arc_agi_3.json', 'w'), indent=1)
t = open(sys.argv[2]).read().replace('\\"', '"').replace('\\\\', '\\'); rows = {}
for m in re.finditer(r'\{"id":"[0-9a-f-]{36}","leaderboard_id":"[0-9a-f-]+","rank":\d+', t):
    o = json.JSONDecoder().raw_decode(t[m.start():])[0]; a, b = o['metadata'], o['metrics']
    k = (a['model_display']['label'], a.get('reasoning_effort'), a['agent_display']['label'])
    if k[0] in ('GPT-6 Astra', 'GPT-6.3 Astra', 'Opus 5.6'):
        rows[k] = dict(model=k[0], effort=k[1], program=k[2], passed=b['successes'], tries=b['n_trials'], pct=b['accuracy'], pm_repeats=b['accuracy_ci95_half_width'], any5=b['pass_at_5'], cost=round(b['total_cost_usd']), out_tokens=b['output_tokens'], date=a.get('date'))
json.dump(list(rows.values()), open(f'{OUT}/tbench_4_1.json', 'w'), indent=1); print(len(E), len(rows))
