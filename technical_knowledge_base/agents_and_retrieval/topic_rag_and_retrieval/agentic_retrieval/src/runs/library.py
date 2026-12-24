"""wren's search over a library: BM25 and MiniLM, joined by RRF (lesson 7). `search(query)` gives the best three passages as text.
The library is chosen by L14_LIBRARY: hotpot (default), scifact or code. Vectors come from embed.py."""
import json, os, sys, threading
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(HERE + '/../../../src/world'))
import ragw as W
BIG = os.path.expanduser('~/kb_data/rag/l14'); NAME = os.environ.get('L14_LIBRARY', 'hotpot'); _lock = threading.Lock()
def passages(name):
    """{id: {'title', 'text'}}"""
    if name == 'scifact': return W.scifact().docs
    return {r['id']: r for r in W.jsonl(f'{BIG}/{name}_library.jsonl')}
def whole(d): return (d['title'] + ' ' + d['text']).strip()
class Library:
    def __init__(self, name=NAME, model='minilm'):
        self.name, self.docs, self.model = name, passages(name), model; self.bm = W.BM25({i: whole(d) for i, d in self.docs.items()})
        if name == 'scifact': ids, self.X = W.vectors('scifact', 'minilm', 'docs')
        else: ids, self.X = json.load(open(f'{BIG}/{name}_ids.json')), np.load(f'{BIG}/{name}_{model}.npy')
        assert ids == self.bm.ids; import torch; torch.set_num_threads(4); self.enc = W.encoder(model)
    def vector(self, q):
        with _lock: return W.encode(self.enc, [q], W.prefix(self.model))[0]
    def words(self, q, k=1000): return [d for d, _ in self.bm.search(q, k)]
    def meaning(self, q, k=1000): s = self.X @ self.vector(q); t = np.argpartition(-s, k)[:k]; return [self.bm.ids[j] for j in t[np.lexsort((t, -s[t]))]]
    def find(self, q, k=3): return [d for d, _ in W.rrf([self.words(q), self.meaning(q)])[:k]]
    def show(self, ids): return '\n\n'.join(f"[{n}] {self.docs[i]['title']}: {self.docs[i]['text']}" for n, i in enumerate(ids, 1)) or 'Nothing found.'
_lib = None
def library():
    global _lib
    if _lib is None: _lib = Library()
    return _lib
def search(query): return library().show(library().find(query))
