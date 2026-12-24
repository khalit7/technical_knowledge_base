"""Vectors of the two new libraries. GPU, about five minutes, under the lock. embed.py hotpot minilm | code minilm | code qwen3"""
import time; from library import *
name, model = sys.argv[1:]; D = passages(name); ids = list(D); import torch; e = W.EMBEDDERS[model]; m = W.encoder(model, 'cuda', torch.float16 if model == 'qwen3' else None); t = [whole(D[i]) for i in ids]
if model == 'qwen3': m.max_seq_length = 512
n = m.tokenizer([x[:4000] for x in t[:3000]]); cut = sum(len(x) > m.max_seq_length for x in n['input_ids']) / 3000; t0 = time.time(); X = W.encode(m, t, batch=64 if model == 'qwen3' else 256); s = time.time() - t0
np.save(f'{BIG}/{name}_{model}.npy', X); json.dump(ids, open(f'{BIG}/{name}_ids.json', 'w')); f = f'{HERE}/out/embed.json'; o = json.load(open(f)) if os.path.exists(f) else {}; o[f'{name} {model}'] = {'texts': len(ids), 'seconds': round(s, 1), 'share cut at the token limit (first 3,000)': round(cut, 3), 'limit': m.max_seq_length}; json.dump(o, open(f, 'w'), indent=1); print(o[f'{name} {model}'], X.shape)
