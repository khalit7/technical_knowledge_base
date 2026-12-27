# counters: dram__bytes_op_read.sum,dram__bytes_op_write.sum,smsp__inst_executed.sum
"""Lesson 16: attention plain, online (attention.cu) and PyTorch's, on the GPT's own shapes and on longer texts."""
import os, sys
sys.path.insert(0, os.environ['WORLD'])
import torch, torch.nn.functional as F
from torch.nn.attention import SDPBackend, sdpa_kernel
from kit import *
lib = library('attention')
ok = lambda e: e == 0 or sys.exit(f'launch failed: {e}')
def plain(q, k, v, table, out): ok(lib.attention_plain(address(q), address(k), address(v), address(table), address(out), q.shape[0], q.shape[1], stream()))
def online(q, k, v, out): ok(lib.attention_online(address(q), address(k), address(v), address(out), q.shape[0], q.shape[1], stream()))

for heads, T, what in ((32, 64, 'GPT, 8 windows x 4 heads, 64 characters'), (32, 1024, '32 heads, 1,024 characters'), (4, 8192, '4 heads, 8,192 characters')):
    g = torch.Generator('cuda').manual_seed(0); q, k, v = (torch.randn(heads, T, 64, device='cuda', generator=g) for _ in range(3)); out = torch.empty_like(q); table = torch.empty(heads, T, T, device='cuda')
    # the reference, in 64 bit, written out
    def reference(h):
        s = q[h].double() @ k[h].double().T / 8; s.masked_fill_(torch.ones(T, T, device='cuda', dtype=torch.bool).triu(1), float('-inf')); return s.softmax(-1) @ v[h].double()
    want = torch.stack([reference(h) for h in range(heads)]); torch.cuda.empty_cache()
    print(what + f': the table has {heads * T * T * 4:,} bytes, Q, K, V and the result {4 * q.numel() * 4:,}')
    pairs = heads * T * (T + 1) / 2; size, calc = 16 * q.numel(), pairs * 4 * 64          # each allowed pair: 64 multiply-and-adds for its score, 64 for mixing
    plain(q, k, v, table, out); answer('plain', out, want, 'PyTorch in 64 bit')
    online(q, k, v, out); answer('online', out, want, 'PyTorch in 64 bit')
    theirs = lambda: F.scaled_dot_product_attention(q[None], k[None], v[None], is_causal=True)
    answer("PyTorch's own", theirs()[0], want, 'PyTorch in 64 bit')
    report(f'{T}, plain', card_ms(lambda: plain(q, k, v, table, out)), size, calc)
    report(f'{T}, online', card_ms(lambda: online(q, k, v, out)), size, calc)
    report(f'{T}, PyTorch', card_ms(theirs), size, calc)
    with sdpa_kernel(SDPBackend.FLASH_ATTENTION):                                          # FlashAttention takes 16-bit numbers only
        a, b, c = (t[None].bfloat16() for t in (q, k, v)); report(f'{T}, PyTorch, FlashAttention, bfloat16', card_ms(lambda: F.scaled_dot_product_attention(a, b, c, is_causal=True)), size / 2, calc)
    del q, k, v, out, table, want, a, b, c; torch.cuda.empty_cache()
