"""A rough time, run apart from measure.py: one forward pass of the small GPT (8 texts of 64 characters, no slopes, 4 threads), float32 against 8-bit weights.
usage: python -B rough.py   writes rough.json. Medians of 60 passes taken in turn, three times over; the load of the computer is noted."""
import copy, json, os, statistics as st, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/code', os.path.normpath(H + '/../../../src/model')]
import torch, torch.nn as nn
from int8weight import to_int8
from model import GPTConfig, get_batch, make_model
torch.set_num_threads(4); cfg = GPTConfig(); large = make_model(cfg); x, y = get_batch(cfg, 0); eight = copy.deepcopy(large)
for b in eight.blocks:
    for layer in (b.attn.qkv, b.attn.proj, b.mlp.fc, b.mlp.proj): to_int8(layer)
def ratio(a, b, n):
    A, B = [], []
    with torch.no_grad():
        for i in range(n + 10):
            for f, L in ((a, A), (b, B)): t = time.perf_counter(); f(); L.append(time.perf_counter() - t)
    return [round(1e3 * st.median(A[10:]), 3), round(1e3 * st.median(B[10:]), 3), round(st.median(B[10:]) / st.median(A[10:]), 2)]
one = nn.Linear(256, 1024); one8 = copy.deepcopy(one); to_int8(one8); R = {'torch': torch.__version__, 'load before': os.getloadavg(), 'GPT forward, ms, ms, ratio': [ratio(lambda: large(x, y), lambda: eight(x, y), 60) for _ in range(3)]}
for rows in (1, 512): z = torch.randn(rows, 256); R[f'layer 256 to 1024, {rows} rows'] = [ratio(lambda: one(z), lambda: one8(z), 300) for _ in range(3)]
json.dump(R, open(H + '/rough.json', 'w'), indent=1); print(json.dumps(R))
