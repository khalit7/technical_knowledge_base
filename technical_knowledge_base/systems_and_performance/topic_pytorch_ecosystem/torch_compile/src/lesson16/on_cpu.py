"""The programs of lesson 16 that need no card, on the CPU with 4 threads; writes cpu.json. PYTHONPATH: src/world, src/model and running_on_a_gpu/src/lesson11/code of the course, and lesson16/code.
Also: the generated C++ of line() for 1,000,000 numbers, the guard on x, what changes a reading of the small GPT, dropout."""
import json, os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); C = H + '/code'
def scrub(s): return re.sub(r'(?<![\w/:.])(?:/[\w.+@~-]+)+/(?=[\w.+-])', '', s)
def run(args, log=None, **env):
    with tempfile.TemporaryDirectory() as t:       # an empty cache folder each time
        r = subprocess.run([sys.executable, '-B', *args], cwd=C, capture_output=True, text=True, env={**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'TORCHINDUCTOR_CACHE_DIR': t, 'OMP_NUM_THREADS': '4', **({'TORCH_LOGS': log} if log else {}), **env})
    if r.returncode: raise SystemExit(r.stderr)
    return scrub(r.stderr if log else r.stdout).rstrip('\n')
def spent(cache): return json.loads(run(['../spent.py'], TORCHINDUCTOR_CACHE_DIR=cache).split('\n')[-1])
def round1():      # added after the first review: cases of ordinary Python, autograd's nodes, the seconds of each part, fresh memory
    out = {n: run([n + '.py']) for n in ('python_in_it', 'record')}; out['seconds'] = {'cold': [], 'again': []}
    for _ in range(3):
        with tempfile.TemporaryDirectory() as t: out['seconds']['cold'].append(spent(t)); out['seconds']['again'].append(spent(t))
    j = lambda **e: json.loads(run(['../fresh.py'], **e)); out['fresh'] = {'as usual': [j() for _ in range(5)], 'always fresh': [j(MALLOC_MMAP_THRESHOLD_='131072') for _ in range(3)], 'given back never': [j(MALLOC_MMAP_THRESHOLD_='1000000000', MALLOC_TRIM_THRESHOLD_='10000000000') for _ in range(3)]}
    out['share of matmuls and attention'] = json.loads(run(['../share.py']).split('\n')[-1])
    return out
def round2():      # after the second review: counters and shapes, and the fixed price of a compiled call
    return {'rules': json.loads(run(['../rules.py']).split('\n')[-1]), 'fixed price': [json.loads(run(['../fixed_price.py']).split('\n')[-1]) for _ in range(3)]}
if sys.argv[1:] == ['round2']:
    R = json.load(open(H + '/cpu.json')); R.update(round2()); json.dump(R, open(H + '/cpu.json', 'w'), indent=1); print('written'); sys.exit()
if sys.argv[1:] == ['round1']:      # only these, into the cpu.json that is there
    R = json.load(open(H + '/cpu.json')); R.update(round1()); json.dump(R, open(H + '/cpu.json', 'w'), indent=1); print('written'); sys.exit()
R = {n: run([n + '.py']) for n in ('reading', 'notes', 'guards', 'names')}
R['fused'] = [run(['fused.py']) for _ in range(5)]; R['puzzle'] = [run(['puzzle.py']) for _ in range(3)]
clean = lambda s: '\n'.join(re.sub(r'^.*?\[__\w+\] ?', '', l) for l in s.split('\n'))
g = clean(run(['-c', 'import torch\nfrom line import line\ntorch.compile(line)(torch.randn(1_000_000))'], log='output_code'))
R['generated'] = g[g.index('cpp_fused'):g.index("''')")]
R['launches in the wrapper'] = re.findall(r'^\s+(cpp_fused\w+)\(', g, re.M)
g = clean(run(['-c', 'import torch\nfrom line import line\ntorch.compile(line, backend="eager")(torch.tensor([1.,2.,3.,4.]))'], log='guards'))
R['guard on x'] = re.search(r"check_tensor\(L\['x'\].*?\)(?=  #)", g).group(0)
R['reasons'] = re.findall(r'- 0/\d: (.*?)(?:  +#.*)?$', clean(run(['guards.py'], log='recompiles')), re.M)
g = run(['-c', 'import torch\nfrom model import *\nx, y = get_batch(GPTConfig(), 0)\ntorch.compile(make_model(), backend="eager")(x, y)'], log='guards')
R['guards of the small GPT, us'] = float(re.search(r'latency = ([\d.]+) us', g).group(1))
R['gpt'] = json.loads(run(['../gpt_facts.py']).split('\n')[-1])
g = clean(run(['-c', 'import torch\nfrom model import *\nx, y = get_batch(GPTConfig(), 0)\ntorch.compile(make_model())(x, y)'], log='output_code')); g = g[g.index('def call('):]
R['pieces of the forward pass'] = [m if m.startswith('cpp') else 'attention' if 'scaled' in m else 'matmul' for m in re.findall(r'^\s+(cpp_fused\w+|extern_kernels\.\w+|buf\d+ = torch\.ops\.aten\.\w+|_mkl\w+|mkl\w+)', g, re.M)]
R.update(round1()); R.update(round2())
json.dump(R, open(H + '/cpu.json', 'w'), indent=1); print('written')
