"""What a reader without a card sees: the same programs on the CPU, 4 threads. Writes cpu.json.   CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 python -B on_cpu.py"""
import json, os, re, subprocess, sys, time
os.environ['CUDA_VISIBLE_DEVICES'] = ''; H = os.path.dirname(os.path.abspath(__file__)); C = H + '/code'
scrub = lambda s: re.sub(r'(?<![\w/:.])(?:/[\w.+@~-]+)+/(?=[\w.+-])', '', s)
def run(src):
    r = subprocess.run([sys.executable, '-B', '-c', src], cwd=C, capture_output=True, text=True); return {'out': r.stdout.rstrip('\n'), 'err': scrub(r.stderr).strip('\n')}
R = {'late': run(open(C + '/late.py').read().replace('"cuda"', '"cpu"').replace('8192', '1024')), 'use_timing': run(open(C + '/use_timing.py').read())}
import torch
torch.set_num_threads(4); a = torch.randn(2048, 2048); [a @ a for _ in range(3)]; t = []
for _ in range(10): s = time.perf_counter(); b = a @ a; e = time.perf_counter(); b[0, 0].item(); t.append([1e3 * (e - s), 1e3 * (time.perf_counter() - e)])
R['2048 matmul: the call, then .item(), median ms'] = [sorted(x)[5] for x in zip(*t)]
for name, f in (('torch.cuda.synchronize()', torch.cuda.synchronize), ('pin_memory()', lambda: torch.zeros(3).pin_memory())):
    try: f(); R[name] = 'works'
    except Exception as e: R[name] = f'{type(e).__name__}: {e}'
R['memory_allocated, memory_reserved'] = [torch.cuda.memory_allocated(), torch.cuda.memory_reserved()]; R['torch'] = torch.__version__
json.dump(R, open(H + '/cpu.json', 'w'), indent=1); print(json.dumps(R, indent=1))
