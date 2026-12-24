"""The arms of PLAN.md. GPU, under a lock; about 20 s a run. Finished runs are kept in ~/kb_data/rag/l4/scores/<arm>_<seed>.json and not repeated.
  python arms.py <arm> ... | all        [MINUTES=18: stop starting new runs after so long]"""
import glob, json, os, random, sys, time, numpy as np, torch
from data import W, H, BIG, split
from loop import fit
from prep import UN, load
torch.set_num_threads(4); s, clean, train, held, why = split(); nf = W.nfcorpus(); ids, nids = list(s.texts), list(nf.texts); hs = set(held); every = [q for q in s.train if q not in hs]
C = json.load(open(f'{H}/choose.json'))['chosen']; LR, N = C['lr'], C['updates']; SEEDS = range(5); KEEP = ('ndcg@10', 'mrr@10', 'hit@3', 'hit@10', 'recall@10', 'recall@100')
def start(name='minilm'):
    if name != 'unpaired': return W.encoder(name, 'cuda')
    from sentence_transformers import SentenceTransformer, models as M
    t = M.Transformer(W.snapshot(*UN), max_seq_length=256); return SentenceTransformer(modules=[t, M.Pooling(t.get_word_embedding_dimension() if hasattr(t, 'get_word_embedding_dimension') else t.get_embedding_dimension(), 'mean'), M.Normalize()], device='cuda')
def score(m, base='minilm', dims=None):
    pre = (lambda x: W.prefix('bge', x)) if base == 'bge' else (lambda x: ''); out = {}
    for name, st, qs, di in (('scifact', s, s.test + held, ids), ('nfcorpus', nf, nf.test, nids)):
        X, Q = W.encode(m, st.texts.values(), batch=256), W.encode(m, [st.claims[q] for q in qs], pre(name))
        for d in dims or [None]:
            x, y = (X, Q) if d is None else (v[:, :d] / np.linalg.norm(v[:, :d], axis=1, keepdims=True) for v in (X, Q)); r = W.search(y, x, di, 100)
            rows = {q: {k: v for k, v in W.one([a for a, _ in l], st.rel[q]).items() if k in KEEP} for q, l in zip(qs, r)}
            for g, c in ((('test', s.test), ('held', held)) if name == 'scifact' else (('nfcorpus', nf.test),)): out[g + (f'@{d}' if d else '')] = {q: rows[q] for q in c}
            if name == 'scifact' and d is None: out['first ten'] = {q: [[a, round(b, 4)] for a, b in l[:10]] for q, l in zip(qs, r)}
    return out
MK = {q: list(s.rel[q]) for q in every}; tr = {q: MK[q] for q in train}; claims, texts = s.claims, s.texts
NW = {q: set(W.words(nf.claims[q])) for q in nf.train + nf.test}
FOOD = {q: list(nf.rel[q]) for q in nf.train if not any(len(NW[q] & NW[t]) / max(1, len(NW[q] | NW[t])) >= .7 for t in nf.test)}      # NFCorpus's training questions, without those worded like a test question
def few(n, seed):
    """n training claims, whole groups first come first served, so that a smaller set is not cut in the middle of a group."""
    return {q: tr[q] for q in random.Random(500 + seed).sample(train, n)}
