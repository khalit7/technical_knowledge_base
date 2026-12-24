"""One pair read apart and together (sections 1, 2), small tests of what the scores react to, the printed loop (section 4). CPU, about two minutes. Writes pair.json.
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B pair.py"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [f'{H}/../../../src/world']
import numpy as np, torch, ragw as W, rerank_qwen
torch.set_num_threads(4); s = W.scifact(); Q, D = '1024', '5373138'; claim = s.claims[Q]; sent = s.sentences[D]; r = lambda x, n=4: round(float(x), n); out = {'claim': claim, 'title': s.docs[D]['title'], 'sentences': sent}
from sentence_transformers import CrossEncoder
from transformers import AutoModelForSequenceClassification, AutoTokenizer
md = W.snapshot(**W.RERANKERS['ce-minilm']); ce = CrossEncoder(md, device='cpu', max_length=512, activation_fn=torch.nn.Identity()); small = lambda c, d: float(ce.predict([(c, d)])[0]); L = rerank_qwen.Reranker('cpu', torch.float32); large = lambda c, d: L.score([(c, d)])[0]
# apart: MiniLM, the abstract whole and its sentences alone
e = W.encoder('minilm'); q = W.encode(e, [claim])[0]; ids, X = W.vectors('scifact', 'minilm', 'docs'); sims = X @ q; place = lambda c: int((sims > c + 1e-6).sum()) + 1
whole = float(X[ids.index(D)] @ q); out['MiniLM'] = {'tokens of the abstract': len(e.tokenizer(s.texts[D])['input_ids']), 'whole abstract': [r(whole), place(whole)], 'title and sentences alone': [[t, r(c), place(c)] for t, c in zip([s.docs[D]['title']] + sent, W.encode(e, [s.docs[D]['title']] + sent) @ q)]}
k = max(range(len(sent)), key=lambda i: out['MiniLM']['title and sentences alone'][i + 1][1]); hit = next(i for i, t in enumerate(sent) if 'CTCF anchor regions' in t); less = ' '.join([s.docs[D]['title']] + [t for i, t in enumerate(sent) if i != hit]); out['the sentence'] = sent[hit]
out['the sentence taken out'] = {'cosine': r(W.encode(e, [less])[0] @ q), 'small': [r(small(claim, s.texts[D])), r(small(claim, less))], 'large': [r(large(claim, s.texts[D])), r(large(claim, less))]}
# together: the small reranker's tokens, its last layer's attention from claim to abstract, and its head by hand
tok = AutoTokenizer.from_pretrained(md); m = AutoModelForSequenceClassification.from_pretrained(md, attn_implementation='eager').eval(); x = tok(claim, s.texts[D], truncation='only_second', max_length=512, return_tensors='pt')
with torch.no_grad(): o = m(**x, output_attentions=True); h = m.bert(**x).last_hidden_state[:, 0]; hand = float(m.classifier(torch.tanh(m.bert.pooler.dense(h)))[0, 0])
seg = x['token_type_ids'][0].tolist(); T = tok.convert_ids_to_tokens(x['input_ids'][0].tolist()); qi = [i for i, v in enumerate(seg) if v == 0]; di = [i for i, v in enumerate(seg) if v == 1]; A = o.attentions[-1][0].mean(0).numpy(); tops = []
for i in qi: j = np.argsort(-A[i, di])[:6]; tops.append([[di[a], r(A[i, di[a]])] for a in j] + [r(A[i, di].sum())])
assert abs(hand - small(claim, s.texts[D])) < 1e-3; out['view'] = {'tokens': T, 'segment': seg, 'claim_to_doc_top6': tops, 'layers': m.config.num_hidden_layers, 'heads': m.config.num_attention_heads, 'score': r(hand, 3)}
# the same by whole words: claim words against the words of the sentence that holds the fact (attention summed over a target word's pieces, averaged over a claim word's pieces)
enc = tok(claim, s.texts[D], truncation='only_second', max_length=512, return_offsets_mapping=True); off = enc['offset_mapping']; sid = enc.sequence_ids(); at0 = s.texts[D].index(sent[hit]); at1 = at0 + len(sent[hit])
def spans(text, lo, hi, which):
    out_, pos = [], lo
    for w in text[lo:hi].split(): a = text.index(w, pos); pos = a + len(w); out_.append((w, [i for i, (x0, x1) in enumerate(off) if sid[i] == which and x0 >= a and x1 <= pos and x1 > x0]))
    return out_
cw, dw = spans(claim, 0, len(claim), 0), spans(s.texts[D], at0, at1, 1); assert all(i for _, i in cw + dw); out['words'] = {'claim': [w for w, _ in cw], 'sentence': [w for w, _ in dw], 'attention': [[r(np.mean([sum(A[i, j] for j in js) for i in is_])) for _, js in dw] for _, is_ in cw]}
# the ten of the merged list, both ways
B = W.run('scifact', 'rrf-minilm')[Q]; mi = {d: i for i, (d, _) in enumerate(W.run('scifact', 'minilm')[Q], 1)}; bm = {d: i for i, (d, _) in enumerate(W.run('scifact', 'bm25')[Q], 1)}; sc = {n: {d: v for a, d, v in json.load(open(W.path('rerank', n + '.json'))) if a == Q} for n in ('ce-minilm', 'qwen3-rr')}
row = lambda d: {'id': d, 'title': s.docs[d]['title'], 'marked': d in s.rel[Q], 'words': bm.get(d), 'meaning': mi.get(d), 'small': r(sc['ce-minilm'][d], 2), 'large': r(sc['qwen3-rr'][d], 2), 'cosine': r(X[ids.index(d)] @ q)}
out['merged ten'] = [row(d) for d, _ in B[:10]]; top = [ids[i] for i in np.argsort(-sims)[:9]] + [D]; mc = {d: small(claim, s.texts[d]) for d in top}; out['bi against cross'] = [{'id': d, 'marked': d == D, 'cos': r(sims[ids.index(d)]), 'predict': r(mc[d], 3), 'n_tokens': len(tok(claim, s.texts[d], truncation=True, max_length=512)['input_ids'])} for d in top]
# what the score reacts to: the prison claim and its opposite; two opposite claims about one abstract
P, J = '1270', '13900610'; c = s.claims[P]; sw = c.replace('female', '#').replace('male', 'female').replace('#', 'male'); out['opposites'] = {'prison': {'claims': [c, sw], 'small': [r(small(z, s.texts[J])) for z in (c, sw)], 'large': [r(large(z, s.texts[J])) for z in (c, sw)]}, 'macrolides': {n: {'claim': s.claims[n], 'label': s.label(n), 'small': r(small(s.claims[n], s.texts[list(s.rel[n])[0]])), 'large': r(large(s.claims[n], s.texts[list(s.rel[n])[0]]))} for n in ('742', '743')}}
json.dump(out, open(f'{H}/pair.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps({k: v for k, v in out.items() if k not in ('view',)}, indent=1, ensure_ascii=False))
