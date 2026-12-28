"""What the compiler wrote: counts of lines in the PTX of the page's kernels, and what the program of a kernel looks like. No times."""
import os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H)
import torch, triton
from kernels18 import square, softmax, softmax_rows, matmul
D = 'cuda'; x = torch.randn(1024, 64, device=D); y = torch.empty_like(x); a, b = torch.randn(512, 256, device=D), torch.randn(256, 1024, device=D); c = torch.empty(512, 1024, device=D); f1 = x.view(-1)
W = {'shuffles': r'\bshfl\.', 'barriers': r'\bbar\.sync', 'tensor-core products': r'\bmma\.sync', 'reads of shared memory': r'\b(?:ld\.shared|ldmatrix)', 'reads of device memory': r'\bld\.global', 'copies from device to shared memory': r'\bcp\.async\.c[ga]\.shared', 'writes to device memory': r'\bst\.global', 'multiply and add': r'\bfma\.rn\.f32', 'lines': r'\n'}
K = {'square, tile of 256': square[(256,)](f1, y.view(-1), 65536, TILE=256), 'softmax, 1 row of 64': softmax[(1024,)](x, y, 64, COLS=64), 'softmax, 8 rows of 64': softmax_rows[(128,)](x, y, 1024, 64, ROWS=8, COLS=64),
     'matmul, float16': matmul[(8, 16)](a.half(), b.half(), c.half(), 512, 256, 1024, R=64, K=32, C=64, HOW=None), 'matmul, float32': matmul[(8, 16)](a, b, c, 512, 256, 1024, R=64, K=32, C=64, HOW=None), 'matmul, float32 "ieee"': matmul[(8, 16)](a, b, c, 512, 256, 1024, R=64, K=32, C=64, HOW='ieee')}
for n, k in K.items():
    p = k.asm['ptx']; print(f'{n} | threads in a program {k.metadata.num_warps * 32} | bytes of shared memory {k.metadata.shared} | registers {k.n_regs} | spilled {k.n_spills} | ' + ' | '.join(f'{w} {len(re.findall(r, p))}' for w, r in W.items()))
    open(f"{os.environ['BUILD']}/{re.sub(r'[^a-z0-9]+', '_', n)}.ptx", 'w').write(p); open(f"{os.environ['BUILD']}/{re.sub(r'[^a-z0-9]+', '_', n)}.ttgir", 'w').write(k.asm['ttgir']); open(f"{os.environ['BUILD']}/{re.sub(r'[^a-z0-9]+', '_', n)}.cubin", 'wb').write(k.asm['cubin'])
    for l in dict.fromkeys(re.findall(r'^\s*((?:@\S+\s+)?(?:shfl|bar\.sync|mma\.sync|cp\.async\.c)[^\n]*)', p, re.M)): 
        if '|' and l.split()[0].split('.')[0] not in locals().setdefault('seen', {}).setdefault(n, set()): seen[n].add(l.split()[0].split('.')[0]); print('   ', l)