def arm(a, seed):
    k = dict(marked=tr, steps=N, lr=LR, seed=seed, batch=32); base = 'minilm'; cl = claims; dims = None
    if a.startswith('bge '): base, a = 'bge', a[4:]; k['prefix'] = W.prefix('bge')
    if a.startswith('unpaired '): base, a = 'unpaired', a[9:]
    if a == 'before': return start(base), base, None, []
    if a in ('b8', 'b128', 'b64', 'b16', 'b4'): k['batch'] = int(a[1:])
    elif a == 'b8 x4 updates': k['batch'] = 8; k['steps'] = 4 * N
    elif a == 'accum': k['parts'] = 4
    elif a in ('bm25', 'self', 'margin'): k['extra'] = load('mined')[a]
    elif a == 'cleaned': k['extra'] = load('cleaned')
    elif a == 'random': k['extra'] = {q: [d for d in random.Random(int(q)).sample(ids, 12) if d not in s.rel[q]][:10] for q in every}
    elif a == 'leak': k['marked'] = {q: MK[q] for q in random.Random(700 + seed).sample(every, 400)}
    elif a == 'leak all': k['marked'] = MK
    elif a[0] == 'n' and a[1:].isdigit(): k['marked'] = few(int(a[1:]), seed); k['batch'] = min(32, int(a[1:]))
    elif a in ('synthetic', 'synthetic+real'):
        w = {'w' + d: c for d, c in load('written').items() if c}; cl = {**claims, **w}; k['marked'] = {q: [q[1:]] for q in w}
        if a == 'synthetic+real': k['steps'] = N // 2                 # first half on written claims, second half on the 400
    elif a == 'matryoshka': k['dims'] = dims = (384, 192, 96, 48)
    elif a not in ('plain', 'half') and not a.startswith('food'): raise SystemExit('unknown arm ' + a)
    if a.startswith('food'):
        f = json.load(open(f'{H}/choose_food.json'))['chosen']; v = a[5:]; n = int(v) if v.isdigit() else len(FOOD); mk = {q: FOOD[q] for q in random.Random(500 + seed).sample(list(FOOD), n)}
        ex = {q: [d for d in random.Random(q).sample(nids, 400) if d not in nf.rel[q]][:10] for q in mk} if v == 'random' else {q: load('food_' + v)[q] for q in mk} if v in ('self', 'cleaned') else None
        m = start(base); old = {n: p.detach().clone() for n, p in m.named_parameters()} if v == 'half' else None
        if v == 'gentle': f = {'updates': 400, 'lr': 2e-5}
        log = fit(m, nf.claims, nf.texts, mk, f['updates'], lr=f['lr'], seed=seed, batch={'b8': 8, 'b128': 128}.get(v, 32), parts=4 if v == 'accum' else 1, extra=ex, prefix=k.get('prefix', '') and W.prefix('bge', 'nfcorpus'))
        if old:
            with torch.no_grad(): [p.copy_((p + old[n]) / 2) for n, p in m.named_parameters()]
        return m, base, None, log
    if a == 'plain' and base == 'minilm': dims = (384, 192, 96, 48)
    m = start(base); old = {n: p.detach().clone() for n, p in m.named_parameters()} if a == 'half' else None; k['marked'] = k.pop('marked'); log = fit(m, cl, texts, **k)
    if a == 'synthetic+real': log += fit(m, claims, texts, **{**k, 'marked': tr, 'steps': N - N // 2})
    if old:
        with torch.no_grad(): [p.copy_((p + old[n]) / 2) for n, p in m.named_parameters()]
    return m, base, dims, log
if __name__ == '__main__':
    os.makedirs(f'{BIG}/scores', exist_ok=True); t0 = time.time(); left = 60 * float(os.environ.get('MINUTES', 18)); todo = [(a, i) for i in SEEDS for a in sys.argv[1:] if not (a.endswith('before') and i)]
    for a, i in todo:
        f = f'{BIG}/scores/{a.replace(" ", "_")}_{i}.json'
        if os.path.exists(f): continue
        if time.time() - t0 > left: print('time is up, not finished'); break
        m, base, dims, log = arm(a, i); o = score(m, base)
        if dims: o.update(score(m, base, dims))
        elif a == 'before': o.update(score(m, base, (384, 192, 96, 48)))
        o['loss'] = [round(x, 4) for x in log]; o['settings'] = C; json.dump(o, open(f, 'w'))
        if a == 'plain' and i == 0: m.save(f'{BIG}/plain_0')
        del m; torch.cuda.empty_cache(); f3 = lambda g, k: round(float(np.mean([v[k] for v in o[g].values()])), 4); print(a, i, 'test', f3('test', 'ndcg@10'), 'held', f3('held', 'ndcg@10'), 'nf', f3('nfcorpus', 'ndcg@10'), round(time.time() - t0), 's', flush=True)
