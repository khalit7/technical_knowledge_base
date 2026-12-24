"""New reranker scores (PLAN.md, questions 1, 2, 4). GPU, under a card's lock (about 25 minutes in all; every part is kept, so it can go on after a stop):
  CUDA_VISIBLE_DEVICES=1 HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B score.py [part ...]
Parts: time, new (the 320), food (NFCorpus), all (small reranker, whole library, the 188). Large files go to $RAGW/../l8; times to timing_gpu.json."""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [f'{T}/src/world', f'{T}/src/lesson0']
import numpy as np, torch, ragw as W, training_claims as TC
torch.set_num_threads(4); O = W.path('..', 'l8'); s = W.scifact(); f = W.nfcorpus(); new = TC.sets()[2]; assert len(new) == 320
from sentence_transformers import CrossEncoder
import rerank_qwen
small = CrossEncoder(W.snapshot(**W.RERANKERS['ce-minilm']), device='cuda', max_length=512, activation_fn=torch.nn.Identity()); large = rerank_qwen.Reranker()
SM = lambda p, b=128: [float(x) for x in small.predict(p, batch_size=b, show_progress_bar=False)]
def LG(p, st='scifact'):
    out = []
    for i in range(0, len(p), 20000): out += large.score(p[i:i + 20000], st); print('large', i + len(p[i:i + 20000]), 'of', len(p), flush=True)
    return out
def lists(st, qs, k):
    if st == 'nfcorpus': return [W.run(st, 'bm25'), W.run(st, 'rrf-minilm')]
    bm = W.BM25(s.texts); B = {q: bm.search(s.claims[q], 1000) for q in qs}
    d, X = W.vectors('scifact', 'minilm', 'docs'); qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {q: i for i, q in enumerate(qi)}; M = dict(zip(qs, W.search(Q[[at[q] for q in qs]], X, d, 1000)))
    return [B, {q: W.rrf([[x for x, _ in B[q]], [x for x, _ in M[q]]]) for q in qs}]
def part(name, st, D, qs, k):
    L = lists(st, qs, k); pairs = [(q, d) for q in qs for d in dict.fromkeys(d for r in L for d, _ in r.get(q, [])[:k])]; txt = [(D.claims[q], D.texts[d]) for q, d in pairs]; print(name, len(pairs), 'pairs', flush=True)
    for m, g in (('small', SM), ('large', lambda p: LG(p, st))):
        p = f'{O}/{name}_{m}.json'
        if os.path.exists(p): continue
        t = time.time(); v = g(txt); assert len(v) == len(pairs); json.dump([[q, d, round(x, 5)] for (q, d), x in zip(pairs, v)], open(p, 'w')); print('saved', p, round(time.time() - t), 's', flush=True)
def timing():
    B = W.run('scifact', 'bm25'); qs = s.answerable[:35]; res = {'card': torch.cuda.get_device_name(0), 'small': 'float32, one batch of K', 'large': 'bfloat16, batches of at most 64', 'claims': 30, 'the other card at the start': os.popen('nvidia-smi -i 0 --query-gpu=utilization.gpu,memory.used --format=csv,noheader').read().strip(), 'ms per claim': {}}
    n = lambda q, d: len(small.tokenizer(s.claims[q], s.texts[d], truncation=True, max_length=512)['input_ids']); m = lambda q, d: len(large.pre) + len(large.suf) + len(large.tok.encode(f'<Instruct>: {W.TASK["scifact"]}\n<Query>: {s.claims[q]}\n<Document>: {s.texts[d]}', add_special_tokens=False))
    P = [(q, d) for q in qs for d, _ in B[q][:100]]; res['tokens per pair, mean'] = {'small': round(float(np.mean([n(*x) for x in P])), 1), 'large': round(float(np.mean([m(*x) for x in P])), 1), 'small, share cut at 512': round(float(np.mean([n(*x) == 512 for x in P])), 4)}
    res['parameters, millions'] = {'small': round(sum(p.numel() for p in small.model.parameters()) / 1e6, 1) if hasattr(small, 'model') else None, 'large': round(sum(p.numel() for p in large.m.parameters()) / 1e6, 1)}
    for k in (10, 20, 50, 100):
        for name, g in (('small', lambda p: SM(p, 256)), ('large', lambda p: large.score(p))):
            t = []
            for q in qs:
                p = [(s.claims[q], s.texts[d]) for d, _ in B[q][:k]]; torch.cuda.synchronize(); a = time.perf_counter(); g(p); torch.cuda.synchronize(); t.append(1000 * (time.perf_counter() - a))
            res['ms per claim'][f'{name}, K = {k}'] = [round(float(np.percentile(t[5:], x)), 1) for x in (50, 10, 90)]
    allp = [(s.claims['1024'], x) for x in s.texts.values()]
    for name, g in (('small', SM), ('large', lambda p: large.score(p))):
        t = []
        for _ in range(3 if name == 'small' else 2): a = time.perf_counter(); v = g(allp); t.append(round(time.perf_counter() - a, 2))
        i = sorted(range(len(v)), key=lambda j: -v[j]); res[f'whole library, one claim, {name}, seconds'] = t; res[f'whole library, CTCF claim, place of the marked one, {name}'] = [list(s.texts)[j] for j in i].index('5373138') + 1
    json.dump(res, open(f'{H}/timing_gpu.json', 'w'), indent=1); print(json.dumps(res, indent=1), flush=True)
def whole():
    p = f'{O}/all_small.npz'
    if os.path.exists(p): return
    ids = list(s.texts); t = time.time(); v = SM([(s.claims[q], s.texts[d]) for q in s.answerable for d in ids], 256); np.savez_compressed(p, scores=np.array(v, np.float32).reshape(len(s.answerable), len(ids)), claims=s.answerable, ids=ids); print('saved', p, round(time.time() - t), 's', flush=True)
todo = {'time': timing, 'new': lambda: part('new', 'scifact', s, new, 100), 'food': lambda: part('food', 'nfcorpus', f, f.test, 100), 'all': whole}
for k in sys.argv[1:] or todo: todo[k]()
