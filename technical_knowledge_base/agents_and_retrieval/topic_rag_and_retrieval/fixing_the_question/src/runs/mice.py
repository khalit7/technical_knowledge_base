"""The hand-made conversation of section 2 (we wrote it; wren rewrites and the library is wren's own). `python -B mice.py ask` writes the prompt, `python -B mice.py` searches. Writes out/mice.json"""
from common import *
from ask import FOLLOW
CONTEXT = ['Does eating less slow ageing in monkeys?', 'Yes: rhesus monkeys on caloric restriction had a blood methylation age about 7 years younger than their real age.']; Q = 'And in mice?'
if sys.argv[1:] == ['ask']: prompts('mice', [dict(key='mice', prompt=FOLLOW.format(context='\n'.join('- ' + c for c in CONTEXT), q=Q), max=100)]); sys.exit()
import torch; torch.set_num_threads(4)
s = W.scifact(); bm = W.BM25(s.texts); M = W.encoder('minilm'); did, X = W.vectors('scifact', 'minilm', 'docs'); out = {'context': CONTEXT, 'question': Q, 'lists': {}}
for k, q in (('alone', Q), ('wren', answers('mice')['mice']), ('by us', 'Does eating less slow ageing in mice?')):
    l = [d for d, _ in W.rrf([[d for d, _ in bm.search(q, 1000)], [d for d, _ in W.search(W.encode(M, [q]), X, did, 1000)[0]]], depth=100)][:5]; out['lists'][k] = {'asked': q, 'first five': [[d, s.docs[d]['title']] for d in l]}
write('mice', out); print(json.dumps(out, indent=0))
