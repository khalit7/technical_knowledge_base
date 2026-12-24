"""What the search index of the same 5,183 abstracts takes: BM25's word lists and MiniLM's vectors, on four processor threads. Writes out/index_time.json"""
import json, time, torch; torch.set_num_threads(4)
from graph import W, texts
D = list(texts('scifact').values()); t = time.time(); W.BM25(W.scifact().texts); a = time.time() - t; e = W.encoder('minilm'); t = time.time(); X = W.encode(e, D); b = time.time() - t
o = {'texts': len(D), 'word lists, s': round(a, 1), 'vectors, s': round(b, 1), 'device': 'processor, 4 threads', 'tokens a language model read or wrote': 0, 'shape': list(X.shape)}; json.dump(o, open('out/index_time.json', 'w'), indent=1); print(o)
