"""What the arms need. Parts: unpaired (download, 91 MB), mine (CPU), clean, write (GPU, under a lock; 2 and 6 minutes). Large outputs in ~/kb_data/rag/l4, counts in prep.json.
  python prep.py <part> ..."""
import hashlib, json, os, random, re, sys, time, numpy as np
from data import W, H, BIG, T, split
OUT = f'{H}/prep.json'; UN = ('nreimers/MiniLM-L6-H384-uncased', '3276f0fac9d818781d7a1327b3ff818fc4e643c0'); s, clean, train, held, why = split(); ALL = [q for q in s.train if q not in set(held)]
def load(n): return json.load(open(f'{BIG}/{n}.json'))
def save(n, v): json.dump(v, open(f'{BIG}/{n}.json', 'w'))
def unpaired():
    from huggingface_hub import snapshot_download
    p = snapshot_download(UN[0], revision=UN[1], allow_patterns=['*.json', 'vocab.txt', 'pytorch_model.bin', 'README.md']); f = f'{p}/pytorch_model.bin'
    return {'repo': UN[0], 'revision': UN[1], 'licence': 'MIT (model card)', 'sha256 of pytorch_model.bin': hashlib.sha256(open(f, 'rb').read()).hexdigest(), 'bytes': os.path.getsize(f)}
def mine():
    """The first ten abstracts that are not marked, per training claim: by BM25, by MiniLM as it was (and, for the margin rule, those below 95% of the marked passage's cosine, from its first 200)."""
    bm = W.BM25(s.texts); ids, X = W.vectors('scifact', 'minilm', 'docs'); qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {d: i for i, d in enumerate(ids)}; row = {q: i for i, q in enumerate(qi)}; o = {'bm25': {}, 'self': {}, 'margin': {}}; above = none = 0; gap = []
    for q in ALL:
        o['bm25'][q] = [d for d, _ in bm.search(s.claims[q], 40) if d not in s.rel[q]][:10]; c = X @ Q[row[q]]; order = [ids[i] for i in np.argsort(-c, kind='stable')[:200] if ids[i] not in s.rel[q]]; o['self'][q] = order[:10]; best = max(c[at[d]] for d in s.rel[q])
        if q in set(train): above += c[at[order[0]]] > best; gap.append(sum(c[at[d]] > .95 * best for d in order[:10]))
        keep = [d for d in order if c[at[d]] <= .95 * best][:10]; none += (not keep) and q in set(train); o['margin'][q] = keep or [random.Random(q).choice(ids)]
    save('mined', o); both = [len(set(o['bm25'][q]) & set(o['self'][q])) for q in train]
    return {'train claims': len(train), 'an unmarked abstract beats every marked one, MiniLM': int(above), 'of the ten, above 95% of the marked cosine, mean': round(float(np.mean(gap)), 2), 'claims with nothing under 95% in the first 200': int(none), 'shared by the two lists of ten, mean': round(float(np.mean(both)), 2)}
def clean_():
    """Qwen3-Reranker's chance of "yes" for every mined candidate and every marked passage of the training claims."""
    sys.path.insert(0, f'{T}/src/world'); import rerank_qwen, torch; o = load('mined'); pairs = [(q, d) for q in ALL for d in dict.fromkeys([*s.rel[q], *o['self'][q], *o['bm25'][q]])]; v = rerank_qwen.Reranker().score([(s.claims[q], s.texts[d]) for q, d in pairs]); sc = {}
    for (q, d), x in zip(pairs, v): sc.setdefault(q, {})[d] = round(1 / (1 + np.exp(-x)), 6)
    save('chance', sc); return cleaned()
