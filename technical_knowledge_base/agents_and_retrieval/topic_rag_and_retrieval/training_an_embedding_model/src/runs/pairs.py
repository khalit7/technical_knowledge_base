"""The tiny library seen by the network before it was trained on pairs, and after (MiniLM). CPU, 1 minute. Writes pairs.json."""
import json, os, numpy as np
from data import W, H, T, split
from prep import UN
import torch; torch.set_num_threads(4)
from sentence_transformers import SentenceTransformer, models as M
WD = json.loads(open(f'{T}/src/world/world_data.js').read().split('RGW_DATA=')[1].rstrip().rstrip(';')); P = {n: p['text'] for n, p in WD['passages'].items()}; C = {n: c['text'] for n, c in WD['claims'].items()}
t = M.Transformer(W.snapshot(*UN), max_seq_length=256); un = SentenceTransformer(modules=[t, M.Pooling(384, 'mean'), M.Normalize()], device='cpu'); o = {}
s, clean, train, held, why = split(); rng = np.random.default_rng(0); qs = rng.choice(train, 100); ds = rng.choice(list(s.texts), 100)
for name, m in (('before pairs', un), ('after pairs', W.encoder('minilm'))):
    X = W.encode(m, P.values()); Q = W.encode(m, C.values()); w = lambda a, b: round(float(np.dot(*W.encode(m, [a, b]))), 3)
    A, B = W.encode(m, [s.claims[q] for q in qs]), W.encode(m, [s.texts[d] for d in ds])
    o[name] = {'claims': {c: sorted([[p, round(float(q @ x), 3)] for p, x in zip(P, X)], key=lambda x: -x[1]) for c, q in zip(C, Q)}, 'words': {f'{a} / {b}': w(a, b) for a, b in (('obesity', 'body-mass index'), ('obesity', 'river'), ('obesity', 'prison'), ('environmental', 'environment'))}, 'random claim and abstract, 10,000 pairs': {k: round(float(np.percentile(A @ B.T, p)), 3) for k, p in (('5%', 5), ('middle', 50), ('95%', 95))}}
    print(name, json.dumps(o[name]))
same = [round(float((a != b).float().mean()), 4) for (n, a), (_, b) in zip(list(un[0].named_parameters()), list(W.encoder('minilm')[0].named_parameters()))]; o['share of numbers that differ, per tensor, mean'] = round(float(np.mean(same)), 4)
json.dump(o, open(f'{H}/pairs.json', 'w'), indent=1); print(o['share of numbers that differ, per tensor, mean'])
