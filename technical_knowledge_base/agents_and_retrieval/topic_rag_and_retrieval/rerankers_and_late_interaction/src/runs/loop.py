"""The code printed in section 3, run on the real library (CPU, about 20 seconds, writes loop.out and timing_cpu.json with "time"):
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B loop.py [time]"""
import contextlib, io, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [f'{H}/../../../src/world']
import numpy as np, torch, ragw as W
torch.set_num_threads(4); s = W.scifact(); first = [d for d, _ in W.run('scifact', 'rrf-minilm')['1024']]; claim = s.claims['1024']; texts, titles = s.texts, {d: x['title'] for d, x in s.docs.items()}
SHOWN = '''from sentence_transformers import CrossEncoder

reader = CrossEncoder("cross-encoder/ms-marco-MiniLM-L6-v2")

# given: claim; first, the merged list (names, best first);
#        texts and titles, looked up by name
def rerank(claim, first, texts, K=10):
    pairs = [(claim, texts[name]) for name in first[:K]]
    scores = reader.predict(pairs)   # K runs of the network
    order = sorted(zip(scores, first[:K]), reverse=True)
    return [name for score, name in order] + first[K:]

best = rerank(claim, first, texts)
for name in best[:3]:
    print(first.index(name) + 1, titles[name][:60])
'''
if __name__ == '__main__':
    # the same revision as everywhere in the course, from the cache
    run = SHOWN.replace('"cross-encoder/ms-marco-MiniLM-L6-v2"', repr(W.snapshot(**W.RERANKERS['ce-minilm'])) + ', device="cpu"'); b = io.StringIO(); g = dict(claim=claim, first=first, texts=texts, titles=titles)
    with contextlib.redirect_stdout(b): exec(run, g)
    open(f'{H}/loop.out', 'w').write(b.getvalue()); print(b.getvalue()); want = [d for d, _ in W.run('scifact', 'rrf-minilm+ce-minilm')['1024']]
    sc = {d: x for q, d, x in json.load(open(W.path('rerank', 'ce-minilm.json'))) if q == '1024'}; assert g['best'][:10] == sorted(first[:10], key=lambda d: -sc[d])
    if sys.argv[1:] == ['time']:
        B = W.run('scifact', 'bm25'); out = {'processor': 'AMD Ryzen 9 9950X, 4 threads', 'model': 'small reranker, float32', 'claims': 20, 'load before': os.getloadavg()[0], 'ms per claim': {}}
        for k in (10, 20, 50, 100):
            t = []
            for q in s.answerable[:23]: p = [(s.claims[q], s.texts[d]) for d, _ in B[q][:k]]; a = time.perf_counter(); g['reader'].predict(p, batch_size=16); t.append(1000 * (time.perf_counter() - a))
            out['ms per claim'][str(k)] = [round(float(np.percentile(t[3:], x))) for x in (50, 10, 90)]
        json.dump(out, open(f'{H}/timing_cpu.json', 'w'), indent=1); print(out)
