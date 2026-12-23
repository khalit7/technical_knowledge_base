"""No server. (1) How near is the 5,154-times message "The money is on its way back to you." to the search "refund"? (2) Question 64 of example.py: the true places, among all 100,000 passages, of Emma's ten nearest (exact, from the vectors), for the drawing of section 7. Run with the Python of embed.py. Writes l17.json, part 'places'."""
import json, os
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ['HF_HUB_OFFLINE'] = '1'
import numpy as np
from sentence_transformers import SentenceTransformer
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.expanduser('~/kb_data/db/lesson17/')
m = SentenceTransformer(os.path.expanduser('~/.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots/1110a243fdf4706b3f48f1d95db1a4f5529b4d41'), device='cpu')
a, b = m.encode(['refund', 'The money is on its way back to you.'], normalize_embeddings=True); X = np.load(DATA + 'vectors.npy'); q = np.load(DATA + 'questions.npy')[64]
own = np.array([1] * 1000 + [2] * 10000 + [3 + i for i in range(890) for _ in range(100)]); np.random.default_rng(17).shuffle(own)
o = np.argsort(-(X @ q), kind='stable'); mine = {u: (np.nonzero(own[o] == u)[0][:10] + 1).tolist() for u in (1, 2, 3)}
R = {'refund, on its way back': round(1 - float(a @ b), 3), 'places of the ten nearest, by user': mine, 'first 5 numbers of "refund"': [round(float(x), 3) for x in a[:5]]}
f = HERE + '/l17.json'; d = json.load(open(f)); d['places'] = R; json.dump(d, open(f, 'w'), indent=1, ensure_ascii=False); print(R)
