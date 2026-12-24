"""The part that is worth a card, once: the time to encode the library with each model, and the small reranker over bge-small's first 100 (PLAN.md, question 6). Under the lock gpu1, after enc.py:
  OMP_NUM_THREADS=4 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B card.py      writes card.json and $RAGW/../l9/bge_small_reranker.json"""
import json, os, subprocess, sys, time, numpy as np, torch, enc, ragw as W
subprocess.run([sys.executable, '-B', f'{enc.H}/enc.py', 'cuda'], check=True)      # whatever enc.py has not made yet
s, f = W.scifact(), W.nfcorpus(); docs = list(s.texts.values()); out = {'card': torch.cuda.get_device_name(0), 'precision': 'float32, batches of 64 (sparse models 32)', 'seconds for 5,183 abstracts, three runs': {}}
for n in enc.MODELS:
    m = enc.load(n, 'cuda'); m.encode_document(docs[:256], batch_size=32); t = []
    for _ in range(3):
        torch.cuda.synchronize(); a = time.perf_counter()
        m.encode_document(docs, batch_size=64, convert_to_numpy=True, show_progress_bar=False) if enc.MODELS[n][0] == 'token' else m.encode_document(docs, batch_size=32, show_progress_bar=False); torch.cuda.synchronize(); t.append(round(time.perf_counter() - a, 1))
    out['seconds for 5,183 abstracts, three runs'][n] = t; print(n, t, flush=True); del m; torch.cuda.empty_cache()
m = W.encoder('bge', 'cuda'); W.encode(m, docs[:256]); t = []
for _ in range(3): a = time.perf_counter(); W.encode(m, docs); t.append(round(time.perf_counter() - a, 1))
out['seconds for 5,183 abstracts, three runs']['bge'] = t; del m
from sentence_transformers import CrossEncoder
small = CrossEncoder(W.snapshot(**W.RERANKERS['ce-minilm']), device='cuda', max_length=512, activation_fn=torch.nn.Identity()); res = {}
new = enc.TC.sets()[2]; ids, X = W.vectors('scifact', 'bge', 'docs'); qi, Q = W.vectors('scifact', 'bge', 'claims'); at = {q: i for i, q in enumerate(qi)}; qs = s.test + new; R = dict(zip(qs, W.search(Q[[at[q] for q in qs]], X, ids, 100)))
for st, D, L in (('scifact', s, R), ('nfcorpus', f, {q: l[:100] for q, l in W.run('nfcorpus', 'bge').items()})):
    p = [(q, d) for q in L for d, _ in L[q]]; v = small.predict([(D.claims[q], D.texts[d]) for q, d in p], batch_size=128, show_progress_bar=False); res[st] = [[q, d, round(float(x), 5)] for (q, d), x in zip(p, v)]; print(st, len(p), flush=True)
json.dump(res, open(os.path.expanduser('~/kb_data/rag/l9/bge_small_reranker.json'), 'w')); json.dump(out, open(f'{enc.H}/card.json', 'w'), indent=1); print('done')
