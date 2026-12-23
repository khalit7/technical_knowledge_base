"""Vectors for lesson 17, on the CPU. Writes $DATA: vectors.npy, texts.json (100,000 paragraphs), questions.npy, questions.json, small.json (the six messages and two searches), other.npy (questions by another model).
The 100,000 paragraphs are the first rows of the retrieval course's random sample of 1,000,000 Wikipedia openings (BEIR's HotpotQA corpus, CC BY-SA 4.0; topic_rag_and_retrieval/vector_indexes/src/large/prepare.py)
with the vectors made there by the same model; this script embeds 200 of them again and checks that they agree.
Run with a Python that has torch and sentence-transformers:  python -B embed.py"""
import json, os
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ['HF_HUB_OFFLINE'] = '1'
import numpy as np, pandas as pd, torch
from sentence_transformers import SentenceTransformer
torch.set_num_threads(8); L = os.path.expanduser('~/kb_data/rag/l5/'); O = os.path.expanduser('~/kb_data/db/lesson17/'); HUB = os.path.expanduser('~/.cache/huggingface/hub/'); N = 100_000
os.makedirs(O, exist_ok=True)
load = lambda repo, rev: SentenceTransformer(f'{HUB}models--{repo.replace("/", "--")}/snapshots/{rev}', device='cpu')
mini = load('sentence-transformers/all-MiniLM-L6-v2', '1110a243fdf4706b3f48f1d95db1a4f5529b4d41')
s = pd.read_parquet(L + 'sample.parquet').iloc[:N]; T = (s['title'].fillna('') + ' ' + s['text'].fillna('')).str.strip().tolist(); I = s['_id'].tolist()
X = np.array(np.memmap(L + 'docs.f32', np.float32, 'r', shape=(1_000_000, 384))[:N]); c = (X[:200] * mini.encode(T[:200], normalize_embeddings=True)).sum(1); assert c.min() > .9999, c.min()
q = json.load(open(L + 'queries.json')); Q = np.fromfile(L + 'queries.f32', np.float32).reshape(-1, 384); row = {d: i + 1 for i, d in enumerate(I)}
np.save(O + 'vectors.npy', X); json.dump(T, open(O + 'texts.json', 'w')); np.save(O + 'questions.npy', Q)
json.dump([{'q': t, 'rel': [row[d] for d in q['rel'][a] if d in row]} for a, t in zip(q['queries'], q['text'])], open(O + 'questions.json', 'w'))
M = [[5, 3, 'How do I say good morning and good night in Welsh?'], [7, 2, 'Can I get my money back?'], [8, 2, 'Yes. A refund takes about five days.'], [9, 1, 'The payment page shows error E4012.'],
     [10, 1, 'Refunds for error E4012 are sent automatically.'], [11, 4, 'What does error E4021 mean?']]
S = ['refund', 'error E4012']; E = mini.encode([m[2] for m in M] + S, normalize_embeddings=True).tolist()
json.dump({'messages': [m + [e] for m, e in zip(M, E)], 'searches': dict(zip(S, E[6:]))}, open(O + 'small.json', 'w'))
bge = load('BAAI/bge-small-en-v1.5', '5c38ec7c405ec4b44b94cc5a9bb96e735b38267a'); np.save(O + 'other.npy', bge.encode(q['text'][:500], normalize_embeddings=True))
print('agreement of the 200 vectors made again: smallest cosine', round(float(c.min()), 6))
