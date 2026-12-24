"""Time to turn one claim into a vector with MiniLM on one CPU thread (section 1), 100 test claims, three passes. Writes out/encode_time.json.   usage: python -B encode_time.py"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../src/world')
import ragw as W, torch
torch.set_num_threads(1); m = W.encoder('minilm', 'cpu'); s = W.scifact(); q = [s.claims[c] for c in s.test[:100]]; W.encode(m, q[:5]); r = []
for _ in range(3): t = time.perf_counter(); [W.encode(m, [x]) for x in q]; r.append(round((time.perf_counter() - t) * 10, 2))
json.dump(dict(claims=100, threads=1, ms_each=sorted(r)), open(f'{HERE}/out/encode_time.json', 'w')); print(r)