def cleaned(limit=0.5):
    """Throw out a candidate that the reranker takes for right (chance above the limit)."""
    sc, o = load('chance'), load('mined'); keep = {q: [d for d in o['self'][q] if sc[q][d] <= limit] for q in ALL}; ids = list(s.texts); left = [len(keep[q]) for q in train]; mk = [sc[q][d] for q in train for d in s.rel[q]]; ca = [sc[q][d] for q in train for d in o['self'][q]]; f = lambda v: [round(float(np.mean([a < x <= b for x in v])), 3) for a, b in ((-1, .1), (.1, .5), (.5, .9), (.9, 1))]
    save('cleaned', {q: keep[q] or [random.Random(q).choice(ids)] for q in ALL})
    return {'limit': limit, 'share of chances in 0-.1, .1-.5, .5-.9, .9-1': {'marked': f(mk), 'the ten candidates': f(ca)}, 'thrown out of 4,000 candidates': int(sum(x > limit for x in ca)), 'the first candidate thrown out, of 400': int(sum(sc[q][o['self'][q][0]] > limit for q in train)), 'claims with none left': int(sum(n == 0 for n in left)), 'left per claim, mean': round(float(np.mean(left)), 2)}
def food():
    """The same mining and cleaning for NFCorpus's training questions."""
    from arms import nf, nids, FOOD, start; sys.path.insert(0, f'{T}/src/world'); import rerank_qwen; m = start(); X, Q = W.encode(m, nf.texts.values(), batch=256), W.encode(m, [nf.claims[q] for q in FOOD]); del m
    self_ = {q: [d for d, _ in l if d not in nf.rel[q]][:10] for q, l in zip(FOOD, W.search(Q, X, nids, 3000))}; save('food_self', self_); pairs = [(q, d) for q in FOOD for d in self_[q]]; v = rerank_qwen.Reranker().score([(nf.claims[q], nf.texts[d]) for q, d in pairs], set='nfcorpus'); sc = {}
    for (q, d), x in zip(pairs, v): sc.setdefault(q, {})[d] = 1 / (1 + np.exp(-x))
    keep = {q: [d for d in self_[q] if sc.get(q, {}).get(d, 1) <= .5] for q in FOOD}; save('food_cleaned', {q: keep[q] or [random.Random(q).choice(nids)] for q in FOOD})
    return {'questions': len(FOOD), 'candidates': len(pairs), 'thrown out': len(pairs) - sum(map(len, keep.values())), 'questions with none left': sum(not x for x in keep.values()), 'marked documents per question, mean': round(float(np.mean([len(x) for x in FOOD.values()])), 1)}
def write():
    """One claim per abstract, written by Qwen2.5-7B-Instruct. Test claims' marked abstracts and the held-out claims' are left out."""
    import torch; torch.set_num_threads(4); no = {d for q in s.test + held for d in s.rel[q]}; ids = [d for d in s.texts if d not in no]; w = W.Wren(); p = 'Here is the abstract of a scientific paper.\n\n{}\n\nWrite one scientific claim, in one short sentence, that this abstract supports. Use your own words, do not mention the study or the abstract, and write only the claim.'; t = time.time(); order = sorted(ids, key=lambda d: len(s.texts[d])); out = {}
    for i in range(0, len(order), 48):
        for d, a in zip(order[i:i + 48], w.answer([p.format(s.texts[d][:6000]) for d in order[i:i + 48]], batch=48, log=False)): out[d] = a['answer'].split('\n')[0].strip()
        if i % 960 == 0: print(i, round(time.time() - t), out[order[i]][:120], flush=True)
    save('written', out); wl = [len(x.split()) for x in out.values()]; v = lambda c, d: len(set(W.words(c)) & set(W.words(s.texts[d]))) / len(set(W.words(c)))
    return {'claims': len(out), 'empty': sum(not x for x in out.values()), 'words, median': float(np.median(wl)), 'real claims, words, median': float(np.median([len(s.claims[q].split()) for q in train])), 'prompt': p, 'share of the claim\'s stems that stand in its abstract': {'written': round(float(np.mean([v(c, d) for d, c in out.items() if c])), 3), 'real': round(float(np.mean([v(s.claims[q], d) for q in train for d in s.rel[q]])), 3)}, 'seconds, rough, RTX 5090': round(time.time() - t)}
if __name__ == '__main__':
    o = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for a in sys.argv[1:]: o[a] = {'unpaired': unpaired, 'mine': mine, 'clean': clean_, 'cleaned': cleaned, 'write': write, 'food': food}[a](); print(a, json.dumps(o[a], indent=1), flush=True); json.dump(o, open(OUT, 'w'), indent=1)
