"""Section 4 of PLAN.md: are both needed paragraphs among six? CPU. Writes out/hotpot.json"""
from common import *
from ask import hotpot
import torch; torch.set_num_threads(4)
Q = hotpot()[:-50]; A = answers('split'); _, T = W.hotpot(); ids = list(T); texts = {t: t + '. ' + x for t, x in T.items()}; bm = W.BM25(texts); M = W.encoder('minilm'); p = BIG + '/hotpot_minilm.npy'
if not os.path.exists(p): np.save(p, W.encode(M, list(texts.values())))
X = np.load(p); assert len(X) == len(ids) and all(g in T for q in Q for g in q['gold'])
parts = [[l.strip() for l in A['split|' + q['id']].split('\n') if len(l.strip()) > 8][:2] for q in Q]; flat = [q['question'] for q in Q] + [x for ps in parts for x in ps]
v = [[d for d, _ in l] for l in W.search(W.encode(M, flat), X, ids, 1000)]; L = [[d for d, _ in W.rrf([[d for d, _ in bm.search(t, 1000)], y], depth=100)] for t, y in zip(flat, v)]; main = L[:len(Q)]; it = iter(L[len(Q):]); sub = [[next(it) for _ in ps] for ps in parts]
def turns(ls, n=6):
    """one from each list in turn, a paragraph already taken is skipped"""
    out, at = [], [0] * len(ls)
    while len(out) < n:
        for j, l in enumerate(ls):
            while at[j] < len(l) and l[at[j]] in out: at[j] += 1
            if at[j] < len(l) and len(out) < n: out.append(l[at[j]])
    return out
G = {'question': [l[:6] for l in main], 'split, turns': [turns(x or [m]) for x, m in zip(sub, main)], 'split, RRF': [[d for d, _ in W.rrf(x or [m])][:6] for x, m in zip(sub, main)], 'question and split, turns': [turns([m] + x) for x, m in zip(sub, main)]}
out = {'questions': len(Q), 'kinds': {t: sum(q['type'] == t for q in Q) for t in ('comparison', 'bridge')}, 'parts': {str(k): sum(len(x) == k for x in parts) for k in (0, 1, 2)}, 'both': {}, 'diff per 100': {}}; ok = {k: np.array([set(q['gold']) <= set(l) for q, l in zip(Q, ls)], float) for k, ls in G.items()}; ty = np.array([q['type'] for q in Q])
for k in G: out['both'][k] = {'all': int(ok[k].sum()), **{t: int(ok[k][ty == t].sum()) for t in ('comparison', 'bridge')}}
for a, b in (('question', 'split, turns'), ('question', 'split, RRF'), ('split, RRF', 'split, turns'), ('question', 'question and split, turns')): d = ok[b] - ok[a]; out['diff per 100'][f'{a} -> {b}'] = {t: [round(100 * x, 1) for x in rng(d[ty == t] if t != 'all' else d)] + [int((d[ty == t] if t != 'all' else d).__gt__(0).sum()), int((d[ty == t] if t != 'all' else d).__lt__(0).sum())] for t in ('all', 'comparison', 'bridge')}
json.dump([dict(q, parts=p_, question_top=m[:6], turns=G['split, turns'][i], sub=[x[:3] for x in sub[i]], place=[m.index(g) + 1 if g in m else 9999 for g in q['gold']]) for i, (q, p_, m) in enumerate(zip(Q, parts, main))], open(BIG + '/hotpot_rows.json', 'w'), ensure_ascii=False, indent=0); write('hotpot', out); print(json.dumps(out, indent=0))
