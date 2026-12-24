"""The code of section 5, as printed on the page, run on the tiny library; its output is kept in dense.out.
    export OMP_NUM_THREADS=4; ~/kb_data/rag/venv/bin/python -B dense.py > dense.out"""
import json, os
W = os.path.dirname(os.path.abspath(__file__)) + '/../../../src/world'
D = json.loads(open(W + '/world_data.js').read().split('RGW_DATA=')[1].rstrip().rstrip(';'))
passages = {n: p['text'] for n, p in D['passages'].items()}
REV = '1110a243fdf4706b3f48f1d95db1a4f5529b4d41'      # the revision of ragw.EMBEDDERS; the page prints the call without it
# --- on the page: begin
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", revision=REV)

def encode(texts):
    return model.encode(texts, normalize_embeddings=True)

# once, before any claim: one row of 384 numbers per passage
names = list(passages)
stored = encode([passages[n] for n in names])        # 8 rows, 384 columns

def search(claim, k=3):
    q = encode([claim])[0]                           # one run of the network
    scores = stored @ q                              # 8 dot products = 8 cosines
    best = np.argsort(-scores)[:k]                   # highest first, keep k
    return [(names[i], round(float(scores[i]), 3)) for i in best]

print(search("Obesity is determined solely by environmental factors."))
print(search("Women with a higher birth weight are more likely to "
             "develop breast cancer later in life."))
# --- on the page: end
assert stored.shape == (8, 384)
