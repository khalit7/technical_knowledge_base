"""Part F (CPU): how many tokens a hosted reranker and a hosted embedding model would bill for one request of wren, by Voyage's rule (claim tokens x documents + document tokens), counted with wren's own tokenizer. Writes out/tokens.json"""
from common import *
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(W.snapshot(*W.GENERATOR)); n = lambda x: len(tok(x)['input_ids']); S = Search(); c, r = [], []
for q in s.test: l = S(s.claims[q])[0][:10]; a = n(s.claims[q]); c.append(a); r.append(10 * a + sum(n(s.texts[d]) for d in l))
write('tokens', {'claim, mean': round(float(np.mean(c)), 1), 'reranker, mean': round(float(np.mean(r)), 1)}); print(np.mean(c), np.mean(r))
