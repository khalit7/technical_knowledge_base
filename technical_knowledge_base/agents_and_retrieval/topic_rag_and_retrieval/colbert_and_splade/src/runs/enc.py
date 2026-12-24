"""Encodes SciFact (every abstract, the 300 and the 320 claims) and NFCorpus (every document, the test questions) with the four models of this lesson.
Card 1 under the lock gpu1, a few minutes; a file that exists is kept, so it can go on after a stop:
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B enc.py cuda [part ...]      ("cpu" works too)
Large files: $RAGW/../l9/enc. Token models: <set>_<model>_<docs|claims>.npz with vectors (float16, one row a token), start (row where each text begins), tokens (id of each row).
Sparse models: a scipy csr matrix, one row a text, one column a word piece."""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [f'{T}/src/world', f'{T}/src/lesson0']
import numpy as np, scipy.sparse as sp, torch, ragw as W, training_claims as TC
torch.set_num_threads(4); OUT = os.path.expanduser('~/kb_data/rag/l9/enc'); os.makedirs(OUT, exist_ok=True)
MODELS = {'small': ('token', 'answerdotai/answerai-colbert-small-v1', '934fa8bb4ce2284f4c2baa232d81aca4d076fa5e'), 'v2': ('token', 'colbert-ir/colbertv2.0', 'c1e84128e85ef755c096a95bdb06b47793b13acf'),
          'splade': ('sparse', 'opensearch-project/opensearch-neural-sparse-encoding-v1', '708f7e68f4aada15c2d59144a5187c521da6d8db'), 'splade-doc': ('sparse', 'opensearch-project/opensearch-neural-sparse-encoding-doc-v1', '98cdcbd72867c547f72f2b7b7bed9cdf9f09922d')}
LONG = {'v2': 300}      # ColBERTv2's file says 180 tokens a passage; its authors use 300 on BEIR, which SciFact and NFCorpus belong to (paper, appendix on settings)
def load(name, device='cpu'):
    from sentence_transformers import MultiVectorEncoder, SparseEncoder
    kind, repo, rev = MODELS[name]; m = (MultiVectorEncoder if kind == 'token' else SparseEncoder)(W.snapshot(repo, rev), device=device, model_kwargs={'dtype': torch.float32})
    for x in m if name in LONG else ():
        if getattr(x, 'document_length', None): x.document_length = LONG[name]
    return m
def pieces(m, text, claim):
    """The word pieces whose vectors the token model keeps, in order: for a claim all 32 places, for a passage everything but punctuation."""
    ids = [int(x) for x in m.preprocess([text], prompt=m.prompts['query' if claim else 'document'], **({'task': 'query' if claim else 'document'}))['input_ids'][0]]; t = m.tokenizer.convert_ids_to_tokens(ids)
    return (ids, t) if claim else ([i for i, x in zip(ids, t) if x not in SKIP], [x for x in t if x not in SKIP])
SKIP = set('!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~')
def sets():
    s, f = W.scifact(), W.nfcorpus(); new = TC.sets()[2]; assert len(new) == 320; q = s.test + new
    return {'scifact': {'docs': (list(s.texts), list(s.texts.values())), 'claims': (q, [s.claims[x] for x in q])}, 'nfcorpus': {'docs': (list(f.texts), list(f.texts.values())), 'claims': (f.test, [f.claims[x] for x in f.test])}}
if __name__ == '__main__':
    dev = sys.argv[1]; S = sets(); logf = f'{H}/enc.json'; log = json.load(open(logf)) if os.path.exists(logf) else {}
    for name in sys.argv[2:] or MODELS:
        kind, m = MODELS[name][0], None
        for st, w in S.items():
            for which, (ids, texts) in w.items():
                p = f'{OUT}/{st}_{name}_{which}.npz'
                if os.path.exists(p): continue
                m = m or load(name, dev); f = m.encode_query if which == 'claims' else m.encode_document; f(texts[:64], batch_size=32); t = time.time()
                if kind == 'token':
                    X = f(texts, batch_size=64, convert_to_numpy=True, show_progress_bar=False); X = [np.asarray(x, np.float32) for x in X]; t = time.time() - t; n = [len(x) for x in X]; k = [pieces(m, x, which == 'claims')[0] for x in texts]
                    assert [len(x) for x in k] == n, [(i, len(a), b) for i, (a, b) in enumerate(zip(k, n)) if len(a) != b][:5]                      # every kept vector has its word piece
                    V = np.concatenate(X); assert np.allclose((V ** 2).sum(1), 1, atol=1e-3); np.savez(p + '.tmp.npz', vectors=V.astype(np.float16), start=np.cumsum([0] + n), tokens=np.concatenate(k).astype(np.int32)); row = {'texts': len(n), 'vectors': int(sum(n)), 'numbers a vector': V.shape[1], 'mean a text': round(float(np.mean(n)), 1), 'most': max(n)}
                else:
                    X = f(texts, batch_size=32, convert_to_tensor=True, convert_to_sparse_tensor=True, show_progress_bar=False).coalesce().cpu(); t = time.time() - t; i = X.indices().numpy(); M = sp.csr_matrix((X.values().float().numpy(), (i[0], i[1])), shape=X.shape); sp.save_npz(p + '.tmp.npz', M); n = np.diff(M.indptr); row = {'texts': M.shape[0], 'vocabulary': M.shape[1], 'weights not zero, mean a text': round(float(n.mean()), 1), 'most': int(n.max())}
                json.dump(ids, open(f'{OUT}/{st}_{which}_ids.json', 'w')); os.replace(p + '.tmp.npz', p); log[f'{st}/{name}/{which}'] = {**row, 'seconds': round(t, 1), 'on': torch.cuda.get_device_name(0) if dev == 'cuda' else 'CPU, 4 threads'}; json.dump(log, open(logf, 'w'), indent=1); print(st, name, which, log[f'{st}/{name}/{which}'], flush=True)
        del m
