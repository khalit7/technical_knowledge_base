"""Step 8. The tiny world: 8 single sentences of real SciFact abstracts and 3 real test claims, everything small enough to work by hand.
Without arguments: works out words, BM25, ranks, fusion and metrics (and takes cosines, reranker scores and wren's answers from out/tiny_models.json), writes out/tiny.json and world_data.js.
With "models" (GPU, 1 minute, under the lock, see embed.py): runs the three embedders and two rerankers on the CPU and wren on the GPU, writes out/tiny_models.json (and the vectors, out/tiny_vectors.json)."""
import json, math, sys, numpy as np, ragw as W
# name: (abstract, sentence of the abstract counted from 0, section label dropped from its start, what it is about, in our words)
PASSAGES = {
 'jail': ('13900610', 8, '', 'self-harm in prisons, women against men'), 'needs': ('20491205', 3, '', 'what prisoners need'), 'men': ('9976969', 6, '', 'suicide, men against women'),
 'newborn': ('27123743', 3, '', 'weight at birth and breast cancer'), 'placenta': ('37480103', 12, 'CONCLUSIONS ', "the mother's risk, not the baby's"), 'menopause': ('25973484', 2, '', 'body weight, not weight at birth'),
 'twins': ('27393799', 8, '', 'genes and body weight'), 'gut': ('52805891', 0, '', 'the bacteria of the gut')}
CLAIMS = {'self-harm': ('1270', ['jail']), 'birth-weight': ('1379', ['newborn']), 'obesity': ('873', ['twins'])}
s = W.scifact(); P, C = {}, {}
for n, (d, i, drop, about) in PASSAGES.items():
    t = s.sentences[d][i].strip(); assert t.startswith(drop); t = t[len(drop):]; assert t in ' '.join(s.docs[d]['text'].split()) or t in s.docs[d]['text'], n
    P[n] = {'abstract': d, 'sentence': i, 'title': s.docs[d]['title'], 'about': about, 'text': t}
for n, (q, marked) in CLAIMS.items():
    C[n] = {'claim': q, 'text': s.claims[q], 'label': s.label(q), 'marked': marked}
    for m in marked: assert any(P[m]['sentence'] in e['sentences'] for e in s.evidence[q][P[m]['abstract']]), (n, m)                                    # the sentence shown is one the annotators marked as evidence
    assert not {p for p in P if P[p]['abstract'] in s.rel[q]} - set(marked), n                                                                         # and no other passage's abstract is marked for this claim
TEXTS = {n: p['text'] for n, p in P.items()}
def models():
    import torch; torch.set_num_threads(4); out, vec = {'cosine': {}, 'passage to passage, minilm': None, 'reranker': {}, 'wren': {}}, {}
    for e in W.EMBEDDERS:
        m = W.encoder(e); X = W.encode(m, TEXTS.values()); Q = W.encode(m, [c['text'] for c in C.values()], W.prefix(e)); out['cosine'][e] = {c: {p: round(float(q @ x), 4) for p, x in zip(P, X)} for c, q in zip(C, Q)}
        if e == 'minilm':
            A = np.concatenate([X, Q]); names = list(P) + list(C); vec = {n: [round(float(v), 6) for v in a] for n, a in zip(names, A)}; out['passage to passage, minilm'] = {a: {b: round(float(x @ y), 4) for b, y in zip(P, X)} for a, x in zip(P, X)}
            U, S, _ = np.linalg.svd(A - A.mean(0), full_matrices=False); Y = U[:, :3] * S[:3]; Y *= np.where(np.abs(Y).max(0) == Y.max(0), 1, -1)                     # each axis: its longest arm points to plus
            out['projection'] = {'how': 'the 11 MiniLM vectors, mean taken off, onto their first three principal directions; for drawing only', 'share of the variance': [round(float(v), 4) for v in S[:3] ** 2 / (S ** 2).sum()], 'points': {n: [round(float(v), 4) for v in y] for n, y in zip(names, Y)}}
    from sentence_transformers import CrossEncoder
    ce = CrossEncoder(W.snapshot(**W.RERANKERS['ce-minilm']), device='cpu', activation_fn=torch.nn.Identity()); out['reranker']['ce-minilm'] = {c: {p: round(float(v), 3) for p, v in zip(P, ce.predict([(C[c]['text'], t) for t in TEXTS.values()]))} for c in C}
    del ce; from transformers import AutoModelForCausalLM, AutoTokenizer; import rerank_qwen as R; rr = R.Reranker('cuda', torch.float32); v = rr.score([(C[c]['text'], t) for c in C for t in TEXTS.values()]); out['reranker']['qwen3-rr'] = {c: {p: round(v[i * len(P) + j], 3) for j, p in enumerate(P)} for i, c in enumerate(C)}; del rr; torch.cuda.empty_cache()
    w = W.Wren(); bm = W.BM25(TEXTS)
    for c in C:                                                                                                                                          # one prompt at a time: no padding, so the answers do not depend on a batch
        top = {'memory': None, 'words': [d for d, _ in bm.search(C[c]['text'], 3)], 'meaning': sorted(P, key=lambda p: -out['cosine']['minilm'][c][p])[:3]}
        out['wren'][c] = {k: {'passages': ids or [], **w.answer([W.prompt(C[c]['text'], [(P[i]['title'].rstrip('.'), P[i]['text']) for i in ids] if ids else None)], log=False)[0]} for k, ids in top.items()}
    W.write('tiny_models', out); W.write('tiny_vectors', vec)
