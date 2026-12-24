"""The lesson's worked examples, on the processor (PLAN.md: chosen by looking). OMP_NUM_THREADS=4 HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B tiny.py      writes tiny.json"""
import json, numpy as np, enc, ragw as W
s = W.scifact(); m = enc.load('small'); out = {}; r3 = lambda x: round(float(x), 5)
def table(claim, text):
    q, d = (np.asarray(x[0], np.float32) for x in (m.encode_query([claim]), m.encode_document([text]))); return q @ d.T, enc.pieces(m, claim, True)[1], enc.pieces(m, text, False)[1]
# by hand: a claim and two abstract sentences of the course's tiny library (SciFact, shortened there)
C = 'The risk of male prisoners harming themselves is ten times that of female prisoners.'; T = {'jail': 'Self-harm rates were more than ten times higher in female prisoners than in male inmates.', 'needs': 'Women prisoners and older prisoners have needs which are distinct from other prisoners.'}; out['hand'] = {}
for k, t in T.items(): S, a, b = table(C, t); out['hand'][k] = {'claim': a, 'text': b, 'table': [[r3(x) for x in r] for r in S], 'best': [[int(r.argmax()), r3(r.max())] for r in S], 'score': r3(S.max(1).sum()), 'rows': len(a), 'blank rows': a.count('[MASK]')}
# the two real claims of the opening, each with one marked abstract
for name, c, d in (('ctcf', '1024', '5373138'), ('birth', '1379', '27123743')):
    S, a, b = table(s.claims[c], s.texts[d]); near = lambda j: b[max(0, j - 3):j + 4]
    out[name] = {'claim text': s.claims[c], 'title': s.docs[d]['title'], 'text tokens': len(b), 'claim': a, 'best': [[b[r.argmax()], int(r.argmax()), r3(r.max()), near(int(r.argmax()))] for r in S], 'score': r3(S.max(1).sum()), 'blank rows give': r3(sum(r.max() for r, x in zip(S, a) if x == '[MASK]'))}
# the sparse kind without a query model: one real abstract, the birth weight claim, and four short sentences of our own
from sentence_transformers import util
m2 = enc.load('splade-doc'); tok = m2.tokenizer; dec = lambda t: [(w, float(v)) for w, v in m2.decode(m2.encode_document(t))]; t = s.texts['27123743']; have = set(tok.tokenize(t)); D = dec(t); q = [(w, float(v)) for w, v in m2.decode(m2.encode_query(s.claims['1379']))]; dd = dict(D)
out['sparse'] = {'weights': [[w, r3(v), w in have] for w, v in D], 'not zero': len(D), 'not in the text': sum(w not in have for w, _ in D), 'share of the weight': r3(sum(v for w, v in D if w not in have) / sum(v for _, v in D)), 'claim': [[w, r3(v), r3(dd.get(w, 0)), r3(v * dd.get(w, 0))] for w, v in q], 'score': r3(sum(v * dd.get(w, 0) for w, v in q))}
out['short'] = {x: [[w, r3(v), w in set(tok.tokenize(x))] for w, v in dec(x)[:14]] for x in ('The drug was given to newborns.', 'The infants were small at birth.')}
# how often is the best match of a claim's word another word? The 300 claims, each marked abstract; words with a letter, not among the commonest little ones
little = set('a an the of in on to is are was were be been by for with and or as at from that this these those it its than not no do does can may which who into their has have had between'.split()); z = {}
for w in ('docs', 'claims'): f = np.load(f'{enc.OUT}/scifact_small_{w}.npz'); z[w] = (f['vectors'].astype(np.float32), f['start'], m.tokenizer.convert_ids_to_tokens(f['tokens'].tolist()), json.load(open(f'{enc.OUT}/scifact_{w}_ids.json')))
(V, a, dt, di), (Q, b, qt, qi) = z['docs'], z['claims']; at = {x: i for i, x in enumerate(di)}; n = same = other_there = 0; stem = W.stem; examples = {}
for i, c in enumerate(qi):
    if c not in s.rel or i >= 300: continue
    for d in s.rel[c]:
        x = V[a[at[d]]:a[at[d] + 1]]; tt = dt[a[at[d]]:a[at[d] + 1]]; S = Q[b[i]:b[i + 1]] @ x.T; stems = {stem(y.replace('##', '')) for y in tt}
        for r, y in zip(S, qt[b[i]:b[i + 1]]):
            if y[0] == '[' or y.startswith('##') or not any(ch.isalpha() for ch in y) or y in little or len(y) < 3: continue
            g = tt[int(r.argmax())]; n += 1
            if stem(g.replace('##', '')) == stem(y): same += 1
            else: other_there += stem(y) in stems; examples[f'{y} > {g}'] = max(examples.get(f'{y} > {g}', 0), r3(r.max()))
out['best match'] = {'claim words looked at': n, 'same word (after stemming)': same, 'another word': n - same, 'of these, the same word was in the abstract too': other_there, 'examples': sorted(((k, v) for k, v in examples.items() if '[' not in k), key=lambda x: -x[1])[:120]}
json.dump(out, open(f'{enc.H}/tiny.json', 'w'), ensure_ascii=False)
