"""For the lesson's figure of k: every abstract that reaches the first six of the CTCF claim's merged list for one of the values of k, with its two places. CPU, a minute. Writes figdata.json.
  OMP_NUM_THREADS=4 HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B figdata.py"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [H, f'{T}/src/world', f'{T}/src/lesson0']
import measure as L
s, R = L.s, L.R; out = {}; KS = [0, 1, 5, 10, 20, 60, 100, 1000]
for name, t in (('CTCF', 'Recurrent mutations occur frequently within CTCF'), ('Bcl2', 'Silencing of Bcl2 is important')):
    q = next(q for q in s.test if s.claims[q].startswith(t)); B, C = L.ids(R['bm25'][q]), L.ids(R['minilm'][q]); keep = {}; at = lambda l, d: l.index(d) + 1 if d in l else None
    for k in KS:
        for d in L.rrf('bm25', 'minilm', q, k)[:6]: keep[d] = 1
    for d in s.rel[q]: keep[d] = 1
    raw = {d: v for d, v in R['bm25'][q]}
    for d, v in R['minilm'][q]: raw[d] = raw.get(d, 0) + v
    order = sorted(raw, key=lambda d: -raw[d]); g = next(iter(s.rel[q]))
    out[name] = {'rows': [{'title': s.docs[d]['title'], 'marked': d in s.rel[q], 'bm25': at(B, d), 'minilm': at(C, d)} for d in keep], 'place of the marked one by the raw sum': order.index(g) + 1, 'raw sum of the marked one': round(raw[g], 2),
      'first three by the raw sum': [{'title': s.docs[d]['title'], 'bm25': at(B, d), 'bm25 score': round(dict(R['bm25'][q])[d], 2), 'cosine': round(dict(R['minilm'][q]).get(d, 0), 3)} for d in order[:3]],
      'bm25 first eight scores': [round(v, 2) for _, v in R['bm25'][q][:8]], 'minilm first eight scores': [round(v, 3) for _, v in R['minilm'][q][:8]],
      'bm25 score of minilm first': round(dict(R['bm25'][q])[C[0]], 2)}
json.dump(out, open(f'{H}/figdata.json', 'w'), indent=1, ensure_ascii=False)
