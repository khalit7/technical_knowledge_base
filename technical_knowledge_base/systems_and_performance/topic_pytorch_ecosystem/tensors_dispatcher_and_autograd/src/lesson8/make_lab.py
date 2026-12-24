"""PyTorch's answer for every pair of operations in "Try it": lab.json, compared with the page by check_lab.mjs."""
import itertools, json, os, re, torch
H = os.path.dirname(os.path.abspath(__file__)); assert torch.__version__.startswith('2.16.0')
src = open(H + '/../parts/52_js_sv_lab.js').read(); block = src.split('const OPS={')[1].split('\n  };')[0]
OPS = re.findall(r"(?m)^    '([^']+)':", block); assert len(OPS) == 12, OPS
key = lambda t: t.untyped_storage().data_ptr()


def one(grid, t, op):
    try: r = eval('t' + op, {'t': t, 'torch': torch})
    except (RuntimeError, IndexError) as e: return None, {'error': type(e).__name__ + ': ' + str(e).split('\n')[0]}
    pos = [(r[i].data_ptr() - key(r)) // 4 for i in itertools.product(*map(range, r.shape))]
    return r, {'shape': list(r.shape), 'stride': list(r.stride()), 'offset': r.storage_offset(), 'pos': pos, 'v': r.reshape(-1).tolist(), 'contiguous': r.is_contiguous(), 'shares': key(r) == key(grid), 'store': torch.tensor([]).new(r.untyped_storage()).tolist()}


out = {}
for a in OPS:
    g = torch.tensor([[10., 20., 30.], [40., 50., 60.]]); r, d = one(g, g, a); out[a] = {'': d}
    if r is not None:
        for b in OPS: out[a][b] = one(g, r, b)[1]
json.dump(out, open(H + '/lab.json', 'w')); print(len(OPS), 'operations,', sum(len(v) for v in out.values()), 'cases')
