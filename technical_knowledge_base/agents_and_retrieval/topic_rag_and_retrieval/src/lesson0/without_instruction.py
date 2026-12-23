"""Is it the passages or the instruction that makes wren abstain? The 300 test claims with BM25's top 3, as in ../world/answers.py, without the sentence "Bear in mind that your response should be strictly based on the
following three passages:". The rest of the prompt stays, also "supported or contradicted by the passages?" and "Unable to answer based on given passages". GPU, as training_claims.py. Writes $RAGW/gen/wren_no_instruction.json."""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../world')
import torch, ragw as W
torch.set_num_threads(4); s = W.scifact(); G = json.load(open(W.path('gen', 'wren.json')))['answers']; CUT = 'Bear in mind that your response should be strictly based on the following three passages:\n'; P = []
for q in s.test:
    p = W.prompt(s.claims[q], [(s.docs[d]['title'], s.docs[d]['text']) for d in G[q]['bm25']['ids']], 3); assert p.count(CUT) == 1; P.append(p.replace(CUT, '\n'))
w = W.Wren(); out = {}
for how, ps in (('bm25, no instruction', P),): out[how] = dict(zip(s.test, w.answer(ps, log=False)))
json.dump({'example prompt': P[0], 'answers': out}, open(W.path('gen', 'wren_no_instruction.json'), 'w'), ensure_ascii=False); print('written')
