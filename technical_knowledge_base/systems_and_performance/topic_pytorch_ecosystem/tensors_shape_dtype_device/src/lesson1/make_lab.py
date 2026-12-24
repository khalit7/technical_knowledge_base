"""PyTorch's answer for every pair of operations in "Try it": lab.json, compared with the page by check_lab.mjs."""
import json, os, re, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); assert torch.__version__.startswith('2.16.0')
src = open(H + '/../parts/52_js_ts_lab.js').read(); block = src.split('const OPS={')[1].split('\n  const one=')[0]
OPS = re.findall(r"'((?:reshape|permute|unsqueeze|squeeze|sum|to)\([^']*\))':", block); assert len(OPS) == 15, OPS


def one(t, op):
    try:
        r = eval('t.' + op, {'t': t, 'torch': torch})
        return r, {'shape': list(r.shape), 'dtype': str(r.dtype).replace('torch.', ''), 'v': r.reshape(-1).tolist(), 'bytes': r.nbytes}
    except (RuntimeError, IndexError) as e:
        return None, {'error': type(e).__name__ + ': ' + str(e).split('\n')[0]}


out = {}
for a in OPS:
    r, d = one(torch.tensor([[10., 20., 30.], [40., 50., 60.]]), a); out[a] = {'': d}
    if r is not None:
        for b in OPS: out[a][b] = one(r, b)[1]
json.dump(out, open(H + '/lab.json', 'w')); print(len(OPS), 'operations,', sum(len(v) for v in out.values()), 'cases')