def by_hand():
    M = json.load(open(f'{W.HERE}/out/tiny_models.json')); bm = W.BM25(TEXTS); names = list(P); word = {j: t for t, j in bm.vocab.items()}; T = bm.tf.toarray(); r4 = lambda x: round(float(x), 4)
    out = {'N': bm.N, 'k1': bm.k1, 'b': bm.b, 'average length': bm.avg, 'length': dict(zip(names, bm.len)), 'words': {n: W.words(t) for n, t in TEXTS.items()}, 'claims': {}}
    for c, v in C.items():
        ws = W.words(v['text']); parts = {n: {t: r4(bm.W[i, bm.vocab[t]]) for t in dict.fromkeys(ws) if t in bm.vocab and T[i, bm.vocab[t]]} for i, n in enumerate(names)}
        rank = {'bm25': [[d, r4(x)] for d, x in bm.search(v['text'], 8)]}; rank['minilm'] = sorted(([p, x] for p, x in M['cosine']['minilm'][c].items()), key=lambda x: -x[1])
        rank['rrf'] = [[d, round(x, 6)] for d, x in W.rrf([[d for d, _ in rank['bm25']], [d for d, _ in rank['minilm']]])]
        for k, x in M['reranker'].items(): rank[k] = sorted(([p, y] for p, y in x[c].items()), key=lambda x: -x[1])
        out['claims'][c] = {'words': ws, 'in the collection': {t: {'df': int(bm.df[bm.vocab[t]]), 'idf': r4(bm.idf[bm.vocab[t]])} if t in bm.vocab else {'df': 0} for t in dict.fromkeys(ws)}, 'bm25 parts': {n: p for n, p in parts.items() if p}, 'ranking': rank,
                            'metrics': {k: {a: r4(b) for a, b in W.one([d for d, _ in l], {m: 1 for m in v['marked']}, (1, 3)).items()} for k, l in rank.items()}}
    W.write('tiny', out)
    data = {'passages': P, 'claims': C, 'cosine': M['cosine'], 'between': M['passage to passage, minilm'], 'reranker': M['reranker'], 'projection': M['projection'], 'wren': M['wren'], 'vectorStart': {n: v[:8] for n, v in json.load(open(f'{W.HERE}/out/tiny_vectors.json')).items()}}
    open(f'{W.HERE}/world_data.js', 'w').write('// Written by tiny.py. The tiny world: 8 sentences of real abstracts, 3 real claims; cosines, reranker scores and answers as the models gave them.\n(typeof window!=="undefined"?window:globalThis).RGW_DATA=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';\n')
    for c, v in out['claims'].items(): print(c, {k: [(d, round(x, 3)) for d, x in l[:4]] for k, l in v['ranking'].items()})
if __name__ == '__main__': models() if sys.argv[1:] == ['models'] else None; by_hand()
