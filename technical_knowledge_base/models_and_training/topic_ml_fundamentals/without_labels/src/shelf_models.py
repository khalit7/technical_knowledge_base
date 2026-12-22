"""Could a language model on the shelf replace the course's encoder? (Advanced A7.) The last hidden states of three small models, averaged over each message,
scaled to length 1, then k-means with eight groups on three draws of 800 messages; purity against word counts. Writes out/shelf_models.json.
   HF_HUB_OFFLINE=1 HF_HOME=<cache with the three models> CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B src/shelf_models.py"""
import json, os, sys
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../src/world'))
import numpy as np, torch
from exp_words_photos import D, bag, encode, problem_set, tfidf
from sklearn.cluster import KMeans
from transformers import AutoModel, AutoTokenizer
torch.set_num_threads(4); purity = lambda c, y: sum(np.bincount(y[c == j]).max() for j in set(c)) / len(y); O = {}
S = [(s, *problem_set(800, s)) for s in range(3)]; score = lambda V, y, s: round(float(purity(KMeans(8, n_init=10, random_state=s).fit(V).labels_, y)), 4)
for s, P, y in S: B = bag(encode([p['a'] for p in P]), D); O.setdefault('word counts', []).append(score(tfidf(B)(B), y, s))
for name in ('HuggingFaceTB/SmolLM2-135M', 'openai-community/gpt2', 'Qwen/Qwen2.5-0.5B'):
    tok = AutoTokenizer.from_pretrained(name); m = AutoModel.from_pretrained(name, dtype=torch.float32).eval(); tok.pad_token = tok.pad_token or tok.eos_token
    for s, P, y in S:
        T = [p['a'] for p in P]; U = sorted(set(T)); e = tok(U, return_tensors='pt', padding=True); k = e['attention_mask'][..., None].float()
        with torch.no_grad(): v = ((m(**e).last_hidden_state * k).sum(1) / k.sum(1)).numpy()
        V = np.array([v[U.index(t)] for t in T]); O.setdefault(name, []).append(score(V / np.linalg.norm(V, axis=1, keepdims=True), y, s))
json.dump(O, open(os.path.join(H, 'out/shelf_models.json'), 'w'), indent=1); print(O)
