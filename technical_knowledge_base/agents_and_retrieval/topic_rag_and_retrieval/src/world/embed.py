"""Step 3. Vectors of SciFact (all abstracts, all claims) and NFCorpus (all documents, the test questions) with the three embedders, float32, length 1, into $RAGW/emb/<set>/<name>.
GPU, about 3 minutes, under the lock: KB_SCRATCH=~/kb_data/inference/scratch sh lock.sh acquire gpu1 <you> && { CUDA_VISIBLE_DEVICES=1 $P embed.py; sh lock.sh release gpu1 <you>; }"""
import json, os, time, numpy as np, torch, ragw as W
torch.set_num_threads(4); log = {}
for name in W.EMBEDDERS:
    m = W.encoder(name, 'cuda')
    for s in (W.scifact(), W.nfcorpus()):
        d = W.path('emb', s.name, name); os.makedirs(d, exist_ok=True); qs = s.test + (s.train if s.name == 'scifact' else [])
        for which, ids, texts, pre in (('docs', list(s.texts), list(s.texts.values()), ''), ('claims', qs, [s.claims[q] for q in qs], W.prefix(name, s.name))):
            n = [len(x) for x in m.tokenizer([pre + t for t in texts])['input_ids']]; t = time.time(); X = W.encode(m, texts, pre, 32 if name == 'qwen3' else 128); t = time.time() - t
            assert X.shape == (len(ids), W.EMBEDDERS[name]['dim']) and np.allclose((X ** 2).sum(1), 1, atol=1e-4)
            np.save(f'{d}/{which}.npy', X); json.dump(ids, open(f'{d}/{which}_ids.json', 'w'))
            log[f'{s.name}/{name}/{which}'] = {'rows': len(ids), 'dim': X.shape[1], 'median tokens': int(np.median(n)), 'cut at the limit': int(sum(x > m.max_seq_length for x in n)), 'seconds, one run, RTX 5090, rough': round(t, 1)}; print(s.name, name, which, log[f'{s.name}/{name}/{which}'], flush=True)
    del m; torch.cuda.empty_cache()
W.write('embed', log)
