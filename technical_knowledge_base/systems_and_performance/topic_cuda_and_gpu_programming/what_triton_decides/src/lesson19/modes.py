"""One mode of torch.compile on one task, each start with an empty folder. usage: modes.py shares|matmul|gpt <mode>"""
import os, shutil, sys, time
shutil.rmtree(os.environ['TORCHINDUCTOR_CACHE_DIR'], ignore_errors=True)
import torch
from queue_time import time_us
what, mode = sys.argv[1:]; torch.manual_seed(0); k = 1
if what == 'shares':
    from shares import shares as f; a = (torch.randn(32768, 64, 64, device='cuda'),)
elif what == 'matmul':
    f = lambda a, b: a @ b; a = tuple(torch.rand(4096, 4096, device='cuda').half() for _ in 'ab')
else:
    from model import GPTConfig, get_batch, make_model
    f = make_model(GPTConfig(attn='manual'), 'cuda'); a = get_batch(f.cfg, 0, 'cuda'); k = 4
with torch.no_grad():
    plain = f(*a); torch.cuda.synchronize(); g = torch.compile(f, mode=mode); t = time.perf_counter(); r = g(*a); torch.cuda.synchronize(); t = time.perf_counter() - t
    p, q = [(x if torch.is_tensor(x) else x[0]).float() for x in (plain, r)]
    print(f'{what} | {mode} | first call {t:.2f} s | line by line {time_us(lambda: f(*a), k):.1f} us | compiled {time_us(lambda: g(*a), k):.1f} us | largest difference / largest value {((p - q).abs().max() / p.nan_to_num(0, 0, 0).abs().max()).item():.1e}')
