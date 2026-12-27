"""Lesson 19: which kernels does torch.compile write for the small GPT, and what does the one for attention look like?"""
import glob, json, os, re, shutil, sys
sys.path.insert(0, os.environ['WORLD'])
CACHE = os.environ['BUILD'] + '/s19_cache'; shutil.rmtree(CACHE, ignore_errors=True); os.environ['TORCHINDUCTOR_CACHE_DIR'] = CACHE       # a fresh cache, so that every kernel is written now
import torch
from kit import *
from model import GPTConfig, get_batch, make_model


def written():                                       # name -> source of every Triton kernel that torch.compile has written
    out = {}
    for f in sorted(glob.glob(CACHE + '/**/*.py', recursive=True)):
        t = open(f).read()
        if '\n@triton.jit\n' not in t: continue
        code = t[t.index('\n@triton.jit\n') + 1:].split("\n'''")[0].split('\nasync_compile')[0]
        out[re.search(r'def (\w+)\(', code)[1]] = code
    return out


def attention(scores): return torch.softmax((scores * .125).masked_fill(mask, float('-inf')), -1)          # scale, mask, softmax: lesson 13 in one line of PyTorch


mask = torch.ones(64, 64, dtype=torch.bool, device='cuda').triu(1); s = torch.randn(8, 4, 64, 64, device='cuda'); fast = torch.compile(attention)
answer('scale, mask, softmax, compiled', fast(s), attention(s.double()), 'PyTorch in 64 bit')
one = written(); print(f'torch.compile wrote {len(one)} kernel for scale, mask and softmax:')
for code in one.values(): print(f'\n{code.strip()}\n')
for c in glob.glob(CACHE + '/**/*.best_config', recursive=True):
    c = json.load(open(c)); print('its settings, found by trying:', {k: c[k] for k in ('XBLOCK', 'num_warps', 'num_stages')}, 'in', c['time_taken_ms'], 'ms\n')
big = torch.randn(1 << 15, 64, 64, device='cuda')
report('2,097,152 rows, PyTorch line by line', card_ms(lambda: attention(big)), 8 * big.numel(), 6 * big.numel())
fast(big); report('2,097,152 rows, compiled', card_ms(lambda: fast(big)), 8 * big.numel(), 6 * big.numel()); del big

model = make_model(GPTConfig(attn='manual'), 'cuda'); x, y = get_batch(model.cfg, 0, 'cuda'); before = set(written())
with torch.no_grad():
    want = model(x, y)[1]; quick = torch.compile(model); got = quick(x, y)[1]
    print(f'loss of the small GPT: {want.item():.6f}, compiled {got.item():.6f}')
    names = [k for k in written() if k not in before]; print(f'kernels written for its way forward: {len(names)}'); print('\n'.join('  ' + n for n in names))
    report_ms = lambda n, ms: ms > 0 and print(f'time | {n:<46s} | {ms * 1e3:10.2f} µs')
    report_ms('the GPT forward, line by line', card_ms(lambda: model(x, y))); report_ms('the GPT forward, compiled', card_ms(lambda: quick(x, y)))
