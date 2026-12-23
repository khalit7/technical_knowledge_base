"""The run planned in PLAN_training_claims.md: which claims count (sets), and wren's answers in four conditions. GPU, card 1 under the lock gpu1; count_more.py counts.
  OMP_NUM_THREADS=4 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=1 nice -n 15 python -B training_claims.py
Writes $RAGW/gen/wren_train.json (every answer)."""
import json, os, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../world')
import ragw as W
OUT = W.path('gen', 'wren_train.json')
def forced(p):
    q = p.replace('"Supported", "Contradicted" or "Unable to answer based on given passages"', '"Supported" or "Contradicted"').replace('"Supported", "Contradicted" or "Unable to answer"', '"Supported" or "Contradicted"'); assert q != p; return q
def sets():
    s = W.scifact(); allv = [q for q in s.train if s.label(q) != 'NEI']; test_abs = {d for q in s.test for d in s.rel[q]}; w = {q: set(W.words(s.claims[q])) for q in s.train + s.test}; seen = set(); main = []; out = {'shares a marked abstract with a test claim': 0, 'only words close to a test claim': 0, 'the same words as an earlier claim': 0}
    for q in allv:
        key = ' '.join(re.findall('[a-z0-9]+', s.claims[q].lower()))
        if set(s.rel[q]) & test_abs: out['shares a marked abstract with a test claim'] += 1
        elif any(len(w[q] & w[t]) / len(w[q] | w[t]) >= .7 for t in s.test): out['only words close to a test claim'] += 1
        elif key in seen: out['the same words as an earlier claim'] += 1
        else: main.append(q)
        seen.add(key)
    return s, allv, main, out
def answer(w, ps, log):
    """Batches of 24; one that does not fit in the card's memory is answered in two halves, and noted."""
    out = []
    for i in range(0, len(ps), 24):
        b = ps[i:i + 24]; failed = False
        try: r = w.answer(b, log=False)
        except w.torch.OutOfMemoryError: failed = True
        if failed: w.torch.cuda.empty_cache(); r = w.answer(b, batch=12, log=False); log.append(i)
        out += r; w.torch.cuda.empty_cache()
    return out
if __name__ == '__main__':
    s, allv, main, out = sets(); print(len(allv), len(main), out, flush=True)
    if 'dry' in sys.argv: sys.exit()
    bm = W.BM25(s.texts); ids = {q: [d for d, _ in bm.search(s.claims[q], 3)] for q in allv}; r = W.run('scifact', 'bm25')
    assert all([d for d, _ in bm.search(s.claims[q], 3)] == [d for d, _ in r[q][:3]] for q in s.test)          # the world's own search
    mem = {q: W.prompt(s.claims[q]) for q in allv}; pas = {q: W.prompt(s.claims[q], [(s.docs[d]['title'], s.docs[d]['text']) for d in ids[q]], 3) for q in allv}
    import torch; torch.set_num_threads(4); w = W.Wren(); res = {q: {} for q in allv}; halves = {}
    for how, ps in (('memory', mem), ('bm25', pas), ('memory, forced', {q: forced(p) for q, p in mem.items()}), ('bm25, forced', {q: forced(p) for q, p in pas.items()})):
        for q, a in zip(allv, answer(w, [ps[q] for q in allv], halves.setdefault(how, []))): res[q][how] = {'ids': ids[q] if 'bm25' in how else [], **a}
        print('done', how, 'halved', halves[how], flush=True); json.dump({'model': W.GENERATOR, 'batches answered in two halves (first claim)': halves, 'answers': res}, open(OUT, 'w'), ensure_ascii=False)
