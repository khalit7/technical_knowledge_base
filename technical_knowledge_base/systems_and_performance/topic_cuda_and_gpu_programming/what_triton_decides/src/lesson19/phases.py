"""Where the first call's time goes. Usage: phases.py shares|gpt <folder> new|again. Prints seconds for each part; parts do not overlap. Needs model.py and data.txt of the PyTorch course beside it for gpt."""
import os, shutil, sys, time
what, C, state = sys.argv[1:]; state == 'new' and shutil.rmtree(C, ignore_errors=True)
os.environ['TORCHINDUCTOR_CACHE_DIR'] = C + '/ind'; os.environ['TRITON_CACHE_DIR'] = C + '/tri'
import torch, triton
from torch._dynamo.utils import compilation_time_metrics as T
from triton.runtime import build
B = [0]; old = build._build
def timed(*a, **k):
    s = time.perf_counter(); r = old(*a, **k); B[0] += time.perf_counter() - s; return r
build._build = timed
if what == 'gpt':
    from model import GPTConfig, get_batch, make_model
    m = make_model(GPTConfig(attn='manual'), 'cuda'); args = get_batch(m.cfg, 0, 'cuda'); f = m
else:
    from shares import shares as f
    args = (torch.randn(32768, 64, 64, device='cuda'),)
import glob, json
with torch.no_grad():
    f(*args); torch.cuda.synchronize(); g = torch.compile(f); s = time.perf_counter(); g(*args); torch.cuda.synchronize(); first = time.perf_counter() - s
    s = time.perf_counter(); g(*args); torch.cuda.synchronize(); second = time.perf_counter() - s
t = {k: sum(v) for k, v in T.items()}; q = lambda *n: sum(t.get(k, 0) for k in n)
read = q('bytecode_tracing', 'build_guards'); prints = q('inductor_codecache_torch_key', 'CacheBase.get_system.triton_key'); comp = q('PyCodeCache.load_by_key_path'); tries = q('CachingAutotuner.benchmark_all_configs')
write = q('OutputGraph.call_user_compiler') - prints - comp - B[0]
if 'keys' in os.environ: print({k: round(v, 3) for k, v in t.items() if v > .005})
print(f'{what} {state} | first {first:.3f} | second {second:.5f} | read {read:.3f} | fingerprint {prints:.3f} | helper {B[0]:.3f} | write {write:.3f} | translate {comp:.3f} | try {tries:.3f} | rest {first - read - prints - B[0] - write - comp - tries:.3f} | kernels {len(glob.glob(C + "/ind/**/*.best_config", recursive=True))}')
