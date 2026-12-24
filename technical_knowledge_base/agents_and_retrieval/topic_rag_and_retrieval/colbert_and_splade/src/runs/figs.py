"""Two things the figures need: the CTCF abstract as words, each with the numbers of its kept tokens (ctcf_words.json), and one claim through BM25's 100 and ColBERT-small (steps.json).
  OMP_NUM_THREADS=4 HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B figs.py"""
import json, numpy as np, enc, ragw as W
s = W.scifact(); m = enc.load('small'); text = s.texts['5373138']; ids, toks = enc.pieces(m, text, False); f = m.tokenizer(text, return_offsets_mapping=True, add_special_tokens=False); names = m.tokenizer.convert_ids_to_tokens(f['input_ids']); k = 2; at = []
for (a, b), n in zip(f['offset_mapping'], names):
    if n in enc.SKIP: at.append((a, b, None)); continue
    if k < len(toks) - 1: assert toks[k] == n, (k, toks[k], n); at.append((a, b, k)); k += 1
assert k == len(toks) - 1; words = []; p = 0
for w in text.split(): a = text.index(w, p); p = a + len(w); words.append([w, [i for x, y, i in at if i is not None and x < p and y > a]])
assert ' '.join(w for w, _ in words) == ' '.join(text.split()); json.dump(words, open(f'{enc.H}/ctcf_words.json', 'w'), ensure_ascii=False)
c = '1379'; bm = [d for d, _ in W.BM25(s.texts).search(s.claims[c], 100)]; z = np.load(f'{enc.OUT}/scifact_small_docs.npz'); V, a = z['vectors'].astype(np.float32), z['start']; di = {d: i for i, d in enumerate(s.texts)}; q = np.asarray(m.encode_query([s.claims[c]])[0], np.float32); sc = {d: float((q @ V[a[di[d]]:a[di[d] + 1]].T).max(1).sum()) for d in bm}; o = sorted(bm, key=lambda d: -sc[d])
top = [[s.docs[d]['title'], bm.index(d) + 1, o.index(d) + 1, int(d in s.rel[c]), round(sc[d], 2)] for d in o[:5]]; n = sum(int(a[di[d] + 1] - a[di[d]]) for d in bm)
st = [['index of words', '100 names from BM25', 'bm25'], ['nothing new', '32 vectors of the claim', 'bm25'], [f'the token vectors of these 100 abstracts, {n:,}', f'32 × {n:,} comparisons', 'bm25'], ['nothing new', '100 sums', 'late'], ['the abstracts’ vectors; all else goes', 'a new order', 'late']]
json.dump({'steps': [dict(zip(('stored', 'made', 'o'), x)) for x in st], 'top': top, 'vectors of the 100': n, 'comparisons': 32 * n}, open(f'{enc.H}/steps.json', 'w'), ensure_ascii=False); print(top, n, 32 * n)
