"""Step 4: ANN recall against marked paragraphs found, for exact search and for IVF (4,096 cells) with 1, 8 and 32 opened; the misses by true rank; and candidates for the worked question.
Needs prepare.py and flat_ivf.py. Writes out/quality.json.   usage: python -B quality.py [show]"""
import json, os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); NQ = 1000
q = json.load(open(f'{L5}/queries.json')); s = pd.read_parquet(f'{L5}/sample.parquet', columns=['_id', 'title']); row = {d: i for i, d in enumerate(s['_id'])}; T = np.load(f'{L5}/truth_1000000.npy')[:NQ, :10]
gold = [[row[d] for d in q['rel'][a]] for a in q['queries'][:NQ]]; runs = {'exact': T, **{str(z): np.load(f'{L5}/ivf4096_np{z}.npy') for z in (1, 8, 32)}}
out = {'questions': NQ, 'marked per question': sorted({len(g) for g in gold}), 'runs': {}}; share = {}; rng = np.random.default_rng(0); idx = rng.integers(0, NQ, (10000, NQ))
for k, R in runs.items():
    share[k] = np.array([np.mean([g in r for g in gs]) for gs, r in zip(gold, R)]); an = np.array([len(set(a) & set(b)) / 10 for a, b in zip(R, T)]); d = share['exact'] - share[k]; b = d[idx].mean(1)
    out['runs'][k] = dict(ann=round(float(an.mean()), 4), marked=round(float(share[k].mean()), 4), loss=round(float(d.mean()) * 100, 2), loss95=[round(float(v) * 100, 2) for v in np.percentile(b, [2.5, 97.5])],
                          found_by_rank=[round(float(np.mean([T[i, j] in R[i] for i in range(NQ)])), 3) for j in range(10)], questions_half_or_less=round(float((an <= .5).mean()), 4))
rk = [list(T[i]).index(g) + 1 for i in range(NQ) for g in gold[i] if g in T[i]]; out['rank of the marked ones that exact search finds'] = {str(j): rk.count(j) for j in range(1, 11)}
json.dump(out, open(f'{HERE}/out/quality.json', 'w'), indent=1); print(json.dumps(out, indent=0))
if 'show' in sys.argv:
    t = s['title'].to_numpy()
    for i in range(NQ):
        a, R = T[i], runs['8'][i]; h = len(set(a) & set(R)); g = [x for x in gold[i] if x in a]
        if h in (7, 8) and len(q['text'][i]) < 95 and len(g) == 2: print('\n', i, h, q['text'][i], '\n  ', [('*' if x in gold[i] else '') + ('' if x in R else '-') + t[x] for x in a], '\n  new', [t[x] for x in R if x not in a])
