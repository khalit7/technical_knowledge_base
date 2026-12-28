"""Section 7's loop: all numbers 100 turns, then 16,384 of 16,777,216 at random places 10,000. CUDA C++ as in turns.cu, CUDA C++ that holds finished numbers still, and Triton. usage: python loops.py <libloops18.so>"""
import ctypes, os, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
import torch, triton
from kit import card_ms, address as A
from kernels18 import follow
L = ctypes.CDLL(sys.argv[1]); n = 1 << 24; torch.manual_seed(0); x = torch.rand(n, device='cuda'); y = torch.empty_like(x); z = torch.empty_like(x)
slow = torch.full((n,), 100, dtype=torch.int32, device='cuda'); slow[torch.randperm(n, device='cuda')[:n // 1024]] = 10000
print('share of tiles with a slow one |', ' | '.join(f'{t}: {(slow.view(-1, t) > 100).any(1).double().mean().item():.4f}' for t in (32, 256, 1024)))
for name, t in (('all 100', torch.full_like(slow, 100)), ('1 in 1024 has 10000', slow)):
    L.run_turns(A(x), A(z), A(t), n, 256)
    J = {f'CUDA, {b}': (lambda b=b: L.run_turns(A(x), A(y), A(t), n, b)) for b in (256, 32)} | {'CUDA, held, 32': lambda: L.run_turns_held(A(x), A(y), A(t), n, 32)}
    J |= {f'Triton, tile {q}, {w} warps': (lambda q=q, w=w: follow[(triton.cdiv(n, q),)](x, y, t, n, TILE=q, num_warps=w)) for q, w in ((32, 1), (256, 4), (1024, 4))}
    for k, f in J.items(): y.fill_(7); f(); e = (y - z).abs().max().item(); print(f'turns, {name} | {k} | {card_ms(f) * 1e3:.2f} | off {e}', flush=True)
