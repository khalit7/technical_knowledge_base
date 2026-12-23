"""Lesson 11, step 0: the dense retriever, sentence-transformers/all-MiniLM-L6-v2 (Apache 2.0), as sentence-transformers
runs it (mean pooling over tokens, 256-token limit, unit-length rows, cosine), written with plain transformers.
Encodes title + text of the 5,183 SciFact abstracts and the 300 test claims on CPU (4 threads) and writes each claim's
top 1,000 (for fusion) to $L11/runs/dense_minilm.json.
Usage: nice -n 15 ~/kb_data/inference/venv/bin/python dense.py"""
import json, os, torch, numpy as np
from transformers import AutoTokenizer, AutoModel
torch.set_num_threads(4)
L11 = os.path.expanduser(os.environ.get('L11', '~/kb_data/evaluation/l11'))
B = f'{L11}/data/beir/scifact'
M = 'sentence-transformers/all-MiniLM-L6-v2'
tok = AutoTokenizer.from_pretrained(M, cache_dir=f'{L11}/hf'); m = AutoModel.from_pretrained(M, cache_dir=f'{L11}/hf').eval()
def enc(texts, bs=64):
    out = []
    for i in range(0, len(texts), bs):
        x = tok(texts[i:i + bs], padding=True, truncation=True, max_length=256, return_tensors='pt')
        with torch.no_grad(): h = m(**x).last_hidden_state
        a = x['attention_mask'].unsqueeze(-1).float(); e = (h * a).sum(1) / a.sum(1).clamp(min=1e-9)
        out.append(torch.nn.functional.normalize(e, dim=-1).numpy())
    return np.concatenate(out)
C = [json.loads(l) for l in open(f'{B}/corpus.jsonl')]
Q = {}
for l in open(f'{B}/queries.jsonl'):
    q = json.loads(l); Q[q['_id']] = q['text']
qids = sorted({l.split('\t')[0] for i, l in enumerate(open(f'{B}/qrels/test.tsv')) if i > 0}, key=int)
E = enc([((d.get('title') or '') + ' ' + d['text']).strip() for d in C]); QE = enc([Q[q] for q in qids])
S = QE @ E.T
os.makedirs(f'{L11}/runs', exist_ok=True)
json.dump({q: [C[j]['_id'] for j in np.argsort(-S[i], kind='stable')[:1000]] for i, q in enumerate(qids)}, open(f'{L11}/runs/dense_minilm.json', 'w'))
print('dense done', E.shape)
