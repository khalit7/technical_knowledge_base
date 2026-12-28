"""Times for the Config explorer: every sm_120 configuration of the tab (parts/22_js_data.js: tutorial 03's and the two sweeps), 4,096 cubed, float16, with the page's old kernel (src/code/kernels_tg.py). One start."""
import json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path[:0] = [H + '/../code', H + '/../../../src/world']
import torch, triton
from kernels_tg import matmul
from kit import card_ms
S = [json.loads(m) for m in re.findall(r'\{"k":"mm[^{}]*"t":"sm_120"[^{}]*\{[^{}]*\}[^{}]*\}', open(H + '/../parts/22_js_data.js').read())]
n = 4096; torch.manual_seed(0); a, b = (torch.rand(n, n, device='cuda').half() for _ in 'ab'); c = torch.empty_like(a); print(f'torch.matmul | {card_ms(lambda: a @ b):.3f}', flush=True)
for r in S:
    x = r['cx']; g = (triton.cdiv(n, x['BM']) * triton.cdiv(n, x['BN']),)
    try: t = f"{card_ms(lambda: matmul[g](a, b, c, n, n, n, n, 1, n, 1, n, 1, BM=x['BM'], BN=x['BN'], BK=x['BK'], GROUP_M=x['GROUP_M'], num_warps=r['nw'], num_stages=r['ns'])):.3f}"
    except Exception as e: t = f'{type(e).__name__} {e}'
    print(r['k'], '|', t, flush=True)
