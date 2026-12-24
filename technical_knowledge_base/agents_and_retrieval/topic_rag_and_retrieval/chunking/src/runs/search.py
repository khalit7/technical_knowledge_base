"""Embeds the pieces of every cutting and ranks them inside each question's paper. search.py <minilm | bge | bm25> [cuttings]: writes ~/kb_data/rag/l11/rank/<model>/<cutting>.json {question id: [[start, end], ...]}, best first.
A cutting may carry '+heading' (the section's heading in front, for the search only), '+title' (title and heading) or '+line' (context.py's line). On the graphics card if there is one free (CUDA_VISIBLE_DEVICES), otherwise about 200 s for each cutting with bge on 4 threads."""
import sys, time
from chunks import *
def text(p, a, b, extra, lines):
    t = p.text[a:b]
    if 'title' in extra: t = p.title + '. ' + p.section(a).replace(' ::: ', ', ') + '. ' + t
    if 'heading' in extra: t = p.section(a).replace(' ::: ', ', ') + '. ' + t
    if 'line' in extra: t = lines[p.id][f'{a}-{b}'] + ' ' + t
    return t
def rank(model, m, name, only=None):
    P, Q, _, _ = load(); base, *extra = name.split('+'); C = {i: CUTS[base](p) for i, p in P.items() if only is None or i in only}
    lines = json.load(open(BIG + '/lines.json')) if 'line' in extra else None
    if model == 'bm25':                                                             # lesson 1's search, its word counts taken inside the one paper
        out, score = {}, {}; B = {i: W.BM25({c: text(P[i], *c, extra, lines) for c in C[i]}) for i in C}
        for q in Q:
            if q['paper'] in C: s = B[q['paper']].scores(q['question']); o = np.argsort(-s, kind='stable'); out[q['id']] = [list(C[q['paper']][j]) for j in o]; score[q['id']] = [round(float(s[j]), 4) for j in o]
        return out, score, None
    flat = [(i, c) for i in C for c in C[i]]; X = W.encode(m, [text(P[i], *c, extra, lines) for i, c in flat]); at, k = {}, 0
    for i in C: at[i] = (k, k + len(C[i])); k += len(C[i])
    qs = [q for q in Q if q['paper'] in C]; QV = W.encode(m, [q['question'] for q in qs], W.prefix(model)); out, score = {}, {}; shared = {q['id']: [[flat[j][0], *flat[j][1]] for j in t] for q, t in zip(qs, np.argsort(-(QV @ X.T), axis=1, kind='stable')[:, :120])}   # shared: the best 120 pieces of all papers together
    for q, v in zip(qs, QV):
        a, b = at[q['paper']]; s = X[a:b] @ v; o = np.argsort(-s, kind='stable'); out[q['id']] = [list(C[q['paper']][j]) for j in o]; score[q['id']] = [round(float(s[j]), 4) for j in o]
    return out, score, shared
if __name__ == '__main__':
    import torch; model = sys.argv[1]; names = sys.argv[2:] or [n for n in CUTS] + [f'own-{n}+heading' for n in (50, 100, 200, 400)] + ['windows-200+heading', 'sentence+heading', 'paragraph+heading', 'own-200+title']; m = None; os.makedirs(f'{BIG}/rank/{model}', exist_ok=True)
    for n in names:
        f = f'{BIG}/rank/{model}/{n}.json'
        if os.path.exists(f): continue
        m = m or (True if model == 'bm25' else W.encoder(model, 'cuda' if torch.cuda.is_available() else 'cpu')); t = time.time(); r, s, a = rank(model, m, n, set(json.load(open(BIG + '/lines.json'))) if '+line' in n else None); json.dump(dict(rank=r, score=s, shared=a), open(f, 'w')); print(model, n, round(time.time() - t), 's', flush=True)
