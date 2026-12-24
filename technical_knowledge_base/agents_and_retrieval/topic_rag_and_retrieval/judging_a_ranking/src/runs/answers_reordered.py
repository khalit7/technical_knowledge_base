"""wren answers from the reordered list's first three. Plan: PLAN_reordered_answers.md. GPU, a few minutes, under a card's lock.
  CUDA_VISIBLE_DEVICES=1 HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B answers_reordered.py     writes $RAGW/../l2/wren_reordered.json (answers) and answers_reordered.json (counts)
  The run of 2026-12-23 needed PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True: a first attempt with the same batches ran out of GPU memory at 816 of 1,200 and saved nothing.
  add "count" to count again without the model."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [f'{H}/../../../src/world']
import ragw as W
s = W.scifact(); G = W.path('..', 'l2', 'wren_reordered.json'); old = json.load(open(W.path('gen', 'wren.json')))['answers']
if sys.argv[1:] != ['count']:
    import torch
    torch.set_num_threads(4); R = {k: W.run('scifact', v) for k, v in (('bm25', 'bm25'), ('minilm', 'minilm'), ('reordered', 'bm25+qwen3-rr'))}; jobs = []; P = lambda ids: [(s.docs[d]['title'], s.docs[d]['text']) for d in ids]
    for q in s.test:
        for k in R: ids = [d for d, _ in R[k][q][:3]]; jobs.append((q, k, ids, W.prompt(s.claims[q], P(ids), 3)))
        ids = list(s.rel[q])[:3]; jobs.append((q, 'marked', ids, W.prompt(s.claims[q], P(ids), 3)))
    assert all(old[q][k]['ids'] == ids for q, k, ids, _ in jobs if k != 'reordered')
    out = {q: {} for q in s.test}
    for (q, k, ids, _), a in zip(jobs, W.Wren().answer([j[3] for j in jobs])): out[q][k] = {'ids': ids, **a}
    os.makedirs(os.path.dirname(G), exist_ok=True); json.dump({'model': W.GENERATOR, 'dtype': 'bfloat16', 'answers': out}, open(G, 'w'), ensure_ascii=False)
new = json.load(open(G))['answers']; A = s.answerable; NEI = [q for q in s.test if q not in set(A)]
V = {'bm25': {q: W.verdict(old[q]['bm25']['answer']) for q in s.test}, 'joined': {q: W.verdict(old[q]['rrf-minilm']['answer']) for q in s.test}, 'reordered': {q: W.verdict(new[q]['reordered']['answer']) for q in s.test}}
ids = {'bm25': lambda q: old[q]['bm25']['ids'], 'joined': lambda q: old[q]['rrf-minilm']['ids'], 'reordered': lambda q: new[q]['reordered']['ids']}
ok = {k: {q: v[q] == s.label(q) for q in s.test} for k, v in V.items()}; res = {'by list': {}, 'paired': {}, 'verdicts that differ when answered again': {}}
for k in V: res['by list'][k] = {'right of 188': sum(ok[k][q] for q in A), 'right of 300': sum(ok[k][q] for q in s.test), 'unable, of the 112': sum(ok[k][q] for q in NEI), 'unable, of the 188': sum(V[k][q] == 'NEI' for q in A), 'a marked abstract in the prompt, of 188': sum(bool(set(ids[k](q)) & set(s.rel[q])) for q in A)}
for name, C in (('188', A), ('300', s.test)): res['paired'][name] = {f'{b} minus {a}': {**W.paired([ok[a][q] for q in C], [ok[b][q] for q in C]), 'gained': sum(ok[b][q] and not ok[a][q] for q in C), 'lost': sum(ok[a][q] and not ok[b][q] for q in C)} for b, a in (('reordered', 'bm25'), ('reordered', 'joined'), ('joined', 'bm25'))}
for k in ('bm25', 'minilm', 'marked'): res['verdicts that differ when answered again'][k] = {'of 300': sum(W.verdict(old[q][k]['answer']) != W.verdict(new[q][k]['answer']) for q in s.test), 'right of 188 again': sum(W.verdict(new[q][k]['answer']) == s.label(q) for q in A)}
# added after the run, on review: claims that share an abstract drawn together; supported and contradicted apart; what the claims gained and lost had in their prompts
import numpy as np
def linked(C, a, b):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in C:
        for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
    j = {}; j = np.array([j.setdefault(top(('q', q)), len(j)) for q in C]); k = j.max() + 1; rg = np.random.default_rng(0); w = np.stack([np.bincount(rg.integers(0, k, k), minlength=k)[j] for _ in range(10000)]).astype(float)
    x = np.array([int(ok[b][q]) - int(ok[a][q]) for q in C], float); lo, hi = np.percentile(w @ x / w.sum(1), [2.5, 97.5]); return {'groups': int(k), 'diff': round(float(x.mean()), 4), 'low': round(float(lo), 4), 'high': round(float(hi), 4)}
sup, con = ([q for q in A if s.label(q) == l] for l in ('SUPPORT', 'CONTRADICT')); res['linked claims drawn together'] = {name: {f'{b} minus {a}': linked(C, a, b) for b, a in (('reordered', 'bm25'), ('reordered', 'joined'), ('joined', 'bm25'))} for name, C in (('188', A), ('300', s.test), ('supported', sup), ('contradicted', con), ('the 112', NEI))}
for k in V: res['by list'][k] |= {f'supported, right of {len(sup)}': sum(ok[k][q] for q in sup), f'contradicted, right of {len(con)}': sum(ok[k][q] for q in con)}
hit = lambda k, q: bool(set(ids[k](q)) & set(s.rel[q])); n = lambda k, q: len(set(ids[k](q)) & set(s.rel[q])); res['the claims that changed, of the 188'] = {}
for a in ('bm25', 'joined'):
    g, l = ([q for q in A if ok[x][q] and not ok[y][q]] for x, y in (('reordered', a), (a, 'reordered')))
    res['the claims that changed, of the 188'][f'{a} to reordered'] = {t: {'claims': len(c), 'a marked abstract only with the reordered list': sum(hit('reordered', q) and not hit(a, q) for q in c), 'only without it': sum(hit(a, q) and not hit('reordered', q) for q in c), 'in both': sum(hit(a, q) and hit('reordered', q) for q in c), 'in both, and more of them with the reordered list': sum(hit(a, q) and n('reordered', q) > n(a, q) for q in c), 'in neither': sum(not hit(a, q) and not hit('reordered', q) for q in c), 'the same three abstracts in another order': sum(set(ids[a](q)) == set(ids['reordered'](q)) for q in c), 'supported': sum(q in sup for q in c)} for t, c in (('gained', g), ('lost', l))}
json.dump(res, open(f'{H}/answers_reordered.json', 'w'), indent=1); print(json.dumps(res, indent=1))
