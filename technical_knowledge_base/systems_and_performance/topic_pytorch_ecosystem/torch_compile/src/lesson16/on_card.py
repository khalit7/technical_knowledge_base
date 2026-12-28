"""The card runs of lesson 16, one part at a time, each under 100 s; results are added to card.json.  on_card.py <part>
puzzle1..3: puzzle.py with an empty cache folder, then again with the one it left; programs: kernels.py, handing.py and fused.py (3 times);
sizes1..3: steady.py for three sizes, eager and compiled in turns; modes8, modesW: default and reduce-overhead beside eager; tune8, tuneW: max-autotune; names: kernel_names.py; clocks: both_clocks.py, 3 times; same: the results with and without joined multiply-and-add;
work: work.py, 3 times (what passes through PyTorch); short: short_batch.py, 3 times; kept1..3: kept.py; keptdefault: the same in the default mode; moved: moved.py; kept_<mode>_<keep or sum>_<steps before>: kept_more.py; layernorm: layernorm.py, 3 times.
PYTHONPATH: src/world, src/model and running_on_a_gpu/src/lesson11/code of the course, and lesson16/code. Load average and the other card's use are kept with each run."""
import json, os, re, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); C = H + '/code'; F = H + '/card.json'; part = sys.argv[1]; end = time.time() + 92
MORE = {f'kept_{n}_{b}': [m, b, *c] for m, b in (('reduce-overhead', '0'), ('reduce-overhead', '10'), ('default', '10')) for n, c in ((m.split('-')[0] + '_keep', ('loss', 'loss.detach()', 'scores', 'scores.detach()', 'scores.argmax(-1)')), (m.split('-')[0] + '_sum', ('total = 0', 'total = zeros', 'total = loss.detach()')))}
def scrub(s): return re.sub(r'(?<![\w/:.])(?:/[\w.+@~-]+)+/(?=[\w.+-])', '', s)
def other(): return subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu', '--format=csv,noheader'], capture_output=True, text=True).stdout.split('\n')[1:2]
def run(args, cache, **env):
    r = subprocess.run([sys.executable, '-B', *args], cwd=C, capture_output=True, text=True, timeout=max(5, end - time.time()), env={**os.environ, 'TORCHINDUCTOR_CACHE_DIR': cache, 'OMP_NUM_THREADS': '4', **env})
    if r.returncode: raise SystemExit(scrub(r.stderr)[-1500:])
    return {'out': scrub(r.stdout).rstrip('\n'), 'warnings': sorted({l[:160] for l in scrub(r.stderr).split('\n') if 'Warning' in l}), 'load': round(os.getloadavg()[0], 1), 'other card': other()}
def steady(*a, cache, **env): return json.loads(run(['../steady.py', *map(str, a)], cache, **env)['out'].split('JSON ')[1])
with tempfile.TemporaryDirectory() as t:
    if part.startswith('puzzle'): R = {'cold': run(['puzzle.py'], t), 'again': run(['puzzle.py'], t)}
    elif part == 'programs': R = {'kernels': run(['kernels.py'], t), 'handing': [run(['handing.py'], t) for _ in range(3)], 'fused': [run(['fused.py'], t) for _ in range(3)]}
    elif part.startswith('sizes'): R = [steady(8, 256, 200, 'eager,default', cache=t), steady(256, 256, 60, 'eager,default', cache=t), steady(64, 512, 60, 'eager,default', cache=t)]
    elif part == 'modes8': R = steady(8, 256, 200, 'eager,default,reduce-overhead', cache=t)
    elif part == 'modesW': R = steady(64, 512, 60, 'eager,default,reduce-overhead', cache=t)
    elif part in ('tune8', 'tuneW'):      # max-autotune compiles for longer than one run may last: the cache folder is kept, and the seconds of each try are recorded
        c = os.path.join(os.environ['TORCHINDUCTOR_CACHE_DIR'], part); a = time.time()
        try: R = steady(*((8, 256, 200) if part == 'tune8' else (64, 512, 60)), 'eager,max-autotune', cache=c)
        except subprocess.TimeoutExpired: R = {'not finished after, s': round(time.time() - a)}
        old = json.load(open(F)).get(part, []); R = old + [R]
    elif part == 'names': R = json.loads(run(['../kernel_names.py'], t)['out'].split('JSON ')[1])
    elif part == 'clocks': R = [json.loads(run(['../both_clocks.py'], t)['out'].split('JSON ')[1]) for _ in range(3)]
    elif part == 'work': R = [json.loads(run(['../work.py'], t)['out'].split('JSON ')[1]) for _ in range(3)]
    elif part == 'short': R = [run(['short_batch.py'], f'{t}/{i}') for i in range(3)]
    elif part == 'keptdefault': R = run(['-c', open(C + '/kept.py').read().replace('mode="reduce-overhead"', 'mode="default"')], t)
    elif part.startswith('kept_'): R = json.loads(run(['../kept_more.py', *MORE[part]], t)['out'].split('JSON ')[1])
    elif part.startswith('kept'): R = run(['kept.py'], t)
    elif part == 'layernorm': R = [json.loads(run(['../layernorm.py'], t)['out'].split('JSON ')[1]) for _ in range(3)]
    elif part == 'moved': R = json.loads(run(['../moved.py'], t)['out'].split('JSON ')[1])
    elif part == 'same': R = {k: steady(8, 256, 20, 'eager,default', cache=f'{t}/{k}', TORCHINDUCTOR_ENABLE_FP_FUSION=k) for k in '10'}
D = json.load(open(F)) if os.path.exists(F) else {}
D[part] = R; json.dump(D, open(F, 'w'), indent=1); print('done', part)
