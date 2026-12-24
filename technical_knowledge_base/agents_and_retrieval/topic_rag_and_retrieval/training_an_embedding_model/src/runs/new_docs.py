"""Run A of PLAN_2.md: NFCorpus with a random half of the documents hidden from training. python new_docs.py [MINUTES=20]; one file per seed in ~/kb_data/rag/l4/new_docs/."""
import json, os, random, sys, time, numpy as np, torch
sys.dont_write_bytecode = True
from arms import W, H, BIG, nf, nids, FOOD, start
from loop import fit
torch.set_num_threads(4); OUT = f'{BIG}/new_docs'; os.makedirs(OUT, exist_ok=True); f = json.load(open(f'{H}/choose_food.json'))['chosen']; t0 = time.time()
def vectors(m): return W.encode(m, nf.texts.values(), batch=256), W.encode(m, [nf.claims[q] for q in nf.test])
def score(XQ, hidden):
    X, Q = XQ; o = {}; other = set(nids) - hidden
    for name, S in (('new', hidden), ('trained', other)):
        ix = [i for i, d in enumerate(nids) if d in S]; own = W.search(Q, X[ix], [nids[i] for i in ix], 100)
        for tag, r in ((name, own), (name + ', whole library', W.search(Q, X, nids, 100))):
            o[tag] = {q: W.one([d for d, _ in l], {d: g for d, g in nf.rel[q].items() if d in S})['ndcg@10'] for q, l in zip(nf.test, r) if S & set(nf.rel[q])}
    return o
if __name__ == '__main__':
    B = None
    for seed in range(5):
        out = f'{OUT}/{seed}.json'
        if os.path.exists(out): continue
        if time.time() - t0 > 60 * float(os.environ.get('MINUTES', 20)): print('time is up'); break
        if B is None: B = vectors(start())
        hidden = set(random.Random(900 + seed).sample(nids, len(nids) // 2)); mk = {q: [d for d in v if d not in hidden] for q, v in FOOD.items()}; mk = {q: v for q, v in mk.items() if v}
        m = start(); old = {n: p.detach().clone() for n, p in m.named_parameters()}; log = fit(m, nf.claims, nf.texts, mk, f['updates'], lr=f['lr'], seed=seed, batch=32)
        o = {'questions': len(mk), 'pairs': sum(map(len, mk.values())), 'hidden': len(hidden), 'before': score(B, hidden), 'after': score(vectors(m), hidden)}
        with torch.no_grad(): [p.copy_((p + old[n]) / 2) for n, p in m.named_parameters()]
        o['averaged'] = score(vectors(m), hidden); json.dump(o, open(out, 'w')); del m; torch.cuda.empty_cache(); print('seed', seed, 'done', round(time.time() - t0), 's', flush=True)
